#!/usr/bin/env python3
"""A10, post hoc · Tie each playback file to its source bird and compare listeners.

Reads two committed files and no archive: the nested listing (nested.json) and
the per-male mean latencies that B05 stored (../h01_mate_test/reference.json).
It applies the name code given in the archive's help.txt,

    <familiarity>_<bird that emits the call>_<call type>_<id>.wav

to the listener folders, checks the five conditions of PLAN.md for the male
listeners, and builds the one exploratory table the plan describes. The rank
column and the `recording_order` section were added after the table was seen:
the section asks how well one fixed order of the six females' recordings, with
no role for the pair bond, reproduces each male's ranking. Exploratory
throughout: the outcomes were read before. Revised on 2027-01-02 after a
review: condition 3 is reported as written and for the male folders, and the
mate rule is scored on the same pairs as the fitted order.

    python3 -I experiments/h01_stimulus_names/cross.py
"""

import argparse
import collections
import itertools
import json
import random
import re
import sys
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
ROLE = {"m": "mate", "f": "familiar", "uf": "unfamiliar"}
NAME = re.compile(r"^(m|f|uf)_(fem|mal)(\d+)_([a-z]+)_([A-Za-z0-9_]+)\.wav$")
FOLDER = re.compile(r"^(male|female)(\d+)$")
TARGET = "stack"
TRIALS = ("trial1", "trial2")


def natural(label):
    return (int("".join(ch for ch in label if ch.isdigit()) or -1), label)


def parse(nested):
    """Apply the name code. Returns (stimuli, unparsed audio members)."""
    stimuli, unparsed = [], []
    for archive, entry in sorted(nested["archives"].items()):
        for member in entry["members"]:
            path = PurePosixPath(member["path"])
            if member["type"] != "file" or path.suffix.lower() != ".wav":
                continue
            folder = FOLDER.match(path.parts[0])
            name = NAME.match(path.name)
            expected = {"male": "fem", "female": "mal"}.get(folder.group(1)) if folder else None
            if not folder or not name or name.group(2) != expected:
                unparsed.append(f"{archive}::{member['path']}")
                continue
            stimuli.append({
                "listener": folder.group(1) + folder.group(2),
                "listener_sex": folder.group(1),
                "role": ROLE[name.group(1)],
                "source": {"fem": "female", "mal": "male"}[name.group(2)] + name.group(3),
                "call": name.group(4),
                "id": name.group(5),
                "bytes": member["bytes"],
                "direct": len(path.parts) == 2,
            })
    return stimuli, unparsed


def rank(means):
    """Rank of each category by mean latency, 1 is fastest. Ties share the lower rank."""
    return {cat: 1 + sum(other < value for other in means.values()) for cat, value in means.items()}


def triads(assignment, ranks, trial):
    """Per male: his three source females ordered from fastest to slowest, and his mate."""
    out = {}
    for male, roles in assignment.items():
        r = ranks.get((trial, male))
        if r is None or not all(roles.values()) or len(set(r.values())) != 3:
            continue
        out[male] = {"order": [roles[role] for role in sorted(r, key=r.get)], "mate": roles["mate"]}
    return out


def agree(order, triad):
    """Pairs of one male's ranking that a fixed order of females reproduces (0 to 3)."""
    pos = [order.index(f) for f in triad]
    return (pos[0] < pos[1]) + (pos[0] < pos[2]) + (pos[1] < pos[2])


def best_orders(females, data):
    scored = [(sum(agree(order, t["order"]) for t in data.values()), order) for order in itertools.permutations(females)]
    top = max(score for score, _ in scored)
    return top, [order for score, order in scored if score == top]


