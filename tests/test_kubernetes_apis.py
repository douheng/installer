"""Render the bundled charts without requiring a cluster. Run with Helm 3."""
import shutil
import subprocess
import unittest
from pathlib import Path

import yaml
from jinja2 import Environment

ROLES = Path(__file__).resolve().parents[1] / "roles"


def helm(chart, version, *args):
    result = subprocess.run(
        ["helm", "template", "probe", str(ROLES / chart), "--kube-version", version, *args],
        capture_output=True, check=True, encoding="utf-8")
    return [d for d in yaml.safe_load_all(result.stdout) if d]


class KubernetesAPITest(unittest.TestCase):
    def test_monitoring_budgets(self):
        env = Environment()
        env.tests["version"] = lambda actual, minimum, op: (
            op == ">=" and int(actual.split(".")[1]) >= int(minimum.split(".")[1]))
        files = list((ROLES / "ks-monitor/templates").glob("*podDisruptionBudget.yaml.j2"))
        self.assertEqual(len(files), 3)
        for minor in [20, 21, 30, 33, 38]:
            for f in files:
                obj = yaml.safe_load(env.from_string(f.read_text("utf-8")).render(
                    kubernetes_version=f"v1.{minor}.0"))
                self.assertEqual(obj["apiVersion"], "policy/v1" if minor >= 21 else "policy/v1beta1")
                self.assertTrue(obj["spec"]["selector"]["matchLabels"])

    @unittest.skipUnless(shutil.which("helm"), "Helm 3 required")
    def test_chart_versions(self):
        for v in ["1.20.0", "1.22.0", "1.30.0", "1.33.5", "1.38.0"]:
            with self.subTest(version=v):
                gate = helm("gatekeeper/files/gatekeeper", v,
                            "--api-versions", "policy/v1beta1/PodSecurityPolicy")
                redis = helm("common/files/redis-ha", v, "--set", "podDisruptionBudget.minAvailable=1",
                             "--show-only", "templates/redis-ha-pdb.yaml")
                self.assertEqual(any(d["kind"] == "PodSecurityPolicy" for d in gate),
                                 int(v.split(".")[1]) < 25)
                budgets = [d for d in gate + redis if d["kind"] == "PodDisruptionBudget"]
                self.assertEqual(len(budgets), 2)
                for obj in budgets:
                    self.assertEqual(obj["apiVersion"], "policy/v1beta1" if v == "1.20.0" else "policy/v1")
                    self.assertTrue(obj["spec"]["selector"]["matchLabels"])
                ingress, = helm("common/files/minio-ha", v, "--set", "ingress.enabled=true",
                                "--show-only", "templates/ingress.yaml")
                self.assertEqual(ingress["apiVersion"], "networking.k8s.io/v1")
                path = ingress["spec"]["rules"][0]["http"]["paths"][0]
                self.assertTrue(path["pathType"])
                self.assertIsInstance(path["backend"]["service"]["port"]["number"], int)
