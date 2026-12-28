(async () => {
  const results = [], $ = s => document.querySelector(s), stage = $('#scene-panel');
  const assert = (v,label) => {if (!v) throw Error(label); results.push(label);};
  const sleep = ms => new Promise(r => setTimeout(r,ms));
  const frame = () => new Promise(requestAnimationFrame);
  const ready = async scene => {
    for (let i = 0; i < 600; i++) {
      if (stage.dataset.scene === scene && stage.ariaBusy === 'false' && !$('.plate-next')) return;
      await sleep(20);
    }
    throw Error('Stage not ready for ' + scene);
  };
  $('.plate').scrollIntoView({block:'center', behavior:'instant'});
  $('#tab-chat').click();
  $('.focus-mode button[data-mode=light]').click();
  await ready('chat');
  await sleep(400);
  // Without view transitions a theme switch is 240 ms of colour transitions under a passing beam.
  const sweeps = 'startViewTransition' in document;
  if (sweeps) document.startViewTransition = undefined;
  const colors = new Set(), dark = $('.focus-mode button[data-mode=dark]');
  const canvas = () => getComputedStyle(document.documentElement).getPropertyValue('--canvas');
  colors.add(canvas());
  dark.click();
  assert(dark.ariaPressed === 'true','immediate theme feedback');
  const start = performance.now();
  while (performance.now() - start < 650) {
    await frame();
    colors.add(canvas());
  }
  assert(colors.size > 3, 'page colors interpolate');
  // With them, a sheet of the new theme crosses the page behind a beam: right to left into the light, left to right into the dark.
  const crossings = {};
  if (sweeps) {
    delete document.startViewTransition;
    const root = document.documentElement, part = name => getComputedStyle(root, '::view-transition-' + name);
    for (const [mode, dir] of [['light',-1],['dark',1]]) {
      const edge = [], beam = [], until = performance.now() + 4000;
      $('.focus-mode button[data-mode=' + mode + ']').click();
      while (performance.now() < until) {
        await frame();
        if (!document.getAnimations().some(a => a.effect.pseudoElement === '::view-transition-group(theme-new)')) {
          if (edge.length) break;
          continue;
        }
        edge.push(new DOMMatrix(part('group(theme-new)').transform).e);
        beam.push(Number(part('image-pair(theme-beam)').opacity));
      }
      assert(new Set(edge).size >= 12 && edge.every((x,i) => !i || dir * (x - edge[i-1]) >= 0), mode + ' sheet crosses the page in one direction');
      assert(Math.max(...beam) > .95 && beam[0] < .5 && beam.at(-1) < .5, mode + ' beam rises and fades');
      await frame();
      assert(root.dataset.theme === mode && !root.matches('.vt-theme,.vt-lit') && !document.activeViewTransition, mode + ' settles');
      crossings[mode] = edge.length;
    }
    // The Hero cards change places in the same light. Their new pictures start unseen, so no shadow jumps in with the first frame.
    scrollTo({top:0, behavior:'instant'});
    await frame();
    for (const mode of ['light','dark']) {
      const ghost = name => document.getAnimations().find(a => a.effect.pseudoElement === '::view-transition-new(' + name + ')');
      const until = performance.now() + 4000;
      $('.hero-sheet[data-front]').click();
      while (performance.now() < until && !(ghost('sheet-in') && ghost('sheet-under'))) await frame();
      const fades = ['sheet-in','sheet-under'].map(name => (ghost(name)?.effect.getKeyframes() || []).map(k => Number(k.opacity)));
      assert(fades.every(o => o[0] === 0 && o.at(-1) === 1), mode + ' cards take on their new shadow with the light');
      while (performance.now() < until && root.matches('.vt-theme,.vt-lit')) await frame();
      await frame();
      assert(root.dataset.theme === mode && $('.hero-sheet[data-front]').dataset.heroSheet === mode, mode + ' card lands in front');
    }
    $('.plate').scrollIntoView({block:'center', behavior:'instant'});
    await sleep(400);
  }
  await Promise.all(['light','dark'].map(side => {
    const img = new Image();
    img.src = 'assets/agents-' + side + '.png';
    return img.decode();
  }));
  const samples = [];
  $('#tab-agents').click();
  const end = performance.now() + 5000;
  let maxLayers = 0;
  while (performance.now() < end) {
    await frame();
    const layers = stage.querySelectorAll('.plate-next');
    maxLayers = Math.max(maxLayers, 1 + layers.length);
    if (!layers.length && stage.ariaBusy === 'false') break;
    if (!layers.length) continue;
    const v = Number(getComputedStyle(layers[0]).getPropertyValue('--sweep'));
    if (v !== samples.at(-1)) samples.push(v);
  }
  assert(samples.length >= 3 && samples.every((v,i) => !i || v > samples[i-1]),'forward develop sweep');
  assert(maxLayers === 2, 'one incoming layer');
  await ready('agents');
  const decode = HTMLImageElement.prototype.decode, slow = new Set();
  try {
    HTMLImageElement.prototype.decode = function() {
      if (!this.src.includes('/diff-')) return decode.call(this);
      slow.add(this.src);
      return sleep(800).then(() => decode.call(this));
    };
    const before = [...stage.querySelectorAll('img')].map(img => img.src);
    $('#tab-diff').click();
    assert($('#tab-diff').ariaSelected === 'true', 'immediate selection');
    await sleep(350);
    assert(slow.size === 2 && stage.ariaBusy === 'true' && stage.classList.contains('loading'), 'slow pair loading');
    assert([...stage.querySelectorAll('img')].every((img,i) => img.src === before[i]), 'old pair stays visible');
    await ready('diff');
  } finally {HTMLImageElement.prototype.decode = decode;}
  const a = $('#scene-link'), dialog = $('#lightbox');
  a.focus({preventScroll:true});
  a.click();
  await frame();
  dialog.dispatchEvent(new Event('cancel',{cancelable:true}));
  assert(dialog.open && dialog.classList.contains('is-closing'),'Escape transition');
  await sleep(240);
  assert(!dialog.open && document.activeElement === a,'focus restoration');
  return {checks:results.length,results,interpolatedColors:colors.size,crossings,frames:samples.length,maxLayers,samples};
})()
