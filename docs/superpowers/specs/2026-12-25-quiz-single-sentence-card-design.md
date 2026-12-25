확인문제에서 전체 지문을 스크롤로 훑지 않도록 **1문장 근거 카드(문제 아래)** 방식으로 전환하고, 다중 문장 참조 문제(8개)를 정리하며 재발 방지 검증을 추가합니다.

## 요청 정리
| # | 요청하신 내용 | 결과 |
|---|---|---|
| 1 | "문장이 3개밖에 안보여" | `max-height: 240px` 스크롤 지문 박스를 기본에서 내리고, 필요한 1문장만 잘림 없이 전체 표시합니다. |
| 2 | "문장 전체를 보는 문제는 애초에 출제하지 말고, 문장이 필요하다면 한문장만 사용하고 그 문장은 문제 아래쪽에 별도 카드로 보여줘" | 문제(`quiz-prompt`) 바로 아래, 보기·입력창 위에 **단 1개의 문장 카드(`.quiz-ref-card`)**만 표시합니다. Ch01–03의 다중 문장 참조 8문항(Ch02 4개, Ch03 4개)을 정리하고, 앞으로 2문장 이상 참조하는 문제가 생성되지 않도록 검증합니다. |

## 말씀하지 않으셔서 제가 정한 부분   (❓ 답변 필요)
| # | 상황 | 제 선택 | 다른 선택지 |
|---|---|---|---|
| 3 ❓ **[confirmed]** | 기존 다중 문장 참조 **8문항**(Ch02 4개, Ch03 4개) 처리 | 8문항 모두 **1문장 참조 또는 자기완결형 문제**로 재작성 (기존 문항 수 유지) | 8문항 삭제 / 기존 8문항만 예외 허용 |
| 4 ❓ **[confirmed]** | 우측 상단 `지문 보기` 토글 버튼 | **기본 접힘(`hidden`)으로 되돌리고** 필요할 때만 펼쳐보는 보조 토글로 유지 (열었을 때는 높이 제한 없이 전체 표시) | `지문 보기` 버튼 완전 제거 / 기본 펼침 유지 |
| 5 ❓ **[confirmed]** | `validate_content.py` 다중 문장 차단 강도 | 한 문제에서 **2문장 이상 참조 시 검증 실패(에러)**로 차단 | 경고(warning)만 출력 |
| 6 **[confirmed by default]** | 1문장 근거 카드 배치·스타일 | `quiz-prompt` 바로 아래, 보기/입력폼 위에 `.quiz-ref-card` 배치 (문장 번호 배지 + 영문 1문장 전체 + 인용구 하이라이트, 높이 제한 없음) | 질문 위쪽에 배치 |
| 7 **[confirmed by default]** | 문장 번호가 없는 문제(0-sent, 86문항) | 문장 카드를 표시하지 않고 질문과 보기/입력폼만 표시 | 첫 문장이나 대표 문장을 항상 표시 |
| 8 **[confirmed by default]** | 적용 범위 | `template.html` + `validate_content.py` + `content-schema.md` + 테스트 + Ch01–03(8문항 수정 포함) 재빌드 | 템플릿만 우선 수정 |

> ❓ `#3`: 실제 감사 결과 Ch01–03 총 186문제 중 `0문장=86`, `1문장=92`, `2문장 이상=8`(Ch01: 0, Ch02: 4, Ch03: 4)입니다. 8문항만 재작성하면 기존 186문항 구조를 그대로 지키면서 규칙을 100% 만족할 수 있습니다.

**따르는 기존 규칙:**
- `extractQuizRefs(q, maxNo)`와 `highlightPassageLine(en, quotes)` 헬퍼가 이미 구현되어 있음 (`template.html:1075-1122`).
- `choices[]` 선행 접두어(`A. `) 제거 및 거부 규칙이 이미 구현되어 있음 (`validate_content.py`).

**포함되지 않는 항목:**
- `output/` 내 올림포스 등 다른 기존 HTML 파일 재빌드 (템플릿 개선 사항은 향후 재생성 시 자동 반영).

## 구현 명세 (Implementation Spec)
1. **템플릿 (`.agents/skills/english-reading-html/assets/template.html`)**
   - `.quiz-passage`에서 `max-height: 240px; overflow-y: auto` 및 모바일 `max-height: 180px` 제거(보조 토글로 열었을 때 전체가 보이도록 복원).
   - `.quiz-ref-card` CSS 추가: `background: var(--surface); border: 1px solid var(--divider); border-left: 3px solid var(--accent); border-radius: var(--radius); padding: 14px 16px; margin: -8px 0 22px;`.
   - `quizView(p)`:
     - `#quizPassageBox`를 다시 `hidden` 기본값으로 되돌리고, `#quizPassageToggle` 초기 텍스트를 `지문 보기`(`aria-expanded="false"`)로 변경.
     - `refs.size === 1`인 경우에만 `quiz-prompt` 바로 아래(보기/입력폼 위)에 `.quiz-ref-card`를 렌더링 (번호 배지 + `highlightPassageLine(target.en, quotes)`).
2. **검증기 (`.agents/skills/english-reading-html/scripts/validate_content.py`)**
   - `validate_quizzes(..., sentence_count=None)`에서 `ref_sentences`와 본문 `N문장`/`N번 문장`을 합친 고유 문장 번호 개수가 `> 1`이면 `ValueError`로 거부.
3. **데이터 수정 (8문항만 재작성)**
   - Ch02 배치(`ch2_b1_out.json`, `ch2_b2_out.json`)의 다중 문장 참조 4문항, Ch03 배치(`ch3_b1_out.json` 등)의 다중 문장 참조 4문항을 1문장 근거 또는 자기완결형 문항으로 교체.
   - `scratch/merge_and_render.py`로 Ch01–03 재검증·재렌더링.
4. **테스트 & 문서**
   - `tests/test_runtime.cjs`: 기본 `quizPassageBox` 숨김 + `지문 보기`, 1문장 참조 시 `.quiz-ref-card` 렌더링 검증.
   - `tests/test_pipeline.py`: 2문장 이상 참조 시 `validate_quizzes` 거부 테스트 추가.
   - `references/content-schema.md`: "문장이 필요하면 최대 1문장만 참조, 다중 문장 참조 금지" 규칙 반영.

## 기술 선택 사항
| # | 선택 | 결정 | 이유 |
|---|---|---|---|
| 9 **[confirmed by default]** | `refs.size > 1`일 때 템플릿 폴백 | 레거시 HTML을 열었을 때도 첫 1문장만 카드로 표시하지 않고 카드를 생략 | 잘못된 단일 문장만 보여 오답을 유도하는 것을 방지 |
| 10 **[confirmed by default]** | `quiz-ref-card`의 줄바꿈 | `overflow-wrap: anywhere`, `max-height` 없음 | 어떤 길이의 1문장도 잘리지 않고 전체가 보이도록 보장 |
