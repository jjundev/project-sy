주어(S)·동사(V)·목적어(O)·보어(C)에만 밑줄을 긋고, 기본값은 `/` 구분선만 보이는 상태로 숨겼다가 상단 버튼으로 켜고 끄는 밑줄 시스템을 설계합니다.

## 요청 사항 정리
| # | 요청하신 내용 | 바뀌는 결과 |
|---|---|---|
| 1 | "밑줄은 주어랑 동사, 목적어, 보어에만 친다." | 수식어(`mod`)·연결어(`conn`) 밑줄은 사라지고, S·V·O·C에 해당하는 부분에만 밑줄이 표시됩니다. |
| 2 | "상단 버튼을 통해 감출수 있고, 감춘 채로 / 만 있는 상태를 기본값으로 한다." | 문장을 열면 기본으로 `/` 구분선만 보이고 밑줄은 숨겨집니다. 상단 토글 버튼을 누르면 밑줄이 나타나고 다시 누르면 숨겨집니다. |

## 말씀하시지 않아 제가 정한 선택   (❓ 답변 필요)
| # | 상황 | 제가 고른 안 | 다른 선택지 |
|---|---|---|---|
| 3 [confirmed by default] | 한 구절 안에 S+V나 V+O가 함께 묶여 있을 때 (예: `When you face`, `saw a small brick building`) | **단어 범위별 밑줄**: 구절은 그대로 두고, 구절 안의 S·V·O·C 단어에만 각각 밑줄을 긋습니다. | **구절 단위 밑줄**: S/V/O/C가 포함된 구절 통째로 밑줄 (기존 `chunks[].role` 확장, 데이터 단순) |
| 4 [confirmed by default] | 밑줄의 시각적 구분 | **S·V·O·C 4색 밑줄** (글자 표시는 없음) | **단일 색 밑줄** (파란색 통일) / **밑줄 + 작은 S·V·O·C 라벨 표시** |
| 5 [confirmed by default] | 상단 버튼 배치 | **별도 `'성분'` 버튼 추가** (단축키 `S`, 기본 꺼짐). 기존 `'원문'`(R) 버튼은 `/`까지 숨기는 용도로 유지 | 기존 `'원문'` 버튼 하나로 3단계 순환 (`/`만 → 성분 표시 → 원문) |
| 6 [confirmed by default] | 이번 리딩파워 Ch1~3 HTML 3개(60지문·459문장) 반영 여부 | **템플릿 개편 + 방금 만든 Ch1~3 HTML 3개까지 모두 재생성** (S·V·O·C 태깅 포함) | 템플릿과 스킬 규격만 먼저 개편 (기존 HTML은 그대로 둠) |
| 7 | 기존 `core`/`mod`/`conn`이 들어 있는 예전 HTML·JSON 호환 | 기존 `role` 값은 검증 통과·렌더링 깨짐 없이 하위 호환 유지 | 예전 `mod`/`conn` 필드를 스키마에서 완전히 제거 |
| 8 | 문장을 넘길 때 `'성분'` 토글 상태 | 세션 중 켜 두면 다음 문장으로 넘어가도 켜진 상태 유지 (새로고침하면 기본값인 꺼짐으로 복귀) | `localStorage`에 저장해 새로고침 후에도 유지 |

`#3`을 **단어 범위별 밑줄**로 하면 수식어·접속사(`When`, `a small brick` 중 수식어 등)를 빼고 정확히 S·V·O·C만 그릴 수 있지만, 리딩파워 459문장에 대해 S·V·O·C 단어 태깅 작업(병렬 에이전트 재실행)이 한 번 더 필요합니다.

**따르는 기존 규칙:** 원문 모드(`data-raw-mode="true"`)를 켜면 구분선(`/`)과 밑줄을 함께 숨깁니다 (`.agents/skills/english-reading-html/assets/template.html:372-375`).
**포함하지 않은 것:** 기존에 만들어 둔 다른 교재 HTML(NE능률 Lesson 3·4, 올림포스 등) 일괄 재태깅 — 요청 범위를 넘어섭니다.

