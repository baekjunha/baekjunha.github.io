# Live Portfolio Evidence-Slot Shell Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `portfolio/index.html`을 클릭 없이 읽는 단일 스크롤 포트폴리오로 바꾸고, 나중에 영상·이미지만 교체할 수 있는 증빙 슬롯과 우측 고정 목차를 제공한다.

**Architecture:** 기존 정적 HTML 구조와 인라인 CSS·JavaScript 방식을 유지한다. 한 페이지 안에 프로필, 역량 요약, VPSync, VP 촬영, Rokoko, Contact를 배치하고, 각 미디어 위치는 고유한 `data-evidence-slot`으로 식별한다. PowerShell 검증 스크립트가 구조, 문구, 슬롯, 접근성, 공개 금지 표식 부재를 검사한다.

**Tech Stack:** HTML5, CSS, vanilla JavaScript, PowerShell

**Spec:** `docs/superpowers/specs/2026-12-04-portfolio-evidence-first-design.md`

## Global Constraints

- 한국어 단일 페이지로 작성한다.
- 감성 문구 없이 사실, 역할, 기술, 상태만 적는다.
- 채용담당자가 프로젝트 배경지식이 없다고 가정해 일반어를 먼저 쓴다.
- 프로젝트 세부 내용을 보기 위해 다른 페이지를 클릭할 필요가 없어야 한다.
- 데스크톱에서는 우측 고정 목차, 1100px 이하에서는 상단 가로 목차를 사용한다.
- VP 촬영은 완료 증빙이 없으므로 `촬영 자료 준비 중` 상태로 표시한다.
- Rokoko는 보조 경험으로 배치하고 같은 테이크 비교 영상이 아직 없다고 표시한다.
- VPSync 저장·불러오기 통합은 공개 작업 기록의 설명과 캡처에서 직접 보이는 항목을 구분한다.
- 숲 이미지는 사용 조건 확인 전 새 페이지에 재사용하지 않는다.
- `[후보 있음]`, `[자료 필요]`, `[검증 필요]`, `[범위 확인]`, `[공개 제외]`, `[싱크 확인]` 같은 편집 표식을 공개 HTML에 넣지 않는다.
- 기존 `vpsync.html`과 `mars-camtrack-vp.html` 파일은 변경하지 않는다.

## Review Focus

- 증빙 슬롯이 누락되면 이후 자료 교체가 불가능하다 — 검증 스크립트가 6개 고유 슬롯을 검사한다.
- 우측 목차의 링크가 실제 섹션과 다르면 탐색이 깨진다 — 모든 앵커와 섹션 ID를 대조한다.
- 모바일에서 목차가 본문을 가릴 수 있다 — CSS 미디어쿼리와 모바일 상단 목차 클래스를 검사한다.
- 미검증 작업이 완료형으로 보일 수 있다 — VP·Rokoko 상태 문구와 VPSync 귀속 문구를 검사한다.
- 편집 표식이나 내부 작업 메모가 노출될 수 있다 — 금지 표식 검사를 수행한다.

---

### Task 1: 단일 페이지 증빙 슬롯 셸 구현

**Files:**
- Create: `tools/validate_portfolio_page.ps1`
- Modify: `portfolio/index.html`

**Interfaces:**
- Consumes: 승인된 목차와 `portfolio/.working/portfolio-draft.md`의 검토된 사실 문구
- Produces: 고유 슬롯 `vpsync-overview`, `vpsync-control`, `vpsync-review`, `vp-final`, `vp-tracking`, `rokoko-sync`

- [ ] **Step 1: 실패하는 구조 검증 스크립트 작성**

스크립트는 `portfolio/index.html`을 읽어 다음을 단언한다.

- 섹션 ID: `profile`, `skills`, `vpsync`, `vp-shoot`, `rokoko`, `contact`
- 우측 목차 링크가 모든 섹션을 가리킴
- 6개 `data-evidence-slot` 값이 정확히 한 번씩 존재함
- `page-index`가 sticky이고 1100px 이하 미디어쿼리에서 모바일 형태로 바뀜
- `<main>`, `<nav aria-label="포트폴리오 목차">`, 미디어 자리의 접근 가능한 설명 존재
- VP의 `촬영 자료 준비 중`, Rokoko의 `같은 테이크 비교 영상 준비 중`, VPSync의 `공개 작업 기록` 귀속 문구 존재
- 6개 편집 표식과 감성 문구 `쌓고 있습니다`, `연결하는 제작 경험`, `도전`이 없음

- [ ] **Step 2: 검증 스크립트의 RED 확인**

Run: `powershell -NoProfile -ExecutionPolicy Bypass -File tools/validate_portfolio_page.ps1`

Expected: FAIL because the current page has separate project cards, lacks the six evidence slots, and lacks the sticky index.

- [ ] **Step 3: `portfolio/index.html`을 단일 스크롤 구조로 교체**

현재 색상, 타이포그래피, 최대 폭을 유지하면서 다음 순서로 작성한다.

1. 프로필
2. 역량 요약
3. VPSync
4. VP 촬영
5. Rokoko 적용
6. Contact

각 슬롯은 중립적인 `영상 준비 중` 또는 `비교 영상 준비 중` 상태를 표시하며, 이후 해당 요소만 `<video autoplay muted loop playsinline>` 또는 이미지로 교체할 수 있다는 HTML 주석을 둔다.

- [ ] **Step 4: 데스크톱·모바일 목차 동작 구현**

데스크톱에서는 어두운 빌보드형 목차를 sticky로 배치한다. `IntersectionObserver`로 현재 섹션 링크에 `active` 클래스를 적용한다. 1100px 이하에서는 본문 위의 가로 스크롤 목차로 전환한다.

- [ ] **Step 5: GREEN 확인**

Run: `powershell -NoProfile -ExecutionPolicy Bypass -File tools/validate_portfolio_page.ps1`

Expected: PASS with section, slot, navigation, copy, and banned-marker counts.

- [ ] **Step 6: Git 범위 검증**

Run: `git diff --check`

Expected: exit 0.

Run: `git status --short`

Expected: only the plan, validator, and `portfolio/index.html` are changed.

- [ ] **Step 7: 커밋**

```bash
git add docs/superpowers/plans/2026-12-04-live-portfolio-shell.md tools/validate_portfolio_page.ps1 portfolio/index.html
git commit -m "feat: add evidence-slot portfolio landing page"
```

## Self-Review Notes

- 공개 페이지 구현만 포함하고 실제 영상 변환·압축·배포는 제외했다.
- 기존 상세 페이지는 링크 호환을 위해 유지하지만 새 홈의 핵심 정보를 위해 방문할 필요는 없다.
- 정적 HTML에 과한 빌드 도구를 추가하지 않고 PowerShell 구조 검증만 추가한다.
