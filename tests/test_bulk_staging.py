"""Check that installer assets can be staged in bulk from inside the image."""
from pathlib import Path
import unittest

import yaml


ROLES = Path(__file__).resolve().parents[1] / "roles"


def tasks(items):
    for item in items:
        yield item
        yield from tasks(item.get("block", []))


class BulkStagingTest(unittest.TestCase):
    def test_local_directories(self):
        staged = set()
        for name in ("common", "ks-core", "ks-monitor", "ks-multicluster",
                     "ks-network", "openpitrix"):
            for path in (ROLES / name).glob("**/tasks/*.yaml"):
                raw = path.read_text(encoding="utf-8")
                if "copy:" not in raw:
                    continue
                for task in tasks(yaml.safe_load(raw)):
                    copy = task.get("copy")
                    if not copy or copy.get("dest") != "{{ kubesphere_dir }}/":
                        continue
                    with self.subTest(path=path, task=task["name"]):
                        self.assertTrue(copy["remote_src"])
                        self.assertEqual(copy["mode"], "preserve")
                        self.assertNotIn("loop", task)
                        src = copy["src"]
                        self.assertTrue(src.startswith("{{ role_path }}/files/"))
                        self.assertFalse(src.endswith("/"), "keep the asset directory itself")
                        asset = path.parents[1] / src.split("/", 1)[1]
                        self.assertTrue(asset.is_dir(), str(asset))
                        staged.add(asset.name)
        self.assertTrue({"ks-core", "snapshot-controller", "prometheus",
                         "notification-manager", "ks-init"} <= staged)

    def test_core_crds_applied_as_one_directory(self):
        role = ROLES / "ks-core/ks-core"
        items = yaml.safe_load((role / "tasks/main.yaml").read_text(encoding="utf-8"))
        apply = next(t for t in items if t["name"].endswith("Upgrade CRDs"))
        self.assertEqual(apply["command"]["argv"], [
            "{{ bin_dir }}/kubectl", "apply", "-f", "{{ kubesphere_dir }}/ks-core/crds/"
        ])
        self.assertFalse(apply.get("ignore_errors"))
        self.assertNotIn("with_fileglob", apply)
        files = list((role / "files/ks-core/crds").glob("*"))
        self.assertTrue(files)
        # kubectl apply -f DIR skips subdirectories and unsupported extensions.
        for path in files:
            self.assertTrue(path.is_file() and path.suffix in (".yaml", ".yml", ".json"), path)


if __name__ == "__main__":
    unittest.main()
