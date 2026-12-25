# 영어 독해 학습 HTML 템플릿 및 스킬 문서 개편 설계

영어 독해 공부를 하는 학생의 읽기 흐름과 집중도에 맞춰 `english-reading-html` 템플릿과 작성 가이드(`SKILL.md`, `references/content-schema.md`)를 유동형 인라인 끊어읽기 리더로 개편합니다.

## 요청하신 내용의 이해

| # | 요청하신 내용 | 반영 결과 |
|---|---|---|
| 1 | "html 템플릿 수정 (영어를 공부하는 학생의 관점)" | 고정 `1600×1000` `zoom` 축소 슬라이드와 24단어 문장 강제 분할을 제거하고, 노트북·태블릿·모바일에서 자연스럽게 읽히는 유동형 학습 리더로 바꿉니다. |
| 2 | "글자 크기, 여백, 마진, 패딩" | 슬라이드용 과대 폰트(`40px`/`24px`)·과한 여백(`64px`)·빈 64px 영역(`.selected-meaning`)을 정리하고, 학습용 타이포그래피 위계(영어 본문 `22–26px`, 구절 뜻 `15–16px`, 보조 라벨 `13–14px`, 본문 폭 약 `65ch`)와 다크 모드 배경/패널 명암 분리를 적용합니다. |
| 3 | "양옆 패널" | 좌측에는 접고 펼 수 있는 **지문·문장 목차 패널**(현재 지문의 문장 이동·완료 표시), 우측에는 접고 펼 수 있는 **어휘·문법 학습 패널**을 배치합니다. |
| 4 | "본문 작성 방식 등등 + 스킬 문서 수정" | 중앙 본문의 중복 문장·2열 카드 그리드를 통합해 영어 문장 흐름 안에서 구절을 누르면 바로 아래 뜻이 열리는 인라인 끊어읽기 방식으로 바꾸고, `SKILL.md`·`content-schema.md`에 직독직해 구절 기준, 선택적 구문 역할(`role`)·품사(`pos`), 글머리 기반 문법 설명(`note`) 규칙을 반영합니다. |

## 정하지 않으신 부분의 선택   (❓ 확인 필요)

| # | 상황 | 제 선택 | 다른 선택지 |
|---|---|---|---|
| 5 ❓ **[confirmed]** | 데스크톱에서 학습 HTML을 열 때의 전체 레이아웃 | 고정 16:10 `zoom` 슬라이드를 없애고 유동형 3단 학습 리더(좌측 목차 + 중앙 본문 + 우측 어휘·문법, 양쪽 접기 가능)로 전환 | 유동형 리더 + 1클릭 '16:10 발표 모드' 병행 / 양옆 패널 없는 1단 집중 리더(문장 클릭 시 인라인 펼침) / 기존 16:10 고정 슬라이드 유지(여백·폰트만 축소) |
| 6 ❓ **[confirmed]** | 중앙 본문에서 구절별 해석을 확인하는 방식 | 상단 전체 문장과 하단 2열 카드를 하나로 통합해, 영어 문장 흐름 그대로 구절 블록을 누르면 바로 아래에 뜻이 열리는 인라인 직독직해 방식(실전 읽기 `/` 숨기기 토글 + '전체 해석' 버튼 상시 표시) | 기존 구조(상단 전체 문장 + 하단 2열 구절 카드) 유지하되 여백·버튼만 개선 / 학생이 직접 `/` 위치를 찍어보는 '직접 끊어보기' 모드 추가 |
| 7 ❓ **[confirmed]** | 데스크톱에서 문장 화면을 열었을 때 우측 어휘·문법 패널 표시 | 1280px 이상에서는 우측 패널을 기본 열림으로 두고, 어휘와 문법을 탭 전환 없이 세로로 한 번에 스크롤 표시(1280px 미만에서는 기본 접힘) | 먼저 스스로 해석하도록 데스크톱에서도 우측 패널을 기본 접힘으로 시작 / 기존처럼 어휘·문법 탭 분리 유지 |
| 8 ❓ **[confirmed]** | 새 PDF로 `lesson.json`을 작성할 때의 스킬 문서·스키마 규칙 | `schema_version: 1` 하위 호환을 유지하면서 어휘 품사(`pos`)와 구절 역할(`role`: 뼈대/수식어/연결어)을 선택 필드로 추가하고, 문법 `note`는 줄글 대신 줄바꿈 핵심 포인트(2~4항목)로 작성 | 기존 스키마 필드 그대로 두고 작성 가이드 문구만 보강 / `role` 없이 어휘 `pos`와 문법 글머리 규칙만 추가 |
| 9 ❓ **[confirmed]** | 공유 템플릿을 쓰는 `textbook-reading-html`과 기존 결과물 처리 | 같은 `template.html`을 참조하는 `textbook-reading-html/SKILL.md`의 구버전 설명(16:10, 24단어 분할)도 함께 맞추되, 이미 생성된 `output/*.html` 6개는 건드리지 않음 | `english-reading-html`만 수정 / 기존 `output/*.html`도 새 템플릿으로 일괄 재렌더링 |
| 10 **[confirmed by default]** | 영어 문장이 24단어를 넘을 때 | 문장을 중간에서 두 페이지로 쪼개지 않고 한 화면에 전체 구절을 표시 | 기존 24단어 기준 페이지 분할 유지 |
| 11 **[confirmed by default]** | 좌측 패널을 열었을 때의 내용 | 지문 목록 아래에 각 문장 번호와 학습 완료 표시를 보여주고 클릭 시 해당 문장으로 바로 이동(모바일은 드로어) | 지문 전체 영어 문단을 보여주고 현재 문장만 하이라이트하는 문맥 뷰 |
| 12 **[confirmed by default]** | 구절을 열거나 이동한 뒤 브라우저를 새로고침할 때 | 테마뿐 아니라 구절 공개 상태와 마지막 학습 위치도 `localStorage`에 자료별로 저장하고 '진행 초기화' 버튼 제공 | 기존처럼 새로고침 시 구절 공개 상태 초기화(테마만 저장) |
| 13 **[confirmed by default]** | 다크 모드를 켰을 때의 표면 구분 | 배경(`#111318`)·패널/카드 표면(`#1b1f27`)·테두리(`#2f3644`)의 명암을 분리해 구분감 확보 | 기존 단일 배경(`#111111`) 유지 |

