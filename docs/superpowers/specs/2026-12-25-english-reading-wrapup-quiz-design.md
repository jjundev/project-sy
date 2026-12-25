한 지문의 문장 독해가 끝나면 지문 전체 구조를 한눈에 보여주는 다이어그램형 정리 화면(`wrapup`)과 내용 이해·해석/문법/어휘를 함께 점검하는 3~4문항 퀴즈(`quizzes`)를 `english-reading-html` 공식 템플릿(토스 미니멀 스타일)과 스키마에 통합합니다.

## 요청하신 내용과 결과
| # | 요청하신 내용 | 구현 결과 |
|---|---|---|
| 1 | "한 지문에 대한 독해가 끝나면 전체 내용을 하나로 정리한 화면 하나를 띄워줘(다이어그램, 와이어프레임 같은)." | 지문의 마지막 문장 다음 페이지에 **지문 구조 정리 화면**이 나타납니다. 상단에 한 줄 핵심 요지, 중앙에 지문 전개 구조 다이어그램(흐름도 / 대조 비교 / 문제-해결 중 지문 성격에 맞는 레이아웃), 하단에 핵심 개념 카드를 토스 미니멀 스타일(순수 HTML/CSS/SVG, 오프라인 동작)로 배치합니다. |
| 2 | "그리고 그 다음에는 퀴즈 화면이 이어서 나와. 퀴즈는 단답형 or 객관식이고, 3~4문제정도." | 정리 화면 바로 다음에 지문당 **3~4문제 퀴즈**가 이어집니다. 객관식(4지선다)과 단답형(텍스트 입력)을 모두 지원하며, 풀이 결과는 브라우저에 자동 저장되고 `다시 풀기`로 재시도할 수 있습니다. |
| 3 | "1. 지문 내용에 대한 이해 / 2. 지문 해석하는 방식(문법, 어휘)등에 대한 이해 모두를 물어보는 식으로 할거야." | 모든 문항에 영역 배지(`내용 이해` / `문법·구문` / `어휘·해석`)를 표시하고, 지문당 3~4문제 안에 **내용 이해 1~2문제 + 해석·문법·어휘 1~2문제**가 반드시 섞이도록 스키마·검증·스킬 가이드를 구성합니다. |

## 정하지 않으신 부분에 대한 제 선택 (❓는 확인이 필요합니다)
| # | 상황 | 제 선택 | 다른 선택지 |
|---|---|---|---|
| 4 ❓ [confirmed] | 지문당 3~4개 퀴즈의 화면 배치 | **한 화면에 1문제씩(슬라이드형)** 표시하고, 마지막 문제에서 지문 퀴즈 점수 요약을 보여줌 | 한 페이지에 3~4문제를 세로 스크롤로 한꺼번에 표시 |
| 5 ❓ [confirmed] | 단답형 문제 채점 방식 | **정답/동의어 목록 자동 채점** (대소문자·공백·구두점 무시, 빈칸 영단어·핵심 표현 위주 출제) + 채점 후 해설 표시 | 입력 후 모범 답안·해설을 보여주고 학생이 스스로 `맞았음 / 틀렸음` 체크 |
| 6 ❓ [confirmed] | 퀴즈 푸는 중 영어 지문 다시 보기 | 기본은 숨기고, 상단 **`지문 보기` 토글**을 누를 때만 해당 지문 영어 원문을 펼쳐서 확인 | 원문 보기 없이 순수 테스트 / 원문을 화면 옆에 항상 표시 |
| 7 ❓ [confirmed] | 앞으로 새 HTML 생성 시 정리·퀴즈 포함 여부 | `english-reading-html` / `textbook-reading-html` 실행 시 **기본으로 정리+퀴즈까지 함께 생성** | 사용자가 요청할 때만 생성 (기본은 문장 독해만) |
| 8 [confirmed by default] | 다이어그램 레이아웃 종류 | 지문 논리에 따라 `flow`(순차·인과 흐름), `contrast`(A vs B 대조 → 통합), `problem_solution`(문제 → 전환 → 해결) 3종 중 하나를 자동 렌더링 | 항상 동일한 3단 흐름 박스만 사용 |
| 9 [confirmed by default] | 오답 선택 시 피드백 | 즉시 정답·오답 여부와 해당 보기 해설을 펼치고, 다른 보기도 눌러 오답 이유를 확인할 수 있음 (`다시 풀기` 지원) | 정답을 맞힐 때까지 다음으로 못 넘어가게 잠금 / 제출 후 일괄 채점 |
| 10 [confirmed by default] | 좌측 목차(Outline) 표시 | 각 지문 문장 목록 아래에 `정리`와 `퀴즈` 항목을 추가하고, 풀이 완료 상태(회색/파랑/초록 점)를 표시 | 목차에는 문장만 표시하고 정리·퀴즈는 이전/다음 버튼으로만 이동 |
| 11 [confirmed by default] | 기존 데이터 및 산출물 호환 | `wrapup`·`quizzes`가 없는 기존 JSON과 기존 `output/*.html`의 `wrapup`/`quizzes` 포맷을 모두 그대로 호환 | 새 포맷만 지원 |

