---
trdd-id: F6G3AALD
title: Judge Chinese and Japanese statements by characters, not by words
column: complete
status: archived
created: 2026-12-24T14:50:26+0100
updated: 2026-12-25T01:07:06+0100
current-owner: main-agent@expert-forger
created-by: main-agent@expert-forger
task-type: bugfix
min-approval-requirement: none
assignee: main-agent@expert-forger
mandate: true
mandated-by: none
approved: true
approval-judge: main-agent@expert-forger
approval-datetime: 2026-12-24T14:50:26+0100
implementation-commits: [d805a6f, 5ccf215, d921018, f2edb23]
---

# Judge Chinese and Japanese statements by characters, not by words

# Judge Chinese and Japanese statements by characters, not by words

## Problem
Severity high for such sources. Found while closing TRDD-SWBWXF5C. File names are relative to `scripts/forgekit/`.

Since SWBWXF5C such text arrives in chunks of the right size. The next step still judges it with rules made for text with spaces. Measured on 2026-12-24 with `judge_atom` and `doubts` on a Chinese paragraph:

- A whole sentence of 9 characters as quote is refused as "quote too short to be evidence".
- A quote of 14 or 20 characters from the middle of a sentence is refused as "quote is not in the cited chunk", although it stands there. From 21 characters on it is accepted.
- A complete statement of 12 characters is refused as "text too short to stand alone".
- Three of the four accepted statements were marked "shares few words with its quote", also a correct one. The fourth, a word-for-word copy, was the only one without a mark.
- The signs for "not", for strong words and for hedged words know English only. A statement that says the opposite of its source gets no other mark than a correct one.
- `agents/forge-digester.md` asks for a quote of 4 to 25 words, which a worker cannot count in such text.

## Design
Count and compare runs of Chinese and Japanese characters by character: a floor for quotes and statements in characters that fits them, a quote found anywhere in a run, overlap by pairs of characters. A small list of words for "not", "must", "only", "may" in Chinese and Japanese, or a plain note that these signs are missing for the language, so that a second reader sees every such statement. Say in the worker files how long a quote in such text is. TRDD-CLAOH9Z3 (copy limit) needs the same way to split text: do both with one function. Thai and other scripts without spaces: at least the quote rule.

## Acceptance
- [x] Each measured case above gives the right result
- [x] A regression test fails without the fix and passes with it
- [x] One real document in Chinese goes through digestion with workers, and the refused and marked statements are counted
- [x] README, skills and agent files say what the code now does

## Approval log

- 2026-12-24T14:50:26+0100 — MANDATE issued by main-agent@expert-forger (min-approval-requirement: none). Pre-approved: issuer authority >= required approver. No approval request was sent.
- 2026-12-24T21:55:59+0100 — column → dev by main-agent@expert-forger.
- 2026-12-24T22:24:50+0100 — column → ai_review by main-agent@expert-forger.
- 2026-12-25T01:07:06+0100 — COMPLETE by main-agent@expert-forger. No open finding on its code after the reviews of 2026-12-25.

## Result

d805a6f: quotes from 6 characters and statements from 8 are accepted, a quote may stand anywhere in a run. On 120 real documents, 472 random exact pieces: 183 were accepted before, 332 now; what is still refused, by the 15 looked at, cuts a Latin word or holds fewer than six such characters. No script knows signs of a changed meaning in these languages, so every such statement goes to a second reader.
5ccf215, after the review and a trial: numbers in Chinese characters are evidence, the second reader hears again of numbers that do not stand beside the quote, and reasons are counted in words by the same rule. The sample above came from 118 documents, not 120, and one refused piece cut a number. The words 'the same results as before' in the message of d805a6f hold for norm, content_words and runs only.
Trial with a real Chinese document of 3114 tokens and one Haiku worker: 88 statements, 81 accepted by the rules before, 86 now. The two refused ones take class numbers from another section, which is right. All 86 are marked for a second reader. No second reader has run, so whether the English statements say what the Chinese text says is not known.
d921018, after the review: the units of numbers in Chinese characters are compared, from seconds to years. A number with no unit word behind it passes with any unit, as in all languages.
f2edb23, after the review: units behind digits (2个月) are compared too. Found on the way: a digit right behind a Chinese character was not seen at all, so '5 days' was refused although the source says 保留5天. The 88 statements of the Chinese trial and the 260 of the SQLite run were judged again: the same two are refused as before.
