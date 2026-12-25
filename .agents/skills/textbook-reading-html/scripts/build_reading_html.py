#!/usr/bin/env python3
"""Validate textbook reading JSON data and render it into the preserved 16:10 HTML template."""
import argparse
import html
import json
import re
from pathlib import Path

DEFAULT_TEMPLATE = (
    Path(__file__).resolve().parents[2]
    / "english-reading-html"
    / "assets"
    / "template.html"
)


def _normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def validate_data(data: dict) -> None:
    """Validate meta, chapters, sentences, vocab, and exact chunk-to-sentence alignment."""
    if not isinstance(data, dict):
        raise ValueError("Root JSON must be an object")

    meta = data.get("meta")
    if not isinstance(meta, dict):
        raise ValueError("Missing 'meta' object")
    for key in ("title", "course", "scope", "source_title", "recap_expression"):
        if not str(meta.get(key, "")).strip():
            raise ValueError(f"Missing meta.{key}")

    chapters = data.get("chapters")
    if not isinstance(chapters, list) or not chapters:
        raise ValueError("'chapters' must be a non-empty list")

    for ci, ch in enumerate(chapters, 1):
        for key in ("label", "title", "summary", "source"):
            if not str(ch.get(key, "")).strip():
                raise ValueError(f"Chapter {ci} missing '{key}'")
        sentences = ch.get("sentences")
        if not isinstance(sentences, list) or not sentences:
            raise ValueError(f"Chapter {ci} must have at least one sentence")

        for si, s in enumerate(sentences, 1):
            if s.get("no") != si:
                raise ValueError(f"Chapter {ci} sentence {si} has invalid 'no': {s.get('no')}")
            for key in ("en", "ko", "note"):
                if not str(s.get(key, "")).strip():
                    raise ValueError(f"Chapter {ci} sentence {si} missing '{key}'")

            vocab = s.get("vocab")
            if not isinstance(vocab, list) or not vocab:
                raise ValueError(f"Chapter {ci} sentence {si} must have at least one vocab item")
            for vi, v in enumerate(vocab, 1):
                if not str(v.get("term", "")).strip() or not str(v.get("meaning", "")).strip():
                    raise ValueError(f"Chapter {ci} sentence {si} vocab {vi} missing term/meaning")

            chunks = s.get("chunks")
            if not isinstance(chunks, list) or not chunks:
                raise ValueError(f"Chapter {ci} sentence {si} must have at least one chunk")
            for k, c in enumerate(chunks, 1):
                if not str(c.get("word", "")).strip() or not str(c.get("meaning", "")).strip():
                    raise ValueError(f"Chapter {ci} sentence {si} chunk {k} missing word/meaning")

            joined = _normalize_ws(" ".join(c["word"] for c in chunks))
            expected = _normalize_ws(s["en"])
            if joined != expected:
                raise ValueError(
                    f"Chunk mismatch at chapter {ci} sentence {si}: {joined!r} != {expected!r}"
                )

        if ch.get("wrapup") is not None:
            w = ch["wrapup"]
            if not isinstance(w, dict) or not str(w.get("takeaway", "")).strip():
                raise ValueError(f"Chapter {ci} wrapup missing 'takeaway'")
            nodes = w.get("nodes") if w.get("nodes") is not None else w.get("flow")
            if not isinstance(nodes, list) or len(nodes) < 2:
                raise ValueError(f"Chapter {ci} wrapup requires at least 2 nodes/flow items")

        if ch.get("quizzes") is not None:
            quizzes = ch["quizzes"]
            if not isinstance(quizzes, list) or not (1 <= len(quizzes) <= 6):
                raise ValueError(f"Chapter {ci} quizzes must contain 1–6 items")
            letters = ("A", "B", "C", "D", "E")
            for qi, q in enumerate(quizzes, 1):
                if not isinstance(q, dict) or not str(q.get("prompt", "")).strip():
                    raise ValueError(f"Chapter {ci} quiz {qi} missing 'prompt'")
                qtype = q.get("type", "choice")
                if qtype not in ("choice", "short"):
                    raise ValueError(f"Chapter {ci} quiz {qi} invalid type: {qtype!r}")
                if qtype == "choice":
                    choices = q.get("choices")
                    if not isinstance(choices, list) or not (2 <= len(choices) <= 5):
                        raise ValueError(f"Chapter {ci} quiz {qi} choices must have 2–5 items")
                    if q.get("answer") not in letters[: len(choices)]:
                        raise ValueError(f"Chapter {ci} quiz {qi} invalid answer: {q.get('answer')!r}")
                else:
                    answers = q.get("answers")
                    if not isinstance(answers, list) or not answers:
                        raise ValueError(f"Chapter {ci} quiz {qi} short-answer requires 'answers'")
                    if not str(q.get("explanation", "")).strip():
                        raise ValueError(f"Chapter {ci} quiz {qi} short-answer requires 'explanation'")


def render_html(
    data: dict,
    template_path: Path,
    out_path: Path,
    force: bool = False,
) -> Path:
    """Validate lesson data and render a standalone offline HTML file."""
    validate_data(data)
    if out_path.suffix.lower() != ".html":
        raise ValueError("Output path must end with .html")
    if out_path.exists() and not force:
        raise FileExistsError(f"Output already exists: {out_path} (pass --force to overwrite)")

    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    for char, replacement in [
        ("&", "\\u0026"),
        ("<", "\\u003c"),
        (">", "\\u003e"),
        ("\u2028", "\\u2028"),
        ("\u2029", "\\u2029"),
    ]:
        payload = payload.replace(char, replacement)

    template = template_path.read_text(encoding="utf-8")
    before, slot, after = template.partition("@@LESSON_DATA@@")
    if not slot or "@@LESSON_DATA@@" in after:
        raise ValueError("Template must contain exactly one @@LESSON_DATA@@ slot")

    before = before.replace("@@TITLE@@", html.escape(data["meta"]["title"], quote=True))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(before + payload + after, encoding="utf-8")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("json_path", type=Path, help="Path to validated lesson JSON")
    parser.add_argument("--out", required=True, type=Path, help="Output HTML path")
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE, help="HTML template path")
    parser.add_argument("--force", action="store_true", help="Overwrite existing output HTML")
    args = parser.parse_args()

    data = json.loads(args.json_path.read_text(encoding="utf-8"))
    out = render_html(data, args.template, args.out, force=args.force)
    print(f"HTML created -> {out}")


if __name__ == "__main__":
    main()
