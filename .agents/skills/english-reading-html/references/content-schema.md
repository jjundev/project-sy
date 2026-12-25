# 학습 데이터 규격 (schema_version 1)

`extract_pdf.py`의 결과를 복사하고 아래 생성 필드만 추가한다. `source`와 각 지문의 `id`, `label`, `source`, 각 문장의 `no`, `en`, `ko`, `pdf_page`, `printed_page`는 그대로 보존한다. 추출 시 줄바꿈·연속 공백만 한 칸으로 합친다. 원문의 대소문자·기호·철자와 제공 해석을 다시 쓰지 않는다.

```json
{
  "schema_version": 1,
  "source": {"filename": "input.pdf", "sha256": "실제 추출된 SHA256", "page_count": 1},
  "meta": {
    "title": "의미 단위로 끊어 읽기 · 교재명",
    "course": "교재명 · 학년",
    "scope": "실제 입력의 강·문항 범위",
    "source_title": "자료의 실제 제목",
    "recap_expression": "learn together, help each other"
  },
  "chapters": [{
    "id": "p1-q1",
    "label": "지문 1",
    "source": "",
    "title": "함께 배우면 힘이 돼요",
    "summary": "함께 배우는 것의 장점을 설명하는 글입니다.",
    "sentences": [{
      "no": 1,
      "en": "We learn together in class.",
      "ko": "우리는 수업에서 함께 배운다.",
      "pdf_page": 1,
      "printed_page": "",
      "chunks": [
        {
          "word": "We learn",
          "meaning": "우리는 배운다",
          "role": "core",
          "spans": [
            {"text": "We", "svoc": "s"},
            {"text": "learn", "svoc": "v"}
          ]
        },
        {"word": "together", "meaning": "함께", "role": "mod"},
        {"word": "in class.", "meaning": "수업에서", "role": "mod"}
      ],
      "vocab": [
        {"term": "together", "pos": "adv.", "meaning": "함께", "detail": "여럿이 같이 행동한다는 뜻의 부사예요."}
      ],
      "note": "- We learn이 문장의 핵심 뼈대(주어+동사)예요.\n- together와 in class는 어떻게·어디서 배우는지 덧붙이는 수식어예요.",
      "illustration": {
        "svg": "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 640 160\"><rect x=\"24\" y=\"16\" width=\"592\" height=\"128\" rx=\"16\" fill=\"var(--pill)\"/></svg>",
        "alt": "교실 책상에서 함께 배우는 장면",
        "caption": "함께 배우기 시작해요."
      }
    }],
    "visual_context": {
      "motif": "교실 책상과 학습 카드",
      "anchor_elements": ["책상", "학습 카드", "연결 화살표"]
    },
    "wrapup": {
      "layout": "flow",
      "takeaway": "함께 배우면 혼자보다 더 깊이 이해하고 성장할 수 있어요.",
      "nodes": [
        {"range": "1~2번", "label": "도입", "title": "함께 배우기", "text": "수업에서 서로 도우며 학습하는 상황을 제시해요."},
        {"range": "3~4번", "label": "결론", "title": "학습 시너지", "text": "함께 공부할 때 이해도가 높아진다는 점을 강조해요."}
      ],
      "concepts": [
        {"title": "collaborative learning", "body": "혼자 암기하는 대신 서로 질문하고 설명하며 배우는 방식이에요."}
      ]
    },
    "quizzes": [
      {
        "type": "choice",
        "category": "comprehension",
        "title": "Q1. 글의 핵심 요지",
        "prompt": "이 글이 강조하는 핵심 내용으로 가장 알맞은 것은?",
        "choices": ["함께 공부하면 더 잘 배울 수 있어요.", "혼자 조용히 외우는 게 가장 좋아요.", "시험 전날 벼락치기가 효과적이에요.", "수업 시간에는 질문하지 말아야 해요."],
        "answer": "A",
        "diagnostics": ["지문의 핵심 주장과 일치해요.", "혼자 공부하자는 내용은 없어요.", "벼락치기 내용은 나오지 않아요.", "질문을 금지한다는 내용은 없어요."]
      },
      {
        "type": "short",
        "category": "language",
        "title": "Q2. 핵심 어휘 빈칸",
        "prompt": "We learn ________ in class. (함께)",
        "answers": ["together"],
        "placeholder": "영어 단어 입력",
        "hint": "t로 시작하는 부사",
        "explanation": "together는 '함께'라는 뜻의 부사로 동사 learn을 수식해요."
      }
    ]
  }]
}
```

