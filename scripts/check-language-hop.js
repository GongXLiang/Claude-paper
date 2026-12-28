'use strict';
const assert = require('node:assert/strict');
const {existsSync, readFile} = require('node:fs');
const {createServer} = require('node:http');
const {resolve, sep, extname} = require('node:path');
const {once} = require('node:events');

function playwright() {
  if (process.env.PLAYWRIGHT_MODULE) return require(process.env.PLAYWRIGHT_MODULE);
  for (const name of ['playwright-core', 'playwright']) {
    try {return require(name);} catch (e) {if (e.code !== 'MODULE_NOT_FOUND') throw e;}
  }
  throw Error('Set PLAYWRIGHT_MODULE or install Playwright');
}
function chrome() {
  return process.env.CHROME_PATH || [
    ...[process.env.ProgramFiles, process.env['ProgramFiles(x86)'], process.env.LOCALAPPDATA]
      .filter(Boolean).map(dir => resolve(dir, 'Google/Chrome/Application/chrome.exe')),
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'
  ].find(existsSync);
}

async function serve() {
  const docs = resolve(__dirname, '../docs');
  const mime = {'.html':'text/html; charset=utf-8', '.css':'text/css', '.js':'text/javascript',
    '.woff2':'font/woff2', '.svg':'image/svg+xml', '.png':'image/png', '.webp':'image/webp', '.json':'application/json'};
  const server = createServer((req, res) => {
    const url = new URL(req.url, 'http://localhost');
    const path = resolve(docs, '.' + (url.pathname === '/' ? '/index.html' : url.pathname));
    if (!path.startsWith(docs + sep)) return res.writeHead(403).end();
    readFile(path, (err, data) => {
      if (err) return res.writeHead(404).end();
      res.writeHead(200, {'Content-Type':mime[extname(path)] || 'application/octet-stream',
        'Content-Length':data.length}).end(data);
    });
  });
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  return {server, base:'http://127.0.0.1:' + server.address().port + '/'};
}

