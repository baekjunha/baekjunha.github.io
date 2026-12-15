const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { test } = require('node:test');

const html = readFileSync(join(__dirname, '../portfolio/index.html'), 'utf8');

function section(id) {
  const match = html.match(new RegExp(`<section\\b[^>]*\\bid="${id}"[^>]*>([\\s\\S]*?)(?=<section\\b[^>]*\\bid=|</main>)`));
  assert.ok(match, `missing #${id} section`);
  return match[1];
}

function plainText(markup) {
  return markup.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim();
}

test('first screen states a concise shared Unreal identity without role routing', () => {
  const profile = plainText(section('profile'));
  assert.match(profile, /Unreal Engine 기반 실시간 콘텐츠 제작/);
  assert.match(profile, /촬영 제어 시스템/);
  assert.match(profile, /실시간 카메라 트래킹/);
  assert.match(profile, /캐릭터 모션 적용/);
  assert.doesNotMatch(section('profile'), /focus=|직군|role-selector|role-button/);
});

test('both project introductions expose goal, direct work, and verified behavior', () => {
  for (const id of ['vpsync', 'vp-shoot']) {
    const markup = section(id);
    const text = plainText(markup);
    assert.match(markup, /class="project-summary"/);
    assert.match(markup, /class="summary-goal"/);
    assert.match(markup, /class="summary-work"/);
    assert.match(markup, /class="summary-verification"/);
    assert.match(text, /구현 목표/);
    assert.match(text, /직접 구현|직접 수행/);
    assert.match(text, /검증 내용/);
  }
});

test('documentation presents concrete verification evidence without self-disqualifying caveats', () => {
  const vpsync = plainText(section('vpsync'));
  const tracking = plainText(section('vp-shoot'));
  assert.match(vpsync, /검증 내용/);
  assert.match(vpsync, /PIE 재실행 시 버튼 갱신 및 구간 재생 확인/);
  assert.match(vpsync, /저장된 샷·프레임·필기 복원 확인/);
  assert.match(tracking, /검증 내용/);
  assert.match(tracking, /실물 카메라 모니터.*Unreal Viewport.*트래킹 반응 및 배경 투영 상태 확인/);
  assert.doesNotMatch(`${vpsync} ${tracking}`, /패키징|다중 사용자|지연 시간|위치 오차|검증 결과로 주장하지 않습니다/);
});

test('low-value references are removed while project anchors remain', () => {
  assert.doesNotMatch(html, /id="references"|href="#references"|youtube(?:-nocookie)?\.com\/embed/i);
  for (const id of ['profile', 'vpsync', 'control', 'review', 'rokoko', 'vp-shoot', 'vp-tracking', 'vp-environment', 'contact']) {
    assert.match(html, new RegExp(`id="${id}"`));
  }
});

test('narrow screens use a single-row index that does not push the profile down', () => {
  const responsive = html.match(/@media\(max-width:1100px\)\{([\s\S]*?)\n\}/g)?.join('\n') || '';
  assert.match(responsive, /\.page-index[^}]*overflow-x:auto/);
  assert.match(responsive, /\.page-index \.index-links[^}]*flex-wrap:nowrap/);
  assert.match(responsive, /\.page-index \.index-child[^}]*display:none/);
  assert.match(responsive, /\.keyboard-section-guide[^}]*display:none/);
});

test('evidence selection is manual and automatic rotation is removed', () => {
  assert.doesNotMatch(html, /portfolio-autoflow|자동 순회/);
  assert.match(html, /class="diagram-buttons"/);
  assert.match(html, /addEventListener\('click'/);
});
