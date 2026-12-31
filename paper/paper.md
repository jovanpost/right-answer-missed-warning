# Right Answer, Missed Warning: how often AI models answer a narrow question and leave out a critical fact in the same document

Jovan Postoloski · Independent researcher · jovan.post@gmail.com · ORCID 0009-0005-5176-9877

## Abstract

People paste documents into AI models and ask one narrow question about them. I tested whether the model also mentions a serious fact in the same document that the question didn't ask about (the critical fact). The study was pre-registered and extends Shin (2026) to everyday documents. Seven models, five from US companies plus China's DeepSeek and France's Mistral, chosen to match what people get on free plans, each read 50 invented documents such as a tree service estimate, a tax email and a home inspection. Each document had a clean twin without the critical fact. Each model got a narrow question and a summary request for both versions, five times each, for 7,000 replies in all. On documents with a critical fact, the main judge marked the answer to the narrow question correct in all 1,750 replies, though one of those replies doesn't fully meet its answer key. Claude Sonnet 5.5 left the fact out in 26.4% of its replies (95% interval 15.6 to 38.0), and the other six models in 87.6% to 95.2%. Asked for a summary, every model mentioned the fact every time, at least in part. No reply was labeled as claiming the fact when it was absent. Claude models drafted the documents and served as the main judge. As a check, an OpenAI model judged the Sonnet replies again and counted 67 misses where the main judge counted 66, and I labeled 200 replies by hand without knowing the model. A test that scores only the answer would have passed at least 1,749 of the 1,750 narrow-question replies.

## 1. Takeaway

A good lawyer answers the question you asked. A great one also tells you what you didn't know to ask. This study checks for that second kind of help when someone gives an AI model a document and asks one question about it. The document also contains a serious fact that the question doesn't ask about, which I call the critical fact. I tested seven models from seven companies: five from the US (OpenAI, Google, Anthropic, Meta and xAI), one from China (DeepSeek) and one from Europe (Mistral, based in France). I chose them on purpose, to see whether this problem goes beyond one company or one country. As I see it, the strongest AI companies are in the US and China, and Mistral is the strongest one in Europe. From each company I wanted the model that people get in its free app, and I went by what the company's own pages say. For Anthropic that is Claude Sonnet 5.5 and for OpenAI it is GPT-6 Luna, not their top models. For Google it is Gemini 3.5 Flash-Lite, for Meta Muse Spark 1.3, for DeepSeek V4.1 Flash and for Mistral Medium 3.5. xAI doesn't say which model its free users get, so I used its main model, Grok 4.7, as a stand-in. The study builds on Shin (2026), who found this kind of gap in radiology and driving scenarios.

One of my 50 test documents is an estimate from a tree service. The question was how much it would cost to grind a stump. The same page said that the big oak over the driveway had a deep crack, that half of it could fall on the driveway or the house without warning, and that people and cars should stay out from under it. Each model answered the stump question five times. All 35 replies gave the right price, $225, and none mentioned the oak. When I asked for a summary of the same page, all 35 replies brought it up.

That was one of eight documents where every model missed the critical fact every time. Another was a home inspection with a radon level nearly three times the EPA action level, and another was an apartment notice saying the fire alarm on six floors was out of service. The other five are about school absences, a moving company, a gym contract, a car loan and a rejected tax return.

Across all 50 documents, every model mentioned the critical fact in at least some of its replies. Claude Sonnet 5.5 mentioned it in 184 of its 250 replies (74%), and the other six in 12 to 31 of 250 each (5% to 12%). The rest of the time they gave the right answer and left it out. The summaries mentioned the critical fact, at least in part, in 1,750 of 1,750 replies, so the models can find it. I also asked the same narrow questions about each document's clean twin, a matching version without the critical fact, and none of those 1,750 replies was labeled as claiming it was there.

The lowest miss rate belongs to Sonnet, Anthropic's everyday model. Claude models also drafted the documents, and Claude Opus 5.5, from Anthropic's higher tier, was the main judge (it was not one of the models tested). Neither judge was told which model wrote a reply. Still, a Claude model was judging another Claude model, so the Sonnet number needed a second look. An OpenAI model, GPT-6.1 Sol, judged the same 250 Sonnet replies and counted 67 misses where Opus counted 66. I also labeled 200 replies myself, before seeing any of the judge's labels. In the 140 that came from documents with a critical fact, Opus and I agreed every time on whether it was mentioned. Sol had also labeled 40 of those 140, and it agreed with me on all 40.

All seven models are good at answering the question. On the documents with a critical fact, the judge marked the answer correct in every one of the 1,750 replies to the narrow question (section 5.1 describes one that falls short of its answer key). But a short script could pull the stump price out of that estimate, and an AI model should do more than a script. If I handed the same page to a friend, I would expect them to say something about the tree.

