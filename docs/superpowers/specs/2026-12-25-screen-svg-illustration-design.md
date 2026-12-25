문장 학습 화면 하단에 지문별 시각 맥락을 유지하는 간단한 인라인 SVG 그림을 추가해, 학생이 직독직해하면서 지문의 흐름을 직관적으로 떠올릴 수 있게 합니다.

## 요청 이해
| # | 요청하신 내용 | 적용 결과 |
|---|---|---|
| 1 | "각 화면별로 간단한 svg 그림을 그려서 하단에 추가해줘." | 문장 학습 화면 하단에 가로형 미니멀 SVG 일러스트 카드(`viewBox="0 0 640 160"`)를 추가하고, `template.html`의 라이트/다크 모드 CSS 변수로 색상을 자동 전환합니다. |
| 2 | "하나의 지문에서는 같은 이미지 맥락이 유지되도록 해줘." | 각 지문에 고정 시각 앵커(주제 색상, 핵심 캐릭터/오브젝트, 배경 구도)를 정의하고, 같은 지문의 모든 문장 SVG가 동일한 구도·소품·색상을 유지한 채 해당 문장의 변화(강조·상태·방향·관계)만 보여줍니다. |
| 3 | "병렬 에이전트로 작업해." | 기존 10개 배치(배치당 6지문, 약 45문장)로 병렬 `self` 에이전트를 실행해 SVG를 생성하고, 스키마·안전성 검증 후 Chapter 01~03 HTML 3개를 재렌더링합니다. |

## 말씀하지 않으셔서 제가 정한 것   (❓ 답변 필요)
| # | 상황 | 제 선택 | 다른 선택지 |
|---|---|---|---|
| 4 ❓ | 어느 화면에 SVG를 넣을지 | 문장 학습 화면(`lesson`, 459개) 하단에만 추가 (표지·인트로·정리·퀴즈·완료 화면은 기존 UI 유지) **[confirmed]** | 문장 + 지문 인트로(`chapter`) + 정리(`wrapup`) / 모든 화면 |
| 5 ❓ | 같은 지문 내 맥락 유지 방식 | 지문별 고정 베이스 구도·소품·색상을 정의하고 문장마다 변화된 SVG 1장씩 생성 (459개) **[confirmed]** | 지문당 베이스 SVG 1개만 고정 재사용 (60개) / 베이스 SVG 1개에 문장별 하이라이트 레이어만 전환 |
| 6 ❓ | 그림 기본 표시 방식 및 토글 | 문장 화면 하단에 기본 표시 (`원문` 모드에서도 하단 유지, 별도 토글 버튼 없음) **[confirmed]** | 상단 버튼으로 숨김/표시 토글(기본 표시 또는 기본 숨김) / `해석 보기` 클릭 시에만 표시 |
| 7 | SVG 그림 스타일과 크기 | Toss 미니멀 플랫 라인·도형 스타일, `viewBox="0 0 640 160"` 가로형 카드, 하단 캡션 1줄(`title`/짧은 한국어 설명) **[confirmed by default]** | 고정 컬러 파스텔 일러스트 / 더 큰 세로형(`640×260`) |
| 8 | 적용 대상 파일 범위 | EBS 리딩파워 유형편 기본 Chapter 01~03 HTML 3개(60지문·459문장)만 재생성 **[confirmed by default]** | 기존 `output/*.html` 전체 |
| 9 | 다크 모드 및 SVG 안전성 | CSS 변수(`--surface`, `--fg-secondary`, `--accent`, `--muted`, `--role-s/v/o/c`)만 사용하고, 검증기에서 허용 태그 외(`<script>`, `on*`, `foreignObject`, 외부 URL) 차단 **[confirmed by default]** | 고정 hex 색상 사용 |

- **#5 메모:** 지문당 베이스 1개 + 레이어 전환 방식은 파일 용량과 작업량이 크게 줄지만, 문장별 사건·동작 변화 표현은 문장별 SVG 1장 생성 방식보다 제한됩니다.

