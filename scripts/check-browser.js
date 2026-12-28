(async () => {
  const results=[];
  const check=(ok,label)=>{if(!ok)throw new Error(label);results.push(label);};
  const waitFor=async(test,label)=>{const until=Date.now()+16000;while(!test()){if(Date.now()>until)throw new Error('Timed out: '+label);await new Promise(r=>setTimeout(r,20));}};
  const $ = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)];
  const key = (el,key) => el.dispatchEvent(new KeyboardEvent('keydown',{key,bubbles:true,cancelable:true}));
  const sleep = ms => new Promise(resolve => setTimeout(resolve,ms));
  const root = document.documentElement, stage = $('#scene-panel'), plate = $('.plate');
  const ready = scene => waitFor(() => stage.dataset.scene === scene && stage.ariaBusy === 'false' && !$('.plate-next'),scene);
  const tabs = all('.plate-index button[data-scene]');
  const zh = root.lang === 'zh-CN', mobile = innerWidth <= 700;
  const theme = mode => $('.focus-mode button[data-mode=' + mode + ']').click();
  const pair = [$('#scene-image'), $('#scene-image-night')];
  const range = $('#crease-range');
  const setRange = v => {range.value = v; range.dispatchEvent(new Event('input'));};
  const crease = () => Number(getComputedStyle(plate).getPropertyValue('--crease'));
  check(document.title === (zh ? 'Claude Paper — 一张纸，两种光' : 'Claude Paper — One paper, two lights'), 'localized title');
  check($('[data-copy-command]').textContent === (zh ? '复制' : 'Copy'), 'localized controls');
  theme('light');
  plate.scrollIntoView({behavior:'instant',block:'center'});
  for (const tab of tabs) {
    tab.click();
    await ready(tab.dataset.scene);
    for (const [i,side] of ['light','dark'].entries()) {
      const img = pair[i], file = tab.dataset.file + '-' + side;
      await img.decode();
      check(img.src.endsWith('/' + file + '.png') && img.parentElement.href.endsWith('/' + file + '-large.png'), file + ' pair');
      const raw = new Image();
      raw.src = img.currentSrc;
      await raw.decode();
      check(raw.naturalWidth >= Math.min(2880, img.getBoundingClientRect().width * devicePixelRatio), file + ' native density');
    }
    check(root.dataset.theme === 'light' && stage.dataset.mode === 'light', 'tab preserves theme');
    check(pair[0].alt.includes(tab.dataset.caption) && pair[0].alt.includes(stage.dataset.altSuffix) &&
      pair[1].alt === '' && $('#scene-caption').textContent === tab.dataset.caption, 'translated caption and alt');
  }
  for (let i=0; i<9; i++) $('#nav-theme-toggle').click();
  await sleep(400);
  check(all('.plate img').length === 2 && root.dataset.theme === 'dark' && crease() === (mobile ? 50 : 44), 'theme burst and rest value');
  await waitFor(() => $('#focus-image').src.endsWith('cover-scene-large.webp'), 'focus image follows theme');
  check(all('[data-focus-stop]').length === 6 && $('#focus-story').dataset.focusMode === 'dark', '6 focus stops and dark macro');
  check(all('.bamboo-sprig').length >= 1 && $('.grain-swatch-dark') !== null && root.scrollWidth <= innerWidth, 'bamboo and grain swatch');
  for (let i=0; i<8; i++) {
    tabs[i%4].click();
    await sleep(35);
    check(all('.plate img').length <= 4, 'bounded layers');
  }
  await ready('files');
  check(all('.plate img').length === 2 && !$('.showcase.scroll-enabled'), 'manual gallery settles');
  setRange(72);
  check(plate.style.getPropertyValue('--crease') === '72' && range.getAttribute('aria-valuetext').includes('72') &&
    $('[data-enlarge]').href.endsWith('files-light-large.png'), 'crease follows range');
  check($('#scene-link-night').tabIndex === -1 && !$('#scene-link').inert, 'night link is pointer-only');
  $('#tab-chat').click();
  await ready('chat');
  check(new URL(location.href).searchParams.get('scene') === 'chat', 'explicit chat in URL');
  $('#tab-chat').focus({preventScroll:true});
  key($('#tab-chat'),'End');
  await ready('files');
  check(document.activeElement.id === 'tab-files', 'keyboard tabs');
  theme('dark');
  const url = new URL($('[data-language-link]').href);
  check(url.searchParams.get('scene') === 'files' && url.searchParams.get('theme') === 'dark' &&
    url.pathname.endsWith(zh ? 'index.html' : 'zh-CN.html'), 'language destination and query');

  const dialog = $('#lightbox'), preview = $('#lightbox img');
  const close = async anchor => {
    $('#close-lightbox').click();
    await waitFor(() => !dialog.open && document.activeElement === anchor, 'restore focus');
  };
  const night = $('#scene-link-night');
  const rect = plate.getBoundingClientRect();
  const hit = document.elementFromPoint(rect.left + rect.width * .9, rect.top + rect.height * .5);
  check(hit?.closest('a') === night, 'right side hit test');
  hit.click();
  await waitFor(() => dialog.open && preview.src.endsWith('files-dark-large.png'), 'night lightbox');
  if (mobile) {
    check(preview.getBoundingClientRect().width > innerWidth*2,'mobile detail');
    $('#zoom-preview').click();
    check(preview.getBoundingClientRect().width <= innerWidth,'fit entire image');
  }
  check(preview.alt === pair[0].alt && !$('#previous-preview').hidden, 'localized lightbox');
  key(dialog,'ArrowRight');
  await ready('chat');
  await waitFor(() => preview.src.endsWith('chat-dark-large.png'), 'night paging');
  $('#previous-preview').click();
  await ready('files');
  await waitFor(() => preview.src.endsWith('files-dark-large.png'), 'reverse paging');
  await close(night);
  for (const [anchor,side] of [[$('#scene-link'),'light'],[$('[data-enlarge]'),'dark']]) {
    setRange(50);
    anchor.focus({preventScroll:true});
    anchor.click();
    await waitFor(() => dialog.open && preview.src.endsWith('files-' + side + '-large.png'), 'lightbox ' + side);
    await close(anchor);
  }
  for (const swatch of all('.palette>span')) {
    const gap = swatch.querySelector('.swatch-label').getBoundingClientRect().left - swatch.querySelector('i').getBoundingClientRect().right;
    check(gap >= 0 && gap <= 10, 'swatch gap');
  }
  $('#scope').open = true;
  check(all('#scope tbody tr').length === 7 && root.scrollWidth <= innerWidth, 'scope table fits');
  $('#scope').open = false;
  // Lenses re-order the same 180 cards under 15 color or 10 purpose headings, each heading before its own cards.
  for (const [lens,heads,attr] of [['color',15,'hue'],['purpose',10,'purpose']]) {
    $('[data-style-lens=' + lens + ']').click();
    let section = null;
    check(all('.style-sec:not([hidden])').length === heads && all('.style-card:not([hidden])').length === 180, lens + ' lens');
    check(all('.style-grid>:not([hidden])').every(el => el.matches('.style-sec') ? (section = el.dataset.key) : el.dataset[attr] === section), lens + ' order');
    check(!$('.style-index[data-lens-for=' + lens + ']').hidden && all('.style-index:not([hidden])').length === 1, lens + ' index');
  }
  // Search: substrings, plus the file Orca would pick for a full name (exact name first, then the longest suffix),
  // including aliases that share another file's icon.
  const search = $('#style-search'), type = value => {search.value = value; search.dispatchEvent(new Event('input',{bubbles:true}));};
  for (const [query,k] of [['Cargo.lock','cargo.lock'],['backup.tar.gz','.tar.gz'],['App.d.ts','.d.ts'],['main.rs','.rs'],['SKILL.md','skill.md'],['Podfile','podfile'],['app.podspec','.podspec']]) {
    type(query);
    check(all('.style-card:not([hidden]) .style-row').some(row => row.dataset.k === k) && !$('.style-result').hidden, 'search ' + query);
  }
  type('zz-no-such-file');
  check(!all('.style-card:not([hidden])').length && !all('.style-sec:not([hidden])').length && !$('.style-empty').hidden, 'search empty');
  type('');
  check(all('.style-card:not([hidden])').length === 180 && $('.style-empty').hidden && $('.style-result').hidden, 'search cleared');
  const summary = $('.style-card summary'), row = $('.style-row'), list = $('.style-pills');
  summary.parentElement.open = true;
  for (const size of [16,20]) {
    $('[data-icon-size="' + size + '"]').click();
    for (const selector of ['.style-row>svg','.style-pill>svg']) {
      check(getComputedStyle($(selector)).width === size + 'px', selector + ' at ' + size);
    }
  }
  const toggle = $('#loupe-toggle'), lens = $('#loupe'), live = $('#announcer');
  const dock = matchMedia('(hover: none), (max-width: 700px)').matches;
  toggle.click();
  check(toggle.ariaPressed === 'true' && lens.dataset.layout === (dock ? 'dock' : 'float'), 'enable loupe');
  await sleep(100);
  summary.scrollIntoView({behavior:'instant', block:'center'});
  await sleep(100);
  if (dock) summary.focus({preventScroll:true});
  else row.dispatchEvent(new PointerEvent('pointerover',{bubbles:true}));
  await waitFor(() => live.textContent.includes(row.dataset.k), 'loupe announcement');
  check(lens.dataset.state === 'shown' && $('.loupe-specimen svg').getAttribute('width') === (dock ? '56' : '64'), 'loupe specimen');
  check(all('.lt-tile svg').length === 4 && $('.loupe-pattern').textContent === row.dataset.k, 'loupe contents');
  if (dock) {
    const b = lens.getBoundingClientRect();
    check(b.left >= 0 && b.right <= innerWidth && b.top >= 0 && b.bottom <= innerHeight && root.scrollWidth <= innerWidth,'visible dock');
  }
  const pill = all('.style-pill').find(p => p.dataset.k !== row.dataset.k);
  pill.click();
  check($('.loupe-pattern').textContent === pill.dataset.k && pill.classList.contains('is-pinned'),'pin pill');
  key(document,'Escape');
  check(lens.dataset.state === 'hidden' && !$('.is-pinned'), 'escape loupe');
  if (toggle.ariaPressed === 'false') toggle.click();
  summary.focus({preventScroll:true});
  check(lens.dataset.state === 'shown', 'summary focus');
  key(summary,'ArrowDown');
  check(document.activeElement === list && list.getAttribute('aria-activedescendant') === list.firstElementChild.id, 'listbox focus');
  key(list,'End');
  check(list.lastElementChild.ariaSelected === 'true', 'listbox selection');
  key(list,'Escape');
  check(!list.hasAttribute('aria-activedescendant') && lens.dataset.state === 'hidden', 'clear active option');
  if (toggle.ariaPressed === 'true') toggle.click();
  summary.parentElement.open = false;
  const button = $('[data-copy-command]'), original = navigator.clipboard.writeText;
  try {
    navigator.clipboard.writeText=async()=>{};button.click(); await sleep(25);
    check(button.textContent===button.dataset.copiedShort,'copy success shown in place');
    check($('#status').textContent===button.dataset.copied&&!$('#status').classList.contains('is-error'),'copy success toast');
    navigator.clipboard.writeText=async()=>{throw new Error('simulated denial')};button.click(); await sleep(25);
    check(document.querySelector('#status').textContent===button.dataset.copyError&&$('#status').classList.contains('is-error'),'copy failure explained');
  } finally {navigator.clipboard.writeText=original;}
  const stats=document.querySelector('[data-install-stats]');
  await waitFor(()=>!stats.hidden,'statistics');check(/^\d/.test(stats.querySelector('[data-install-count]').textContent)&&!!stats.querySelector('time').dateTime,'official install count has date');

  // Reject exactly one side without generating network errors in the browser console.
  const originalDecode = HTMLImageElement.prototype.decode;
  const old = pair.map(img => img.src);
  try {
    for (const side of ['light','dark']) {
      let failed = false;
      HTMLImageElement.prototype.decode = function() {
        if (this.src.endsWith('diff-' + side + '.png')) {
          failed = true;
          return Promise.reject(Error('Simulated missing image'));
        }
        return originalDecode.call(this);
      };
      $('#tab-diff').click();
      await waitFor(() => failed && stage.ariaBusy === 'false','failed ' + side);
      check(pair.every((img,i) => img.src === old[i]) && stage.dataset.scene === 'files' &&
        $('#tab-files').ariaSelected === 'true' && stage.classList.contains('load-error') &&
        $('#status').classList.contains('is-error') && $('#status').textContent === stage.dataset.loadError, side + ' error feedback');
    }
  } finally {HTMLImageElement.prototype.decode = originalDecode;}
  $('#tab-chat').click();
  await ready('chat');
  check(!stage.classList.contains('load-error') && root.scrollWidth <= innerWidth,'recovery and no overflow');
  window.scrollTo({top:0,behavior:'instant'});
  return {language:document.documentElement.lang,width:innerWidth,reducedMotion:matchMedia('(prefers-reduced-motion: reduce)').matches,checks:results.length,results};
})()
