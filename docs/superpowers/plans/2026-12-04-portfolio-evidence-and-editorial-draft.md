# Portfolio Evidence Inventory and Editorial Draft Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 현재 보유한 VPSync·VP 촬영·Rokoko 자료를 후보 단위로 목록화하고, 필요한 자료가 구체적으로 표시된 비공개 편집용 포트폴리오 초안을 만든다.

**Architecture:** 공개 저장소 안의 `portfolio/.working/`을 Git에서 제외한 로컬 작업 공간으로 사용한다. 원본 자료는 이동하거나 변환하지 않고 절대 경로와 증명 가능한 사실만 인벤토리에 기록하며, 초안은 자료 ID와 편집 표식을 통해 인벤토리를 참조한다. 실제 `portfolio/index.html`과 기존 상세 페이지는 이번 계획에서 수정하지 않는다.

**Tech Stack:** Markdown, PowerShell, ripgrep (`rg`), Git, 기존 정적 HTML

**Spec:** `docs/superpowers/specs/2026-12-04-portfolio-evidence-first-design.md`

## Global Constraints

- 1차 초안은 한국어로 작성한다.
- 감성 문구를 사용하지 않고 사실, 역할, 기술, 결과만 적는다.
- `portfolio/index.html`, `portfolio/vpsync.html`, `portfolio/mars-camtrack-vp.html`은 이번 계획에서 수정하지 않는다.
- 원본 자료는 복사·삭제·변환하지 않고 원본 경로만 기록한다.
- 허락이 확인되지 않은 얼굴과 교육기관 내부 화면은 `[공개 제외]`로 표시한다.
- 계정, IP, 호스트명, 네트워크 정보는 항상 비식별화 대상으로 표시한다.
- 예정, 시도, 완료, 검증 완료를 서로 다른 상태로 기록한다.
- 싱크 증빙은 같은 테이크를 우선하며, 수동 정렬 또는 리타이밍 여부를 기록한다.
- 공개 HTML 구현은 자료 확인 이후 별도 계획으로 진행한다.

## Review Focus

- `portfolio/.working/` 자료가 Git 추적 대상이 되지 않아야 한다 — Task 1에서 `git check-ignore`와 `git status`로 고정한다.
- 인벤토리의 원본 경로가 이후 이동되거나 잘못 기록될 수 있다 — Task 2에서 모든 경로에 `Test-Path` 검사를 수행한다.
- 하나의 자료가 여러 ID로 중복 등록될 수 있다 — Task 2에서 정규화된 경로 중복 검사를 수행한다.
- Rokoko 또는 VIVE Mars의 좌우 영상이 같은 테이크가 아닐 수 있다 — Task 2와 Task 4에서 대응 자료 상태와 `[싱크 확인]` 요청을 필수화한다.
- 기존 페이지의 계획 문구가 초안에서 완료 사실로 잘못 승격될 수 있다 — Task 3에서 모든 완료 표현이 인벤토리 증빙 ID를 참조하는지 검사한다.

---

### Task 1: 비공개 편집 작업 공간 보호

**Files:**
- Modify: `.gitignore`
- Create, local-only: `portfolio/.working/README.md`

**Interfaces:**
- Consumes: 설계 문서의 표식 규칙과 공개 권리 기준
- Produces: Git에 포함되지 않는 `portfolio/.working/` 경로와 표식 사전

- [ ] **Step 1: 현재 ignore 규칙이 없음을 확인**

Run: `git check-ignore -v portfolio/.working/README.md`

Expected: 출력 없음, 종료 코드 1.

- [ ] **Step 2: `.gitignore`에 로컬 작업 경로 추가**

`.gitignore`의 Misc 구간에 다음 두 줄을 추가한다.

```gitignore
.superpowers/
portfolio/.working/
```

- [ ] **Step 3: 표식 사전 작성**

`portfolio/.working/README.md`에 다음 표식과 용도를 적는다.

- `[후보 있음: 자료 ID]`
- `[자료 필요: 구체적인 장면]`
- `[싱크 확인: 자료 ID ↔ 자료 ID]`
- `[검증 필요: 주장]`
- `[범위 확인: 본인/협업/엔진/외부 에셋]`
- `[공개 제외: 사유]`

- [ ] **Step 4: 로컬 작업 경로가 무시되는지 검증**

Run: `git check-ignore -v portfolio/.working/README.md`

Expected: `.gitignore`의 `portfolio/.working/` 규칙이 출력된다.

Run: `git status --short`

Expected: `.superpowers/`와 `portfolio/.working/`이 출력되지 않는다.

- [ ] **Step 5: ignore 규칙 커밋**

```bash
git add .gitignore
git commit -m "chore: ignore local portfolio working files"
```

### Task 2: 증빙 자료 후보 인벤토리 작성

**Files:**
- Create, local-only: `portfolio/.working/evidence-inventory.md`

