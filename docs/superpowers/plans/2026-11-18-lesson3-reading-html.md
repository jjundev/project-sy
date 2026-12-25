# 공통영어2 NE능률(민병천) Lesson 3 본문 의미 단위 학습 HTML Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 첨부된 `공통영어2 NE능률(민병천) Lesson 3` PDF의 `본문 ❶~❺`(38문장)를 참조 `index.html`과 동일한 16:10 의미 단위 학습 덱 디자인의 단일 오프라인 HTML(`output/공통영어2_NE능률_민병천_Lesson3_본문_학습.html`)로 생성한다.

**Architecture:** 저장소의 `.agents/skills/english-reading-html/assets/template.html`이 참조 `index.html`의 CSS/레이아웃/인터랙션을 그대로 구현하고 있으므로, Lesson 3 본문 ❶~❺의 구조화된 JSON 데이터(`scratch/lesson3_reading.json`)를 작성·검증한 뒤 템플릿의 `@@TITLE@@` 및 `@@LESSON_DATA@@` 슬롯에 주입해 단일 HTML을 렌더링한다.

**Tech Stack:** Python 3 (JSON 검증 및 HTML 렌더링), HTML5 / CSS3 / Vanilla JS (`template.html`), Node.js 또는 브라우저 런타임 검증

**Spec:** 이전 턴에서 확정된 설계 명세 (PDF 수록 범위: 본문 ❶~❺ 38문장, 구문·어휘·해석: PDF 원문 그대로 반영, 출력 경로: `output/공통영어2_NE능률_민병천_Lesson3_본문_학습.html`)

## Global Constraints
- **디자인 불변**: `.agents/skills/english-reading-html/assets/template.html`의 CSS cascade, 16:10 캔버스, 2열 구절 카드, 우측 어휘·문법 패널, 하단 네비게이션 구조를 수정하지 않는다.
- **원문 보존**: PDF `본문 ❶~❺`의 영어 문장(`en`), 우리말 해석(`ko`), `Sentence Structures` 핵심 문법(`note`), `어휘 & 숙어`(`vocab`)를 임의로 의역하거나 누락하지 않는다.
- **범위 제한**: `본문 ❶`(p.2–3, 7문장), `본문 ❷`(p.4–6, 10문장), `본문 ❸`(p.7–11, 13문장), `본문 ❹`(p.12, 3문장), `본문 ❺`(p.13–14, 5문장) 총 5개 지문 38문장만 수록한다.
- **출력 안전**: 기존 `output/(2022개정)2025년_공통영어2_NE능률(민병천)_3과_내용정리 플러스_학습.html`을 덮어쓰지 않고 `output/공통영어2_NE능률_민병천_Lesson3_본문_학습.html`로 저장한다.

## Review Focus
- **줄바꿈/페이지 넘김 문장 복원**: PDF에서 두 페이지에 걸쳐 잘린 문장(예: 본문 ❶ 5번 p.2→p.3, 본문 ❷ 2번 p.4→p.5, 본문 ❸ 1번 p.7→p.8)이 공백/단어 누락 없이 온전한 1문장으로 합쳐져야 한다.
- **구절(`chunks`)과 원문(`en`) 일치**: 각 문장의 `chunks[i].word`를 공백으로 이어 붙였을 때 원문 `en`과 단어·문장부호가 정확히 일치해야 화면 상단 원문과 구절 카드가 어긋나지 않는다.
- **24단어 초과 긴 문장 분할**: 영어 단어 24개를 초과하는 긴 문장에서 `template.html`의 `Math.min(sentence.chunks.length, Math.ceil(sentence.tokens.length/24))` 분할 시 모든 구절 카드가 누락 없이 페이지에 배치되어야 한다.
- **XSS/스크립트 이스케이프**: 영어 원문·해석 내 `<`, `>`, `&`, 따옴표(`"`, `'`)가 JSON 직렬화 시 안전하게 이스케이프되어 `<script id="lesson-data">` 파싱 오류가 없어야 한다.
- **모바일·다크 모드·패널 토글**: 650px 이하 모바일 드로어, 다크 모드 전환, 어휘/문법 탭 키보드·클릭 전환이 정상 동작해야 한다.

---

### Task 1: Lesson 3 본문 ❶~❺ JSON 데이터 작성 및 무결성 검증

**Files:**
- Create: `scratch/lesson3_reading.json`
- Test: `scratch/test_lesson3_data.py`

**Interfaces:**
- Produces: `scratch/lesson3_reading.json` — 최상위 키 `meta`(`title`, `course`, `scope`, `source_title`, `recap_expression`)와 `chapters`(길이 5 배열, 각 원소는 `label`, `title`, `summary`, `source`, `sentences` 포함; 각 `sentence`는 `no`, `en`, `ko`, `pdf_page`, `printed_page`, `chunks`, `vocab`, `note` 포함)

- [ ] **Step 1: 검증 스크립트 `scratch/test_lesson3_data.py` 작성**

