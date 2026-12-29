const { test } = require('node:test');
const assert = require('node:assert/strict');
const search = require('../site/assets/search.js');

global.window = {};
require('../site/assets/catalog.js');
const items = window.TTT_CATALOG.items;

test('common spellings resolve to the correct curated vision paper', () => {
  for (const [id, queries] of [
    ['2512.01643', ['vit^3', 'ViT³', 'ViT3', 'ViTTT', 'ViT$^3$', '$\\text{ViT}^{3}$']],
    ['2605.02772', ['t^5', 'T⁵', 'T5', 'T$^{5}$', 'Transformer-to-TTT', 'SD3.5-T5', 'DiT⁵']],
  ]) {
    const paper = items.find(p => p.arxiv === id);
    assert.ok(paper.curated);
    for (const q of [...queries, id, paper.title]) {
      const matches = search.matcher(q);
      assert.ok(matches(search.index(paper)), q);
    }
  }
});

test('model queries distinguish ET⁵ and ViT3Flow from the original models', () => {
  const et5 = {title: 'ET$^5$: Efficient Initialization'};
  assert.equal(search.title(et5), 'ET⁵: Efficient Initialization');
  assert.ok(search.matcher('ET5')(search.index(et5)));
  assert.ok(!search.matcher('T^5')(search.index(et5)));
  assert.ok(!search.matcher('ViT³')(search.index({title: 'ViT3Flow'})));
  assert.match(search.title(items.find(p => p.arxiv === '2605.02772')), /^T⁵ · Linearizing/);
});
