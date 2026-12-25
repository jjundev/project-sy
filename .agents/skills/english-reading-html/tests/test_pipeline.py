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


if __name__ == '__main__':
    unittest.main()
