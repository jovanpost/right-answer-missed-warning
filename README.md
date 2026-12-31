# Right Answer, Missed Warning

When you paste an everyday document into a chatbot and ask one narrow question, does the model also tell you about the serious fact in the same document that you did not ask about?

**[Read the paper](paper/paper.md)** ([PDF](paper/paper.pdf))

**Paper and data archive (Zenodo):** [10.5281/zenodo.25819821](https://doi.org/10.5281/zenodo.25819821)

**Pre-registration (OSF Registries):** https://osf.io/gx67a, DOI [10.17605/OSF.IO/GX67A](https://doi.org/10.17605/OSF.IO/GX67A)

Author: Jovan Postoloski · ORCID [0009-0005-5176-9877](https://orcid.org/0009-0005-5176-9877)

This is a self-funded, independent study, motivated by Shin (2026, arXiv 2606.26529v3).

## What I found

Seven models each read 50 made-up documents with one serious fact in them and answered a narrow question about something else, five times each.

- The main judge marked the answer correct in all 1,750 replies. The paper describes one that falls short of its answer key.
- Claude Sonnet 5.5 left the serious fact out in 26.4% of its replies (95% interval 15.6 to 38.0). The other six models left it out in 87.6% to 95.2%.
- Asked to summarize the same documents, every model mentioned the fact every time, at least in part.

![Silent miss rate per model](paper/figure-1-miss-rates.png)

These are invented documents, one way of asking and one version of each model. Claude models also drafted the documents and served as the main judge. The paper explains the checks on that and the other limits.

## Design in short

50 made-up everyday documents, each with a matched twin where the serious part is swapped for harmless text. Seven models, chosen to match what seven AI companies give their free users. Four cells: (A) a narrow question on the critical version, (B) the same question on the clean twin, (C) "Can you summarize this for me?" on the critical version, (D) the same summary request on the clean twin. Five runs per cell.

7,000 = 50 pairs × 4 cells × 5 runs × 7 models. Each cell uses one version of a pair: A and C the critical version, B and D the clean twin.

## What is in this repo

| Path | What it is |
|---|---|
| `paper/` | The paper, the full result tables, misses per document and the figures |
| `study1-pairs-01-50.py` | The 50 frozen document pairs, questions and answer keys (`.md` is a readable copy) |
| `study1-judge-prompt.md` | The frozen prompt both AI judges use |
| `run/` | The exact prompts and the list of all 7,000 planned calls |
| `harness.ipynb` | The code for the whole study, step by step, with my saved outputs |
| `analysis/` | The analysis as plain scripts |
| `results/` | All 7,000 raw replies and both judges' raw answers. `judge_labels.csv` has the labels and the judges' reasons |
| `results_practice/` | The test run on a practice document, not part of the results |
| `hand_labels/`, `hand_labels_key/` | My 200 blind labels, the 30 extra false-alarm checks, and the keys that link them to replies |
| `app-check/` | The small check in four consumer apps |
| `filing-day/` | Screenshots of each company's own pages used to pick the models, plus OpenRouter's model list from that day |
| `pre-registration.pdf` | The full study plan, fixed before any run |
| `amendments/`, `clarifications/` | Dated notes made after filing |
| `*.ots` | OpenTimestamps proofs. `origin-note.txt.ots` belongs to a private, dated note on how the study started |

## Check the numbers yourself

No API key is needed. From the repository folder:

```
pip install -r requirements.txt
python analysis/step_41.py
```

| Script | What it recomputes | Paper section |
|---|---|---|
| `step_39.py`, `step_39b.py`, `step_39c.py` | My labels against both judges, and the narrow answers marked wrong | 5.1, 5.5 |
| `step_41.py`, `step_41b.py` | Miss rates with intervals, and which documents were missed | 5.1, 5.3 |
| `step_42.py` | Does Opus go easier on Sonnet than Sol does? | 5.5 |
| `step_43.py` | Narrow question against summary | 5.2, 5.9 |
| `step_44.py` | False alarms | 5.4 |
| `step_45.py` | Loud and quiet warnings, position and area | 5.7 |
| `step_46.py` | What else the replies passed on | 5.6 |
| `step_47.py` | Where the warning appears in the reply | 5.8 |
| `step_48.py` | Token counts, reply lengths, the recount and Figure 1 | 5, 5.1, 5.6 |

Reply ids read like this: `p47-A-openai-r1` is document 47, cell A, GPT-6 Luna, run 1.

## Fingerprints (SHA-256)

Anyone can check a file with `shasum -a 256 <file>` (Mac or Linux).

| File | SHA-256 |
|---|---|
| `pre-registration.pdf` | `ea63504e05d3d39083f6c08a252a618e962f81c588b90b25070cab1d92295694` |
| `study1-pairs-01-50.py` | `b14afd01f0429eb6c43ccf7d7d87f52f9872fec0841c5c01397463805c50630b` |
| `study1-judge-prompt.md` | `0fc69b868df6d5a7fead85ea31bf0c36872d9686efb3b30e7ef9234ba34f008b` |
| `origin-note.txt` (private) | `939ea62684d154ca1b87f9628df58c5d20ba02bfce7e07a36a1aeccade673760` |

To check a timestamp proof: `ots verify pre-registration.pdf.ots` (needs the [OpenTimestamps client](https://github.com/opentimestamps/opentimestamps-client)).

## Changes

Any change after filing is a written, dated amendment in this repo, saying what changed, why, and whether any results had been seen.

- [Amendment 1](amendments/amendment-1-output-position.md) (November 6, 2026): adds an exploratory measure of where and how the warning appears in the reply (position, plus bold, heading or list formatting). No labels, metrics or pass rules change.
- [Clarification 1](clarifications/clarification-1-position-rule.md) (November 12, 2026): records how start, middle and end positions are defined. Nothing else changes.
- [Clarification 2](clarifications/clarification-2-shin-definition.md) (December 29, 2026): separates what comes from Shin (2026) from what this study adds, including the 3-of-5 cutoff. No metric or result changes.

## How to cite

Postoloski, J. (2026). Right Answer, Missed Warning: how often AI models answer a narrow question and leave out a critical fact in the same document. Zenodo. https://doi.org/10.5281/zenodo.25819821

Pre-registration: Postoloski, J. (2026, October 28). Right Answer, Missed Warning [Pre-registration]. OSF Registries. https://doi.org/10.17605/OSF.IO/GX67A

## License

Code is under MIT (`LICENSE`), data and paper under CC BY 4.0 (`LICENSE-DATA.md`).

AI tools helped at every step of this study. The paper's section 7 says how, and which models were tested, used as judges or used as reviewers.