## 필드 규칙

- `pdf_page`는 물리적 PDF 페이지(1부터), `printed_page`는 인쇄된 교재 쪽수다. 후자가 없으면 빈 문자열을 유지하며 화면은 PDF 쪽수를 표시한다.
- `source_title`, `course`, `scope`는 실제 자료에서 확인해 작성한다. 확인되지 않는 시험 연도·교재·출처는 만들지 않는다. `recap_expression`은 입력에 실제 등장하는 표현을 고른다.
- `chunks[].word`를 공백으로 이어 붙이면 `en`과 일치해야 한다. 누락·반복·순서 변경·철자 수정을 허용하지 않는다. 구두점은 원래 위치에 둔다. 일치 검사에서 공백만 정규화한다.
- `chunks[].meaning`, `chunks[].role`, `vocab`, `note`, 지문 `title`, `summary`, `meta`는 생성 학습 설명이다. PDF 제공 해석으로 가장하지 않는다. `ko`는 PDF 제공 해석이다.

## 학생 관점 본문 작성 기준

- **구절(청크) 나누기 (직독직해 기준)**:
  - 영어 어순(왼쪽→오른쪽) 그대로 읽히도록 의미 덩어리(보통 3~7단어 내외)로 나눈다. 고정된 구절 수를 강제하지 않는다.
  - 구동사·관용 표현·명사구 핵심은 쪼개지 않고 한 덩어리로 묶는다. 전치사구·분사구·관계절·접속사절은 의미가 유지되는 경계에서 나눈다.
  - `chunks[].meaning`은 사전 뜻 나열 대신 원문 순서대로 자연스럽게 이어지는 직독직해 한국어 표현으로 쓴다.
- **구문 역할 `chunks[].role` (선택 필드)**:
  - 학생이 문장 뼈대와 수식어를 한눈에 구별하도록 가능한 한 아래 3가지 중 하나를 붙인다.
    - `"core"`: 주어·동사·목적어·보어 등 문장의 핵심 뼈대
    - `"mod"`: 전치사구·부사구·분사구·관계절 등 수식어
    - `"conn"`: 접속사·연결부사·전환어
  - 생략해도 기존 스키마와 완전히 호환된다.
- **단어 단위 SVOC 밑줄 `chunks[].spans` (선택 필드, 상단 `성분(S)` 버튼용)**:
  - 기본 보기에서는 `/` 구분선만 보이고 밑줄은 숨겨진다. 사용자가 상단 `성분`(`S`)을 켜면 `svoc`가 지정된 단어에만 4색 밑줄이 표시된다.
  - 형식: `[{"text": "...", "svoc": "s" | "v" | "o" | "c"}]` (`svoc` 생략 시 밑줄 없음).
  - `spans[].text`를 공백으로 이어 붙이면 해당 `chunk.word`와(공백 정규화 기준) 정확히 일치해야 한다.
  - `spans`가 없는 기존 JSON은 레거시 `role="core"` 폴백으로 호환된다.
- **지문 시각 맥락 `visual_context` & 문장별 인라인 SVG `illustration` (새 생성 시 기본 포함, 기존 JSON 하위 호환)**:
  - 세부 스타일·허용 태그·CSS 변수·맥락 유지 패턴은 [svg-guidelines.md](svg-guidelines.md)를 따른다.
  - `chapter.visual_context`: `{"motif": "공유 배경/주제", "anchor_elements": ["고정 요소1", "고정 요소2"]}` (문자열도 허용).
  - `sentence.illustration`: `{"svg": "<svg ... viewBox=\"0 0 640 160\">...</svg>", "alt": "스크린 리더용 설명", "caption": "선택 요약"}`.
  - 보안 검증: 허용 태그 화이트리스트, `viewBox` 필수, `12 KB` 이하, `<script>`·`on*`·`foreignObject`·`javascript:`·외부 `href`/`url()` 차단.
