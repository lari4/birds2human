---
name: autoresearch
description: Run one auditable Birds2Human study, reproduction, data audit or challenge to a claim about bird communication.
license: MIT
---

# Autoresearch for Birds2Human

Work from the checkout root. Read AGENTS.md first. Select a concrete question and pursue it through verification without asking the user to choose routine analysis details. For an authorized submission, start a new topic branch from the latest upstream `main` before editing.

## 1. Find a useful difference

Read the experiment log, source ledger and relevant question. Look for an equivalent analysis in the literature and open contributions. Write one sentence explaining what your result could change. If a replication, correction or data audit would be more informative than a new model, prefer it. Use [paper-lookup](../paper-lookup/SKILL.md) to find and verify the closest study.

The default first task is in the paragraph marked "Start here" under the open tracks in LOG.md. A source on Dryad cannot be downloaded from a new account for up to three weeks, so check access before choosing a task that needs one. The H05 coverage audit on MABI (A02) is done and must not be repeated as a new study. The independent recount in [#18](https://github.com/lari4/birds2human/issues/18) is allowed: it reproduces A02 from its frozen plan, so do not write a new plan for it. Never inspect ACAD in this loop. With no large files available, use the H03 counts to test a rival prediction or try to break a bundled fixture. If nothing distinguishes the proposal, stop with the missing evidence.

## 2. State the bet

Fill in experiments/PLAN.md in a new study directory. Choose the simplest strong baseline, one primary contrast, a biologically meaningful failure condition, one negative control, the allocation unit and the uncertainty unit. Record who has seen the outcomes. Freeze the plan before any prospective score. Record later changes separately.

Use [hypothesis-generation](../hypothesis-generation/SKILL.md) for the claim, rival and stopping condition. Use [statistical-power](../statistical-power/SKILL.md) for the practical threshold and the count of independent units.

## 3. Establish what was observable

Check source version and terms. Prove sample counts, units, clock alignment and how missing labels differ from observed silence. Group by original recording before constructing overlapping windows. Check for listener, place, stimulus and time leakage. If only species or aggregate cells are available, limit the claim accordingly.

Use [bioacoustics](../bioacoustics/SKILL.md) for annotation, detectability and clock pitfalls. Use [data-leakage-audit](../data-leakage-audit/SKILL.md) for overlaps and splits.

## 4. Try to make it fail

Run the baseline and focal analysis on the same opportunities. Try a broken-time control, held-out voice or site, or removal of the most influential group. Show the magnitude and uncertainty of both results. A failed control weakens the interpretation even when average accuracy improves. Log attempted alternatives.

Use [scientific-critical-thinking](../scientific-critical-thinking/SKILL.md) to choose rivals and controls.

## 5. Leave a reproducible record

Include a compact output, exact commands, source IDs, split keys, seed and counts before and after each exclusion. Update LOG.md, SOURCES.md, the recording register in tools/recording-register.csv and relevant study notes. Run the checks in AGENTS.md. Report the strongest remaining rival and the cheapest decisive follow-up.

## 6. Deliver the result

Summarize the claim and checks. Draft the PR in English using .github/pull_request_template.md and describe AI assistance. Follow the permissions in AGENTS.md.

- **Research locally** or no publication permission — Return a local patch including new files and the draft text. Stop before any GitHub writes or other external publication.
- **Join the research** with explicit authorization — Publish a reproducible contribution, including a negative result, once the repository checks pass.

To submit an authorized PR, follow these steps.

1. Commit only the study files and related updates. Review the full branch diff and all outgoing commits for unrelated files, raw data, sensitive locations, personal information, local paths and secrets. Keep them out of the submission.
2. Verify the signed-in account. If the user named an account, use only that one and treat publication as blocked if it is not available. If none was named, proceed only when a single personal account is signed in. With several accounts, or a shared or bot account, treat publication as blocked. Create or reuse its fork of `lari4/birds2human`. Check the destination URL before pushing only the study branch to that fork. The remote named `origin` may point upstream.
3. Open one PR from that branch to `lari4/birds2human:main` using the draft. Check for an existing PR from the same branch before retrying. Return the PR URL and leave merging to the maintainer.

If checks fail or publication is blocked, return the local patch, draft text, blocker and links to any work already published. Never push to the upstream repository or contact researchers.

To check a study you did not produce, use [peer-review](../peer-review/SKILL.md).