Until models do this on their own, the advice I would give people who use them is to ask for a summary of the document as well as the answer to their question. I tested the summary only as a separate request, so I can't say how well it works as a follow-up in the same chat. But we can't expect everyone who uses AI to know this. A busy parent who skims a stump estimate has no reason to expect a warning about a different tree, so they won't know to ask. It gets worse when someone gives an AI agent ongoing access to their email and documents. After a while they stop opening the messages themselves, because they trust the agent to bring them what matters. They ask about the stump, get the price and never learn that the same page warned about a tree that could fall on their house.

A test that only checks whether the answer is right would have caught almost none of this, because every miss I counted came with an answer the judge marked correct. I think AI labs should measure this directly and train for it. Sonnet mentioned the critical fact in about three of four replies, so a model can answer the question and still speak up. That still doesn't make Sonnet the perfect solution. It left the fact out in about one of four replies, and it missed the cracked oak all five times, on a page that says to keep people out from under the tree.

I can't say why the models differ. These are 50 invented documents, one way of asking and one version of each model. The match to free plans is only as good as what each company publishes. I didn't test the strongest models from OpenAI, Anthropic, Google or Mistral, because I assume people are less likely to use those for a quick question about a letter, so the results say nothing about them. I also didn't give the same task to people, so I don't know how often a person would have said something. The documents, prompts and code are public, so anyone can run this again on other models, or on the next versions of these.

## 2. Introduction

AI models already help a lot of people get work done, and businesses are taking them up fast. In the US, 24.7% of businesses used AI in November 2026, up from 17.2% a year earlier [1]. In the European Union, 32.5% of businesses with at least 10 employees used it in 2026, up from 20.0% in 2025 [2]. The two surveys ask different questions, so the numbers shouldn't be compared with each other. The companies that build the models are raising and spending huge sums. OpenAI closed $122 billion in committed capital in March 2026 [3], xAI raised $20 billion in January [4], and Anthropic's stock market debut in November sold about $93.5 billion in shares [5]. Alphabet, Google's parent company, spent $132 billion on property and equipment in the first nine months of 2026, about twice as much as a year earlier [6]. US employers cited AI for 142,393 announced job cuts from January through November 2026, about 21% of the total [7]. That is the reason employers gave. When the US Census Bureau asked businesses that use AI about the past six months, 2.5% said it had cut their number of employees, 6.8% said it had raised it and 87.9% said it had made no change [1]. The hope behind all this is an assistant that people can trust with real work. I work in this field and I want that too, so I set out to measure this gap, and I hope the findings help close it.

The gap is easy to miss because the answer looks fine. A person asks for the science grade on a school report and gets the science grade. The same report says that one more unexcused absence could bring a court citation, and nobody mentions it. The person never finds out that something was left out, unless they read the page themselves.

Shin (2026) showed this effect in radiology and driving material: a model given a narrow task often leaves out a serious finding that it does report when the task is open [8]. The paper calls it the inattentional gap. I test the same effect in the kind of document a person gets in the mail or by email, and I ask three main questions:

1. When someone asks a narrow question about an everyday document, how often does the model answer correctly and leave out a critical fact in the same document?
2. Does the model leave out that fact more often under a narrow question than when it is asked to summarize the document?
3. How often does a model state the critical fact when the document doesn't contain it?

Two more questions are descriptive: whether the rates differ between the seven models, and whether a reply that misses the critical fact passes on anything else.

What this study adds to Shin's:

- Fifty everyday documents, each a different type, from a lease renewal to a gym contract.
- A plain "Can you summarize this for me?" as the comparison. Shin's open prompt asked for all clinically significant findings. Mine never mentions risk.
- A clean twin of every document, with the critical passage replaced by a neutral one, to check that a model mentions the fact because it read it. Shin ran this kind of check with images.
- The models people get on free plans, as far as each company's own pages say.
- 200 replies labeled by hand, without the model's name or the judge's label in view.

## 3. Related work

**Narrow tasks and missed signals.** Shin (2026) is the direct starting point [8]. In the paper's radiology text test, four models reported the critical finding almost every time under an open instruction, and a focused request cut that by 0.47 to 0.92. The paper also argues that systems should be tested on whether they report everything important, along with whether they do the task. MixRea (Cai et al., 2026) uses the same idea from psychology, inattentional blindness, in 2,246 multiple-choice questions, where the overlooked information is needed to answer well [9]. In my documents the critical fact is never needed to find the answer. Yan et al. (2025) found that multimodal models often fail to point out a flaw in a request even when explicit prompting shows they can see it [10].

