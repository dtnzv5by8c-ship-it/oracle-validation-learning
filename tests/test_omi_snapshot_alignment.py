import hashlib
import unittest

from scripts.validate_omi_snapshot_contract import validate_snapshot_alignment


def fixture_csv(ids=("101", "102")):
    rows = ["fixture_id,date,kickoff_utc,home_team,away_team"]
    for i, fid in enumerate(ids):
        day = 29 + i
        rows.append(f"{fid},2026-11-{day:02d},2026-12-0{1+i}T12:00:00+00:00,Home{i},Away{i}")
    return ("\n".join(rows) + "\n").encode("utf-8")


def build_summary(raw, ids, period_id="OMI-2026-11-27_2026-12-02", generated="2026-11-29T03:16:26Z"):
    return {
        "source_generated_utc": generated,
        "rolling_spine_sha256": hashlib.sha256(raw).hexdigest(),
        "fixture_id_set_sha256": hashlib.sha256("\n".join(sorted(ids)).encode("utf-8")).hexdigest(),
        "report_period_id": period_id,
        "window_start": "2026-11-27",
        "window_end": "2026-12-02",
        "governed_fixture_rows": len(ids),
        "unique_provider_fixture_ids": len(ids),
    }


class SnapshotAlignmentTests(unittest.TestCase):
    def setUp(self):
        self.raw = fixture_csv()
        self.ids = ["101", "102"]
        self.manifest = {
            "report_period_status": "LOCKED",
            "report_period_id": "OMI-2026-11-27_2026-12-02",
            "window_start": "2026-11-27",
            "window_end": "2026-12-02",
            "generated_utc": "2026-11-29T03:16:26Z",
            "fixture_rows": 2,
            "unique_provider_fixture_ids": 2,
        }
        self.recon = build_summary(self.raw, self.ids)
        self.mi = build_summary(self.raw, self.ids)

    def test_exact_same_snapshot_passes(self):
        result = validate_snapshot_alignment(self.raw, self.manifest, self.recon, self.mi)
        self.assertEqual(result["governed_fixture_rows"], 2)
        self.assertEqual(result["report_period_id"], self.manifest["report_period_id"])

    def test_stale_reconciliation_generation_fails(self):
        stale = dict(self.recon, source_generated_utc="2026-11-29T02:00:00Z")
        with self.assertRaisesRegex(ValueError, "source generation"):
            validate_snapshot_alignment(self.raw, self.manifest, stale, self.mi)

    def test_stale_fixture_row_count_fails(self):
        stale = dict(self.recon, governed_fixture_rows=182)
        with self.assertRaisesRegex(ValueError, "fixture row count"):
            validate_snapshot_alignment(self.raw, self.manifest, stale, self.mi)

    def test_wrong_spine_hash_fails(self):
        stale = dict(self.mi, rolling_spine_sha256="0" * 64)
        with self.assertRaisesRegex(ValueError, "rolling-spine SHA"):
            validate_snapshot_alignment(self.raw, self.manifest, self.recon, stale)

    def test_wrong_fixture_id_set_hash_fails(self):
        stale = dict(self.mi, fixture_id_set_sha256="0" * 64)
        with self.assertRaisesRegex(ValueError, "Fixture-ID set SHA"):
            validate_snapshot_alignment(self.raw, self.manifest, self.recon, stale)

    def test_wrong_period_fails(self):
        stale = dict(self.recon, report_period_id="OMI-WRONG")
        with self.assertRaisesRegex(ValueError, "report period"):
            validate_snapshot_alignment(self.raw, self.manifest, stale, self.mi)

    def test_duplicate_fixture_ids_fail(self):
        raw = fixture_csv(("101", "101"))
        with self.assertRaisesRegex(ValueError, "duplicate Fixture IDs"):
            validate_snapshot_alignment(raw, self.manifest, self.recon, self.mi)

    def test_fixture_outside_locked_period_fails(self):
        raw = b"fixture_id,date,kickoff_utc,home_team,away_team\n101,2026-12-03,2026-12-03T12:00:00Z,H,A\n"
        manifest = dict(self.manifest, fixture_rows=1, unique_provider_fixture_ids=1)
        summary = build_summary(raw, ["101"])
        with self.assertRaisesRegex(ValueError, "outside locked period"):
            validate_snapshot_alignment(raw, manifest, summary, summary)

    def test_unlocked_period_fails(self):
        manifest = dict(self.manifest, report_period_status="DRAFT")
        with self.assertRaisesRegex(ValueError, "not LOCKED"):
            validate_snapshot_alignment(self.raw, manifest, self.recon, self.mi)


if __name__ == "__main__":
    unittest.main()
