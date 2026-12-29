import re
import unittest
from pathlib import Path
import yaml


class ExternalRules(unittest.TestCase):
    def test_dcgm_xid_aliases(self):
        template = Path(__file__).resolve().parents[1] / "roles/ks-monitor/templates/compute-alerts.yaml.j2"
        rules = yaml.safe_load(template.read_text(encoding="utf8"))
        expr, = [r["expr"] for g in rules["spec"]["groups"] for r in g["rules"] if "XID" in r["expr"]]
        pattern = re.search(r'__name__=~"([^"]+)"', expr).group(1)
        for suffix in ("ERROR", "ERRORS"):
            self.assertTrue(re.fullmatch(pattern, "DCGM_FI_DEV_XID_" + suffix))
        self.assertFalse(re.fullmatch(pattern, "DCGM_FI_DEV_XID_ERRORS_TOTAL"))

    def test_opt_in(self):
        roles = Path(__file__).resolve().parents[1] / "roles"
        tasks = yaml.safe_load((roles / "ks-core/ks-core/tasks/main.yaml").read_text(encoding="utf8"))
        task = next(t for t in tasks if t.get("name", "").startswith("Compute | Install accounting"))
        self.assertLess(tasks.index(task), next(i for i,t in enumerate(tasks) if "Importing ks-core status" in t.get("name", "")))
        self.assertIn("compute.monitoring.accountingRules is defined", task["when"])
        self.assertIn("== 'external'", task["when"][1])
        settings = task["vars"]
        self.assertIn("douheng.accounting", settings["accounting_groups"])
        manifest = settings["rule_manifest"]
        self.assertEqual(manifest["spec"], {"groups": "{{ accounting_groups }}"})
        rules = yaml.safe_load((roles / "ks-monitor/templates/compute-alerts.yaml.j2").read_text(encoding="utf8"))
        groups = [g for g in rules["spec"]["groups"] if g["name"] == "douheng.accounting"]
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["interval"], "1m")
        self.assertEqual(len(groups[0]["rules"]), 5)
        self.assertTrue(all("record" in rule for rule in groups[0]["rules"]))