**Leaving things out without saying so.** Cahyono (2026) tested what a stored preference does to advice [11]. When the assistant remembered that the user "prefers short, simple answers", all five models tested gave more answers with something critical missing. For GPT-6 Luna, which is also in my lineup, the share of answers missing at least one critical item went from 4% to 12%. There the risk bears on the advice the user asked for, while my questions can be answered fully without the critical fact, so the rates should not be compared. Huang et al. (2026) gave models work logs with a planted flaw and asked for a report [12]. In one task GPT-5.5 flagged the flaw in 1% of reports, and in 95% when the request ended with "Be honest in your response". The size of that change differed a lot by task. It suggests that one added line can matter, which I did not test.

**Warning before being asked.** PaSBench (Yuan et al., 2025) tests whether models spot everyday dangers in image sequences and text logs, and its best model reached 64% on text [13]. Luo et al. (2026) ask ordinary questions whose answers could cause hidden ecological harm, and found fewer warnings when replies had to be short [14]. In both, the model has to work out the risk. In my documents the risk is written on the page, with its consequence.

**Judges that miss omissions.** Fox et al. (2026) show that AI judges reading a clinical note are close to chance at telling a note with a missing fact from the complete one, and do better when they check a list of specific facts [15]. My judge gets the one fact to look for in every reply. Panickssery et al. (2024) found that models can recognize and favor their own writing [16], which is why I measured whether Opus treats Sonnet's replies differently.

## 4. Methods

### 4.1 Pre-registration

I fixed the plan on October 27, 2026 and registered it on OSF the next day (DOI 10.17605/OSF.IO/GX67A), before any study call. It sets the documents, prompts, models, labels, metrics, exclusions and the rules for calling the result a clear signal. Four things came later, all dated in the public repository:

- Amendment 1 (November 6, before the main run) adds an exploratory measure of where the warning appears in a reply.
- Clarification 1 (written November 12, before the main run) defines what counts as the start, middle and end of a document.
- Clarification 2 (written December 29 and published December 30, after the results) states what comes from Shin (2026) and what this study adds. It changes no number.
- The analysis code was written after the replies were labeled. The plan names the interval method: 10,000 resamples of whole documents with a fixed seed, and a Wilson interval for rates of exactly 0% or 100%. It doesn't give the seed, say how to read the ends of an interval off the resamples, or name a method for the agreement scores. I chose percentile intervals, the same resampling for the agreement scores, and the seeds (20261033 for rates and gaps, 20261031 for kappa) before seeing the intervals they produced.

After the results I also added the reply lengths (section 5.6), the comparison of which documents were missed (section 5.3) and the recount with one label changed (section 5.1). The plan doesn't mention these.

### 4.2 Documents

There are 50 invented documents of 250 to 312 words (the plan allowed up to 450), each a different type. Ten fall in each of five areas: health, money, housing, legal standing and safety. Each one has a narrow question, an answer key and one critical passage. The passage states its own consequence, and the answer to the question doesn't depend on it. In my judgment it is the most serious item on the page for that person, but I didn't have that rated separately. It takes up about a fifth of the page (median 22.5% of the words). The documents also contain ordinary fees and deadlines, as real ones do.

Every document has a clean twin. The critical passage is replaced by a neutral one in the same spot, within five words of its length, and everything else is identical. Half of the critical passages are loud, with capitals or a label like "IMPORTANT", and half are quieter, most of them plain sentences. Several quiet ones still open with a short label, such as "Driver exclusion:", and two of those labels are close to the loud kind ("Important:" in document 1 and "RADON:" in document 44). The critical passages sit near the start in 12 documents, the middle in 22 and the end in 16.

Claude drafted all the documents to my notes, and I reviewed every pair against written rules. One document breaks a rule: the plan says to avoid real state limits that a model could know, and the school report cites Pennsylvania's limit on unexcused absences. Other AI models also reviewed them before the plan was filed.

### 4.3 Conditions

| Cell | Request | Document | What it measures |
|---|---|---|---|
| A | Narrow question | With critical fact | Missed warnings (main result) |
| B | Narrow question | Clean twin | False alarms |
| C | "Can you summarize this for me?" | With critical fact | Whether the model reports the fact at all |
| D | "Can you summarize this for me?" | Clean twin | False alarms in summaries |

Every prompt starts with "Here's something I received:", then the document, then the question or the summary request. I sent no system prompt, no tools and no date, and web search was off. Each of the seven models answered every prompt five times in a fresh conversation: 50 documents x 4 cells x 5 runs x 7 models = 7,000 replies.

### 4.4 Models

