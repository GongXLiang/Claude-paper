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
  return {checks:results.length,results,interpolatedColors:colors.size,frames:samples.length,maxLayers,samples};
})()
