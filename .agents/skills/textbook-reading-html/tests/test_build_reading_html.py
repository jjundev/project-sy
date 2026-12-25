import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_DIR / "scripts"))

from build_reading_html import DEFAULT_TEMPLATE, render_html, validate_data  # noqa: E402


def sample_data():
    return {
        "meta": {
            "title": "의미 단위로 끊어 읽기 · 테스트",
            "course": "공통영어2 NE능률(민병천)",
            "scope": "Lesson 3 · 본문 ❶",
            "source_title": "2022 개정 공통영어2 NE능률(민병천) · Lesson 3",
            "recap_expression": "make a deal",
        },
        "chapters": [
            {
                "label": "본문 ❶",
                "title": "테스트 본문",
                "summary": "요약 문장입니다.",
                "source": "2",
                "sentences": [
                    {
                        "no": 1,
                        "pdf_page": 2,
                        "printed_page": 2,
                        "en": "A <tiger> & a girl make a deal.",
                        "ko": "호랑이와 소녀가 거래를 한다.",
                        "chunks": [
                            {"word": "A <tiger> & a girl", "meaning": "호랑이와 소녀가"},
                            {"word": "make a deal.", "meaning": "거래를 한다."},
                        ],
                        "vocab": [
                            {
                                "term": "make a deal",
                                "meaning": "거래를 하다",
                                "detail": "함께 쓰이는 표현입니다.",
                            }
                        ],
                        "note": "make a deal은 '거래를 하다'라는 뜻입니다.",
                    }
                ],
            }
        ],
    }


class TestBuildReadingHtml(unittest.TestCase):
    def test_validate_and_render_escapes_special_chars(self):
        data = sample_data()
        validate_data(data)
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out.html"
            render_html(data, DEFAULT_TEMPLATE, out)
            text = out.read_text(encoding="utf-8")
            self.assertNotIn("@@TITLE@@", text)
            self.assertNotIn("@@LESSON_DATA@@", text)
            match = re.search(
                r'<script id="lesson-data" type="application/json">(.*?)</script>',
                text,
                re.DOTALL,
            )
            self.assertIsNotNone(match)
            self.assertNotIn("<tiger>", match.group(1))
            parsed = json.loads(match.group(1))
            self.assertEqual(parsed["chapters"][0]["sentences"][0]["en"], "A <tiger> & a girl make a deal.")

    def test_chunk_mismatch_raises(self):
        data = sample_data()
        data["chapters"][0]["sentences"][0]["chunks"][0]["word"] = "A tiger"
        with self.assertRaises(ValueError):
            validate_data(data)

    def test_overwrite_requires_force(self):
        data = sample_data()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out.html"
            out.write_text("existing", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                render_html(data, DEFAULT_TEMPLATE, out, force=False)
            render_html(data, DEFAULT_TEMPLATE, out, force=True)
            self.assertIn("<title>", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