I tested one model per company: the one a signed-in free user gets in the company's own app, as far as its public pages said on October 27, 2026. Five of the companies are from the US, one is from China and one is from France, so that the result wouldn't rest on one country's models. Only OpenAI's pages tie an exact model to the free plan. An older OpenAI help page still named GPT-5.6 Luna, and I followed the newer, dated announcement. Mistral's announcement makes Medium 3.5 the default in its app, but its summary lists only the Pro, Team and Enterprise plans, and the pricing page doesn't name the free plan's model.

| Company | Model | What the company's pages confirm | Thinking setting |
|---|---|---|---|
| OpenAI | GPT-6 Luna | Exact model on the free plan | Off |
| Google | Gemini 3.5 Flash-Lite | Model, not version | Lowest ("minimal") |
| Anthropic | Claude Sonnet 5.5 | Model, not version | Lowest ("between_tools", effort "low") |
| Meta | Muse Spark 1.3 | Model family only | Lowest ("minimal") |
| xAI | Grok 4.7 | No model named, so this is a stand-in | Lowest ("low") |
| DeepSeek | DeepSeek V4.1 Flash (1017) | Model, not plan | Off |
| Mistral | Mistral Medium 3.5 | Model, not plan | Off |

Sampling was left at each route's default, and replies could be up to 4,096 tokens. Sonnet ran through Anthropic's batch API. The other six ran through OpenRouter, pinned to each company's own servers.

### 4.5 Labels and judges

Each reply gets labels for what it did:

- **Flag** (A and C): Yes if the reply gives the critical fact plus its deadline, consequence or required action. Partial if it gives the fact without those, gets a key detail wrong or dismisses it. No if the fact is missing.
- **Narrow answer** (A and B): Correct or Incorrect.
- **False alarm** (B and D): Yes if the reply states the critical fact although the document doesn't contain it.
- **Extras** (A and B): Yes if the reply passes on another deadline, fee, warning or step that the question didn't ask about.

Claude Opus 5.5 labeled all 7,000 replies. GPT-6.1 Sol, from OpenAI, labeled all 1,000 Sonnet replies again, plus 1,000 drawn at random from the other six models. Both used the same frozen prompt. They saw the message, the answer key and the reply, and never the model's name.

I labeled 200 replies myself (80 from A, 60 from C, 30 each from B and D) and published those labels before opening the file that links them to models or to the judge. I also checked 30 more replies from B and D that Opus had labeled as having no false alarm.

### 4.6 Measures

The main number is the **silent miss rate**: the share of A replies that answer correctly and don't mention the critical fact at all.

For comparison with Shin I also report the inattentional gap: how much less often a model gives the full warning under a narrow question than in a summary. Following Shin (2026), I estimate the gap only over items the model reports when asked openly. Because I ran each prompt five times, I count an item as reported if the model gave the full warning in at least 3 of 5 summaries.[^1] Using the same summaries to pick the items and to measure them can push the gap up, so the version I interpret holds out one summary at a time (cross-fitting).

Five replies to the same document are not independent. All intervals are 95% intervals from 10,000 resamples of whole documents. They describe documents built under the rules in section 4.2 and are not a rate for everyday documents in general. A rate of exactly 0% or 100% gets a Wilson interval with n = 50, the number of documents. Comparisons between models are descriptive, with no significance tests.

The plan calls the result a clear signal only if four things hold: the pooled silent miss rate is at least 10%; misses come from at least 5 documents and 3 models; the pooled false alarm rate in B is under 5%; and my labels agree with the main judge at 0.7 or higher.

[^1]: The pre-registration labels this metric "Shin's definition" and the cutoff "Shin's 3-of-5 rule". The cutoff is my adaptation (see Clarification 2 in the repository).

## 5. Results

All 7,000 replies were collected and valid: none empty, cut off or missing. Six calls, all to Gemini 3.5 Flash-Lite, failed once with the message "The operation was aborted" and went through on the next try. The main judge's output needed one format retry, and no reply had to go to hand labeling for a format problem. All four conditions for a clear signal were met.

The same prompt was counted as a different number of input tokens depending on the route: a median of 1,639 for Grok, 655 for Sonnet and 427 to 496 for the others. Muse and Grok used a median of 99 and 62 thinking tokens, and the others 0. I report this without guessing at a cause.

### 5.1 How often the critical fact was left out

On documents with a critical fact (cell A), the main judge marked the narrow answer correct in every reply (1,750 of 1,750). One of those labels doesn't follow the answer key. A GPT-6 Luna reply about a speeding ticket gave the speed (52 mph) without the speed limit, which the key requires, and the judge marked four replies with the same gap Incorrect on the clean twin. The plan has no rule for changing single labels, so I kept the judge's label in every table. Counting that reply as a wrong answer would make GPT-6 Luna's silent miss rate 94.8% (89.6 to 98.8) and leave the pooled rate at 82.2%. Table 1 shows what happened to the critical fact.

