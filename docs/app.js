(() => {
  'use strict';
  const root = document.documentElement;
  const darkPreference = matchMedia('(prefers-color-scheme: dark)');
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const $ = selector => document.querySelector(selector);
  const tabs = [...document.querySelectorAll('.plate-index button[data-scene]')];
  const modes = [...document.querySelectorAll('.focus-mode button[data-mode]')];
  const panel = $('#scene-panel'), plate = $('.plate'), range = $('#crease-range');
  const day = $('#scene-image'), night = $('#scene-image-night');
  const dayLink = $('#scene-link'), nightLink = $('#scene-link-night'), enlarge = $('[data-enlarge]');
  const announcer = $('#announcer');
  const navHeader = document.querySelector('#nav');
  const navLinksWrap = document.querySelector('.nav-links');
  const navLinks = [...document.querySelectorAll('.nav-links a[href^="#"]')];
  const navTab = document.querySelector('.nav-links .paper-tab');
  const navThemeToggle = document.querySelector('#nav-theme-toggle');
  const navMenuBtn = document.querySelector('#nav-menu-btn');
  const navDrawer = document.querySelector('#nav-drawer');
  const focusImage = document.querySelector('#focus-image');
  const lightSweep = document.querySelector('.light-sweep');
  const languageLink = document.querySelector('[data-language-link]');
  // Language · the other language's words travel with the page (scripts/build-site.py), so the switch happens in place:
  // no navigation, no blank frame, and no second document whose zoom or scroll position could differ.
  const marked = [...document.querySelectorAll('[data-i]')];
  const written = el => [...el.childNodes].filter(node => node.nodeType === 3 && node.data.trim());
  // `tongue` turns the page into the other language, `mother` turns it back; read before anything below edits the page.
  let [tongue, mother] = (() => {
    try {
      const there = JSON.parse($('#other-language').content.textContent);
      const back = terms => Object.fromEntries(Object.entries(terms).map(([a, b]) => [b, a]));
      const read = (el, slot) => typeof slot === 'number' ? written(el)[slot].data : el.getAttribute(slot);
      const words = there.words.map((entry, i) => entry.map((value, j) => j % 2 ? read(marked[i], entry[j - 1]) : value));
      return [there, {lang:root.lang, page:there.here, words, c:back(there.c), f:back(there.f)}];
    } catch {return [];}
  })();
  const params = new URLSearchParams(location.search);
  const aliases = {terminal:'agents',cli:'agents',icons:'files',editor:'chat'};
  if (aliases[params.get('scene')]) params.set('scene', aliases[params.get('scene')]);
  let chosen = root.dataset.preference || null;
  // What the reader last asked for; data-theme follows once the light sweep holds a picture of the old page.
  let themeNow = root.dataset.theme;
  let sceneChosen = params.has('scene');
  let rendered = tabs[0], wanted = rendered, sequence = 0, activeSweep;
  let statusTimer, focusImgSeq = 0;
  const duration = ms => reducedMotion.matches ? 0 : ms;
  const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
  const frame = () => new Promise(requestAnimationFrame);
  const clamp = (value, low, high) => Math.max(low, Math.min(high, value));

  function notify(text, error = false) {
    const status = document.querySelector('#status');
    clearTimeout(statusTimer); status.classList.toggle('is-error', error); status.textContent = text;
    statusTimer = setTimeout(() => {status.textContent = ''; status.classList.remove('is-error');}, 5000);
  }
  const focusSource = mode => mode === 'dark' ? 'assets/cover-scene-large.webp' : 'assets/cover-scene-light-large.webp';
  function decodeFocus(mode) {
    const probe = new Image();
    probe.src = focusSource(mode);
    return probe.decode().catch(() => {});
  }
  // The 2880 px picture is decoded before it is shown; `now` skips that for the first paint and after a warm-up.
  async function syncFocusImage(mode, now = false) {
    const seq = ++focusImgSeq;
    if (focusImage.getAttribute('src') === focusSource(mode)) return;
    if (!now) await decodeFocus(mode);
    if (seq === focusImgSeq) focusImage.src = focusSource(mode);
  }

  const narrow = matchMedia('(max-width: 700px)');
  // Where the crease belongs: a little past the middle in the theme's favour. While the plate scrolls in, it is still on
  // its way there from the far edge, and `arrived` says how far it has come.
  let arrived = 1;
  const rest = (mode = root.dataset.theme) => 100 + ((narrow.matches ? 50 : mode === 'dark' ? 44 : 56) - 100) * arrived;
  let crease = rest(), userMoved = false, scrub, entryObserver, scrubStopped = false;
  function dominantSide() {
    return crease === 50 ? root.dataset.theme : crease > 50 ? 'light' : 'dark';
  }
  function updateLink() {
    enlarge.href = specFor(rendered)[dominantSide() + 'Full'];
  }
  function setCrease(v, {syncRange = true, updateEnlarge = true} = {}) {
    crease = clamp(Math.round(v), 0, 100);
    plate.style.setProperty('--crease', String(crease));
    if (syncRange) range.value = crease;
    range.setAttribute('aria-valuetext', panel.dataset.creaseFmt.replace('{p}', crease).replace('{q}', 100 - crease));
    if (updateEnlarge) updateLink();
  }
  function stopScrub() {
    scrubStopped = true;
    entryObserver?.disconnect();
    scrub?.scrollTrigger?.kill();
    scrub?.kill();
    scrub = null;
    arrived = 1;
    plate.removeAttribute('data-scrub');
    if (!userMoved) setCrease(rest());
  }
  narrow.addEventListener('change', () => {if (!userMoved) setCrease(rest());});
  range.addEventListener('input', () => {
    userMoved = true;
    stopScrub();
    setCrease(Number(range.value), {syncRange:false});
  });
  range.addEventListener('keydown', stopScrub);

  // Theme switch · the light sweep. A warm 103° beam crosses the page and the other paper is lit in its wake.
  // A view transition holds the old page as a picture, so the edge, the beam and the Hero cards run on one
  // clock by transform and opacity alone; style, layout and paint are finished before anything moves.
  const SWEEP = 760, HURRY = 120, LEAN = Math.tan(13 * Math.PI / 180), RIM = 130;
  let sweep = null, hopping = null;
  const canSweep = () => typeof document.startViewTransition === 'function' && !reducedMotion.matches && !document.hidden;
  function labelToggle() {
    const {labelLight, labelDark} = navThemeToggle.dataset;
    navThemeToggle.setAttribute('aria-label', root.dataset.theme === 'dark' ? labelLight : labelDark);
  }
  function applyTheme(mode) {
    root.dataset.theme = panel.dataset.mode = $('#focus-story').dataset.focusMode = mode;
    $('meta[name="theme-color"]').content = mode === 'light' ? '#F8F7F4' : '#1B1A18';
    labelToggle();
    for (const button of modes) button.setAttribute('aria-pressed', String(button.dataset.mode === mode));
    for (const sheet of heroSheetButtons) sheet.toggleAttribute('data-front', sheet.dataset.heroSheet === mode);
    if (!userMoved) setCrease(rest());
    else updateLink();
  }
  function switchTheme(mode, flight = null) {
    themeNow = mode;
    // What answers the click itself does not wait for the browser to take its picture of the page.
    for (const button of modes) button.setAttribute('aria-pressed', String(button.dataset.mode === mode));
    if (!userMoved) {
      plate.removeAttribute('data-scrub');
      setCrease(rest(mode));
    }
    if (sweep) sweep.aim(mode);
    else if (mode === root.dataset.theme) applyTheme(mode);
    else if (canSweep()) startSweep(flight);
    else {
      applyTheme(mode);
      syncFocusImage(mode);
      if (!reducedMotion.matches) sweepBeam(mode);
    }
  }
  // Browsers without view transitions keep the original pair: 240 ms colour transitions under a passing beam.
  function sweepBeam(mode) {
    const beam = document.createElement('span'), side = mode === 'dark' ? -45 : 45;
    beam.className = 'light-sweep-beam';
    lightSweep.replaceChildren(beam);
    beam.animate([{opacity:.9, transform:`translateX(${side}%)`}, {opacity:0, transform:`translateX(${-side}%)`}],
      {duration:620, easing:'cubic-bezier(.65,0,.35,1)'}).onfinish = () => beam.remove();
  }
  async function startSweep(flight) {
    const from = root.dataset.theme;
    const run = {forward:true, lit:false, hurried:false, anims:[], aim(mode) {
      // A second click turns the light round where it is, instead of cutting to a new sweep.
      const forward = mode !== from;
      if (!run.lit || run.forward === forward) return;
      run.forward = forward;
      for (const anim of run.anims) anim.reverse();
    }, hurry() {
      // Scrolling during a sweep smoothly fast-forwards the remaining light wipe (~120 ms) instead of snapping dead.
      if (run.hurried) return;
      run.hurried = true;
      if (!run.lit || !run.anims.length) return;
      const t = run.anims[0].currentTime || 0, rem = run.forward ? SWEEP - t : t;
      if (rem <= HURRY) return;
      const rate = clamp(rem / HURRY, 1, 8);
      for (const anim of run.anims) anim.updatePlaybackRate((anim.playbackRate < 0 ? -1 : 1) * rate);
    }};
    sweep = run;
    hopping?.end?.();
    // Heavy pictures stay out of the sweep: the focus screenshot is decoded first when it is on screen, else afterwards.
    const lens = focusImage.getBoundingClientRect(), seen = lens.bottom > 0 && lens.top < innerHeight;
    if (seen) await Promise.race([decodeFocus(themeNow), delay(200)]);
    const cards = flight ? holdCards() : [], w = innerWidth, h = innerHeight;
    const page = lightSheet(w, h, clamp(w * .46, 220, 760)), beam = clamp(w * .8, 320, 1500) + h * LEAN;
    const card = cards.length && lightSheet(cards[0].w + 2 * RIM, cards[0].h + 2 * RIM, cards[0].w * .5);
    run.y = scrollY;
    root.classList.add('vt-theme');
    const vt = document.startViewTransition(() => {
      if (themeNow === from) return vt.skipTransition();
      // Everything that needs style or layout happens in this one pass; the sweep itself never comes back for more.
      root.classList.add('vt-lit');
      const size = {h, beam, sheet:page.width, soft:page.soft, 'pic-w':cards[0]?.w, 'pic-h':cards[0]?.h,
        'card-sheet':card.width, 'card-h':card.h, 'card-soft':card.soft};
      for (const [name, px] of Object.entries(size)) root.style.setProperty('--vt-' + name, (px || 0).toFixed(2) + 'px');
      root.style.setProperty('--vt-turn', themeNow === 'dark' ? '283deg' : '103deg');
      for (const c of cards) {c.el.style.removeProperty('transform'); c.el.style.viewTransitionName = c.after;}
      applyTheme(themeNow);
      if (seen) syncFocusImage(themeNow, true);
      for (const c of cards) c.to = pose(c);
    });
    const end = () => {
      if (sweep !== run) return;
      sweep = null;
      const back = root.dataset.theme !== themeNow;
      if (back) applyTheme(themeNow);
      root.classList.remove('vt-lit');
      for (const c of cards) {c.el.style.viewTransitionName = ''; c.el.style.transform = back ? c.held : '';}
      // One flush with transitions still off, then a card that was turned back in mid-air glides home.
      getComputedStyle(root).getPropertyValue('--canvas');
      for (const c of cards) getComputedStyle(c.el).transform;
      root.classList.remove('vt-theme');
      vt.skipTransition();
      for (const anim of run.anims) anim.cancel();
      for (const c of cards) c.el.style.transform = '';
      requestAnimationFrame(() => syncFocusImage(themeNow));
    };
    run.end = end;
    vt.ready.then(() => {
      run.lit = true;
      const play = (part, name, frames, easing = 'linear') => {
        const anim = root.animate(frames, {duration:SWEEP, easing, fill:'both', pseudoElement:`::view-transition-${part}(${name})`});
        run.anims.push(anim);
        return anim;
      };
      // The lit sheet starts beyond the side the light comes from and stops once its feather has left the page.
      const dark = root.dataset.theme === 'dark', x0 = dark ? -page.width : w, x1 = dark ? 0 : w - page.width;
      const mid = (dark ? page.width - page.edge / 2 : page.edge / 2) - beam / 2, ease = 'cubic-bezier(.52,.02,.36,1)';
      const slide = (a, b) => [{transform:`translateX(${a}px)`}, {transform:`translateX(${b}px)`}];
      play('group', 'theme-new', slide(x0, x1), ease).onfinish = end;
      play('image-pair', 'theme-new', slide(-x0, -x1), ease);
      play('group', 'theme-beam', slide(x0 + mid, x1 + mid), ease);
      play('image-pair', 'theme-beam', [{opacity:0}, {opacity:1, offset:.2}, {opacity:1, offset:.62}, {opacity:0}]);
      for (const c of cards) flyCard(play, c, flight, dark, card);
      if (run.hurried) {run.hurried = false; run.hurry();}
    }).catch(end);
    vt.finished.then(end, end);
  }
  // Scrolling while a view transition holds a frozen old snapshot would misalign the live page beneath it;
  // smoothly fast-forward the remaining sweep (~120 ms) on scroll without ever blocking scrolling.
  window.addEventListener('scroll', () => {if (sweep?.hurry && scrollY !== sweep.y) sweep.hurry();}, {passive:true});
  // While pictures stand in for the page, the browser sends every click to <html>. Hand it to what it was aimed at:
  // a theme control turns the light round, anything else ends the sweep first.
  window.addEventListener('click', event => {
    const run = sweep || hopping;
    if (!run?.lit || event.target !== root) return;
    const {clientX:x, clientY:y} = event;
    const under = el => {const r = el.getBoundingClientRect(); return x >= r.left && x <= r.right && y >= r.top && y <= r.bottom;};
    const control = sweep && [navThemeToggle, ...modes, ...heroSheetButtons].find(under);
    if (control) return control.click();
    run.end();
    requestAnimationFrame(() => requestAnimationFrame(() => {
      const el = document.elementFromPoint(x, y);
      el?.dispatchEvent(new MouseEvent('click', {bubbles:true, cancelable:true, clientX:x, clientY:y, detail:1}));
    }));
  });
  // A picture w × h behind a feathered 103° edge needs a sheet that is wider by the feather and the lean.
  function lightSheet(w, h, soft) {
    const edge = soft + h * LEAN;
    return {width:w + edge, edge, h, soft};
  }

  // Hero CardSwap · a click or a flick sends the front card out and round behind the other one.
  const heroSheetsWrap = $('.hero-sheets');
  const heroSheetButtons = [...document.querySelectorAll('[data-hero-sheet]')];
  let heroDrag = null, suppressHeroClick = false;
  const heroRubberBand = (delta, limit) => limit * Math.tanh(delta / limit);
  // Centre, tilt and scale of a card as it is drawn, perspective included.
  function pose({el, w, h}) {
    const box = el.getBoundingClientRect(), m = new DOMMatrix(getComputedStyle(el).transform);
    const turn = Math.atan2(m.m12, m.m11), c = Math.abs(Math.cos(turn)), n = Math.abs(Math.sin(turn));
    return {x:box.left + box.width / 2, y:box.top + box.height / 2, turn, size:box.width / (w * c + h * n)};
  }
  function holdCards() {
    const front = heroSheetButtons.find(b => b.hasAttribute('data-front')), back = heroSheetButtons.find(b => b !== front);
    return [[front, 'sheet-top', 'sheet-under'], [back, 'sheet-in', 'sheet-in']].map(([el, before, after]) => {
      const {transform:held, width, height} = getComputedStyle(el), card = {el, held, before, after, w:parseFloat(width), h:parseFloat(height)};
      el.style.transform = held;
      el.style.viewTransitionName = before;
      card.from = pose(card);
      return card;
    });
  }
  function flyCard(play, {from, to, w, h, before, after}, {dx, dy}, dark, sheet) {
    const out = before !== after, reach = Math.hypot(dx, dy);
    const ax = reach > 8 ? dx / reach * 74 : 92, ay = reach > 8 ? dy / reach * 44 : -30;
    // One curve all the way: out, over the top and back without a stop, so nothing has to restart.
    const path = Array.from({length:61}, (_, i) => {
      const p = Math.min(1, i / 60 * 1.12), q = 1 - (1 - p) ** 1.6, e = q * q * (3 - 2 * q), lift = Math.sin(Math.PI * q);
      const mix = key => from[key] + (to[key] - from[key]) * e;
      return {p, x:mix('x') + lift * (out ? ax : -ax * .16), y:mix('y') + lift * (out ? ay : -ay * .2),
        turn:mix('turn') + lift * (out ? Math.sign(ax) * .085 : 0), size:mix('size') + lift * (out ? -.012 : .012)};
    });
    const place = (at, cx, cy, slide = 0) => `translate(${(at.x - cx).toFixed(2)}px,${(at.y - cy).toFixed(2)}px) ` +
      `rotate(${at.turn.toFixed(5)}rad) scale(${at.size.toFixed(5)}) translateX(${slide.toFixed(2)}px)`;
    play('group', after, path.map(at => ({transform:place(at, w / 2, h / 2)})));
    // Both cards take on the shadow of the new theme while the light passes: in the first frame nothing has changed yet.
    play('new', after, out ? [{opacity:0}, {opacity:1, offset:.2}, {opacity:1}] : [{opacity:0}, {opacity:0, offset:.1}, {opacity:1, offset:.4}, {opacity:1}]);
    if (!out) return void play('old', after, [{opacity:1}, {opacity:1, offset:.4}, {opacity:0, offset:.65}, {opacity:0}]);
    // The outgoing card changes depth in the same light: a feathered edge wipes its picture off the top of the pile
    // while its copy underneath flies on, so nothing pops where the two cards overlap.
    const x = (dark ? sheet.edge : 0) + RIM, origin = x + w / 2;
    const slide = ({p}) => {const t = clamp((p - .2) / .42, 0, 1); return (dark ? 1 : -1) * sheet.width * t * t * (3 - 2 * t);};
    play('group', before, path.map(at => ({transform:place(at, origin, h / 2 + RIM, slide(at)), transformOrigin:`${origin}px 50%`})));
    play('image-pair', before, path.map(at => ({transform:`translate(${(x - slide(at)).toFixed(2)}px,${RIM}px)`})));
  }
  function chooseTheme(mode, flight) {
    chosen = mode;
    try {localStorage.setItem('claude-paper:theme', chosen);} catch {}
    switchTheme(mode, flight);
    syncUrl();
  }
  const opposite = () => themeNow === 'dark' ? 'light' : 'dark';
  function swapHero(dx = 0, dy = 0, restoreFocus = false) {
    const mode = opposite();
    chooseTheme(mode, {dx, dy});
    if (restoreFocus) heroSheetButtons.find(b => b.dataset.heroSheet === mode)?.focus({preventScroll:true});
  }
  function endHeroDrag({hold = false} = {}) {
    if (!heroDrag) return;
    const {card, pointerId, back} = heroDrag;
    heroDrag = null;
    if (!hold) for (const c of [card, back]) c.style.removeProperty('transform');
    card.removeAttribute('data-dragging');
    if (card.hasPointerCapture?.(pointerId)) card.releasePointerCapture(pointerId);
  }
  navThemeToggle.addEventListener('click', () => chooseTheme(opposite()));
  for (const button of modes) {
    const warm = () => {if (!navigator.connection?.saveData) decodeFocus(button.dataset.mode);};
    button.addEventListener('pointerenter', warm, {once:true});
    button.addEventListener('focus', warm, {once:true});
    button.addEventListener('click', () => chooseTheme(button.dataset.mode));
  }
  for (const button of heroSheetButtons) {
    button.addEventListener('pointerdown', event => {
      if (event.button !== 0 || heroDrag || sweep || !button.hasAttribute('data-front')) return;
      suppressHeroClick = false;
      const w = heroSheetsWrap.offsetWidth || 600, cs = getComputedStyle(heroSheetsWrap);
      heroDrag = {card:button, back:heroSheetButtons.find(b => b !== button), pointerId:event.pointerId,
        x:event.clientX, y:event.clientY, start:performance.now(),
        limit:clamp(w * .26, 96, 160), threshold:clamp(w * .13, 48, 82),
        frontSlot:cs.getPropertyValue('--front-slot').trim(), backSlot:cs.getPropertyValue('--back-slot').trim()};
      button.setAttribute('data-dragging', '');
      if (event.isTrusted && button.setPointerCapture) button.setPointerCapture(event.pointerId);
    });
    button.addEventListener('pointermove', event => {
      if (!heroDrag || event.pointerId !== heroDrag.pointerId) return;
      const dx = event.clientX - heroDrag.x, dy = event.clientY - heroDrag.y;
      const rx = heroRubberBand(dx, heroDrag.limit), ry = heroRubberBand(dy, heroDrag.limit);
      heroDrag.card.style.transform = `${heroDrag.frontSlot} translate3d(${rx.toFixed(1)}px, ${ry.toFixed(1)}px, 14px) rotate(${(rx * 0.045).toFixed(2)}deg)`;
      const pull = clamp(Math.hypot(rx, ry) / heroDrag.threshold, 0, 1);
      heroDrag.back.style.transform = `${heroDrag.backSlot} translate3d(${(-pull * 10).toFixed(1)}px, ${(-pull * 10).toFixed(1)}px, ${(pull * 16).toFixed(1)}px) rotate(${(-pull * 0.7).toFixed(2)}deg)`;
    });
    button.addEventListener('pointerup', event => {
      if (!heroDrag || event.pointerId !== heroDrag.pointerId) return;
      const dx = event.clientX - heroDrag.x, dy = event.clientY - heroDrag.y;
      const dist = Math.hypot(dx, dy), speed = dist / Math.max(1, performance.now() - heroDrag.start);
      const thrown = dist < 6 || dist > heroDrag.threshold || (speed > 0.55 && dist > 24);
      suppressHeroClick = true;
      // The sweep takes over from the exact spot where the card was let go.
      if (thrown) swapHero(dx, dy);
      endHeroDrag({hold:thrown && canSweep()});
    });
    for (const type of ['pointercancel', 'lostpointercapture']) {
      button.addEventListener(type, event => {
        if (heroDrag && event.pointerId === heroDrag.pointerId) endHeroDrag();
      });
    }
    button.addEventListener('click', event => {
      if (suppressHeroClick && event.detail) {suppressHeroClick = false; event.preventDefault(); return;}
      suppressHeroClick = false;
      swapHero(0, 0, event.detail === 0);
    });
  }
  darkPreference.addEventListener('change', event => {
    if (!chosen) switchTheme(event.matches ? 'dark' : 'light');
  });

  // Decode both sides before changing the current plate.
  function specFor(tab) {
    const base = 'assets/' + tab.dataset.file;
    const lightSrc = base + '-light.png', darkSrc = base + '-dark.png';
    const lightFull = base + '-light-large.png', darkFull = base + '-dark-large.png';
    const caption = tab.dataset.caption;
    return {lightSrc, lightFull, lightSrcset: lightSrc + ' 1600w, ' + lightFull + ' 2880w',
      darkSrc, darkFull, darkSrcset: darkSrc + ' 1600w, ' + darkFull + ' 2880w',
      caption, alt: caption + ' — ' + panel.dataset.altSuffix};
  }
  function decode(img) {
    let timer;
    const timeout = new Promise((_, reject) => {timer = setTimeout(() => reject(Error('Image timeout')), 12000);});
    return Promise.race([img.decode(), timeout]).finally(() => clearTimeout(timer));
  }
  function setImage(img, spec, side, alt = '') {
    img.alt = alt;
    img.sizes = day.sizes;
    img.srcset = spec[side + 'Srcset'];
    img.src = spec[side + 'Src'];
  }
  async function pair(spec) {
    const images = [new Image(), new Image()];
    setImage(images[0], spec, 'light');
    setImage(images[1], spec, 'dark');
    await Promise.all(images.map(decode));
    return images;
  }
  function applyPair(spec) {
    dayLink.href = spec.lightFull;
    nightLink.href = spec.darkFull;
    // Explicit navigation can select a different plate before it enters the viewport.
    day.loading = night.loading = 'eager';
    setImage(day, spec, 'light', spec.alt);
    setImage(night, spec, 'dark');
  }

  function develop(spec, [light, dark], dir) {
    const layer = document.createElement('div'), band = document.createElement('span');
    const mask = document.createElement('span');
    layer.className = 'plate-next';
    layer.dataset.dir = dir;
    band.className = 'sweep-band';
    light.className = 'next-day';
    mask.className = 'next-night';
    mask.append(dark);
    layer.append(light, mask);
    const start = dir > 0 ? -8 : 108, end = 100 - start;
    const both = [layer, band], animations = [];
    const draw = value => both.forEach(el => el.style.setProperty('--sweep', value));
    both.forEach(el => el.setAttribute('aria-hidden', 'true'));
    draw(start);
    $('.crease').before(layer, band);
    let raf, finishing;
    function finish() {
      if (finishing) return finishing;
      cancelAnimationFrame(raf);
      animations.forEach(a => a.cancel());
      draw(end);
      band.style.opacity = 0;
      applyPair(spec);
      finishing = Promise.allSettled([decode(day), decode(night)]).then(() => {
        layer.remove();
        band.remove();
        activeSweep = null;
      });
      return finishing;
    }
    activeSweep = {finish};
    if (window.CSS?.registerProperty && layer.animate) {
      for (const el of both) {
        animations.push(el.animate([{'--sweep':start}, {'--sweep':end}],
          {duration:460, easing:'cubic-bezier(.2,.7,.2,1)', fill:'forwards'}));
      }
      animations.push(band.animate([{opacity:.55,offset:0}, {opacity:.55,offset:340/460}, {opacity:0,offset:1}],
        {duration:460,fill:'forwards'}));
      animations[0].onfinish = finish;
    } else {
      const at = performance.now();
      function step(now) {
        const p = clamp((now - at) / 460, 0, 1);
        draw(start + (end - start) * (1 - (1 - p) ** 3));
        band.style.opacity = .55 * Math.min(1, (1 - p) * 460 / 120);
        if (p < 1) raf = requestAnimationFrame(step);
        else finish();
      }
      raf = requestAnimationFrame(step);
    }
  }
  function select(tab) {
    for (const item of tabs) {
      item.setAttribute('aria-selected', String(item === tab));
      item.tabIndex = item === tab ? 0 : -1;
    }
    if (innerWidth <= 960) {
      const row = tab.parentElement, rect = tab.getBoundingClientRect(), box = row.getBoundingClientRect();
      if (rect.left < box.left || rect.right > box.right) {
        row.scrollTo({left:row.scrollLeft + rect.left - box.left - (box.width - rect.width) / 2,
          behavior:reducedMotion.matches ? 'instant' : 'smooth'});
      }
    }
  }
  function busy(value) {
    panel.setAttribute('aria-busy', String(value));
    panel.classList.toggle('loading', value);
  }
  async function go(tab, {initial = false, instant = false, direction} = {}) {
    if (!initial) {
      sceneChosen = true;
      stopScrub();
    }
    wanted = tab;
    const id = ++sequence;
    const finishing = activeSweep?.finish();
    select(tab);
    const changed = tab !== rendered;
    const spec = specFor(tab);
    busy(changed);
    try {
      // Chat is already in the markup. Keep its native lazy loading on first paint.
      const [images] = await Promise.all([changed ? pair(spec) : null, finishing]);
      if (id !== sequence) return false;
      const index = tabs.indexOf(tab);
      const dir = direction ?? (index > tabs.indexOf(rendered) ? 1 : -1);
      if (changed) {
        if (reducedMotion.matches || instant || initial) applyPair(spec);
        else develop(spec, images, dir);
      }
      rendered = tab;
      panel.classList.remove('load-error');
      panel.dataset.scene = tab.dataset.scene;
      panel.setAttribute('aria-labelledby', tab.id);
      $('#scene-caption').textContent = spec.caption;
      $('.plate-number').textContent = String(index + 1).padStart(2, '0') + ' / ' + String(tabs.length).padStart(2, '0');
      updateLink();
      if (!initial) {
        syncUrl();
        announcer.textContent = panel.dataset.plateStatus.replace('{i}', index + 1).replace('{n}', tabs.length)
          .replace('{label}', tab.querySelector('.plate-label').textContent);
      }
      return true;
    } catch {
      if (id !== sequence) return false;
      wanted = rendered;
      select(rendered);
      panel.classList.add('load-error');
      notify(panel.dataset.loadError, true);
      return false;
    } finally {
      if (id === sequence) busy(false);
    }
  }

  const relative = (tab, dir) => tabs[(tabs.indexOf(tab) + dir + tabs.length) % tabs.length];
  const warmed = new Set();
  function preload(tab) {
    if (navigator.connection?.saveData || warmed.has(tab)) return;
    warmed.add(tab);
    pair(specFor(tab)).catch(() => warmed.delete(tab));
  }
  for (const tab of tabs) {
    tab.addEventListener('click', () => go(tab));
    tab.addEventListener('pointerenter', () => preload(tab));
    tab.addEventListener('focus', () => preload(tab));
    tab.addEventListener('keydown', event => {
      const direction = {ArrowLeft:-1, ArrowUp:-1, ArrowRight:1, ArrowDown:1}[event.key];
      const target = direction ? relative(tab, direction) : {Home:tabs[0], End:tabs.at(-1)}[event.key];
      if (!target) return;
      event.preventDefault();
      go(target, {direction});
      target.focus({preventScroll:true});
    });
  }
  let dragId = null, touchStart, suppressClick = false;
  function geometry(event) {
    const r = plate.getBoundingClientRect();
    const x = (event.clientX - r.left) / r.width * 100, y = (event.clientY - r.top) / r.height;
    const cx = x + 7.2 * (2 * y - 1);
    const value = Number(getComputedStyle(plate).getPropertyValue('--crease'));
    const creaseXAtY = value * 1.144 - 7.2 + 7.2 * (1 - 2 * y);
    return {near:Math.abs(x - creaseXAtY) * r.width / 100 <= 20, v:(cx + 7.2) / 1.144};
  }
  plate.addEventListener('pointerdown', event => {
    if (event.button !== 0 || dragId !== null) return;
    suppressClick = false;
    const touch = event.pointerType === 'touch';
    if (event.target.closest('.crease-tab') || (!touch && geometry(event).near)) {
      event.preventDefault();
      dragId = event.pointerId;
      userMoved = true;
      stopScrub();
      plate.classList.add('is-dragging');
      if (event.isTrusted) plate.setPointerCapture(dragId);
    } else {
      stopScrub();
      if (touch && event.isPrimary) touchStart = {x:event.clientX, y:event.clientY, id:event.pointerId};
    }
  });
  plate.addEventListener('pointermove', event => {
    if (event.pointerId === dragId) setCrease(geometry(event).v);
    else if (event.pointerType !== 'touch') plate.classList.toggle('is-crease-hover', geometry(event).near);
  });
  plate.addEventListener('pointerleave', () => plate.classList.remove('is-crease-hover'));
  function endPointer(event) {
    if (event.pointerId === dragId) {
      dragId = null;
      plate.classList.remove('is-dragging');
      suppressClick = true;
    } else if (touchStart?.id === event.pointerId) {
      const dx = event.clientX - touchStart.x, dy = event.clientY - touchStart.y;
      touchStart = null;
      if (event.type === 'pointercancel' || Math.abs(dx) < 44 || Math.abs(dx) < Math.abs(dy) * 1.5) return;
      suppressClick = true;
      const direction = dx < 0 ? 1 : -1;
      go(relative(wanted, direction), {direction});
    }
  }
  plate.addEventListener('pointerup', endPointer);
  plate.addEventListener('pointercancel', endPointer);
  plate.addEventListener('click', event => {
    if (suppressClick && event.detail) {
      event.preventDefault();
      event.stopImmediatePropagation();
    }
    suppressClick = false;
  }, true);

  const HOP_KEY = 'claude-paper:hop', EYE = .32;
  const HOP_BLOCKS = ['.hero', '.fold-gate[data-gate=focus]', '#focus-story', '.fold-gate[data-gate=files]',
    '#files', '.fold-gate[data-gate=craft]', '#craft', '.fold-gate[data-gate=gallery]', '#gallery',
    '.fold-gate[data-gate=install]', '#install', '.appendix', '.footer'];
  const focusPin = () => window.ScrollTrigger?.getAll().find(t => t.pin && t.trigger?.id === 'focus-story');
  function hopBlocks() {
    return HOP_BLOCKS.map(sel => {
      const el = $(sel);
      const box = el.parentElement.classList.contains('pin-spacer') ? el.parentElement : el;
      return {sel, top:box.getBoundingClientRect().top + scrollY, h:box.offsetHeight};
    });
  }
  function captureHop() {
    if (scrollY < 4) return {sel:'__top'};
    if (scrollY > root.scrollHeight - innerHeight - 4) return {sel:'__end'};
    const eye = scrollY + innerHeight * EYE;
    const block = hopBlocks().find(b => eye >= b.top && eye < b.top + b.h);
    if (!block) return {sel:'__top'};
    const st = focusPin();
    const pin = st && scrollY >= st.start && scrollY <= st.end ? st.progress : null;
    return {sel:block.sel, f:(eye - block.top) / block.h, pin};
  }
  function resolveHop(hop) {
    const max = root.scrollHeight - innerHeight;
    if (hop.sel === '__top') return 0;
    if (hop.sel === '__end') return max;
    const st = focusPin();
    if (st && Number.isFinite(hop.pin)) return st.start + hop.pin * (st.end - st.start);
    const b = hopBlocks().find(block => block.sel === hop.sel);
    return b ? clamp(b.top + b.h * hop.f - innerHeight * EYE, 0, max) : 0;
  }
  let otherPage = languageLink.href;
  function languageHref({withHash}) {
    const url = new URL(otherPage);
    url.search = location.search;
    const chapter = withHash ? captureHop().sel : '';
    url.hash = chapter.startsWith('#') ? chapter : '';
    return url.href;
  }
  function replaceUrl(url) {
    if (url.href !== location.href) {
      try {history.replaceState(history.state, '', url);} catch {}
    }
  }
  function syncUrl() {
    const url = new URL(location.href);
    if (sceneChosen) url.searchParams.set('scene', rendered.dataset.scene);
    else url.searchParams.delete('scene');
    if (chosen) url.searchParams.set('theme', chosen);
    else url.searchParams.delete('theme');
    replaceUrl(url);
    languageLink.href = languageHref({withHash:true});
  }
  function refreshLanguage() {
    const target = new URL(languageHref({withHash:true}));
    languageLink.href = target.href;
    if (location.hash && HOP_BLOCKS.includes(location.hash) && location.hash !== target.hash) {
      const url = new URL(location.href);
      url.hash = target.hash;
      replaceUrl(url);
    }
  }
  if ('onscrollend' in window) window.addEventListener('scrollend', refreshLanguage);
  else {
    let timer;
    window.addEventListener('scroll', () => {
      clearTimeout(timer);
      timer = setTimeout(refreshLanguage, 180);
    }, {passive:true});
  }
  // The two languages use different faces: fetch the missing ones on intent, never on a page view.
  let faces;
  const warmFaces = () => faces ||= Promise.all([...document.fonts].map(face => face.load().catch(() => {})));
  for (const type of ['pointerenter','focus','touchstart']) {
    languageLink.addEventListener(type, warmFaces, {once:true, passive:true});
  }
  function say(pack) {
    const edits = [];
    // A search may show another file on a card; every card says its own name while the words change.
    for (const card of styleCards) showRow(card);
    pack.words.forEach((entry, i) => {
      const texts = written(marked[i]);
      for (let j = 0; j < entry.length; j += 2) {
        const slot = entry[j], value = entry[j + 1];
        if (typeof slot === 'string') edits.push(() => marked[i].setAttribute(slot, value));
        else if (texts[slot]) edits.push(() => {texts[slot].data = value;});
        // A browser translation has replaced the text nodes, so these words no longer fit the page.
        else throw Error('Rewritten page');
      }
    });
    for (const edit of edits) edit();
    root.lang = pack.lang;
    for (const el of document.querySelectorAll('[data-c]')) el.dataset.c = pack.c[el.dataset.c];
    for (const card of styleCards) {
      const own = home.get(card);
      own.l = own.row.dataset.l;
      own.c = own.row.dataset.c;
      card.dataset.f = pack.f[card.dataset.f];
      const family = own.c + ' · ' + card.dataset.f;
      card.querySelector('.style-meta').textContent = family;
      card.querySelector('.style-pills').setAttribute('aria-label', family);
    }
    // Words that follow the state of the page
    const spec = specFor(rendered);
    day.alt = spec.alt;
    $('#scene-caption').textContent = spec.caption;
    setCrease(crease, {updateEnlarge:false});
    labelToggle();
    restCopy();
    showStats();
    showStars();
    $('#status').textContent = '';
    loupeWords?.();
    applySearch();
    announcer.textContent = document.title;
  }
  // The menu rewrites itself letter by letter, like a counter: at every spot the old letter and the new one roll up as one
  // strip, and the roll travels from left to right.
  function spell(el) {
    const text = written(el)[0], left = el.getBoundingClientRect().left, range = document.createRange();
    // Face by face: the computed `font` shorthand is empty as soon as one of its parts cannot be written in it.
    const {fontFamily, fontSize, fontWeight} = getComputedStyle(el);
    return {face:{fontFamily, fontSize, fontWeight}, letters:[...text.data].map((letter, i) => {
      range.setStart(text, i);
      range.setEnd(text, i + 1);
      return [letter, range.getBoundingClientRect().left - left];
    })};
  }
  function rewrite(el, before, wait) {
    const layer = document.createElement('span');
    layer.className = 'letters';
    layer.ariaHidden = 'true';
    for (const [side, {face, letters}] of [['out', before], ['in', spell(el)]]) {
      for (const [letter, x] of letters) {
        const b = document.createElement('b');
        b.className = side;
        b.textContent = letter;
        Object.assign(b.style, face, {left:x.toFixed(2) + 'px', animationDelay:Math.round(wait + x * 1.8) + 'ms'});
        layer.append(b);
      }
    }
    el.querySelector('.letters')?.remove();
    el.append(layer);
    el.classList.add('is-rewriting');
    Promise.allSettled(layer.getAnimations({subtree:true}).map(anim => anim.finished)).then(() => {
      if (layer.isConnected) el.classList.remove('is-rewriting');
      layer.remove();
    });
  }
  function switchTongue() {
    const place = captureHop(), there = otherPage;
    const labels = reducedMotion.matches ? [] : [...navLinks, $('.nav-cta span')].filter(el => el.offsetParent).map(el => [el, spell(el)]);
    const turn = () => {
      say(tongue);
      [tongue, mother] = [mother, tongue];
      // The language is a setting of the page, like the theme: same history entry, new address.
      // A page opened from disk may not change its address; the words change all the same.
      const url = new URL(there);
      url.search = location.search;
      replaceUrl(url);
      otherPage = new URL(tongue.page, there).href;
      labels.forEach(([el, before], i) => rewrite(el, before, i * 40));
      fitLens();
      moveFocusInk();
      window.ScrollTrigger?.refresh();
      window.scrollTo({top:resolveHop(place), behavior:'instant'});
      window.ScrollTrigger?.update();
      updateNavState();
      updateStyleIndex();
      languageLink.href = languageHref({withHash:true});
      // The icon cards settle again once the new words are on screen.
      cancelAnimationFrame(gridRaf);
    };
    const done = () => {hopping = null; scheduleGridRebuild();};
    if (!canSweep() || sweep) {turn(); return done();}
    root.classList.add('vt-tongue');
    const vt = document.startViewTransition(turn), run = hopping = {lit:false, end:() => vt.skipTransition()};
    vt.ready.then(() => {run.lit = true;}, () => {});
    vt.updateCallbackDone.catch(hopAway);
    vt.finished.catch(() => {}).then(() => {root.classList.remove('vt-tongue'); done();});
  }
  // The long way round, for a page whose text is no longer ours: load the other page and restore the place there.
  function hopAway() {
    const url = new URL(languageHref({withHash:false}));
    const ui = {
      lens:styleGrid.dataset.lens,
      query:searchInput.value,
      size:Number(styleStats.dataset.size),
      open:[...document.querySelectorAll('details[open][id]')].map(d => d.id)
    };
    try {
      sessionStorage.setItem(HOP_KEY, JSON.stringify({v:1, to:url.pathname.split('/').pop() || 'index.html', at:Date.now(), vh:innerHeight, ui, ...captureHop()}));
    } catch {}
    location.assign(url);
  }
  languageLink.addEventListener('click', async event => {
    if (event.defaultPrevented || event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (hopping) return;
    if (!tongue) return hopAway();
    hopping = {};
    await Promise.race([warmFaces(), delay(600)]);
    sweep?.end?.();
    try {switchTongue();} catch {hopAway();}
  }, {capture:true});

  async function restoreHop() {
    if (!('hop' in root.dataset)) return;
    const interaction = new AbortController();
    let touched = false;
    for (const type of ['wheel','touchstart','keydown','pointerdown']) {
      window.addEventListener(type, () => {touched = true;}, {passive:true, signal:interaction.signal});
    }
    let place;
    try {
      const raw = sessionStorage.getItem(HOP_KEY);
      sessionStorage.removeItem(HOP_KEY);
      const hop = JSON.parse(raw);
      if (!hop) return;
      const ui = hop.ui || {};
      if (ui.lens) setLens(ui.lens);
      if (typeof ui.query === 'string' && ui.query) {searchInput.value = ui.query; applySearch();}
      sizeButtons.find(b => b.dataset.iconSize === String(ui.size))?.click();
      if (Array.isArray(ui.open)) {
        for (const d of document.querySelectorAll('details[id]')) d.open = ui.open.includes(d.id);
      }
      await Promise.race([document.fonts.ready, delay(450)]);
      await frame();
      await frame();
      place = () => {
        window.ScrollTrigger?.refresh();
        window.scrollTo({top:resolveHop(hop), behavior:'instant'});
        window.ScrollTrigger?.update();
        languageLink.href = languageHref({withHash:true});
      };
      place();
    } catch {
      // A blocked or malformed storage entry must never trap the page under the veil.
    } finally {
      delete root.dataset.hop;
      history.scrollRestoration = 'auto';
      // ScrollTrigger also caches the head script's manual setting for future refreshes.
      window.ScrollTrigger?.clearScrollMemory('auto');
      if (!place) interaction.abort();
    }
    if (!place) return;
    const loaded = new Promise(resolve => document.readyState === 'complete' ? resolve() :
      window.addEventListener('load', resolve, {once:true}));
    await Promise.all([document.fonts.ready, loaded]);
    interaction.abort();
    if (!touched) place();
  }

  applyTheme(themeNow);
  syncFocusImage(themeNow, true);
  go(tabs.find(tab => tab.dataset.scene === params.get('scene')) || tabs[0], {initial:true});
  languageLink.href = languageHref({withHash:true});
  // Navigation · the paper tab follows the section in view, or the link under the pointer. Slots are equal, so its place
  // is an index, not a measurement; a move is one spring plus a short stretch along the way.
  let activeNavLink = null, hoveredNavLink = null, tabAt = -1;
  const drawerLinks = [...navDrawer.querySelectorAll('a[href^="#"]')];
  const placeNavTab = () => {
    const target = hoveredNavLink || activeNavLink, at = navLinks.indexOf(target);
    navLinksWrap.classList.toggle('is-hovering', at >= 0 && target !== activeNavLink);
    if (at === tabAt) return;
    const arriving = tabAt < 0, travel = Math.abs(at - tabAt);
    // The tab appears under its link instead of sliding in from the last one.
    if (arriving) navTab.style.transition = 'none';
    if (at >= 0) navTab.style.setProperty('--i', at);
    if (arriving) {getComputedStyle(navTab).transform; navTab.style.transition = '';}
    navTab.style.setProperty('--on', at < 0 ? 0 : 1);
    if (!reducedMotion.matches && at >= 0) {
      const wide = arriving ? .9 : 1 + .05 * Math.min(travel, 2), low = arriving ? .8 : 1 - .06 * Math.min(travel, 2);
      navTab.animate([{transform:arriving ? `scale(${wide},${low})` : 'none'}, {transform:arriving ? 'scale(1.02)' : `scale(${wide},${low})`, offset:.32}, {transform:'none'}],
        {duration:420, easing:'cubic-bezier(.3,.1,.3,1)', pseudoElement:'::before'});
    }
    tabAt = at;
  };
  for (const a of navLinks) {
    for (const type of ['pointerenter','focus']) a.addEventListener(type, () => {hoveredNavLink = a; placeNavTab();});
  }
  navLinksWrap.addEventListener('pointerleave', () => {hoveredNavLink = null; placeNavTab();});
  navLinksWrap.addEventListener('focusout', event => {
    if (!navLinksWrap.contains(event.relatedTarget)) {hoveredNavLink = null; placeNavTab();}
  });
  const drawerOpen = () => navMenuBtn.getAttribute('aria-expanded') === 'true';
  const setDrawer = open => {
    navDrawer.classList.toggle('is-open', open);
    navMenuBtn.setAttribute('aria-expanded', String(open));
  };
  // Closed is visibility:hidden from here on, so the menu can fold back instead of vanishing.
  navDrawer.hidden = false;
  navMenuBtn.addEventListener('click', () => setDrawer(!drawerOpen()));
  for (const a of drawerLinks) a.addEventListener('click', () => setDrawer(false));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && drawerOpen()) {setDrawer(false); navMenuBtn.focus({preventScroll:true});}
  });
  document.addEventListener('click', event => {
    if (drawerOpen() && event.target !== root && !navHeader.contains(event.target)) setDrawer(false);
  });
  const navSections = navLinks.map(a => ({link: a, href: a.getAttribute('href'), section: document.getElementById(a.getAttribute('href').slice(1))})).filter(x => x.section);
  const updateNavState = () => {
    navHeader.classList.toggle('scrolled', scrollY > 24);
    if (innerWidth > 920 && drawerOpen()) setDrawer(false);
    const probeY = scrollY + innerHeight * 0.32;
    let nextActive = null, nextHref = '';
    for (const item of navSections) {
      const rect = item.section.getBoundingClientRect();
      const top = rect.top + scrollY, bottom = top + item.section.offsetHeight;
      if (probeY >= top - 40 && probeY < bottom + 80) {nextActive = item.link; nextHref = item.href; break;}
    }
    activeNavLink = nextActive;
    navLinks.forEach(a => {
      if (a === activeNavLink) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    });
    drawerLinks.forEach(a => {
      if (nextHref && a.getAttribute('href') === nextHref) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    });
    placeNavTab();
  };
  window.addEventListener('scroll', updateNavState, {passive: true});
  updateNavState();

  window.addEventListener('resize', updateNavState);
  const motionReady = () => requestAnimationFrame(() => root.classList.add('motion-ready'));
  if (document.readyState === 'complete') motionReady();
  else window.addEventListener('load', motionReady, {once:true});

  const copy = document.querySelector('[data-copy-command]'); copy.hidden = false;
  let copyLabel = copy.textContent, copiedTimer;
  // After a language switch the button already says "Copy" in the new language.
  function restCopy() {clearTimeout(copiedTimer); copyLabel = copy.textContent; copy.classList.remove('copied');}
  copy.addEventListener('click', async () => {
    clearTimeout(copiedTimer);
    const rest = () => {copy.textContent = copyLabel; copy.classList.remove('copied');};
    try {
      await navigator.clipboard.writeText(document.querySelector('#install-command').textContent);
      copy.textContent = copy.dataset.copiedShort; copy.classList.add('copied'); notify(copy.dataset.copied);
      copiedTimer = setTimeout(rest, 1600);
    } catch {rest(); notify(copy.dataset.copyError, true);}
  });

  // Fold I  Focus Lens Vitrine (exact SVG rect attrs, m_max <= 1.38)
  const focusStory = document.querySelector('.focus-story');
  const lensFrame = focusStory?.querySelector('.lens-frame');
  const lensWorld = focusStory?.querySelector('.lens-world');
  const lensBox = focusStory?.querySelector('.lens-box');
  const focusStopsBar = focusStory?.querySelector('.focus-stops');
  const focusCaps = focusStory ? [...focusStory.querySelectorAll('.focus-caps p')] : [];
  const focusStopButtons = focusStory ? [...focusStory.querySelectorAll('[data-focus-stop]')] : [];
  let focusInk = null;
  if (focusStopsBar && focusStopButtons.length) {
    focusInk = document.createElement('span');
    focusInk.className = 'focus-ink'; focusInk.ariaHidden = 'true';
    focusStopsBar.append(focusInk);
  }
  const moveFocusInk = () => {
    if (!focusStopsBar || !focusInk) return;
    const active = focusStopButtons.find(b => b.getAttribute('aria-pressed') === 'true') || focusStopButtons[0];
    if (!active) return;
    focusStopsBar.style.setProperty('--fx', active.offsetLeft + 'px');
    focusStopsBar.style.setProperty('--fw', active.offsetWidth);
  };
  let focusActiveStop = -1;
  const setFocusUI = idx => {
    if (idx !== focusActiveStop) {
      focusActiveStop = idx;
      focusCaps.forEach((p, i) => p.classList.toggle('is-active', i === idx));
      focusStopButtons.forEach((b, i) => b.setAttribute('aria-pressed', String(i === idx)));
    }
    moveFocusInk();
  };
  const fitLens = () => {
    if (!lensFrame) return;
    if (innerWidth >= 960 && innerHeight >= 680) {
      const storyStyle = getComputedStyle(focusStory);
      const padTop = parseFloat(storyStyle.paddingTop) || 0;
      const pinGap = parseFloat(getComputedStyle(focusStory.querySelector('.focus-pin')).rowGap) || 20;
      const headH = focusStory.querySelector('.focus-head')?.offsetHeight || 110;
      const availH = Math.max(300, innerHeight - 68 - padTop - headH - pinGap - 24);
      const wrapW = focusStory.querySelector('.focus-stage-wrap')?.clientWidth || 1200;
      lensFrame.style.maxWidth = Math.min(wrapW, availH * 1.6).toFixed(0) + 'px';
    } else {
      lensFrame.style.removeProperty('max-width');
    }
    lensFrame.style.setProperty('--lens-k', (lensFrame.clientWidth / 1200).toFixed(4));
  };
  fitLens(); moveFocusInk();
  window.addEventListener('resize', () => {fitLens(); moveFocusInk();});

  let focusTl = null, focusTrigger = null, focusClickTween = null;
  let focusStopTimes = [0, 1.85, 4.15, 6.45, 8.75, 11.05];
  if (focusStory && window.gsap) {
    const rectAttrs = ({x, y, w, h}) => ({x, y, width: w, height: h});
    const camFor = (box, s) => ({
      x: clamp(600 - (box.x + box.w / 2) * s, 1200 - 1200 * s, 0),
      y: clamp(375 - (box.y + box.h / 2) * s, 750 - 750 * s, 0),
      s
    });
    const STOPS = [
      {box: {x: 181, y: 50, w: 407, h: 540}, s: 1.24},
      {box: {x: 600, y: 148, w: 386, h: 222}, s: 1.32},
      {box: {x: 602, y: 380, w: 382, h: 182}, s: 1.34},
      {box: {x: 598, y: 66, w: 392, h: 78}, s: 1.36},
      {box: {x: 1003, y: 93, w: 190, h: 522}, s: 1.38}
    ];
    const cam0 = {x: 0, y: 0, s: 1};
    const cams = [cam0, ...STOPS.map(st => camFor(st.box, st.s))];
    focusTl = gsap.timeline({paused: true, onUpdate: () => {
      const t = focusTl.time();
      const idx = t < 0.9 ? 0 : t < 3.0 ? 1 : t < 5.3 ? 2 : t < 7.6 ? 3 : t < 9.9 ? 4 : 5;
      setFocusUI(idx);
    }});
    focusTl.set(lensWorld, {x: 0, y: 0, scale: 1}, 0);
    focusTl.set(lensBox, {attr: rectAttrs(STOPS[0].box), opacity: 0}, 0);
    for (let k = 1; k <= STOPS.length; k++) {
      const note = focusStory.querySelector(`.lens-note-${k}`);
      const lines = note ? [...note.querySelectorAll('.ink-line')] : [];
      const arrow = focusStory.querySelector(`[data-arrow="${k}"]`);
      const arrowLen = arrow?.getTotalLength() || 120;
      if (arrow) focusTl.set(arrow, {strokeDasharray: `${arrowLen} ${arrowLen + 4}`, strokeDashoffset: arrowLen, opacity: 0}, 0);
      if (note) focusTl.set(note, {opacity: 0, y: 10}, 0);
      if (lines.length) focusTl.set(lines, {clipPath: 'inset(0 100% 0 0)'}, 0);
    }

    const buildStep = (k, tBase) => {
      const stop = STOPS[k - 1];
      const nextCam = cams[k];
      const note = focusStory.querySelector(`.lens-note-${k}`);
      const lines = note ? [...note.querySelectorAll('.ink-line')] : [];
      const arrow = focusStory.querySelector(`[data-arrow="${k}"]`);

      if (k === 1) {
        focusTl.fromTo(lensBox, {opacity: 0}, {opacity: 0.9, duration: 0.3, ease: 'power1.out'}, tBase);
      }
      const tZoom = tBase + 0.25;
      focusTl.to(lensWorld, {x: nextCam.x, y: nextCam.y, scale: nextCam.s, duration: 0.85, ease: 'power2.inOut'}, tZoom);
      focusTl.to(lensBox, {attr: rectAttrs(stop.box), opacity: 0.96, duration: 0.85, ease: 'power2.inOut'}, tZoom);

      if (arrow) {
        focusTl.set(arrow, {opacity: 0.92}, tZoom + 0.45);
        focusTl.to(arrow, {strokeDashoffset: 0, duration: 0.36, ease: 'power2.out'}, tZoom + 0.45);
      }
      if (note) focusTl.to(note, {opacity: 1, y: 0, duration: 0.32, ease: 'power2.out'}, tZoom + 0.50);
      if (lines.length) focusTl.to(lines, {clipPath: 'inset(0 0% 0 0)', duration: 0.28, stagger: 0.1, ease: 'power1.out'}, tZoom + 0.56);

      const settledAt = tZoom + 1.15;
      focusStopTimes[k] = settledAt;
      if (k < STOPS.length) {
        const tOut = settledAt + 0.48;
        if (arrow) focusTl.to(arrow, {opacity: 0, duration: 0.22}, tOut);
        if (note) focusTl.to(note, {opacity: 0, y: -6, duration: 0.22}, tOut);
      } else {
        focusTl.set({}, {}, settledAt + 0.35);
      }
    };

    buildStep(1, 0.20);
    buildStep(2, 2.45);
    buildStep(3, 4.75);
    buildStep(4, 7.05);
    buildStep(5, 9.35);
    focusTl.time(0);
    setFocusUI(0);
  }

  for (const button of focusStopButtons) {
    button.addEventListener('click', () => {
      const idx = Number(button.dataset.focusStop) || 0;
      if (!focusTl) {setFocusUI(idx); return;}
      const targetTime = focusStopTimes[idx] ?? 0;
      focusClickTween?.kill();
      if (focusTrigger) {
        const targetY = focusTrigger.start + (targetTime / focusTl.duration()) * (focusTrigger.end - focusTrigger.start);
        window.scrollTo({top: targetY, behavior: reducedMotion.matches ? 'instant' : 'smooth'});
      } else if (reducedMotion.matches) {
        focusTl.time(targetTime);
      } else {
        focusClickTween = window.gsap.to(focusTl, {time: targetTime, duration: 0.6, ease: 'power2.inOut', onComplete: () => {focusClickTween = null;}});
      }
    });
  }

  // Flow Coordinate Helper (immune to active fixed pin transform)
  const flowTop = el => {
    let top = 0, cur = el;
    while (cur && cur !== document.body) {
      if (getComputedStyle(cur).position === 'fixed' && cur.parentElement?.classList.contains('pin-spacer')) {
        top += cur.parentElement.offsetTop;
        cur = cur.parentElement.offsetParent;
      } else {
        top += cur.offsetTop;
        cur = cur.offsetParent;
      }
    }
    return top;
  };
  const flowLeft = el => {
    let left = 0, cur = el;
    while (cur && cur !== document.body) {
      if (getComputedStyle(cur).position === 'fixed' && cur.parentElement?.classList.contains('pin-spacer')) {
        left += cur.parentElement.offsetLeft;
        cur = cur.parentElement.offsetParent;
      } else {
        left += cur.offsetLeft;
        cur = cur.offsetParent;
      }
    }
    return left;
  };

  const specimenSheet = $('.specimen-sheet'), styleStats = $('#icon-style-stats'), styleGrid = styleStats.querySelector('.style-grid');
  const lensButtons = [...document.querySelectorAll('.style-lenses button[data-style-lens]')];
  const sizeButtons = [...document.querySelectorAll('#icon-size button[data-icon-size]')];
  const styleCards = [...styleStats.querySelectorAll('.style-card')];
  const sectionHeads = [...styleStats.querySelectorAll('.style-sec')], indexNavs = [...styleStats.querySelectorAll('.style-index')];
  const searchInput = $('#style-search'), resultLine = $('.style-result'), emptyLine = $('.style-empty');
  styleCards.forEach((card, i) => {card.dataset.slotIdx = i;});

  // Sticky category index + R9 mobile collapsible groups + NeoRead fast bottom-edge scroll-to-settle
  let gridOwner = null, gridRaf = 0;
  const expandedMobileGroups = new Set();
  function clearGridInline() {
    for (const el of styleCards) {el.style.removeProperty('transform'); el.style.removeProperty('opacity');}
  }
  function syncMobileFold() {
    for (const btn of styleGrid.querySelectorAll('.style-more')) btn.remove();
    for (const card of styleCards) card.classList.remove('is-folded');
    if (!narrow.matches || searchInput.value.trim()) return;
    const lens = styleGrid.dataset.lens;
    const attr = lens === 'color' ? 'hue' : 'purpose';
    for (const head of sectionHeads) {
      if (head.hidden || head.dataset.lensFor !== lens) continue;
      const key = head.dataset.key;
      const cards = [...styleGrid.children].filter(el => el.classList.contains('style-card') && !el.hidden && el.dataset[attr] === key);
      if (cards.length <= 6) continue;
      const groupId = `${lens}:${key}`;
      const isExpanded = expandedMobileGroups.has(groupId);
      if (!isExpanded) {
        for (let i = 6; i < cards.length; i++) cards[i].classList.add('is-folded');
      }
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'style-more';
      btn.dataset[attr] = key;
      btn.setAttribute('aria-expanded', String(isExpanded));
      btn.textContent = isExpanded ? styleStats.dataset.lessText : styleStats.dataset.moreText.replace('{n}', String(cards.length - 6));
      btn.addEventListener('click', () => {
        if (expandedMobileGroups.has(groupId)) expandedMobileGroups.delete(groupId);
        else expandedMobileGroups.add(groupId);
        syncMobileFold();
        scheduleGridRebuild();
      });
      cards.at(-1).after(btn);
    }
  }
  const indexLinks = [...styleStats.querySelectorAll('.style-index a')];
  let activeIndexHash = '';
  function updateStyleIndex() {
    const nav = indexNavs.find(n => !n.hidden);
    const gridRect = styleGrid.getBoundingClientRect();
    let active = null;
    if (nav && gridRect.bottom > 120) {
      const threshold = Math.max(210, nav.getBoundingClientRect().bottom + 48);
      const heads = [...styleGrid.querySelectorAll('.style-sec[id]:not([hidden])')];
      for (const h of heads) {
        if (h.getBoundingClientRect().top <= threshold) active = h;
        else break;
      }
    }
    const hash = active ? '#' + active.id : '';
    for (const a of indexLinks) {
      const navHost = a.closest('.style-index');
      if (hash && a.hash === hash && navHost && !navHost.hidden) a.setAttribute('aria-current', 'location');
      else a.removeAttribute('aria-current');
    }
    if (nav && hash && hash !== activeIndexHash) {
      const scroller = nav.querySelector('.style-index-pills') || nav;
      if (scroller.scrollWidth > scroller.clientWidth) {
        const cur = scroller.querySelector('a[aria-current]');
        if (cur) {
          const targetLeft = cur.offsetLeft - (scroller.clientWidth - cur.offsetWidth) / 2;
          scroller.scrollTo({left: Math.max(0, targetLeft), behavior: reducedMotion.matches ? 'instant' : 'smooth'});
        }
      }
    }
    activeIndexHash = hash;
  }
  window.addEventListener('scroll', updateStyleIndex, {passive: true});
  window.addEventListener('resize', updateStyleIndex, {passive: true});
  narrow.addEventListener('change', () => {syncMobileFold(); scheduleGridRebuild();});
  syncMobileFold();
  updateStyleIndex();
  function rebuildGrid() {
    gridRaf = 0;
    gridOwner?.revert();
    gridOwner = null;
    clearGridInline();
    const st = window.ScrollTrigger;
    if (!window.gsap || !st || reducedMotion.matches || navigator.connection?.saveData || searchInput.value.trim()) {
      st?.refresh();
      updateStyleIndex();
      return;
    }
    const visible = [...styleGrid.children].filter(el => el.classList.contains('style-card') && !el.hidden && !el.classList.contains('is-folded'));
    if (!visible.length || !styleGrid.clientWidth) {st.refresh(); updateStyleIndex(); return;}
    const base = styleGrid.getBoundingClientRect();
    // Tight NeoRead-style settle band: enter tilted near 97% vh, 100% straight by 75% vh.
    const travel = Math.max(120, innerHeight * 0.22);
    const span = base.height + travel;
    const dur = Math.max(0.03, travel / span);
    const items = [];
    for (let i = 0; i < visible.length; i++) {
      const card = visible[i];
      if (card.open) continue;
      const r = card.getBoundingClientRect();
      const x0 = r.left - base.left;
      const slot = Number(card.dataset.slotIdx ?? i);
      const a = slot * 2.39996;
      let rawDx = Math.cos(a) * Math.min(18, 0.02 * base.width);
      if (x0 < 20 && rawDx < 0) rawDx = Math.abs(rawDx);
      if (base.width - x0 - r.width < 20 && rawDx > 0) rawDx = -Math.abs(rawDx);
      const dx = Math.max(-x0, Math.min(base.width - x0 - r.width, rawDx));
      const dy = 18 + 16 * Math.abs(Math.sin(a));
      const rot = (3.5 + 3.0 * Math.abs(Math.cos(a * 1.7))) * (Math.sin(a) >= 0 ? 1 : -1);
      const at = Math.max(0, Math.min(1 - dur, (r.top - base.top) / span));
      items.push({target: card, at, from: {x: dx, y: dy, rotation: rot, opacity: 0.78}});
    }
    if (!items.length) {st.refresh(); updateStyleIndex(); return;}
    gridOwner = gsap.context(() => {
      const tl = gsap.timeline({paused: true});
      tl.to({v: 0}, {v: 1, duration: 1, ease: 'none'}, 0);
      for (const item of items) {
        tl.fromTo(item.target, item.from, {x: 0, y: 0, rotation: 0, opacity: 1, duration: dur, ease: 'power2.out'}, item.at);
      }
      st.create({
        trigger: styleGrid, start: 'top 97%', end: 'bottom 75%',
        // The values are constants; recording 180 cards again on every refresh would cost 30 ms.
        animation: tl, scrub: true
      });
    });
    st.sort();
    st.refresh();
    updateStyleIndex();
  }
  function scheduleGridRebuild() {
    cancelAnimationFrame(gridRaf);
    gridRaf = requestAnimationFrame(rebuildGrid);
  }
  if (specimenSheet && 'ResizeObserver' in window) {
    let lastSheetW = specimenSheet.clientWidth;
    new ResizeObserver(() => {
      const w = specimenSheet.clientWidth;
      if (Math.abs(w - lastSheetW) > 2) {
        lastSheetW = w;
        scheduleGridRebuild();
      }
    }).observe(specimenSheet);
  }
  for (const button of sizeButtons) {
    button.addEventListener('click', () => {
      for (const b of sizeButtons) b.setAttribute('aria-pressed', String(b === button));
      styleStats.dataset.size = button.dataset.iconSize;
      scheduleGridRebuild();
    });
  }
  // Lenses: the same cards re-ordered under purpose or color headings; document order is the purpose lens.
  function setLens(lens) {
    if (!lensButtons.some(b => b.dataset.styleLens === lens)) return;
    const key = lens === 'color' ? 'oc' : 'op', rank = el => Number(el.dataset[key] ?? 1e6);
    styleGrid.dataset.lens = lens;
    for (const b of lensButtons) b.setAttribute('aria-pressed', String(b.dataset.styleLens === lens));
    styleGrid.append(...[...styleGrid.children].sort((a, b) => rank(a) - rank(b)));
    applySearch();
  }
  for (const button of lensButtons) {
    button.addEventListener('click', () => {
      if (button.getAttribute('aria-pressed') !== 'true') setLens(button.dataset.styleLens);
    });
  }
  // Search: substrings of patterns and labels, plus the file Orca itself would pick for a full name
  // (an exact file name first, then the longest suffix). A matching card shows the file that matched.
  const home = new Map(styleCards.map(card => {
    const row = card.querySelector('.style-row');
    return [card, {row, k: row.dataset.k, l: row.dataset.l, c: row.dataset.c, svg: row.querySelector('svg')}];
  }));
  const pillsOf = new Map(styleCards.map(card => [card, [...card.querySelectorAll('.style-pill')]]));
  // A pill answers to its own pattern and to the aliases that share its icon.
  const namesOf = new Map([...pillsOf.values()].flat().map(pill => [pill, [
    {k: pill.dataset.k.toLowerCase(), exact: pill.dataset.t === 'n'},
    ...(pill.dataset.a?.split(' ') || []).map(a => ({k: a.replace('*', ''), exact: !a.startsWith('*')})),
  ]]));
  function orcaPick(q) {
    let best = null, size = 0;
    for (const [pill, names] of namesOf) {
      for (const {k, exact} of names) {
        if (exact) {if (k === q) return {pill, k};}
        else if (q.length > k.length && q.endsWith(k) && k.length > size) {best = {pill, k}; size = k.length;}
      }
    }
    return best;
  }
  function showRow(card, pill, k) {
    const h = home.get(card), src = pill ? {k, l: pill.dataset.l, c: pill.dataset.c, svg: pill.querySelector('svg')} : h;
    if (h.row.dataset.k === src.k) return;
    Object.assign(h.row.dataset, {k: src.k, l: src.l, c: src.c});
    h.row.querySelector('svg').replaceWith(src.svg.cloneNode(true));
    h.row.querySelector('code').textContent = src.k;
    h.row.querySelector('.style-label').textContent = src.l;
  }
  function applySearch() {
    const raw = searchInput.value.trim(), q = raw.toLowerCase(), lens = styleGrid.dataset.lens;
    const pick = q ? orcaPick(q) : null;
    let families = 0, files = 0;
    for (const card of styleCards) {
      const named = p => p === pick?.pill ? pick.k : namesOf.get(p).find(({k}) => k.includes(q))?.k;
      const hits = q ? pillsOf.get(card).filter(p => named(p) || p.dataset.l.toLowerCase().includes(q)) : [];
      for (const pill of pillsOf.get(card)) pill.classList.toggle('is-match', hits.includes(pill));
      card.hidden = !!q && !hits.length;
      const shown = hits.find(p => p === pick?.pill) || hits.find(p => p.dataset.k === home.get(card).k) || hits[0];
      showRow(card, shown, shown && (named(shown) || shown.dataset.k));
      if (hits.length) {families++; files += hits.length;}
    }
    const attr = lens === 'color' ? 'hue' : 'purpose';
    styleGrid.toggleAttribute('data-searching', !!q);
    for (const h of sectionHeads) {
      h.hidden = h.dataset.lensFor !== lens || (!!q && !styleCards.some(c => !c.hidden && c.dataset[attr] === h.dataset.key));
    }
    for (const nav of indexNavs) nav.hidden = !!q || nav.dataset.lensFor !== lens;
    resultLine.hidden = !families;
    resultLine.textContent = families ? resultLine.dataset.text.replace('{n}', families).replace('{f}', files) : '';
    emptyLine.hidden = !q || !!families;
    const note = emptyLine.querySelector('span');
    note.textContent = emptyLine.hidden ? '' : note.dataset.text.replace('{q}', raw);
    syncMobileFold();
    scheduleGridRebuild();
  }
  searchInput.addEventListener('input', applySearch);
  searchInput.addEventListener('search', applySearch);
  for (const el of [lensButtons[0].parentElement, searchInput.parentElement]) el.hidden = false;
  for (const card of styleCards) {
    card.addEventListener('toggle', () => {
      if (card.open) {card.style.removeProperty('transform'); card.style.removeProperty('opacity');}
      scheduleGridRebuild();
    });
  }
  document.querySelectorAll('details[id]').forEach(d => {
    d.addEventListener('toggle', () => window.ScrollTrigger?.refresh());
  });

  let loupeWords;
  function setupLoupe(sheet) {
    const loupe = $('#loupe'), toggle = $('#loupe-toggle'), hint = $('.loupe-hint'), close = $('.loupe-close');
    const toggles = [...sheet.querySelectorAll('[data-loupe-toggle]')];
    const coarse = matchMedia('(hover: none), (max-width: 700px)');
    const separator = ' · ';
    let on = false, pinned, active, target, hideTimer, announcement, raf;
    function clearActive() {
      if (!active) return;
      active.classList.remove('is-kbd-active');
      active.setAttribute('aria-selected', 'false');
      active.parentElement.removeAttribute('aria-activedescendant');
      active = null;
    }
    function unpin() {
      pinned?.classList.remove('is-pinned');
      pinned = null;
    }
    function hide(reset = false) {
      if (pinned && !reset) return;
      clearTimeout(hideTimer);
      clearTimeout(announcement);
      cancelAnimationFrame(raf);
      if (reset) {unpin(); clearActive();}
      target = null;
      loupe.dataset.state = 'hidden';
      loupe.setAttribute('aria-hidden', 'true');
    }
    function syncLayout() {
      loupe.dataset.layout = coarse.matches ? 'dock' : 'float';
      sheet.toggleAttribute('data-loupe-dock', on && coarse.matches);
      close.hidden = !coarse.matches;
      scheduleGridRebuild();
    }
    function labelLoupe() {
      for (const btn of toggles) {
        const text = on ? btn.dataset.labelOff : btn.dataset.labelOn;
        if (!text) continue;
        btn.title = text;
        if (btn.classList.contains('style-index-loupe')) btn.setAttribute('aria-label', text);
      }
    }
    function setEnabled(value) {
      on = value;
      for (const btn of toggles) btn.setAttribute('aria-pressed', String(on));
      labelLoupe();
      sheet.toggleAttribute('data-loupe', on);
      hint.hidden = !on;
      if (!on) hide(true);
      syncLayout();
    }
    function dismiss() {
      setEnabled(false);
      toggle.focus({preventScroll:true});
    }
    for (const btn of toggles) btn.addEventListener('click', () => setEnabled(!on));
    close.addEventListener('click', dismiss);
    coarse.addEventListener('change', () => {hide(true); syncLayout();});
    labelLoupe();
    syncLayout();

    loupeWords = () => {labelLoupe(); if (target) show(target);};
    function position() {
      if (!target || coarse.matches) return;
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => {
        const b = target.querySelector('svg').getBoundingClientRect();
        const cx = b.left + b.width / 2, cy = b.top + b.height / 2;
        let lx = cx + 88, ly = cy - 88;
        const flip = [];
        if (lx + 84 - 12 + 220 > innerWidth - 8) {lx = cx - 88; flip.push('x');}
        if (ly - 84 < 68 + 8) {ly = cy + 88; flip.push('y');}
        loupe.style.setProperty('--lx', lx + 'px');
        loupe.style.setProperty('--ly', ly + 'px');
        if (flip.length) loupe.dataset.flip = flip.join(' ');
        else delete loupe.dataset.flip;
      });
    }
    window.addEventListener('scroll', position, {passive:true});
    window.addEventListener('resize', position, {passive:true});
    function show(t) {
      if (!on || !t) return;
      clearTimeout(hideTimer);
      clearTimeout(announcement);
      target = t;
      const mark = t.querySelector('svg');
      function clone(px) {
        const icon = mark.cloneNode(true);
        icon.setAttribute('width', px);
        icon.setAttribute('height', px);
        return icon;
      }
      $('.loupe-specimen').replaceChildren(clone(coarse.matches ? 56 : 64));
      for (const tile of loupe.querySelectorAll('.lt-tile')) tile.replaceChildren(clone(tile.dataset.px));
      const {k, l, c} = t.dataset;
      const card = t.closest('.style-card'), {n, f} = card?.dataset || {};
      $('.loupe-pattern').textContent = k;
      $('.loupe-label').textContent = l;
      const meta = $('.loupe-meta');
      meta.replaceChildren();
      for (const text of [c, f, n > 1 && loupe.dataset.files.replace('{n}', n)].filter(Boolean)) {
        const span = document.createElement('span');
        span.textContent = text;
        if (meta.childNodes.length) meta.append(separator);
        meta.append(span);
      }
      const others = card ? [...card.querySelectorAll('.style-pill')].map(p => p.dataset.k).filter(key => key !== k) : [];
      $('.loupe-also').textContent = others.slice(0, 6).join(' ') + (others.length > 6 ? ' +' + (others.length - 6) : '');
      loupe.dataset.state = 'shown';
      loupe.setAttribute('aria-hidden', String(!coarse.matches));
      position();
      announcement = setTimeout(() => {
        const fmt = n > 1 ? loupe.dataset.announce : loupe.dataset.announceSingle;
        announcer.textContent = card ? fmt.replace('{label}', l).replace('{pattern}', k).replace('{n}', n) : l;
      }, 300);
    }
    sheet.addEventListener('pointerover', event => {
      if (!pinned && !coarse.matches) show(event.target.closest('[data-k]'));
    });
    sheet.addEventListener('pointerout', event => {
      if (!on || pinned || coarse.matches || event.relatedTarget?.closest?.('[data-k]')) return;
      clearTimeout(hideTimer);
      hideTimer = setTimeout(() => hide(), 80);
    });
    document.addEventListener('click', event => {
      if (!on || loupe.contains(event.target) || event.target.closest('[data-loupe-toggle]')) return;
      const t = event.target.closest('[data-k]') || event.target.closest('summary')?.querySelector('.style-row');
      const same = t && t === pinned;
      unpin();
      if (!t || !sheet.contains(t) || same) {hide(true); return;}
      if (t.matches('.style-pill')) {
        pinned = t;
        pinned.classList.add('is-pinned');
      }
      show(t);
    });
    function selectPill(pill) {
      clearActive();
      unpin();
      active = pill;
      pill.classList.add('is-kbd-active');
      pill.setAttribute('aria-selected', 'true');
      pill.parentElement.setAttribute('aria-activedescendant', pill.id);
      pill.scrollIntoView({block:'nearest', behavior:'instant'});
      show(pill);
    }
    sheet.addEventListener('focusin', event => {
      const summary = event.target.closest('.style-card summary');
      if (summary && !pinned) show(summary.querySelector('.style-row'));
    });
    sheet.addEventListener('focusout', event => {
      if (event.target.matches('.style-pills')) clearActive();
      if (!coarse.matches && !pinned && !sheet.contains(event.relatedTarget)) hide();
    });
    sheet.addEventListener('keydown', event => {
      const summary = event.target.closest('.style-card[open] summary');
      if (summary && event.key === 'ArrowDown') {
        event.preventDefault();
        const list = summary.parentElement.querySelector('.style-pills');
        list.focus({preventScroll:true});
        selectPill(list.firstElementChild);
        return;
      }
      const list = event.target.closest('.style-pills');
      if (!list) return;
      const pills = [...list.children], i = pills.indexOf(active);
      const idx = {ArrowDown:i+1, ArrowRight:i+1, ArrowLeft:i-1, ArrowUp:i-1, Home:0, End:pills.length-1}[event.key];
      if (idx === undefined) return;
      event.preventDefault();
      selectPill(pills[clamp(idx, 0, pills.length - 1)]);
    });
    document.addEventListener('keydown', event => {
      if (event.key !== 'Escape' || (!target && !active && !pinned)) return;
      const summary = active?.closest('.style-card').querySelector('summary');
      if (on && coarse.matches) dismiss();
      else {
        summary?.focus({preventScroll:true});
        hide(true);
      }
    });
  }
  setupLoupe(specimenSheet);

  // Full-Width Origami Fold Gates (scroll-drawn crease + blind emboss)
  const gates = [...document.querySelectorAll('.fold-gate')];
  const gateStates = [];
  function applyGateProgress(st, p) {
    const clamped = Math.max(0, Math.min(1, p));
    const drawOff = st.len * (1 - clamped);
    st.gatePath.style.strokeDashoffset = drawOff.toFixed(2);
    if (st.trailPath && st.hasTrail) st.trailPath.style.strokeDashoffset = drawOff.toFixed(2);
    st.gateHi.style.opacity = (Math.max(0, Math.min(1, (clamped - 0.34) / 0.24)) * 0.65).toFixed(3);
    st.gate.style.setProperty('--fold', clamped.toFixed(3));
    if (st.emboss) {
      const ep = Math.max(0, Math.min(1, (clamped - 0.25) / 0.58));
      st.emboss.style.opacity = (0.18 + 0.82 * ep).toFixed(3);
      st.emboss.style.transform = `translateY(calc(-50% + ${((1 - ep) * 26).toFixed(1)}px))`;
    }
    const atLen = st.len * clamped;
    const pt = st.gatePath.getPointAtLength(atLen);
    const pt2 = st.gatePath.getPointAtLength(Math.min(st.len, atLen + 2));
    const pt1 = st.gatePath.getPointAtLength(Math.max(0, atLen - 2));
    const ang = Math.atan2(pt2.y - pt1.y, pt2.x - pt1.x) * 180 / Math.PI;
    const vis = clamped > 0.02 && clamped < 0.99;
    const onTrail = st.hasTrail && pt.y > st.B;
    const xform = `translate(${pt.x.toFixed(1)},${pt.y.toFixed(1)}) rotate(${ang.toFixed(1)})`;
    st.gateArrow.setAttribute('transform', xform);
    st.gateArrow.style.opacity = vis && !onTrail ? '0.95' : '0';
    if (st.trailArrow) {
      st.trailArrow.setAttribute('transform', xform);
      st.trailArrow.style.opacity = vis && onTrail ? '0.95' : '0';
    }
  }
  function layoutGates() {
    for (const st of gateStates) {
      const W = Math.max(320, st.gate.clientWidth || innerWidth);
      const B = Math.max(110, st.gate.clientHeight || 280);
      const fromEl = st.gate.dataset.from ? document.querySelector(st.gate.dataset.from) : null;
      const toEl = st.gate.dataset.to ? document.querySelector(st.gate.dataset.to) : null;
      const gateLeft = flowLeft(st.gate), gateTop = flowTop(st.gate);
      const g = innerWidth < 700 ? 18 : 40;
      const clampX = v => Math.max(g, Math.min(W - g, v));
      let x0 = W * 0.5, x1 = W * 0.25;
      if (fromEl) x0 = clampX(flowLeft(fromEl) + fromEl.offsetWidth * 0.5 - gateLeft);
      if (toEl) x1 = clampX(flowLeft(toEl) - gateLeft - 14);
      let H = B + 44;
      if (toEl) {
        const dy = flowTop(toEl) - gateTop - 8;
        if (dy > B + 8 && dy < B + 260) H = dy;
      }
      const s = Number(st.gate.dataset.dir) || 1;
      const spanX = x0 - x1;
      const cx1 = clampX(x0 + s * Math.min(0.08 * W, 96));
      const cy1 = 0.44 * H;
      const cx2 = clampX(x1 + Math.sign(spanX || 1) * Math.min(Math.abs(spanX) * 0.36 + 24, 0.14 * W));
      const cy2 = 0.52 * H;
      const d = `M ${x0.toFixed(1)},0 C ${cx1.toFixed(1)},${cy1.toFixed(1)} ${cx2.toFixed(1)},${cy2.toFixed(1)} ${x1.toFixed(1)},${H.toFixed(1)}`;
      const yc = x => s === 1 ? B * (1 - x / W) : B * x / W;
      const bezX = t => (1 - t) ** 3 * x0 + 3 * (1 - t) ** 2 * t * cx1 + 3 * (1 - t) * t ** 2 * cx2 + t ** 3 * x1;
      const bezY = t => 3 * (1 - t) ** 2 * t * cy1 + 3 * (1 - t) * t ** 2 * cy2 + t ** 3 * H;
      let lo = 0, hi = 1;
      for (let i = 0; i < 14; i++) {
        const mid = (lo + hi) / 2;
        if (bezY(mid) < yc(bezX(mid))) lo = mid; else hi = mid;
      }
      const mx = bezX((lo + hi) / 2);
      const halfSpan = Math.min(0.11 * W, 110);
      const hiX0 = clampX(mx - halfSpan), hiX1 = clampX(mx + halfSpan);
      const hiD = `M ${hiX0.toFixed(1)},${yc(hiX0).toFixed(1)} L ${hiX1.toFixed(1)},${yc(hiX1).toFixed(1)}`;
      st.B = B;
      st.gateSvg.setAttribute('viewBox', `0 0 ${W} ${B}`);
      st.gatePath.setAttribute('d', d);
      st.gateHi.setAttribute('d', hiD);
      const L = Math.max(1, st.gatePath.getTotalLength());
      st.len = L;
      st.gatePath.style.strokeDasharray = `${L.toFixed(2)} ${(L + 4).toFixed(2)}`;
      st.hasTrail = Boolean(st.trailSvg && H > B + 2);
      if (st.trailSvg && st.trailPath) {
        if (st.hasTrail) {
          const tH = Math.ceil(H - B + 2);
          st.trailSvg.style.display = 'block';
          st.trailSvg.style.width = `${W}px`;
          st.trailSvg.style.height = `${tH}px`;
          st.trailSvg.setAttribute('viewBox', `0 ${B} ${W} ${tH}`);
          st.trailPath.setAttribute('d', d);
          st.trailPath.style.strokeDasharray = `${L.toFixed(2)} ${(L + 4).toFixed(2)}`;
        } else {
          st.trailSvg.style.display = 'none';
        }
      }
      applyGateProgress(st, st.static ? 1 : st.proxy.p);
    }
  }
  for (const gate of gates) {
    const gateSvg = gate.querySelector('.gate-svg');
    const gatePath = gate.querySelector('.gate-path');
    const gateHi = gate.querySelector('.gate-hi');
    const gateArrow = gate.querySelector('.gate-arrow');
    const emboss = gate.querySelector('.gate-emboss');
    const trailSvg = document.querySelector(`.gate-trail[data-trail-for="${gate.dataset.gate}"]`);
    const trailPath = trailSvg?.querySelector('.gate-path') || null;
    const trailArrow = trailSvg?.querySelector('.gate-arrow') || null;
    if (!gateSvg || !gatePath || !gateHi || !gateArrow) continue;
    const arrowShape = 'M -7,-4.5 L 2,0 L -7,4.5';
    gateArrow.setAttribute('d', arrowShape);
    if (trailArrow) trailArrow.setAttribute('d', arrowShape);
    gateStates.push({
      gate, gateSvg, gatePath, gateHi, gateArrow, emboss,
      trailSvg, trailPath, trailArrow, B: 240, len: 100, hasTrail: false, static: true
    });
  }
  layoutGates();

  // Unified Scroll Choreography (100% Reversible, Zero clearProps)
  const craftStage = document.querySelector('.craft-stage');
  const craftLayers = craftStage ? [...craftStage.querySelectorAll('.craft-layer')] : [];
  if (window.gsap && window.ScrollTrigger) {
    gsap.registerPlugin(ScrollTrigger);
    ScrollTrigger.config({ignoreMobileResize: true});

    // 1. Focus Lens pin (refreshPriority: 10 so downstream triggers always measure after pin)
    if (focusStory && focusTl) {
      const focusTrail = focusStory.querySelector('.gate-trail[data-trail-for="focus"]');
      const syncFocusTrail = self => {
        if (focusTrail) focusTrail.style.opacity = String(clamp(1 - self.progress / 0.04, 0, 1));
      };
      gsap.matchMedia().add('(min-width: 960px) and (min-height: 680px) and (prefers-reduced-motion: no-preference)', () => {
        focusTrigger = ScrollTrigger.create({
          trigger: '#focus-story', start: 'top 68px',
          end: () => '+=' + Math.min(innerHeight * 2.2, 2000),
          pin: true, pinSpacing: true, anticipatePin: 1, scrub: 0.45,
          refreshPriority: 10, animation: focusTl, invalidateOnRefresh: true,
          onUpdate: syncFocusTrail, onRefresh: syncFocusTrail
        });
        return () => {focusTrigger?.kill(true); focusTrigger = null; focusTrail?.style.removeProperty('opacity');};
      });
    }

    // 2. Hero, Chapter Headings, Underlines, Gates, Craft Stack & Cinnabar Seal
    gsap.matchMedia().add('(prefers-reduced-motion: no-preference)', () => {
      if (navigator.connection?.saveData) return;
      const items = [];

      if (!scrubStopped) {
        const progress = {p:0};
        plate.setAttribute('data-scrub', '');
        // Keep the initial controls at rest until the plate reaches the viewport.
        entryObserver = new IntersectionObserver(([entry]) => {
          if (!entry.isIntersecting || scrubStopped || userMoved) return;
          if (!progress.p) {arrived = 0; setCrease(rest());}
          entryObserver.disconnect();
        });
        entryObserver.observe(panel);
        scrub = gsap.to(progress, {
          p:1, ease:'none',
          onUpdate:() => {
            if (scrubStopped || userMoved) return;
            plate.toggleAttribute('data-scrub', progress.p < 1);
            arrived = progress.p;
            setCrease(rest());
          },
          scrollTrigger:{trigger:'.plate-frame', start:'top 85%', end:'top 35%', scrub:0.45}
        });
      }

      // Hero gentle desk lift out
      const heroCopy = document.querySelector('.hero-copy');
      const heroSheets = document.querySelector('.hero-sheets');
      if (heroCopy && heroSheets) {
        items.push(gsap.fromTo(heroCopy, {y: 0}, {y: -16, ease: 'none',
          scrollTrigger: {trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true, invalidateOnRefresh: true}}));
        items.push(gsap.fromTo(heroSheets, {y: 0}, {y: -26, ease: 'none',
          scrollTrigger: {trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true, invalidateOnRefresh: true}}));
      }

      // Origami Fold Gates scrubbed
      for (const st of gateStates) {
        st.static = false;
        applyGateProgress(st, 0);
        // A refresh moves the scrubbed value without calling onUpdate, so layoutGates() reads it here as well.
        st.proxy = {p: 0};
        items.push(gsap.to(st.proxy, {
          p: 1, ease: 'none',
          onUpdate: () => applyGateProgress(st, st.proxy.p),
          scrollTrigger: {trigger: st.gate, start: 'top 88%', end: 'bottom 28%', scrub: true, invalidateOnRefresh: true}
        }));
      }

      // Progressive reversible chapter titles
      for (const head of document.querySelectorAll('.focus-title-col,.specimens .section-heading,.craft-copy,.showcase-heading,.install-intro')) {
        const children = [...head.querySelectorAll('.eyebrow,h2,p:not(.eyebrow)')].slice(0, 3);
        if (!children.length) continue;
        const tl = gsap.timeline({scrollTrigger: {trigger: head, start: 'top 93%', end: 'top 52%', scrub: true, invalidateOnRefresh: true}});
        children.forEach((el, idx) => {
          tl.fromTo(el, {y: 22 + idx * 4, opacity: 0.25}, {y: 0, opacity: 1, duration: 0.6, ease: 'power1.out'}, idx * 0.14);
        });
        items.push(tl);
      }

      // Progressive brush underlines (--u)
      for (const em of document.querySelectorAll('.ink-em')) {
        items.push(gsap.fromTo(em, {'--u': '0%'}, {'--u': '100%', ease: 'none',
          scrollTrigger: {trigger: em.closest('h2') || em, start: 'top 90%', end: 'top 54%', scrub: true, invalidateOnRefresh: true}
        }));
      }

      // Craft bento cards & live type-specimen ink lines
      for (const card of document.querySelectorAll('.craft-card')) {
        items.push(gsap.fromTo(card, {y: 24, opacity: 0.45}, {y: 0, opacity: 1, ease: 'power1.out',
          scrollTrigger: {trigger: card, start: 'top 94%', end: 'top 58%', scrub: true, invalidateOnRefresh: true}
        }));
      }
      const typeLines = [...document.querySelectorAll('.craft-type-card .ink-line')];
      if (typeLines.length) {
        items.push(gsap.fromTo(typeLines,
          {clipPath: 'inset(0 100% 0 0)'},
          {clipPath: 'inset(0 0% 0 0)', stagger: 0.14, ease: 'power1.out',
            scrollTrigger: {trigger: '.type-specimen', start: 'top 88%', end: 'top 46%', scrub: true, invalidateOnRefresh: true}
          }
        ));
      }

      // Craft 4-layer pure-data HTML card stack
      if (craftLayers.length === 4) {
        const stackTl = gsap.timeline({
          scrollTrigger: {trigger: '.craft-stage', start: 'top 92%', end: 'top 34%', scrub: true, invalidateOnRefresh: true}
        });
        craftLayers.forEach((layer, i) => {
          stackTl.fromTo(layer,
            {x: 14, y: -24, scale: 0.96, opacity: 0.2, transformOrigin: 'center center'},
            {x: 0, y: 0, scale: 1, opacity: 1, duration: 0.44, ease: 'power2.out'},
            i * 0.22
          );
        });
        items.push(stackTl);
      }

      // Install Cinnabar Seal stamp (clamped end so it settles cleanly before page bottom)
      const seal = document.querySelector('.paper-seal');
      const installBand = document.querySelector('#install');
      if (seal && installBand) {
        items.push(gsap.fromTo(seal,
          {scale: 1.28, rotation: -11, opacity: 0.25},
          {scale: 1, rotation: -4, opacity: 0.9, ease: 'power2.out',
            scrollTrigger: {
              trigger: installBand,
              start: 'top 84%',
              end: () => Math.max(flowTop(installBand) - innerHeight * 0.4, Math.min(ScrollTrigger.maxScroll(window) - 2, flowTop(installBand) + 90)),
              scrub: true, invalidateOnRefresh: true
            }
          }
        ));
      }

      return () => {
        entryObserver?.disconnect();
        items.forEach(item => {item.scrollTrigger?.kill(); item.kill?.();});
        for (const st of gateStates) {st.static = true; applyGateProgress(st, 1);}
        craftLayers.forEach(el => gsap.set(el, {clearProps: 'all'}));
      };
    });

    ScrollTrigger.addEventListener('refresh', layoutGates);
    scheduleGridRebuild();
  }

  // Bamboo · the sprigs sway by themselves (CSS). Here they lean away from the pointer, rustle when clicked, and now and
  // then let go of a leaf. Everything moved is a finished picture: translate, rotate and opacity only.
  const sprigs = [...document.querySelectorAll('.bamboo-sprig')];
  if (sprigs.length) {
    const REACH = 220, near = new Set(), finePointer = matchMedia('(hover: hover) and (pointer: fine)');
    const shed = sprigs.filter(el => el.querySelector('[href^="#sprig-leaf"]')).map(el => el.firstElementChild);
    const between = (a, b) => a + Math.random() * (b - a);
    let pointer = null, leanRaf = 0;
    const lean = (el, x = 0, y = 0, turn = 0) => {
      const leaning = !!(x || y || turn);
      if (!leaning && !el.classList.contains('is-leaning')) return;
      el.classList.toggle('is-leaning', leaning);
      el.style.translate = leaning ? `${x.toFixed(1)}px ${y.toFixed(1)}px` : '';
      el.style.rotate = leaning ? `${turn.toFixed(2)}deg` : '';
    };
    const leanAway = () => {
      leanRaf = 0;
      const beds = new Map();
      const poses = [...near].map(el => {
        if (!pointer) return [el];
        // Where the sprig hangs at rest: its own movement must not feed back into the distance.
        const bed = el.parentElement;
        if (!beds.has(bed)) beds.set(bed, bed.getBoundingClientRect());
        const {left, top} = beds.get(bed), w = el.offsetWidth, h = el.offsetHeight;
        const [rx, ry] = el.style.getPropertyValue('--root').split(' ').map(v => parseFloat(v) / 100);
        const cx = left + el.offsetLeft + w / 2, cy = top + el.offsetTop + h / 2;
        const dx = cx - pointer.x, dy = cy - pointer.y, far = Math.hypot(dx, dy) || 1;
        const push = Math.max(0, 1 - far / (REACH + w / 4)) ** 1.4;
        if (push < .004) return [el];
        // The free end swings to whichever side of the twig the pointer is not on.
        const ax = w * (.5 - rx), ay = h * (.5 - ry), side = (ay * dx - ax * dy) / (Math.hypot(ax, ay) * far || 1);
        return [el, dx / far * 11 * push, dy / far * 9 * push, clamp(-side * 11, -8, 8) * push];
      });
      for (const pose of poses) lean(...pose);
    };
    const askLean = at => {
      pointer = at;
      if (!leanRaf && finePointer.matches && !reducedMotion.matches) leanRaf = requestAnimationFrame(leanAway);
    };
    addEventListener('pointermove', event => {if (event.pointerType !== 'touch') askLean({x: event.clientX, y: event.clientY});}, {passive: true});
    root.addEventListener('pointerleave', () => askLean(null));
    addEventListener('blur', () => askLean(null));

    const sight = new IntersectionObserver(entries => {
      for (const {target, isIntersecting} of entries) {
        target.classList.toggle('is-near', isIntersecting);
        if (isIntersecting) near.add(target);
        else {near.delete(target); lean(target);}
      }
    }, {rootMargin: '20% 0px'});
    sprigs.forEach(el => sight.observe(el));

    // A falling leaf rocks like a pendulum and drifts off its line; it lands in the paper, behind the words.
    const ground = document.createElement('div');
    ground.className = 'bamboo-fall';
    ground.setAttribute('aria-hidden', 'true');
    document.querySelector('main').prepend(ground);
    const letGo = (x, y, {time, drop, ink}) => {
      if (!shed.length || ground.childElementCount > 11) return;
      const leaf = shed[Math.floor(Math.random() * shed.length)].cloneNode(true), bed = ground.getBoundingClientRect();
      const size = between(36, 54), way = Math.random() < .5 ? -1 : 1, drift = way * between(24, 70), swing = between(12, 22);
      const start = between(0, 6.28), beats = time / 2300, turn = between(-40, 40), spin = way * between(20, 70), STEPS = 36;
      leaf.style.cssText = `width:${size}px;left:${x - bed.left - size / 2}px;top:${y - bed.top}px`;
      ground.append(leaf);
      leaf.animate(Array.from({length: STEPS + 1}, (_, k) => {
        const t = k / STEPS, beat = start + t * beats * 6.28;
        return {
          transform: `translate(${(drift * t + swing * (Math.sin(beat) - Math.sin(start))).toFixed(1)}px,${(drop * t ** 1.2).toFixed(1)}px) ` +
            `rotate(${(turn + spin * t + 20 * Math.cos(beat)).toFixed(1)}deg) scaleY(${(.8 + .2 * Math.cos(beat * 2)).toFixed(3)})`,
          opacity: (ink * Math.min(1, t * 12) * Math.min(1, (1 - t) * 3.6)).toFixed(3)
        };
      }), {duration: time}).onfinish = () => leaf.remove();
    };
    const wash = () => +getComputedStyle(root).getPropertyValue('--wash');
    const rustle = el => {
      const rest = parseFloat(el.style.rotate) || 0, from = parseFloat(getComputedStyle(el).rotate) || 0;
      el.animate([from, rest - 5.4, rest + 3.8, rest - 2.4, rest + 1.2, rest - .5, rest].map(deg => ({rotate: deg + 'deg', easing: 'ease-in-out'})), 1050);
    };
    addEventListener('click', event => {
      const {clientX: x, clientY: y, target} = event;
      if (reducedMotion.matches || sweep || hopping || !(x || y) || target.closest?.('a,button,input,select,textarea,label,summary,img,dialog,[role],[tabindex]')) return;
      const hit = [...near].filter(el => {
        const box = el.getBoundingClientRect();
        return x > box.left && x < box.right && y > box.top && y < box.bottom;
      });
      hit.forEach(rustle);
      if (hit.length) for (let n = 0; n < 3; n++) letGo(x + between(-26, 26), y + between(-14, 10), {time: between(2600, 3800), drop: between(110, 190), ink: wash() * between(.8, 1)});
    });
    let ambient = 0;
    const breathe = () => {
      clearTimeout(ambient);
      if (reducedMotion.matches || navigator.connection?.saveData) return;
      ambient = setTimeout(() => {
        const boxes = document.hidden ? [] : [...near].map(el => el.getBoundingClientRect()).filter(box => box.top > 0 && box.bottom < innerHeight * .8);
        if (boxes.length) {
          const box = boxes[Math.floor(Math.random() * boxes.length)];
          letGo(box.left + box.width * between(.3, .7), box.top + box.height * between(.4, .7), {time: between(6200, 8200), drop: between(220, 340), ink: wash() * between(.7, .95)});
        }
        breathe();
      }, between(5200, 8600));
    };
    breathe();
    reducedMotion.addEventListener('change', event => {
      if (event.matches) {near.forEach(el => lean(el)); ground.replaceChildren();}
      breathe();
    });
  }

  reducedMotion.addEventListener('change', event => {
    gridOwner?.revert();
    gridOwner = null;
    scheduleGridRebuild();
    if (event.matches) {
      activeSweep?.finish();
      arrived = 1;
      plate.removeAttribute('data-scrub');
      if (!userMoved) setCrease(rest());
      clearGridInline();
      craftLayers.forEach(el => {el.style.removeProperty('transform'); el.style.removeProperty('opacity');});
      for (const st of gateStates) {st.static = true; applyGateProgress(st, 1);}
      document.querySelectorAll('.ink-em').forEach(el => el.style.removeProperty('--u'));
      document.querySelectorAll('.craft-type-card .ink-line').forEach(el => el.style.removeProperty('clip-path'));
    } else {
      layoutGates();
      window.ScrollTrigger?.refresh();
    }
  });

  const onFontsSettled = () => {
    moveFocusInk(); fitLens(); updateNavState(); layoutGates();
    scheduleGridRebuild();
  };
  document.fonts?.ready?.then(onFontsSettled).catch(() => {});
  document.fonts?.addEventListener?.('loadingdone', onFontsSettled);
  window.addEventListener('pageshow', event => {if (event.persisted) scheduleGridRebuild();});
  const warmPaperTextures = () => {
    if (navigator.connection?.saveData) return;
    for (const src of ['assets/site-paper-light.png', 'assets/site-paper-dark.png']) {
      const img = new Image();
      img.src = src;
      img.decode?.().catch(() => {});
    }
  };
  if (document.readyState === 'complete') warmPaperTextures();
  else window.addEventListener('load', warmPaperTextures, {once: true});

  // Honest GitHub Stars refresh (session-cached; keeps offline build-time snapshot)
  const starBadge = document.querySelector('[data-gh-stars]');
  let stars = null, stats = null;
  function showStars() {if (stars !== null) starBadge.textContent = stars.toLocaleString(root.lang);}
  function showStats() {
    if (!stats) return;
    for (const block of document.querySelectorAll('[data-install-stats]')) {
      const time = block.querySelector('time');
      if (stats.date < new Date(time.dateTime)) continue;
      block.querySelector('[data-install-count]').textContent = stats.installs.toLocaleString(root.lang);
      time.dateTime = stats.date.toISOString();
      time.textContent = stats.date.toLocaleDateString(root.lang, {timeZone:'UTC',year:'numeric',month:'short',day:'numeric'});
      block.hidden = false;
    }
  }
  let cached = null;
  try {cached = JSON.parse(sessionStorage.getItem('claude-paper-gh-stars'));} catch {}
  if (cached && Number.isSafeInteger(cached.stars) && Date.now() - cached.at < 3600000) {
    stars = cached.stars;
    showStars();
  } else if (!navigator.connection?.saveData) {
    fetch('https://api.github.com/repos/GongXLiang/Claude-paper', {headers:{Accept:'application/vnd.github+json'}})
      .then(r => {if (!r.ok) throw new Error('Stars unavailable'); return r.json();})
      .then(d => {
        if (!Number.isSafeInteger(d.stargazers_count) || d.stargazers_count < 0) return;
        stars = d.stargazers_count;
        showStars();
        try {sessionStorage.setItem('claude-paper-gh-stars', JSON.stringify({stars, at:Date.now()}));} catch {}
      }).catch(() => {});
  }
  fetch('install-stats.json', {cache:'no-cache'}).then(response => {
    if (!response.ok) throw new Error('Stats unavailable'); return response.json();
  }).then(data => {
    const date = new Date(data.generatedAt);
    if (data.schemaVersion !== 1 || data.plugin !== 'gongxliang.claude-paper' || !Number.isSafeInteger(data.installs) || data.installs < 0 || !Number.isFinite(+date) || +date > Date.now() + 86400000) return;
    stats = {date, installs:data.installs};
    showStats();
  }).catch(() => {});

  restoreHop();

  const dialog = document.querySelector('#lightbox');
  if (typeof dialog.showModal !== 'function') return;
  let opener, lightboxSide, lightboxSolo = null, lightboxSequence = 0, closingTimer;
  const dialogImage = dialog.querySelector('img');
  const zoom = document.querySelector('#zoom-preview');
  const imageArea = dialogImage.parentElement;
  function setDetail(enabled) {
    dialog.classList.toggle('detail', enabled);
    zoom.textContent = enabled ? zoom.dataset.fit : zoom.dataset.detail;
    const focusLeft = lightboxSolo ? imageArea.scrollWidth * .15 : (rendered.dataset.scene === 'files' ? imageArea.scrollWidth : imageArea.scrollWidth * .15);
    imageArea.scrollLeft = enabled ? focusLeft : 0;
    imageArea.scrollTop = 0;
  }
  zoom.addEventListener('click', () => setDetail(!dialog.classList.contains('detail')));
  const previous = document.querySelector('#previous-preview'), next = document.querySelector('#next-preview');
  function showSolo(anchor) {
    const id = ++lightboxSequence;
    const full = anchor.href;
    const thumb = anchor.querySelector('img') || anchor.closest('figure')?.querySelector('img');
    const caption = anchor.dataset.caption || thumb?.alt || '';
    dialogImage.src = thumb?.currentSrc || thumb?.src || full;
    dialogImage.alt = caption;
    dialog.querySelector('p').textContent = caption;
    $('#original-preview').href = full;
    const large = new Image();
    large.src = full;
    decode(large).then(() => {
      if (id === lightboxSequence && dialog.open) dialogImage.src = full;
    }).catch(() => {});
  }
  function showLarge() {
    const id = ++lightboxSequence;
    const spec = specFor(rendered);
    const source = lightboxSide === 'light' ? day : night;
    const full = spec[lightboxSide + 'Full'];
    dialogImage.src = source.currentSrc || source.src;
    dialogImage.alt = spec.alt;
    dialog.querySelector('p').textContent = spec.alt;
    $('#original-preview').href = full;
    const large = new Image();
    large.src = full;
    decode(large).then(() => {
      if (id === lightboxSequence && dialog.open) dialogImage.src = full;
    }).catch(() => {});
  }
  function closeDialog() {
    if (!dialog.open || dialog.classList.contains('is-closing')) return;
    dialog.classList.add('is-closing');
    closingTimer = setTimeout(() => dialog.close(), duration(140));
  }
  for (const anchor of document.querySelectorAll('[data-lightbox]')) anchor.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    opener = anchor;
    if (anchor.hasAttribute('data-lightbox-solo')) {
      lightboxSolo = anchor;
      lightboxSide = null;
      previous.hidden = next.hidden = true;
    } else {
      lightboxSolo = null;
      lightboxSide = anchor.dataset.side || dominantSide();
      previous.hidden = next.hidden = false;
    }
    activeSweep?.finish();
    clearTimeout(closingTimer);
    dialog.classList.remove('is-closing');
    dialog.showModal();
    if (lightboxSolo) showSolo(lightboxSolo);
    else showLarge();
    setDetail(narrow.matches);
    requestAnimationFrame(() => dialog.classList.add('is-open'));
  });
  async function pageImage(direction) {
    if (!dialog.open || lightboxSolo) return;
    const id = ++lightboxSequence;
    if (!await go(relative(wanted, direction), {instant:true, direction}) || !dialog.open || id !== lightboxSequence) return;
    showLarge();
    if (!reducedMotion.matches) dialogImage.animate([{opacity:.45,transform:`translateX(${direction * 12}px)`},{opacity:1,transform:'none'}], {duration:180,easing:'cubic-bezier(.2,0,0,1)'});
    setDetail(dialog.classList.contains('detail'));
  }
  previous.addEventListener('click', () => pageImage(-1)); next.addEventListener('click', () => pageImage(1));
  dialog.addEventListener('keydown', event => {
    if (!['ArrowLeft','ArrowRight'].includes(event.key)) return;
    event.preventDefault(); pageImage(event.key === 'ArrowLeft' ? -1 : 1);
  });
  document.querySelector('#close-lightbox').addEventListener('click', closeDialog);
  dialog.addEventListener('cancel', event => {event.preventDefault(); closeDialog();});
  dialog.addEventListener('close', () => {
    // The event comes after the fact: by then another picture may already be open.
    if (dialog.open) return;
    lightboxSolo = null; ++lightboxSequence; clearTimeout(closingTimer); dialog.classList.remove('is-closing','is-open'); opener?.focus({preventScroll:true});
  });
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) closeDialog();
  });
})();
