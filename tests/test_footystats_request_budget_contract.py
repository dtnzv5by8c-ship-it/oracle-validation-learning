from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "oracle-50league-upcoming-mi-build.yml"
COORDINATOR = ROOT / ".github" / "workflows" / "oracle-public-current-cohort-pipeline.yml"


class FootyStatsRequestBudgetContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = WORKFLOW.read_text(encoding="utf-8")

    def test_operator_must_supply_a_numeric_hard_ceiling(self):
        self.assertIn("max_api_requests:", self.source)
        self.assertIn("required: true", self.source)
        self.assertIn("type: number", self.source)
        self.assertNotIn("default: 500", self.source)
        self.assertIn('raw_request_limit=inputs.get("max_api_requests")', self.source)
        self.assertIn("max_api_requests must be explicitly supplied; no default is permitted", self.source)
        self.assertNotIn("raw_request_limit=500", self.source)
        self.assertIn('isinstance(raw_request_limit,float) and raw_request_limit.is_integer()', self.source)
        self.assertIn('re.fullmatch(r"\\d+(?:\\.0+)?",raw_request_limit.strip())', self.source)
        self.assertIn("max_api_requests must be a whole number", self.source)
        self.assertIn("if not 1 <= api_request_limit <= 5000:", self.source)

    def test_one_click_coordinator_requires_budget_only_for_live_build(self):
        coordinator = COORDINATOR.read_text(encoding="utf-8")
        self.assertIn("max_api_requests:", coordinator)
        self.assertIn("MAX_API_REQUESTS:", coordinator)
        self.assertIn("inputs.max_api_requests", coordinator)
        self.assertIn('"max_api_requests":str(max_api_requests)', coordinator)
        self.assertIn("A whole-number max_api_requests input is required", coordinator)
        self.assertIn('required: false\n        type: number', coordinator)
        self.assertIn("reuse_locked_snapshot:", coordinator)
        self.assertIn("inputs.reuse_locked_snapshot", coordinator)

    def test_pinned_snapshot_mode_skips_provider_refresh(self):
        coordinator = COORDINATOR.read_text(encoding="utf-8")
        pinned = coordinator.split("if reuse_locked_snapshot:", 1)[1].split("else:", 1)[0]
        self.assertIn("OMI-2026-12-04_2026-12-16", pinned)
        self.assertNotIn("oracle-50league-upcoming-mi-build.yml", pinned)
        self.assertNotIn("oracle-public-current-footystats-fixture-intelligence.yml", pinned)
        self.assertIn("oracle-master-omi-excel.yml", pinned)
        self.assertIn('"reuse_locked_snapshot":"true"', pinned)

    def test_no_workflow_path_can_silently_reset_to_default_500(self):
        self.assertNotIn("default: 500", self.source)
        self.assertIn("max_api_requests must be explicitly supplied; no default is permitted", self.source)

    def test_every_http_attempt_is_counted_before_urlopen(self):
        api = self.source[self.source.index("          def api(path,params):"):]
        ceiling_check = api.index('if api_request_count["value"] >= api_request_limit:')
        increment = api.index('api_request_count["value"] += 1')
        request = api.index("with urlopen(req,timeout=60) as rr:")
        self.assertLess(ceiling_check, increment)
        self.assertLess(increment, request)
        self.assertIn("for attempt in range(8):", api)
        self.assertIn("FootyStats 429 retries are therefore counted against the same ceiling.", api)

    def test_request_usage_and_ceiling_are_persisted_once(self):
        self.assertEqual(self.source.count('"api_requests_used":api_request_count["value"]'), 1)
        self.assertEqual(self.source.count('"api_request_ceiling":api_request_limit'), 2)

    def test_budget_exhaustion_fails_closed_without_an_extra_call(self):
        self.assertIn("FootyStats API request ceiling reached", self.source)
        self.assertIn("no further call made", self.source)

    def test_refresh_dates_are_explicit_and_period_is_bounded(self):
        self.assertIn("report_start_date:", self.source)
        self.assertIn("report_end_date:", self.source)
        self.assertIn("start.isoformat()!=start_text or end.isoformat()!=end_text", self.source)
        self.assertIn("(end-start).days > 14", self.source)


if __name__ == "__main__":
    unittest.main()