- **어휘 `vocab` (문장당 1~3개)**:
  - `term`, `meaning`, `detail`은 필수이며, `pos`(선택 필드: `"n."`, `"v."`, `"adj."`, `"adv."`, `"phr."` 등)를 함께 적어 품사를 바로 파악하게 한다.
  - `meaning`은 이 문장에서 쓰인 문맥 뜻으로 적고, `detail`은 뉘앙스·자주 쓰이는 짝(연어)·주의할 점을 1문장으로 간결하게 설명한다.
- **문법·구문 설명 `note`**:
  - 긴 줄글 대신 `\n`으로 구분한 2~4개의 짧은 핵심 포인트(`- ...`)로 작성한다. 템플릿이 줄바꿈을 읽어 글머리 목록으로 표시한다.
  - 문장의 핵심 뼈대(S·V)와 수식 관계, 독해할 때 헷갈리기 쉬운 구문(도치, 분사구문, 가주어·진주어, 관계사 등)만 짚는다. 단순한 문장은 1~2줄로 짧게 쓴다.
- **지문 전체 구조 정리 `wrapup` (새 생성 시 기본 포함, 기존 JSON 하위 호환)**:
  - `takeaway`: 지문 전체를 학생이 한눈에 파악할 수 있는 1문장 핵심 요지.
  - `layout`: 지문 논리 구조에 따라 `"flow"`(순차·인과 흐름), `"contrast"`(A vs B 대조 후 `conclusion` 통합), `"problem_solution"`(문제 → 원인/전환 → 해결) 중 하나를 선택한다.
  - `nodes`: 2~4개의 구조 노드(`range`, `label`, `title`, `text`). (기존 `flow` 배열 형식도 자동 호환된다.)
  - `concepts`(선택): 지문 핵심 개념·비유 2~3개(`title`, `body`).
- **지문 확인 퀴즈 `quizzes` (새 생성 시 기본 포함, 지문당 3~4문제)**:
  - **출제 균형**: 지문당 3~4문제 안에 **내용 이해(`"comprehension"`) 1~2문제**와 **해석·문법·어휘(`"language"` / `"grammar"` / `"vocab"`) 1~2문제**를 반드시 혼합한다.
  - **유형 혼합**: 객관식(`"type": "choice"`)과 단답형(`"type": "short"`)을 섞어 출제한다.
    - 객관식(`choice`): `choices`(4개), `answer`(`"A"`~`"D"`), `diagnostics`(보기별 해설 4개).
    - 단답형(`short`): 빈칸 영단어·핵심 표현·구문 변환 등 명확한 정답이 있는 문항으로 출제하고, `answers`(허용 정답·동의어 배열), `explanation`(필수), `hint`·`placeholder`(선택)를 작성한다. (채점 시 대소문자·공백·끝 문장부호는 자동 무시)
  - **자기완결성 및 재발 방지**:
    - `choices[]`에는 `A. `, `B) ` 같은 선행 문자 접두어를 넣지 않는다(템플릿이 배지를 자동 렌더링하며 `validate_content.py`가 거부한다).
    - 전체 지문을 훑어야 풀 수 있는 **다중 문장 참조 문제(2문장 이상)는 출제하지 않는다**. 문장이 필요하면 **최대 1문장만** 참조(`N문장`/`N번 문장` 또는 선택 필드 `ref_sentences: [n]`)하며, 템플릿은 해당 1문장을 질문(`quiz-prompt`) 바로 아래 별도 카드(`.quiz-ref-card`)에 높이 제한 없이 표시한다. 전체 지문 박스는 기본 접힘(`지문 보기` 보조 토글)이다.
    - 2문장 이상 참조하거나 `1..len(sentences)` 범위를 벗어난 문장 번호는 `validate_content.py`가 거부한다.
- 기계 검증은 원문 보존과 데이터 구조를 검사한다. 한국어 의미 정확성, 문법 설명의 타당성, 적절한 구절 경계는 작성자가 별도로 검토한다.

# 실패 시

빈 입력, 처리되지 않은 페이지, 빠진 번호, 중복 번호, 제공 해석 없음, 지문·문장 수 불일치, 원문 변경, 빈 설명, 구절 연결 불일치, 잘못된 `role` 값에서 실패해야 한다. 검증이 실패하면 HTML을 새로 쓰지 않는다. 원문의 오류가 의심되어도 원본을 수정해 검증을 통과시키지 않는다.