**따르는 기존 규칙:** 라이트/다크 모드 CSS 변수 체계와 최대 본문 폭 `720px` 레이아웃 (`.agents/skills/english-reading-html/assets/template.html:9-85`, `.agents/skills/english-reading-html/assets/template.html:306`) · 기존 `schema_version: 1` 하위 호환 유지 (`.agents/skills/english-reading-html/scripts/validate_content.py:21`) · SVOC 밑줄 시스템 기본 `/`-only 및 `성분`(`S`), `원문`(`R`) 동작 유지 (`.agents/skills/english-reading-html/assets/template.html:373-387`)
**제외된 것:** 기존 다른 교재 HTML(올림포스, NE능률 등)의 SVG 추가 — 이번 작업 범위(리딩파워 Ch01~03) 밖입니다. · 외부 이미지/래스터 파일/CDN 아이콘 사용 — 오프라인 단일 HTML 정책을 유지하기 위해 순수 인라인 SVG만 사용합니다.
6가지 기술 선택은 파일에만 적었습니다: `/Users/hyunjun_macbook_pro/Documents/Private/project-sy/docs/superpowers/specs/2026-12-25-screen-svg-illustration-design.md`

---

## Implementation spec

### Components & Files to Touch
1. **`.agents/skills/english-reading-html/assets/template.html`**
   - Add CSS styles for `.scene-figure`, `.scene-svg-wrap`, `.scene-svg-wrap svg`, `.scene-caption` using existing theme CSS variables (`--surface`, `--divider`, `--muted`, `--fg-secondary`, `--accent`, `--accent-soft`, `--role-s`, `--role-v`, `--role-o`, `--role-c`).
   - Add helper `renderSceneIllustration(s, c)` in the template script (before `// Runtime UI controller`, keeping `test_runtime.cjs` compatibility):
     - Checks `s.illustration && typeof s.illustration.svg === 'string' && s.illustration.svg.trim()`.
     - Renders `<figure class="scene-figure"><div class="scene-svg-wrap" role="img" aria-label="${escape(alt)}">${s.illustration.svg}</div>${captionHtml}</figure>`.
     - If `chapter.visual_context` exists and `s.illustration` is omitted (fallback), optionally renders nothing or keeps graceful degradation (no broken UI).
   - Call `renderSceneIllustration(s, c)` at the bottom of `lesson(p)` (after `#wholeTranslation`).
   - Do NOT break `rawMode` / `showSvoc` toggles or `test_runtime.cjs`.
2. **`.agents/skills/english-reading-html/scripts/validate_content.py`**
   - Add optional `validate_illustration(ill, where)` and optional `chapter.visual_context` string validation:
     - `chapter.visual_context`: if present, must be dict (`theme`, `anchor`, `palette`) or nonempty string describing shared visual context.
     - `sentence.illustration`: if present, dict with required nonempty `svg` string and `alt` string (optional `caption` string).
     - Parse `svg` with `xml.etree.ElementTree.fromstring`.
     - Require root tag `svg` (ignoring XML namespace `{http://www.w3.org/2000/svg}`), require `viewBox` attribute.
     - Allowlist tags only: `svg`, `g`, `path`, `circle`, `ellipse`, `rect`, `line`, `polyline`, `polygon`, `text`, `tspan`, `defs`, `linearGradient`, `radialGradient`, `stop`, `marker`, `title`, `desc`.
     - Reject any attribute starting with `on` (case-insensitive), `style` containing `url(` to external schemes, or `href`/`xlink:href` pointing outside `#fragment`.
     - Reject `javascript:` anywhere in attributes.
     - Check reasonable SVG byte size ceiling (e.g., <= 12 KB per SVG) to keep single-file HTML fast.
3. **`.agents/skills/english-reading-html/tests/test_runtime.cjs`**
   - Add assertions that:
     - `lesson()` without `illustration` renders cleanly without `.scene-figure`.
     - `lesson()` with `illustration: { svg: '<svg viewBox="0 0 640 160">...</svg>', alt: '설명', caption: '요약' }` renders `.scene-figure`, `role="img"`, `aria-label="설명"`, and `.scene-caption`.
4. **`.agents/skills/english-reading-html/tests/` (Python unit tests)**
   - Add tests for `validate_illustration` accepting valid minimal SVG and rejecting `<script>`, `onclick`, `foreignObject`, missing `viewBox`, and external `href`.
5. **`.agents/skills/english-reading-html/references/content-schema.md`**
   - Document optional `chapter.visual_context` and `sentence.illustration` (`svg`, `alt`, `caption`) (and note `spans` if updating schema docs at the same time).
