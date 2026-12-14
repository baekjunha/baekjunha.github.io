# Portfolio Recruiter Framing Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Keep one multi-role entry-level portfolio that gives recruiters a fast implementation-and-proof summary while giving technical reviewers documented structure, verification scope, and limitations.

**Architecture:** Preserve the existing static single-page HTML, evidence diagrams, media assets, and anchor navigation. Apply an editorial layer in `portfolio/index.html`, backed by one static regression test that protects the agreed copy and responsive behavior.

**Tech Stack:** Static HTML/CSS/JavaScript, Node.js built-in test runner, PowerShell validation

**Spec:** `docs/superpowers/specs/2026-12-14-portfolio-recruiter-framing-design.md`

## Global Constraints

- Keep one shared page for adjacent Unreal Engine and virtual production roles.
- Do not add role-selection buttons, filters, query-parameter modes, dependencies, explicit `신입` labeling, or unverified metrics.
- Preserve existing project order, evidence diagrams, media assets, and anchor URLs except `#references`.
- Default automatic evidence rotation to stopped while retaining manual start controls.

## Review Focus

- A narrow viewport must show a compact, non-wrapping horizontal index rather than a multi-row block.
- Removing `#references` must also remove its navigation link and all embedded YouTube markup.
- Project summaries must distinguish implementation goal, direct work, and verified behavior without invented numbers.
- Technical documentation must distinguish verified scope from unmeasured or unverified limitations.
- Existing `#vpsync`, `#control`, `#review`, `#rokoko`, `#vp-shoot`, `#vp-tracking`, and `#vp-environment` anchors must remain.
- Evidence rotation must remain manually startable after changing its initial state to stopped.

---

### Task 1: Lock the recruiter-facing contract

**Files:**
- Create: `tools/validate_portfolio_recruiter_view.test.cjs`
- Test: `tools/validate_portfolio_recruiter_view.test.cjs`

**Interfaces:**
- Consumes: static HTML in `portfolio/index.html`
- Produces: Node tests asserting the approved hero, project-summary, navigation, responsive-index, and auto-flow contract

- [ ] **Step 1: Write the failing static regression tests**

Assert that the HTML contains the approved umbrella headline and summary sentence; contains three non-interactive capability headings; contains `goal`, `direct work`, and `verification` summary rows for both projects; contains verification-scope notes that separate confirmed behavior from unmeasured limitations; omits `#references`, the references navigation link, and YouTube embeds; retains all required project anchors; includes a max-1100px non-wrapping horizontal index rule; and initializes every auto-flow state with `enabled:false` while retaining the manual-start label.

- [ ] **Step 2: Run the new test and verify it fails**

Run: `node --test tools/validate_portfolio_recruiter_view.test.cjs`

Expected: FAIL on the old hero copy, missing project-summary rows, references section, wrapping mobile index, and enabled auto-flow state.

### Task 2: Rewrite the shared identity and project summaries

**Files:**
- Modify: `portfolio/index.html`
- Test: `tools/validate_portfolio_recruiter_view.test.cjs`

**Interfaces:**
- Consumes: existing hero, `.skills`, `.project-intro`, and anchor structure
- Produces: `.portfolio-positioning` hero copy, two `.project-summary` blocks with `.summary-goal`, `.summary-work`, and `.summary-verification` rows, plus `.verification-scope` notes

- [ ] **Step 1: Replace the hero positioning copy**

Use `Unreal Engine 기반 실시간 제작 기능을 구현하고 검증했습니다` as the main positioning line and explain that Blueprint and real-time integration are used for shooting control, camera tracking, and character-motion application, with structure and verification documented. Keep the three capability areas as plain editorial headings with no role-selection controls.

- [ ] **Step 2: Add a structured summary to VPSync**

State the goal of controlling shots, playback, camera/light values, and review records in one flow; the Master Sequence-driven Blueprint/UMG/Remote Control implementation; and the verified automatic button refresh plus playback and ReviewPad save/restore behavior. Add a scope note that verification was performed in the documented PIE flow and does not claim packaged or multi-user validation. Do not add numeric claims.

- [ ] **Step 3: Add a structured summary to Real-time Camera Tracking**

State the goal of applying physical-camera motion to a CineCamera and nDisplay output; the Live Link transform correction, ICVFX binding, and nDisplay configuration work; and the verified tracking response plus viewport projection behavior. Add a scope note that latency and position error were not separately measured. Do not add numeric claims.

- [ ] **Step 4: Run the recruiter-view test**

Run: `node --test tools/validate_portfolio_recruiter_view.test.cjs`

Expected: hero and project-summary assertions PASS; references, responsive index, and auto-flow assertions still FAIL.

### Task 3: Reduce first-screen friction

**Files:**
- Modify: `portfolio/index.html`
- Test: `tools/validate_portfolio_recruiter_view.test.cjs`

**Interfaces:**
- Consumes: `.page-index`, `.index-links`, `.reference-section`, and `portfolio-autoflow-v10-script`
- Produces: compact mobile index, no references section, and paused initial auto-flow with manual start preserved

- [ ] **Step 1: Remove the references section and its index link**

Delete the `#references` navigation item, section, iframe, and reference-only styles that are no longer used.

- [ ] **Step 2: Make the narrow-screen index one horizontal row**

At `max-width:1100px`, set `.index-links` to `flex-wrap:nowrap`, enable horizontal overflow on `.page-index`, hide child links and the keyboard guide, and keep only Profile, Project 01, Project 02, and Contact visible.

- [ ] **Step 3: Default auto-flow to stopped**

Initialize each diagram state with `enabled:false` while retaining the existing start/stop button and manual-node behavior.

- [ ] **Step 4: Run the focused test suite**

Run: `node --test tools/validate_portfolio_recruiter_view.test.cjs tools/validate_portfolio_index.test.cjs tools/validate_portfolio_video_loading.test.cjs`

Expected: all tests PASS.

- [ ] **Step 5: Run the PowerShell validator**

Run: `powershell -NoProfile -ExecutionPolicy Bypass -File tools/validate_portfolio_page.ps1`

Expected: PASS, or update only outdated section/link expectations so they reflect the current single-page contract without weakening evidence checks.

- [ ] **Step 6: Perform desktop and narrow-screen browser checks**

Verify that the desktop first screen shows the umbrella identity and three capabilities, the narrow screen does not display a multi-row table of contents before the profile, both project summaries are readable without diagram interaction, and every diagram can still be started and controlled manually.

### Task 4: Final regression and handoff

**Files:**
- Modify if needed: `portfolio/index.html`
- Modify if needed: `tools/validate_portfolio_recruiter_view.test.cjs`

**Interfaces:**
- Consumes: completed Tasks 1-3
- Produces: verified working tree ready for user review

- [ ] **Step 1: Run all portfolio-specific Node tests**

Run: `node --test tools/*.test.cjs`

Expected: all tests PASS.

- [ ] **Step 2: Inspect the final diff**

Run: `git diff --check` and `git diff -- portfolio/index.html tools/validate_portfolio_recruiter_view.test.cjs docs/superpowers/specs/2026-12-14-portfolio-recruiter-framing-design.md docs/superpowers/plans/2026-12-14-portfolio-recruiter-framing.md`

Expected: no whitespace errors, no unrelated changes, and only the approved content and behavior changes.