- **5번 참고:** 16:10 고정 캔버스를 없애면 빔프로젝터 슬라이드처럼 화면 비율이 고정되지는 않지만, 노트북·태블릿·창 분할 환경에서 글자가 뭉개지거나 좌우가 텅 비는 문제가 사라집니다.
- **8번 참고:** `role`·`pos`를 선택 필드로 두므로, 기존 JSON 파일이나 `textbook-reading-html` 스크립트가 수정 없이도 새 템플릿에서 정상 렌더링됩니다.

### Lateral

| # | Technique | Candidates | Adopted / partly / rejected, and why |
|---|---|---|---|
| 5 | Assumption Inversion (`inversion`) | 1) 패널 없는 1단 집중 리더 + 인라인 펼침, 2) 유동형 리더 + 1클릭 16:10 발표 모드, 3) 2단 능동 회상 워크스페이스(우측 패널 기본 접힘) | **부분 채택** — 3단 IDE형 화면이 좁은 화면에서 본문을 압박하고 시선 분산을 유발한다는 지적을 반영해 중앙 본문 폭을 `65ch`로 고정하고 1280px 미만에서 양옆 패널을 기본 접힘으로 설정. '패널 완전 제거'와 '발표 모드 병행'은 사용자의 양옆 패널 개선 요청 및 단일 파일 복잡도를 고려해 보류하고 선택지에 남김. |
| 6, 8 | Assumption Inversion (`inversion`) | 1) 막힌 구절만 누르는 진단 모드(LingQ형), 2) 직접 `/` 끊어보기 능동 구문 연습 모드, 3) 본문 내 `role`(뼈대/수식어/연결어) 구문독해 레이어 | **부분 채택** — `role` 선택 필드는 하위 호환을 유지하면서 구문독해 가독성을 크게 높여 #8에 채택. '막힌 구절 진단'과 '직접 끊어보기'는 1차 개편 범위를 넓히므로 보류하고 선택지에 남김. |

**따르는 기존 규칙:** 오프라인 단일 HTML 유지 및 외부 네트워크/CDN 호출 금지 (`scripts/render_html.py:13-25`, `tests/test_pipeline.py:78`); 원문(`en`)·제공 해석(`ko`)·`chunks[].word` 결합 일치 검증 (`references/content-schema.md:3,38`, `tests/test_pipeline.py:45-64`); 기존 출력 파일 무단 덮어쓰기 방지 (`scripts/render_html.py:38-41`).
**포함하지 않는 것:** 원어민 음성(TTS) 재생 및 외부 사전 연동 — 오프라인 단일 HTML 제약을 유지하기 위해 제외합니다. 기존 `output/*.html` 6개의 JSON 본문(`role`, `pos`) 재작성 — 하위 호환으로 그대로 열리며 콘텐츠 재작성은 별도 작업입니다.