async function verify(browser, base) {
  const results = {}, errors = [];
  const url = path => new URL(path, base).href;
  async function open(width = 1440, reduce = false) {
    const page = await browser.newPage({viewport:{width, height:width === 360 ? 780 : 900},
      colorScheme:'light', reducedMotion:reduce ? 'reduce' : 'no-preference', hasTouch:width === 360});
    page.setDefaultTimeout(6000);
    page.on('pageerror', e => errors.push(e.message));
    await page.addInitScript(() => {
      // Isolate this navigation test from the external stars service.
      sessionStorage.setItem('claude-paper-gh-stars', JSON.stringify({stars:9, at:Date.now()}));
      new MutationObserver(changes => {
        for (const c of changes) {
          if (c.attributeName !== 'data-hop') continue;
          if (c.oldValue == null) window.veiled = true;
          else window.revealedAt = performance.now();
        }
      }).observe(document, {subtree:true, attributes:true, attributeOldValue:true, attributeFilter:['data-hop']});
    });
    await page.goto(url('index.html'));
    await stable(page);
    return page;
  }
  async function stable(page) {
    await page.evaluate(async () => {
      await document.fonts.ready;
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
    });
  }
  async function hop(page) {
    const link = page.locator('[data-language-link]');
    await Promise.all([page.waitForURL(url('zh-CN.html')), link.click()]);
    await page.waitForFunction(() => window.revealedAt && !document.documentElement.hasAttribute('data-hop'));
    await stable(page);
    const state = await page.evaluate(() => [window.veiled, window.revealedAt, location.search,
      history.scrollRestoration, sessionStorage.getItem('claude-paper:hop')]);
    assert.ok(state[0] && state[1] <= 1000, JSON.stringify(state));
    assert.deepEqual(state.slice(2), ['', 'auto', null]);
    return state[1];
  }
  async function fraction(page, sel, f) {
    await page.evaluate(([selector, fraction]) => {
      const el = document.querySelector(selector);
      scrollTo({top:scrollY + el.getBoundingClientRect().top + fraction * el.offsetHeight - innerHeight * .32, behavior:'instant'});
    }, [sel,f]);
    await stable(page);
    const ms = await hop(page);
    const value = await page.evaluate(selector => {
      const el = document.querySelector(selector);
      return (innerHeight * .32 - el.getBoundingClientRect().top) / el.offsetHeight;
    }, sel);
    assert.ok(Math.abs(value - f) <= .01, sel + ' restored at ' + value);
    return {value, ms};
  }

  let page = await open();
  await page.evaluate(() => {
    for (const id of ['scope','integrations','example']) document.getElementById(id).open = true;
    document.querySelector('[data-style-lens=color]').click();
    document.querySelector('[data-icon-size="16"]').click();
  });
  await stable(page);
  results.files = await fraction(page, '#files', .42);
  assert.equal(await page.locator('#scope[open],#integrations[open],#example[open]').count(), 3);
  assert.equal(await page.locator('[data-style-lens=color][aria-pressed=true]').count(), 1);
  assert.equal(await page.locator('#icon-style-stats').getAttribute('data-size'), '16');
  await page.close();

  page = await open();
  await page.evaluate(() => {
    const st = ScrollTrigger.getAll().find(t => t.pin && t.trigger.id === 'focus-story');
    scrollTo({top:st.start + .68 * (st.end - st.start), behavior:'instant'});
    ScrollTrigger.update();
  });
  await stable(page);
  await hop(page);
  results.pin = await page.evaluate(() => ScrollTrigger.getAll().find(t => t.pin && t.trigger.id === 'focus-story').progress);
  assert.ok(Math.abs(results.pin - .68) <= .01, String(results.pin));
  await page.close();
  page = await open();
  await page.goto(url('zh-CN.html#gallery'));
  await page.waitForFunction(() => Math.abs(document.querySelector('#gallery').getBoundingClientRect().top -
    parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)) <= 3);
  results.fragment = await page.evaluate(() => !window.veiled && location.hash === '#gallery');
  assert.ok(results.fragment);

  await page.locator('[data-language-link]').click({modifiers:['Control']});
  results.modified = await page.evaluate(() => !sessionStorage.getItem('claude-paper:hop'));
  assert.ok(results.modified);
  await page.evaluate(() => sessionStorage.setItem('claude-paper:hop',
    JSON.stringify({v:1, to:'index.html', at:Date.now() - 20000, sel:'__end'})));
  await page.goto(url('index.html'));
  results.expired = await page.evaluate(() => !window.veiled && !sessionStorage.getItem('claude-paper:hop') && scrollY < 4);
  assert.ok(results.expired);
  await page.reload();
  await page.emulateMedia({colorScheme:'dark'});
  await page.waitForFunction(() => document.documentElement.dataset.theme === 'dark');
  results.system = await page.evaluate(() => !location.search && localStorage.getItem('claude-paper:theme') === null);
  assert.ok(results.system);
  await page.emulateMedia({colorScheme:'light'});
  await page.goto(url('index.html?theme=dark'));
  assert.ok(await page.evaluate(() => document.documentElement.dataset.theme === 'dark' && !localStorage.getItem('claude-paper:theme')));
  await page.close();

  page = await open();
  await page.route('**/app.js*', route => route.fulfill({contentType:'text/javascript', body:'/* simulate boot failure */'}));
  await page.evaluate(() => sessionStorage.setItem('claude-paper:hop',
    JSON.stringify({v:1, to:'zh-CN.html', at:Date.now(), sel:'__top'})));
  await page.goto(url('zh-CN.html'));
  results.failSafe = await page.evaluate(async () => {
    const main = document.querySelector('main');
    if (!window.veiled || Number(getComputedStyle(main).opacity) > .1) throw Error('Missing initial veil');
    // The CSS deadline starts when the veil is painted, after network and HTML parsing.
    const animation = main.getAnimations().find(a => a.animationName === 'hop-failsafe');
    if (!animation) throw Error('No veil animation');
    while (Number(getComputedStyle(main).opacity) < .9 && performance.now() < 2500) await new Promise(requestAnimationFrame);
    return {opacity:Number(getComputedStyle(main).opacity), fromNavigation:performance.now(),
      fromVeil:document.timeline.currentTime - animation.startTime};
  });
  assert.ok(results.failSafe.opacity >= .9 && results.failSafe.fromVeil <= 1300, JSON.stringify(results.failSafe));
  await page.close();

  page = await open(360);
  results.mobile = await fraction(page, '#craft', .5);
  await page.close();
  page = await open(1440, true);
  assert.equal(await page.locator('.pin-spacer').count(), 0);
  results.reduced = await fraction(page, '#focus-story', .5);
  assert.deepEqual(errors, []);
  console.log(JSON.stringify(results));
}

async function main() {
  let browser, local;
  try {
    if (!process.argv[2]) local = await serve();
    const base = local?.base || process.argv[2].replace(/\/?$/, '/');
    browser = await playwright().chromium.launch({executablePath:chrome(), headless:true});
    await verify(browser, base);
  } finally {
    await browser?.close();
    local?.server.close();
    local?.server.closeAllConnections();
  }
}
if (require.main === module) main().catch(e => {console.error(e); process.exitCode = 1;});
module.exports = {serve};
