const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { test } = require('node:test');
const { runInNewContext } = require('node:vm');

const html = readFileSync(join(__dirname, '../portfolio/index.html'), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const gifInitializer = script.slice(0, script.indexOf("const links="));

function createImage() {
  const attributes = new Map([
    ['src', 'media/poster.png'],
    ['loading', 'lazy']
  ]);
  const listeners = new Map();

  return {
    alt: 'portfolio demo',
    dataset: { gif: 'media/demo.gif' },
    isConnected: true,
    loading: 'lazy',
    src: 'media/poster.png',
    before() {},
    addEventListener(event, handler) { listeners.set(event, handler); },
    getAttribute(name) { return attributes.get(name); },
    setAttribute(name, value) { attributes.set(name, value); }
  };
}

test('GIFs stay on their posters until the visitor starts playback', () => {
  const images = [createImage(), createImage(), createImage()];
  let fetchCount = 0;

  const document = {
    baseURI: 'https://baekjunha.github.io/portfolio/',
    createElement(tag) {
      return {
        tag,
        className: '',
        textContent: '',
        type: '',
        append() {},
        addEventListener() {},
        setAttribute() {}
      };
    },
    querySelectorAll(selector) {
      assert.equal(selector, 'img[data-gif]');
      return images;
    }
  };

  runInNewContext(gifInitializer, {
    Blob,
    URL,
    Uint8Array,
    console,
    document,
    fetch() {
      fetchCount += 1;
      return Promise.resolve({ ok: true, arrayBuffer: async () => new ArrayBuffer(0) });
    },
    matchMedia: () => ({ matches: false })
  });

  assert.equal(fetchCount, 0);
  assert.deepEqual(images.map(image => image.src), [
    'media/poster.png',
    'media/poster.png',
    'media/poster.png'
  ]);
  assert.deepEqual(images.map(image => image.loading), ['lazy', 'lazy', 'lazy']);
});