def recording_order(assignment, ranks, simulations=0, seed=20270102):
    """Fit one order of recordings on a trial and read the other trial with it."""
    data = {trial: triads(assignment, ranks, trial) for trial in TRIALS}
    females = sorted({f for d in data.values() for t in d.values() for f in t["order"]}, key=natural)
    result = {"females": females, "pairs_per_trial": {t: 3 * len(d) for t, d in data.items()}, "fits": {}}
    # Added after a review: the mate rule on the pairs it does order, for a like-for-like comparison.
    result["mate_rule_on_mate_pairs"] = {
        trial: {"pairs": 2 * len(d), "mate_faster": sum(2 - t["order"].index(t["mate"]) for t in d.values())}
        for trial, d in data.items()
    }
    for fit_on, read_on in (TRIALS, TRIALS[::-1]):
        top, orders = best_orders(females, data[fit_on])
        held = [sum(agree(o, t["order"]) for t in data[read_on].values()) for o in orders]
        firsts = [sum(min(t["order"], key=o.index) == t["order"][0] for t in data[read_on].values()) for o in orders]
        same_winner = [sum(min(t["order"], key=o.index) == t["mate"] for t in data[read_on].values()) for o in orders]
        mate_pairs = [sum((o.index(t["mate"]) < o.index(f)) == (t["order"].index(t["mate"]) < t["order"].index(f))
                          for t in data[read_on].values() for f in t["order"] if f != t["mate"]) for o in orders]
        clash, mate_won = [], []
        for o in orders:
            pairs = [(male, f) for male, t in data[read_on].items() for f in t["order"]
                     if f != t["mate"] and o.index(f) < o.index(t["mate"])]
            clash.append(len(pairs))
            mate_won.append(sum(data[read_on][male]["order"].index(data[read_on][male]["mate"])
                                < data[read_on][male]["order"].index(f) for male, f in pairs))
        result["fits"][f"fit_{fit_on}_read_{read_on}"] = {
            "pairs_reproduced_where_fitted": top,
            "orders_with_that_score": len(orders),
            "one_such_order": list(orders[0]),
            "pairs_reproduced_in_other_trial": {"min": min(held), "max": max(held)},
            "fastest_female_predicted_in_other_trial": {"min": min(firsts), "max": max(firsts), "males": len(data[read_on])},
            "pairs_where_order_puts_another_female_before_the_mate": {"min": min(clash), "max": max(clash)},
            "of_those_mate_faster_in_other_trial": {"min": min(mate_won), "max": max(mate_won)},
            "males_where_order_and_mate_rule_name_the_same_fastest": {"min": min(same_winner), "max": max(same_winner)},
            "mate_pairs_reproduced_in_other_trial": {"min": min(mate_pairs), "max": max(mate_pairs),
                                                     "pairs": 2 * len(data[read_on])},
        }
    if simulations:
        rng = random.Random(seed)
        observed = {k: v["pairs_reproduced_where_fitted"] for k, v in result["fits"].items()}
        hits = dict.fromkeys(observed, 0)
        for _ in range(simulations):
            fake = {trial: {male: {"order": rng.sample(t["order"], 3), "mate": t["mate"]} for male, t in d.items()}
                    for trial, d in data.items()}
            for fit_on, read_on in (TRIALS, TRIALS[::-1]):
                key = f"fit_{fit_on}_read_{read_on}"
                hits[key] += best_orders(females, fake[fit_on])[0] >= observed[key]
        result["chance_reference"] = {
            "simulations": simulations, "seed": seed,
            "null": "each male's three females in random order, independently in each trial",
            "share_with_fit_at_least_as_good": {k: round(v / simulations, 4) for k, v in hits.items()},
        }
    return result


