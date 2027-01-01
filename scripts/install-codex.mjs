#!/usr/bin/env node
// Copies companion files only. /theme remains the user's explicit selection step.
import {createHash} from 'node:crypto';
import {constants, copyFile, lstat, mkdir, readFile, writeFile} from 'node:fs/promises';
import {homedir} from 'node:os';
import {resolve, dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseArgs} from 'node:util';

// SHA-256 of every released file with LF line endings, oldest first. An installed copy that matches
// one is untouched and may be replaced; any other content may be the user's own work.
// The last entry is the current file, so the next release can replace it (check-extras.py tests this).
const RELEASED = {
  light: [
    '4a9abc6ea788429c43bde880c781768052262c047b69a1c845d1f1f1e4a4535a', // v0.5.0 to v0.6.5
    '53675382162bf9200b42ca64370960bf7b1735a512f20a809dc223542d3648c0', // v0.7.0 and v0.7.1
    'a35214bc795954bc8f4be5b9ad401cf9493d973b09d9adbfae7644436e67a734', // v0.8.0 and v0.8.1
    'a2c510268f002959bb59e3cdb4f8b1805c924f2211dd7853e16ca6147a7af602', // v0.8.2 and v0.8.3
  ],
  dark: [
    '2704ddd84f1d2c9c4a805d0a687ba98f30393d66a0cf7bc255dff8c12a606b59', // v0.5.0 to v0.6.5
    'e9a7f52e6eb945674cf7c871cf743291e9357cceba364ee6635297d2921e44cf', // v0.7.0 and v0.7.1
    'eee634c49ab9218d454ef5332d613689a968cea7e01564f85e12995bea1400fb', // v0.8.0 and v0.8.1
    'b35f897d7b1325107ad7deba4522b933f7a6da7183aa2fc0e0250e72b82adc19', // v0.8.2 and v0.8.3
  ],
};
const fingerprint = bytes => createHash('sha256')
  .update(bytes.toString('latin1').replaceAll('\r\n', '\n'), 'latin1').digest('hex');

// An earlier backup is never overwritten: .bak, then .2.bak, .3.bak and so on.
async function backUp(path) {
  for (let n = 1; ; n++) {
    const backup = n === 1 ? `${path}.bak` : `${path}.${n}.bak`;
    try {
      await copyFile(path, backup, constants.COPYFILE_EXCL);
      return backup;
    } catch (error) {if (error.code !== 'EEXIST') throw error;}
  }
}

async function install({'dry-run': dryRun, destination}) {
  const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
  const folder = resolve(destination || resolve(process.env.CODEX_HOME || resolve(homedir(), '.codex'), 'themes'));
  // Look at both files before writing either one.
  const files = [];
  for (const mode of ['light', 'dark']) {
    const name = `claude-paper-${mode}.tmTheme`;
    const bytes = await readFile(resolve(root, 'extras/codex', name));
    const path = resolve(folder, name);
    const stat = await lstat(path).catch(error => {if (error.code !== 'ENOENT') throw error;});
    if (stat && !stat.isFile()) throw new Error(`Nothing was changed. This is not a regular file: ${path}`);
    const found = stat && fingerprint(await readFile(path));
    const state = !stat ? 'new' : found === fingerprint(bytes) ? 'same' : RELEASED[mode].includes(found) ? 'old' : 'edited';
    files.push({path, bytes, state});
  }
  const edited = files.filter(file => file.state === 'edited').map(file => `  ${file.path}`);
  if (edited.length) throw new Error(['Nothing was changed. This content is not from any Claude Paper release, so it may be your own work:',
    ...edited, 'Move or rename it, then run this command again.'].join('\n'));

  if (!dryRun) await mkdir(folder, {recursive: true});
  for (const {path, bytes, state} of files) {
    if (state === 'same') console.log(`Already matches: ${path}`);
    else if (dryRun) console.log(`${state === 'new' ? 'Would install' : 'Would back up and update'}: ${path}`);
    else if (state === 'new') {
      await writeFile(path, bytes, {flag: 'wx'});
      console.log(`Installed: ${path}`);
    } else {
      const backup = await backUp(path);
      await writeFile(path, bytes);
      console.log(`Updated: ${path}\n  Earlier version kept as: ${backup}`);
    }
  }
  console.log('In Codex CLI run /theme and choose claude-paper-light or claude-paper-dark. config.toml was not changed.');
}

try {
  await install(parseArgs({options: {'dry-run': {type: 'boolean'}, destination: {type: 'string'}}}).values);
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
