'use strict';

// Practice module for the Riff runtime checks: items cached per section.
class SectionCache {
  constructor() {
    this.sections = new Map();
  }

  add(section, item) {
    if (!this.sections.has(section)) this.sections.set(section, []);
    this.sections.get(section).push(item);
  }

  items(section) {
    return (this.sections.get(section) || []).slice();
  }
}

module.exports = { SectionCache };
