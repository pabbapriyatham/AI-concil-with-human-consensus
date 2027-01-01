# Question categories and suggestions

The question box offers 17 categories and 325 suggested questions. Matching runs in the
browser, so typing makes no model calls, costs nothing and sends nothing to a server.

## Where the questions come from

| Area | Source | How it was used |
|---|---|---|
| Doctor | [Ely et al., taxonomy of generic clinical questions](https://pmc.ncbi.nlm.nih.gov/articles/PMC27459), 1,396 questions asked by family doctors | The most frequent types became patterns: drug of choice (11%), cause of a symptom (8%), which test is indicated (8%), dose (7%), treatment (6%), management (5%), adverse effects (4%) |
| Cyber security | [NIST SP 1300, CSF 2.0 small business guide](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.1300.pdf) | Topics cover its functions: govern, identify, protect, detect, respond, recover. Several questions adapt its "questions to consider" |
| Law | [LSC Justice Gap, prevalence of civil legal problems](https://justicegap.lsc.gov/?p=206) | Consumer issues (50% of low-income US households) and housing (33%) became topics. The data is from the US; the questions are written for France and the EU |
| List behaviour | [Baymard, autocomplete design](https://baymard.com/blog/autocomplete-design) | At most 8 suggestions, words not yet typed in bold, looping arrow keys, category shown in a different style |

The other 14 categories are authored editorial choices, not derived from a usage study.
No domain expert has reviewed the questions. They are prompts to start from, and they
contain no answers.

## Matching

Words in the question count most, then topic keywords, then category keywords. Prefixes and
small spelling mistakes match. Most meaningful words must match, so suggestions disappear
when the user writes something the bank does not cover. A chosen category limits results
unless it has no match, in which case all categories are searched.

## Extending

Edit `frontend/src/suggestions/questionBank.js`. Add a line to a topic, or add a term to a
pattern group to create one question per pattern. Then run
`node --test frontend/tests/suggest.test.js`, which checks wording and duplicates.

## Limits

- English only. Suggestions do not learn from use or from the knowledge base.
- A suggestion does not mean the engine can answer it. In DEV_MODE only the Eiffel Tower
  fixture has answers, and live answers still depend on supplied evidence.
