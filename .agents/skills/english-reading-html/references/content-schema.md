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
      "en": "We learn together.",
      "ko": "우리는 함께 배운다.",
      "pdf_page": 1,
      "printed_page": "",
      "chunks": [
        {"word": "We", "meaning": "우리는"},
        {"word": "learn together.", "meaning": "함께 배운다"}
      ],
      "vocab": [{"term": "together", "meaning": "함께", "detail": "함께 행동한다는 뜻의 부사예요."}],
      "note": "We가 주어이고 learn이 동사예요. together는 어떻게 배우는지를 덧붙여요."
    }]
  }]
}
```

- `pdf_page`는 물리적 PDF 페이지(1부터), `printed_page`는 인쇄된 교재 쪽수다. 후자가 없으면 빈 문자열을 유지하며 화면은 PDF 쪽수를 표시한다.
- `source_title`, `course`, `scope`는 실제 자료에서 확인해 작성한다. 확인되지 않는 시험 연도·교재·출처는 만들지 않는다. `recap_expression`은 입력에 실제 등장하는 표현을 고른다.
- `chunks[].word`를 공백으로 이어 붙이면 `en`과 일치해야 한다. 누락·반복·순서 변경·철자 수정을 허용하지 않는다. 구두점은 원래 위치에 둔다. 일치 검사에서 공백만 정규화한다.
- `chunks[].meaning`, `vocab`, `note`, 지문 `title`, `summary`, `meta`는 생성 학습 설명이다. PDF 제공 해석으로 가장하지 않는다. `ko`는 PDF 제공 해석이다.
- 고정된 구절 수를 강제하지 않는다. 관용 표현을 살리고 주어·술어·목적어·수식 관계를 따라 나눈다. 관계절이나 긴 부사구는 의미가 유지되는 위치에서만 나눈다.
- 어휘는 문장마다 1–3개, 구문 설명은 보통 2–4문장으로 간결하게 작성한다. 고정 길이를 맞추려고 설명을 잘라내지 않는다. 학습자가 이미 아는 단순 문장은 짧게 설명한다.
- 기계 검증은 원문 보존과 데이터 구조를 검사한다. 한국어 의미 정확성, 문법 설명의 타당성, 적절한 구절 경계는 작성자가 별도로 검토한다.

# 실패 시

빈 입력, 처리되지 않은 페이지, 빠진 번호, 중복 번호, 제공 해석 없음, 지문·문장 수 불일치, 원문 변경, 빈 설명, 구절 연결 불일치에서 실패해야 한다. 검증이 실패하면 HTML을 새로 쓰지 않는다. 원문의 오류가 의심되어도 원본을 수정해 검증을 통과시키지 않는다.
