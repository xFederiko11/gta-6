/* Leonida UI: native dialogs and local navigation. The existing reader theme owns all theme writes. */
(() => {
  'use strict';

  const q = (selector, root = document) => root.querySelector(selector);
  const qa = (selector, root = document) => [...root.querySelectorAll(selector)];
  const canModal = dialog => dialog && typeof dialog.showModal === 'function';
  const normalClick = event => !event.defaultPrevented && event.button === 0 &&
    !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey;
  const isEditing = target => target instanceof Element &&
    !!target.closest('input, textarea, select, [role="textbox"], [contenteditable]:not([contenteditable="false"])');

  function urlOf(value, base = document.baseURI) {
    if (typeof value !== 'string' || !value.trim()) return null;
    try {
      const url = new URL(value, base);
      return ['https:', 'http:'].includes(url.protocol) && !url.username && !url.password ? url : null;
    } catch (_) { return null; }
  }

  function localUrl(value, base, pathPrefix = '/') {
    const url = urlOf(value, base);
    return url?.origin === location.origin && url.pathname.startsWith(pathPrefix) ? url : null;
  }

  function jsonFrom(node) {
    try { return JSON.parse(node?.textContent || 'null'); } catch (_) { return null; }
  }

  function closeControls(dialog) {
    dialog.addEventListener('keydown', event => {
      if (event.key === 'Escape' && !event.isComposing && dialog.open) {
        event.preventDefault(); // Safari and Chromium search inputs can consume Escape first.
        dialog.close();
      }
    }, { capture: true });
    for (const control of qa('[data-le-close]', dialog)) {
      control.addEventListener('click', event => {
        event.preventDefault();
        dialog.close();
      });
    }
    let startedOnBackdrop = false;
    dialog.addEventListener('pointerdown', event => {
      startedOnBackdrop = event.target === dialog;
    });
    dialog.addEventListener('click', event => {
      if (startedOnBackdrop && event.target === dialog) dialog.close();
      startedOnBackdrop = false;
    });
  }

  function initializeCommand() {
    const dialog = q('[data-le-command]');
    if (!canModal(dialog)) return;
    const input = q('[data-le-command-input]', dialog);
    const results = q('[data-le-command-results]', dialog);
    const status = q('[data-le-command-status]', dialog);
    const shortcuts = q('[data-le-command-shortcuts]', dialog);
    const configuredBase = localUrl(dialog.dataset.leSearchBase);
    const endpoint = localUrl(dialog.dataset.leSearchUrl, document.baseURI, configuredBase?.pathname || '/');
    const base = configuredBase && configuredBase.pathname.endsWith('/') ? configuredBase :
      endpoint ? new URL('../', endpoint) : null;
    if (!input || !results || !status) return;
    const prompt = status.textContent.trim() || 'Cerca una guida, un trofeo o un veicolo.';
    const normalize = value => String(value ?? '')
      .normalize('NFD').replace(/\p{M}/gu, '').toLocaleLowerCase('it-IT')
      .replace(/\b(?:gta\s*(?:vi|6)|grand\s+theft\s+auto\s+(?:vi|6))\b/g, 'gta 6')
      .replace(/[^\p{L}\p{N}]+/gu, ' ').trim();

    let cached = null;
    let pending = null;
    let sequence = 0;
    let opener = null;
    let timer = 0;
    let composing = false;

    function catalog() {
      if (!base) return Promise.reject(new Error('Catalogo non disponibile'));
      if (cached) return Promise.resolve(cached);
      if (pending) return pending;
      pending = fetch(endpoint.href, { credentials: 'same-origin', mode: 'same-origin', redirect: 'error' })
        .then(response => {
          if (!response.ok) throw new Error('Catalogo non disponibile');
          return response.json();
        }).then(data => {
          if (data?.schema !== 'gta6-public-archive-v2' || !Array.isArray(data.items)) {
            throw new Error('Catalogo non riconosciuto');
          }
          cached = data.items.flatMap(item => {
            if (!item || item.secret || typeof item.title !== 'string' ||
                !/^(?:[a-z0-9-]+\/)+$/.test(item.path)) return [];
            const url = localUrl(item.path, base, base.pathname);
            if (!url) return [];
            const tags = Array.isArray(item.tags) ? item.tags : [];
            const label = item.sub_label || item.group_label || 'Articolo';
            return [{
              url, title: item.title, label,
              titleKey: normalize(item.title),
              text: normalize([item.title, item.summary, item.group_label, item.sub_label,
                ...tags.flatMap(tag => [tag?.label, ...(Array.isArray(tag?.aliases) ? tag.aliases : [])])]
                .filter(Boolean).join(' '))
            }];
          });
          return cached;
        }).finally(() => { pending = null; });
      return pending;
    }

    function reset(message = prompt) {
      results.replaceChildren();
      results.hidden = true;
      if (shortcuts) shortcuts.hidden = false;
      status.textContent = message;
    }

    async function update(ticket, query) {
      const terms = query.split(' ');
      try {
        const list = await catalog();
        if (sequence !== ticket || !dialog.open) return;
        const ranked = list.flatMap(item => {
          if (!terms.every(term => item.text.includes(term))) return [];
          const score = (item.titleKey === query ? 1000 : 0) +
            (item.titleKey.startsWith(query) ? 160 : item.titleKey.includes(query) ? 90 : 0) +
            terms.filter(term => item.titleKey.includes(term)).length * 10;
          return [{ item, score }];
        }).sort((a, b) => b.score - a.score || a.item.title.localeCompare(b.item.title, 'it'));
        if (!ranked.length) {
          reset('Nessun risultato. Prova un nome più breve o apri l’archivio.');
          return;
        }
        const fragment = document.createDocumentFragment();
        for (const { item } of ranked.slice(0, 8)) {
          const entry = document.createElement('li');
          const link = document.createElement('a');
          const title = document.createElement('strong');
          const label = document.createElement('small');
          link.href = item.url.href;
          title.textContent = item.title;
          label.textContent = item.label;
          link.append(title, label);
          entry.append(link);
          fragment.append(entry);
        }
        results.replaceChildren(fragment);
        results.hidden = false;
        if (shortcuts) shortcuts.hidden = true;
        status.textContent = ranked.length === 1 ? '1 risultato.' :
          ranked.length + (ranked.length > 8 ? ' risultati. Primi 8 suggerimenti.' : ' risultati.');
      } catch (_) {
        if (sequence === ticket && dialog.open) reset('Ricerca rapida non disponibile. Puoi aprire l’archivio.');
      }
    }

    function queue() {
      window.clearTimeout(timer);
      const ticket = ++sequence;
      const query = normalize(input.value).slice(0, 140).trim();
      if (composing || query.length < 2) {
        reset();
        return;
      }
      reset('Ricerca…');
      timer = window.setTimeout(() => { void update(ticket, query); }, 100);
    }

    function open(control) {
      if (q('dialog[open]')) return false;
      opener = control instanceof HTMLElement ? control : null;
      dialog.showModal();
      input.focus({ preventScroll: true });
      queue();
      return true;
    }

    for (const control of qa('[data-le-search-open]')) {
      control.addEventListener('click', event => {
        if (normalClick(event) && open(control)) event.preventDefault();
      });
    }
    document.addEventListener('keydown', event => {
      if (event.defaultPrevented || event.isComposing || event.repeat || isEditing(event.target)) return;
      const shortcut = (event.ctrlKey || event.metaKey) && !event.shiftKey && !event.altKey &&
        event.key.toLowerCase() === 'k';
      const slash = event.key === '/' && !event.ctrlKey && !event.metaKey && !event.altKey;
      if ((shortcut || slash) && open(document.activeElement)) event.preventDefault();
    });
    input.addEventListener('compositionstart', () => { composing = true; queue(); });
    input.addEventListener('compositionend', () => { composing = false; queue(); });
    input.addEventListener('input', queue);
    dialog.addEventListener('keydown', event => {
      if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp') return;
      const links = qa('a[href]', results);
      if (!links.length || results.hidden) return;
      if (event.target === input && event.key === 'ArrowDown') {
        event.preventDefault();
        links[0].focus();
        return;
      }
      const position = links.indexOf(event.target);
      if (position === -1) return;
      event.preventDefault();
      const next = position + (event.key === 'ArrowDown' ? 1 : -1);
      if (next < 0) input.focus();
      else links[Math.min(next, links.length - 1)].focus();
    });
    input.form?.addEventListener('submit', event => {
      if (composing) {
        event.preventDefault();
        return;
      }
      const match = !results.hidden && q('a[href]', results);
      if (!match) return; // Normal archive form remains the fallback.
      event.preventDefault();
      location.assign(match.href);
    });
    closeControls(dialog);
    dialog.addEventListener('close', () => {
      window.clearTimeout(timer);
      sequence++;
      composing = false;
      if (opener?.isConnected && opener !== document.body) opener.focus({ preventScroll: true });
      opener = null;
    });
  }

  function initializeLightbox() {
    const dialog = q('[data-le-lightbox]');
    if (!canModal(dialog)) return;
    const img = q('[data-le-lightbox-img]', dialog);
    const caption = q('[data-le-lightbox-caption]', dialog);
    const original = q('[data-le-lightbox-original]', dialog);
    const credit = q('[data-le-lightbox-credit]', dialog);
    const counter = q('[data-le-lightbox-count]', dialog);
    const prev = q('[data-le-prev]', dialog);
    const next = q('[data-le-next]', dialog);
    const stage = q('[data-le-lightbox-stage], .le-lightbox-stage', dialog) || img;
    const gallery = q('[data-rockstar-gallery]');
    if (!img || !caption || !stage || !prev || !next) return;
    let lineup = [];
    let index = 0;
    let opener = null;
    let gesture = null;

    function photoList() {
      const group = gallery && q('[data-rg-filter]', gallery)?.value;
      const term = gallery && (q('[data-rg-search]', gallery)?.value || '').trim().toLocaleLowerCase('it-IT');
      return qa('[data-le-photo]', gallery || document).filter(control => {
        const card = control.closest('[data-rg-card]');
        if (!localUrl(control.dataset.leSrc)) return false;
        if (!card || !gallery) return !control.closest('[hidden]');
        // Pager visibility is not a filter: allow navigation to every matching official image.
        return (!group || group === 'Tutte' || card.dataset.rgGroup === group) &&
          (!term || (card.dataset.rgKeywords || '').includes(term));
      });
    }

    function change(offset) {
      if (lineup.length < 2) return;
      render((index + offset + lineup.length) % lineup.length);
    }

    function render(position) {
      const control = lineup[position];
      const preview = localUrl(control?.dataset.leSrc);
      if (!preview) return;
      index = position;
      const { leTitle: title, leCredit: source, leOriginal, leAlt } = control.dataset;
      img.alt = leAlt || q('img', control)?.alt || title || 'Immagine ufficiale di GTA VI';
      img.src = preview.href;
      caption.textContent = credit || !source ? (title || img.alt) : [title || img.alt, source].join(' · ');
      if (credit) credit.textContent = source || '';
      if (counter) counter.textContent = (position + 1) + ' / ' + lineup.length;
      const full = urlOf(leOriginal);
      if (original) {
        original.hidden = !full;
        if (full) original.href = full.href;
        else original.removeAttribute('href');
      }
      prev.disabled = next.disabled = lineup.length < 2;
    }

    document.addEventListener('click', event => {
      const control = event.target instanceof Element && event.target.closest('[data-le-photo]');
      if (!control || !normalClick(event) || q('dialog[open]')) return;
      const matches = photoList();
      const position = matches.indexOf(control);
      if (position < 0) return; // Keep ordinary anchor behavior for a missing preview.
      event.preventDefault();
      opener = control;
      lineup = matches;
      render(position);
      dialog.showModal();
      q('[data-le-close]', dialog)?.focus({ preventScroll: true });
    });
    prev.addEventListener('click', () => change(-1));
    next.addEventListener('click', () => change(1));
    dialog.addEventListener('keydown', event => {
      if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
        event.preventDefault();
        change(event.key === 'ArrowLeft' ? -1 : 1);
      }
    });
    stage.addEventListener('pointerdown', event => {
      if (!event.isPrimary || event.pointerType !== 'touch' ||
          (event.target instanceof Element && event.target.closest('button, a'))) return;
      gesture = { id: event.pointerId, x: event.clientX, y: event.clientY };
      try { stage.setPointerCapture(event.pointerId); } catch (_) { /* no capture needed */ }
    });
    stage.addEventListener('pointerup', event => {
      if (gesture?.id !== event.pointerId) return;
      const x = event.clientX - gesture.x;
      const y = event.clientY - gesture.y;
      gesture = null;
      if (y > 65 && y > Math.abs(x) * 1.3) dialog.close();
      else if (Math.abs(x) > 48 && Math.abs(x) > Math.abs(y) * 1.3) change(x < 0 ? 1 : -1);
    });
    stage.addEventListener('pointercancel', () => { gesture = null; });
    closeControls(dialog);
    dialog.addEventListener('close', () => {
      img.removeAttribute('src');
      gesture = null;
      if (opener?.isConnected) opener.focus({ preventScroll: true });
      opener = null;
      lineup = [];
    });
  }

  function initializeHero(hero) {
    const raw = jsonFrom(q('[data-le-scenes]', hero));
    const scenes = Array.isArray(raw) ? raw : [];
    let current = q('img[data-le-hero-image]', hero);
    const label = q('[data-le-hero-label]', hero);
    const progress = q('[data-le-hero-progress]', hero);
    const prev = q('[data-le-hero-prev]', hero);
    const next = q('[data-le-hero-next]', hero);
    const toggle = q('[data-le-hero-toggle]', hero);
    const buttons = q('[data-le-hero-buttons]', hero);
    if (!current || !label || !progress || !prev || !next || !toggle ||
        scenes.length < 2 || scenes.some(scene => !localUrl(scene?.src))) return;
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
    const initial = current;
    const interval = 4200;
    const records = new Map();
    const failed = new Set();
    let active = 0;
    let requested = 0;
    let playing = !reduced.matches && !hero.contains(document.activeElement);
    let hovering = window.matchMedia('(hover: hover) and (pointer: fine)').matches && hero.matches(':hover');
    let visible = false;
    let ready = false;
    let pending = false;
    let automaticPending = false;
    let pointerAction = null;
    let timeout = 0;
    let primeDelay = 0;
    let idle = null;
    let ticket = 0;
    let animation;
    let fadingFrom;

    function canPlay() { return playing && !hovering && ready && visible && !document.hidden; }

    function renderProgress() {
      progress.max = scenes.length;
      progress.value = active + 1;
      progress.setAttribute('aria-valuetext', 'Scena ' + (active + 1) + ' di ' + scenes.length);
      hero.dataset.leActiveScene = String(active);
    }

    function renderToggle() {
      const text = playing ? 'Pausa' : 'Avvia';
      toggle.setAttribute('aria-label', playing ? 'Metti in pausa la rotazione' : 'Avvia la rotazione');
      toggle.removeAttribute('aria-pressed'); // The action label already changes with state.
      if (toggle.children.length === 0) toggle.textContent = text;
      else {
        const node = q('[data-le-toggle-label]', toggle);
        if (node) node.textContent = text;
      }
      toggle.dataset.lePlaying = String(playing);
      hero.dataset.leRotating = String(canPlay());
    }

    function cancelPrime() {
      window.clearTimeout(primeDelay);
      if (idle !== null) window.cancelIdleCallback?.(idle);
      idle = null;
    }

    function schedule() {
      window.clearTimeout(timeout);
      cancelPrime();
      renderToggle();
      if (!canPlay() || pending || candidate(active, 1) === active) return;
      timeout = window.setTimeout(() => { void show(1, true); }, interval);
      if (navigator.connection?.saveData) return;
      const prime = () => {
        idle = null;
        if (!canPlay() || pending) return;
        const position = candidate(active, 1);
        if (position === active || records.has(position)) return;
        // A detached responsive image is itself reused at display time; no duplicate link preload.
        const record = prepare(position, 'low');
        void record.result.then(ok => {
          if (!ok && records.get(position) === record) {
            records.delete(position);
            failed.add(position);
          }
        });
      };
      primeDelay = window.setTimeout(() => {
        if (typeof window.requestIdleCallback === 'function') {
          idle = window.requestIdleCallback(prime, { timeout: 1000 });
        } else prime();
      }, 260);
    }

    function suspend() {
      if (automaticPending) {
        ticket++;
        automaticPending = false;
        pending = false;
        requested = active;
      }
      schedule();
    }

    function srcset(value) {
      if (typeof value !== 'string') return '';
      return value.split(',').map(part => {
        const match = /^(\S+)\s+(\d+w|\d+(?:\.\d+)?x)$/.exec(part.trim());
        const url = match && localUrl(match[1]);
        return url ? url.href + ' ' + match[2] : '';
      }).filter(Boolean).join(', ');
    }

    function candidate(from, offset) {
      let position = from;
      for (let attempt = 0; attempt < scenes.length; attempt++) {
        position = (position + offset + scenes.length) % scenes.length;
        if (!failed.has(position)) return position;
      }
      return active;
    }

    function prune() {
      if (records.size <= 4) return;
      for (const [position, record] of records) {
        if (records.size <= 4) break;
        if (position === active || position === requested || record.image.isConnected) continue;
        records.delete(position);
        if (record.state === 'loading') record.cancel();
      }
    }

    function prepare(position, priority) {
      const cached = records.get(position);
      if (cached) {
        records.delete(position);
        records.set(position, cached);
        if (cached.state === 'loading' && priority === 'high') cached.image.fetchPriority = 'high';
        return cached;
      }

      const scene = scenes[position];
      const image = new Image();
      const record = { image, state: 'loading', result: null, cancel: null };
      const width = initial.getAttribute('width');
      const height = initial.getAttribute('height');
      if (width) image.setAttribute('width', width);
      if (height) image.setAttribute('height', height);
      image.className = initial.className;
      image.alt = scene.alt || '';
      image.decoding = 'async';
      image.fetchPriority = priority;
      const positionValue = String(scene.position || '');
      if (/^(?:\d{1,3}%|center|left|right) (?:\d{1,3}%|center|top|bottom)$/.test(positionValue)) {
        image.style.objectPosition = positionValue;
      }
      image.sizes = initial.sizes || '100vw';

      record.result = new Promise(resolve => {
        let expiry;
        const finish = ok => {
          if (record.state !== 'loading') return;
          window.clearTimeout(expiry);
          record.state = ok ? 'ready' : 'failed';
          resolve(ok);
        };
        record.cancel = () => {
          if (record.state !== 'loading') return;
          finish(false);
          image.removeAttribute('srcset');
          image.removeAttribute('src');
        };
        image.addEventListener('load', () => {
          if (!image.naturalWidth) finish(false);
          else if (typeof image.decode !== 'function') finish(true);
          else image.decode().then(() => finish(true), () => finish(Boolean(image.naturalWidth)));
        }, { once: true });
        image.addEventListener('error', () => finish(false), { once: true });
        expiry = window.setTimeout(record.cancel, 10000);
      });
      records.set(position, record);
      const candidates = srcset(scene.srcset);
      if (candidates) image.srcset = candidates;
      image.src = localUrl(scene.src).href;
      prune();
      return record;
    }

    function finishSelection() {
      automaticPending = false;
      pending = false;
      requested = active;
      schedule();
    }

    function swap(position, replacement) {
      const scene = scenes[position];
      animation?.cancel();
      fadingFrom?.remove();
      fadingFrom = null;
      const prior = current;
      prior.removeAttribute('data-le-hero-image');
      prior.setAttribute('aria-hidden', 'true');
      replacement.removeAttribute('aria-hidden');
      replacement.dataset.leHeroImage = '';
      prior.after(replacement);
      current = replacement;
      label.textContent = scene.label || scene.alt || '';
      active = position;
      renderProgress();
      if (!reduced.matches && typeof replacement.animate === 'function') {
        fadingFrom = prior;
        animation = replacement.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 440, easing: 'ease-out' });
        animation.onfinish = () => {
          if (fadingFrom !== prior || current === prior) return;
          prior.remove();
          fadingFrom = null;
        };
      } else prior.remove();
      prune();
      finishSelection();
    }

    function waitFor(record, duration) {
      if (record.state !== 'loading') return record.result;
      let timer;
      const deadline = new Promise(resolve => { timer = window.setTimeout(() => resolve(false), duration); });
      return Promise.race([record.result, deadline]).finally(() => window.clearTimeout(timer));
    }

    async function show(offset, automatic = false) {
      const token = ++ticket;
      requested = candidate(requested, offset);
      window.clearTimeout(timeout);
      cancelPrime();
      if (requested === active) {
        finishSelection();
        return;
      }
      pending = true;
      automaticPending = automatic;
      // One unavailable scene must not block playback or cause a full extra rotation delay.
      for (let attempts = 0; attempts < 2 && requested !== active; attempts++) {
        const position = requested;
        const record = prepare(position, automatic ? 'auto' : 'high');
        const ok = await waitFor(record, automatic ? 4600 : 3500);
        if (token !== ticket) return;
        if (automatic && !canPlay()) {
          finishSelection();
          return;
        }
        if (ok && record.image.naturalWidth) {
          swap(position, record.image);
          return;
        }
        failed.add(position);
        if (records.get(position) === record) records.delete(position);
        record.cancel?.();
        requested = candidate(position, offset);
      }
      finishSelection();
    }

    prev.addEventListener('click', () => { void show(-1); });
    next.addEventListener('click', () => { void show(1); });
    // Focus stops rotation until explicitly restarted; moving focus away never restarts it.
    hero.addEventListener('focusin', () => {
      if (!playing) return;
      playing = false;
      suspend();
    });
    hero.addEventListener('pointerenter', event => {
      if (event.pointerType !== 'mouse') return;
      hovering = true;
      suspend();
    });
    hero.addEventListener('pointerleave', event => {
      if (event.pointerType !== 'mouse') return;
      hovering = false;
      schedule();
    });
    toggle.addEventListener('pointerdown', event => {
      if (event.isPrimary && event.button === 0) pointerAction = !playing;
    });
    toggle.addEventListener('pointercancel', () => { pointerAction = null; });
    toggle.addEventListener('click', event => {
      // The ensuing focusin can already change Pausa to Avvia before a pointer click.
      // Honour the action the user saw when pressing; keyboard clicks use the current action.
      playing = event.detail > 0 && pointerAction !== null ? pointerAction : !playing;
      pointerAction = null;
      if (playing) schedule();
      else suspend();
    });
    reduced.addEventListener?.('change', event => {
      if (event.matches) {
        playing = false;
        animation?.cancel();
        fadingFrom?.remove();
        fadingFrom = null;
      }
      suspend();
    });
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) suspend();
      else schedule();
    });
    if ('IntersectionObserver' in window) {
      const observer = new IntersectionObserver(([entry]) => {
        visible = entry.isIntersecting;
        if (visible) schedule();
        else suspend();
      }, { threshold: 0.1 });
      observer.observe(hero);
    } else visible = true;
    const afterInitial = () => {
      if (initial.naturalWidth) {
        records.set(0, { image: initial, state: 'ready', result: Promise.resolve(true) });
      } else failed.add(0);
      // Do not compete with the server-rendered first image or request hidden scenes at parse time.
      window.requestAnimationFrame(() => window.requestAnimationFrame(() => {
        ready = true;
        schedule();
      }));
    };
    if (initial.complete) afterInitial();
    else {
      initial.addEventListener('load', afterInitial, { once: true });
      initial.addEventListener('error', afterInitial, { once: true });
    }
    renderProgress();
    schedule();
    if (buttons) buttons.hidden = false;
  }

  function initializeTrophyCounter() {
    const count = q('[data-le-trophy-count]');
    const allowed = jsonFrom(q('[data-le-trophy-ids]'));
    if (!count || !Array.isArray(allowed) || !allowed.length) return;
    const valid = new Set(allowed.filter(id => typeof id === 'string' || typeof id === 'number').map(String));
    const progress = q('[data-le-trophy-progress]');
    const key = 'gta6-italia:trophies:v1';
    function render() {
      let stored;
      try { stored = JSON.parse(window.localStorage.getItem(key) || '[]'); } catch (_) { stored = []; }
      const marked = new Set(Array.isArray(stored) ? stored.filter(id => valid.has(id)) : []).size;
      count.textContent = marked + ' / ' + valid.size;
      if (progress) {
        progress.max = valid.size;
        progress.value = marked;
        progress.setAttribute('aria-valuetext', marked + ' trofei segnati su ' + valid.size);
      }
    }
    render();
    window.addEventListener('storage', event => { if (event.key === key || event.key === null) render(); });
    window.addEventListener('pageshow', render);
    window.addEventListener('gta6-italia:trophy-progress-changed', render);
  }

  initializeCommand();
  initializeLightbox();
  for (const hero of qa('[data-le-hero]')) initializeHero(hero);
  initializeTrophyCounter();
})();
