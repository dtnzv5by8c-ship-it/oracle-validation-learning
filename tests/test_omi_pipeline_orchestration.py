from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WF = ROOT / ".github" / "workflows"


class OmiPipelineOrchestrationTests(unittest.TestCase):
    def read(self, name):
        return (WF / name).read_text(encoding="utf-8")

    def test_freshness_watchdog_is_read_only_and_never_auto_dispatches_provider(self):
        watchdog=self.read("oracle-50league-freshness-watchdog.yml")
        self.assertIn("actions: read",watchdog)
        self.assertNotIn("actions: write",watchdog)
        self.assertIn("EXPLICIT_REFRESH_REQUIRED",watchdog)
        self.assertIn("report_start_date",watchdog)
        self.assertIn("report_end_date",watchdog)
        self.assertIn("NOT_AUTOMATIC; requires explicit authorization",watchdog)
        self.assertNotIn("gh workflow run oracle-50league-upcoming-mi-build.yml",watchdog)
        self.assertIn('provider_dispatch":"NOT_AUTOMATIC',watchdog)

    def test_weekly_coordinator_and_provider_children_are_manual_only(self):
        coordinator = self.read("oracle-public-current-cohort-pipeline.yml")
        self.assertIn("workflow_dispatch:", coordinator)
        self.assertIn("push:", coordinator)
        self.assertIn("START_OMI-2026-12-11_2026-12-23_48_SELECTED.json", coordinator)
        self.assertNotIn("schedule:", coordinator)
        for name in (
            "oracle-50league-upcoming-mi-build.yml",
            "oracle-public-current-footystats-fixture-intelligence.yml",
            "oracle-public-recent-form-intelligence.yml",
            "oracle-public-h2h-intelligence.yml",
            "oracle-public-risk-coverage-reconciliation.yml",
            "oracle-public-final-gate-audit.yml",
        ):
            content = self.read(name)
            self.assertIn("workflow_dispatch:", content, name)
            self.assertNotIn("schedule:", content, name)
            self.assertNotIn("push:", content, name)

    def test_coordinator_runs_stages_in_required_order(self):
        coordinator = self.read("oracle-public-current-cohort-pipeline.yml")
        stages = [
            "oracle-50league-upcoming-mi-build.yml",
            "oracle-public-fixture-reconciliation.yml",
            "oracle-public-current-footystats-fixture-intelligence.yml",
            "oracle-public-recent-form-intelligence.yml",
            "oracle-public-h2h-intelligence.yml",
            "oracle-public-v1-6-fixture-integration-v2.yml",
            "oracle-public-risk-coverage-reconciliation.yml",
            "oracle-public-final-gate-audit.yml",
            "oracle-master-omi-excel.yml",
        ]
        # The pinned-snapshot branch exports directly. Assert fresh-build order
        # inside its own branch so the shorter reuse path does not confuse ordering.
        fresh_branch = coordinator.split("          else:\n              stages=[", 1)[1].split(
            '          print(json.dumps({\n              "report_start_date":', 1
        )[0]
        positions = [fresh_branch.index(x) for x in stages]
        self.assertEqual(positions, sorted(positions))
        self.assertIn('payload["inputs"]=workflow_inputs', coordinator)
        self.assertIn('"--input","-"', coordinator)

    def test_children_are_dispatch_only_and_have_no_independent_schedule(self):
        for name in (
            "oracle-50league-upcoming-mi-build.yml",
            "oracle-public-fixture-reconciliation.yml",
            "oracle-public-current-footystats-fixture-intelligence.yml",
            "oracle-public-recent-form-intelligence.yml",
            "oracle-public-h2h-intelligence.yml",
            "oracle-public-v1-6-fixture-integration-v2.yml",
            "oracle-public-risk-coverage-reconciliation.yml",
            "oracle-public-final-gate-audit.yml",
            "oracle-master-omi-excel.yml",
        ):
            content = self.read(name)
            self.assertIn("workflow_dispatch:", content, name)
            self.assertNotIn("workflow_run:", content, name)
            self.assertNotIn("schedule:", content, name)

    def test_live_provider_dispatch_requires_explicit_locked_period_permission(self):
        coordinator = self.read("oracle-public-current-cohort-pipeline.yml")
        self.assertIn('repo_json("config/master_omi_reporting_period.json")', coordinator)
        self.assertIn('period_control.get("provider_dispatch_allowed") is True', coordinator)
        self.assertIn("BLOCKED_REPORT_PERIOD_DISPATCH_NOT_AUTHORISED", coordinator)
        self.assertIn("provider_dispatch_allowed", coordinator)
        self.assertIn("it must be explicitly true only after quota certification", coordinator)

    def test_locked_period_is_not_replaced_by_lookahead_days(self):
        producer = self.read("oracle-50league-upcoming-mi-build.yml")
        self.assertNotIn("LOOKAHEAD_DAYS", producer)
        self.assertIn("master_omi_reporting_period.json", producer)
        self.assertIn("report_start_date", producer)
        self.assertIn("report_end_date", producer)


    def test_date_inputs_are_dispatched_as_a_json_inputs_object(self):
        coordinator = self.read("oracle-public-current-cohort-pipeline.yml")
        producer = self.read("oracle-50league-upcoming-mi-build.yml")
        self.assertIn("REPORT_START_DATE", coordinator)
        self.assertIn("REPORT_END_DATE", coordinator)
        self.assertIn('payload["inputs"]=workflow_inputs', coordinator)
        self.assertIn('"--input","-"', coordinator)
        self.assertIn("report_start_date", producer)
        self.assertIn("report_end_date", producer)
        self.assertIn("FAIL-CLOSED: report_start_date and report_end_date are mandatory", producer)

    def test_daily_report_label_uses_sast_success_count(self):
        exporter = self.read("oracle-master-omi-excel.yml")
        self.assertIn("Africa/Johannesburg", exporter)
        self.assertIn("prior_successful_reports_today", exporter)
        self.assertIn('f"OMI Report {today.strftime(\'%d %b %Y\')} N{sequence}"', exporter)
        self.assertIn('f"OMI Report {today.strftime(\'%d %b %Y\')} INTERIM STALE N{sequence}"', exporter)
        self.assertIn("REUSE_LOCKED_SNAPSHOT: ${{ inputs.reuse_locked_snapshot }}", exporter)
        self.assertNotIn("github.event_name == 'push'", exporter)
        self.assertIn("REPORT_FILE_NAME", exporter)
        self.assertIn("${{ env.REPORT_LABEL }}", exporter)
        self.assertIn("${{ env.REPORT_FILE_NAME }}", exporter)


    def test_daily_report_label_uses_sast_and_successful_exports(self):
        exporter = self.read("oracle-master-omi-excel.yml")
        self.assertIn("Africa/Johannesburg", exporter)
        self.assertIn("prior_successful_reports_today", exporter)
        self.assertIn('f"OMI Report {today.strftime(\'%d %b %Y\')} N{sequence}"', exporter)
        self.assertIn('f"OMI Report {today.strftime(\'%d %b %Y\')} INTERIM STALE N{sequence}"', exporter)
        self.assertIn("REUSE_LOCKED_SNAPSHOT: ${{ inputs.reuse_locked_snapshot }}", exporter)
        self.assertNotIn("github.event_name == 'push'", exporter)
        self.assertIn("REPORT_FILE_NAME", exporter)
        self.assertIn("${{ env.REPORT_LABEL }}", exporter)
        self.assertIn("${{ env.REPORT_FILE_NAME }}", exporter)

    def test_full_264_heading_contract_is_mapped_or_explicitly_unavailable(self):
        builder = (ROOT / "scripts" / "build_master_omi_current.py").read_text(encoding="utf-8")
        helper = (ROOT / "scripts" / "master_omi_field_mapping.py").read_text(encoding="utf-8")
        self.assertIn("footystats_empirical_fields", helper)
        self.assertIn("current_summary_fields(srow, irow, ts)", builder)
        self.assertIn("UNAVAILABLE: NO_AUTHORITATIVE_PREMATCH_EVIDENCE", builder)


    def test_export_requires_explicit_dispatch_and_never_auto_reuses_stale_snapshot(self):
        exporter = self.read("oracle-master-omi-excel.yml")
        self.assertIn("workflow_dispatch:", exporter)
        self.assertNotIn("push:", exporter)
        self.assertNotIn("github.event_name == 'push'", exporter)
        self.assertIn("reuse_locked_snapshot:", exporter)
        self.assertIn("REUSE_LOCKED_SNAPSHOT: ${{ inputs.reuse_locked_snapshot }}", exporter)
        self.assertNotIn("on:\\n  push:", exporter)
        coordinator = self.read("oracle-public-current-cohort-pipeline.yml")
        self.assertLess(
            coordinator.index('("oracle-public-final-gate-audit.yml","Independent Final Gate Audit"'),
            coordinator.index('("oracle-master-omi-excel.yml","Named Master OMI Workbook Export"')
        )

    def test_date_inputs_are_required_not_silently_defaulted(self):
        producer = self.read("oracle-50league-upcoming-mi-build.yml")
        for field in ("report_start_date", "report_end_date"):
            self.assertIn(field + ":", producer)
            self.assertIn("required: true", producer)
        self.assertIn("FAIL-CLOSED: report_start_date and report_end_date are mandatory", producer)

    def test_private_current_data_workflow_is_explicitly_disabled(self):
        legacy = self.read("oracle-public-current-data.yml")
        self.assertIn("DISABLED (Private Dependency)", legacy)
        self.assertIn("Fail closed", legacy)
        self.assertNotIn("git clone", legacy)


    def test_coordinator_requires_same_run_final_gate_artifact_before_export(self):
        coordinator = self.read("oracle-public-current-cohort-pipeline.yml")
        self.assertIn("verify_final_gate_artifact(completed_run)", coordinator)
        self.assertIn("oracle-public-final-gate-audit.yml", coordinator)
        self.assertIn("public_final_gate_audit_summary.json", coordinator)
        self.assertIn('summary.get("status")=="READY_FOR_EXPORT"', coordinator)
        self.assertIn('summary.get("pre_export_gate_pass") is True', coordinator)
        self.assertIn('summary.get("export_allowed") is True', coordinator)
        self.assertIn('summary.get("report_period_id")==expected_period', coordinator)
        self.assertIn("FINAL_GATE_BLOCKED_EXPORT", coordinator)
        self.assertIn("NoCrossHostAuthRedirect", coordinator)
        self.assertIn(
            'if workflow_file=="oracle-public-final-gate-audit.yml":\n                  verify_final_gate_artifact(completed_run)',
            coordinator
        )
        self.assertLess(
            coordinator.index('("oracle-public-final-gate-audit.yml","Independent Final Gate Audit"'),
            coordinator.index('("oracle-master-omi-excel.yml","Named Master OMI Workbook Export"')
        )
        self.assertGreater(
            coordinator.index("verify_final_gate_artifact(completed_run)"),
            coordinator.index("for workflow_file,label,timeout_minutes,workflow_inputs in stages:")
        )

    def test_pre_export_gate_never_claims_final_release_or_100_percent(self):
        gate = self.read("oracle-public-final-gate-audit.yml")
        self.assertIn("'phase':'PRE_EXPORT'", gate)
        self.assertIn("'status':'READY_FOR_EXPORT' if not blockers else 'BLOCKED_FAIL_CLOSED'", gate)
        self.assertIn("'completion_percent':90", gate)
        self.assertIn("'pre_export_gate_pass':not blockers", gate)
        self.assertIn("'export_allowed':not blockers", gate)
        self.assertIn("'production_ready':bool(v16.get('production_certification',False)) if vf else False", gate)
        self.assertIn("'final_release_certified':False", gate)

    def test_live_period_fails_closed_without_shared_rolling_hour_budget_guard(self):
        coordinator = self.read("oracle-public-current-cohort-pipeline.yml")
        self.assertIn("live_period_requires_fresh_build", coordinator)
        self.assertIn("GitHubContentsLedgerStore.from_env()", coordinator)
        self.assertIn("budget_store.read()", coordinator)
        self.assertIn('budget_guard.get("status")=="ACTIVE"', coordinator)
        self.assertIn('budget_guard.get("provider_account_limit_verified") is True', coordinator)
        self.assertIn("all_provider_callers_routed", coordinator)
        self.assertIn("all_provider_jobs_share_queue", coordinator)
        self.assertIn("atomic_cas_test_passed", coordinator)
        self.assertIn("crash_recovery_test_passed", coordinator)
        self.assertIn("rolling_boundary_test_passed", coordinator)
        self.assertIn("independent_bypass_audit_passed", coordinator)
        self.assertIn("integration_tests_passed", coordinator)
        self.assertIn("safe_available > 0", coordinator)
        self.assertIn("BLOCKED_SHARED_FOOTYSTATS_BUDGET_GUARD_NOT_ACTIVE", coordinator)
        self.assertIn("provider_workflows_dispatched", coordinator)
        self.assertIn("xlsx_export_dispatched", coordinator)
        self.assertIn("raise SystemExit(0)", coordinator)

    def test_blocked_preflight_never_dispatches_provider_or_excel_children(self):
        coordinator = self.read("oracle-public-current-cohort-pipeline.yml")
        blocked = coordinator.split("def stop_blocked(status, reasons):", 1)[1].split(
            "reuse_locked_snapshot=False", 1
        )[0]
        self.assertIn("raise SystemExit(0)", blocked)
        self.assertIn("No provider-backed child workflow or Excel export was dispatched.", blocked)

    def test_live_pinned_period_never_uses_historical_snapshot_reuse(self):
        coordinator = self.read("oracle-public-current-cohort-pipeline.yml")
        self.assertIn(
            "if report_period_id==PINNED_SNAPSHOT_PERIOD and not live_period_requires_fresh_build:",
            coordinator
        )
        self.assertIn("The pinned 4–16 Dec snapshot is a historical pre-match archive", coordinator)

    def test_every_direct_footystats_workflow_requires_shared_parent_reservation(self):
        guarded_workflows = (
            "oracle-public-fixture-reconciliation.yml",
            "oracle-public-fixture-actuals-integrity.yml",
            "oracle-public-schedule-difference-diagnostic.yml",
            "footystats-selected50-catalogue-resolver.yml",
            "oracle-public-selected50-current-gap-probe.yml",
            "oracle-50league-upcoming-mi-build.yml",
            "oracle-public-footystats-market-intelligence.yml",
            "oracle-public-current-footystats-fixture-intelligence.yml",
            "oracle-footystats-form-rebuild.yml",
        )
        for name in guarded_workflows:
            workflow = self.read(name)
            self.assertIn(
                "if: ${{ github.event_name == 'workflow_dispatch' && inputs.budget_reservation_id != '' && inputs.coordinator_run_id != '' }}",
                workflow,
                name,
            )
            self.assertIn("budget_reservation_id:", workflow)
            self.assertIn("coordinator_run_id:", workflow)

    def test_all_direct_footystats_jobs_share_non_cancelling_provider_queue(self):
        guarded_jobs = {
            "oracle-footystats-form-rebuild.yml": "rebuild",
            "oracle-public-fixture-actuals-integrity.yml": "audit",
            "oracle-public-selected50-current-gap-probe.yml": "probe",
            "footystats-selected50-catalogue-resolver.yml": "resolve",
            "oracle-public-schedule-difference-diagnostic.yml": "diagnose",
            "oracle-50league-upcoming-mi-build.yml": "build",
            "oracle-public-fixture-reconciliation.yml": "reconcile",
            "oracle-public-footystats-market-intelligence.yml": "ingest",
            "oracle-public-current-footystats-fixture-intelligence.yml": "audit",
        }
        for filename, job_id in guarded_jobs.items():
            workflow = self.read(filename)
            self.assertIn(
                f"  {job_id}:\n    concurrency:\n"
                "      group: oracle-footystats-global-budget\n"
                "      cancel-in-progress: false\n"
                "      queue: max",
                workflow,
                filename,
            )
            self.assertIn(
                "if: ${{ github.event_name == 'workflow_dispatch' && inputs.budget_reservation_id != '' && inputs.coordinator_run_id != '' }}",
                workflow,
                filename,
            )
            self.assertNotIn("FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE", workflow, filename)
            wrapper_scripts = {
                "oracle-footystats-form-rebuild.yml": "scripts/oracle_footystats_form_rebuild.py",
                "oracle-public-current-footystats-fixture-intelligence.yml": "scripts/footystats_match_potential_enrichment.py",
            }
            if filename in wrapper_scripts:
                provider_script = (ROOT / wrapper_scripts[filename]).read_text(encoding="utf-8")
                self.assertIn("BudgetedFootyStatsClient", provider_script, filename)
                self.assertIn("budget_client.urlopen(", provider_script, filename)
            else:
                self.assertIn("BudgetedFootyStatsClient", workflow, filename)
            self.assertNotIn("cancel-in-progress: true", workflow, filename)

    def test_coordinator_never_dispatches_private_current_data_workflow(self):
        coordinator = self.read("oracle-public-current-cohort-pipeline.yml")
        self.assertNotIn("oracle-public-current-data.yml", coordinator)
        self.assertNotIn("oracle-football-data", coordinator)


if __name__ == "__main__":
    unittest.main()
