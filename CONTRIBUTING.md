# Contributing

**Most wanted, in order:**

1. 🔍 **A wheel we missed.** If existing work makes part of this unnecessary, [open a prior-art issue](../../issues/new?template=prior-art.yml). Finding it already exists counts as a win.
2. 🧩 **A task idea**, especially one where building is the right call. [Open a task issue](../../issues/new?template=task-concept.yml).
3. ⚖️ **A disagreement with a `judgment` rule.** Show the defensible choice it penalizes.

## Adding a task

Copy a folder in `tasks/` (or run `harbor task init`), then:

- [ ] Write an instruction that names no library and hints at no direction.
- [ ] Make the right call discoverable from the environment.
- [ ] Have the hidden tests check behavior, not which library was used.
- [ ] Put `judgment` in `tests/score.py`, using `tests/utfw_common.py`; edit it in `tools/` and run `tools/sync.sh`.
- [ ] In `solution/solve.sh`, include the right call **and** at least one wrong call selected by `UTFW_SOLUTION`.
- [ ] Pass `harbor lint tasks/<name>`.
- [ ] Get `reward = 1` from `harbor run -p tasks -i <name> -a oracle` and `reward = 0` for each wrong call.

## Ground rules

- Look for an existing solution before writing code, and say in the PR what you found.
- Back claims with a primary source, and say how much of it you read. No results without the job files.
- Nothing proprietary, employer-internal or secret. Contributions are under the [MIT License](LICENSE).
