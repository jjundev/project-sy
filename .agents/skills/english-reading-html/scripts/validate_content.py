#!/usr/bin/env python3
"""Check generated learning content against an independently extracted source."""
import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from extract_pdf import extract, normalized

ALLOWED_SVG_TAGS = {
    'svg', 'g', 'path', 'circle', 'ellipse', 'rect', 'line', 'polyline',
    'polygon', 'text', 'tspan', 'defs', 'linearGradient', 'radialGradient',
    'stop', 'marker', 'title', 'desc',
}
MAX_SVG_BYTES = 12 * 1024


def _local_tag(tag):
    if '}' in tag:
        return tag.split('}', 1)[1]
    return tag


def validate_visual_context(vc, where):
    if isinstance(vc, str):
        text(vc, where)
        return
    require(isinstance(vc, dict), f'{where}: expected object or string')
    text(vc.get('motif'), f'{where}.motif')
    anchors = vc.get('anchor_elements')
    require(isinstance(anchors, list) and len(anchors) >= 1, f'{where}.anchor_elements: expected non-empty list')
    for i, item in enumerate(anchors, 1):
        text(item, f'{where}.anchor_elements[{i}]')


def validate_illustration(ill, where):
    require(isinstance(ill, dict), f'{where}: expected object')
    svg = ill.get('svg')
    text(svg, f'{where}.svg')
    require(len(svg.encode('utf-8')) <= MAX_SVG_BYTES, f'{where}.svg: exceeds {MAX_SVG_BYTES} bytes')
    text(ill.get('alt'), f'{where}.alt')
    if 'caption' in ill and ill['caption'] is not None:
        text(ill.get('caption'), f'{where}.caption')
    try:
        root = ET.fromstring(svg.strip())
    except ET.ParseError as exc:
        raise ValueError(f'{where}.svg: invalid XML ({exc})') from exc
    require(_local_tag(root.tag) == 'svg', f'{where}.svg: root element must be <svg>')
    require(bool(root.attrib.get('viewBox', '').strip()), f'{where}.svg: viewBox attribute required')
    for elem in root.iter():
        tag = _local_tag(elem.tag)
        require(tag in ALLOWED_SVG_TAGS, f'{where}.svg: disallowed tag <{tag}>')
        for attr, val in elem.attrib.items():
            attr_name = _local_tag(attr).lower()
            val_str = str(val).strip()
            require(not attr_name.startswith('on'), f'{where}.svg: disallowed event attribute {attr_name}')
            require('javascript:' not in val_str.lower(), f'{where}.svg: disallowed javascript: URL')
            if attr_name == 'href':
                require(val_str.startswith('#'), f'{where}.svg: external href disallowed ({val_str})')
            if attr_name == 'style' and re.search(r'url\s*\(\s*[\'"]?(?!#)', val_str, re.I):
                raise ValueError(f'{where}.svg: external style url() disallowed')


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
                if 'spans' in chunk and chunk['spans'] is not None:
                    spans = chunk['spans']
                    require(isinstance(spans, list) and len(spans) > 0, f'{where_s}.chunk.spans must be non-empty list')
                    for sp in spans:
                        require(isinstance(sp, dict), f'{where_s}.chunk.span must be object')
                        text(sp.get('text'), f'{where_s}.chunk.span.text')
                        if 'svoc' in sp and sp['svoc'] is not None:
                            require(sp['svoc'] in ('s', 'v', 'o', 'c'), f'{where_s}.chunk.span.svoc must be s, v, o, or c')
                    require(normalized(' '.join(sp['text'] for sp in spans)) == normalized(chunk['word']), f'{where_s}.chunk.spans do not reconstruct chunk word')
            require(normalized(' '.join(c['word'] for c in chunks)) == normalized(sentence['en']), f'{where_s}: chunks do not reconstruct source')
            vocab = sentence.get('vocab')
            require(isinstance(vocab, list) and 1 <= len(vocab) <= 3, f'{where_s}: supply 1–3 relevant vocabulary entries')
            for entry in vocab:
                require(isinstance(entry, dict), f'{where_s}: invalid vocabulary')
                for field in ('term', 'meaning', 'detail'):
                    text(entry.get(field), f'{where_s}.vocab.{field}')
                if 'pos' in entry and entry['pos'] is not None:
                    text(entry.get('pos'), f'{where_s}.vocab.pos')
            if 'illustration' in sentence and sentence['illustration'] is not None:
                validate_illustration(sentence['illustration'], f'{where_s}.illustration')
        if 'visual_context' in chapter and chapter['visual_context'] is not None:
            validate_visual_context(chapter['visual_context'], f'{where}.visual_context')
        if 'wrapup' in chapter and chapter['wrapup'] is not None:
            validate_wrapup(chapter['wrapup'], f'{where}.wrapup')
        if 'quizzes' in chapter and chapter['quizzes'] is not None:
            validate_quizzes(chapter['quizzes'], f'{where}.quizzes', sentence_count=len(sentences))
    return {'passages': len(chapters), 'sentences': sum(len(c['sentences']) for c in chapters)}


