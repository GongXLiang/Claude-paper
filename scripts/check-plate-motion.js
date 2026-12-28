(async () => {
  const $ = s => document.querySelector(s), results = [];
  const plate = $('.plate'), panel = $('#scene-panel'), range = $('#crease-range');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const sleep = ms => new Promise(r => setTimeout(r,ms));
  const assert = (ok,label) => {if (!ok) throw Error(label); results.push(label);};
  const wait = async (test,label) => {
    const until = performance.now() + 13000;
    while (!test()) {
      if (performance.now() > until) throw Error('Timeout: ' + label);
      await new Promise(requestAnimationFrame);
    }
  };
  const click = scene => $('#tab-' + scene).click();
  const key = (el,key) => el.dispatchEvent(new KeyboardEvent('keydown',{key,bubbles:true,cancelable:true}));
  const layers = () => plate.querySelectorAll('.plate-next').length;
  const running = () => plate.getAnimations({subtree:true}).filter(a => a.playState === 'running');
  const rest = async scene => {
    await wait(() => panel.ariaBusy === 'false' && panel.dataset.scene === scene &&
      !layers() && !$('.sweep-band') && running().length === 0, scene + ' at rest');
    assert(plate.querySelectorAll('img').length === 2 && $('#scene-image').src.endsWith(scene + '-light.png') &&
      $('#scene-image-night').src.endsWith(scene + '-dark.png') && $('#tab-' + scene).ariaSelected === 'true', 'clean ' + scene);
  };
  const monotone = (values,dir) => values.length >= 3 && values.every((v,i) => !i || dir * (v-values[i-1]) > 0);
  const computed = (el,name) => Number(getComputedStyle(el).getPropertyValue(name));
  const crease = () => computed(plate,'--crease');
  let maxLayers = 0, maxImages = plate.querySelectorAll('img').length, overlays = 0;
  const monitor = new MutationObserver(records => {
    for (const record of records) for (const el of record.addedNodes) if (el.matches?.('.plate-next')) overlays++;
    maxLayers = Math.max(maxLayers,layers());
    maxImages = Math.max(maxImages,plate.querySelectorAll('img').length);
  });
  monitor.observe(plate,{childList:true,subtree:true});
  const proto = HTMLImageElement.prototype, decode = proto.decode, animate = Element.prototype.animate;
  let plateAnimations = 0;
  Element.prototype.animate = function(...args) {
    if (plate.contains(this)) plateAnimations++;
    return animate.apply(this,args);
  };
  async function sweep(scene,dir,action = () => click(scene),toggle = false) {
    action();
    if (!reduced) {
      await wait(() => $('.plate-next'), 'incoming ' + scene);
      const layer = $('.plate-next'), values = [], folds = [];
      assert(Number(layer.dataset.dir) === dir, scene + ' direction');
      if (toggle) $('#nav-theme-toggle').click();
      const until = performance.now() + 13000;
      while (layer.isConnected) {
        if (performance.now() > until) throw Error('Stalled sweep');
        const v = computed(layer,'--sweep');
        if (v !== values.at(-1)) values.push(v);
        folds.push(crease());
        if ($('.plate-next') !== layer || layers() !== 1) throw Error('Interrupted sweep');
        await new Promise(requestAnimationFrame);
      }
      assert(monotone(values,dir), scene + ' monotonic sweep');
      // Phones rest the crease in the middle under both themes; wider pages move it to the night position.
      if (toggle) assert(innerWidth <= 700 ? folds.every(v => v === 50) : new Set(folds).size > 2 && crease() === 44,
        'theme changes crease without restarting sweep');
    }
    await rest(scene);
  }
  try {
    plate.scrollIntoView({block:'center',behavior:'instant'});
    $('.focus-mode button[data-mode=light]').click();
    click('chat');
    await rest('chat');
    await sweep('agents',1);
    await sweep('chat',-1);
    await sweep('files',-1,() => key($('#tab-chat'),'ArrowLeft'));
    await sweep('chat',1,() => key($('#tab-files'),'ArrowRight'));
    const burst = ['files','agents','diff','chat'];
    for (const scene of burst) {click(scene); await sleep(90);}
    await rest('chat');
    assert(maxImages <= 4 && maxLayers <= 1,'bounded burst');
    let late = false;
    proto.decode = function() {
      if (!this.src.includes('/agents-')) return decode.call(this);
      return sleep(750).then(() => {late = true; return decode.call(this);});
    };
    click('agents');
    await sleep(40);
    click('diff');
    await rest('diff');
    await wait(() => late,'late decode');
    await sleep(150);
    await rest('diff');
    proto.decode = function() {
      if (this.src.endsWith('files-dark.png')) return Promise.reject(Error('Simulated failure'));
      return decode.call(this);
    };
    click('files');
    await wait(() => panel.classList.contains('load-error'), 'failed pair');
    await rest('diff');
    assert($('#status').classList.contains('is-error') && !panel.classList.contains('loading'), 'failed decode recovery');
    proto.decode = decode;
    await sweep('agents',1,undefined,true);
    if (reduced) assert(plateAnimations === 0 && overlays === 0 && !plate.hasAttribute('data-scrub'), 'instant reduced motion');
    else assert(plateAnimations > 0 && maxLayers === 1,'single animated pair');

    const box = plate.getBoundingClientRect(), tab = $('.crease-tab'), values = [];
    const pointer = (el,type,f) => el.dispatchEvent(new PointerEvent(type,{bubbles:true, cancelable:true,
      pointerId:12, isPrimary:true, pointerType:'mouse', clientX:box.left + box.width*f, clientY:box.top + box.height/2}));
    pointer(tab,'pointerdown',.5);
    for (const x of [.24,.39,.56,.72,.92]) {
      pointer(plate,'pointermove',x);
      values.push(Number(range.value));
    }
    pointer(plate,'pointerup',.92);
    $('#scene-link-night').dispatchEvent(new MouseEvent('click',{detail:1,bubbles:true,cancelable:true}));
    assert(monotone(values,1) && !$('#lightbox').open && !plate.classList.contains('is-dragging'), 'monotonic drag suppresses trailing click');
    range.focus({preventScroll:true});
    const start = Number(range.value);
    for (const [name,expected] of [['ArrowRight',start+1],['Home',0],['End',100]]) {
      // An automation host can deliver trusted keys. DOM-only evaluation must emulate the native default action.
      if (window.pressRangeKey) await window.pressRangeKey(name);
      else if (key(range,name)) {
        if (name === 'ArrowRight') range.stepUp();
        else range.value = name === 'Home' ? range.min : range.max;
        range.dispatchEvent(new Event('input',{bubbles:true}));
      }
      assert(Number(range.value) === expected && Number(plate.style.getPropertyValue('--crease')) === expected &&
        range.getAttribute('aria-valuetext').includes(String(expected)), 'range ' + name);
    }
    await rest('agents');
    return {checks:results.length,results,reduced,maxLayers,maxImages,overlays,plateAnimations,drag:values, trustedKeys:!!window.pressRangeKey};
  } finally {
    monitor.disconnect();
    proto.decode = decode;
    Element.prototype.animate = animate;
  }
})()
