"""Behavioral checks: source fidelity, unsupported inputs, safe standalone rendering."""
import copy
import importlib.util
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))


def sample_source():
    return {
        'schema_version': 1,
        'source': {'filename': 'lesson.pdf', 'sha256': 'a' * 64, 'page_count': 1},
        'chapters': [{'id': 'p1-q1', 'label': '1강 · 01번', 'source': '12',
                      'sentences': [{'no': 1, 'en': 'We learn together.', 'ko': '우리는 함께 배운다.',
                                     'pdf_page': 1, 'printed_page': '12'}]}],
    }


def sample_lesson():
    d = copy.deepcopy(sample_source())
    d['meta'] = {'title': '함께 읽기', 'course': '새 교재', 'scope': '1강',
                 'source_title': '새 교재', 'recap_expression': 'learn together'}
    c = d['chapters'][0]
    c.update(title='함께 배워요', summary='함께 배우는 이야기입니다.')
    c['sentences'][0].update(
        chunks=[{'word': 'We', 'meaning': '우리는'}, {'word': 'learn together.', 'meaning': '함께 배운다'}],
        note='We가 주어이고 learn이 동사입니다.',
        vocab=[{'term': 'together', 'meaning': '함께', 'detail': '같이 행동함을 나타내요.'}],
    )
    return d


