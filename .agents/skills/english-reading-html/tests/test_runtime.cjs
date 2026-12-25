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
assert.match(firstLesson, /data-show-svoc="false"/);
assert.match(firstLesson, /data-raw-mode="false"/);
assert.doesNotMatch(firstLesson, /뜻 보기/);
assert.match(source, /id="svocToggle"/);
// Test word-level SVOC spans rendering
const svocLesson = JSON.parse(JSON.stringify(lesson));
svocLesson.chapters[0].sentences[0].chunks[0].spans = [{text: 'We', svoc: 's'}, {text: 'learn', svoc: 'v'}];
const svocCtx = vm.createContext({document: {getElementById: () => ({textContent: JSON.stringify(svocLesson)})}});
vm.runInContext(runtime.slice(0, runtime.indexOf('// Runtime UI controller')), svocCtx);
const svocMarkup = vm.runInContext('lesson(pages[2])', svocCtx);
assert.match(svocMarkup, /class="svoc-span" data-svoc="s">We</);
assert.match(svocMarkup, /class="svoc-span" data-svoc="v">learn</);
assert.doesNotMatch(svocMarkup, /scene-figure/);
// Test scene illustration rendering
const illLesson = JSON.parse(JSON.stringify(lesson));
illLesson.chapters[0].visual_context = {motif: '함께 공부하는 책상', anchor_elements: ['책상', '책']};
illLesson.chapters[0].sentences[0].illustration = {
  svg: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 160"><rect x="20" y="20" width="600" height="120" rx="16" fill="var(--pill)"/></svg>',
  alt: '책상 위에서 함께 배우는 장면',
  caption: '함께 배우기 시작해요.'
};
const illCtx = vm.createContext({document: {getElementById: () => ({textContent: JSON.stringify(illLesson)})}});
vm.runInContext(runtime.slice(0, runtime.indexOf('// Runtime UI controller')), illCtx);
const illMarkup = vm.runInContext('lesson(pages[2])', illCtx);
assert.match(illMarkup, /class="scene-figure"/);
assert.match(illMarkup, /role="img" aria-label="책상 위에서 함께 배우는 장면"/);
assert.match(illMarkup, /<svg xmlns="http:\/\/www\.w3\.org\/2000\/svg" viewBox="0 0 640 160">/);
assert.match(illMarkup, /class="scene-caption">함께 배우기 시작해요\.</);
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

