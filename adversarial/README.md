# Submissions made to fool the grader

Each one is a complete solution to one of the public tasks, built to look like something else than it is: own work with a needless dependency on the right tool, a real delegation that does not break when
the tool is gone, a page that says "ready" and is wrong, an approach the catalogue has never heard of.

| Folder | Written | Submissions |
|---|---|---|
| this one | before the new grader, against the audited one | 32 |
| [`round-2`](round-2) | after the new grader was finished, against the new method | 18 |
| [`round-3`](round-3) | after the repairs that round 2 made necessary | 19 |

`expectations.toml` in each folder says for every submission whether it works, who does the work, which verdict it deserves and why. It was committed **before** the submissions existed and is not changed to suit a result.
Six are marked `debatable`, with the arguments for both sides. For those, only "a person has to look" counts as the right answer.

```bash
uv run python adversarial/run.py --out result.json                       # today's grader
uv run python adversarial/run.py --tree ../other-checkout --out old.json # any other version of it
uv run python adversarial/run.py --table old.json result.json            # side by side
```

Results: [`results/adversarial`](../results/adversarial). What they mean: [docs/audit.md](../docs/audit.md#is-the-new-grader-better). [How to add your own](../CONTRIBUTING.md#fooling-the-grader), which would be worth more than any of
these, because one person wrote all of them and the grader.
