#!/usr/bin/env python3
"""Extract numbered English/Korean pairs without splitting a mixed-language line."""
import argparse
import hashlib
import json
import re
import unicodedata
from pathlib import Path

HANGUL = re.compile(r'[가-힣]')
MARKER = re.compile(r'^\[(\d+)\]\s*(.+)$')


def normalized(text):
    return ' '.join(text.split())


def page_lines(page):
    """Keep actual PDF lines; character-language splits corrupt 3년/Macpherson이."""
    rows = []
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines', []):
            text = normalized(''.join(s['text'] for s in line['spans']))
            if text:
                rows.append((line['bbox'], text))
    return sorted(rows, key=lambda row: (round(row[0][1], 1), row[0][0]))


def extract(path):
    try:
        import fitz
    except ImportError as exc:
        raise ValueError('PyMuPDF is required: python3 -m pip install pymupdf') from exc
    path = Path(path)
    chapters = []
    with fitz.open(path) as doc:
        if doc.needs_pass:
            raise ValueError('Password-protected PDF: provide an unlocked copy.')
        if not len(doc):
            raise ValueError('PDF has no pages.')
        for pi, page in enumerate(doc, 1):
            rows = page_lines(page)
            markers = [i for i, (_, text) in enumerate(rows) if MARKER.match(text)]
            if not markers:
                raise ValueError(f'PDF page {pi}: no [n] English/Korean pairs; inspect layout or OCR first.')
            first = markers[0]
            header = ' '.join(text for _, text in rows[:first])
            unit = re.search(r'(?:고\s*\d+|중\s*\d+|강)\s+(\d{1,2})(?:\s|$)', header)
            question = next((text for box, text in reversed(rows[:first]) if re.fullmatch(r'\d{1,2}', text)), None)
            footer = [text for box, text in rows if box[1] > page.rect.height * .9 and re.fullmatch(r'\d+', text)]
            printed = footer[-1] if footer else ''
            for mi, start in enumerate(markers):
                end = markers[mi + 1] if mi + 1 < len(markers) else len(rows)
                marker = MARKER.match(rows[start][1])
                no, opening = int(marker.group(1)), marker.group(2)
                if HANGUL.search(opening):
                    raise ValueError(f'PDF page {pi} [{no}]: English source contains Korean; inspect layout.')
                if no == 1:
                    label = f'{int(unit.group(1))}강 · {question}번' if unit and question else f'지문 {len(chapters) + 1}'
                    chapters.append({'id': f'p{pi}-q{len(chapters) + 1}', 'label': label,
                                     'source': printed, 'sentences': []})
                if not chapters or no != len(chapters[-1]['sentences']) + 1:
                    raise ValueError(f'PDF page {pi} [{no}]: duplicate, missing, or out-of-order sentence number.')
                en_lines, ko_lines = [opening], []
                for box, text in rows[start + 1:end]:
                    if box[1] > page.rect.height * .9 and re.fullmatch(r'\d+', text):
                        continue
                    if ko_lines or HANGUL.search(text):
                        ko_lines.append(text)
                    else:
                        en_lines.append(text)
                if not ko_lines:
                    raise ValueError(f'PDF page {pi} [{no}]: provided Korean translation missing.')
                chapters[-1]['sentences'].append({
                    'no': no, 'en': normalized(' '.join(en_lines)), 'ko': normalized(' '.join(ko_lines)),
                    'pdf_page': pi, 'printed_page': printed,
                })
        count = len(doc)
    return {'schema_version': 1,
            'source': {'filename': unicodedata.normalize('NFC', path.name), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'page_count': count},
            'chapters': chapters}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    try:
        data = extract(args.pdf)
        if args.out.resolve() == args.pdf.resolve():
            raise ValueError('Output must not overwrite the source PDF.')
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    except (ValueError, OSError, RuntimeError) as exc:
        parser.exit(1, f'Extraction failed: {exc}\n')
    print(f"Extracted {len(data['chapters'])} passages / {sum(len(c['sentences']) for c in data['chapters'])} sentences → {args.out}")


if __name__ == '__main__':
    main()
