#!/usr/bin/env python3
"""Check generated learning content against an independently extracted source."""
import argparse
import json
import re
from pathlib import Path
from extract_pdf import extract, normalized


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value, where):
    require(isinstance(value, str) and bool(value.strip()), f'{where}: nonempty text required')


def validate(lesson, source):
    require(isinstance(lesson, dict) and isinstance(source, dict), 'Expected JSON objects')
    require(lesson.get('schema_version') == source.get('schema_version') == 1, 'Unsupported schema version')
    fingerprint = source.get('source')
    require(isinstance(fingerprint, dict) and bool(re.fullmatch(r'[0-9a-f]{64}', str(fingerprint.get('sha256', '')))), 'Missing PDF fingerprint')
    require(type(fingerprint.get('page_count')) is int and fingerprint['page_count'] > 0, 'Invalid source page count')
    text(fingerprint.get('filename'), 'source.filename')
    require(lesson.get('source') == fingerprint, 'Source PDF fingerprint/metadata changed')
    meta = lesson.get('meta')
    require(isinstance(meta, dict), 'meta required')
    for key in ('title', 'course', 'scope', 'source_title', 'recap_expression'):
        text(meta.get(key), f'meta.{key}')
    originals, chapters = source.get('chapters'), lesson.get('chapters')
    require(isinstance(originals, list) and len(originals) > 0, 'Source has no passages')
    require(isinstance(chapters, list) and len(chapters) == len(originals), 'Passage count mismatch')
    seen_ids = set()
    for ci, (chapter, original) in enumerate(zip(chapters, originals), 1):
        require(isinstance(chapter, dict) and isinstance(original, dict), f'Passage {ci}: expected object')
        where = f'Passage {ci}'
        for field in ('id', 'label', 'source'):
            require(chapter.get(field) == original.get(field), f'{where}: {field} changed')
        text(chapter.get('id'), f'{where}.id')
        require(chapter['id'] not in seen_ids, f'{where}: duplicate ID')
        seen_ids.add(chapter['id'])
        text(chapter.get('label'), f'{where}.label')
        for field in ('title', 'summary'):
            text(chapter.get(field), f'{where}.{field}')
        sentences, raw = chapter.get('sentences'), original.get('sentences')
        require(isinstance(raw, list) and len(raw) > 0, f'{where}: source is empty')
        require(isinstance(sentences, list) and len(sentences) == len(raw), f'{where}: sentence count mismatch')
        for si, (sentence, original_sentence) in enumerate(zip(sentences, raw), 1):
            where_s = f'{where} sentence {si}'
            require(isinstance(sentence, dict), f'{where_s}: expected object')
            require(sentence.get('no') == si, f'{where_s}: numbering mismatch')
            for field in ('no', 'en', 'ko', 'pdf_page', 'printed_page'):
                require(sentence.get(field) == original_sentence.get(field), f'{where_s}: source {field} changed')
            for field in ('en', 'ko', 'note'):
                text(sentence.get(field), f'{where_s}.{field}')
            require(type(sentence.get('pdf_page')) is int and 1 <= sentence['pdf_page'] <= fingerprint['page_count'], f'{where_s}: invalid PDF page')
            require(isinstance(sentence.get('printed_page'), str), f'{where_s}: printed_page must be string')
            chunks = sentence.get('chunks')
            require(isinstance(chunks, list) and len(chunks) > 0, f'{where_s}: no chunks')
            for chunk in chunks:
                require(isinstance(chunk, dict), f'{where_s}: invalid chunk')
                text(chunk.get('word'), f'{where_s}.chunk.word')
                text(chunk.get('meaning'), f'{where_s}.chunk.meaning')
                if 'role' in chunk and chunk['role'] is not None:
                    require(chunk['role'] in ('core', 'mod', 'conn'), f'{where_s}.chunk.role must be core, mod, or conn')
            require(normalized(' '.join(c['word'] for c in chunks)) == normalized(sentence['en']), f'{where_s}: chunks do not reconstruct source')
            vocab = sentence.get('vocab')
            require(isinstance(vocab, list) and 1 <= len(vocab) <= 3, f'{where_s}: supply 1–3 relevant vocabulary entries')
            for entry in vocab:
                require(isinstance(entry, dict), f'{where_s}: invalid vocabulary')
                for field in ('term', 'meaning', 'detail'):
                    text(entry.get(field), f'{where_s}.vocab.{field}')
                if 'pos' in entry and entry['pos'] is not None:
                    text(entry.get('pos'), f'{where_s}.vocab.pos')
    return {'passages': len(chapters), 'sentences': sum(len(c['sentences']) for c in chapters)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('lesson', type=Path)
    p.add_argument('--pdf', required=True, type=Path, help='Re-extract source independently; do not trust lesson JSON')
    a = p.parse_args()
    try:
        counts = validate(json.loads(a.lesson.read_text(encoding='utf-8')), extract(a.pdf))
    except (ValueError, OSError, RuntimeError, KeyError, TypeError) as exc:
        p.exit(1, f'Validation failed: {exc}\n')
    print(json.dumps(counts, ensure_ascii=False))


if __name__ == '__main__':
    main()
