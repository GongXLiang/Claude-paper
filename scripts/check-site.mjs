import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {resolve,dirname} from 'node:path';
import {fileURLToPath} from 'node:url';

const root=resolve(dirname(fileURLToPath(import.meta.url)),'..');
const plugin=resolve(process.env.PLUGIN_ROOT);
const manifest=JSON.parse(readFileSync(resolve(plugin,'orca-plugin.json'),'utf8'));
assert.equal(manifest.execution,'data');
assert.ok(!manifest.main && !manifest.capabilities?.length);
assert.ok(manifest.homepage.startsWith('https://'));
assert.ok(manifest.screenshots.length<=6);
function png(path,width,height,limit){
  const bytes=readFileSync(resolve(root,path));
  assert.equal(bytes.subarray(0,8).toString('hex'),'89504e470d0a1a0a');
  assert.equal(bytes.readUInt32BE(16),width,path);
  assert.equal(bytes.readUInt32BE(20),height,path);
  assert.ok(bytes.length<=limit,path);
  for(let at=8;at<bytes.length;){
    const size=bytes.readUInt32BE(at),type=bytes.toString('ascii',at+4,at+8);
    assert.ok(!['tEXt','zTXt','iTXt','eXIf','acTL'].includes(type),`${path}: ${type}`);
    at+=size+12;
  }
  return bytes.length;
}
assert.ok(manifest.cover.alt?.trim());
png('docs/assets/cover.png',1600,1000,1024*1024);
let total=0;
const checked=new Set();
for(const asset of manifest.screenshots){
  assert.ok(asset.alt?.trim());assert.ok(asset.caption?.trim());
  const original=asset.path.replace(/\.webp$/,'.png');
  total+=png(original,1600,1000,1536*1024);checked.add(original);
}
assert.ok(total<=8*1024*1024);
for(const scene of ['chat','diff','agents','files'])for(const mode of ['light','dark']){
  const name=`${scene}-${mode}`;
  if(!checked.has(`docs/assets/${name}.png`))png(`docs/assets/${name}.png`,1600,1000,1536*1024);
  png(`docs/assets/${name}-large.png`,2880,1800,4*1024*1024);
}
png('docs/assets/cover-scene-light-large.png',2880,1800,4*1024*1024);
png('docs/assets/cover-scene-large.png',2880,1800,4*1024*1024);
png('docs/assets/cover-chat-light-large.png',2880,1800,4*1024*1024);
png('docs/assets/cover-chat-dark-large.png',2880,1800,4*1024*1024);
png('docs/assets/store-code-diff-dark-large.png',2880,1800,4*1024*1024);
png('docs/assets/store-dark-oled-large.png',2880,1800,4*1024*1024);
for(const mode of ['light','dark']){
  png(`docs/assets/site-paper-${mode}.png`,320,320,256*1024);
  png(`docs/assets/grain-macro-${mode}.png`,640,400,512*1024);
}
for(const name of ['icons','icons-zh'])png(`docs/assets/${name}.png`,1600,1000,1536*1024);
png(manifest.icon,256,256,256*1024);
for(const page of ['index.html','zh-CN.html']) {
const html=readFileSync(resolve(root,'docs',page),'utf8');
assert.ok(html.includes('data-language-link'));
const storeUrl='https://orca.dev/plugins/gongxliang/claude-paper';
const countLinks=[...html.matchAll(/data-install-stats[^>]*>\s*<a href="([^"]+)"/g)].map(match=>match[1]);
assert.deepEqual(countLinks,[storeUrl,storeUrl],`${page}: both install counts must link to the store listing`);
assert.ok(/class="hero-action"[\s\S]*?data-install-count[\s\S]*?<\/section>/.test(html),'Missing first-screen count');

assert.ok(html.includes(page==='index.html' ? '<html lang="en"' : '<html lang="zh-CN"'));
assert.ok(!html.includes('{{'),'Unresolved template placeholder');
const allIds=[...html.matchAll(/\bid="([^"]+)"/g)].map(m=>m[1]),ids=new Set(allIds);
assert.equal(ids.size,allIds.length,'Duplicate HTML id');
for(const match of html.matchAll(/\b(?:src|href)="([^"]+)"/g)){
  const link=match[1];
  const siteBlob='https://github.com/GongXLiang/Claude-paper/blob/site/docs/';
  if(link.startsWith(siteBlob)) assert.ok(existsSync(resolve(root,'docs',link.slice(siteBlob.length))),link);
  if(link.startsWith('https://')) continue;
  if(link.startsWith('#')){if(link.length>1)assert.ok(ids.has(link.slice(1)),link);continue;}
  assert.ok(!link.includes('..')&&!link.includes(':'),link);
  assert.ok(existsSync(resolve(root,'docs',link.split('?')[0])),link);
}
for(const match of html.matchAll(/<img\b[^>]*>/g))assert.ok(/\balt="[^"]*"/.test(match[0]),'Image missing alt');
assert.equal([...html.matchAll(/<script\b/g)].length,4);
assert.equal([...html.matchAll(/class="style-card"/g)].length,180,page);
assert.equal([...html.matchAll(/class="style-pill"/g)].length,455,page);
assert.equal([...html.matchAll(/class="style-sec"/g)].length,25,page);
assert.equal([...html.matchAll(/class="style-index"/g)].length,2,page);
assert.equal([...html.matchAll(/data-focus-stop="/g)].length,6,page);
assert.equal([...html.matchAll(/class="edition-card"/g)].length,5,page);
assert.ok(html.includes('assets/store-dark-oled.webp')&&html.includes('assets/store-dark-oled-large.png'),page);
assert.ok(html.includes('class="grain-swatch"')&&html.includes('assets/grain-macro-light.png')&&html.includes('assets/grain-macro-dark.png'),page);
assert.ok(!html.includes('id="icon-stage"')&&!html.includes('class="specimen"'),page);
const runtime=new Set(['f','i','label','n','p','pattern','q']);
const markup=html.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi,'');
for(const [,key] of markup.matchAll(/\{(\w+)\}/g))assert.ok(runtime.has(key),page+' unresolved field '+key);
assert.ok(html.includes('assets/chat-dark-large.png 2880w'),'Missing high-density night source');
assert.ok(!/https?:\/\/[^"'\s]+\.(?:js|css|woff)(?![a-z])/i.test(html),'Unexpected external resource');
assert.ok(html.includes('<noscript>'),'Missing static navigation fallback');
assert.ok(html.includes('assets/chat-light-large.png 2880w'),'Missing high-density chat source');
for(const match of html.matchAll(/\bsrcset="([^"]+)"/g)){
  for(const source of match[1].split(',')){
    const [path,width]=source.trim().split(/\s+/);
    assert.ok(existsSync(resolve(root,'docs',path)),path);
    assert.ok(/^\d+w$/.test(width),width);
  }
}
}

for(const page of ['docs/MEDIA.md','docs/IDENTITY.md','README.md']){
  for(const [,link] of readFileSync(resolve(root,page),'utf8').matchAll(/\]\(([^)]+)\)/g)){
    if(!/^(https?:|#)/.test(link))assert.ok(existsSync(resolve(root,dirname(page),link.split('#')[0])),link);
  }
}
const css=readFileSync(resolve(root,'docs/style.css'),'utf8');
assert.ok(css.includes('prefers-reduced-motion:reduce'));
for(const page of ['README.md','README.zh-CN.md','examples/README.md','examples/README.zh-CN.md']) {
  const readme=readFileSync(resolve(plugin,page),'utf8');
  for(const [,link] of readme.matchAll(/(?:\]\(|(?:src|href)=["'])([^"')\s]+)/g)) {
    const pages='https://gongxliang.github.io/Claude-paper/';
    const blob='https://github.com/GongXLiang/Claude-paper/blob/site/docs/';
    const prefix=[pages,blob].find(base=>link.startsWith(base));
    if(!prefix && /^(https?:|#)/.test(link)) continue;
    const path=decodeURIComponent(link.slice(prefix?.length ?? 0).split(/[?#]/)[0]);
    const target=prefix ? resolve(root,'docs',path) : resolve(plugin,dirname(page),path);
    assert.ok(existsSync(target),`${page}: ${link}`);
  }
}
for(const file of ['media-agents','media-cover','media-store-shots','media-studio']){
  const source=readFileSync(resolve(root,'scripts',file+'.html'),'utf8');
  for(const [,path] of source.matchAll(/\.\.\/((?:fonts|icons|docs)\/[\w./-]+)/g)){
    assert.ok(existsSync(resolve(path.startsWith('docs/') ? root : plugin,path)),path);
  }
}
const theme=JSON.parse(readFileSync(resolve(plugin,'icons/theme.json'),'utf8'));
const catalogue=JSON.parse(readFileSync(resolve(plugin,'icons/catalogue.json'),'utf8'));
const copy=JSON.parse(readFileSync(resolve(root,'scripts/site-copy.json'),'utf8'));
assert.deepEqual(Object.keys(copy.en).sort(),Object.keys(copy.zh).sort());
assert.deepEqual(Object.keys(copy.en.categories).sort(), Object.keys(copy.zh.categories).sort());
assert.equal(Object.keys(copy.en.categories).length, 25);

// Use Python's stdlib HTML parser for entities and quoted attributes, without fontTools.
const python = process.platform === 'win32' ? 'python' : 'python3';
const points = JSON.parse(execFileSync(python, ['-I','-S','-B','-X','utf8','-c', `
import json
from html.parser import HTMLParser
from pathlib import Path

class SiteText(HTMLParser):
    skip = False
    points = set(range(32, 127)) | set(map(ord, "—–‘’“”·…×→↗↓←‹›•°※纸"))

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip = True
        for _, value in attrs:
            if value:
                self.handle_data(value)

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = False

    def handle_data(self, data):
        if not self.skip:
            self.points.update(map(ord, data))

text = SiteText()
for path in ("index.html", "zh-CN.html", "assets/craft-layers.svg", "assets/craft-boundary.svg"):
    text.feed(Path(path).read_text(encoding="utf-8"))
text.close()
print(json.dumps(sorted(text.points)))
`], {cwd:resolve(root,'docs'), encoding:'utf8'}));
const fontDir = resolve(root,'docs/assets/fonts');
const subsets = JSON.parse(readFileSync(resolve(fontDir,'site-subsets.json'),'utf8'));
assert.equal(subsets.schemaVersion,1);
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
function expand(ranges) {
  const result = new Set();
  for (const [lo,hi] of ranges) {
    assert.ok(Number.isInteger(lo) && Number.isInteger(hi) && 0 <= lo && lo <= hi && hi <= 0x10ffff);
    for (let cp = lo; cp <= hi; cp++) result.add(cp);
  }
  return result;
}
for (const name of ['WenKaiPaper-Site-Regular.woff2','WenKaiPaper-Site-Bold.woff2','MapleMonoCN-Site-Regular.woff2']) {
  const record = subsets.files[name], source = name.replace('-Site-', '-');
  assert.ok(record && css.includes('assets/fonts/' + name), name);
  assert.ok(!existsSync(resolve(fontDir,source)), 'Stale full font ' + source);
  const bytes = readFileSync(resolve(fontDir,name));
  assert.equal(bytes.toString('ascii',0,4),'wOF2',name);
  assert.equal(bytes.length,record.bytes,name);
  assert.equal(sha(bytes),record.sha256,name);
  assert.equal(record.source,'fonts/' + source);
  assert.equal(sha(readFileSync(resolve(plugin,record.source))),record.sourceSha256,source);
  const available = expand(record.sourceRanges);
  assert.ok(available.has(0x7eb8),source + ' missing base character');
  assert.deepEqual(expand(record.ranges),new Set(points.filter(cp => available.has(cp))),name + ' subset coverage');
}
assert.deepEqual(Object.keys(theme.folderNames),[]);
assert.deepEqual(Object.keys(theme.folderNamesExpanded),[]);
// Every catalogued file keeps its own icon. The remaining names are aliases of one, and the file search lists them all.
const files=new Map([...Object.entries(theme.fileNames),...Object.entries(theme.fileExtensions).map(([key,path])=>['*.'+key,path])]);
for(const row of catalogue){
  const key=(row.kind==='name'?'':'*.')+row.key;
  assert.equal(files.get(key),row.path,key);
  files.delete(key);
}
for(const [key,path] of files)assert.ok(catalogue.some(row=>row.path===path),key);
for(const page of ['index.html','zh-CN.html']){
  const listed=[...readFileSync(resolve(root,'docs',page),'utf8').matchAll(/ data-a="([^"]+)"/g)].flatMap(match=>match[1].split(' '));
  assert.deepEqual(listed.sort(),[...files.keys()].sort(),page);
}
assert.equal(new Set(catalogue.map(row=>row.path)).size,catalogue.length);
for(const lang of ['en','zh'])assert.deepEqual(Object.keys(copy[lang].scenes),['chat','diff','agents','files']);
assert.ok(existsSync(resolve(root,'docs/vendor/NOTICE.txt')));
console.log(`Passed: bilingual pages/READMEs/examples, eight whole-window previews + thirteen 2880px masters, paper textures, cover, specimens and identity; metadata, sizes, links, alt text, unique IDs and no-JS fallbacks. Store gallery ${(total/1024).toFixed(0)} KiB.`);
