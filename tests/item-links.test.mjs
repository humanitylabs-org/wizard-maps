// node --test tests/item-links.test.mjs (wizard-os#2017): what a link to one saved place does in the page.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import vm from 'node:vm';

const src = readFileSync(new URL('../web/app.js', import.meta.url), 'utf8');
const code = src.slice(src.indexOf('let linkSeq = 0;'), src.indexOf('// ---- credits ---'));
const A = { id: 'place-a', name: 'Blue Cafe' }, B = { id: 'place-b', name: 'Pier' };
function page({ places = [], answers = [], panel = null, sheets = [] } = {}) {
  const log = [];
  const c = vm.createContext({
    ui: { places, panel }, setTimeout: f => f(), store: { set() {} }, drawSaved() {}, el: () => ({}), setFollow() {}, document: { querySelectorAll: () => sheets },
    api: async () => { const a = answers.shift(); if (a instanceof Error) throw a; return { places: await a }; },
    WzSheet: { close: s => log.push('close ' + s) }, closePanel: () => log.push('panel closed'),
    showPlace: p => log.push('show ' + p.name), say: m => log.push(m),
    location: { hash: '', pathname: '/maps/', search: '' }, history: { state: null, replaceState() { c.location.hash = ''; } },
  });
  vm.runInContext(code, c);
  return { log, c, tap: id => { c.location.hash = '#place=' + id; return c.openLinked(); } };
}
const drop = () => new TypeError('Failed to fetch');

test('a place saved a moment ago opens, over an open sheet, and the link is dropped', async () => {
  const p = page({ places: [A], answers: [[A, B]], sheets: ['saved'] });
  await p.tap('place-b');
  assert.deepEqual(p.log, ['close saved', 'show Pier']);
  assert.equal(p.c.location.hash, '');
});
test('a read Wizard drops is asked again; out of reach, the kept list still opens it', async () => {
  const p = page({ answers: [drop(), [A]] });
  await p.tap('place-a');
  assert.deepEqual(p.log, ['show Blue Cafe']);
  const away = page({ places: [A], answers: [drop(), drop(), drop()] });
  await away.tap('place-a');
  assert.deepEqual(away.log, ['show Blue Cafe']);
});
test('a place that is gone, or cannot be looked up, says so and leaves no other place open', async () => {
  const gone = page({ places: [A], answers: [[B]], panel: 'place' });
  await gone.tap('place-a');
  assert.equal(gone.log[0], 'panel closed');
  assert.match(gone.log[1], /not saved in Maps any more/);
  const away = page({ answers: [drop(), drop(), drop()] });
  await away.tap('place-a');
  assert.match(away.log[0], /could not look that place up/);
});
test('the newest of two quick links wins', async () => {
  let go;
  const p = page({ answers: [new Promise(r => { go = r; }), [A, B]] });
  const first = p.tap('place-a');
  await p.tap('place-b');
  go([A, B]);
  await first;
  assert.deepEqual(p.log, ['show Pier']);
});