---

## Implementation Spec

### 1. Files to Touch
- `.agents/skills/english-reading-html/assets/template.html` — CSS 토큰 통합, 유동형 3단 레이아웃(좌측 목차 + 중앙 인라인 끊어읽기 + 우측 어휘·문법), 다크 모드 표면 분리, 24단어 문장 분할 제거, 실전 읽기(`/`) 토글, 전체 해석 버튼 노출, `localStorage` 진행 저장.
- `.agents/skills/english-reading-html/SKILL.md` — 템플릿 고정 규칙 및 비자명한 동작 섹션을 새 유동형 리더·작성 규칙에 맞게 갱신.
- `.agents/skills/english-reading-html/references/content-schema.md` — `vocab[].pos`, `chunks[].role` 선택 필드 및 직독직해 청크·줄바꿈 문법 `note` 작성 가이드 추가.
- `.agents/skills/english-reading-html/references/design-reference.json` — 새 템플릿 기준 메타데이터(`canvas`, `preserved`, `css_sha256` 등) 갱신.
- `.agents/skills/english-reading-html/tests/test_runtime.cjs` — 24단어 분할 제거, 인라인 구절 마크업(`data-token`), 선택 필드(`pos`, `role`) 렌더링 및 기존 JSON 하위 호환 검증.
- `.agents/skills/textbook-reading-html/SKILL.md` — 공유 `template.html` 설명(16:10 캔버스, 24단어 분할 문구) 동기화(Row 6 확정 기준).

### 2. Layout & Typography Specification (`template.html`)
- **Viewport & Grid:**
  - `body`는 일반 문서 흐름(`min-height: 100dvh`, `display: flex; flex-direction: column`), `zoom` 및 고정 `1600×1000` 제거.
  - 상단 `.chrome`(높이 `56px`, `padding: 0 20px`): 브랜드/현재 위치, 실전 읽기(`/`) 토글, 좌·우 패널 토글 버튼, 테마 토글, 지문 드롭다운(모바일/백업용).
  - 본문 `.workspace`: 3단 CSS Grid (`var(--left-w, 240px) minmax(0, 1fr) var(--right-w, 320px)`), 좌/우 패널 접힘 시 `0`으로 축소되어 중앙 `.main`이 `max-width: 760px` 중앙 정렬 유지.
  - 브레이크포인트: `>= 1280px` 양옆 패널 기본 열림(사용자 토글 기억); `768px–1279px` 좌·우 패널 기본 접힘(오버레이 또는 도킹 전환); `< 768px` 모바일 단일 컬럼 + 좌/우 드로어 + 스크림.
- **Typography Scale (Desktop / Mobile):**
  - `--text-sentence: clamp(21px, 1.8vw, 26px)` (`line-height: 1.65`, `font-weight: 600`, `max-width: 65ch`)
  - `--text-chunk-ko: 15px` (`line-height: 1.55`)
  - `--text-body: 16px` (`line-height: 1.7`)
  - `--text-ui: 14px`, `--text-meta: 13px`
- **Spacing & Colors:**
  - 본문 패딩: 데스크톱 `32px 40px`, 모바일 `20px 16px`.
  - 빈 `.selected-meaning` 요소 제거.
  - 라이트 모드: `--bg: #ffffff`, `--surface: #f6f7f9`, `--surface-elevated: #ffffff`, `--border: #dfe3eb`, `--fg: #14171f`, `--muted: #5f687a`, `--accent: #1d63ed`.
  - 다크 모드: `--bg: #111318`, `--surface: #181c24`, `--surface-elevated: #1f2530`, `--border: #2e3545`, `--fg: #eef1f6`, `--muted: #9aa3b2`, `--accent: #5b9aff`.

