# Portfolio Readability and Media Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Align the portfolio evidence with its descriptions, remove the unsupported FBX interaction, show Remote Control use in the profile, and improve vertical readability.

**Architecture:** Preserve the existing single-file static portfolio and make narrow HTML, CSS, SVG, and evidence-data changes in `portfolio/index.html`. Add a Python standard-library regression test that reads the source contract without introducing a build dependency.

**Tech Stack:** Static HTML, CSS, browser JavaScript, Python `unittest`, browser visual inspection

**Spec:** `docs/superpowers/specs/2026-12-08-portfolio-readability-media-design.md`

## Global Constraints

- Preserve FBX wording in narrative copy.
- Preserve colors, font sizes, overall layout, and unrelated media.
- Add no libraries or build dependencies.
- Use smaller vertical spacing values on mobile than desktop.

## Review Focus

- Rokoko exposes four evidence nodes after `ALL`, without stale `FBX` UI, data, or autoplay state.
- CAP connects directly to IK and the SVG node count still matches the evidence-data guard.
- The profile preview consistently uses the PC/iPad Remote Control poster, WebM, MP4, fallback link, dimensions, and label.
- The content evidence shows camera/light values, while Review evidence begins with the former shot-switch video and retains the ReviewPad video second.
- The final Rokoko node uses beginner-friendly copy and the user-provided MP4, with the existing Master Sequence image used only as its poster.
- Desktop spacing increases without font-size or layout changes, and mobile spacing remains compact.

---

### Task 1: Evidence structure and media order

**Files:**
- Create: `tools/test_portfolio_feedback.py`
- Create: `portfolio/media/rokoko-shot-animation.mp4`
- Modify: `portfolio/index.html:340-451`
- Test: `tools/test_portfolio_feedback.py`

**Interfaces:**
- Consumes: Existing `evidenceData`, compact SVG nodes, media templates, and local media assets.
- Produces: A four-step Rokoko interaction and evidence media ordered according to the approved design.

- [ ] **Step 1: Write failing tests**

  Add tests named `test_rokoko_fbx_interaction_is_removed`, `test_profile_preview_uses_pc_ipad_remote_control_media`, `test_control_evidence_media_is_reordered`, and `test_final_rokoko_node_uses_plain_copy_and_supplied_video`. Assert removal of FBX UI/data/order, a direct CAP-to-IK edge, consistent profile video metadata, `demo-pc-ipad` for OUT, `demo-camera-controls` before `demo-reviewpad` for REVIEW, and the new SHOT label, description, video template, poster, and file presence.

- [ ] **Step 2: Run the focused tests and verify RED**

  Run: `python -m unittest tools.test_portfolio_feedback.PortfolioFeedbackTests.test_rokoko_fbx_interaction_is_removed tools.test_portfolio_feedback.PortfolioFeedbackTests.test_profile_preview_uses_pc_ipad_remote_control_media tools.test_portfolio_feedback.PortfolioFeedbackTests.test_control_evidence_media_is_reordered tools.test_portfolio_feedback.PortfolioFeedbackTests.test_final_rokoko_node_uses_plain_copy_and_supplied_video -v`

- [ ] **Step 3: Make the minimal HTML, SVG, and evidence-data changes**

  Remove the FBX interaction and redraw the four-node Rokoko SVG. Replace the profile preview metadata. Set OUT to the camera/light video with matching copy, prepend the shot-switch video to REVIEW, rename the final Rokoko node, and connect the supplied video through a new media template.

- [ ] **Step 4: Run the focused tests and verify GREEN**

### Task 2: Balanced vertical spacing

**Files:**
- Modify: `tools/test_portfolio_feedback.py`
- Modify: `portfolio/index.html:320-338`
- Test: `tools/test_portfolio_feedback.py`

**Interfaces:**
- Consumes: Existing final CSS cascade.
- Produces: A named desktop/mobile vertical-rhythm override.

- [ ] **Step 1: Write `test_balanced_vertical_spacing_contract`**

  Assert a `portfolio-readability-spacing` style block sets body line-height `1.75`, paragraph bottom margin `16px`, section heading margin `28px 0 12px`, contribution margin `28px 0`, diagram-card padding `24px`, and smaller values below 760px.

- [ ] **Step 2: Run the spacing test and verify RED**

  Run: `python -m unittest tools.test_portfolio_feedback.PortfolioFeedbackTests.test_balanced_vertical_spacing_contract -v`

- [ ] **Step 3: Add the minimal final CSS override without changing type size, color, grids, or media sizing**

- [ ] **Step 4: Run the spacing test and verify GREEN**

### Task 3: Full verification

**Files:**
- Verify: `portfolio/index.html`
- Verify: `tools/test_portfolio_feedback.py`

**Interfaces:**
- Consumes: Tasks 1 and 2 outputs.
- Produces: Fresh automated and visual evidence for the approved design.

- [ ] **Step 1: Run `python -m unittest tools.test_portfolio_feedback -v`.**
- [ ] **Step 2: Run `git diff --check` and inspect the scoped diff.**
- [ ] **Step 3: Serve locally and inspect the profile, VPSync, and Rokoko sections at desktop and mobile widths.**

