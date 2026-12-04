const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { test } = require('node:test');
const { runInNewContext } = require('node:vm');

const html = readFileSync(join(__dirname, '../portfolio/index.html'), 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const sectionTops = {
  '#profile': 96,
  '#skills': 380,
  '#vpsync': 690,
  '#vp-shoot': 1490,
  '#rokoko': 2400,
  '#contact': 2900
};
const pageHeight = 3100;

function openPage(hash, height) {
  const maxScroll = pageHeight - height;
  const anchorScroll = target => Math.min(sectionTops[target] - 24, maxScroll);
  const windowEvents = new Map();
  const documentEvents = new Map();
  const observers = [];
  const links = Object.keys(sectionTops).map((anchor, index) => {
    const classes = new Set(index === 0 ? ['active'] : []);
    const attributes = new Map(index === 0 ? [['aria-current', 'location']] : []);
    return {
      hash: anchor,
      classList: {
        add: name => classes.add(name),
        remove: name => classes.delete(name),
        contains: name => classes.has(name)
      },
      getAttribute: name => attributes.get(name),
      setAttribute: (name, value) => attributes.set(name, value),
      removeAttribute: name => attributes.delete(name)
    };
  });
  const window = {
    location: { hash },
    scrollY: anchorScroll(hash),
    getComputedStyle: () => ({ scrollMarginTop: '24px' }),
    addEventListener: (event, handler) => windowEvents.set(event, handler)
  };
  const document = {
    documentElement: { clientHeight: height, scrollHeight: pageHeight },
    querySelectorAll: selector => {
      assert.equal(selector, '.page-index a');
      return links;
    },
    querySelector: selector => ({
      getBoundingClientRect: () => {
        const top = selector === 'footer' ? 3010 : sectionTops[selector];
        return { top: top - window.scrollY, bottom: pageHeight - window.scrollY };
      }
    }),
    addEventListener: (event, handler) => documentEvents.set(event, handler)
  };
  document.scrollingElement = document.documentElement;
  class IntersectionObserver {
    constructor(callback) { observers.push(callback); }
    observe() {}
    disconnect() {}
  }
  window.IntersectionObserver = IntersectionObserver;
  runInNewContext(script, { document, window, IntersectionObserver });

  function scrollTo(position) {
    window.scrollY = position;
    windowEvents.get('scroll')?.();
    observers.forEach(update => update());
  }

  function requestAnchor(target) {
    const changesHash = window.location.hash !== target;
    documentEvents.get('click')?.({
      button: 0,
      target: { closest: () => ({ hash: target }) }
    });
    window.location.hash = target;
    windowEvents.get('popstate')?.({ type: 'popstate' });
    if (changesHash) windowEvents.get('hashchange')?.({ type: 'hashchange' });
  }

  return {
    scrollTo,
    requestAnchor,
    restoreHistory(target) {
      window.location.hash = target;
      windowEvents.get('popstate')?.({ type: 'popstate' });
      windowEvents.get('hashchange')?.({ type: 'hashchange' });
    },
    finishScroll: () => windowEvents.get('scrollend')?.(),
    maxScroll,
    activeSection() {
      const active = links.filter(link => link.classList.contains('active'));
      assert.equal(active.length, 1);
      assert.equal(active[0].getAttribute('aria-current'), 'location');
      return active[0].hash;
    },
    navigateTo(target) {
      requestAnchor(target);
      scrollTo(anchorScroll(target));
    }
  };
}

test('initial Rokoko anchor stays active when a tall viewport clamps its scroll', () => {
  const page = openPage('#rokoko', 1010);
  assert.equal(page.activeSection(), '#rokoko');
});

test('explicit Rokoko and Contact navigation can share one clamped scroll position', () => {
  const page = openPage('#contact', 1010);
  page.navigateTo('#rokoko');
  assert.equal(page.activeSection(), '#rokoko');
  page.navigateTo('#contact');
  assert.equal(page.activeSection(), '#contact');
});

test('manual scrolling reaches Contact with either a stale Profile or Rokoko fragment', () => {
  for (const staleHash of ['#profile', '#rokoko']) {
    const page = openPage(staleHash, 850);
    page.scrollTo(1450);
    assert.equal(page.activeSection(), '#vp-shoot', `mid-page with ${staleHash}`);
    page.scrollTo(page.maxScroll - 30);
    assert.equal(page.activeSection(), '#rokoko', `above the bottom with ${staleHash}`);
    page.scrollTo(page.maxScroll);
    assert.equal(page.activeSection(), '#contact', `at bottom with ${staleHash}`);
  }
});

test('interrupted anchor scrolling returns the active state to the viewport', () => {
  const page = openPage('#profile', 850);
  page.requestAnchor('#rokoko');
  page.scrollTo(1450);
  assert.equal(page.activeSection(), '#rokoko');
  page.finishScroll();
  assert.equal(page.activeSection(), '#vp-shoot');
});

test('Back keeps Contact active when restoring a Profile entry at the same bottom offset', () => {
  const page = openPage('#profile', 850);
  page.scrollTo(page.maxScroll);
  assert.equal(page.activeSection(), '#contact');
  page.navigateTo('#contact');
  assert.equal(page.activeSection(), '#contact');
  page.restoreHistory('#profile');
  assert.equal(page.activeSection(), '#contact');
});

test('clicking the current Rokoko hash still activates its clamped anchor', () => {
  const page = openPage('#rokoko', 1010);
  page.scrollTo(1450);
  page.scrollTo(page.maxScroll);
  assert.equal(page.activeSection(), '#contact');
  page.navigateTo('#rokoko');
  assert.equal(page.activeSection(), '#rokoko');
});