**Interfaces:**
- Consumes: `C:\work\baekjunha.github.io`, `C:\work\Paik_Sep_Project`의 읽기 가능한 파일
- Produces: 고유한 `VPS-*`, `VP-*`, `ROK-*` 자료 ID와 원본 경로, 증명 가능한 사실, 대응 자료 상태

- [ ] **Step 1: 인벤토리 스키마 작성**

`evidence-inventory.md`에 다음 열을 가진 표를 만든다.

`자료 ID | 원본 경로 | 프로젝트 | 유형 | 보여주는 사실 | 대응 자료 | 같은 테이크 여부 | 공개 상태 | 품질 상태 | 편집 필요 | 사용할 섹션`

- [ ] **Step 2: 미디어 후보 검색**

각 루트에서 `rg --files`로 `mp4`, `mov`, `webm`, `gif`, `png`, `jpg`, `jpeg`, `heic`를 검색한다. 결과를 프로젝트별로 분류하고 파일명만으로 용도를 단정하지 않는다.

확인된 초기 후보는 최소한 다음을 포함한다.

- `C:\work\Paik_Sep_Project\Content\Movies\IMG_1261.mp4`
- `C:\work\baekjunha.github.io\images\transformations.mp4`
- VPSync Review ID 8 원본 이미지 또는 현재 페이지가 참조하는 원본

- [ ] **Step 3: 구조·로그 후보 검색**

Blueprint 이름, Review ID, `BP_VPSessionController`, `Live Link`, `Rover`, `Mars`, `nDisplay`, `ReviewSubsystem`, `SEQ_SH020`, `Frame 950`을 `rg`로 검색한다. 화면 증빙으로 쓸 수 있는 이미지·로그·문서만 인벤토리에 등록하고 `.uasset` 자체는 증빙으로 간주하지 않는다.

- [ ] **Step 4: 자료별 상태 기록**

각 후보에 다음 중 하나를 기록한다.

- 공개 가능
- 허락 필요
- 비식별화 필요
- 내용 확인 필요
- 공개 제외

영상은 대응 자료와 같은 테이크인지 `확인`, `불일치`, `미확인` 중 하나로 기록한다.

- [ ] **Step 5: 모든 원본 경로 검증**

PowerShell로 표의 원본 경로를 추출해 각 경로에 `Test-Path -LiteralPath`를 실행한다.

Expected: 누락 경로 0개. 누락된 항목은 삭제하지 않고 `경로 재확인 필요`로 표시한다.

- [ ] **Step 6: ID와 경로 중복 검증**

PowerShell로 자료 ID 중복과 대소문자·슬래시를 정규화한 원본 경로 중복을 검사한다.

Expected: 중복 ID 0개. 같은 파일을 여러 섹션에서 쓰는 경우 새 ID를 만들지 않고 `사용할 섹션`에 복수 값을 기록한다.

- [ ] **Step 7: 인벤토리 로컬 체크포인트 확인**

Run: `git status --short`

Expected: `evidence-inventory.md`가 출력되지 않는다. 이 파일은 공개 저장소에 커밋하지 않는다.

### Task 3: 증빙 표식이 포함된 편집용 포트폴리오 초안 작성

**Files:**
- Create, local-only: `portfolio/.working/portfolio-draft.md`
- Read: `portfolio/index.html`
- Read: `portfolio/vpsync.html`
- Read: `portfolio/mars-camtrack-vp.html`

**Interfaces:**
- Consumes: Task 2의 자료 ID와 검증 상태
- Produces: 최종 공개 페이지의 문구와 증빙 슬롯을 결정하는 Markdown 초안

- [ ] **Step 1: 최종 목차 골격 작성**

다음 순서를 정확히 사용한다.

1. 프로필
2. 역량 요약
3. VPSync
4. VP 촬영
5. Rokoko 적용
6. 기술·Contact

- [ ] **Step 2: 프로필과 역량 요약 작성**

이름, 지원 가능한 역할, 핵심 기술만 적는다. 역할은 `Unreal Engine`, `Virtual Production`, `Technical Art`, `촬영·운영` 범위로 표현하고 자기평가형 형용사는 사용하지 않는다.

- [ ] **Step 3: VPSync 섹션 작성**

다음 하위 제목을 사용한다.

- 결과 영상
- 해결하려던 문제
- 직접 구현한 범위
- 시스템 구조
- 작동 증빙
- 문제 해결 사례
- 한계와 미검증 범위

완료 사실은 반드시 `[후보 있음: VPS-*]`를 참조한다. 현재 자료가 없으면 `[자료 필요: 입력과 상태 변화가 한 화면에 보이는 10~30초 장면]`으로 남긴다.

- [ ] **Step 4: VP 촬영 섹션 작성**

다음 하위 제목을 사용한다.

- 최종 촬영 영상
- 장비 구성
- 트래킹 데이터 흐름
- 직접 담당한 작업
- 캘리브레이션·현장 사진
- 결과와 한계

