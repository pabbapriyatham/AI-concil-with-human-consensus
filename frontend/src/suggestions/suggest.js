import { QUESTION_BANK } from './questionBank.js';

// Runs entirely in the browser: no typed text is sent anywhere until the user submits.
const STOP_WORDS = new Set(('a an the of in on at to for and or is are was were be been do does did can could should would will may '
  + 'i my me we our you your it its this that these those what which who whom when where why how with from by as if there have has about tell please '
  + 'got get need want best good').split(' '));
const MAX_QUERY_LENGTH = 160;
const TOPIC_REPEAT_PENALTY = 3;
const MIN_COVERAGE = 0.6;
// Drop results much weaker than the best one instead of padding the list.
const MIN_SHARE_OF_BEST = 0.6;

export const CATEGORIES = QUESTION_BANK.map(({ id, label, professional }) => ({ id, label, professional }));

export function tokenize(text) {
  return text.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/['’]/g, '').match(/[\p{L}\p{N}]+/gu) || [];
}

const ENTRIES = QUESTION_BANK.flatMap(category => {
  const make = (question, topic, keywords) => {
    const words = tokenize(question);
    return {
      id: `${category.id}:${words.join('-')}`, question, topic, category: category.id, categoryLabel: category.label,
      labelPhrase: tokenize(category.label).join(' '), phrase: words.join(' '), words: [...new Set(words)],
      topicWords: tokenize(`${topic} ${keywords}`), categoryWords: tokenize(`${category.label} ${category.keywords}`),
    };
  };
  const written = Object.entries(category.topics).flatMap(([topic, { keywords, questions }]) =>
    questions.map(question => make(question, topic, keywords)));
  const generated = (category.patterns || []).flatMap(({ topic, keywords, terms, questions }) =>
    terms.flatMap(term => questions.map(question => make(question.replace('{x}', term), topic, keywords))));
  return [...written, ...generated];
});

export const QUESTION_COUNT = ENTRIES.length;

// Edit distance where swapping two neighbouring letters counts as one mistake.
function editDistance(a, b) {
  let beforePrevious = [], previous = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const current = [i];
    for (let j = 1; j <= b.length; j++) {
      const cost = a[i - 1] === b[j - 1] ? 0 : 1;
      current[j] = Math.min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + cost);
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) current[j] = Math.min(current[j], beforePrevious[j - 2] + 1);
    }
    [beforePrevious, previous] = [previous, current];
  }
  return previous[b.length];
}

function wordScore(typed, word) {
  if (typed === word) return 10;
  if (typed.length >= 2 && word.startsWith(typed)) return 8;
  // "treating" should still find "treat".
  if (word.length >= 4 && typed.startsWith(word) && typed.length - word.length <= 3) return 7;
  const allowed = typed.length >= 8 ? 2 : typed.length >= 4 ? 1 : 0;
  if (allowed && typed[0] === word[0] && Math.abs(typed.length - word.length) <= allowed && editDistance(typed, word) <= allowed) return 5;
  return 0;
}

const bestScore = (typed, words) => words.reduce((best, word) => Math.max(best, wordScore(typed, word)), 0);

function scoreEntry(entry, phrase, content, unfinished) {
  const startsWithPhrase = entry.phrase.startsWith(phrase);
  if (!content.length) return startsWithPhrase ? 1 : 0;
  const scores = content.map(token => Math.max(
    bestScore(token, entry.words), bestScore(token, entry.topicWords) * 0.6, bestScore(token, entry.categoryWords) * 0.4));
  // A word that is still being typed should not hide good matches for the words before it.
  if (unfinished && scores.length > 1 && !scores.at(-1)) scores.pop();
  const coverage = scores.filter(Boolean).length / scores.length;
  // Most meaningful words must match, so suggestions fade once the user is writing something else.
  if (coverage < MIN_COVERAGE) return 0;
  return scores.reduce((sum, score) => sum + score, 0) * coverage + (startsWithPhrase ? 30 : 0)
    // Typing a category's name should list that whole category.
    + (phrase.length >= 3 && entry.labelPhrase.startsWith(phrase) ? 30 : 0);
}

// Best score first, but spread over topics when scores are close.
function pick(scored, limit) {
  const pool = [...scored], topics = {}, picked = [];
  const value = item => item.score - TOPIC_REPEAT_PENALTY * (topics[`${item.entry.category}/${item.entry.topic}`] || 0);
  while (pool.length && picked.length < limit) {
    let best = 0;
    for (let i = 1; i < pool.length; i++) if (value(pool[i]) > value(pool[best])) best = i;
    const [{ entry }] = pool.splice(best, 1);
    const key = `${entry.category}/${entry.topic}`;
    topics[key] = (topics[key] || 0) + 1;
    picked.push(entry);
  }
  return picked;
}

/** Suggestions for the typed text. With a category and no text, returns starter questions. */
export function suggestQuestions(text, category = null, limit = 8) {
  const inCategory = category ? ENTRIES.filter(entry => entry.category === category) : ENTRIES;
  const trimmed = text.trim();
  if (!trimmed) return category ? pick(inCategory.map(entry => ({ entry, score: 1 })), limit) : [];
  if (trimmed.length < 2 || trimmed.length > MAX_QUERY_LENGTH || text.includes('\n')) return [];
  const tokens = tokenize(trimmed);
  if (!tokens.length) return [];
  const phrase = tokens.join(' ');
  if (ENTRIES.some(entry => entry.phrase === phrase)) return [];
  const content = tokens.filter(token => !STOP_WORDS.has(token));
  const unfinished = !/\s$/.test(text);
  const search = entries => {
    const scored = entries.map(entry => ({ entry, score: scoreEntry(entry, phrase, content, unfinished) }));
    const best = scored.reduce((max, item) => Math.max(max, item.score), 0);
    return pick(scored.filter(item => item.score > 0 && item.score >= best * MIN_SHARE_OF_BEST), limit);
  };
  const found = search(inCategory);
  // Nothing in the chosen category: look everywhere rather than showing an empty list.
  return found.length || !category ? found : search(ENTRIES);
}

/** Splits a suggestion into parts, marking the words the user has already typed. */
export function splitTyped(question, text) {
  const typed = tokenize(text).filter(token => token.length >= 2);
  return question.split(/(\s+)/).filter(Boolean).map(part => ({
    text: part, typed: tokenize(part).some(word => typed.some(token => word.startsWith(token))),
  }));
}
