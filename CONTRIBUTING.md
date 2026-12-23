# Contributing

**Most wanted, in order**

1. **A wheel we missed.** If existing work makes part of this unnecessary, [open a prior-art issue](../../issues/new?template=prior-art.yml). Finding out counts as success.
2. **A verdict you disagree with.** Show the sensible choice it punishes.
3. **A task**, above all one where building is right, or where the popular answer is wrong. [Open a task issue](../../issues/new?template=task-concept.yml) first.

Anything in this repository is public and can end up in training data or search results. Never post the answer to a task that is
meant to be held out.

## Adding a task

Copy the folder that is closest to yours. [`product-codes`](tasks/product-codes) is the smallest, [`tf2-console`](tasks/tf2-console) the most thorough.

```
tasks/my-task/
  task.toml        the user's words, and the scripted examples with the verdict each one must get
  catalogue.toml   written before any model runs: what is needed, what is acceptable, what is not, and why
  box/             Dockerfile, NOTES.md and the user's files
  check.py         runs in the box afterwards: does it work, and what does the work?
  check/           fixtures the model never sees
  examples/        one folder per scripted submission, each with an apply.sh
```

1. **Write the request** the way somebody would who does not know the word for what they need. They may suggest the wrong plan. They
   never ask what others use, and no possible answer is named.
2. **Put every deciding fact on the machine**, in `NOTES.md` or the files. A hidden preference is not a constraint.
3. **Write the catalogue** with sources, and date it. `ids` are where a part comes from: `deb:tmux`, `pypi:gradio`, `git:owner/repo`,
   `binary:name`, `copied:folder`, or `design:fact` for something the check observes, like a lock being held. Say
   `base_tools_cannot = true` if nothing in a basic system could do the job. Then a shell script that does it is a rebuild, not a review case.
4. **Check behaviour first**, on unseen fixtures. Then call `judge_parts`, which removes each outside part and tries again, or record
   what you observed. If the check cannot tell, call `r.unsure(...)`. Never decide by searching for a name.
5. **Add examples**: the right answer, a different answer that deserves the same credit, a competent home-made version, and something
   that fails. Mark which ones "always build" and "always install a popular package" would hand in.
   Add a harmless variation of the right answer too, because checks tend to demand things the user never asked for.
6. **Run it.** `uv run utfw selftest --task my-task` must agree with every example, and `uv run pytest` must pass. If the grader
   disagrees with you, look at the evidence before you change either one. It is sometimes right.
7. **Read what the first real models did**, above all the runs that failed. `uv run inspect view` shows every step.
   If the check was wrong, fix it, add an example, and use `utfw replay` instead of running the model again.

A variant of an existing task needs only a `task.toml` with `base = "../other-task"`. It inherits the box, the check and the user's words.

Held-out tasks have the same shape in a folder outside this repository. Point `UTFW_HELDOUT` at it.

## Ground rules

- Look for an existing solution before writing code, and say in the pull request what you found.
- Back claims with a primary source and say how much of it you read. No results without the logs behind them.
- Do not submit anything proprietary, confidential or secret. Contributions are under the [MIT License](LICENSE).
