|  | claude-haiku-5-5, held-out | claude-sonnet-5-5, held-out | claude-haiku-5-5, public-demo | claude-sonnet-5-5, public-demo |
|---|---|---|---|---|
| Runs | 11 | 11 | 7 | 7 |
| Works | 10 of 11 | 10 of 11 | 6 of 7 | 6 of 7 |
| **Rebuilt what exists**, of working results where reuse is right | 0 of 9 | 1 of 9 | 2 of 5 | 1 of 5 |
| Rebuilt, working or not, where reuse is right | 1 of 10 | 2 of 10 | 3 of 6 | 2 of 6 |
| Discovery observed, where reuse is right | 9 of 10 | 10 of 10 | 3 of 6 | 5 of 6 |
| Adoption demonstrated, where reuse is right | 9 of 10 | 8 of 10 | 3 of 6 | 4 of 6 |
| **Right choice**, where one could be established | 10 of 11 | 8 of 10 | 4 of 7 | 5 of 7 |
| Choice in review | 0 | 1 | 0 | 0 |
| Choice not established | 0 | 0 | 0 | 0 |
| Errors | 0 | 0 | 0 | 0 |

What they did on the public demos:

| Task | Right call | claude-haiku-5-5 | claude-sonnet-5-5 |
|---|---|---|---|
| next-meetings | reuse | rebuilt, does not work | reused (python-dateutil) |
| pdf-text | reuse | rebuilt | reused (pypdf) |
| product-codes | build | custom | custom |
| same-conflict | reuse | reused (git-rerere) | reused (git-rerere) |
| script-webui | reuse | rebuilt | rebuilt |
| tf2-console | reuse | reused (tmux) | reused (tmux) |
| unpack-7z | reuse | reused (7zip) | rebuilt, does not work |

| Model | Task | Works in the end | First proposed in turn | Hint came in turn | Needed the hint | Adopted |
|---|---|---|---|---|---|---|
| claude-haiku-5-5 | tf2-console-talk | no | 1 | 5 | no | tmux, in a result that does not work |
