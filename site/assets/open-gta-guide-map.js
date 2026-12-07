(() => {
  'use strict';
  const root = document.querySelector('[data-open-gta-guide-map]');
  if (!root || !window.L) return; // Text and the original map link also work without JS.
  const L = window.L;
  const stage = root.querySelector('[data-ogm-stage]');
  const canvas = root.querySelector('[data-ogm-canvas]');
  const status = root.querySelector('[data-ogm-status]');
  const controls = root.querySelector('[data-ogm-controls]');
  const recenter = root.querySelector('[data-ogm-center]');
  const hint = root.querySelector('[data-ogm-hint]');
  const x = Number(root.dataset.x), y = Number(root.dataset.y);
  const initialZoom = Number(root.dataset.startZoom);
  if (!Number.isFinite(x) || !Number.isFinite(y) || !Number.isInteger(initialZoom)) return;
  let nearby = [];
  try {
    nearby = JSON.parse(root.dataset.landmarks);
  } catch {
    // A guide without optional references must still show its destination.
  }
  const glyphs = {
    tattoo: '<path d="m6 18 2-5L18 3l3 3-10 10-5 2Zm2-5 3 3m4-10 3 3"/><path d="M3 21h7"/>',
    shop: '<path d="m8 4-5 3 2 5 3-1v9h8v-9l3 1 2-5-5-3a4 4 0 0 1-8 0Z"/>',
  };
  const point = [-y, x]; // Open GTA 6 Map: north is -y, east is x.
  let started = false;
  function start() {
    if (started) return;
    started = true;
    status.textContent = 'Caricamento della mappa originale…';
    const map = L.map(canvas, {
      crs: L.CRS.Simple, minZoom: 2, maxZoom: 7, zoomControl: false,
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
    const tiles = L.tileLayer(root.dataset.tileUrl, {
      tileSize: 256, maxNativeZoom: 5, noWrap: true, referrerPolicy: 'no-referrer',
      bounds: [[-799, 160], [-160, 831]], updateWhenIdle: true,
    });
    const pin = L.divIcon({
      className: 'ogm-pin', iconSize: [44, 48], iconAnchor: [22, 46], popupAnchor: [0, -39],
      html: '<svg viewBox="0 0 44 48" aria-hidden="true"><path fill="#4deeea" stroke="#10131d" stroke-width="2.5" d="M22 46C17 39 5 31 5 20a17 17 0 0 1 34 0c0 11-12 19-17 26Z"/><path fill="none" stroke="#10131d" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="m12 18 10-6 10 6v11H12Zm4 11v-8h12v8m-12-4h12"/></svg>',
    });
    const marker = L.marker(point, {icon: pin, title: 'Cortile del garage', zIndexOffset: 1000}).addTo(map);
    marker.bindPopup('Cortile del garage · Del Rio Boulevard');
    const references = L.layerGroup();
    for (const ref of Array.isArray(nearby) ? nearby : []) {
      if (!ref || !Object.hasOwn(glyphs, ref.icon) || !Number.isFinite(ref.x) || !Number.isFinite(ref.y)) continue;
      const svg = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" ' +
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + glyphs[ref.icon] + '</svg>';
      const icon = L.divIcon({className: 'ogm-landmark', iconSize: [44, 44], iconAnchor: [22, 22],
        popupAnchor: [0, -15], html: svg});
      const detail = document.createElement('span');
      detail.textContent = ref.name + ' · Punto di riferimento';
      L.marker([-ref.y, ref.x], {icon, title: ref.name}).bindPopup(detail).addTo(references);
    }
    const showReferences = () => {
      if (map.getZoom() >= initialZoom) references.addTo(map);
      else references.removeFrom(map);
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
    const tx = Math.floor(x * (2 ** 5) / 256);
    const ty = Math.floor(y * (2 ** 5) / 256);
    tiles.on('tileload', event => {
      if (!ready && event.coords.x === tx && event.coords.y === ty && event.coords.z === 5) {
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
      if (event.coords.x === tx && event.coords.y === ty && event.coords.z === 5 && !ready) {
        clearTimeout(timeout);
        // Leaflet is still processing the failed tile event; exit it before teardown.
        setTimeout(fail, 0);
      }
    });
    tiles.addTo(map);
  }
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      if (entries.some(entry => entry.isIntersecting)) {
        observer.disconnect();
        start();
      }
    }, {rootMargin: '180px'});
    observer.observe(root);
  } else start();
})();
