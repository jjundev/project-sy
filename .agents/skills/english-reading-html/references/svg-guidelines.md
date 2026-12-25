# 문장별 인라인 SVG 작성 가이드

`english-reading-html`의 문장 학습 화면 하단에 들어가는 인라인 SVG 일러스트 규격과 맥락 유지 규칙이다. `validate_content.py`와 `batch_tools.py`가 아래 보안·규격 조건을 자동 검사한다.

## 1. 기본 규격

- **루트 태그**: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 160">`
- **크기 제한**: 문장당 SVG 문자열 **12 KB 이하** (권장 1~3 KB, 간결하고 선명하게 유지)
- **스타일**: Toss 미니멀 플랫 라인·도형 스타일 (여백 충분히, 둥근 모서리, 복잡한 묘사·장식 배제)
- **텍스트**: SVG 내부 텍스트는 최소화(1~4단어 라벨만 선택 사용)하고 `font-family="var(--font)"`를 쓴다.
- **접근성 필드**:
  - `alt` (필수): 스크린 리더용 1문장 한국어 장면 설명
  - `caption` (선택): 카드 하단 짧은 한국어 요약 (35자 내외 권장)

## 2. 라이트/다크 모드 CSS 변수 (필수)

하드코딩된 hex 색상 대신 아래 템플릿 CSS 변수만 사용해 라이트/다크 모드를 자동 지원한다.

- **배경/면**: `var(--surface)`, `var(--pill)`, `var(--pill-hover)`, `var(--divider)`
- **텍스트/선**: `var(--fg)`, `var(--fg-secondary)`, `var(--muted)`
- **강조/상태**: `var(--accent)`, `var(--accent-soft)`, `var(--success)`, `var(--success-soft)`, `var(--danger)`, `var(--danger-soft)`
- **성분 색(필요 시)**: `var(--role-s)`, `var(--role-v)`, `var(--role-o)`, `var(--role-c)`

## 3. 허용 태그 및 보안 규칙

- **허용 태그**: `svg`, `g`, `path`, `circle`, `ellipse`, `rect`, `line`, `polyline`, `polygon`, `text`, `tspan`, `defs`, `linearGradient`, `radialGradient`, `stop`, `marker`, `title`, `desc`
- **금지 항목**: `<script>`, `foreignObject`, `on*` 이벤트 속성, `javascript:` URL, 외부 `href` / `style="...url(...)..."` (내부 `#fragment` 참조만 허용)

## 4. 지문 내 시각 맥락 유지 (핵심)

같은 지문(`chapter`) 안의 문장 1 → 2 → 3을 넘길 때 **한 편의 연속 스토리보드/다이어그램**처럼 보이도록 작성한다.

1. 먼저 지문에 `visual_context`를 정의한다:
   ```json
   {
     "motif": "교실 책상과 시간표 블록",
     "anchor_elements": ["책상", "달력 카드", "진행 화살표"]
   }
   ```
2. **지문당 베이스 장면 빌더 함수**를 Python 스크립트에 하나 만들고, 고정 요소(배경 프레임, 핵심 캐릭터/오브젝트 위치, 기본 선 두께·여백)를 공유한다.
3. 문장별로 바꿀 요소(강조 색, 화살표 방향, 상태 아이콘, 추가/제거 오브젝트, 간단한 포즈/위치 변화)만 파라미터로 넘겨 SVG를 생성한다.

```python
def base_scene(overlay: str) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 160">'
        '<rect x="24" y="16" width="592" height="128" rx="16" fill="var(--surface)" stroke="var(--divider)"/>'
        # 지문 공통 앵커 요소 (고정 위치)
        '<rect x="64" y="48" width="120" height="64" rx="12" fill="var(--pill)"/>'
        f'{overlay}'
        '</svg>'
    )
```

## 5. 2-웨이브 병렬 작업 권장

대량 지문(8지문 이상 또는 60문장 이상)은 한 번에 본문과 SVG를 섞어 쓰지 않고 2-웨이브로 나눈다.

- **Wave 1 (텍스트·학습 데이터)**: 배치별(`b{i}_source.json` → `b{i}_out.json`)로 `chunks`, `spans`, `vocab`, `note`, `wrapup`, `quizzes` 작성 → `batch_tools.py validate ... --allow-no-svg`
- **Wave 2 (SVG 전용)**: 같은 배치 파일을 대상으로 지문별 베이스 빌더 스크립트를 써서 `visual_context`와 문장별 `illustration`을 채움 → `batch_tools.py validate ...` (기본 `strict_svg=True`로 전체 검사)