def build(nested, scores, simulations=0):
    stimuli, unparsed = parse(nested)
    males = [s for s in stimuli if s["listener_sex"] == "male"]
    listeners = sorted({s["listener"] for s in males}, key=natural)
    sources, per_cell = {}, collections.Counter()
    for s in males:
        per_cell[(s["listener"], s["role"], s["source"], s["call"])] += 1
        if s["call"] == TARGET:
            sources.setdefault(s["listener"], {}).setdefault(s["role"], set()).add(s["source"])
    assignment = {
        male: {role: sorted(birds)[0] if len(birds) == 1 else None for role, birds in sorted(roles.items())}
        for male, roles in sources.items()
    }
    complete = all(
        set(assignment.get(male, {})) == set(ROLE.values()) and all(assignment[male].values())
        for male in listeners
    )
    mate_is_partner = all(
        assignment[male].get("mate") == "female" + male[len("male"):] for male in listeners if male in assignment
    )
    male_unparsed = [u for u in unparsed if PurePosixPath(u.split("::")[1]).parts[0].startswith("male")]
    stack_unparsed = [u for u in unparsed if TARGET in PurePosixPath(u.split("::")[1]).name.lower()]
    conditions = {
        "2_one_rule_parses_every_audio_member": "pass" if not unparsed else "fail",
        "2_for_male_listener_folders": "pass" if males and not male_unparsed else "fail",
        "3_source_for_every_stack_file": "pass" if any(s["call"] == TARGET for s in stimuli) and not stack_unparsed else "fail",
        "3_for_male_listener_folders": "pass" if any(s["call"] == TARGET for s in males) and not male_unparsed else "fail",
        "4_three_sources_for_each_male": "pass" if len(listeners) == 6 and complete and mate_is_partner else "fail",
        "5_constant_files_per_source_and_call": "pass" if set(per_cell.values()) == {3} else "fail",
    }
    exemplars = {}
    for s in males:
        if s["call"] == TARGET:
            exemplars.setdefault(s["source"], {}).setdefault(s["listener"], set()).add((s["id"], s["bytes"]))
    same = {
        female: {
            "listeners": len(by_listener),
            "ids": sorted({i for pairs in by_listener.values() for i, _ in pairs}),
            "same_ids_and_sizes_for_all": len({frozenset(pairs) for pairs in by_listener.values()}) == 1,
        }
        for female, by_listener in sorted(exemplars.items(), key=lambda kv: natural(kv[0]))
    }
    other_sources = {}
    for s in males:
        stack_source = assignment.get(s["listener"], {}).get(s["role"])
        if s["call"] != TARGET and stack_source and s["source"] != stack_source:
            other_sources.setdefault(s["listener"], {}).setdefault(s["role"], {})[s["call"]] = s["source"]

    table, summary = {}, {t: {"mate_pairs": 0, "mate_fastest": 0, "other_pairs": 0, "other_fastest": 0} for t in TRIALS}
    ranks = {}
    for trial in TRIALS:
        for row in scores["trials"][trial]["per_male"]:
            ranks[(trial, row["id"])] = rank(row["mean_latency"])
    for male in listeners:
        for role, female in assignment.get(male, {}).items():
            if not female:
                continue
            entry = {"listener": male, "role": role}
            for trial in TRIALS:
                r = ranks.get((trial, male))
                entry[trial] = None if r is None else {"rank": r[role], "fastest": r[role] == 1}
                if r is not None:
                    key = "mate" if role == "mate" else "other"
                    summary[trial][f"{key}_pairs"] += 1
                    summary[trial][f"{key}_fastest"] += r[role] == 1
            table.setdefault(female, []).append(entry)
    order = {"mate": 0, "familiar": 1, "unfamiliar": 2}
    table = {
        female: sorted(rows, key=lambda e: (order[e["role"]], natural(e["listener"])))
        for female, rows in sorted(table.items(), key=lambda kv: natural(kv[0]))
    }
    for trial in TRIALS:
        shared = [rows for rows in table.values() if len(rows) >= 2]
        summary[trial]["females_with_two_or_more_listeners"] = len(shared)
        summary[trial]["fastest_for_all_her_listeners"] = sum(all(e[trial] and e[trial]["fastest"] for e in rows) for rows in shared)
        summary[trial]["fastest_for_none"] = sum(not any(e[trial] and e[trial]["fastest"] for e in rows) for rows in shared)
        summary[trial]["fastest_for_mate_only"] = sum(
            all((e[trial] and e[trial]["fastest"]) == (e["role"] == "mate") for e in rows) for rows in shared
        )
    return {
        "run": "A10",
        "recording_order": recording_order(assignment, ranks, simulations=simulations),
        "post_hoc": "name code applied to the nested listing; exploratory table from B05 means",
        "name_code": "<familiarity>_<bird that emits the call>_<call type>_<id>.wav",
        "help_text": nested.get("text", {}),
        "audio_members": {"parsed": len(stimuli), "unparsed": len(unparsed), "unparsed_in_male_folders": len(male_unparsed),
                          "unparsed_named_for_stack_calls": len(stack_unparsed),
                          "unparsed_folders": sorted({"/".join(PurePosixPath(u.split("::")[1]).parts[:1]) for u in unparsed})},
        "conditions_post_hoc": conditions,
        "male_listeners": listeners,
        "stack_sources": assignment,
        "sources_that_differ_for_other_call_types": other_sources,
        "stack_exemplars": same,
        "table": table,
        "summary": summary,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--nested", type=Path, default=HERE / "nested.json")
    parser.add_argument("--scores", type=Path, default=HERE.parent / "h01_mate_test" / "reference.json")
    parser.add_argument("--simulations", type=int, default=2000)
    args = parser.parse_args(argv)
    result = build(json.loads(args.nested.read_text(encoding="utf-8")), json.loads(args.scores.read_text(encoding="utf-8")),
                   simulations=args.simulations)
    sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
