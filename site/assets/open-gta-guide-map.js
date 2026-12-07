(() => {
  'use strict';
  if (!window.L) return; // Text and the original map link also work without JS.
  const L = window.L;
  function mount(root) {
    const stage = root.querySelector('[data-ogm-stage]');
    const canvas = root.querySelector('[data-ogm-canvas]');
    const status = root.querySelector('[data-ogm-status]');
    const controls = root.querySelector('[data-ogm-controls]');
    const recenter = root.querySelector('[data-ogm-center]');
    const hint = root.querySelector('[data-ogm-hint]');
    const x = Number(root.dataset.x), y = Number(root.dataset.y);
    const initialZoom = Number(root.dataset.startZoom);
    if (!stage || !canvas || !status || !controls || !recenter || !hint || !Number.isFinite(x) || !Number.isFinite(y) || !Number.isInteger(initialZoom)) return;
    let nearby = [];
    try {
      nearby = JSON.parse(root.dataset.landmarks);
    } catch {
      // A guide without optional references must still show its destination.
    }
    const glyphs = {
      wreck: '<path d="m4 13 3-6h10l3 6v5H4Zm0 1h16M8 16h1m6 0h1m-9 2v2m10-2v2"/>',
      shop: '<path d="M4 10l2-5h12l2 5v2H4Zm2 2v8h12v-8m-8 8v-6h4v6"/>',
      place: '<path d="M12 3v18M3 12h18"/><circle cx="12" cy="12" r="6"/>',
      dock: '<path d="M4 15h16l-3 4H7Zm8-9v9m0-8 5 5h-5M4 22h3m3 0h4m3 0h3"/>',
      home: '<path d="m3 11 9-7 9 7M5 10v10h14V10m-9 10v-6h4v6"/>',
      mural: '<path d="m4 20 2-6 10-10 4 4-10 10-6 2Zm2-6 4 4M14 6l4 4"/>',
      garage: '<path d="m3 9 9-5 9 5v11H3Zm4 11v-8h10v8M7 16h10"/>',
    };
    const point = [-y, x]; // Open GTA 6 Map: north is -y, east is x.
    function start() {
      status.textContent = 'Caricamento della mappa originale…';
      const map = L.map(canvas, {
        crs: L.CRS.Simple, minZoom: initialZoom, maxZoom: 7, zoomControl: false,
        attributionControl: false, scrollWheelZoom: false, dragging: !L.Browser.touch,
        touchZoom: true, zoomAnimation: !matchMedia('(prefers-reduced-motion: reduce)').matches,
        fadeAnimation: false, maxBounds: [[-795, 170], [-170, 820]],
      });
      map.setView(point, initialZoom);
      const mouse = matchMedia('(hover: hover) and (pointer: fine)');
      canvas.addEventListener('pointerdown', event => {
        if (!canvas.inert && mouse.matches && event.pointerType === 'mouse') map.scrollWheelZoom.enable();
      });
      canvas.addEventListener('pointerleave', () => map.scrollWheelZoom.disable());
      const maxNativeZoom = 5;
      const tiles = L.tileLayer(root.dataset.tileUrl, {
        tileSize: 256, maxNativeZoom, noWrap: true, referrerPolicy: 'no-referrer',
        bounds: [[-799, 160], [-160, 831]], updateWhenIdle: true,
      });
      const label = root.dataset.pinTitle || 'Cortile del garage';
      const targetKind = root.dataset.pinIcon;
      const targetGlyph = targetKind && Object.hasOwn(glyphs, targetKind)
        ? '<g transform="translate(9 8) scale(1.08)" fill="none" stroke="#10131d" stroke-width="2" ' +
          'stroke-linecap="round" stroke-linejoin="round">' + glyphs[targetKind] + '</g>'
        : '<path fill="none" stroke="#10131d" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="m12 18 10-6 10 6v11H12Zm4 11v-8h12v8m-12-4h12"/>';
      const pin = L.divIcon({
        className: 'ogm-pin', iconSize: [44, 48], iconAnchor: [22, 46], popupAnchor: [0, -39],
        html: '<svg viewBox="0 0 44 48" aria-hidden="true"><path fill="#4deeea" stroke="#10131d" stroke-width="2.5" d="M22 46C17 39 5 31 5 20a17 17 0 0 1 34 0c0 11-12 19-17 26Z"/>' + targetGlyph + '</svg>',
      });
      const marker = L.marker(point, {icon: pin, title: label, zIndexOffset: 1000}).addTo(map);
      if (root.dataset.pinTitle) {
        const objective = document.createElement('div');
        objective.textContent = root.dataset.pinTitle;
        marker.bindPopup(objective);
      } else {
        marker.bindPopup('Cortile del garage · Del Rio Boulevard');
      }
      const references = [];
      for (const ref of Array.isArray(nearby) ? nearby : []) {
        if (!ref || !Object.hasOwn(glyphs, ref.icon) || !Number.isFinite(ref.x) || !Number.isFinite(ref.y)) continue;
        const svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" ' +
          'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + glyphs[ref.icon] + '</svg>';
        const icon = L.divIcon({className: 'ogm-landmark', iconSize: [44, 44], iconAnchor: [22, 22],
          popupAnchor: [0, -15], html: svg});
        const detail = document.createElement(root.dataset.pinTitle ? 'div' : 'span');
        detail.textContent = ref.name + (ref.icon === 'home' ? ' · Alloggio di storia' : ' · Garage di storia');
        const reference = L.marker([-ref.y, ref.x], {icon, title: ref.name}).bindPopup(detail);
        references.push({marker: reference, minZoom: Number.isInteger(ref.minZoom) ? ref.minZoom : initialZoom});
      }
      const showReferences = () => {
        for (const ref of references) {
          if (map.getZoom() >= ref.minZoom) ref.marker.addTo(map);
          else ref.marker.removeFrom(map);
        }
      };
      map.on('zoomend', showReferences);
      showReferences();
      const buttons = [...controls.querySelectorAll('button')];
      const updateButtons = () => {
        buttons[0].disabled = map.getZoom() <= map.getMinZoom();
        buttons[1].disabled = map.getZoom() >= map.getMaxZoom();
      };
      map.on('zoomend', updateButtons);
      controls.addEventListener('click', event => {
        switch (event.target.closest('button')?.dataset.ogmAction) {
          case 'in': map.zoomIn(); break;
          case 'out': map.zoomOut(); break;
        }
      });
      recenter.addEventListener('click', () => {
        map.closePopup();
        map.setView(point, initialZoom, {animate: false});
      });
      let ready = false;
      const fail = () => {
        if (!ready) {
          status.textContent = 'La mappa non è disponibile. Usa le indicazioni qui sotto o aprila sul sito originale.';
          map.remove();
        }
      };
      const timeout = setTimeout(fail, 15000);
      // Reveal the overlay only after the actual source tile under the pin has loaded.
      const tileZoom = Math.min(initialZoom, maxNativeZoom);
      const tx = Math.floor(x * (2 ** tileZoom) / 256);
      const ty = Math.floor(y * (2 ** tileZoom) / 256);
      tiles.on('tileload', event => {
        if (!ready && event.coords.x === tx && event.coords.y === ty && event.coords.z === tileZoom) {
          ready = true;
          clearTimeout(timeout);
          status.hidden = true;
          canvas.inert = false;
          controls.inert = false;
          recenter.hidden = false;
          hint.inert = false;
          stage.dataset.ogmReady = '1';
          updateButtons();
        }
      });
      tiles.on('tileerror', event => {
        if (event.coords.x === tx && event.coords.y === ty && event.coords.z === tileZoom && !ready) {
          clearTimeout(timeout);
          // Leaflet is still processing the failed tile event; exit it before teardown.
          setTimeout(fail, 0);
        }
      });
      tiles.addTo(map);
    }
    start();
  }
  const roots = [...document.querySelectorAll('[data-open-gta-guide-map]')];
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        observer.unobserve(entry.target);
        mount(entry.target.closest('[data-open-gta-guide-map]'));
      }
    }, {rootMargin: '140px'});
    for (const root of roots) observer.observe(root.querySelector('[data-ogm-stage]'));
  } else {
    for (const root of roots) mount(root);
  }
})();
