#!/usr/bin/env python3
"""Split, validate, and merge passage batches for parallel authoring."""
import argparse
import json
import re
from pathlib import Path

from extract_pdf import normalized
from validate_content import (
    require,
    text,
    validate_illustration,
    validate_quizzes,
    validate_visual_context,
    validate_wrapup,
)

BATCH_SRC_RE = re.compile(r'^b(\d+)_source\.json$')


def split_batches(source_data, out_dir, batch_size=6, max_sentences=70):
    require(isinstance(source_data, dict), 'Expected source JSON object')
    require(source_data.get('schema_version') == 1, 'Unsupported schema version')
    chapters = source_data.get('chapters')
    require(isinstance(chapters, list) and len(chapters) > 0, 'Source has no passages')
    require(isinstance(batch_size, int) and batch_size >= 1, 'batch_size must be >= 1')
    require(isinstance(max_sentences, int) and max_sentences >= 1, 'max_sentences must be >= 1')

    batches = []
    cur = []
    cur_sents = 0
    for ch in chapters:
        sc = len(ch.get('sentences', []))
        if cur and (len(cur) >= batch_size or cur_sents + sc > max_sentences):
            batches.append(cur)
            cur = []
            cur_sents = 0
        cur.append(ch)
        cur_sents += sc
    if cur:
        batches.append(cur)

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        'schema_version': 1,
        'source': source_data['source'],
        'batch_size': batch_size,
        'max_sentences': max_sentences,
        'batches': [],
    }
    for i, batch in enumerate(batches, 1):
        src_name = f'b{i}_source.json'
        out_name = f'b{i}_out.json'
        (out_dir / src_name).write_text(json.dumps(batch, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        manifest['batches'].append({
            'index': i,
            'source_file': src_name,
            'output_file': out_name,
            'passage_ids': [c['id'] for c in batch],
            'passage_count': len(batch),
            'sentence_count': sum(len(c['sentences']) for c in batch),
        })
    (out_dir / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    return manifest


def validate_batch(originals, chapters, strict_quiz=True, strict_svg=True):
    require(isinstance(originals, list) and len(originals) > 0, 'Batch source must be a non-empty list')
    require(isinstance(chapters, list) and len(chapters) == len(originals),
            f'Passage count mismatch: expected {len(originals)}, got {len(chapters) if isinstance(chapters, list) else type(chapters).__name__}')
    seen_ids = set()
    for ci, (chapter, original) in enumerate(zip(chapters, originals), 1):
        where = f'Passage {ci} ({original.get("label", "?")})'
        require(isinstance(chapter, dict) and isinstance(original, dict), f'{where}: expected object')
        for field in ('id', 'label', 'source'):
            require(chapter.get(field) == original.get(field), f'{where}: {field} changed')
        require(chapter['id'] not in seen_ids, f'{where}: duplicate ID')
        seen_ids.add(chapter['id'])
        for field in ('title', 'summary'):
            text(chapter.get(field), f'{where}.{field}')
        sentences, raw = chapter.get('sentences'), original.get('sentences')
        require(isinstance(raw, list) and len(raw) > 0, f'{where}: source is empty')
        require(isinstance(sentences, list) and len(sentences) == len(raw), f'{where}: sentence count mismatch')
        for si, (s, orig_s) in enumerate(zip(sentences, raw), 1):
            ws = f'{where} sentence {si}'
            require(isinstance(s, dict), f'{ws}: expected object')
            for field in ('no', 'en', 'ko', 'pdf_page', 'printed_page'):
                require(s.get(field) == orig_s.get(field), f'{ws}: source {field} changed')
            text(s.get('note'), f'{ws}.note')
            chunks = s.get('chunks')
            require(isinstance(chunks, list) and len(chunks) > 0, f'{ws}: no chunks')
            for ch in chunks:
                require(isinstance(ch, dict), f'{ws}: invalid chunk')
                text(ch.get('word'), f'{ws}.chunk.word')
                text(ch.get('meaning'), f'{ws}.chunk.meaning')
                if 'role' in ch and ch['role'] is not None:
                    require(ch['role'] in ('core', 'mod', 'conn'), f'{ws}.chunk.role must be core, mod, or conn')
                if 'spans' in ch and ch['spans'] is not None:
                    spans = ch['spans']
                    require(isinstance(spans, list) and len(spans) > 0, f'{ws}.chunk.spans must be non-empty list')
                    for sp in spans:
                        require(isinstance(sp, dict), f'{ws}.chunk.span must be object')
                        text(sp.get('text'), f'{ws}.chunk.span.text')
                        if 'svoc' in sp and sp['svoc'] is not None:
                            require(sp['svoc'] in ('s', 'v', 'o', 'c'), f'{ws}.chunk.span.svoc must be s, v, o, or c')
                    require(normalized(' '.join(sp['text'] for sp in spans)) == normalized(ch['word']),
                            f'{ws}.chunk.spans do not reconstruct chunk word')
            rebuilt = normalized(' '.join(c['word'] for c in chunks))
            target = normalized(s['en'])
            require(rebuilt == target, f'{ws}: chunks do not reconstruct source')
            vocab = s.get('vocab')
            require(isinstance(vocab, list) and 1 <= len(vocab) <= 3, f'{ws}: supply 1-3 relevant vocabulary entries')
            for entry in vocab:
                require(isinstance(entry, dict), f'{ws}: invalid vocabulary')
                for field in ('term', 'meaning', 'detail'):
                    text(entry.get(field), f'{ws}.vocab.{field}')
                if 'pos' in entry and entry['pos'] is not None:
                    text(entry.get('pos'), f'{ws}.vocab.pos')
            if strict_svg:
                require('illustration' in s and s['illustration'] is not None, f'{ws}.illustration required')
                validate_illustration(s['illustration'], f'{ws}.illustration')
            elif 'illustration' in s and s['illustration'] is not None:
                validate_illustration(s['illustration'], f'{ws}.illustration')
        if strict_svg:
            require('visual_context' in chapter and chapter['visual_context'] is not None,
                    f'{where}.visual_context required')
            validate_visual_context(chapter['visual_context'], f'{where}.visual_context')
        elif 'visual_context' in chapter and chapter['visual_context'] is not None:
            validate_visual_context(chapter['visual_context'], f'{where}.visual_context')
        if strict_quiz:
            validate_wrapup(chapter.get('wrapup'), f'{where}.wrapup')
            quizzes = chapter.get('quizzes')
            validate_quizzes(quizzes, f'{where}.quizzes')
            require(3 <= len(quizzes) <= 4, f'{where}.quizzes: expected 3-4 items, got {len(quizzes)}')
            has_comp = any(q.get('category') == 'comprehension' for q in quizzes)
            has_lang = any(q.get('category') in ('language', 'grammar', 'vocab') for q in quizzes)
            has_choice = any(q.get('type', 'choice') == 'choice' for q in quizzes)
            has_short = any(q.get('type') == 'short' for q in quizzes)
            require(has_comp and has_lang, f'{where}.quizzes: must mix comprehension and language/grammar/vocab')
            require(has_choice and has_short, f'{where}.quizzes: must mix choice and short')
        else:
            if 'wrapup' in chapter and chapter['wrapup'] is not None:
                validate_wrapup(chapter['wrapup'], f'{where}.wrapup')
            if 'quizzes' in chapter and chapter['quizzes'] is not None:
                validate_quizzes(chapter['quizzes'], f'{where}.quizzes')
    return {'passages': len(chapters), 'sentences': sum(len(c['sentences']) for c in chapters)}


def merge_batches(source_data, batches_dir, meta, strict_quiz=True, strict_svg=True):
    require(isinstance(source_data, dict) and source_data.get('schema_version') == 1, 'Invalid source JSON')
    require(isinstance(meta, dict), 'meta must be a JSON object')
    for key in ('title', 'course', 'scope', 'source_title', 'recap_expression'):
        text(meta.get(key), f'meta.{key}')
    batches_dir = Path(batches_dir)
    src_files = []
    for p in batches_dir.iterdir():
        m = BATCH_SRC_RE.match(p.name)
        if m:
            src_files.append((int(m.group(1)), p))
    src_files.sort(key=lambda r: r[0])
    require(len(src_files) > 0, f'No b*_source.json files found in {batches_dir}')

    merged = []
    seen_ids = set()
    for idx, src_path in src_files:
        out_path = batches_dir / f'b{idx}_out.json'
        require(out_path.exists(), f'Missing batch output: {out_path.name}')
        originals = json.loads(src_path.read_text(encoding='utf-8'))
        chapters = json.loads(out_path.read_text(encoding='utf-8'))
        validate_batch(originals, chapters, strict_quiz=strict_quiz, strict_svg=strict_svg)
        for ch in chapters:
            require(ch['id'] not in seen_ids, f'Duplicate passage ID across batches: {ch["id"]}')
            seen_ids.add(ch['id'])
            merged.append(ch)

    expected_ids = [c['id'] for c in source_data['chapters']]
    actual_ids = [c['id'] for c in merged]
    require(actual_ids == expected_ids, 'Merged passage IDs/order do not match source.json')

    return {
        'schema_version': 1,
        'source': source_data['source'],
        'meta': meta,
        'chapters': merged,
    }


def _cmd_split(args):
    data = json.loads(args.source.read_text(encoding='utf-8'))
    manifest = split_batches(data, args.out_dir, batch_size=args.batch_size, max_sentences=args.max_sentences)
    total_p = sum(b['passage_count'] for b in manifest['batches'])
    total_s = sum(b['sentence_count'] for b in manifest['batches'])
    print(f"Split {total_p} passages / {total_s} sentences into {len(manifest['batches'])} batches → {args.out_dir}")


def _cmd_validate(args):
    originals = json.loads(args.batch_source.read_text(encoding='utf-8'))
    chapters = json.loads(args.batch_out.read_text(encoding='utf-8'))
    counts = validate_batch(
        originals,
        chapters,
        strict_quiz=not args.allow_no_quiz,
        strict_svg=not args.allow_no_svg,
    )
    print(f"OK: {args.batch_out.name} ({counts['passages']} passages, {counts['sentences']} sentences)")


def _cmd_merge(args):
    protected = {args.source.resolve(), args.meta.resolve()}
    out = args.out.resolve()
    require(out not in protected, 'Output must not overwrite source.json or meta.json')
    require(not out.exists() or args.force, 'Output exists; choose another name or pass --force intentionally')
    source_data = json.loads(args.source.read_text(encoding='utf-8'))
    meta = json.loads(args.meta.read_text(encoding='utf-8'))
    lesson = merge_batches(
        source_data,
        args.batches_dir,
        meta,
        strict_quiz=not args.allow_no_quiz,
        strict_svg=not args.allow_no_svg,
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(lesson, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"Merged {len(lesson['chapters'])} passages / {sum(len(c['sentences']) for c in lesson['chapters'])} sentences → {args.out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='cmd', required=True)

    p_split = sub.add_parser('split', help='Split source.json into batch source files')
    p_split.add_argument('source', type=Path)
    p_split.add_argument('--out-dir', required=True, type=Path)
    p_split.add_argument('--batch-size', type=int, default=6)
    p_split.add_argument('--max-sentences', type=int, default=70)
    p_split.set_defaults(func=_cmd_split)

    p_val = sub.add_parser('validate', help='Validate one enriched batch JSON against its source batch')
    p_val.add_argument('batch_source', type=Path)
    p_val.add_argument('batch_out', type=Path)
    p_val.add_argument('--allow-no-quiz', action='store_true', help='Relax required wrapup/quiz mix checks')
    p_val.add_argument('--allow-no-svg', action='store_true', help='Relax required visual_context/illustration SVG checks')
    p_val.set_defaults(func=_cmd_validate)

    p_merge = sub.add_parser('merge', help='Merge validated batch JSONs into lesson.json')
    p_merge.add_argument('source', type=Path)
    p_merge.add_argument('--batches-dir', required=True, type=Path)
    p_merge.add_argument('--meta', required=True, type=Path)
    p_merge.add_argument('--out', required=True, type=Path)
    p_merge.add_argument('--allow-no-quiz', action='store_true', help='Relax required wrapup/quiz mix checks')
    p_merge.add_argument('--allow-no-svg', action='store_true', help='Relax required visual_context/illustration SVG checks')
    p_merge.add_argument('--force', action='store_true', help='Replace an existing output lesson.json')
    p_merge.set_defaults(func=_cmd_merge)

    args = parser.parse_args()
    try:
        args.func(args)
    except (ValueError, OSError, RuntimeError, KeyError, TypeError) as exc:
        parser.exit(1, f'Batch error: {exc}\n')


if __name__ == '__main__':
    main()