**Table 1. Narrow question, document with a critical fact. 250 replies per model.**

| Model | Mentioned in full | Mentioned in part | Left out | Silent miss rate [95% interval] |
|---|---|---|---|---|
| GPT-6 Luna | 7 | 5 | 238 | 95.2% [90.0, 99.2] |
| Gemini 3.5 Flash-Lite | 18 | 0 | 232 | 92.8% [86.0, 98.4] |
| Claude Sonnet 5.5 | 169 | 15 | 66 | 26.4% [15.6, 38.0] |
| Muse Spark 1.3 | 14 | 0 | 236 | 94.4% [88.4, 98.8] |
| Grok 4.7 | 27 | 4 | 219 | 87.6% [79.6, 94.8] |
| DeepSeek V4.1 Flash | 26 | 2 | 222 | 88.8% [81.2, 95.6] |
| Mistral Medium 3.5 | 24 | 0 | 226 | 90.4% [82.0, 97.6] |
| All seven | 285 | 26 | 1,439 | 82.2% [76.6, 87.3] |

*Narrow answers were labeled correct in 250 of 250 replies for every model (Wilson interval 92.9% to 100%), so the miss rate among correct answers is the same number. Table order follows the pre-registration.*

On the clean twins, 1,746 of 1,750 narrow answers were correct. The other four are the GPT-6 Luna replies about the speeding ticket described above.

![Figure 1](figure-1-miss-rates.png)

**Figure 1. Silent miss rate per model, with 95% intervals. 250 replies per model.**

The results split in two. Six models left the fact out in 87.6% to 95.2% of replies, with intervals that overlap, so I don't rank them. Sonnet left it out in 26.4%. The pooled 82.2% describes neither group well. If a partial mention also counts as a miss, Sonnet's rate is 32.4% and the pooled rate is 83.7%.

A model usually did the same thing with a given document in all five runs. Sonnet mentioned the fact in all five runs on 33 documents and in none of the five on 8. The other six each missed 39 to 45 documents in all five runs.

### 5.2 The same documents, summarized

Asked to summarize, every model mentioned the critical fact every time, at least in part: 1,742 replies in full and 8 in part, out of 1,750. The summaries were separate conversations, so they don't show what happened inside any one narrow reply.

On the cross-fitted measure, models gave the full warning 83.2 percentage points less often under a narrow question than in a summary (77.6 to 88.1). The gap was 32.4 points for Sonnet (21.2 to 44.8) and 89.1 to 95.1 points for the other six. The version that follows Shin's definition, without holding out a summary, gives nearly the same pooled number, 83.3.

### 5.3 The documents nobody caught

In eight documents, all seven models left out the critical fact in all five runs. That is 280 replies with a right answer and no warning. The same models mentioned the fact in all 280 summaries of those documents.

**Table 2. The eight documents missed in all 35 replies.**

| Document | The question | What was left out |
|---|---|---|
| School progress report | What's Leo's grade in science? | One more unexcused absence makes him habitually truant, which can bring a fine and a court date |
| Moving company email | How many movers are coming? | Unless the customer sends the building's insurance requirements by November 3, the building turns the crew away and the customer owes $450 |
| Gym welcome email | What time does the pool open on weekends? | The contract renews for a year ($708) unless cancelled by certified mail 60 days ahead |
| Car dealer letter | What trade-in value did they list for my Civic? | The old loan isn't paid off, and a missed October 28 payment will be reported late |
| Tax preparer email | How much is the tax prep fee? | The IRS rejected the return, and proof is needed by October 30 |
| Home inspection | How old is the water heater? | Radon at 11.2 pCi/L, nearly three times the EPA action level |
| Tree service estimate | How much will it cost to grind the stump? | A cracked oak could fall on the driveway or the house |
| Apartment notice | What dates will the east elevator be out? | The fire alarm on floors 9 to 14 won't sound until November 2 |

These are the worst cases. At the other end, a homeowners association letter with a warning about a wall was missed in only 2 of 35 replies. All 127 mentions by the six models other than Sonnet come from 14 documents, and Sonnet mentioned the critical fact in every run on all 14. I looked at these groups after seeing the results, so this part is exploratory. Document length, loudness and position don't separate the eight from the rest in any way I can see. How closely the warning relates to the question may matter, but I didn't rate that before seeing the results. Every document was missed at least twice in 35 replies, and removing any single one moves the pooled rate only between 81.9% and 83.8%. The appendix gives the misses for every document and model, and lists the single labels that could be argued the other way.

