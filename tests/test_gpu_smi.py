"""Offline GPU metrics contract between the installer, Prometheus and DouHeng."""
from pathlib import Path
import runpy
import unittest

import jinja2
import yaml


ROLE = Path(__file__).resolve().parents[1] / "roles/ks-monitor"


def manifests(runtime):
    env = jinja2.Environment(undefined=jinja2.StrictUndefined)
    env.filters["to_json"] = env.filters["tojson"]
    template = env.from_string((ROLE / "templates/gpu-smi.yaml.j2").read_text())
    return list(yaml.safe_load_all(template.render(
        lookup=lambda kind, path: Path(path).read_text(), role_path=str(ROLE),
        gpu_runtime=runtime, gpu_image="offline/dh-installer:test",
    )))


class GPUCollectorTest(unittest.TestCase):
    def test_offline_manifest(self):
        for runtime in ("", "nvidia"):
            ds, service, monitor = manifests(runtime)
            pod = ds["spec"]["template"]
            spec = pod["spec"]
            self.assertEqual(spec.get("runtimeClassName", ""), runtime)
            self.assertEqual(spec["nodeSelector"]["nvidia.com/gpu.present"], "true")
            self.assertFalse(spec["automountServiceAccountToken"])
            self.assertEqual(service["spec"]["selector"], pod["metadata"]["labels"])
            self.assertEqual(monitor["spec"]["selector"]["matchLabels"], service["metadata"]["labels"])
            self.assertEqual(monitor["spec"]["endpoints"][0]["port"], service["spec"]["ports"][0]["name"])
            container = spec["containers"][0]
            self.assertEqual(container["image"], "offline/dh-installer:test")
            self.assertNotIn("nvidia.com/gpu", container["resources"]["limits"])
            compile(container["args"][0], "collector", "exec")

    def test_physical_and_virtual_cards(self):
        render = runpy.run_path(str(ROLE / "files/gpu-smi.py"))["render"]
        output = render(
            '0, GPU-abc, GRID T4-4Q, 304, 4096, 0, [N/A], [N/A]\n'
            '1, GPU-def, "GPU, Pro", 12, 8192, 50, 42, 63.5\n', "worker-2"
        ).decode()
        self.assertIn('node="worker-2",gpu="0",UUID="GPU-abc",modelName="GRID T4-4Q"} 318767104.0', output)
        self.assertIn('modelName="GPU, Pro"} 63.5', output)
        self.assertEqual(len(output.splitlines()), 8)
        regex = manifests("nvidia")[2]["spec"]["endpoints"][0]["metricRelabelings"][0]["regex"]
        for line in output.splitlines():
            self.assertRegex(line.split("{")[0], "^" + regex + "$")

    def test_invalid_samples_do_not_become_zero(self):
        render = runpy.run_path(str(ROLE / "files/gpu-smi.py"))["render"]
        self.assertEqual(render("error\n0, GPU-x, X, -1, nan, N/A, inf, [N/A]\n", "worker"), b"")
