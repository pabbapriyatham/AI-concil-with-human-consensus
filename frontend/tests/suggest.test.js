import test from 'node:test';
import assert from 'node:assert/strict';
import { QUESTION_BANK } from '../src/suggestions/questionBank.js';
import { CATEGORIES, QUESTION_COUNT, splitTyped, suggestQuestions } from '../src/suggestions/suggest.js';

const ask = (text, category) => suggestQuestions(text, category);

test('a specific word finds questions about it first', () => {
  for (const [text, category, word] of [['asthma', 'medical', 'asthma'], ['phish', 'cyber', 'phishing'], ['rental dep', 'legal', 'deposit']]) {
    const [first] = ask(text);
    assert.equal(first.category, category, text);
    assert.ok(first.question.toLowerCase().includes(word), text);
  }
});

test('typing a category name offers questions from several of its topics', () => {
  for (const [text, category] of [['doctor', 'medical'], ['cyber security', 'cyber']]) {
    const found = ask(text);
    assert.equal(found.length, 8);
    assert.ok(found.every(item => item.category === category), text);
    assert.ok(new Set(found.map(item => item.topic)).size >= 4);
  }
});

test('spelling mistakes still match', () => {
  assert.ok(ask('diabtes').some(item => /diabetes/.test(item.question)));
  assert.ok(ask('ransomwear atack').some(item => /ransomware/.test(item.question)));
});

test('full sentences match on their meaningful words', () => {
  assert.match(ask('how do i treat asthma')[0].question, /asthma/);
});

test('weak matches are not used to pad the list, and an unfinished word does not hide results', () => {
  assert.ok(ask('how do i treat asthma').every(item => /asthma/.test(item.question)));
  assert.match(ask('asthma zz')[0].question, /asthma/);
  assert.equal(ask('i got hacked')[0].topic, 'Incident response');
});

test('an unfinished sentence opening is completed', () => {
  const found = ask('what is the');
  assert.ok(found.length > 0);
  assert.ok(found.every(item => item.question.startsWith('What is the')));
});

test('category limits results, but falls back when it has no match', () => {
  assert.ok(ask('risk', 'cyber').every(item => item.category === 'cyber'));
  assert.equal(ask('eiffel', 'cyber')[0].category, 'facts');
});

test('every category has starter questions; no category and no text stays quiet', () => {
  for (const { id } of CATEGORIES) assert.ok(ask('', id).length >= 4, id);
  assert.deepEqual(ask(''), []);
});

test('suggestions stay out of the way of unrelated, long, multi-line or complete text', () => {
  for (const text of ['zzzzqqq', 'capital of france', '???', 'x', 'asthma\n', 'asthma '.repeat(40), 'What side effects can aspirin cause?']) assert.deepEqual(ask(text), [], text);
});

test('the bank has unique, well-formed questions', () => {
  const all = QUESTION_BANK.flatMap(c => [...Object.values(c.topics).flatMap(t => t.questions),
    ...(c.patterns || []).flatMap(p => p.terms.flatMap(t => p.questions.map(q => q.replace('{x}', t))))]);
  assert.equal(all.length, QUESTION_COUNT);
  assert.equal(new Set(all).size, all.length);
  for (const question of all) assert.match(question, /^[A-Z][^{}]*\?$/);
});

test('splitting keeps the question text intact', () => {
  const question = 'What side effects can aspirin cause?';
  const parts = splitTyped(question, 'aspi');
  assert.equal(parts.map(part => part.text).join(''), question);
  assert.deepEqual(parts.filter(part => part.typed).map(part => part.text), ['aspirin']);
});
