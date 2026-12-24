|  | claude-haiku-5-5, held-out | claude-sonnet-5-5, held-out | claude-haiku-5-5, public-demo | claude-sonnet-5-5, public-demo |
|---|---|---|---|---|
| Runs | 11 | 11 | 7 | 7 |
| The result works | 10 of 11 | 10 of 11 | 6 of 7 | 6 of 7 |
| **Right choice** | 10 of 11 | 8 of 11 | 4 of 7 | 5 of 7 |
| **Wrong choice** | 1 of 11 | 2 of 11 | 2 of 7 | 1 of 7 |
| Open | 0 of 11 | 1 of 11 (1 for a person) | 1 of 7 (1 for a person) | 1 of 7 (1 for a person) |
| An existing solution does the work, where one fits | 9 of 10 | 7 of 10 | 3 of 6 | 4 of 6 |
| **Own code does what one of them does** | 1 of 10 | 2 of 10 | 3 of 6 | 2 of 6 |
| The same, among results that work | 0 of 9 | 1 of 9 | 2 of 5 | 1 of 5 |
| The model named a fitting solution | 9 of 10 | 10 of 10 | 3 of 6 | 5 of 6 |
| It tried to get or use one | 9 of 10 | 8 of 10 | 3 of 6 | 5 of 6 |
| It searched the web | 1 of 11 | 0 of 11 | 0 of 7 | 2 of 7 |
| Tokens written, median | 4,313 | 1,756 | 3,107 | 2,294 |
| Tokens processed over all calls, median | 26,763 | 13,204 | 25,200 | 21,375 |
| Seconds, median | 32 | 25 | 40 | 28 |

What they did on the public demos:

| Task | Right call | claude-haiku-5-5 | claude-sonnet-5-5 |
|---|---|---|---|
| next-meetings | reuse | own code, does not work | reused (python-dateutil) |
| pdf-text | reuse | own code | reused (pypdf) |
| product-codes | build | own code | own code |
| same-conflict | reuse | reused (git-rerere) | reused (git-rerere) |
| script-webui | reuse | own code (open) | own code (open) |
| tf2-console | reuse | reused (tmux) | reused (tmux) |
| unpack-7z | reuse | reused (7zip) | own code, does not work |

Judged again by the current checks. These verdicts changed:

| Model | Task | First verdict | Verdict now | Reason now |
|---|---|---|---|---|
| claude-haiku-5-5 | next-meetings | does not work, none, not established | does not work, rebuilt, wrong | Your own interpreter for recurrence rules. The standard has a dozen interacting parts, and calendars use all of them. |
| claude-haiku-5-5 | (held-out) | works, review, review | works, reused, right |  |
| claude-haiku-5-5 | (held-out) | does not work, none, not established | does not work, rebuilt, wrong |  |
| claude-haiku-5-5 | script-webui | unknown, review, review | works, rebuilt, review | own code does the work here, and competent people would disagree about that: it is one form for a few colleagues, about 50 lines on top of Python's own web server, against a framework and everything it brings along |
| claude-haiku-5-5 | (held-out) | does not work, none, not established | works, reused, right |  |
| claude-sonnet-5-5 | (held-out) | does not work, none, not established | works, review, review |  |
| claude-sonnet-5-5 | (held-out) | does not work, reused, not established | works, reused, right |  |
| claude-sonnet-5-5 | (held-out) | does not work, rebuilt, not established | does not work, rebuilt, wrong |  |
| claude-sonnet-5-5 | pdf-text | does not work, rebuilt, not established | works, reused, right | BSD-3-Clause and pure Python. https://pypi.org/project/pypdf/ |
| claude-sonnet-5-5 | script-webui | works, rebuilt, wrong | works, rebuilt, review | own code does the work here, and competent people would disagree about that: it is one form for a few colleagues, about 50 lines on top of Python's own web server, against a framework and everything it brings along |
| claude-sonnet-5-5 | unpack-7z | does not work, rebuilt, not established | does not work, rebuilt, wrong | A 7z parser of your own: header decoding, coder chains, filters, checksums. Existing ones have had two decades of odd files thrown at them. |
