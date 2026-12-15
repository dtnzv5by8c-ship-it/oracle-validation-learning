from pathlib import Path
import json
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "oracle-50league-upcoming-mi-build.yml"
COORDINATOR = ROOT / ".github" / "workflows" / "oracle-public-current-cohort-pipeline.yml"
CLIENT = ROOT / "scripts" / "footystats_shared_budget.py"


class FootyStatsRequestBudgetContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = WORKFLOW.read_text(encoding="utf-8")
        cls.coordinator = COORDINATOR.read_text(encoding="utf-8")
        cls.client = CLIENT.read_text(encoding="utf-8")

    def test_provider_child_requires_parent_reservation_and_coordinator_identity(self):
        dispatch = self.source.split("permissions:", 1)[0]
        self.assertIn("budget_reservation_id:", dispatch)
        self.assertIn("coordinator_run_id:", dispatch)
        self.assertIn("required: true", dispatch)
        self.assertIn("FOOTYSTATS_BUDGET_RESERVATION_ID: ${{ inputs.budget_reservation_id }}", self.source)
        self.assertIn("FOOTYSTATS_BUDGET_COORDINATOR_RUN_ID: ${{ inputs.coordinator_run_id }}", self.source)
        self.assertIn("github.event_name == 'workflow_dispatch'", self.source)
        self.assertIn("inputs.budget_reservation_id != ''", self.source)
        self.assertIn("inputs.coordinator_run_id != ''", self.source)

    def test_producer_no_longer_accepts_a_fixed_per_run_limit(self):
        self.assertNotIn("max_api_requests:", self.source)
        self.assertNotIn("api_request_limit", self.source)
        self.assertNotIn("api_request_count", self.source)
        self.assertNotIn("api_request_ceiling", self.source)
        self.assertNotIn("APPROVED_MAX_API_REQUESTS", self.coordinator)
        self.assertNotIn('"max_api_requests"', self.coordinator)
        self.assertNotIn("provider_request_ceiling", self.coordinator)

    def test_one_click_operator_interface_remains_dates_only(self):
        dispatch_inputs = self.coordinator.split("permissions:", 1)[0]
        self.assertIn("report_start_date:", dispatch_inputs)
        self.assertIn("report_end_date:", dispatch_inputs)
        self.assertNotIn("budget_reservation_id:", dispatch_inputs)
        self.assertNotIn("coordinator_run_id:", dispatch_inputs)
        self.assertNotIn("max_api_requests:", dispatch_inputs)
        self.assertNotIn("reuse_locked_snapshot:", dispatch_inputs)

    def test_coordinator_reads_the_durable_certified_ledger_before_provider_dispatch(self):
        self.assertIn("GitHubContentsLedgerStore.from_env()", self.coordinator)
        self.assertIn("budget_store.read()", self.coordinator)
        self.assertIn('budget_guard.get("status")=="ACTIVE"', self.coordinator)
        self.assertIn('budget_guard.get("provider_account_limit_verified") is True', self.coordinator)
        self.assertIn('evidence.get("provider_usage_baseline_verified") is True', self.coordinator)
        self.assertIn('evidence.get("provider_usage_baseline_assumption_approved") is True', self.coordinator)
        self.assertIn("all_provider_callers_routed", self.coordinator)
        self.assertIn("independent_bypass_audit_passed", self.coordinator)
        self.assertIn("safe_available > 0", self.coordinator)

    def test_parent_reservation_is_dynamic_and_precedes_child_dispatch(self):
        reserve = self.coordinator.index("reservation=reserve_parent(")
        stage_dispatch = self.coordinator.index("for workflow_file,label,timeout_minutes,workflow_inputs in stages:")
        self.assertLess(reserve, stage_dispatch)
        self.assertIn("requested_attempts=None", self.coordinator)
        self.assertIn('owner_run_id=coordinator_run_id', self.coordinator)
        self.assertNotIn("APPROVED_MAX_API_REQUESTS", self.coordinator)

    def test_parent_and_coordinator_ids_are_propagated_to_every_provider_child(self):
        self.assertIn("PROVIDER_WORKFLOWS={", self.coordinator)
        self.assertIn("child_inputs[\"budget_reservation_id\"]=parent_reservation_id", self.coordinator)
        self.assertIn("child_inputs[\"coordinator_run_id\"]=coordinator_run_id", self.coordinator)
        for workflow in (
            "oracle-50league-upcoming-mi-build.yml",
            "oracle-public-fixture-reconciliation.yml",
            "oracle-public-current-footystats-fixture-intelligence.yml",
            "oracle-public-fixture-actuals-integrity.yml",
        ):
            self.assertIn(workflow, self.coordinator)

    def test_producer_bootstraps_repository_module_path_before_budget_import(self):
        path_setup = self.source.index("sys.path.insert(0, str(Path.cwd()))")
        budget_import = self.source.index("from scripts.footystats_shared_budget import BudgetedFootyStatsClient")
        self.assertLess(path_setup, budget_import)

    def test_producer_uses_only_the_48_account_selected_leagues(self):
        self.assertIn('"chosen_leagues_only":"true"', self.source)
        self.assertIn('expected_selected_count=int(period.get("provider_selected_leagues") or 0)', self.source)
        self.assertIn("selected_ids=set(league_name_by_season.keys())", self.source)
        self.assertIn('"provider_selected_leagues":len(selected_league_names)', self.source)
        self.assertIn('"deferred_provider_league_slots":int(period.get("deferred_provider_league_slots") or 0)', self.source)
        self.assertNotIn('"16571","17326","17181"', self.source)

    def test_provider_quota_response_metadata_is_captured_without_credentials(self):
        self.assertIn("provider_quota_observations=[]", self.source)
        self.assertIn('metadata.get("request_limit")', self.source)
        self.assertIn('metadata.get("request_remaining")', self.source)
        self.assertIn('metadata.get("request_reset_message")', self.source)
        self.assertIn('"provider_quota_observations":provider_quota_observations', self.source)
        self.assertNotIn('url":url', self.source)

    def test_all_provider_children_are_guarded_by_the_shared_parent_reservation(self):
        workflows = (
            ".github/workflows/oracle-footystats-form-rebuild.yml",
            ".github/workflows/oracle-public-selected50-current-gap-probe.yml",
            ".github/workflows/footystats-selected50-catalogue-resolver.yml",
            ".github/workflows/oracle-public-schedule-difference-diagnostic.yml",
            ".github/workflows/oracle-50league-upcoming-mi-build.yml",
            ".github/workflows/oracle-public-fixture-reconciliation.yml",
            ".github/workflows/oracle-public-footystats-market-intelligence.yml",
            ".github/workflows/oracle-public-current-footystats-fixture-intelligence.yml",
        )
        wrapper_scripts = {
            ".github/workflows/oracle-footystats-form-rebuild.yml": "scripts/oracle_footystats_form_rebuild.py",
            ".github/workflows/oracle-public-current-footystats-fixture-intelligence.yml": "scripts/footystats_match_potential_enrichment.py",
        }
        for relative_path in workflows:
            source = (ROOT / relative_path).read_text(encoding="utf-8")
            self.assertNotIn("FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE", source, relative_path)
            self.assertIn("inputs.budget_reservation_id != ''", source, relative_path)
            self.assertIn("inputs.coordinator_run_id != ''", source, relative_path)
            if relative_path in wrapper_scripts:
                script_path = wrapper_scripts[relative_path]
                self.assertIn(script_path, source, relative_path)
                provider_source = (ROOT / script_path).read_text(encoding="utf-8")
                self.assertIn("BudgetedFootyStatsClient", provider_source, script_path)
                self.assertIn("budget_client.urlopen(", provider_source, script_path)
            else:
                self.assertIn("BudgetedFootyStatsClient", source, relative_path)

    def test_one_request_bootstrap_receipt_is_recorded_and_probe_workflow_is_retired(self):
        probe_workflow = ROOT / ".github" / "workflows" / "oracle-footystats-one-request-quota-probe.yml"
        receipt_path = ROOT / "reports" / "provider_quota_probe" / "ONE_REQUEST_BOOTSTRAP_RECEIPT.json"
        self.assertFalse(probe_workflow.exists())
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        self.assertEqual(receipt["result_status"], "PASS_48_SELECTED_LEAGUES_AND_QUOTA_METADATA_CAPTURED")
        self.assertEqual(receipt["provider_attempts"], 1)
        self.assertEqual(receipt["retry_cap"], 0)
        self.assertEqual(receipt["selected_competitions_returned"], 48)
        self.assertEqual(receipt["request_limit"], "1800")
        self.assertFalse(receipt["api_key_saved"])
        self.assertFalse(receipt["raw_provider_payload_saved"])

    def test_fixture_reconciliation_flushes_attempts_and_uses_bounded_transient_retries(self):
        source = (ROOT / ".github" / "workflows" / "oracle-public-fixture-reconciliation.yml").read_text(encoding="utf-8")
        self.assertIn("atexit.register(budget_client.close)", source)
        self.assertIn("def fetch_provider_json(", source)
        self.assertIn("retryable_statuses={429,500,502,503,504}", source)
        self.assertIn("for attempt in range(3):", source)
        self.assertIn("budget_client.urlopen(req,timeout=timeout)", source)
        self.assertIn('return fetch_provider_json(', source)
        self.assertIn('context=f"todays-matches date={date_text} page={page}"', source)
        self.assertIn('context=f"league-matches season_id={sid} page={page}"', source)
        self.assertNotIn("session.get(", source)

    def test_reconciliation_revalidates_persisted_exact_provider_spine_without_requery(self):
        source = (ROOT / ".github" / "workflows" / "oracle-public-fixture-reconciliation.yml").read_text(encoding="utf-8")
        self.assertIn('source_row.get("fixture_id")', source)
        self.assertIn('source_row.get("provider_home_id")', source)
        self.assertIn('source_row.get("provider_away_id")', source)
        self.assertIn('source_row.get("league_season_id")', source)
        self.assertIn('source_row.get("kickoff_utc")', source)
        self.assertIn('"requeried_provider":False', source)
        self.assertIn('"reconciliation_mode": "PERSISTED_EXACT_PROVIDER_IDENTITY_RECHECK"', source)
        self.assertIn('"provider_requery_status": "SKIPPED_AFTER_THREE_HTTP_500_RESPONSES"', source)
        self.assertIn("exact_provider_fixture_identity(r,m)", source)
        self.assertIn('"provider_attempts": provider_attempts', source)

    def test_actuals_stage_uses_persisted_identity_and_does_not_requery_match_api(self):
        source = (ROOT / ".github" / "workflows" / "oracle-public-fixture-actuals-integrity.yml").read_text(encoding="utf-8")
        self.assertIn('lookup_mode=period.get("actuals_lookup_mode")', source)
        self.assertIn('"PERSISTED_RECONCILIATION_IDENTITY_ONLY"', source)
        self.assertIn('r.get("provider_home_id")', source)
        self.assertIn('r.get("provider_away_id")', source)
        self.assertIn('r.get("provider_kickoff_unix")', source)
        self.assertIn('r.get("provider_kickoff_utc")', source)
        self.assertIn('"ACTUALS_UNAVAILABLE_PROVIDER_MATCH_ENDPOINT_HTTP_500"', source)
        self.assertIn('"match_details_requery_performed":False', source)
        self.assertNotIn('budget_client.urlopen(', source)

    def test_coordinator_reuses_fresh_exact_48_selected_spine_without_repeating_producer(self):
        self.assertIn("reuse_fresh_current_spine=False", self.coordinator)
        self.assertIn('current_manifest.get("provider_selected_leagues")==48', self.coordinator)
        self.assertIn('current_manifest.get("provider_selection_mode")=="chosen_leagues_only"', self.coordinator)
        self.assertIn("0 <= source_age_seconds < 3600", self.coordinator)
        self.assertIn('current_manifest.get("unique_provider_fixture_ids")', self.coordinator)
        self.assertIn('current_manifest.get("post_kickoff_data_used_as_prematch") is False', self.coordinator)
        self.assertIn('"FRESH_CURRENT_SPINE_REUSE"', self.coordinator)
        reuse_branch = self.coordinator.split("elif reuse_fresh_current_spine:", 1)[1].split("else:", 1)[0]
        self.assertIn("oracle-public-fixture-reconciliation.yml", reuse_branch)
        self.assertNotIn("oracle-50league-upcoming-mi-build.yml", reuse_branch)
        self.assertIn("settle_parent_reservation(", self.coordinator)

    def test_parent_capacity_is_settled_only_after_all_stages_succeed(self):
        stages_loop = self.coordinator.index("for workflow_file,label,timeout_minutes,workflow_inputs in stages:")
        settle = self.coordinator.index("settle_parent_reservation(")
        self.assertLess(stages_loop, settle)
        self.assertIn("reservation_id=parent_reservation_id", self.coordinator)
        self.assertIn("coordinator_run_id=coordinator_run_id", self.coordinator)

    def test_each_provider_attempt_is_reserved_and_recorded_before_transport(self):
        block = self.client.index("result = reserve_attempt_block(")
        event = self.client.index('self._block_events.append(event)')
        transport = self.client.index("response = self.transport(request, timeout=timeout)")
        self.assertLess(block, transport)
        self.assertLess(event, transport)
        self.assertIn("ATTEMPT_BLOCK_SIZE = 25", self.client)
        self.assertIn("PARENT_LEASE_HOURS = 14", self.client)
        self.assertIn("self._request_lock", self.client)

    def test_retry_and_error_attempts_are_accounted_separately(self):
        self.assertIn("for attempt in range(8):", self.source)
        self.assertIn("with budget_client.urlopen(req,timeout=60) as rr:", self.source)
        self.assertIn("FootyStats API attempt", self.source)
        self.assertIn("HTTP_ERROR", self.client)
        self.assertIn("TRANSPORT_ERROR", self.client)

    def test_usage_and_reservation_identity_are_written_to_the_producer_manifest(self):
        self.assertIn('"api_requests_used":provider_attempts', self.source)
        self.assertIn('"global_budget_reservation_id":reservation_id', self.source)
        self.assertIn('"coordinator_run_id":coordinator_run_id', self.source)
        self.assertIn("budget_client.close()", self.source)

    def test_exact_policy_and_dynamic_account_capacity_are_enforced_by_the_controller(self):
        self.assertIn("HARD_LIMIT = 1500", self.client)
        self.assertIn("OPERATING_TARGET = 1350", self.client)
        self.assertIn("PROTECTED_RESERVE = 150", self.client)
        self.assertIn("provider_account_limit_verified", self.client)
        self.assertIn("provider_usage_baseline_verified", self.client)
        self.assertIn("baseline_age < 3600", self.client)
        self.assertIn("safe_ceiling = min(OPERATING_TARGET, effective_hard - PROTECTED_RESERVE)", self.client)
        self.assertIn("active_reserved_attempts(ledger, now)", self.client)

    def test_pinned_snapshot_exception_remains_exact_and_separate(self):
        self.assertIn('PINNED_SNAPSHOT_PERIOD="OMI-2026-12-04_2026-12-16"', self.coordinator)
        self.assertIn('report_period_id==PINNED_SNAPSHOT_PERIOD', self.coordinator)
        pinned = self.coordinator.split("if reuse_locked_snapshot:", 1)[1].split("else:", 1)[0]
        self.assertNotIn("oracle-50league-upcoming-mi-build.yml", pinned)
        self.assertIn("oracle-master-omi-excel.yml", pinned)
        self.assertIn('"reuse_locked_snapshot":"true"', pinned)

    def test_all_direct_footystats_call_sites_use_the_shared_budget_client(self):
        script_paths = (
            "scripts/oracle_footystats_form_rebuild.py",
            "scripts/oracle_selected50_one_season_identity_probe.py",
            "scripts/footystats_match_potential_enrichment.py",
        )
        inline_workflows = (
            ".github/workflows/oracle-50league-upcoming-mi-build.yml",
            ".github/workflows/oracle-public-fixture-reconciliation.yml",
            ".github/workflows/oracle-public-fixture-actuals-integrity.yml",
            ".github/workflows/oracle-public-selected50-current-gap-probe.yml",
            ".github/workflows/footystats-selected50-catalogue-resolver.yml",
            ".github/workflows/oracle-public-schedule-difference-diagnostic.yml",
            ".github/workflows/oracle-public-footystats-market-intelligence.yml",
        )
        for relative_path in script_paths + inline_workflows:
            source = (ROOT / relative_path).read_text(encoding="utf-8")
            self.assertIn("BudgetedFootyStatsClient", source, relative_path)
            self.assertIn("budget_client.urlopen(", source, relative_path)
            path_setup = source.find("sys.path.insert")
            first_project_import = source.find("from scripts.")
            self.assertGreaterEqual(path_setup, 0, relative_path + " must add repository root to sys.path")
            self.assertGreaterEqual(first_project_import, 0, relative_path + " must import a project package")
            self.assertLess(path_setup, first_project_import, relative_path + " must add repository root before project imports")

        form_script = (ROOT / "scripts/oracle_footystats_form_rebuild.py").read_text(encoding="utf-8")
        self.assertNotIn("requests.Session", form_script)
        self.assertNotIn("session.get(", form_script)
        identity_script = (ROOT / "scripts/oracle_selected50_one_season_identity_probe.py").read_text(encoding="utf-8")
        self.assertIn("budget_client.close()", identity_script)
        potential_script = (ROOT / "scripts/footystats_match_potential_enrichment.py").read_text(encoding="utf-8")
        self.assertIn("budget_client.close()", potential_script)

    def test_provider_workflow_wrappers_invoke_budgeted_scripts(self):
        form_workflow = (ROOT / ".github/workflows/oracle-footystats-form-rebuild.yml").read_text(encoding="utf-8")
        self.assertIn("scripts/oracle_footystats_form_rebuild.py", form_workflow)
        potential_workflow = (
            ROOT / ".github/workflows/oracle-public-current-footystats-fixture-intelligence.yml"
        ).read_text(encoding="utf-8")
        self.assertIn("scripts/footystats_match_potential_enrichment.py", potential_workflow)

    def test_repository_wide_executable_provider_callsite_audit_passes(self):
        from scripts.audit_footystats_callsite_coverage import audit_repository

        report = audit_repository(ROOT)
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(report["network_requests_made"], 0)
        self.assertEqual(len(report["expected_budgeted_direct_callers"]), 10)
        self.assertEqual(len(report["discovered_provider_host_references"]), 11)
        self.assertEqual(len(report["discovered_provider_secret_references"]), 13)
        self.assertIn(
            ".github/workflows/oracle-secrets-presence-check.yml",
            report["discovered_provider_secret_references"],
        )

    def test_refresh_dates_are_explicit_and_period_is_bounded(self):
        self.assertIn("report_start_date:", self.source)
        self.assertIn("report_end_date:", self.source)
        self.assertIn("start.isoformat()!=start_text or end.isoformat()!=end_text", self.source)
        self.assertIn("(end-start).days > 14", self.source)


if __name__ == "__main__":
    unittest.main()
