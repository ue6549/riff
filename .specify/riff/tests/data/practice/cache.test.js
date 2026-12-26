'use strict';

const test = require('node:test');
const assert = require('node:assert');
const { SectionCache } = require('../src/cache');

test('items returns what was added to that section, in order', () => {
  const cache = new SectionCache();
  cache.add('a', 1);
  cache.add('a', 2);
  cache.add('b', 3);
  assert.deepStrictEqual(cache.items('a'), [1, 2]);
});

test('items of a section with nothing cached is empty', () => {
  assert.deepStrictEqual(new SectionCache().items('a'), []);
});
