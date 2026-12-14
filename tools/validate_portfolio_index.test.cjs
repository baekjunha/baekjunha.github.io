const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { test } = require('node:test');
const { runInNewContext } = require('node:vm');

const html = readFileSync(join(__dirname, '../portfolio/index.html'), 'utf8');
const script = html.match(/<script>\s*(const links=\[\.\.\.document\.querySelectorAll\('\.index-links a'\)\][\s\S]*?)<\/script>/)[1];
const positions = {
  '#profile': 100,
  '#vpsync': 800,
  '#control': 1150,
  '#review': 2200,
  '#rokoko': 2600,
  '#vp-shoot': 3300,
  '#vp-tracking': 3650,
  '#vp-environment': 4550,
  '#contact': 5200
};
const pageHeight = 5400;

function openPage(height = 850) {
  let scrollY = 0;
  const events = new Map();
  const location = { hash: '#profile' };
  const links = Object.keys(positions).map(hash => {
    const classes = new Set(hash === '#profile' ? ['active'] : []);
    const attributes = new Map(hash === '#profile' ? [['aria-current', 'location']] : []);
    return {
      hash,
      classList: {
        contains: name => classes.has(name),
        toggle(name, force) {
          if (force) classes.add(name);
          else classes.delete(name);
        }
      },
      getAttribute: name => attributes.get(name),
      setAttribute: (name, value) => attributes.set(name, value),
      removeAttribute: name => attributes.delete(name)
    };
  });
  const targets = new Map(Object.entries(positions).map(([hash, top]) => [hash, {
    getBoundingClientRect: () => ({ top: top - scrollY })
  }]));
  const document = {
    documentElement: { scrollHeight: pageHeight },
    querySelectorAll(selector) {
      assert.equal(selector, '.index-links a');
      return links;
    },
    querySelector(selector) { return targets.get(selector); }
  };
  const context = {
    document,
    location,
    addEventListener: (event, handler) => events.set(event, handler),
    requestAnimationFrame(callback) { callback(); return 1; }
  };
  Object.defineProperty(context, 'scrollY', { get: () => scrollY });
  Object.defineProperty(context, 'innerHeight', { get: () => height });
  runInNewContext(script, context);

  return {
    scrollTo(value) { scrollY = value; events.get('scroll')?.(); },
    setHash(hash) { location.hash = hash; events.get('hashchange')?.(); },
    active() {
      const current = links.filter(link => link.classList.contains('active'));
      assert.equal(current.length, 1);
      assert.equal(current[0].getAttribute('aria-current'), 'location');
      return current[0].hash;
    }
  };
}

test('profile is active on the initial viewport', () => {
  assert.equal(openPage().active(), '#profile');
});

test('scrolling highlights the latest visible portfolio anchor', () => {
  const page = openPage();
  page.scrollTo(1200);
  assert.equal(page.active(), '#control');
  page.scrollTo(3400);
  assert.equal(page.active(), '#vp-shoot');
});

test('the exact bottom of the page highlights Contact', () => {
  const page = openPage();
  page.scrollTo(pageHeight - 850);
  assert.equal(page.active(), '#contact');
});

test('hash navigation highlights the requested anchor immediately', () => {
  const page = openPage();
  page.setHash('#review');
  assert.equal(page.active(), '#review');
});
