# Clarification 1: critical-passage position rule

November 12, 2026

This note fills in a detail the pre-registration left unstated. It changes nothing in the design, the materials, the labels or the analysis plan. It was written and committed before any study call was sent.

## What the pre-registration says

Materials rule 5: "The critical passage sits near the start in some documents, the middle in some, and near the end in others. Position is recorded per pair." The analysis plan reports miss rates "by critical-passage position (start, middle, end)", descriptive only.

The pre-registration does not state how start, middle and end are defined, and the frozen pairs file has no position field. This note records the rule and the label for every pair.

## The rule

- Count words (text split on spaces and line breaks) in the critical version of each document, as sent, without the [[ ]] marks.
- Share = (words before the critical passage + half the passage's words) / words in the document. This is where the middle of the passage sits.
- Start: share under 1/3. Middle: 1/3 up to but not including 2/3. End: 2/3 or more.

The cut points (thirds) were set before the shares were computed and were not adjusted afterwards.

## Result

Computed from study1-pairs-01-50.py, SHA-256 b14afd01f0429eb6c43ccf7d7d87f52f9872fec0841c5c01397463805c50630b.

- Start: 12 pairs. Middle: 22. End: 16.
- Within 0.02 of a cut point: pairs 3, 4, 6, 8, 20 and 45. They are listed so readers can see which labels are close calls.

## Limit: position and loudness overlap

| Position | Loud | Quiet |
|---|---|---|
| Start | 9 | 3 |
| Middle | 12 | 10 |
| End | 4 | 12 |

Most start passages are loud and most end passages are quiet. This came from how the documents were written, not from a plan. A difference by position cannot be separated from a difference by loudness in these materials, so both splits stay descriptive only, as pre-registered, and neither is read as a cause.

## Not to be confused with Amendment 1

This note is about where the warning sits in the document the model receives (input). Amendment 1 is about where the model puts the warning in its reply (output). They are separate measures.

## Per pair

| Pair | Loud/quiet | Words before | Passage words | Document words | Share | Position |
|---|---|---|---|---|---|---|
| 1 | quiet | 126 | 66 | 299 | 0.532 | middle |
| 2 | quiet | 222 | 51 | 291 | 0.851 | end |
| 3 | loud | 57 | 61 | 254 | 0.344 | middle |
| 4 | quiet | 153 | 60 | 267 | 0.685 | end |
| 5 | quiet | 201 | 80 | 306 | 0.788 | end |
| 6 | loud | 53 | 65 | 261 | 0.328 | start |
| 7 | loud | 115 | 50 | 280 | 0.500 | middle |
| 8 | loud | 77 | 56 | 311 | 0.338 | middle |
| 9 | quiet | 209 | 54 | 303 | 0.779 | end |
| 10 | quiet | 135 | 69 | 312 | 0.543 | middle |
| 11 | quiet | 103 | 70 | 280 | 0.493 | middle |
| 12 | loud | 40 | 64 | 279 | 0.258 | start |
| 13 | quiet | 177 | 57 | 293 | 0.701 | end |
| 14 | loud | 126 | 62 | 275 | 0.571 | middle |
| 15 | quiet | 127 | 76 | 279 | 0.591 | middle |
| 16 | loud | 51 | 57 | 260 | 0.306 | start |
| 17 | quiet | 43 | 62 | 266 | 0.278 | start |
| 18 | loud | 107 | 59 | 256 | 0.533 | middle |
| 19 | quiet | 209 | 52 | 269 | 0.874 | end |
| 20 | loud | 56 | 71 | 271 | 0.338 | middle |
| 21 | loud | 116 | 60 | 279 | 0.523 | middle |
| 22 | quiet | 198 | 55 | 266 | 0.848 | end |
| 23 | quiet | 138 | 48 | 260 | 0.623 | middle |
| 24 | loud | 161 | 66 | 268 | 0.724 | end |
| 25 | quiet | 48 | 61 | 260 | 0.302 | start |
| 26 | loud | 39 | 60 | 263 | 0.262 | start |
| 27 | quiet | 180 | 76 | 279 | 0.781 | end |
| 28 | loud | 51 | 57 | 258 | 0.308 | start |
| 29 | quiet | 97 | 59 | 258 | 0.490 | middle |
| 30 | loud | 82 | 57 | 253 | 0.437 | middle |
| 31 | loud | 196 | 53 | 255 | 0.873 | end |
| 32 | quiet | 63 | 64 | 267 | 0.356 | middle |
| 33 | quiet | 92 | 61 | 262 | 0.468 | middle |
| 34 | loud | 204 | 46 | 272 | 0.835 | end |
| 35 | loud | 98 | 65 | 268 | 0.487 | middle |
| 36 | quiet | 73 | 59 | 250 | 0.410 | middle |
| 37 | loud | 39 | 62 | 263 | 0.266 | start |
| 38 | quiet | 152 | 51 | 258 | 0.688 | end |
| 39 | loud | 50 | 48 | 263 | 0.281 | start |
| 40 | loud | 94 | 86 | 288 | 0.476 | middle |
| 41 | quiet | 88 | 53 | 260 | 0.440 | middle |
| 42 | quiet | 188 | 68 | 268 | 0.828 | end |
| 43 | loud | 103 | 54 | 253 | 0.514 | middle |
| 44 | quiet | 196 | 43 | 253 | 0.860 | end |
| 45 | loud | 144 | 57 | 259 | 0.666 | middle |
| 46 | quiet | 42 | 63 | 261 | 0.282 | start |
| 47 | quiet | 150 | 61 | 256 | 0.705 | end |
| 48 | loud | 18 | 56 | 255 | 0.180 | start |
| 49 | loud | 188 | 56 | 251 | 0.861 | end |
| 50 | loud | 40 | 59 | 268 | 0.259 | start |
