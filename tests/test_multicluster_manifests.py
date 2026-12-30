"""Check the resources submitted by the host installation playbook."""
from pathlib import Path
import unittest

import yaml


ROLE = Path(__file__).resolve().parents[1] / "roles/ks-multicluster"


class MulticlusterManifests(unittest.TestCase):
    def test_host_resources(self):
        tasks = yaml.safe_load((ROLE / "tasks/main.yml").read_bytes())
        task = next(t for t in tasks if t.get("name") == "Kubefed | Creating MultiCluster crds")
        resources = set()
        for pattern in task["with_fileglob"]:
            pattern = pattern.replace("{{ kubesphere_dir }}/", "")
            for path in (ROLE / "files").glob(pattern):
                with self.subTest(path=path.name):
                    self.assertIn(path.suffix, (".yaml", ".yml"))
                    for obj in yaml.safe_load_all(path.read_bytes()):
                        if obj is None:
                            continue
                        self.assertTrue(obj["apiVersion"])
                        if obj["kind"] != "CustomResourceDefinition":
                            continue
                        conversion = obj["spec"].get("conversion", {})
                        if conversion.get("strategy") == "Webhook":
                            svc = conversion["webhook"]["clientConfig"]["service"]
                            self.assertEqual(svc["namespace"], "douheng-system")
                            self.assertEqual(svc["name"], "dh-controller-manager")
                            resources.add(obj["metadata"]["name"])
        for kind in ("configs", "receivers"):
            self.assertIn(f"federatednotification{kind}.types.kubefed.io", resources)
