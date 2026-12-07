const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { test } = require('node:test');
const { runInNewContext } = require('node:vm');
const script = readFileSync(join(__dirname, '../portfolio/video-previews.js'), 'utf8');

function openPage(reduced = false) {
  let onIntersection;
  const documentEvents = {};
  const motion = { matches: reduced, addEventListener() {} };
  const videos = Array.from({ length: 3 }, () => {
    const events = {};
    const sources = [
      { dataset: { src: 'demo.webm' } },
      { dataset: { src: 'demo.mp4' } }
    ];
    return {
      sources, dataset: {}, paused: true, loadCount: 0,
      querySelectorAll: () => sources,
      addEventListener: (event, handler) => { events[event] = handler; },
      load() { this.loadCount++; },
      play() { this.paused = false; events.play?.(); return Promise.resolve(); },
      pause() {
        if (!this.paused) { this.paused = true; events.pause?.(); }
      }
    };
  });
  const document = {
    hidden: false,
    querySelectorAll: () => videos,
    addEventListener: (event, handler) => { documentEvents[event] = handler; }
  };
  class IntersectionObserver {
    constructor(callback) { onIntersection = callback; }
    observe() {}
  }
  runInNewContext(script, { document, window: { IntersectionObserver }, IntersectionObserver, matchMedia: () => motion });
  return {
    videos,
    intersect(index, visible) { onIntersection([{ target: videos[index], isIntersecting: visible }]); },
    hide(hidden) { document.hidden = hidden; documentEvents.visibilitychange(); }
  };
}

test('only the visible video receives sources and starts playing', () => {
  const page = openPage();
  assert.equal(page.videos.every(v => v.loadCount === 0 && v.sources.every(s => !s.src)), true);
  page.intersect(0, true);
  assert.deepEqual(page.videos.map(v => v.loadCount), [1, 0, 0]);
  assert.deepEqual(page.videos[0].sources.map(s => s.src), ['demo.webm', 'demo.mp4']);
  assert.deepEqual(page.videos.map(v => v.paused), [false, true, true]);
  page.intersect(0, false);
  assert.equal(page.videos[0].paused, true);
  page.intersect(0, true);
  assert.equal(page.videos[0].paused, false);
  assert.equal(page.videos[0].loadCount, 1);
});

test('reduced motion keeps visible videos paused for manual playback', () => {
  const page = openPage(true);
  page.intersect(0, true);
  assert.equal(page.videos[0].loadCount, 1);
  assert.equal(page.videos[0].paused, true);
});

test('a manually paused video stays paused after leaving and returning', () => {
  const page = openPage();
  page.intersect(0, true);
  page.videos[0].pause();
  page.intersect(0, false);
  page.intersect(0, true);
  assert.equal(page.videos[0].paused, true);
});

test('hiding the tab pauses playback and returning resumes the visible video', () => {
  const page = openPage();
  page.intersect(0, true);
  page.hide(true);
  assert.equal(page.videos[0].paused, true);
  page.hide(false);
  assert.equal(page.videos[0].paused, false);
  assert.equal(page.videos[1].loadCount, 0);
});