기존 페이지의 `촬영 예정` 문구는 증빙 확인 전까지 완료형으로 바꾸지 않는다. 실제 카메라와 CineCamera 대응 영상에는 `[싱크 확인: VP-* ↔ VP-*]`를 넣는다.

- [ ] **Step 5: Rokoko 적용 섹션 작성**

독립 대표 프로젝트처럼 확장하지 않고 VPSync의 보조 경험으로 작성한다. Sequence 2 슈트 영상과 아바타 영상에는 `[싱크 확인: ROK-* ↔ ROK-*]`를 넣고, 두 자료가 같은 테이크인지 인벤토리 상태를 함께 적는다.

- [ ] **Step 6: 외부 에셋과 기여 범위 표시**

Quixel Military Trench, Unreal Engine 기본 기능, 협업 촬영, 본인 구현을 구분한다. 불명확한 항목에는 `[범위 확인: ...]`을 넣는다.

- [ ] **Step 7: 편집 표식 검증**

Run: `rg -n "\[(후보 있음|자료 필요|싱크 확인|검증 필요|범위 확인|공개 제외)" portfolio/.working/portfolio-draft.md`

Expected: VPSync, VP 촬영, Rokoko 섹션마다 최소 1개 이상의 표식이 출력된다.

- [ ] **Step 8: 완료 표현과 증빙 참조 검토**

`구현했다`, `연결했다`, `촬영했다`, `검증했다`, `복원했다`가 포함된 문장을 검토한다.

Expected: 각 문장에 자료 ID가 있거나, 같은 단락에 `[검증 필요]`가 있다. 근거가 없으면 계획형 또는 확인 대기 표현으로 낮춘다.

- [ ] **Step 9: 공개 페이지 무변경 확인**

Run: `git diff -- portfolio/index.html portfolio/vpsync.html portfolio/mars-camtrack-vp.html`

Expected: 출력 없음.

### Task 4: 사용자용 자료 요청 목록 작성 및 인계

**Files:**
- Create, local-only: `portfolio/.working/material-request.md`
- Read: `portfolio/.working/evidence-inventory.md`
- Read: `portfolio/.working/portfolio-draft.md`

**Interfaces:**
- Consumes: Task 2의 미확인 상태와 Task 3의 모든 편집 표식
- Produces: 사용자가 자료를 찾고 공개 허락을 확인할 수 있는 우선순위 요청 목록

- [ ] **Step 1: 최우선 싱크 자료 목록 작성**

다음을 가장 위에 둔다.

1. Sequence 2 원본 슈트 영상과 같은 테이크의 아바타 영상
2. 실제 카메라 이동과 같은 테이크의 Unreal CineCamera 영상
3. VPSync 입력과 상태 변화가 동시에 보이는 화면 녹화

각 항목에 필요한 길이 `10~30초`, 식별 가능한 시작 동작, 원본 파일 경로, 수동 정렬 여부를 요청한다.

- [ ] **Step 2: 보조 자료 목록 작성**

장비 설치 사진, Live Link 설정, nDisplay 출력, Blueprint 구조, Review 저장·복원, 캘리브레이션, 현장 사진을 프로젝트별로 묶는다. 이미 후보가 있는 항목은 새로 요청하지 않고 자료 ID를 표시한다.

- [ ] **Step 3: 공개 허락과 비식별화 목록 작성**

사람 얼굴, 교육기관 내부 화면, 계정·네트워크 정보가 포함될 가능성이 있는 후보를 별도 목록으로 만든다. 허락을 받을 대상과 가림이 필요한 영역을 기록한다.

- [ ] **Step 4: 요청 중복 검증**

자료 ID와 요청 문장을 대조한다.

Expected: 같은 원본 자료를 두 번 요청하지 않는다. 하나의 파일이 여러 목적에 쓰이면 해당 목적을 한 항목 아래에 병기한다.

- [ ] **Step 5: 최종 인계 검증**

Run: `git status --short`

Expected: 공개 HTML 변경 없음, `.superpowers/`와 `portfolio/.working/` 출력 없음. 계획·설계 문서와 `.gitignore` 변경만 추적 대상이다.

사용자에게 다음 세 파일의 절대 경로를 제공한다.

- `portfolio/.working/evidence-inventory.md`
- `portfolio/.working/portfolio-draft.md`
- `portfolio/.working/material-request.md`

## Self-Review Notes

- 설계의 자료 인벤토리, 편집 표식, 최종 목차, 싱크 기준, 공개 권리, 설명 깊이를 Tasks 1~4에 배정했다.
- 공개 페이지 구현은 증빙 확정 전 수행하면 안 되므로 의도적으로 제외했다. 자료 확인 이후 별도 구현 계획을 작성한다.
- 로컬 증빙 목록과 초안은 공개 저장소에 남기지 않도록 ignore 검증을 첫 작업과 마지막 작업에 배치했다.
- 영상 메타데이터 도구는 현재 환경에서 확인되지 않았으므로 계획이 `ffprobe`에 의존하지 않게 했다.
