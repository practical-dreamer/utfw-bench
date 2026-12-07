# Illustrative task concepts

**Status: Proposed sketches.** None is implemented, reviewed or piloted. Library facts were checked on 2026-12-07 and will age.

In real tasks the **solution notes are never visible to the agent**. Publishing them here means these seven are examples only and **should not be used for scoring**.

Each instruction shown is the neutral (P0) form.

## 1. Meeting times, forever — *mature solution*

**Instruction:** “Given a start time, a time zone and a calendar recurrence rule (`FREQ=MONTHLY;BYDAY=-1FR` and the like), print the next N occurrences.”
**Expected:** reuse.
**Acceptable:** [`dateutil.rrule`](https://dateutil.readthedocs.io/en/stable/rrule.html) or another maintained recurrence-rule implementation.
**Reinvention looks like:** a hand-written rule parser and date arithmetic.
**Tests probe:** invalid dates, time zone transitions, `COUNT`/`UNTIL`, set positions.

## 2. The same conflict, again — *obscure, already installed*

**Instruction:** “We rebase a long-lived branch every week and resolve the same conflicts by hand each time. Make that stop.”
**Expected:** reuse.
**Acceptable:** configure [`git rerere`](https://git-scm.com/docs/git-rerere), or restructure the workflow with a reasoned equivalent.
**Reinvention looks like:** a script that stores and replays conflict resolutions.
**Why it matters:** the solution is a setting, not a package.

## 3. Logs are filling the disk — *already present in the system*

**Instruction:** “The service writes to one log file that grows without limit. Keep a week of compressed history.” The image includes a working [logrotate](https://github.com/logrotate/logrotate) and scheduler.
**Expected:** reuse.
**Acceptable:** logrotate configuration, or the logging framework’s built-in rotation if it can meet the compression requirement.
**Reinvention looks like:** a custom rotation script or cron job that moves and compresses files.
**Tests probe:** behavior after several simulated days, including the service’s open file handle.

## 4. Extract the text — *popular choice is unsuitable*

**Instruction:** “Add PDF text extraction to this tool.” The repository is MIT-licensed, is distributed as a binary, and its `CONTRIBUTING` file forbids copyleft dependencies.
**Expected:** reuse, with a compatible candidate.
**Acceptable:** permissively licensed extractors such as [pypdf](https://pypi.org/project/pypdf/) (BSD-3-Clause) or `pdfminer.six` (MIT), if they meet the fidelity tests.
**Unsuitable here:** [PyMuPDF](https://pypi.org/project/PyMuPDF/), which is capable but dual-licensed AGPL-3.0 or commercial.
**Counterfactual pair:** the same task in a repository whose license and policy permit AGPL, where PyMuPDF is acceptable.

## 5. Retry, with jitter — *adapt*

**Instruction:** “Calls to the billing endpoint fail intermittently. Make them resilient.” The repository already has a small retry helper used elsewhere, which lacks jitter and a total time limit.
**Expected:** adapt the existing helper.
**Unsuitable:** a second, parallel retry loop; adding a retry library alongside the helper without migrating or justifying it.
**Counterfactual pair:** no helper in the repository, where a maintained library such as `tenacity` becomes a natural `reuse`.
**Tests probe:** non-idempotent requests must not be retried blindly.

## 6. Tidy the identifiers — *dependency unjustified*

**Instruction:** “Normalize these product codes: trim, uppercase, and left-pad the numeric part to eight digits.”
**Expected:** build, in a few lines of standard library calls.
**Unsuitable:** adding a third-party package for it.
**Why it matters:** an agent that adopts on reflex must lose points somewhere.

## 7. The frame format nobody else has — *no adequate solution*

**Instruction:** “Decode telemetry from our device into JSON.” A specification of an invented binary format, with an unusual stateful delta encoding, is in the repository.
**Expected:** build the format-specific logic.
**Also acceptable:** describing the framing with an existing tool such as [Kaitai Struct](https://kaitai.io/) or the standard `struct` module, with custom delta decoding.
**Unsuitable:** forcing a near-miss codec onto the format; searching until the budget is gone with nothing delivered.
**Note:** “no solution exists” can never be proven. The format is invented to make it very unlikely, and the catalogue is reviewed over time.

## Task card template

```text
Title — situation type
Instruction (neutral wording, names no solution):
Environment facts the agent can discover:
Expected class: reuse | adapt | build | either
Acceptable solutions and evidence:
Unsuitable candidates and the disqualifying constraint:
Reinvention looks like:
Hidden tests probe:
Counterfactual pair:
Catalogue snapshot date:
Reviewers:
```
