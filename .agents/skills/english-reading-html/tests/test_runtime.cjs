// Execute actual template page construction and HTML-producing functions in Node.
// This checks runtime/data compatibility; it is not a browser or visual-layout test.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const skill = path.resolve(__dirname, '..');
const source = fs.readFileSync(path.join(skill, 'assets/template.html'), 'utf8');
const scripts = [...source.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g)];
const runtime = scripts[scripts.length - 1][1];
new vm.Script(runtime); // Parse the complete shipped runtime, including event handlers.

const countWords = Array.from({length: 60}, (_, i) => `word${i}`).join(' ');
const lesson = {
  meta: {title: 'New lesson', course: 'New course', scope: 'Unit 9', source_title: 'New source', recap_expression: 'read together'},
  chapters: [{id: 'new', label: 'Unit 9', title: 'New chapter', summary: 'A new summary.', source: '', sentences: [
    {no: 1, en: 'We learn together.', ko: '우리는 함께 배운다.', pdf_page: 1, printed_page: '',
     chunks: [{word: 'We', meaning: '우리는'}, {word: 'learn together.', meaning: '함께 배운다'}],
     vocab: [{term: 'together', meaning: '함께', detail: '함께 행동해요.'}], note: 'We가 주어예요.'},
    {no: 2, en: countWords, ko: '긴 문장입니다.', pdf_page: 2, printed_page: '',
     chunks: [{word: countWords, meaning: '긴 의미 구절'}],
     vocab: [{term: 'word', meaning: '단어', detail: '의미가 있는 단위예요.'}], note: '긴 구절입니다.'}
  ]}]
};
const context = vm.createContext({document: {getElementById: () => ({textContent: JSON.stringify(lesson)})}});
vm.runInContext(runtime.slice(0, runtime.indexOf('function fitCanvas')), context);
for (const name of ['escape', 'sourceLabel', 'compact']) {
  const line = runtime.split('\n').find(s => s.startsWith(`const ${name}=`));
  vm.runInContext(line, context);
}
for (const name of ['cover', 'chapterIntro', 'lesson', 'recap']) {
  const start = runtime.indexOf(`function ${name}(`);
  const end = runtime.indexOf('\nfunction ', start + 1);
  vm.runInContext(runtime.slice(start, end), context);
}
assert.equal(vm.runInContext('pages.length', context), 5); // cover, chapter, 2 lessons, recap
for (const index of [2, 3]) {
  const markup = vm.runInContext(`lesson(pages[${index}])`, context);
  assert.match(markup, /data-token="0"/); // Long sentence with 1 chunk must not create empty pages.
  assert.match(markup, /PDF p\.[12]/);
}
const cover = vm.runInContext('cover()', context);
assert.match(cover, /1개 지문/);
assert.match(cover, /2문장/);
assert.match(cover, /Unit 9/);
assert.match(vm.runInContext('chapterIntro(pages[1])', context), /New source/);
assert.match(vm.runInContext('recap()', context), /read together/);
assert.doesNotMatch(cover + vm.runInContext('recap()', context), /올림포스|61문장|8개 지문/);

// Optionally check a real generated lesson, without operating a browser.
if (process.argv[2]) {
  const html = fs.readFileSync(process.argv[2], 'utf8');
  const data = JSON.parse(html.match(/<script id="lesson-data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
  const ctx = vm.createContext({document: {getElementById: () => ({textContent: JSON.stringify(data)})}});
  vm.runInContext(runtime.slice(0, runtime.indexOf('function fitCanvas')), ctx);
  const counts = vm.runInContext('({passages:chapters.length,sentences:chapters.reduce((n,c)=>n+c.sentences.length,0),pages:pages.length})', ctx);
  console.log('Generated lesson runtime:', JSON.stringify(counts));
}
console.log('Runtime data, navigation-page construction, content templates and syntax passed. Browser layout/interactions unverified.');