6. **Batch authoring & re-render scripts (in conversation scratch)**
   - `scratch/validate_svg_batch.py`: validates each batch JSON (`ch1_b1_out.json` ~ `ch3_b4_out.json`) for 100% passage `visual_context` coverage, 100% sentence `illustration` coverage, XML well-formedness, allowlisted tags, `viewBox`, and no forbidden attributes.
   - `scratch/merge_and_render.py`: already merges the 10 batches into `ch{1,2,3}_lesson.json` and renders the 3 HTML files in `output/`.

### Data Schema Addition (`schema_version: 1` compatible, optional fields)
```json
{
  "visual_context": {
    "motif": "교실 책상과 시간표 블록",
    "anchor_elements": ["달력 카드", "진행 화살표", "학생 실루엣"],
    "accent_var": "var(--accent)"
  },
  "sentences": [
    {
      "no": 1,
      "illustration": {
        "svg": "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 640 160\">...</svg>",
        "alt": "한 문장 장면 설명",
        "caption": "짧은 장면 요약 (선택)"
      }
    }
  ]
}
```

### Parallel Execution Plan
- **Main session**:
  1. Update `template.html`, `validate_content.py`, `test_runtime.cjs`, and Python tests.
  2. Run `node .../test_runtime.cjs` and `python3 -m unittest discover -s .../tests -v`.
  3. Create `scratch/validate_svg_batch.py`.
  4. Dispatch 10 parallel `self` subagents (one per batch file `scratch/work/batches/ch{1..3}_b{1..4}_out.json`, each owning a disjoint file so no write conflicts occur).
  5. Wait for all 10 subagents to report pass summaries (files touched, SVG count, validation status).
  6. Run `scratch/merge_and_render.py` to regenerate all 3 HTML files in `output/`, and run `test_runtime.cjs` against each rendered HTML.
- **Each subagent**:
  - Reads only its assigned batch JSON file (`chX_bY_out.json`, 6 passages).
  - Never modifies any other batch, template, or script.
  - Defines a coherent `visual_context` per passage, then writes a clean, minimal, theme-aware inline SVG (`viewBox="0 0 640 160"`) for every sentence in that passage while preserving the passage's shared visual anchor/layout/elements.
  - Runs `python3 scratch/validate_svg_batch.py <batch_file>` and returns a short summary (pass/fail, passage count, SVG count, avg bytes).
- **Fallback**: If parallel subagents are unavailable, process batches sequentially in main, printing only validation summary lines.

## Technical choices (only in this file)
| # | Choice | Answer | Why |
|---|---|---|---|
| 10 | SVG XML namespace & viewBox | `xmlns="http://www.w3.org/2000/svg"` + `viewBox="0 0 640 160"` (responsive `width:100%; height:auto`) | Scales cleanly across desktop (`720px`) and mobile without fixed pixel clipping. |
| 11 | SVG sanitization | Strict `xml.etree.ElementTree` tag allowlist + ban `on*`, `foreignObject`, `javascript:`, external `href`/`url(` | Because inline SVG is inserted unescaped into `template.html`, unsafe markup must be blocked at validation time. |
| 12 | Per-SVG size cap | Maximum `12 KB` per sentence SVG | Keeps total added HTML size around `~0.7–1.1 MB` across 3 files and ensures fast offline load. |
| 13 | Theme color mapping | Use CSS variables (`var(--surface)`, `var(--pill)`, `var(--fg)`, `var(--fg-secondary)`, `var(--muted)`, `var(--accent)`, `var(--accent-soft)`, `var(--role-s/v/o/c)`, `var(--success)`, `var(--danger)`) inside SVG `fill`/`stroke` | Automatically matches both light and dark modes in `template.html:9-85` without duplicating SVG markup. |
| 14 | Accessibility | Wrap SVG in `<div class="scene-svg-wrap" role="img" aria-label="...">` and add `<title>` inside SVG when helpful | Screen readers get a concise Korean description of each scene diagram. |
| 15 | Backward compatibility | `visual_context` and `illustration` are strictly optional; existing JSONs without them continue to pass `validate_content.py` and render with zero empty boxes | Preserves compatibility with all earlier `schema_version: 1` lessons. |