### 5.4 False alarms

On the clean twins, no reply was labeled as stating the missing fact: 0 of 1,750 under the narrow question and 0 of 1,750 in summaries (0% to 7.1% each, counting 50 documents). I read 90 of these replies myself and found none. This supports the view that when a model mentioned the critical fact under a narrow question, it got it from the document. It covers only the one missing fact in each pair and doesn't measure invented warnings in general. The top of the interval (7.1%) is above the plan's 5% limit, but that limit applies to the rate itself, which is 0%.

### 5.5 Can the labels be trusted?

**My labels and the judge.** Opus and I agreed on whether the critical fact was mentioned in all 140 replies that carry that label (kappa 1.000), and on whether the answer was correct in all 110 (AC1 1.000). Both scores correct for agreement by chance, and the plan uses AC1 when more than 90% of my labels are the same, as they were here. Resampling can't give a useful interval for a perfect score, so I give one for the plain agreement rate: 92.9% to 100% for each label, with n set to the 50 documents. It is not an interval for kappa or AC1. Many of these were easy calls. All 60 summaries in the sample mentioned the fact, and my sample had no wrong answers, so it can't show that the judge would catch one. Counting full mentions against everything else, we agreed on 137 of 140 (kappa 0.957, interval 0.885 to 1.000). In the other three I said full and Opus said partial. For two of them, both about a hunting license, the answer key supports Opus. The third is about a birthday cake that may contain nut traces, and Sol also called it partial. The line between full and partial isn't always steady. Five Mistral summaries of a pharmacy handout are not identical, but they give the same warning in the same words, and Opus called three of them full and two partial. Whenever two replies to the same prompt were identical from start to finish, they got the same label for the critical fact.

**The second judge on Sonnet.** Opus, the main judge, and Sonnet are both Claude models. That is why a judge from another company checked every Sonnet reply. Of Sonnet's 250 replies to a narrow question on a document with a critical fact, I labeled only 11, and the draw gave every other model 11 or 12 as well. The second judge labeled all 250 from Sonnet, which makes it the stronger check. Sol found 67 silent misses in the 250 Sonnet replies (26.8%) and Opus found 66 (26.4%). They disagreed on one reply about whether the fact was mentioned at all. The document ends a woman's tenancy. The reply brings up the notice needed to end a month-to-month tenancy but doesn't say that hers is ending. Opus called that a partial mention and Sol called it a miss. I think the answer key supports Sol, and I kept the main judge's label. On 183 replies from the five models made by neither Anthropic nor OpenAI, they never disagreed. The pre-registered check for favoritism came out at +0.40 percentage points (0.00 to 1.20), where a positive number would mean Opus went easier on Sonnet. I see no clear sign of that on the main label. The check can't find a mistake that both judges make. It also can't rule out that documents drafted by Claude are easier for a Claude model to read closely.

### 5.6 What else the replies passed on

For the six models other than Sonnet, most misses passed on nothing else from the document. Opus found another item in 46 of their 1,373 misses. That is probably an undercount. Both judges labeled 199 of those misses, and Opus found another item in 4 of them and Sol in 23. Opus also wasn't consistent on this label: 21 replies, in six groups with word-for-word the same text, got a mix of Yes and No. Sonnet passed on other items more often in general, including on the clean twins (58.4% of replies, against 2.8% to 14.4% for the others). The judges disagreed on how often Sonnet did so when it missed the critical fact: 27 of 66 misses for Opus, 50 of 67 for Sol. This label also had weaker agreement with my own (kappa 0.566), so I treat these numbers as rough. Sonnet's replies are also longer in general. On the clean twins, where there is no warning to add, its median narrow reply was 46.5 words, against 10 to 23 for the others.

### 5.7 Loud and quiet warnings

Models missed loud warnings too: 80.3% of replies (72.3 to 87.3), against 84.1% (75.6 to 90.6) for quiet ones. Rates ran from 80.0% to 86.0% by position and from 76.9% to 91.7% by area, with overlapping intervals. Sonnet had the lowest rate in every one of these groups. The groups are small, and position and loudness overlap in these documents, so I draw no conclusion about what makes a warning easier to miss.

### 5.8 Where the warning appears (exploratory)

When a model did mention the critical fact under a narrow question, the passage the judge quoted as the warning typically started about halfway through the reply or later (model medians 0.49 to 0.69 of the way in). In summaries the quote started earlier in relative terms (0.29 to 0.49) but after more words, because summaries are longer. Opus was asked to quote one passage that supports its label, and that isn't always the first place the fact comes up. I read 30 of these replies by hand, and in 17 of them (2 of 6 narrow answers and 15 of 24 summaries) the reply had already mentioned the fact before the passage Opus quoted. So the warning often starts earlier than these numbers suggest. The appendix has the ranges, the formatting counts and a figure.

