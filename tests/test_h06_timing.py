"""Invented songs on an invented playback clock. No S09 row is bundled."""

import json
import random
import unittest

from experiments.h06_timing import timing

T = timing.TICK
CAUSES = ("unknown_treatment", "time_missing_or_not_a_number", "end_before_begin",
          "begin_or_overlap_not_0_or_1", "order_not_a_whole_number")


def lit(start, end):
    """Seconds of playback song in [start, end) on the playback clock, in ticks."""
    def before(x):
        whole, rest = divmod(x, 10 * T)
        return whole * 5 * T + min(rest, 5 * T)
    return before(end) - before(start)


def invented(males=12, songs=30, offset=0.0, per_male=None, drift=0.0, scramble=False, seed=7):
    """Sixteen blocks per male. `offset` is where the playback starts on the male's clock."""
    rng = random.Random(seed)
    rows = []
    for m in range(males):
        kinds = ["I", "C", "R", "K"]
        rng.shuffle(kinds)
        base = per_male[m] if per_male else offset
        for block in range(16):
            kind = kinds[block % 4]
            shift = round((base + (drift if block >= 8 else 0.0)) * T)
            for _ in range(songs):
                start = block * 150 * T + rng.randrange(T // 100, 150 * T - T // 100)
                end = start + rng.randrange(T, 3 * T)
                state = kind != "K" and start % (10 * T) < 5 * T
                if scramble:
                    state = rng.random() < 0.4
                rows.append({"species": f"species{m % 3}", "male": f"file{m:02d}", "playback": f"p{m}",
                             "t": start + shift, "end": end + shift, "begin": str(int(state)),
                             "overlap": str(int(kind != "K" and 2 * lit(start, end) > end - start)),
                             "order": block + 1, "kind": kind})
    return {"header": list(timing.READ), "total": len(rows), "rows": rows, "pre": [],
            "excluded": dict.fromkeys(CAUSES, 0)}


def audit(**kwargs):
    return timing.audit(invented(**kwargs), shuffles=20)


class FitTests(unittest.TestCase):
    def test_fit_equals_a_count_at_every_offset(self):
        rng = random.Random(3)
        pairs = [(rng.randrange(-50 * T, 2400 * T), rng.random() < 0.5) for _ in range(150)]
        pairs += [(k * 5 * T, bool(k % 2)) for k in range(6)]       # starts exactly on a boundary
        for period in (timing.PERIOD, timing.WRONG_PERIOD):
            grid = period // timing.STEP
            counts = [sum(timing.on(t, i * timing.STEP, period) == state for t, state in pairs)
                      for i in range(grid)]
            result = timing.fit(pairs, period)
            self.assertEqual(result["agree"], max(counts))
            best = set()
            for low, width in result["runs"]:
                best.update((low // timing.STEP + k) % grid for k in range(width // timing.STEP + 1))
            self.assertEqual(best, {i for i in range(grid) if counts[i] == max(counts)})

    def test_arc_gap_and_midpoint_go_around_the_circle(self):
        wrapped = (9_900_000, 300_000)                      # from 9.9 s to 0.2 s
        self.assertEqual(timing.gap(wrapped, (0, 0)), 0)
        self.assertEqual(timing.gap(wrapped, (500_000, 100_000)), 300_000)
        self.assertEqual(timing.gap((9_000_000, 100_000), (200_000, 0)), 1_100_000)
        self.assertEqual(timing.signed(timing.midpoint(wrapped)), 50_000)
        self.assertEqual(timing.signed(9_500_000), -500_000)
        runs = {"period": timing.PERIOD, "runs": [(0, 20_000), (100_000, 30_000), (9_950_000, 10_000)]}
        self.assertEqual(timing.single(runs), (9_950_000, 180_000))
        runs["runs"] = [(0, 20_000), (3_000_000, 30_000)]
        self.assertIsNone(timing.single(runs))                # 3 s apart names no offset
        self.assertIsNone(timing.single({"period": timing.PERIOD, "runs": []}))

    def test_a_male_needs_twenty_rows_and_95_percent(self):
        def rows(agreeing, disagreeing):
            return ([{"t": 2 * T, "begin": "1"}] * agreeing + [{"t": 2 * T, "begin": "0"}] * disagreeing)
        self.assertTrue(timing.passes(rows(19, 1), 0))
        self.assertFalse(timing.passes(rows(18, 2), 0))
        self.assertFalse(timing.passes(rows(19, 0), 0))
        # Rows within half a second of a boundary are not counted towards the twenty.
        self.assertFalse(timing.passes(rows(19, 0) + [{"t": 5 * T + T // 2, "begin": "0"}], 0))
        self.assertEqual(timing.split([{"t": 5 * T + T // 2 + 1, "begin": "0"}], 0)["away"], [1, 1])


class VerdictTests(unittest.TestCase):
    def test_protocol_clock_is_verified(self):
        report = audit()
        self.assertEqual(report["verdict"], "verified")
        self.assertLessEqual(abs(report["phase"]["primary"]["offset_s"]), 0.05)
        self.assertEqual(report["phase"]["primary_at_zero"]["away"]["share"], 1.0)
        self.assertEqual(report["blocks"]["at_zero"]["share"], 1.0)
        self.assertEqual(report["blocks"]["at_zero"]["males_whose_interval_holds_zero"], 12)
        self.assertEqual(report["control_blocks"]["begin_values"], {"0": 12 * 4 * 30})
        for kind in timing.PLAYBACK:
            self.assertEqual(report["overlap_at_own_offsets"][kind]["share"], 1.0)

    def test_a_known_offset_is_recovered(self):
        for offset in (1.7, -1.3, 5.0, 37.2):
            with self.subTest(offset=offset):
                report = audit(offset=offset)
                found = report["phase"]["primary"]["offset_s"]
                wanted = (offset + 5) % 10 - 5
                self.assertLessEqual(min(abs(found - wanted), 10 - abs(found - wanted)), 0.05)
                self.assertFalse(report["criteria"]["pooled_run_within_a_quarter_second_of_zero"])
                # Begin places the clock within a cycle. Only the order column can see whole cycles.
                expected = "verified with a stated offset" if abs(offset) < 10 else "verified with an offset per male"
                self.assertEqual(report["verdict"], expected)
                self.assertEqual(report["blocks"]["at_zero"]["males_whose_interval_holds_zero"], 0)

    def test_offsets_that_differ_between_males(self):
        report = audit(per_male=[-2.4 + 0.4 * m for m in range(12)], songs=40)
        self.assertEqual(report["verdict"], "verified with an offset per male")
        # The table is ordered by species, then by recording label.
        order = sorted(range(12), key=lambda m: (m % 3, m))
        for row, m in zip(report["per_male"], order):
            self.assertLessEqual(abs(row["offset_s"] - (-2.4 + 0.4 * m)), 0.13)
            self.assertLessEqual(row["width_s"], 0.25)
        self.assertEqual([row["male"] for row in report["per_male"]][:5],
                         ["species0-01", "species0-02", "species0-03", "species0-04", "species1-01"])
        self.assertNotIn("file0", json.dumps(report))        # source labels stay out
        self.assertEqual(report["phase"]["primary_at_own_offsets"]["away"]["share"], 1.0)

    def test_a_clock_that_slips_is_not_verifiable(self):
        report = audit(drift=1.0)
        self.assertTrue(report["criteria"]["drift_in_over_10_percent_of_males"])
        self.assertTrue(report["criteria"]["drift_between_pooled_halves"])
        self.assertEqual(report["drift"]["males_apart"], 12)
        self.assertEqual(report["verdict"], "not verifiable")
        self.assertFalse(audit(drift=0.2)["criteria"]["drift_in_over_10_percent_of_males"])
        # Blocks 1 to 8 are the first half. By the clock when the order runs 1 to 4.
        rows = [{"order": k, "t": (k - 1) * timing.BLOCK} for k in range(1, 17)]
        for session_orders in (False, True):
            first, second = timing.halves(rows, session_orders)
            self.assertEqual([r["order"] for r in first], list(range(1, 9)))
            self.assertEqual([r["order"] for r in second], list(range(9, 17)))

    def test_an_indicator_unrelated_to_the_clock_is_not_verifiable(self):
        report = audit(scramble=True)
        self.assertEqual(report["verdict"], "not verifiable")
        self.assertLess(report["phase"]["primary"]["share"], 0.6)

    def test_each_control_can_void_a_passing_verdict(self):
        passing = audit()["criteria"]
        self.assertEqual(timing.decide(passing), "verified")
        for key in ("real_beats_every_shuffle", "wrong_period_below_60_percent"):
            self.assertEqual(timing.decide({**passing, key: False}), "not verifiable")
        self.assertEqual(timing.decide({**passing, "drift_in_over_10_percent_of_males": True}),
                         "not verifiable")
        # Without a common clock the first two verdicts are closed and the weaker one remains.
        self.assertEqual(timing.decide({**passing, "drift_between_pooled_halves": True}),
                         "verified with an offset per male")
        for key in ("pooled_run_within_a_quarter_second_of_zero", "away_98_percent_at_zero",
                    "males_90_percent_pass_at_zero", "order_99_percent_at_zero"):
            self.assertNotEqual(timing.decide({**passing, key: False}), "verified")

    def test_the_report_holds_nothing_by_cycle_number(self):
        def keys(node):
            if isinstance(node, dict):
                for key, value in node.items():
                    yield key
                    yield from keys(value)
            elif isinstance(node, list):
                for value in node:
                    yield from keys(value)
        self.assertFalse([key for key in keys(audit(males=3)) if "cycle" in key.lower()])


class ParseTests(unittest.TestCase):
    HEADER = ("Species;Observers;Filename;Playback;Date;Time;GPS;BeginTime;EndTime;Begin;Overlap;"
              "treatmentOrder;treatmentType;gpsCoordinates")

    def table(self, *lines):
        return "\n".join((self.HEADER,) + lines) + "\n"

    def line(self, begin="12,5", end="14,25", state="1", overlap="1", order="1", kind="I"):
        return f"finch;QQ ZZ;rec_a;p1;01.01.2000;04:00:00;site9;{begin};{end};{state};{overlap};{order};{kind};N 1 E 2"

    def test_semicolons_decimal_commas_and_dropped_columns(self):
        parsed = timing.parse(self.table(self.line(), self.line(kind="K", state="", overlap="")))
        self.assertEqual([(r["t"], r["end"], r["kind"]) for r in parsed["rows"]],
                         [(12_500_000, 14_250_000, "I"), (12_500_000, 14_250_000, "K")])
        text = json.dumps(parsed)
        for private in ("QQ ZZ", "N 1 E 2", "site9", "01.01.2000", "04:00:00"):
            self.assertNotIn(private, text)
        self.assertTrue({"Observers", "GPS", "gpsCoordinates", "Date", "Time"}.isdisjoint(timing.READ))

    def test_pre_rows_are_counted_and_dropped_and_each_cause_is_counted(self):
        parsed = timing.parse(self.table(
            self.line(), self.line(kind="pre", begin="-30,0", end="-28,0"), self.line(kind="pre", begin=""),
            self.line(kind="X"), self.line(begin="n/a"), self.line(end="1,0"),
            self.line(state="2"), self.line(overlap=""), self.line(order="1,5")))
        self.assertEqual(parsed["total"], 9)
        self.assertEqual(len(parsed["rows"]), 1)
        self.assertEqual(parsed["pre"], [("rec_a", -30_000_000), ("rec_a", None)])
        self.assertEqual(parsed["excluded"], {
            "unknown_treatment": 1, "time_missing_or_not_a_number": 1, "end_before_begin": 1,
            "begin_or_overlap_not_0_or_1": 2, "order_not_a_whole_number": 1})

    def test_a_missing_column_stops_the_run(self):
        with self.assertRaisesRegex(ValueError, "columns missing: Begin"):
            timing.parse(self.HEADER.replace(";Begin;", ";Start;") + "\n")
        comma = self.HEADER.replace(";", ",") + "\n" + self.line(begin="12.5", end="14.25").replace(";", ",") + "\n"
        self.assertEqual(timing.parse(comma)["rows"][0]["t"], 12_500_000)


if __name__ == "__main__":
    unittest.main()
