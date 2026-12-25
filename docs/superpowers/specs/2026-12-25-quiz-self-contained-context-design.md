확인문제 화면에서 `지문 보기`를 따로 누르지 않고도 문제만 보고 바로 풀 수 있도록 지문 기본 표시·관련 문장 강조·재발 방지 규칙을 설계합니다.

## 요청 정리
| # | 요청하신 내용 | 결과 |
|---|---|---|
| 1 | "문제만 보고 바로 풀 수 있도록 해줘" | 확인문제 화면에 들어오자마자 필요한 지문/근거 문장이 화면 상단에 바로 보이고, 문제·보기에서 언급된 문장은 시각적으로 강조되어 클릭 없이 즉시 풀 수 있습니다. |
| 2 | "수정 및 재발 방지까지" | 템플릿(`template.html`) 수정, 기존 EBS 리딩파워 Ch01–03 HTML 재빌드, `validate_content.py` 검증 및 스킬 가이드라인 규칙 추가까지 함께 적용합니다. |

## 말씀하지 않으셔서 제가 정한 부분   (❓ 답변 필요)
| # | 상황 | 제 선택 | 다른 선택지 |
|---|---|---|---|
| 3 ❓ **[confirmed]** | 확인문제 화면의 지문 기본 표시 방식 | 모든 확인문제 화면에서 지문을 **기본으로 펼쳐 표시**하고 `지문 숨기기` 토글을 유지하며, 문제·보기에서 언급한 문장 번호(`2문장`, `3번 문장` 등)를 자동 강조 | 문제 본문 안에 발췌 문장만 넣고 전체 지문은 계속 숨김 / 문장 번호를 참조하는 문제에서만 자동 펼침 |
| 4 ❓ **[confirmed]** | 지칭·어법 문제의 근거 표시 방식 | 펼쳐진 지문 안에서 참조 문장(`02`, `03`, `04`, `06` 등)과 괄호/따옴표 인용 표현을 하이라이트하고, 보기는 현재 구조를 유지 | 지문 속 대명사·표현에 직접 `A`~`D` 배지를 붙여 수능형으로 표시 / 문제 바로 아래에 관련 문장만 별도 발췌 카드로 표시 |
| 5 ❓ **[confirmed]** | 수정 적용 범위 | `template.html` + `validate_content.py` + `content-schema.md`/`SKILL.md` + EBS 리딩파워 Ch01–03 HTML 3개 재빌드 | 템플릿과 Ch02만 우선 적용 / `output/` 내 올림포스 등 다른 기존 HTML까지 함께 재빌드 |
| 6 **[confirmed by default]** | 재발 방지 검증 규칙 | `validate_content.py`에 ① `choices` 선행 중복 접두어(`A. `, `B) ` 등) 거부 ② `N문장`/`N번 문장` 참조가 실제 문장 번호 범위(`1..len(sentences)`) 안인지 검사 추가 | 경고(warning)만 출력 |
| 7 **[confirmed by default]** | `지문 보기` 버튼 문구 동기화 | 펼침 상태는 `지문 숨기기`(`aria-expanded="true"`), 접힘 상태는 `지문 보기`(`aria-expanded="false"`)로 표시 | 기존처럼 `지문 보기` 고정 |
| 8 **[confirmed by default]** | 선택 필드 하위 호환 | `quiz.ref_sentences`(정수 배열) 같은 선택 필드를 허용하되 없어도 문제·보기 텍스트에서 문장 번호를 자동 파싱 (`schema_version: 1` 유지) | 필수 필드로 강제 |

> ❓ `#3`, `#4`: 현재 Ch01–03 186문제 중 170문제가 문장 번호·대명사·본문 표현·글 전체 요지를 참조하고 있어, 지문을 기본으로 펼치고 참조 문장을 강조하는 방식이 기존 데이터 수정량을 최소화하면서도 즉시 풀 수 있게 만듭니다. 반면 수능형(`A`~`D` 배지)을 택하면 해당 문제 데이터를 별도로 재작성해야 합니다.

**따르는 기존 규칙:**
- 확인문제 지문 박스와 토글 버튼은 이미 구현되어 있으나 기본값이 `hidden` (`template.html:1143-1145`, `template.html:1488-1493`).
- `choices` 선행 접두어(`A. `) 제거 헬퍼 `stripChoicePrefix`가 이미 적용되어 있음 (`template.html:1072-1074`).

**포함되지 않는 항목:**
- 객관식/단답형 문항 자체의 난이도·정답·해설 내용 전면 재작성 — UI에서 지문과 근거 문장을 즉시 보여주는 것으로 해결하며, 수능형 배지(`#4`)를 선택하실 경우에만 지칭 문항 데이터를 추가 편집합니다.

