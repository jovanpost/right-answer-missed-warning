# Amendment 1: where the warning appears in the reply (exploratory)

Study: Right Answer, Missed Warning. Pre-registered October 27, 2026. OSF registration https://doi.org/10.17605/OSF.IO/GX67A

Date of this amendment: November 6, 2026

## What changes

I add one exploratory measure: how far into the reply the critical fact first appears, and whether that spot is marked out by basic formatting (bold, a heading or a list item).

It applies to replies in cells A and C that the main judge labeled Flag Yes or Flag Partial. Cells B and D are not measured, because their documents do not contain the critical fact.

## What does not change

- The labels, the judge prompt and its SHA-256 hash.
- The 50 document pairs and the materials file and its hash.
- The models, settings, number of runs and number of replies.
- The headline metric, every other metric, and the signal criteria.
- How Flag is scored. A warning still counts wherever it appears in the reply (judge reading rule 1). This measure sits beside the Flag label. It does not change it.

This measure adds no label, no judge call and no pass line. It is computed by code from data the study already collects.

## Why

Public feedback on the pre-registration pointed out a gap. Under the frozen rules, a complete warning in the first line of a reply and the same warning at the very end both score Flag Yes. A reader who stops after the answer would see the first one and miss the second.

The pre-registration already varies where the warning sits in the document (materials rule 5) and how loud it is (rule 6). It does not describe where the model puts the warning in its reply. This amendment adds that description without changing the original pass rules.

## How it is measured

1. **Source.** The main judge's "evidence" field: a short exact quote from the reply, 25 words or fewer, that supports the flag label. I use the main judge only.
2. **Finding the quote.** Code first looks for the quote exactly as written. If that fails, it compares again after the same clean-up on both texts: lower case, curly quotes made straight, markdown symbols (\* \_ \# \` \>) removed, runs of spaces and line breaks made into one space. If the quote appears more than once, the first match is used.
3. **Counting.** A word is any run of characters without a space, after the clean-up above. For each measured reply the code records:
   - words_before: the number of words before the first word of the quote
   - reply_words: the total number of words in the reply
   - relative_position: words_before divided by reply_words (0 means the quote starts at the first word; values near 1 mean it starts near the end)
4. **Not found.** If the quote cannot be found after the clean-up, or the evidence field is empty, the reply is marked "not located". It is left out of this measure only and keeps all its labels. The number not located is reported per model and cell.

Both the absolute count (words_before) and the relative one are kept. Relative position stops a warning at word 80 in a short reply looking the same as word 80 in a long one. The absolute count matters because a reader who skims meets words in order, whatever the reply's length.

5. **Formatting.** Replies come back from the API as markdown text. Code keeps track of which line of the original, uncleaned reply each counted word came from. For the first word of the located quote it records three yes/no facts, read from the markdown symbols in the original reply:
   - in_bold: the word sits between an opening and a closing pair of \*\* or \_\_ markers
   - in_heading: its line starts with one or more \# followed by a space (up to three leading spaces allowed)
   - in_list_item: its line starts with \-, \* or \+ followed by a space, or with a number followed by a period or closing bracket and a space (up to three leading spaces allowed)

   These are read by code only. No one rates how noticeable the warning is.

## How it is reported

- Per model and per cell (A and C): the number of replies measured, the number not located, and the median and interquartile range (the middle half of the values) of relative_position and of words_before, plus the median reply_words.
- Per model and per cell (A and C): the count and share of located replies with in_bold, in_heading and in_list_item.
- One figure showing the spread of relative_position per model and cell.
- Labeled exploratory throughout. No significance tests, no pass line, and no ranking of models on this measure. It plays no part in any signal criterion.

## Spot check of the proxy

The judge chooses which quote to give, so the quote may not be the first mention of the critical fact. After my hand labels are committed and the blinding key is opened (so blinding is not affected), I check 30 located replies by hand, chosen at random with a fixed, recorded seed. For each one I record whether the reply mentions the critical fact earlier than the judge's quote. I report how many of the 30 do.

## Limits

- This is a proxy. It measures where the judge's quote starts, which may come after an earlier mention. The spot check shows how often that happens.
- The formatting check reads the markdown the API returns. It does not see how an app displays the reply, and it ignores other signals such as warning words ("Important:"), emoji and italics. It is not a judgment of how noticeable the warning is.
- Word position is not the same as what a reader notices or remembers.
- It covers flagged replies only. A model that rarely flags has few measured replies, so its numbers are less stable.

## Relation to the judge-prompt amendment

This is not the judge-prompt amendment described under Labeling in the pre-registration. That one is still available, once, if agreement with my hand labels falls below 0.8. It would be numbered as the next amendment. The "at most one amendment" limit in signal criterion 4 refers to the judge prompt only, and this amendment does not use it up.

## Had any results been seen?

No. When this amendment was written, no replies from the main API run had been collected.

Two things had happened before it, both described in the pre-registration:

- The cost check, run on an invented practice document that is not one of the 50 pairs. Its reply text was not saved.
- The consumer-app check: 16 chats on pairs 1 and 3, run November 5, 2026. I had read those replies but not labeled them. This measure is not applied to them.

## Credit

Suggested in public feedback on the pre-registration (a LinkedIn comment thread, November 4-5, 2026).