> **#7 참고:** 정리·퀴즈를 기본 포함하면 지문당 생성할 학습 데이터가 늘어나 제작 시간이 조금 더 걸리지만, 별도 요청 없이도 매번 완결된 학습 세트가 만들어집니다.

**따르는 기존 규칙:**
- 외부 CDN/네트워크 없는 오프라인 단일 HTML 파일 구조 유지 (`.agents/skills/english-reading-html/SKILL.md:7`, `.agents/skills/english-reading-html/assets/template.html`)
- PDF 원문(`en`)·제공 해석(`ko`) 무변경 및 `chunks` 재구성 일치 검증 유지 (`.agents/skills/english-reading-html/scripts/validate_content.py:57-67`)
- `schema_version: 1` 유지 및 `textbook-reading-html`이 동일 `template.html`을 공유하는 구조 유지 (`.agents/skills/textbook-reading-html/scripts/build_reading_html.py:9-14`)

**포함되지 않음:**
- 기존 `output/` 폴더의 이미 생성된 HTML 파일 일괄 재생성 — 템플릿과 스킬 개편을 먼저 확정한 뒤 필요 시 별도 재생성합니다.
- AI 실시간 자유 서술형 채점 — 오프라인 단일 HTML 파일 제약상 외부 API 호출을 하지 않습니다.

---

## Implementation Spec

### 1. Data Schema Extensions (`schema_version: 1`, backward-compatible)

All new fields live optionally on each `chapters[i]` object:

```json
{
  "wrapup": {
    "layout": "flow",
    "takeaway": "한 줄 핵심 요지",
    "nodes": [
      {"range": "1~3번", "label": "도입", "title": "핵심 키워드", "text": "1~2문장 요약"}
    ],
    "conclusion": "contrast 레이아웃일 때 하단 통합 결론(선택)",
    "concepts": [
      {"title": "핵심 개념/표현", "body": "쉬운 설명"}
    ]
  },
  "quizzes": [
    {
      "type": "choice",
      "category": "comprehension",
      "title": "Q1. 글의 핵심 요지",
      "prompt": "질문 텍스트",
      "choices": ["보기1", "보기2", "보기3", "보기4"],
      "answer": "A",
      "diagnostics": ["A 해설", "B 해설", "C 해설", "D 해설"]
    },
    {
      "type": "short",
      "category": "language",
      "title": "Q3. 핵심 어휘 빈칸",
      "prompt": "When school is finished, your growth becomes __________. (자발적인)",
      "answers": ["voluntary"],
      "placeholder": "영어 단어 입력",
      "hint": "v로 시작하는 형용사",
      "explanation": "voluntary는 '자발적인'이라는 뜻의 형용사로 becomes의 보어 역할을 해요."
    }
  ]
}
```

- **Legacy compatibility**:
  - If `wrapup.nodes` is absent and `wrapup.flow` (`[{range, text}]`) is present (as in `output/2026_올림포스_전국연합학력평가_고1_선택지문_본문_학습.html`), treat `layout = "flow"` and map `flow` items to `nodes`.
  - If `quiz.type` is omitted, default to `"choice"`.
  - If `quiz.category` is omitted, render without category badge.
  - If `wrapup` or `quizzes` is omitted on a chapter, skip those pages cleanly.

### 2. Files to Touch