## 구현 명세 (Implementation Spec)
1. **템플릿 (`.agents/skills/english-reading-html/assets/template.html`)**
   - `extractQuizRefs(q, maxNo)` 헬퍼 추가:
     - `q.ref_sentences`가 배열이면 우선 사용, 없으면 `q.prompt`, `q.title`, `q.choices`에서 `/(\d+)\s*(?:번\s*)?문장/g` 패턴을 추출해 `1..maxNo` 범위의 중복 없는 Set으로 반환.
     - 괄호 안 영문 구절(예: `(She is pretty tired)`)이나 작은따옴표/백틱 인용 구절을 추출해 해당 문장 내 `<mark class="quiz-ref-mark">`로 강조(안전한 이스케이프 후 치환).
   - `quizView(p)`:
     - `#quizPassageBox`에서 `hidden` 속성 제거(기본 펼침).
     - `#quizPassageToggle` 초기 텍스트를 `지문 숨기기`, `aria-expanded="true"`, `class="icon-btn active-toggle"`로 변경.
     - `passageLines` 중 `refs.has(s.no)`인 줄에 `is-ref` 클래스 부여.
   - CSS:
     - `.quiz-passage-line.is-ref`: 좌측 3px 액센트 바 + `var(--accent-soft)` 배경 + 진한 글자색(`var(--fg)`).
     - `.quiz-ref-mark`: 가벼운 밑줄/배경 강조(라이트·다크 테마 변수 재사용).
     - `.quiz-passage`: 지문이 길어질 때 문제와 보기가 너무 아래로 밀리지 않도록 `max-height: 240px; overflow-y: auto` 적용(모바일에서는 `180px`).
   - 이벤트 핸들러 (`template.html:1488-1493`):
     - 클릭 시 `passageBox.hidden` 토글과 함께 `passageToggle.textContent = open ? '지문 숨기기' : '지문 보기'` 업데이트.
2. **검증기 (`.agents/skills/english-reading-html/scripts/validate_content.py`)**
   - `validate_quizzes()`에 다음 검증 추가:
     - 선택지 선행 중복 접두어 거부: `^[A-Ea-e]\s*[.):]\s+`가 해당 보기 문자(`valid_letters[ci-1]`)와 일치하면 실패.
     - 문장 번호 참조 범위 검증: `prompt`/`title`/`choices` 내 `(\d+)\s*(?:번\s*)?문장`이 `1 <= n <= sentence_count`를 벗어나면 실패. (`validate_quizzes`에 `sentence_count` 인자 전달, 기본값 `None`으로 하위 호환 유지)
     - 선택 필드 `ref_sentences`가 존재하면 `1 <= n <= sentence_count` 정수 리스트인지 검증.
3. **테스트**
   - `.agents/skills/english-reading-html/tests/test_runtime.cjs`:
     - `quizView()` 기본 렌더링 시 `quizPassageBox`에 `hidden`이 없는지, `지문 숨기기`와 `aria-expanded="true"`가 표시되는지 검증.
     - `2문장의 She (She is pretty tired)`가 포함된 퀴즈에서 `02`번 줄에 `is-ref`와 `quiz-ref-mark`가 렌더링되는지 검증.
   - `.agents/skills/english-reading-html/tests/test_pipeline.py`:
     - 중복 접두어(`A. `) 및 범위 밖 문장 번호(`99번 문장`)가 `validate_quizzes`에서 거부되는지 단위 테스트 추가.
4. **재빌드**
   - `scratch/merge_and_render.py` 실행하여 EBS 리딩파워 유형편 기본 Chapter 01–03 HTML 재렌더링 및 `remaining=0`, `test_runtime.cjs`, `unittest` 통과 확인.

## 기술 선택 사항
| # | 선택 | 결정 | 이유 |
|---|---|---|---|
| 9 **[confirmed by default]** | 지문 박스 최대 높이 | 데스크톱 `240px`, 모바일 `180px` 내부 스크롤 | 긴 지문이 문제·보기를 화면 밖으로 밀어내는 것을 방지 |
| 10 **[confirmed by default]** | 인용 강조 매칭 방식 | `escape` 후 대소문자 구분 없이 단순 부분 문자열(단어 경계 우선) `<mark>` 치환 | XSS 방지 및 정규식 특수문자 안전성 확보 |
| 11 **[confirmed by default]** | `validate_quizzes` 시그니처 | `sentence_count=None` 선택 인자 추가 | 기존 호출부/테스트 하위 호환 유지 (`validate_content.py:176`) |