class PipelineTests(unittest.TestCase):
    def module(self, name):
        self.assertIsNotNone(importlib.util.find_spec(name), f'{name} implementation missing')
        return __import__(name)

    def test_rejects_missing_sentence_and_changed_translation(self):
        mod = self.module('validate_content')
        for change in ('missing', 'ko', 'location', 'chunks', 'fingerprint', 'note'):
            with self.subTest(change=change):
                source, lesson = sample_source(), sample_lesson()
                s = lesson['chapters'][0]['sentences'][0]
                if change == 'missing':
                    lesson['chapters'][0]['sentences'].clear()
                elif change == 'ko':
                    s['ko'] = '원문과 다른 번역'
                elif change == 'location':
                    s['pdf_page'] = 2
                elif change == 'chunks':
                    s['chunks'][1]['word'] = 'learn.'
                elif change == 'fingerprint':
                    lesson['source']['sha256'] = 'b' * 64
                else:
                    s['note'] = ''
                with self.assertRaises(ValueError):
                    mod.validate(lesson, source)

    def test_valid_lesson_preserves_source_and_unicode(self):
        self.module('validate_content').validate(sample_lesson(), sample_source())

    def test_optional_role_and_pos_validation(self):
        mod = self.module('validate_content')
        lesson = sample_lesson()
        lesson['chapters'][0]['sentences'][0]['chunks'][0]['role'] = 'core'
        lesson['chapters'][0]['sentences'][0]['vocab'][0]['pos'] = 'adv.'
        mod.validate(lesson, sample_source())
        lesson['chapters'][0]['sentences'][0]['chunks'][0]['role'] = 'invalid'
        with self.assertRaises(ValueError):
            mod.validate(lesson, sample_source())

    def test_optional_wrapup_and_quizzes_validation(self):
        mod = self.module('validate_content')
        lesson = sample_lesson()
        lesson['chapters'][0]['wrapup'] = {
            'layout': 'contrast',
            'takeaway': '핵심 요지예요.',
            'nodes': [
                {'range': '1~2번', 'label': '입장 A', 'title': '객관적', 'text': '사물의 속성'},
                {'range': '3~5번', 'label': '입장 B', 'title': '주관적', 'text': '눈과 뇌의 해석'},
            ],
            'conclusion': '둘 다 맞아요.',
            'concepts': [{'title': 'color', 'body': '빛과 뇌의 합작품'}],
        }
        lesson['chapters'][0]['quizzes'] = [
            {
                'type': 'choice',
                'category': 'comprehension',
                'title': 'Q1. 주제',
                'prompt': '이 글의 주제는?',
                'choices': ['선택 A', '선택 B', '선택 C', '선택 D'],
                'answer': 'A',
                'diagnostics': ['정답 해설', '오답 B', '오답 C', '오답 D'],
            },
            {
                'type': 'short',
                'category': 'language',
                'title': 'Q2. 빈칸',
                'prompt': 'We learn ____.',
                'answers': ['together'],
                'explanation': '함께라는 뜻이에요.',
            },
        ]
        mod.validate(lesson, sample_source())

        bad_layout = copy.deepcopy(lesson)
        bad_layout['chapters'][0]['wrapup']['layout'] = 'unknown'
        with self.assertRaises(ValueError):
            mod.validate(bad_layout, sample_source())

        bad_quiz = copy.deepcopy(lesson)
        bad_quiz['chapters'][0]['quizzes'][0]['answer'] = 'Z'
        with self.assertRaises(ValueError):
            mod.validate(bad_quiz, sample_source())

        bad_short = copy.deepcopy(lesson)
        bad_short['chapters'][0]['quizzes'][1]['answers'] = []
        with self.assertRaises(ValueError):
            mod.validate(bad_short, sample_source())

    def test_renderer_embeds_data_safely_and_uses_new_metadata(self):
        mod = self.module('render_html')
        lesson = sample_lesson()
        payload = '</script><img src=x onerror="alert(1)"> &  '
        lesson['meta']['title'] = payload
        lesson['chapters'][0]['sentences'][0]['note'] = payload
        html = mod.render(lesson, sample_source())
        self.assertNotIn(payload, html)
        self.assertIn('새 교재', html)
        self.assertNotIn('8개 지문</strong>', html)
        self.assertNotIn('61문장</strong>', html)
        self.assertNotIn('fetch(', html)
        embedded = re.search(r'<script id="lesson-data" type="application/json">(.*?)</script>', html, re.S)
        self.assertIsNotNone(embedded)
        self.assertEqual(json.loads(embedded.group(1))['meta']['title'], payload)

    def test_renderer_cli_rejects_invalid_content_without_overwriting_output(self):
        import subprocess
        mod = self.module('extract_pdf')
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            pdf, lesson_path, output = base / 'input.pdf', base / 'lesson.json', base / 'lesson.html'
            self.make_pdf(pdf, [['[1] We learn together.', '우리는 함께 배운다.']])
            source = mod.extract(pdf)
            lesson = copy.deepcopy(source)
            lesson['meta'] = sample_lesson()['meta']
            lesson['chapters'][0].update(title='함께 배우기', summary='함께 배워요.')
            for key in ('chunks', 'note', 'vocab'):
                lesson['chapters'][0]['sentences'][0][key] = sample_lesson()['chapters'][0]['sentences'][0][key]
            lesson_path.write_text(json.dumps(lesson, ensure_ascii=False))
            command = [sys.executable, str(ROOT / 'scripts/render_html.py'), str(lesson_path),
                       '--pdf', str(pdf), '--out', str(output)]
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            good = output.read_bytes()
            lesson['chapters'][0]['sentences'][0]['chunks'][1]['word'] = 'learn.'
            lesson_path.write_text(json.dumps(lesson, ensure_ascii=False))
            result = subprocess.run(command + ['--force'], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(output.read_bytes(), good)
            # Re-reading the PDF must catch a changed input even if JSON is internally consistent.
            lesson = copy.deepcopy(source)
            lesson['meta'] = sample_lesson()['meta']
            lesson['chapters'][0].update(title='함께 배우기', summary='함께 배워요.')
            for key in ('chunks', 'note', 'vocab'):
                lesson['chapters'][0]['sentences'][0][key] = sample_lesson()['chapters'][0]['sentences'][0][key]
            lesson_path.write_text(json.dumps(lesson, ensure_ascii=False))
            pdf.unlink()
            self.make_pdf(pdf, [['[1] We read together.', '우리는 함께 읽는다.']])
            result = subprocess.run(command + ['--force'], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(output.read_bytes(), good)

    def make_pdf(self, path, texts):
        import fitz
        d = fitz.open()
        for lines in texts:
            p = d.new_page()
            y = 50
            for text in lines:
                p.insert_text((50, y), text, fontname='korea', fontsize=10)
                y += 20
        d.save(path)
        d.close()

    def test_extract_handles_numeric_and_latin_translation_starts(self):
        mod = self.module('extract_pdf')
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'input.pdf'
            self.make_pdf(p, [[
                'Practice 01', '[1] In year three, the crops rotate.',
                '3년 차에 작물은 순환한다.', '[2] Macpherson wrote in The Senses.',
                'Macpherson이 The Senses에서 썼다.',
            ]])
            d = mod.extract(p)
            sentences = d['chapters'][0]['sentences']
            self.assertEqual([s['en'] for s in sentences], [
                'In year three, the crops rotate.', 'Macpherson wrote in The Senses.'])
            self.assertEqual([s['ko'] for s in sentences], [
                '3년 차에 작물은 순환한다.', 'Macpherson이 The Senses에서 썼다.'])
            self.assertEqual(sentences[1]['pdf_page'], 1)

    def test_extract_fails_on_empty_unpaired_and_unrecognized_pages(self):
        mod = self.module('extract_pdf')
        cases = [[], [['[1] We learn.']], [['Unnumbered English.', '번호 없는 해석.']],
                 [['[1] We learn.', '우리는 배운다.'], ['Unrecognized body.']]]
        with tempfile.TemporaryDirectory() as td:
            for i, pages in enumerate(cases):
                p = Path(td) / f'{i}.pdf'
                self.make_pdf(p, pages or [[]])
                with self.subTest(i=i), self.assertRaises(ValueError):
                    mod.extract(p)

    def test_unicode_equivalent_paths_have_identical_source_identity(self):
        import unicodedata
        mod = self.module('extract_pdf')
        with tempfile.TemporaryDirectory() as td:
            composed = Path(td) / '해석.pdf'
            decomposed = Path(td) / unicodedata.normalize('NFD', composed.name)
            self.make_pdf(composed, [['[1] We learn.', '우리는 배운다.']])
            if not decomposed.exists():
                decomposed.write_bytes(composed.read_bytes())
            self.assertEqual(mod.extract(composed)['source'], mod.extract(decomposed)['source'])

    def test_extract_joins_continuation_pages_and_rejects_number_gaps(self):
        mod = self.module('extract_pdf')
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / 'continued.pdf'
            self.make_pdf(p, [['[1] We learn.', '우리는 배운다.'],
                              ['[2] We read.', '우리는 읽는다.']])
            d = mod.extract(p)
            self.assertEqual(len(d['chapters']), 1)
            self.assertEqual(d['chapters'][0]['sentences'][1]['pdf_page'], 2)
            p = Path(td) / 'gap.pdf'
            self.make_pdf(p, [['[1] We learn.', '우리는 배운다.', '[3] We read.', '우리는 읽는다.']])
            with self.assertRaises(ValueError):
                mod.extract(p)

    def _enriched_chapter(self, original):
        ch = copy.deepcopy(original)
        ch.update(
            title='제목',
            summary='요약입니다.',
            visual_context={'motif': '학습 카드', 'anchor_elements': ['카드', '화살표']},
        )
        for s in ch['sentences']:
            s.update(
                chunks=[{'word': s['en'], 'meaning': '직독직해 뜻', 'role': 'core'}],
                note='- 주어와 동사를 확인해요.',
                vocab=[{'term': 'learn', 'pos': 'v.', 'meaning': '배우다', 'detail': '학습한다는 뜻이에요.'}],
                illustration={
                    'svg': '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 160"><rect x="20" y="20" width="120" height="80" rx="12" fill="var(--pill)"/></svg>',
                    'alt': '학습 카드 장면',
                    'caption': '핵심 내용을 봐요.',
                },
            )
        ch['wrapup'] = {
            'layout': 'flow',
            'takeaway': '핵심 요지예요.',
            'nodes': [
                {'range': '1번', 'label': '도입', 'title': '핵심', 'text': '내용 설명'},
                {'range': '2번', 'label': '결론', 'title': '정리', 'text': '마무리 설명'},
            ],
            'concepts': [{'title': 'learn', 'body': '핵심 개념 설명'}],
        }
        ch['quizzes'] = [
            {
                'type': 'choice',
                'category': 'comprehension',
                'title': 'Q1. 요지',
                'prompt': '이 글의 요지는?',
                'choices': ['A 보기', 'B 보기', 'C 보기', 'D 보기'],
                'answer': 'A',
                'diagnostics': ['맞아요.', '아니에요.', '아니에요.', '아니에요.'],
            },
            {
                'type': 'choice',
                'category': 'vocab',
                'title': 'Q2. 어휘',
                'prompt': '알맞은 뜻은?',
                'choices': ['배우다', '달리다', '먹다', '자다'],
                'answer': 'A',
                'diagnostics': ['맞아요.', '아니에요.', '아니에요.', '아니에요.'],
            },
            {
                'type': 'short',
                'category': 'language',
                'title': 'Q3. 빈칸',
                'prompt': 'We ____ together.',
                'answers': ['learn'],
                'explanation': '동사 learn이 들어가요.',
            },
        ]
        return ch

    def test_batch_tools_split_validate_merge(self):
        bt = self.module('batch_tools')
        vc = self.module('validate_content')
        source = {
            'schema_version': 1,
            'source': {'filename': 'bulk.pdf', 'sha256': 'a' * 64, 'page_count': 2},
            'chapters': [
                {
                    'id': f'p1-q{i}',
                    'label': f'지문 {i}',
                    'source': str(i),
                    'sentences': [{'no': 1, 'en': 'We learn together.', 'ko': '우리는 함께 배운다.',
                                   'pdf_page': 1, 'printed_page': str(i)}],
                }
                for i in range(1, 5)
            ],
        }
        with tempfile.TemporaryDirectory() as td:
            bdir = Path(td) / 'batches'
            manifest = bt.split_batches(source, bdir, batch_size=2, max_sentences=10)
            self.assertEqual(len(manifest['batches']), 2)
            for b in manifest['batches']:
                originals = json.loads((bdir / b['source_file']).read_text(encoding='utf-8'))
                enriched = [self._enriched_chapter(c) for c in originals]
                (bdir / b['output_file']).write_text(json.dumps(enriched, ensure_ascii=False), encoding='utf-8')
                bt.validate_batch(originals, enriched, strict_quiz=True)
            merged = bt.merge_batches(source, bdir, sample_lesson()['meta'], strict_quiz=True)
            counts = vc.validate(merged, source)
            self.assertEqual(counts, {'passages': 4, 'sentences': 4})

    def test_batch_tools_rejects_missing_batch_and_strict_quiz_gaps(self):
        bt = self.module('batch_tools')
        source = sample_source()
        with tempfile.TemporaryDirectory() as td:
            bdir = Path(td) / 'batches'
            bt.split_batches(source, bdir, batch_size=1, max_sentences=10)
            with self.assertRaises(ValueError):
                bt.merge_batches(source, bdir, sample_lesson()['meta'])

            orig = json.loads((bdir / 'b1_source.json').read_text(encoding='utf-8'))
            # Missing wrapup/quizzes fails strict mode, passes relaxed mode.
            bare = [self._enriched_chapter(orig[0])]
            bare[0].pop('wrapup')
            bare[0].pop('quizzes')
            with self.assertRaises(ValueError):
                bt.validate_batch(orig, bare, strict_quiz=True)
            bt.validate_batch(orig, bare, strict_quiz=False)

            # Altered en fails always.
            bad_en = [self._enriched_chapter(orig[0])]
            bad_en[0]['sentences'][0]['en'] = 'We read together.'
            with self.assertRaises(ValueError):
                bt.validate_batch(orig, bad_en, strict_quiz=False)

            # Chunk mismatch fails always.
            bad_chunk = [self._enriched_chapter(orig[0])]
            bad_chunk[0]['sentences'][0]['chunks'][0]['word'] = 'We learn.'
            with self.assertRaises(ValueError):
                bt.validate_batch(orig, bad_chunk, strict_quiz=False)

            # Missing SVG fails strict_svg=True, passes strict_svg=False.
            no_svg = [self._enriched_chapter(orig[0])]
            no_svg[0].pop('visual_context')
            no_svg[0]['sentences'][0].pop('illustration')
            with self.assertRaises(ValueError):
                bt.validate_batch(orig, no_svg, strict_quiz=False, strict_svg=True)
            bt.validate_batch(orig, no_svg, strict_quiz=False, strict_svg=False)

            # Unsafe SVG fails even when strict_svg=False.
            unsafe_svg = [self._enriched_chapter(orig[0])]
            unsafe_svg[0]['sentences'][0]['illustration']['svg'] = (
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 160"><script>alert(1)</script></svg>'
            )
            with self.assertRaises(ValueError):
                bt.validate_batch(orig, unsafe_svg, strict_quiz=False, strict_svg=False)

            # Mismatched SVOC spans fail batch validation.
            bad_spans = [self._enriched_chapter(orig[0])]
            bad_spans[0]['sentences'][0]['chunks'][0]['spans'] = [{'text': 'Wrong', 'svoc': 's'}]
            with self.assertRaises(ValueError):
                bt.validate_batch(orig, bad_spans, strict_quiz=False, strict_svg=False)

    def test_validate_illustration_accepts_safe_svg_and_rejects_unsafe(self):
        vc = self.module('validate_content')
        valid_svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 160"><rect x="10" y="10" width="80" height="40" fill="var(--accent)"/><circle cx="150" cy="30" r="12" fill="var(--role-s)"/></svg>'
        vc.validate_visual_context({'motif': '교실 칠판', 'anchor_elements': ['칠판', '책상']}, 'ch.visual_context')
        vc.validate_illustration({'svg': valid_svg, 'alt': '칠판과 책상', 'caption': '교실 장면'}, 's.illustration')
        bad_cases = [
            ('<svg viewBox="0 0 640 160"><script>alert(1)</script></svg>', 'script tag'),
            ('<svg viewBox="0 0 640 160"><rect onclick="alert(1)" width="10" height="10"/></svg>', 'event attr'),
            ('<svg viewBox="0 0 640 160"><foreignObject width="10" height="10"/></svg>', 'foreignObject'),
            ('<svg width="640" height="160"><rect width="10" height="10"/></svg>', 'missing viewBox'),
            ('<svg viewBox="0 0 640 160"><use href="https://evil.example/x.svg#a"/></svg>', 'disallowed tag/href'),
        ]
        for bad_svg, label in bad_cases:
            with self.subTest(label=label):
                with self.assertRaises(ValueError):
                    vc.validate_illustration({'svg': bad_svg, 'alt': 'bad'}, 's.illustration')

    def test_validate_quizzes_rejects_duplicate_prefix_and_bad_sentence_ref(self):
        vc = self.module('validate_content')
        base = {'type': 'choice', 'category': 'comprehension', 'prompt': '2번 문장의 의미는?',
                'choices': ['하나', '둘'], 'answer': 'A', 'ref_sentences': [2]}
        vc.validate_quizzes([base], 'ch.quizzes', sentence_count=3)
        dup_prefix = dict(base, choices=['A. 하나', '둘'])
        with self.assertRaises(ValueError):
            vc.validate_quizzes([dup_prefix], 'ch.quizzes', sentence_count=3)
        bad_prompt_ref = dict(base, prompt='9번 문장의 의미는?')
        with self.assertRaises(ValueError):
            vc.validate_quizzes([bad_prompt_ref], 'ch.quizzes', sentence_count=3)
        bad_ref_field = dict(base, ref_sentences=[4])
        with self.assertRaises(ValueError):
            vc.validate_quizzes([bad_ref_field], 'ch.quizzes', sentence_count=3)
        multi_ref = dict(base, prompt='1번 문장과 2번 문장의 관계는?', ref_sentences=None)
        with self.assertRaises(ValueError):
            vc.validate_quizzes([multi_ref], 'ch.quizzes', sentence_count=3)
        multi_ref_field = dict(base, prompt='의미는?', ref_sentences=[1, 2])
        with self.assertRaises(ValueError):
            vc.validate_quizzes([multi_ref_field], 'ch.quizzes', sentence_count=3)


if __name__ == '__main__':
    unittest.main()