def validate_wrapup(wrapup, where):
    require(isinstance(wrapup, dict), f'{where}: expected object')
    text(wrapup.get('takeaway'), f'{where}.takeaway')
    if 'layout' in wrapup and wrapup['layout'] is not None:
        require(wrapup['layout'] in ('flow', 'contrast', 'problem_solution'), f'{where}.layout must be flow, contrast, or problem_solution')
    nodes = wrapup.get('nodes')
    flow = wrapup.get('flow')
    require(nodes is not None or flow is not None, f'{where}: nodes or flow required')
    if nodes is not None:
        require(isinstance(nodes, list) and len(nodes) >= 2, f'{where}.nodes: at least 2 nodes required')
        for i, node in enumerate(nodes, 1):
            require(isinstance(node, dict), f'{where}.nodes[{i}]: expected object')
            text(node.get('text'), f'{where}.nodes[{i}].text')
    if flow is not None:
        require(isinstance(flow, list) and len(flow) >= 2, f'{where}.flow: at least 2 items required')
        for i, item in enumerate(flow, 1):
            require(isinstance(item, dict), f'{where}.flow[{i}]: expected object')
            text(item.get('text'), f'{where}.flow[{i}].text')
    if 'concepts' in wrapup and wrapup['concepts'] is not None:
        require(isinstance(wrapup['concepts'], list), f'{where}.concepts: expected list')
        for i, c in enumerate(wrapup['concepts'], 1):
            require(isinstance(c, dict), f'{where}.concepts[{i}]: expected object')
            text(c.get('title'), f'{where}.concepts[{i}].title')
            text(c.get('body'), f'{where}.concepts[{i}].body')


def validate_quizzes(quizzes, where, sentence_count=None):
    require(isinstance(quizzes, list) and 1 <= len(quizzes) <= 6, f'{where}: expected 1–6 quiz items')
    valid_letters = ('A', 'B', 'C', 'D', 'E')
    sent_ref_re = re.compile(r'(\d+)\s*(?:번\s*)?문장')
    for i, q in enumerate(quizzes, 1):
        qw = f'{where}[{i}]'
        require(isinstance(q, dict), f'{qw}: expected object')
        qtype = q.get('type', 'choice')
        require(qtype in ('choice', 'short'), f'{qw}.type must be choice or short')
        if 'category' in q and q['category'] is not None:
            require(q['category'] in ('comprehension', 'language', 'grammar', 'vocab'), f'{qw}.category invalid')
        text(q.get('prompt'), f'{qw}.prompt')
        all_refs = set()
        if 'ref_sentences' in q and q['ref_sentences'] is not None:
            refs = q['ref_sentences']
            require(isinstance(refs, list), f'{qw}.ref_sentences: expected list of ints')
            for ri, n in enumerate(refs, 1):
                require(type(n) is int and n >= 1, f'{qw}.ref_sentences[{ri}]: must be positive int')
                if sentence_count is not None:
                    require(n <= sentence_count, f'{qw}.ref_sentences[{ri}]: sentence {n} out of range (1..{sentence_count})')
                all_refs.add(n)
        ref_texts = [str(q.get('title') or ''), str(q.get('prompt') or '')]
        if qtype == 'choice':
            choices = q.get('choices')
            require(isinstance(choices, list) and 2 <= len(choices) <= 5, f'{qw}.choices: expected 2–5 options')
            for ci, ch in enumerate(choices, 1):
                text(ch, f'{qw}.choices[{ci}]')
                letter = valid_letters[ci - 1]
                require(not re.match(rf'^\s*{letter}\s*[.):]\s+', ch, re.I), f'{qw}.choices[{ci}]: redundant leading prefix "{letter}."')
                ref_texts.append(ch)
            answer = q.get('answer')
            require(answer in valid_letters[:len(choices)], f'{qw}.answer must be one of {valid_letters[:len(choices)]}')
            if 'diagnostics' in q and q['diagnostics'] is not None:
                diags = q['diagnostics']
                require(isinstance(diags, list) and len(diags) == len(choices), f'{qw}.diagnostics length mismatch')
                for di, d in enumerate(diags, 1):
                    text(d, f'{qw}.diagnostics[{di}]')
        else:
            answers = q.get('answers')
            require(isinstance(answers, list) and len(answers) >= 1, f'{qw}.answers: expected non-empty list')
            for ai, ans in enumerate(answers, 1):
                text(ans, f'{qw}.answers[{ai}]')
            text(q.get('explanation'), f'{qw}.explanation')
        for m in sent_ref_re.finditer('\n'.join(ref_texts)):
            n = int(m.group(1))
            if sentence_count is not None:
                require(1 <= n <= sentence_count, f'{qw}: referenced sentence {n} out of range (1..{sentence_count})')
            all_refs.add(n)
        require(len(all_refs) <= 1, f'{qw}: references multiple sentences {sorted(all_refs)}; use at most 1 sentence')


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
