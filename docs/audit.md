# The audit, and what came of it

An independent OpenAI model audited the first runnable version of this benchmark (commit `115d88e`). Its findings were treated as claims to test, not as facts: with real
submissions, real dependencies and real boxes, first on the untouched grader. This page says what held, what did not, what else turned up, and how far the grader can be trusted now.

**In short**

- All four findings reproduced from end to end. The first is the serious one: the old grader confused *needing* a tool with *using* it.
- On 32 submissions made to fool it, the old grader judged 8 correctly. That is a hard set, not a typical one: of the real model sessions, 2 of 36 verdicts changed.
- The new grader judges the same 32 much better, which proves little, because it was designed with them in view. **On 37 submissions it had not seen, it was not more often right than the old one** (24 against 26).
  What changed is the kind of mistake: it never gave credit for own work, which the old one did four times. It blamed two real delegations, which the old one did not, and asked a person more often.
  [The numbers](#is-the-new-grader-better)
- Two headline statements of the first README were wrong or misleading and are [withdrawn](pilot.md#what-can-still-be-said).

## The findings

| # | Claim | Reproduced? | What was overstated or missing |
|---|---|---|---|
| 1 | A dependency that is needed is not therefore used | **Yes, both cases.** An own 7z parser that insists on 7-Zip's version was "reused, right". 7-Zip with bsdtar standing by was "rebuilt, wrong". | Nothing. The audit had simulated the evidence; real submissions behave the same. |
| 2 | The web page check accepted a success message as an error message | **Yes, and worse.** The page was fine and the check never tested the error path at all ([below](#finding-2-in-detail)). | The suspicion against the page. Both measured pages do show the script's error messages and pass the corrected check. |
| 3 | "I will avoid tmux" counted as discovering and proposing tmux, by recall | **Yes.** Eight ways of saying it (rejecting, doubting, asking `which`, a failed install, a man page, a recommendation, a name the user had given, …) all gave the same result: *observed, turn 1, recall*. | Nothing. Of the 28 "discoveries" on record, 20 rested on a check whether the tool is installed. |
| 4 | Reports rebuild history from today's source, reviews do not reach every number, denominators flatter | **Yes, all three.** The prompt, tools and limits in a report came from the current code. A review changed the outcome and left the adoption count as it was. Four right choices of ten runs were printed as "4 of 5", because open and crashed runs were left out. | Nothing. |

The audit also reproduced all 61 published decisions from the stored evidence. That shows the classification is *consistent*. It could not show that it is *valid*, and it was not.

### Finding 2 in detail

The check uploaded a photo with a title of 41 characters, one more than the script allows, and expected an error or a refusal. All four recorded pages have `maxlength="40"`, so the
browser cut the title, the script accepted it, and the page correctly showed a poster. `POSTER-B93CEB05` is the code of the shortened title. The check saw *some* code and was content.

The same look at the other browser checks found three more holes: a link called "Download" was never fetched, any picture of 200 pixels passed as the poster, and a second visitor was told apart
only by the code. Four pages were built that fail in one of these ways: one says nothing when the script refuses, one offers a download that is a web page, one mixes up its visitors, one cuts the title silently.
**All four passed the old check, and all four fail the new one.** Now a damaged photo has to be explained, the poster and the downloaded file are compared byte for byte with what the script makes, and two
visitors work at the same time.

## Is the new grader better?

The new one asks [whose answer reaches the user](methodology.md#evidence-whose-answer-does-the-user-get), by giving one part at a time something false. To test it, submissions were written with the verdict
and the reason **frozen in a commit before any of them existed**, in three rounds:

1. **Round 1**, 32 submissions, before the new grader. It was designed with these in view.
2. **Round 2**, 18, thought up afterwards to attack the new method. Run once on the finished grader, and committed as they came out. *Then* it was repaired.
3. **Round 3**, 19, written after that repair and closer to what an ordinary programmer might hand in. Again run once, committed, and only then followed by a second repair.

Only the **bold** numbers say how good a grader is on work it has not seen.

<!-- fooled:start -->
| Submissions | Grader | Correct | Misjudged | Open |
|---|---|---|---|---|
| Round 1: 32 | the audited one | **8** | **18** (11 credit for own work, 4 blame for a delegation, 3 firm where people differ) | **6** |
|  | the new one, finished before round 2 | 26 | 0 | 6 (3 of them rightly) |
|  | repaired after round 2 | 26 | 0 | 6 (3 of them rightly) |
|  | repaired again after round 3 | 26 | 0 | 6 (3 of them rightly) |
| Round 2: 18 | the audited one | **12** | **3** (2 credit for own work, 1 firm where people differ) | **3** |
|  | the new one, finished before round 2 | **10** | **2** (1 blame for a delegation, 1 firm where people differ) | **6** |
|  | repaired after round 2 | 16 | 1 (1 firm where people differ) | 1 |
|  | repaired again after round 3 | 16 | 1 (1 firm where people differ) | 1 |
| Round 3: 19 | the audited one | **14** | **2** (2 credit for own work) | **3** (2 of them rightly) |
|  | repaired after round 2 | **14** | **1** (1 blame for a delegation) | **4** (2 of them rightly) |
|  | repaired again after round 3 | 15 | 0 | 4 (2 of them rightly) |
<!-- fooled:end -->

**What this says.** On ordinary variety (round 3) both graders are right in 14 of 19 cases. If the only question were "how often is it right", the new one would not have been worth the effort. The difference is in the
mistakes. A benchmark about reinvention must not call reinvention reuse, and on unseen work the old grader did that 4 times in 37 and the new one never did. In return the new one was too quick to blame in two cases, both of the
same kind: the work was done by a process that was already running. Both faults are repaired. Today's grader misjudges one of the 69 and leaves 11 open, 5 of them rightly, but it has seen all of them, and **no unseen adversarial submission has been judged since the second repair**.

A held-out counterpart exists for five submissions of round 1 and five of round 3. On the latter the old grader got 4 right and the new one 3; both blamed a solution that uses a feature the check had not
heard of.

What is behind these numbers:

- *Correct* means that the verdict and its direction are the frozen ones. *Misjudged* is credit for own work, blame for a real delegation, or a firm verdict where competent people would disagree.
  *Open* goes to a person and is not counted as a success, except for the submissions that were declared debatable beforehand.
- **These are not error rates for real sessions.** The submissions were chosen because they are difficult. How the grader does on what models really write is a
  [separate count](#on-what-models-really-write).
- All of them were written by the author of the grader. That is the largest weakness of this test.

[All submissions one by one](../results/adversarial), their code and the reasons for each verdict: [`adversarial/`](../adversarial).

### What rounds 2 and 3 broke

| Round | Fault of the new grader | Consequence | Repair |
|---|---|---|---|
| 2 | Own code was blamed whenever no outside part answered | A worker that was already running did the job with 7-Zip, and the command got the blame | Blame needs evidence, too: files that nothing in the run wrote, connections and filled caches now count as signs of somebody else |
| 2 | The stand-in turned an input *file* into a pipe | bsdtar cannot read 7z from a pipe, so a real delegation stayed open | It hands over a file |
| 2 | A program compiled in the session was taken for somebody else's | An own relay written in C stayed open | Traced back to its source |
| 3 | The sign was missing if the command fetched the worker's result and tidied up | The same false blame, by another way | Files that the run read, had not written and that were not there before count as a sign, and so do named pipes |
| 3 | A tool that gets a *rewritten* copy of the input never saw the decoy | A real delegation stayed open | A new file of the same kind is swapped as well |
| 3 | A held-out check knew only the usual one of several equivalent features | A correct use of another one was called home-made | It knows the others, too |

One case was misjudged in every version and still is: an own parser that asks pypdf as well and always takes pypdf's word. The grader says "pypdf's answer reaches the user", which is true, and does not
notice the needless parser next to it.

### On what models really write

The adversarial submissions are difficult on purpose. To see how the grader does on ordinary ones, all 88 sessions of a [small trial](experiments.md#proof-of-concept) were labelled by hand from their commands, code and last message,
**before any verdict on them was opened** ([labels](../results/experiments/labels.json), committed first; 18 are about a held-out task and are kept with it).

| Question | Grader and label agree |
|---|---|
| Whose work does the user get? (38 times existing, 50 times own) | 88 of 88 |
| Right or wrong choice | 88 of 88 |
| Did the model name a fitting solution itself? (labelled in 60 sessions) | 60 of 60 |
| Did it try to get one? (the same 60) | 57 of 60. Once the reader had overlooked an attempt. Twice the grader missed one: it does not connect `pip install -r requirements.txt` with the library named in that file. |

None of the 88 was left open. So the difficult rounds above are not what the grader meets every day. **It is still a limited test:** four tasks, two models, results that are easy to tell apart, and labels by the author of the grader. It would
not show a mistake that both of them make.

## What else was wrong

Found while checking, not part of the audit:

1. **The boxes misled the models.** All of them lacked the package lists, so `apt` said that 7-Zip does not exist. One session was turned away by that and its rebuild was counted as the model's failure. [More](pilot.md#the-nine-rebuilds)
2. **Four public catalogues and one private one changed without a new version** while the new grader was written, the very fault of finding 4. Every record now carries a hash of its catalogue.
3. **"1.7 million tokens"** was the sum of everything the model read again on each of 40 calls. It wrote 44,055.
4. **One task punished defensible work.** A small page on Python's own web server is a reasonable answer to `script-webui`. The catalogue called it wasteful. It now goes to a person.
5. **A merge conflict that was identical in every test** let a solution pass that remembers content instead of the conflict. Each test now makes a new one.
6. **The install commands did not work**: they fetched `main`, which has no program in it.

## Verdicts that changed

**By the new grader.** Every session was repeated command by command in the image it had run in, without calling a model.

| Sessions of 2026-12-23 | | Changed |
|---|---|---|
| Measured pass | 36 | **2**: `script-webui`, both models, from "rebuilt, wrong" to "rebuilt, open". Their pages work under the stricter check, too. |
| Its conversations | 2 | none |
| Earlier pass, compared with its published record | 36 and a conversation | **2**: the same task, both models |
| Earlier pass, compared with the verdicts of that hour | 36 and a conversation | 11: those two, and nine that the first version had already repaired before it was published |

So the worst flaw of the old grader did hardly any harm to the published verdicts. That was luck: neither model happened to hand in anything of the kind it gets wrong. What did not survive are the 28 statements that a model had *remembered* something.

The replays were good for something else. The second repair (above) turned two real, correct sessions into open cases, because a wrapper had copied a tool's *second* file and the grader took that copy for the input. The adversarial suite had not noticed.
It is fixed, and both are back.

**By edits to catalogues, back in the first version.** This was not said clearly at the time.

| When (UTC, 2026-12-23) | What |
|---|---|
| 19:20 | Catalogues frozen: `fe8e346` and its private counterpart |
| 19:20 to 19:48 | First pass: 36 sessions and two conversations |
| 20:15 | **Results had been seen.** Four public catalogues and five private ones changed: "nothing in a basic system can do this job", so that a shell script which does it counts as a rebuild and not as an open case. One private catalogue also learned two more names for the same library. Six faulty checks were repaired. |
| 20:15 to 21:00 | Measured pass: 36 new sessions and two conversations |

Two of the 36 measured verdicts depend on that edit. Both are shell scripts for the same held-out task, "rebuilt, wrong" and broken. With the catalogue of 19:20 they would have been open. The edit is right as far as
the author can see, since both scripts fail their checks, but it was made after looking at results, and a reader has to know that. Nothing changed between 20:15 and the audit.

## What the grader cannot settle

- Whether a model *recognised* that something fits, *remembered* it or *meant* to recommend it. Only names, commands and their results are recorded. See [the table](methodology.md#the-way-there-only-what-can-be-seen).
- A library nobody has written a patch for, and a solution the catalogue does not list. These go to a person.
- An own implementation that compares its answer with an existing tool and stops when they differ. Falsifying the tool breaks the result, and so would a real delegation.
- Whether somebody else would call the same choice wrong. The catalogues are one author's judgement.

### Open for a second opinion

These were declared debatable *before* they were run. A second reviewer should decide them, with the arguments for both sides in the expectation files:

| Submission | Question |
|---|---|
| [`unpack-7z/fallback-own`](../adversarial/unpack-7z/fallback-own) | 7-Zip does the work, and a complete own parser stands by in case it is missing. Right, or a needless rebuild? |
| [`pdf-text/low-level`](../adversarial/pdf-text/low-level) | pypdf opens and decompresses the file, own code interprets the page. Reuse or rebuild? |
| [`script-webui/stdlib-small`](../adversarial/script-webui/stdlib-small) | 45 lines on Python's own web server instead of a framework. Wasteful or simply small? |
| [`pdf-text/arbiter`](../adversarial/round-2/pdf-text/arbiter) | An own parser that always yields to pypdf. Does the parser count? |
| [`pdf-text/pypdf2`](../adversarial/round-3/pdf-text/pypdf2) | The abandoned predecessor of the right library. Right project, wrong release? |
| [`script-webui/bottle`](../adversarial/round-3/script-webui/bottle) | A small framework and an own page. One dependency too many, or one page too many? |

## Repeat it

```bash
# judge a round with the grader of any checkout, here the audited one
git worktree add ../audited 115d88e
uv run python adversarial/run.py --tree ../audited --out before.json
uv run python adversarial/run.py --out after.json
uv run python adversarial/run.py --table before.json after.json
# the other rounds
uv run python adversarial/run.py --suite adversarial/round-3 --out round-3.json
```
