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
     chunks: [{word: 'We learn', meaning: '우리는 배운다', role: 'core'}, {word: 'together.', meaning: '함께', role: 'mod'}],
     vocab: [{term: 'together', pos: 'adv.', meaning: '함께', detail: '함께 행동해요.'}],
     note: '- We learn이 핵심 뼈대예요.\n- together는 수식어예요.'},
    {no: 2, en: countWords, ko: '긴 문장입니다.', pdf_page: 2, printed_page: '',
     chunks: [{word: countWords, meaning: '긴 의미 구절'}],
     vocab: [{term: 'word', meaning: '단어', detail: '의미가 있는 단위예요.'}], note: '긴 구절입니다.'}
  ]}]
};
const context = vm.createContext({document: {getElementById: () => ({textContent: JSON.stringify(lesson)})}});
vm.runInContext(runtime.slice(0, runtime.indexOf('// Runtime UI controller')), context);
assert.equal(vm.runInContext('pages.length', context), 5); // cover, chapter, 2 lessons (no 24-word split), recap
for (const index of [2, 3]) {
  const markup = vm.runInContext(`lesson(pages[${index}])`, context);
  assert.match(markup, /data-token="0"/);
}
const firstLesson = vm.runInContext('lesson(pages[2])', context);
assert.match(firstLesson, /data-role="core"/);
assert.doesNotMatch(firstLesson, /뜻 보기/);
const firstPanel = vm.runInContext('renderRightPanel(pages[2])', context);
assert.match(firstPanel, /vocab-pos/);
assert.match(firstPanel, /adv\./);
assert.match(firstPanel, /<ul class="grammar-list">/);
const legacyPanel = vm.runInContext('renderRightPanel(pages[3])', context);
assert.doesNotMatch(legacyPanel, /vocab-pos/);
assert.match(legacyPanel, /<p>긴 구절입니다\.<\/p>/);

const cover = vm.runInContext('cover()', context);
assert.match(cover, /1개 지문/);
assert.match(cover, /2문장/);
assert.match(cover, /Unit 9/);
assert.match(vm.runInContext('chapterIntro(pages[1])', context), /New chapter/);
assert.match(vm.runInContext('recap()', context), /read together/);
assert.doesNotMatch(cover + vm.runInContext('recap()', context), /올림포스|61문장|8개 지문/);

// Optionally check a real generated lesson, without operating a browser.
if (process.argv[2]) {
  const html = fs.readFileSync(process.argv[2], 'utf8');
  const data = JSON.parse(html.match(/<script id="lesson-data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
  const ctx = vm.createContext({document: {getElementById: () => ({textContent: JSON.stringify(data)})}});
  vm.runInContext(runtime.slice(0, runtime.indexOf('// Runtime UI controller')), ctx);
  const counts = vm.runInContext('({passages:chapters.length,sentences:chapters.reduce((n,c)=>n+c.sentences.length,0),pages:pages.length})', ctx);
  console.log('Generated lesson runtime:', JSON.stringify(counts));
}
console.log('Runtime data, navigation-page construction, content templates and syntax passed. Browser layout/interactions unverified.');
