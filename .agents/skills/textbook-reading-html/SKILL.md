---
name: textbook-reading-html
description: Convert multi-column textbook/EXAM4YOU-style English reading worksheet PDFs (with READING 본문 ❶–❺, Sentence Structures, and 어휘 & 숙어) into offline interactive chunk-reading HTML decks preserving the english-reading-html design. Use when the user asks to turn a textbook reading handout PDF into an interactive HTML lesson ("본문 그대로 HTML 만들어줘", "교과서 본문 학습지 HTML 변환"). Excludes single-column [n] mock-exam PDFs (use english-reading-html instead).
---

# 교과서 영어 본문 학습지 → 의미 단위 학습 HTML

교과서/EXAM4YOU 형식의 영어 본문 학습지 PDF(`READING 본문 ❶~❺`, 번호 매겨진 문장·우리말 해석·`Sentence Structures`·`어휘 & 숙어`)를 읽어 [template.html](../english-reading-html/assets/template.html)의 유동형 3단 의미 단위 학습 리더 디자인을 그대로 유지한 단일 오프라인 HTML로 변환한다.

## 기본 규칙

- **수록 범위**: 기본적으로 `READING 본문 ❶~❺`에 해당하는 본문 문장만 수록한다. `Pre-Reading`, `Dialogue Communication`, `Activity / Wrap Up`은 사용자가 명시적으로 요청할 때만 추가한다.
- **원문 보존**: PDF의 영어 원문(`en`), 우리말 해석(`ko`), `어휘 & 숙어`(`vocab`), `Sentence Structures` 핵심 문법 설명(`note`)을 임의로 의역하거나 누락하지 않고 그대로 반영한다.
- **페이지 넘김 복원**: 두 페이지에 걸쳐 줄바꿈/절단된 문장은 공백과 단어 누락 없이 온전한 한 문장으로 이어 붙인다.
- **구절 분절 정합성**: 각 문장의 `chunks`는 의미 단위로 나누되, 모든 `chunks[i].word`를 공백으로 연결했을 때 원문 `en`과 단어·문장부호가 정확히 일치해야 한다.
- **템플릿 불변**: `../english-reading-html/assets/template.html`의 유동형 3단 레이아웃, 인라인 구절 해석, 좌/우 패널·테마 인터랙션을 수정하지 않는다.
- **출력 보호**: 기존 파일을 덮어쓰지 않고 `output/<교재명_단원>_본문_학습.html`에 저장한다. 덮어쓸 때는 `--force`를 명시적으로 사용한다.

## 실행 절차

1. **PDF 본문 읽기 및 JSON 작성**
   - [schema-example.json](references/schema-example.json)의 구조를 따라 작업용 JSON(`scratch/<slug>.json`)을 작성한다.
   - `meta`: `title`, `course`, `scope`, `source_title`, `recap_expression`을 실제 교재·단원에 맞게 채운다.
   - `chapters`: 각 `본문 ❶`, `본문 ❷`, … 단원별로 `label`, `title`, `summary`, `source`(원문 페이지 범위)와 `sentences` 배열을 작성하고, 기본으로 지문 구조 정리(`wrapup`: `takeaway`, `layout`, `nodes`, `concepts`)와 3~4문항 확인 퀴즈(`quizzes`: 내용 이해 + 해석·문법·어휘 혼합, 객관식 + 단답형 혼합)를 함께 작성한다. (세부 스키마는 `../english-reading-html/references/content-schema.md` 참고)
   - `sentences[i]`: `no`(1부터 순차), `pdf_page`, `printed_page`, `en`, `ko`, `chunks`(`word`, `meaning`), `vocab`(`term`, `meaning`, `detail` — 최소 1개 이상), `note`를 채운다.

2. **검증 및 단일 HTML 렌더링**
   ```bash
   python3 .agents/skills/textbook-reading-html/scripts/build_reading_html.py \
     scratch/<slug>.json \
     --out "output/<교재명_단원>_본문_학습.html"
   ```
   - `build_reading_html.py`는 스키마 필수 필드, `no` 순차성, `chunks`와 `en`의 일치 여부를 검증하고 JSON 특수문자(`&`, `<`, `>`, `\u2028`, `\u2029`)를 이스케이프해 렌더링한다.

3. **구문 및 런타임 검증**
   ```bash
   python3 -m unittest discover -s .agents/skills/textbook-reading-html/tests -v
   node -e 'const fs=require("fs"),h=fs.readFileSync("output/<교재명_단원>_본문_학습.html","utf8"),s=[...h.matchAll(/<script(?:\s+[^>]*)?>([\s\S]*?)<\/script>/g)];new Function(s[s.length-1][1]);console.log("JS syntax OK");'
   ```
   - 가능하면 브라우저에서 표지, 좌측 목차 이동, 인라인 구절 클릭 해석, 실전 읽기 토글, 전체 해석 보기, 우측 어휘·문법 패널, 다크 모드를 확인한다.