```python
import json
import re
from pathlib import Path

DATA_PATH = Path("scratch/lesson3_reading.json")


def normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def test_lesson3_structure_and_content():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    meta = data["meta"]
    for key in ("title", "course", "scope", "source_title", "recap_expression"):
        assert meta[key].strip(), f"Missing meta.{key}"

    chapters = data["chapters"]
    assert [len(c["sentences"]) for c in chapters] == [7, 10, 13, 3, 5]

    for ci, ch in enumerate(chapters, 1):
        assert ch["label"] and ch["title"] and ch["summary"] and ch["source"]
        for si, s in enumerate(ch["sentences"], 1):
            assert s["no"] == si
            assert s["en"].strip() and s["ko"].strip() and s["note"].strip()
            assert len(s["vocab"]) >= 1
            for v in s["vocab"]:
                assert v["term"].strip() and v["meaning"].strip()
            joined = normalize_ws(" ".join(c["word"] for c in s["chunks"]))
            assert joined == normalize_ws(s["en"]), (
                f"Chunk mismatch at ch{ci} s{si}: {joined!r} != {s['en']!r}"
            )
            for c in s["chunks"]:
                assert c["word"].strip() and c["meaning"].strip()


if __name__ == "__main__":
    test_lesson3_structure_and_content()
    print("ALL DATA CHECKS PASSED (5 chapters, 38 sentences)")
```

- [ ] **Step 2: 테스트 실행해 실패 확인**

Run: `python3 scratch/test_lesson3_data.py`
Expected: FAIL (`FileNotFoundError: ... scratch/lesson3_reading.json`)

- [ ] **Step 3: `scratch/lesson3_reading.json` 작성**

PDF `본문 ❶~❺`(p.2–14)의 원문, 우리말 해석, `Sentence Structures`, `어휘 & 숙어`를 그대로 수록한다:
- `meta.title`: `"의미 단위로 끊어 읽기 · 공통영어2 NE능률(민병천) Lesson 3"`
- `meta.course`: `"공통영어2 NE능률(민병천)"`
- `meta.scope`: `"Lesson 3 · 본문 ❶–❺"`
- `meta.source_title`: `"2022 개정 공통영어2 NE능률(민병천) · Lesson 3 (Knowing Ourselves, Knowing Others)"`
- `meta.recap_expression`: `"make a deal, be related to, fade away"`
- `chapters`:
  1. `본문 ❶` (`source: "2–3"`, 7문장): Tae Keller의 *When You Trap a Tiger*와 설화 '해님 달님'
  2. `본문 ❷` (`source: "4–6"`, 10문장): 한국 문화와 설화 속 호랑이의 등장
  3. `본문 ❸` (`source: "7–11"`, 13문장): 호랑이에 대한 상충되는 감정과 올림픽 마스코트
  4. `본문 ❹` (`source: "12"`, 3문장): 대중가요 '범 내려온다'와 세계적 인기
  5. `본문 ❺` (`source: "13–14"`, 5문장): 현대 한국에서 호랑이의 문화적 가치

- [ ] **Step 4: 데이터 무결성 테스트 통과 확인**

Run: `python3 scratch/test_lesson3_data.py`
Expected: `ALL DATA CHECKS PASSED (5 chapters, 38 sentences)`

---

### Task 2: 단일 HTML 렌더링 및 DOM·런타임 동작 검증

**Files:**
- Create: `output/공통영어2_NE능률_민병천_Lesson3_본문_학습.html`
- Reference: `.agents/skills/english-reading-html/assets/template.html`
- Test: `scratch/test_rendered_html.py`

**Interfaces:**
- Consumes: `scratch/lesson3_reading.json`, `.agents/skills/english-reading-html/assets/template.html`
- Produces: `output/공통영어2_NE능률_민병천_Lesson3_본문_학습.html`

- [ ] **Step 1: HTML 검증 스크립트 `scratch/test_rendered_html.py` 작성**

```python
import html as html_lib
import json
import re
from pathlib import Path

OUT_HTML = Path("output/공통영어2_NE능률_민병천_Lesson3_본문_학습.html")


def test_rendered_html():
    text = OUT_HTML.read_text(encoding="utf-8")
    assert "@@TITLE@@" not in text
    assert "@@LESSON_DATA@@" not in text
    match = re.search(
        r'<script id="lesson-data" type="application/json">(.*?)</script>',
        text,
        re.DOTALL,
    )
    assert match, "Missing #lesson-data script tag"
    data = json.loads(match.group(1))
    assert len(data["chapters"]) == 5
    assert sum(len(c["sentences"]) for c in data["chapters"]) == 38
    assert "<title>의미 단위로 끊어 읽기" in text


if __name__ == "__main__":
    test_rendered_html()
    print("HTML RENDER CHECK PASSED")
```

- [ ] **Step 2: 테스트 실행해 실패 확인**

Run: `python3 scratch/test_rendered_html.py`
Expected: FAIL (`FileNotFoundError` — 출력 HTML 미생성 상태)

- [ ] **Step 3: `template.html` 기반 렌더링 실행으로 `output/공통영어2_NE능률_민병천_Lesson3_본문_학습.html` 생성**

`.agents/skills/english-reading-html/scripts/render_html.py`와 동일한 치환 규칙(`&`, `<`, `>`, `\u2028`, `\u2029` 이스케이프 후 `@@LESSON_DATA@@` → `@@TITLE@@` 순 치환)을 적용해 `output/공통영어2_NE능률_민병천_Lesson3_본문_학습.html`을 생성한다.

- [ ] **Step 4: HTML 구조 테스트 및 스킬 내장 런타임 테스트 실행**

Run: `python3 scratch/test_rendered_html.py`
Expected: `HTML RENDER CHECK PASSED`

Run: `node .agents/skills/english-reading-html/tests/test_runtime.cjs` (존재 시) 또는 브라우저/headless 검증으로 표지(`5개 지문`, `38문장`), 구절 클릭 해석, 전체 해석 자동 공개, 어휘/문법 탭 전환, 다크 모드 전환을 확인한다.