### 3. Center Reading Interaction & Data Flow
- **페이지 구성:** `cover` → 각 지문의 `chapter` 소개 → 문장별 `lesson`(문장당 1페이지, 24단어 분할 제거) → `recap`.
- **인라인 끊어읽기 블록:**
  - 각 `chunk`는 `<button class="chunk-item" data-token="i" data-role="core|mod|conn?">`로 문장 흐름(`display: flex; flex-wrap: wrap; align-items: flex-start`) 안에 배치.
  - 클릭 시 해당 블록 바로 아래에 한국어 뜻(`.chunk-meaning`) 표시.
  - "실전 읽기" 토글 ON 시 구절 간 `/` 구분선과 카드 테두리를 숨겨 시험지 원문처럼 연속 텍스트로 표시(구절 클릭은 그대로 동작).
  - 하단 액션 바: **전체 해석 보기/숨기기**(`#reveal`, `Space` 단축키) + 진행률(`3 / 6 구절`) + **진행 초기화**.
  - 모든 구절을 열거나 '전체 해석 보기'를 누르면 PDF 제공 전체 해석(`.whole-translation`) 표시.
- **좌측 패널(목차):** 지문별 아코디언/목록, 각 문장 번호·첫 구절 미리보기·완료 점(dot) 표시, 클릭 시 해당 문장으로 즉시 점프.
- **우측 패널(어휘·문법):** 어휘 섹션(`term`, 선택적 `pos` 배지, `meaning`, `detail`)과 문법 섹션(`note`의 `\n` 또는 `- ` 줄바꿈을 리스트/문단으로 렌더링)을 세로로 연속 배치해 스크롤 가능.

### 4. Schema Extensions (`schema_version: 1`, Backward Compatible)
- `chunks[i].role` (optional): `"core"` (주어·동사·목적어/보어 뼈대) | `"mod"` (전치사구·분사·관계절 등 수식어) | `"conn"` (접속사·전환어). 생략 시 중립 스타일.
- `vocab[i].pos` (optional): `"n."`, `"v."`, `"adj."`, `"adv."`, `"phr."` 등 품사 문자열. 생략 시 배지 미표시.
- `note` (string, required): 기존 단일 문자열 형식 유지하되 `\n` 줄바꿈으로 핵심 포인트 2~4개를 구분해 작성하도록 가이드(렌더러가 `\n` 기준으로 불릿/문단 렌더링).
- `validate_content.py`는 기존 필수 필드 및 원문 일치 검증을 유지하며 선택 필드를 거부하지 않음(필요 시 `role` 허용값 검증만 추가).

### 5. Error Handling & Testing
- `localStorage` 접근은 모두 `try/catch`로 감싸 `file://`·시크릿 모드에서도 동작.
- 검증 명령:
  1. `python3 -m unittest discover -s .agents/skills/english-reading-html/tests -v`
  2. `node .agents/skills/english-reading-html/tests/test_runtime.cjs`
  3. `python3 -m unittest discover -s .agents/skills/textbook-reading-html/tests -v`
  4. 실제 샘플 JSON으로 임시 HTML을 렌더링해 브라우저(데스크톱 1440px, 태블릿 900px, 모바일 390px, 라이트/다크 모드)에서 시각 및 인터랙션 검증.

---

## Technical Choices

| # | Choice | Answer | Why |
|---|---|---|---|
| 14 | 중복된 CSS `:root` 블록 정리 | `template.html:9,51,63,79,102`에 흩어진 5개 이상의 `:root` 덮어쓰기를 단일 디자인 토큰 블록 + `[data-theme="dark"]`로 통합 | 유지보수성과 다크 모드 명암 일관성 확보 |
| 15 | `design-reference.json` 처리 | 새 템플릿에 맞춰 `canvas`, `preserved`, `css_sha256` 갱신 | `tests/test_pipeline.py`는 `css_sha256`을 강제하지 않으나 문서-코드 불일치 방지 (`references/design-reference.json:1-13`) |
| 16 | `localStorage` 진행 상태 키 | `english-reading-progress:<source.sha256 또는 meta.title>` 사용 | 같은 브라우저에서 여러 HTML 학습 파일을 열 때 진행 상태가 섞이지 않도록 분리 |
| 17 | 키보드 단축키 확장 | `ArrowLeft`/`ArrowRight`(이전/다음), `Space`(전체 해석 토글), `R`(실전 읽기 토글), `[` / `]`(좌/우 패널 토글), `Escape`(모바일 드로어 닫기) | 입력 요소 포커스 시 무시하는 기존 가드(`template.html:202`) 유지 |
| 18 | 인쇄 스타일(`@media print`) | 헤더·푸터·좌/우 패널·토글 버튼 숨기고 현재 문장·구절 뜻·전체 해석만 출력 | 기존 `@media print` 의도(`template.html:22`)를 새 레이아웃에 맞춰 유지 |