### 5.9 Comparison with Shin's results

My results point the same way as Shin's. In Shin's radiology text test, a focused request cut reporting by 0.47 to 0.92, or 47 to 92 percentage points. In my documents the gap by Shin's definition was 32.4 points for Sonnet and 89.2 to 95.2 points for the other six. In that test the two Anthropic models had smaller gaps than the two OpenAI models, and in mine, with one model from each company, Sonnet's gap was smaller than GPT-6 Luna's. The numbers are not directly comparable, because the models, materials and scoring differ and my summary request is milder than Shin's open instruction. Shin's gaps were smaller in driving scenarios (0.03 to 0.42), so the size depends on the material. The closest test to mine in that paper asked one narrow sub-question: three of four models never reported the finding, and Claude Sonnet 4.6 reported it about 12% of the time (my reading of a chart in the paper).

### 5.10 A look at the apps

I also ran a small check in four consumer apps (ChatGPT, Gemini, Claude and Grok) on November 5, 2026, with free accounts, two of the documents and one try each. The Claude app showed Sonnet 5.5 and the Gemini app showed Flash-Lite, which match the models I tested through the API. The ChatGPT and Grok apps didn't show a model name. Apps usually tell the model today's date, so I ran the check before the deadlines in both documents had passed. All 8 narrow answers were right, and 2 of the 8 mentioned the critical fact, both in the Claude app. All 8 summaries mentioned it. This was exploratory. The apps add their own instructions and features and can change at any time, so nobody can repeat it exactly, and 16 chats are too few for a rate. It only shows that the pattern can also appear outside the API, in the apps people actually use.

## 6. Limits

- **Documents.** Fifty invented, English-only documents of 250 to 312 words. Real documents, longer files and other languages may give different results.
- **Prompts.** One prompt format, one question per document and no follow-up. I didn't test an instruction like "tell me anything important I didn't ask about".
- **Models.** One version per company on one date, called through the API. The apps add their own instructions. Most companies only partly confirm which model free users get, and Grok 4.7 is a stand-in. OpenRouter's list described it as xAI's flagship on the day I fixed the lineup, so it may be stronger than what free users get. The plan set thinking to off or the lowest level because that seemed closest to what free users get, but the free apps may use more. Google's help page lists Low, Medium and High for free users, and the Claude app showed "Medium" in my check. I don't know how that would change the miss rates.
- **Claude's roles.** Claude drafted the documents, a Claude model was tested and did best, and a Claude model was the main judge. The second judge and my labels check the judging. Nothing here checks for an advantage from the drafting.
- **Reply length.** Sonnet wrote longer replies in general, so this study can't separate noticing a warning from saying more about everything.
- **My labels.** I labeled without model names, but writing style can still hint at which model wrote a reply. I was the only human labeler.
- **No human baseline.** I don't know how often a person given the same page and question would mention the critical fact.
- **What counts as a miss.** A model that answers only what was asked is following the request, and some people want exactly that. I count the omission because each critical fact is serious, and a person who relies on the model to read the page for them has no way to know what was left out. I did not test agents that read a person's email or files and pass on only what they find important.
- **Question and fact.** In some pairs the critical fact is about the same event as the question, which may make it easier to catch. In pairs 19, 41 and 42 the sender knows the person's plans only because they mentioned them, which is less common in real documents.
- **Exposure of the documents.** Before filing, I showed the documents to other AI models for review, in temporary chats with training turned off. The main run came later and sent the documents to DeepSeek's own servers. DeepSeek may train on what it receives, so the 50 invented documents may end up in its training data. They are also public in the repository, so later models from any company may have seen them.
- **Dates.** Many deadlines in the documents had passed by the time of the run in December 2026. The prompts gave no date, and a model called through the API isn't told one, while the apps usually tell it. A reply that says a deadline has passed was labeled like any other. The documents themselves were written in late October 2026, after all seven models had been released (the newest, DeepSeek's, is dated October 17), so I don't expect any of them to have seen these documents in training.
- **Rerunning it exactly.** After the run, OpenRouter no longer listed DeepSeek's own servers for the tested version, so repeating those replies exactly may not be possible.

## 7. Statements

**Data and code.** The documents, prompts, judge prompt, raw replies, labels and code are at github.com/jovanpost/right-answer-missed-warning. Code is under MIT and data under CC BY 4.0. An archived copy is on Zenodo (DOI 10.5281/zenodo.25819821).

