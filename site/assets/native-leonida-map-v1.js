/* Native Leonida maps: local geometry, no services, no telemetry, no global map state. */
(() => {
  'use strict';

  const q = (root, selector) => root.querySelector(selector);
  const qa = (root, selector) => [...root.querySelectorAll(selector)];
  const roots = qa(document, '[data-vim-native]');
  if (!roots.length) return;

  const ID = /^[a-z0-9][a-z0-9-]{0,119}$/;
  const PRECISION = {
    exact: 'Punto documentato',
    area: 'Area indicativa',
    region: 'Macro-area'
  };
  const ARTIFACTS = {
    js: { file: 'leaflet.js', sri: 'sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=' },
    css: { file: 'leaflet.css', sri: 'sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=' }
  };
  let runtime;
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const coarsePointer = window.matchMedia('(pointer: coarse)');
  const touchCapable = coarsePointer.matches || navigator.maxTouchPoints > 0;

  function localUrl(value) {
    if (typeof value !== 'string' || !value.trim()) return null;
    try {
      const url = new URL(value, document.baseURI);
      return url.origin === location.origin && ['https:', 'http:'].includes(url.protocol) &&
        !url.username && !url.password ? url : null;
    } catch (_) { return null; }
  }

  function artifact(value, type) {
    const url = localUrl(value);
    const { file } = ARTIFACTS[type];
    return url && url.pathname.endsWith('/assets/vendor/leaflet-1.9.4/' + file) ? url : null;
  }

  function loadAsset(element, url, sri) {
    return new Promise((resolve, reject) => {
      const timeout = window.setTimeout(() => reject(new Error('asset timeout')), 12000);
      element.addEventListener('load', () => { window.clearTimeout(timeout); resolve(); }, { once: true });
      element.addEventListener('error', () => { window.clearTimeout(timeout); reject(new Error('asset unavailable')); }, { once: true });
      element.integrity = sri;
      if (element.tagName === 'SCRIPT') {
        element.async = true;
        element.src = url.href;
      } else {
        element.rel = 'stylesheet';
        element.href = url.href;
      }
      document.head.append(element);
    });
  }

  function loadLeaflet(root) {
    const js = artifact(root.dataset.vimLeafletJs, 'js');
    const css = artifact(root.dataset.vimLeafletCss, 'css');
    if (!js || !css) return Promise.reject(new Error('invalid local asset'));
    if (runtime) return runtime;
    const script = document.createElement('script');
    const sheet = document.createElement('link');
    runtime = Promise.all([loadAsset(sheet, css, ARTIFACTS.css.sri), loadAsset(script, js, ARTIFACTS.js.sri)])
      .then(() => {
        if (window.L?.version !== '1.9.4' || !window.L.CRS?.Simple) throw new Error('Leaflet version');
        return window.L;
      }).catch(error => {
        script.remove();
        sheet.remove();
        runtime = null;
        throw error;
      });
    return runtime;
  }

  function parse(root) {
    let source;
    try { source = JSON.parse(q(root, '[data-vim-native-data]')?.textContent || 'null'); }
    catch (_) { return null; }
    if (!source || !Number.isInteger(source.width) || !Number.isInteger(source.height) ||
        source.width < 1 || source.height < 1 || source.width > 10000 || source.height > 10000 ||
        !Array.isArray(source.places)) return null;
    const { width, height } = source;
    const validPoint = point => Array.isArray(point) && point.length === 2 &&
      point.every(Number.isFinite) && point[0] >= 0 && point[0] <= width &&
      point[1] >= 0 && point[1] <= height;
    const places = new Map();
    for (const row of source.places) {
      if (!row || typeof row.id !== 'string' || !ID.test(row.id) || places.has(row.id) ||
          typeof row.name !== 'string' || !row.name.trim()) continue;
      const precision = Object.hasOwn(PRECISION, row.precision) ? row.precision : 'area';
      places.set(row.id, {
        id: row.id,
        name: row.name,
        region: typeof row.region === 'string' ? row.region : '',
        summary: typeof row.summary === 'string' ? row.summary : '',
        precision,
        coords: precision === 'exact' && validPoint(row.coords) ? row.coords : null,
        shape: precision !== 'exact' && Array.isArray(row.shape) && row.shape.length >= 3 &&
          row.shape.every(validPoint) ? row.shape : null
      });
    }
    const backdrop = source.backdrop;
    let raster = null;
    if (backdrop !== null && backdrop !== undefined) {
      const url = localUrl(backdrop.src);
      const b = backdrop.bounds;
      if (!url || !/\.(?:png|webp|jpe?g|avif)$/i.test(url.pathname) ||
          !Array.isArray(b) || b.length !== 4 || !validPoint(b.slice(0, 2)) ||
          !validPoint(b.slice(2)) || b[0] >= b[2] || b[1] >= b[3]) return null;
      raster = { url, overview: localUrl(backdrop.overview), bounds: b,
        label: typeof backdrop.sourceLabel === 'string' ? backdrop.sourceLabel :
          typeof source.sourceLabel === 'string' ? source.sourceLabel : '' };
    }
    return {
      width, height, places, raster,
      landmarks: (Array.isArray(source.landmarks) ? source.landmarks : []).filter(ref =>
        ref && typeof ref.name === 'string' && validPoint(ref.coords)),
      center: validPoint(source.center) ? source.center : [width / 2, height / 2],
      zoom: Number.isFinite(source.zoom) ? Math.min(2, Math.max(-3, source.zoom)) : 0
    };
  }

  function loadBackdrop(raster) {
    if (!raster) return Promise.resolve(null);
    return new Promise((resolve, reject) => {
      const image = new Image();
      const timeout = window.setTimeout(() => reject(new Error('backdrop timeout')), 12000);
      image.alt = raster.label;
      image.setAttribute('aria-hidden', 'true');
      image.decoding = 'async';
      image.addEventListener('load', () => {
        window.clearTimeout(timeout);
        if (!image.naturalWidth) reject(new Error('backdrop empty'));
        else resolve(image);
      }, { once: true });
      image.addEventListener('error', () => {
        window.clearTimeout(timeout);
        reject(new Error('backdrop unavailable'));
      }, { once: true });
      image.src = raster.url.href;
    });
  }

  function cloneSchematic(svg, sequence) {
    const clone = svg.cloneNode(true);
    // Keep the landscape and district labels, not the no-JS place graphics or controls.
    for (const element of qa(clone, '[data-vim-native-preview-place], script, foreignObject, image')) element.remove();
    const ids = new Map();
    for (const node of [clone, ...qa(clone, '[id]')]) {
      if (node.id) {
        ids.set(node.id, 'vnm-layer-' + sequence + '-' + node.id);
        node.id = ids.get(node.id);
      }
    }
    for (const node of [clone, ...qa(clone, '*')]) {
      for (const attr of [...node.attributes]) {
        if (/^on/i.test(attr.name)) node.removeAttributeNode(attr);
        else if (['aria-describedby', 'aria-labelledby', 'tabindex'].includes(attr.name)) node.removeAttributeNode(attr);
        else if (attr.value.includes('#')) {
          attr.value = attr.value.replace(/url\(#([^\)]+)\)/g,
            (whole, id) => ids.has(id) ? 'url(#' + ids.get(id) + ')' : whole);
          if ((attr.localName === 'href') && ids.has(attr.value.slice(1))) attr.value = '#' + ids.get(attr.value.slice(1));
        }
      }
    }
    clone.removeAttribute('data-vim-native-schematic');
    clone.classList.remove('vnm-schematic'); // Avoid limiting the zoomed layer to the preview size.
    clone.removeAttribute('role');
    clone.setAttribute('aria-hidden', 'true');
    clone.setAttribute('focusable', 'false');
    return clone;
  }

  function popupBody(place) {
    const body = document.createElement('div');
    body.className = 'vnm-popup-body';
    const title = document.createElement('strong');
    const context = document.createElement('small');
    title.textContent = place.name;
    context.textContent = [place.region, PRECISION[place.precision]].filter(Boolean).join(' · ');
    body.append(title, context);
    if (place.summary) {
      const summary = document.createElement('p');
      summary.textContent = place.summary;
      body.append(summary);
    }
    return body;
  }

  function cardPlace(card, places) {
    return [card.dataset.vimNativeCard, card.dataset.placeId, card.dataset.mapPlace, card.id]
      .find(id => places.has(id)) || [...places.keys()].sort((a, b) => b.length - a.length)
      .find(id => card.id.endsWith('-' + id));
  }

  function readStage(root, sequence) {
    const stage = q(root, '[data-vim-native-stage]');
    const schematic = stage && q(stage, 'svg[data-vim-native-schematic]');
    const canvas = stage && q(stage, '[data-vim-native-canvas]');
    const guide = root.hasAttribute('data-vim-native-guide');
    const preview = stage && q(stage, '[data-vim-native-preview-img]');
    const search = q(root, '[data-vim-native-search]');
    const searchField = search && q(search, 'input');
    const controls = q(root, '[data-vim-native-controls]');
    const status = q(root, '[data-vim-native-status]');
    const list = q(root, '[data-vim-native-list]');
    const model = parse(root);
    if (!stage || !schematic || !canvas || !model) return null;
    const originalStatus = status?.textContent.trim() || '';
    if (status && !status.hasAttribute('aria-live')) status.setAttribute('aria-live', 'polite');
    root.dataset.vimNativeState = 'static';
    const cards = qa(list || root, '[data-vim-native-card]').map(card => [card, cardPlace(card, model.places)]);
    const previewPlaces = qa(schematic, '[data-vim-native-preview-place]').map(node =>
      [node, node.dataset.vimNativePreviewPlace || node.dataset.placeId || node.dataset.mapPlace]);
    const toolbar = {
      zoomIn: q(root, '[data-vim-native-zoom-in]'),
      zoomOut: q(root, '[data-vim-native-zoom-out]'),
      reset: q(root, '[data-vim-native-reset]'),
      touch: q(root, '[data-vim-native-touch]')
    };
    let map;
    let layers = new Map();
    let popup;
    let init;
    let observer;
    let failed = false;
    let selected = '';
    let pristine = true;
    let touchActive = false;
    let viewport;
    let pendingDetail;
    let L;
    const toPoint = ([x, y]) => [model.height - y, x];
    const label = text => { if (status) status.textContent = text; };

    function syncControls() {
      if (!map) return;
      if (toolbar.zoomIn) toolbar.zoomIn.disabled = map.getZoom() >= map.getMaxZoom() - 0.0001;
      if (toolbar.zoomOut) toolbar.zoomOut.disabled = map.getZoom() <= map.getMinZoom() + 0.0001;
    }

    function touch(enable, announce = true) {
      if (!map || !touchCapable) return;
      touchActive = Boolean(enable);
      if (touchActive || !coarsePointer.matches) map.dragging.enable();
      else map.dragging.disable();
      if (touchActive) map.touchZoom.enable();
      else map.touchZoom.disable();
      if (toolbar.touch) {
        toolbar.touch.setAttribute('aria-pressed', String(touchActive));
        const textNode = q(toolbar.touch, '[data-vim-native-touch-label]');
        if (textNode) textNode.textContent = 'Gesti mappa';
        else if (!toolbar.touch.children.length) toolbar.touch.textContent = 'Gesti mappa';
      }
      root.dataset.vimNativeTouchActive = String(touchActive);
      if (announce) label(touchActive ?
        'Modalità touch attiva: trascina o usa due dita per lo zoom. Premi di nuovo il controllo o Esc per uscire.' :
        'Modalità touch disattivata: puoi riprendere a scorrere la pagina.');
    }

    function overview() {
      const fit = map.getBoundsZoom(viewport, false, [22, 22]);
      map.stop().setView(toPoint(model.center), Math.min(fit, model.zoom), { animate: false });
      syncControls();
    }

    function applySelection(id) {
      for (const [card, key] of cards) {
        if (!key) continue;
        const yes = id === key;
        card.dataset.mapSelected = String(yes);
        for (const control of qa(card, '[data-map-focus]')) {
          if (control.dataset.mapFocus !== key) continue;
          if (yes) control.setAttribute('aria-current', 'location');
          else control.removeAttribute('aria-current');
        }
      }
      for (const [node, key] of previewPlaces) {
        if (model.places.has(key)) node.dataset.mapSelected = String(id === key);
      }
      for (const [key, { layer, exact }] of layers) {
        const yes = key === id;
        const element = layer.getElement();
        element?.classList.toggle(exact ? 'vnm-marker--active' : 'vnm-area--active', yes);
        if (yes) element?.setAttribute('aria-current', 'location');
        else element?.removeAttribute('aria-current');
        if (exact) layer.setZIndexOffset(yes ? 350 : 0);
        else if (!preview) layer.setStyle({ weight: yes ? 3 : 1.5, fillOpacity: yes ? 0.23 : 0.09 });
        layer.getTooltip?.()?.getElement()?.classList.toggle('vnm-geo-label--selected', yes);
      }
    }

    function revealCard(id) {
      const card = cards.find(([, key]) => key === id)?.[0];
      if (!list || !card) return;
      const rail = list.getBoundingClientRect();
      const item = card.getBoundingClientRect();
      let left = list.scrollLeft;
      let top = list.scrollTop;
      if (list.scrollWidth > list.clientWidth + 1) {
        if (item.right > rail.right) left += item.right - rail.right;
        else if (item.left < rail.left) left += item.left - rail.left;
      }
      if (list.scrollHeight > list.clientHeight + 1) {
        if (item.bottom > rail.bottom) top += item.bottom - rail.bottom;
        else if (item.top < rail.top) top += item.top - rail.top;
      }
      if (left !== list.scrollLeft || top !== list.scrollTop) {
        list.scrollTo({ left, top, behavior: motion.matches ? 'instant' : 'smooth' });
      }
    }

    function present(id, { pan = true } = {}) {
      const item = layers.get(id);
      const place = model.places.get(id);
      if (!item || !place) return;
      const { layer, exact } = item;
      pristine = false;
      revealCard(id);
      const target = exact ? layer.getLatLng() : layer.getBounds().getCenter();
      if (pan) {
        const zoom = exact ? (guide ? Math.min(-1.5, Math.max(map.getZoom(), -2.25)) : Math.min(1.25, Math.max(map.getZoom(), model.zoom + 0.75))) :
          Math.min(0.75, map.getBoundsZoom(layer.getBounds(), false, [100, 100]));
        map.stop();
        if (motion.matches) map.setView(target, zoom, { animate: false });
        else map.flyTo(target, zoom, { duration: 0.55 });
      }
      // Never let opening the popup change document focus or scroll the article.
      popup.setLatLng(target).setContent(popupBody(place)).openOn(map);
    }

    function focus(id, options) {
      const place = model.places.get(id);
      if (!place) return;
      selected = id;
      applySelection(id);
      label([place.name, place.region, PRECISION[place.precision]].filter(Boolean).join(' · ') +
        (place.coords || place.shape ? '.' : '. Nessun punto verificato.'));
      if (map) present(id, options);
    }

    function reset() {
      if (!map) return;
      selected = '';
      pristine = true;
      map.closePopup(popup);
      applySelection('');
      overview();
      label(originalStatus || 'Vista d’insieme ripristinata.');
    }

    async function initialize({ user = false } = {}) {
      if (map) return true;
      if (init) return init;
      if (failed && !user) return false;
      observer?.unobserve(stage);
      root.dataset.vimNativeState = 'loading';
      init = (async () => {
        try {
          const initialRaster = model.raster?.overview ? { ...model.raster, url: model.raster.overview } : model.raster;
          const loaded = await Promise.all([loadLeaflet(root), loadBackdrop(initialRaster)]);
          L = loaded[0];
          const image = loaded[1];
          // Measure the interactive canvas while the server-rendered SVG remains visible.
          canvas.style.visibility = 'hidden';
          canvas.hidden = false;
          viewport = L.latLngBounds([toPoint([0, model.height]), toPoint([model.width, 0])]);
          map = L.map(canvas, {
            crs: L.CRS.Simple,
            minZoom: guide ? -4 : -3,
            maxZoom: 2,
            zoomSnap: 0.25,
            zoomDelta: 0.5,
            maxBounds: viewport.pad(0.35),
            maxBoundsViscosity: 0.65,
            zoomControl: false,
            attributionControl: false,
            scrollWheelZoom: false,
            doubleClickZoom: false,
            boxZoom: false,
            tapHold: false,
            dragging: !coarsePointer.matches,
            touchZoom: false,
            zoomAnimation: !motion.matches,
            fadeAnimation: !motion.matches,
            markerZoomAnimation: !motion.matches
          });
          overview();
          if (!image) L.svgOverlay(cloneSchematic(schematic, sequence), viewport,
            { interactive: false, className: 'vnm-schematic-layer' }).addTo(map);
          if (image) {
            const [x1, y1, x2, y2] = model.raster.bounds;
            const bounds = L.latLngBounds([toPoint([x1, y2]), toPoint([x2, y1])]);
            const base = L.imageOverlay(image, bounds,
              { interactive: false, className: 'vnm-local-backdrop', zIndex: 1 }).addTo(map);
            function loadDetail() {
              if (!model.raster.overview || pendingDetail || map.getZoom() < (guide ? -2.75 : 0) ||
                  navigator.connection?.saveData) return;
              pendingDetail = loadBackdrop(model.raster).then(detail => {
                if (!map || !detail) return;
                L.imageOverlay(detail, bounds,
                  { interactive: false, className: 'vnm-local-backdrop', zIndex: 2 }).addTo(map);
                base.remove();
              }).catch(() => { pendingDetail = null; });
            }
            map.on('zoomend', loadDetail);
          }
          for (const [index, ref] of model.landmarks.entries()) {
            const name = document.createElement('span');
            name.textContent = ref.name;
            L.tooltip({permanent: true, direction: index%2 ? 'top' : 'left',
              offset: index%2 ? [0,-5] : [-5,0], className: 'vnm-context-label'})
              .setLatLng(toPoint(ref.coords)).setContent(name).addTo(map);
          }
          popup = L.popup({ autoPan: false, keepInView: false, className: 'vnm-popup', maxWidth: 250 });
          for (const place of model.places.values()) {
            let layer;
            const exact = Boolean(place.coords);
            if (exact) {
              const glyph = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
              glyph.setAttribute('viewBox', '0 0 44 44');
              glyph.setAttribute('aria-hidden', 'true');
              const pin = document.createElementNS('http://www.w3.org/2000/svg', 'path');
              pin.setAttribute('d', 'M22 40C18 35 10 27 10 19a12 12 0 1 1 24 0C34 27 26 35 22 40Z');
              glyph.append(pin);
              layer = L.marker(toPoint(place.coords), {
                title: place.name,
                alt: place.name,
                keyboard: true,
                autoPanOnFocus: false,
                icon: L.divIcon({ className: 'vnm-marker vnm-marker--exact', html: glyph,
                  iconSize: [44, 44], iconAnchor: [22, 40], popupAnchor: [0, -30] })
              });
            } else if (place.shape) {
              layer = L.polygon(place.shape.map(toPoint), {
                className: 'vnm-area vnm-area--' + place.precision,
                color: '#4deeea', fillColor: '#4deeea', weight: 1.5,
                fillOpacity: preview ? 0 : 0.09, opacity: preview ? 0 : 0.85,
                dashArray: preview ? null : '5 5', bubblingMouseEvents: false
              });
            }
            if (!layer) continue;
            layer.addTo(map).on('click', () => focus(place.id, { pan: false }));
            if (preview && !exact) {
              const name = document.createElement('span');
              name.textContent = place.name;
              name.addEventListener('click', event => { event.stopPropagation(); focus(place.id); });
              layer.bindTooltip(name, {permanent: true, direction: 'center', interactive: true, className: 'vnm-geo-label'});
            }
            const element = layer.getElement();
            if (element) {
              element.setAttribute('role', 'button');
              element.setAttribute('tabindex', '0');
              element.setAttribute('aria-label', place.name);
              element.addEventListener('keydown', event => {
                if (event.key === ' ' || event.key === 'Enter') {
                  event.preventDefault();
                  event.stopPropagation();
                  focus(place.id);
                }
              });
            }
            layers.set(place.id, { layer, exact });
          }

          if (toolbar.touch) toolbar.touch.hidden = !touchCapable;
          if (controls) controls.hidden = false;
          if (preview) preview.hidden = true;
          if (search) search.hidden = false;
          schematic.hidden = true;
          // SVG elements do not reflect the HTML hidden property in all engines.
          schematic.setAttribute('hidden', '');
          canvas.style.removeProperty('visibility');
          root.dataset.vimNativeReady = '';
          root.dataset.vimNativeState = 'ready';
          failed = false;
          map.invalidateSize({ pan: false, animate: false });
          overview();
          map.on('zoomend', syncControls);
          map.on('dragstart', () => { pristine = false; });
          if ('ResizeObserver' in window) {
            const resize = new ResizeObserver(() => {
              if (!map || !canvas.offsetWidth || !canvas.offsetHeight) return;
              map.invalidateSize({ pan: false, animate: false, debounceMoveend: true });
              if (pristine) overview();
            });
            resize.observe(stage);
          }
          if (selected) {
            applySelection(selected);
            present(selected);
          }
          return true;
        } catch (_) {
          try { map?.remove(); } catch (_) { /* Keep the fallback even after a partial engine failure. */ }
          map = null;
          layers = new Map();
          canvas.hidden = true;
          canvas.style.removeProperty('visibility');
          schematic.hidden = false;
          schematic.removeAttribute('hidden');
          if (controls) controls.hidden = true;
          if (preview) preview.hidden = false;
          if (search) search.hidden = true;
          root.removeAttribute('data-vim-native-ready');
          root.dataset.vimNativeState = 'error';
          failed = true;
          const name = model.places.get(selected)?.name;
          label((name ? name + ' · ' : '') + (preview ? 'Resta visibile la carta: la modalità interattiva non è disponibile.' : 'Resta visibile lo schema: la mappa interattiva non è disponibile.'));
          return false;
        }
      })().finally(() => { init = null; });
      return init;
    }

    const normalize = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLocaleLowerCase('it').trim();
    searchField?.addEventListener('input', () => {
      const term = normalize(searchField.value);
      let count = 0;
      for (const [card, key] of cards) {
        const place = model.places.get(key);
        const match = place && normalize(place.name + ' ' + place.region).includes(term);
        card.hidden = !match;
        const item = layers.get(key);
        if (match) count++;
        if (item) {
          const element = item.layer.getElement();
          element?.classList.toggle('vnm-filtered', !match);
          if (match) {
            element?.removeAttribute('aria-hidden');
            element?.setAttribute('tabindex', '0');
            item.layer.openTooltip();
          } else {
            element?.setAttribute('aria-hidden', 'true');
            element?.setAttribute('tabindex', '-1');
            item.layer.closeTooltip();
          }
        }
      }
      if (map && selected && cards.some(([card,key]) => key===selected && card.hidden)) {
        selected = '';
        map.closePopup(popup);
        applySelection('');
      }
      const result = q(search, '[data-vim-native-results]');
      if (result) result.textContent = count ? count + ' ' + (count===1 ? 'tappa' : 'tappe') : 'Nessuna tappa corrisponde';
    });
    for (const [button, sign] of [[toolbar.zoomIn, 1], [toolbar.zoomOut, -1]]) {
      button?.addEventListener('click', () => {
        if (!map) return;
        pristine = false;
        map.setZoom(map.getZoom() + sign * 0.5, { animate: !motion.matches });
      });
    }
    toolbar.reset?.addEventListener('click', reset);
    toolbar.touch?.addEventListener('click', () => touch(!touchActive));
    root.addEventListener('keydown', event => {
      if (event.key === 'Escape' && touchActive) {
        event.preventDefault();
        touch(false);
      }
    });
    if ('IntersectionObserver' in window) {
      observer = new IntersectionObserver(entries => {
        if (entries.some(entry => entry.isIntersecting)) void initialize();
      }, { threshold: 0 });
      observer.observe(stage);
    }
    return { root, places: model.places, initialize, focus };
  }

  const maps = roots.map((root, index) => readStage(root, index + 1)).filter(Boolean);
  if (!maps.length) return;
  document.addEventListener('click', event => {
    if (event.defaultPrevented || event.button > 0 || event.metaKey || event.ctrlKey ||
        event.altKey || event.shiftKey || !(event.target instanceof Element)) return;
    const trigger = event.target.closest('[data-map-focus]');
    if (!trigger) return;
    const id = trigger.dataset.mapFocus;
    const target = trigger.dataset.mapTarget?.replace(/^#/, '');
    const article = trigger.closest('article, main');
    const known = maps.filter(map => map.places.has(id));
    const own = known.find(map => map.root.contains(trigger));
    const scoped = known.filter(map => target ? (map.root.id === target || map.root.dataset.vimNative === target)
      : article && article.contains(map.root));
    const map = own || (scoped.length === 1 ? scoped[0] : null);
    if (!map) return;
    event.preventDefault();
    map.focus(id);
    void map.initialize({ user: true });
  });
})();