1. `.agents/skills/english-reading-html/assets/template.html`
   - **CSS (Toss Minimal Design System)**:
     - Reuse existing design tokens (`--bg`, `--surface`, `--pill`, `--divider`, `--fg`, `--fg-secondary`, `--muted`, `--accent`, `--accent-soft`, `--success`) and add `--danger: #f04452` / `--danger-soft: rgba(240,68,82,.1)` (dark: `#f87171` / `rgba(248,113,113,.14)`).
     - `.wrapup-*`: Hairline borderless surface blocks, SVG/CSS directional connectors (`→` / `↓` on mobile), responsive grids (`flow`: horizontal chain on wide / vertical chain on narrow; `contrast`: 2-column compare + bottom merge arrow; `problem_solution`: 3-step labeled progression).
     - `.quiz-*`: Clean Toss-style choice rows (`border-radius: 14px`, pill/surface states, clear selected/correct/wrong indicators, smooth expandable diagnostics), short-answer input bar + submit button + optional hint toggle + feedback card, collapsible `지문 보기` drawer/box inside main stage, and final score summary banner on the last quiz of a chapter.
     - Outline sub-items for `wrapup` and `quiz` with status dots (`none` / `partial` / `done`).
   - **JS Runtime**:
     - Extend `pages` builder: after each chapter's sentences, push `{type: 'wrapup', ci}` if `chapter.wrapup` exists, then `{type: 'quiz', ci, qi}` for each item in `chapter.quizzes` (or single `{type: 'quizGroup', ci}` if user picks option B on #4).
     - Persist quiz answers (`quizState: Map<string, {value, correct}>`) and visited wrapups in `localStorage` under the existing `storageKey`. Reset all clears both phrase progress and quiz state.
     - Keyboard shortcuts: keep `ArrowLeft`/`ArrowRight` navigation (disabled while typing inside short-answer `<input>`), `Enter` to submit short answer, `1-4` optional quick select for MCQ when not focused in input.
     - `지문 보기` toggle renders the chapter's numbered English sentences in a clean collapsible block.
2. `.agents/skills/english-reading-html/scripts/validate_content.py`
   - Validate optional `chapter.wrapup` (`takeaway`, `layout` in `flow|contrast|problem_solution`, `nodes` or legacy `flow`, optional `concepts`).
   - Validate optional `chapter.quizzes` (list of 1–6 items; `type` in `choice|short`; `category` in `comprehension|language|grammar|vocab` when present; for `choice`: 2–5 choices, valid `answer` letter `A`–`E`, matching `diagnostics` or `explanation`; for `short`: non-empty `answers` list + `explanation`).
3. `.agents/skills/textbook-reading-html/scripts/build_reading_html.py`
   - Keep `validate_data` compatible and add the same optional validation for `wrapup` and `quizzes` if present.
4. `.agents/skills/english-reading-html/references/content-schema.md` & `SKILL.md`
   - Document `wrapup` diagram authoring rules and `quizzes` balanced authoring rules (3–4 questions per passage mixing comprehension + grammar/vocab, mixing choice + short-answer).
5. `.agents/skills/textbook-reading-html/SKILL.md`
   - Sync wrapup + quiz authoring guidance.
6. `.agents/skills/english-reading-html/references/design-reference.json`
   - Update `css_sha256` and template metadata.
7. Tests:
   - `.agents/skills/english-reading-html/tests/test_pipeline.py`: add unit tests for valid/invalid `wrapup` and `quizzes` (both `choice` and `short`, plus legacy `flow` compatibility).
   - `.agents/skills/english-reading-html/tests/test_runtime.cjs`: verify page generation, MCQ & short-answer grading, normalization, `localStorage` persistence, and backward compatibility with lessons lacking `wrapup`/`quizzes`.
   - Browser visual verification on local preview (desktop 1440×900 light/dark + mobile 390×844) for wrapup diagram layouts and both quiz types.

---

## Technical Choices

| # | Choice | Answer | Why |
|---|---|---|---|
| 12 | Short-answer normalization | Trim whitespace, lowercase, collapse internal spaces, strip trailing punctuation (`. , ! ?`) | Prevents unfair false negatives on capitalization or trailing periods in offline grading |
| 13 | Danger / error color token | Light `#f04452` (`rgba(240,68,82,.10)` soft), Dark `#f87171` (`rgba(248,113,113,.14)` soft) | Matches Toss Design System red token and WCAG AA contrast |
| 14 | Keyboard guard during short-answer input | Existing `event.target.matches('select,input,textarea,button,summary,a')` guard (`template.html:932`) | Prevents arrow keys or `R`/`[`/`]` shortcuts from firing while typing an answer |
| 15 | Storage schema migration | Extend stored JSON object `{index, opened, quizzes, wrapups}` under existing `storageKey` (`template.html:727`) | Preserves existing users' saved sentence progress without breaking older localStorage payloads |
| 16 | Legacy `wrapup.flow` support | Map `wrapup.flow` → `nodes` at runtime if `nodes` is missing | Allows existing `2026_올림포스` JSON data to render in the new template with zero migration |
