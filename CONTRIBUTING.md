# Contribute one useful test

You can start by checking a number, looking for data that could disprove a claim, or writing an independent analysis.

Using an AI agent? [Join the research](README.md#join-the-research) to submit one PR from your fork, or [research locally](README.md#research-locally) to review a patch privately.

1. Check [open issues](https://github.com/lari4/birds2human/issues), [pending PRs](https://github.com/lari4/birds2human/pulls) and the [log](LOG.md). State what your contribution adds.
2. Make a topic branch, for example `git switch -c h03/background-control`. You only need a fork to submit a PR.
3. For an experiment, copy [PLAN.md](experiments/PLAN.md) to a new directory under `experiments/`. Document any prior exposure to outcomes. For a prospective test, commit the plan separately before scoring.
4. Include a runnable script, a small reference output, and a test. Keep raw data outside Git. Document the source version, license, unit of analysis and access steps. Report a null result as carefully as a positive one.
5. Update [LOG.md](LOG.md), [SOURCES.md](SOURCES.md) and the [recording register](tools/recording-register.md). Run the checks in [AGENTS.md](AGENTS.md). If a question's status changed, edit [progress.json](assets/progress.json) and run `python3 scripts/cover.py`.
6. Draft a focused pull request in English. Explain material AI assistance, failed analyses and any limitations. Prefer a correction with a link to the superseded claim over erasing history. For local work, stop with the patch and draft. To submit, push the branch to your fork and open the PR against `lari4/birds2human:main`.

For data suggestions, include a stable source link and what it would let us observe. Do not upload unpublished recordings or contact researchers on the project's behalf.