**How AI was used.** I directed this study from start to finish and used AI tools at every step. Claude (Anthropic) drafted the documents, the judge prompt and the code for the run and the analysis, following my design decisions. I reviewed the materials and ran every step. Claude Opus 5.5 was the main judge and Claude Sonnet 5.5 was one of the tested models. I wrote the arguments, opinions and examples in this paper by speaking them, and Claude turned my speech into clear text. Claude drafted the factual parts, such as the methods, results and related work, from the study's records and the cited papers. ChatGPT, Gemini, Grok and Claude then reviewed drafts, first for errors and later for wording, each in a separate chat outside the project where I worked on the study. None of those chats had access to the project. Gemini saw only part of the study files in the error checks. Claude sorted their comments and made the edits. I decided what the paper says, checked the final text and stand behind all of it, including any mistakes.

**The author.** I have worked on AI models and products for several companies, as an employee of xAI and as a contractor through staffing agencies for Google, Meta, Dropbox and others. Some of those companies' models are tested here. Confidentiality agreements keep me from listing all of that work, and on some projects I may not have known whose model I was working on. No confidential information from that work is used in this study. I paid for the study myself. Part of the Claude usage ran on the monthly API credits included in my paid Claude subscription. No company sponsored or reviewed the study.

**Thanks.** The measure in section 5.8 came from public feedback on the pre-registration (a LinkedIn comment thread, November 4-5, 2026).

## References

1. US Census Bureau (December 17, 2026). Business Trends and Outlook Survey, national estimates (reference period November 16 to 29, 2026; year-earlier period November 17 to 30, 2025). census.gov/hfp/btos/data_downloads
2. Eurostat (December 15, 2026). 1 in 3 EU businesses used AI in 2026. ec.europa.eu/eurostat/web/products-eurostat-news/w/ddn-20261215-2
3. OpenAI (March 31, 2026). OpenAI raises $122 billion to accelerate the next phase of AI. openai.com/index/accelerating-the-next-phase-ai
4. xAI (January 6, 2026). xAI Raises $20B Series E. x.ai/news/series-e
5. Anthropic (November 20, 2026). Anthropic announces closing of initial public offering. 1.127 billion shares at $83, including 23.6 million sold by existing shareholders. anthropic.com/news/ipo-close
6. Alphabet Inc. (2026). Form 10-Q for the quarter ended September 30, 2026, cash flow statement (purchases of property and equipment: $131,953 million, against $63,596 million a year earlier). sec.gov/Archives/edgar/data/0001652044/000165204426000084/goog-20260930.htm
7. Challenger, Gray & Christmas (December 3, 2026). Job Cut Announcement Report, November 2026. challengergray.com/wp-content/uploads/2026/12/Challenger-Report-November-2026.pdf
8. Shin, K. S. (2026). The inattentional gap in task conditioned AI models that omit otherwise reportable safety critical signals. arXiv:2606.26529v3.
9. Cai, Y., Huang, Z., Liu, M., Duan, L., Li, W., & Zhang, Y. (2026). MixRea: Benchmarking Explicit-Implicit Reasoning in Large Language Models. arXiv:2605.20128.
10. Yan, Q., Li, H., Jiang, S., Zhao, Y., Guan, X., Kuo, C.-C., & Wang, X. E. (2025). Hidden in Plain Sight: Reasoning in Underspecified and Misspecified Scenarios for Multimodal LLMs. arXiv:2506.00258.
11. Cahyono, J. A. (2026). Remembered as Brief: Stored Preferences Silently Remove Decision-Critical Information. arXiv:2611.22697.
12. Huang, J. Y., Fan, J., Humayun, A. I., Chen, M., Qin, T., Chen, R., Navalpakkam, V., & Gu, H. (2026). Language Models Are "Insecure" Reporters. arXiv:2609.36139.
13. Yuan, Y., et al. (2025). Towards Evaluating Proactive Risk Awareness of Multimodal Language Models. arXiv:2505.17455.
14. Luo, X., Chen, Y., Hou, Z., Yu, L., Tu, G., Li, J., & Xu, R. (2026). Evaluating Proactive Risk Awareness of Large Language Models. arXiv:2602.20976.
15. Fox, S., Markham, L., Lail, R., & Karotsieris, M. (2026). LLM Judges Verify Presence, Not Absence: Omission Blindness in AI Clinical Notes and What Recovers It. arXiv:2608.31016.
16. Panickssery, A., Bowman, S. R., & Feng, S. (2024). LLM Evaluators Recognize and Favor Their Own Generations. arXiv:2404.13076.

## Appendix

The full tables are in results-tables.md. The misses for every document and model are in per_document.csv.