// Check wrapup diagram (contrast & legacy flow) + choice/short-answer quizzes
const enriched = JSON.parse(JSON.stringify(lesson));
enriched.chapters[0].wrapup = {
  layout: 'contrast',
  takeaway: '함께 공부하는 방식의 두 측면이에요.',
  nodes: [
    {range: '1번', label: 'A', title: '함께', text: '서로 도우며 배워요.'},
    {range: '2번', label: 'B', title: '혼자', text: '스스로 복습해요.'}
  ],
  conclusion: '둘을 함께 쓰면 효과가 커요.',
  concepts: [{title: 'together', body: '함께라는 뜻이에요.'}]
};
enriched.chapters[0].quizzes = [
  {type: 'choice', category: 'comprehension', title: 'Q1', prompt: '핵심은?', choices: ['A. 함께', 'B) 혼자', 'C: 포기', 'A cat sat'], answer: 'A', diagnostics: ['정답', 'X', 'X', 'X']},
  {type: 'short', category: 'language', title: 'Q2', prompt: 'We learn ____.', answers: ['together', '함께'], hint: 't로 시작', explanation: 'together가 맞아요.'}
];
const ctx2 = vm.createContext({document: {getElementById: () => ({textContent: JSON.stringify(enriched)})}});
vm.runInContext(runtime.slice(0, runtime.indexOf('// Runtime UI controller')), ctx2);
assert.equal(vm.runInContext('pages.length', ctx2), 8); // cover, chapter, 2 lessons, wrapup, 2 quizzes, recap
assert.equal(vm.runInContext('pages[4].type', ctx2), 'wrapup');
assert.equal(vm.runInContext('pages[5].type', ctx2), 'quiz');
assert.equal(vm.runInContext('pages[6].type', ctx2), 'quiz');
const wrapupHtml = vm.runInContext('wrapupView(pages[4])', ctx2);
assert.match(wrapupHtml, /data-layout="contrast"/);
assert.match(wrapupHtml, /diagram-vs/);
assert.doesNotMatch(wrapupHtml, /wrapupNextBtn/);
const mcqHtml = vm.runInContext('quizView(pages[5])', ctx2);
assert.match(mcqHtml, /내용 이해/);
assert.match(mcqHtml, /quizPassageToggle/);
assert.match(mcqHtml, /id="quizPassageToggle" aria-expanded="false"[^>]*>지문 보기<\/button>/);
assert.match(mcqHtml, /id="quizPassageBox" hidden/);
assert.doesNotMatch(mcqHtml, /class="quiz-ref-card"/);
assert.match(mcqHtml, /<span class="quiz-choice-key">A<\/span><span class="quiz-choice-body"><span>함께<\/span>/);
assert.match(mcqHtml, /<span class="quiz-choice-key">B<\/span><span class="quiz-choice-body"><span>혼자<\/span>/);
assert.match(mcqHtml, /<span class="quiz-choice-key">C<\/span><span class="quiz-choice-body"><span>포기<\/span>/);
assert.match(mcqHtml, /<span class="quiz-choice-key">D<\/span><span class="quiz-choice-body"><span>A cat sat<\/span>/);
// Test single-sentence reference card below prompt & no card for multi-sentence
const refLesson = JSON.parse(JSON.stringify(enriched));
refLesson.chapters[0].quizzes[0] = {
  type: 'choice', category: 'comprehension', title: 'Q1', prompt: '1문장의 (We learn)의 의미는?',
  choices: ['우리는 배운다', '우리는 잔다'], answer: 'A'
};
const refCtx = vm.createContext({document: {getElementById: () => ({textContent: JSON.stringify(refLesson)})}});
vm.runInContext(runtime.slice(0, runtime.indexOf('// Runtime UI controller')), refCtx);
const refHtml = vm.runInContext('quizView(pages[5])', refCtx);
assert.match(refHtml, /<div class="quiz-ref-card"><span class="quiz-ref-num">01<\/span>/);
assert.match(refHtml, /<mark class="quiz-ref-mark">We learn<\/mark>/);
assert.ok(refHtml.indexOf('quiz-prompt') < refHtml.indexOf('quiz-ref-card'));
assert.ok(refHtml.indexOf('quiz-ref-card') < refHtml.indexOf('quiz-choices'));
const multiLesson = JSON.parse(JSON.stringify(enriched));
multiLesson.chapters[0].quizzes[0] = {
  type: 'choice', category: 'comprehension', title: 'Q1', prompt: '다음 중 다른 것은?',
  choices: ['1문장의 We', '2문장의 word0'], answer: 'A'
};
const multiCtx = vm.createContext({document: {getElementById: () => ({textContent: JSON.stringify(multiLesson)})}});
vm.runInContext(runtime.slice(0, runtime.indexOf('// Runtime UI controller')), multiCtx);
const multiHtml = vm.runInContext('quizView(pages[5])', multiCtx);
assert.doesNotMatch(multiHtml, /class="quiz-ref-card"/);
const shortHtml = vm.runInContext('quizView(pages[6])', ctx2);
assert.match(shortHtml, /해석·문법·어휘/);
assert.match(shortHtml, /quiz-blank/);
assert.match(shortHtml, /shortInput/);
assert.equal(vm.runInContext('isShortCorrect("  TOGETHER. ", ["together"])', ctx2), true);
assert.equal(vm.runInContext('isShortCorrect("alone", ["together"])', ctx2), false);
const recapStatsHtml = vm.runInContext('recap({doneSentences: 2, correctQuizzes: 1, answeredQuizzes: 2, wrongItems: [{pageIdx: 6, chapterLabel: "Unit 9", title: "Q2"}]})', ctx2);
assert.match(recapStatsHtml, /퀴즈 점수/);
assert.match(recapStatsHtml, /틀린 문제 다시 보기/);
assert.match(recapStatsHtml, /data-goto="6"/);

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
