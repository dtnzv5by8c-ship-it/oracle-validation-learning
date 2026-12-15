import unittest
from pathlib import Path

import yaml
from yaml.constructor import ConstructorError
from yaml.resolver import BaseResolver


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = {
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


class UniqueKeyLoader(yaml.BaseLoader):
    pass


def construct_unique_mapping(loader, node, deep=False):
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in mapping:
            raise ConstructorError(
                "while constructing a workflow mapping",
                node.start_mark,
                f"duplicate YAML key {key!r}",
                key_node.start_mark,
            )
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


UniqueKeyLoader.add_constructor(
    BaseResolver.DEFAULT_MAPPING_TAG,
    construct_unique_mapping,
)


class FootyStatsProviderWorkflowYAMLTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflows = {}
        for name in WORKFLOWS:
            path = ROOT / ".github" / "workflows" / name
            source = path.read_text(encoding="utf-8")
            parsed = yaml.load(source, Loader=UniqueKeyLoader)
            if not isinstance(parsed, dict):
                raise AssertionError(f"{name} is not a YAML mapping")
            cls.workflows[name] = (source, parsed)

    def test_all_provider_workflows_parse_without_duplicate_yaml_keys(self):
        self.assertEqual(set(self.workflows), set(WORKFLOWS))
        for name, (_, parsed) in self.workflows.items():
            self.assertIn("jobs", parsed, name)
            self.assertIn(WORKFLOWS[name], parsed["jobs"], name)

    def test_provider_children_require_explicit_coordinator_reservation_inputs(self):
        for name, (source, parsed) in self.workflows.items():
            self.assertIn("workflow_dispatch", parsed.get("on", {}), name)
            inputs = parsed["on"]["workflow_dispatch"].get("inputs", {})
            self.assertIn("budget_reservation_id", inputs, name)
            self.assertIn("coordinator_run_id", inputs, name)
            self.assertTrue(inputs["budget_reservation_id"].get("required") == "true", name)
            self.assertTrue(inputs["coordinator_run_id"].get("required") == "true", name)

    def test_provider_jobs_require_shared_parent_identity_and_budget_client_guard(self):
        for name, (source, parsed) in self.workflows.items():
            job = parsed["jobs"][WORKFLOWS[name]]
            condition = str(job.get("if") or "")
            self.assertIn("workflow_dispatch", condition, name)
            self.assertNotIn("FOOTYSTATS_SHARED_BUDGET_GUARD_ACTIVE", condition, name)
            self.assertIn("budget_reservation_id !=", condition, name)
            self.assertIn("coordinator_run_id !=", condition, name)
            self.assertIn("BudgetedFootyStatsClient", source, name)
            self.assertIn("inputs.budget_reservation_id", condition, name)
            self.assertIn("inputs.coordinator_run_id", condition, name)
            env = job.get("env") or {}
            self.assertEqual(env.get("FOOTYSTATS_BUDGET_RESERVATION_ID"), "${{ inputs.budget_reservation_id }}", name)
            self.assertEqual(env.get("FOOTYSTATS_BUDGET_COORDINATOR_RUN_ID"), "${{ inputs.coordinator_run_id }}", name)

    def test_all_provider_children_use_the_non_cancelling_global_queue(self):
        for name, (_, parsed) in self.workflows.items():
            job = parsed["jobs"][WORKFLOWS[name]]
            concurrency = job.get("concurrency") or {}
            self.assertEqual(concurrency.get("group"), "oracle-footystats-global-budget", name)
            self.assertEqual(concurrency.get("cancel-in-progress"), "false", name)
            self.assertEqual(concurrency.get("queue"), "max", name)

    def test_no_provider_workflow_has_an_automatic_push_execution_guard(self):
        for name, (source, _) in self.workflows.items():
            self.assertIn("github.event_name == 'workflow_dispatch'", source, name)
            self.assertNotIn("if: ${{ github.event_name == 'push'", source, name)


if __name__ == "__main__":
    unittest.main()