## Implementation spec

### Components & Files to touch
1. `.agents/skills/english-reading-html/assets/template.html`
   - CSS:
     - Define role colors for `--role-s`, `--role-v`, `--role-o`, `--role-c` (light & dark themes).
     - Remove unconditional underline rules on `.token[data-role="core|mod|conn"] .word` (currently lines 357–359).
     - Gate S/V/O/C underlines behind `.reading-stage[data-show-svoc="true"]`.
     - If #3 = word-level spans: style `.svoc-span[data-svoc="s|v|o|c"]` with `box-shadow: inset 0 -2px 0 var(--role-...)` only when `data-show-svoc="true"` and `data-raw-mode="false"`.
     - Fix existing bug at line 1141 where `data-raw-mode="false"` is hardcoded instead of `data-raw-mode="${rawMode}"`, and emit `data-show-svoc="${showSvoc}"`.
   - HTML header (`.header-right`, around line 941):
     - Add `<button class="icon-btn" id="svocToggle" type="button" aria-pressed="false" aria-label="문장 성분 밑줄 전환" title="성분 밑줄 (S)" hidden>성분</button>` (if #5 keeps separate button).
   - JS state & events:
     - Add `let showSvoc=false;` (default OFF, `/`-only view).
     - Update `syncPanels()` to show/hide `svocToggle` on `p.type==='lesson'` and sync `aria-pressed`.
     - Bind `svocToggle` click & `S` key shortcut (matching `rawToggle`/`R` key guard).
     - When `rawMode` is turned ON, `/` and SVOC underlines are both hidden via CSS (`.reading-stage[data-raw-mode="true"]`).
2. `.agents/skills/english-reading-html/scripts/validate_content.py`
   - Accept optional `svoc` field on chunks (or sentence-level `svoc` spans) while preserving full backward compatibility with `role` (`core`/`mod`/`conn`).
   - Validate SVOC tags (`s`, `v`, `o`, `c`) and ensure text reconstruction matches `chunk.word` / `sentence.en` if word-level spans are chosen.
3. `.agents/skills/english-reading-html/references/content-schema.md` & `SKILL.md`
   - Document the new SVOC underline field, default-hidden behavior, and top `성분` toggle.
4. `.agents/skills/english-reading-html/tests/test_runtime.cjs` & `tests/`
   - Add assertions verifying default `showSvoc === false`, `svocToggle` presence, and `data-show-svoc` toggling.
5. (If #6 confirmed) Re-annotate `ch1_lesson.json`, `ch2_lesson.json`, `ch3_lesson.json` with S/V/O/C spans (parallel agents over the 10 batches), validate, and re-render the 3 HTML files in `output/`.

### Execution note
- Template/validator/schema updates stay in main (small, coupled files).
- If #6 = re-tag all 459 sentences, fan out across 10 parallel agents (same batch split as before) writing only SVOC annotations back into each batch JSON, then merge & validate in main. Return short summaries (`OK:` / error counts) only.

### Technical choices
| # | Choice | Answer | Why |
|---|---|---|---|
| 9 | Data format for SVOC (if #3 = word-level) | Optional `spans` array inside each chunk: `[{"text":"We","svoc":"s"},{"text":"learn","svoc":"v"}]` (omit `svoc` for non-SVOC words) | Guarantees `chunks[].word` remains unchanged and exact-match validated without breaking existing templates (`validate_content.py:66`) |
| 10 | Bug fix on navigation | Bind `data-raw-mode="${rawMode}"` in `lesson()` instead of hardcoded `"false"` | Currently `rawMode` resets visually on page change (`template.html:1141`) |
| 11 | Underlines in Print CSS | Hide underlines unless `data-show-svoc="true"` | Matches screen state consistently |
