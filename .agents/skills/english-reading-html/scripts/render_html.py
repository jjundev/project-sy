#!/usr/bin/env python3
"""Render validated content into the preserved, offline sample design."""
import argparse
import html
import json
from pathlib import Path
from extract_pdf import extract
from validate_content import validate

TEMPLATE = Path(__file__).resolve().parents[1] / 'assets' / 'template.html'


def render(lesson, source):
    validate(lesson, source)
    data = json.dumps(lesson, ensure_ascii=False, separators=(',', ':'))
    # JSON is inert, including strings containing closing script tags or JS separators.
    for char, replacement in [('&', '\\u0026'), ('<', '\\u003c'), ('>', '\\u003e'), ('\u2028', '\\u2028'), ('\u2029', '\\u2029')]:
        data = data.replace(char, replacement)
    template = TEMPLATE.read_text(encoding='utf-8')
    # Replace the data slot first so user text containing another slot remains inert.
    before, slot, after = template.partition('@@LESSON_DATA@@')
    if not slot or '@@LESSON_DATA@@' in after:
        raise ValueError('Template must contain exactly one data slot')
    before = before.replace('@@TITLE@@', html.escape(lesson['meta']['title'], quote=True))
    return before + data + after


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('lesson', type=Path)
    p.add_argument('--pdf', required=True, type=Path)
    p.add_argument('--out', required=True, type=Path)
    p.add_argument('--force', action='store_true', help='Replace an existing output HTML')
    a = p.parse_args()
    try:
        if a.out.suffix.lower() != '.html':
            raise ValueError('Output must end with .html')
        protected = {a.lesson.resolve(), a.pdf.resolve(), TEMPLATE.resolve()}
        if a.out.resolve() in protected:
            raise ValueError('Output must not overwrite an input or the template')
        if a.out.exists() and not a.force:
            raise ValueError('Output exists; choose another name or pass --force intentionally')
        result = render(json.loads(a.lesson.read_text(encoding='utf-8')), extract(a.pdf))
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(result, encoding='utf-8')
    except (ValueError, OSError, RuntimeError, KeyError, TypeError) as exc:
        p.exit(1, f'Render failed: {exc}\n')
    print(f'HTML created → {a.out}')


if __name__ == '__main__':
    main()
