"""Render the production agent template with offline Kubernetes lookup results."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
CHART = ROOT / 'roles/ks-core/ks-core/files/ks-core'


def node(name, labels, capacity):
    return {'metadata': {'name': name, 'labels': {'kubernetes.io/os': 'linux', **labels}},
            'status': {'capacity': capacity}}


GPU = node('gpu', {'nvidia.com/gpu.present': 'true'}, {'nvidia.com/gpu': '2'})
NPU = node('npu', {'node.kubernetes.io/npu.chip.name': 'Ascend950DT'}, {'huawei.com/npu': '8'})


class ComputeAgentTest(unittest.TestCase):
    def test_installer_can_list_runtimeclasses(self):
        docs = yaml.safe_load_all((ROOT / 'deploy/kubesphere-installer.yaml').read_text('utf-8'))
        role = next(d for d in docs if d and d['kind'] == 'ClusterRole')
        self.assertIn({'apiGroups': ['node.k8s.io'], 'resources': ['runtimeclasses'],
                       'verbs': ['list']}, role['rules'])

    @unittest.skipUnless(shutil.which('helm'), 'Helm required')
    def test_full_chart_discovery_is_opt_in(self):
        def render(**values):
            output = subprocess.check_output(['helm', 'template', 'core', str(CHART), '-f', '-'],
                                             input=json.dumps(values).encode()).decode()
            images = sorted(line.strip() for line in output.splitlines() if line.strip().startswith('image:'))
            return images, 'name: DOUHENG_AGENT_DISCOVERY' in output

        image = 'registry.local:5000/team/agent:offline'
        baseline, enabled = render(computeAgentImage=image)
        self.assertFalse(enabled)
        self.assertTrue(baseline)
        self.assertEqual(render(computeAgentImage=image, computeAgentDiscovery=True), (baseline, True))
        self.assertFalse(render(computeAgentDiscovery=True)[1])
        self.assertFalse(render(computeAgentImage=image, computeAgentDiscovery=True, computeEnabled=False)[1])

    @unittest.skipUnless(shutil.which('helm'), 'Helm required')
    def test_auto_detection(self):
        template = (CHART / 'templates/compute-agent.yaml').read_text('utf-8')
        template = template.replace('(lookup "v1" "Node" "" "").items', '.Values.nodes')
        template = template.replace('(lookup "node.k8s.io/v1" "RuntimeClass" "" "").items',
                                    '.Values.classes')
        with tempfile.TemporaryDirectory() as directory:
            chart = Path(directory)
            shutil.copy(CHART / 'Chart.yaml', chart)
            (chart / 'templates').mkdir()
            (chart / 'templates/compute-agent.yaml').write_text(template, encoding='utf-8')

            def render(nodes, classes=('ascend', 'nvidia'), image='agent:test', vendor='auto', enabled=True, source='auto', discovery=False):
                values = dict(computeAgentDiscovery=discovery, nodes=nodes, computeNPUSource=source, computeAgentImage=image, computeVendor=vendor, computeEnabled=enabled,
                              classes=[{'metadata': {'name': c}} for c in classes])
                data = subprocess.check_output(['helm', 'template', 'core', directory, '-f', '-'],
                                               input=json.dumps(values).encode())
                result = {}
                for doc in yaml.safe_load_all(data):
                    if not doc:
                        continue
                    spec = doc['spec']['template']['spec']
                    self.assertEqual(spec['containers'][0]['image'], image)
                    self.assertEqual(spec['containers'][0]['imagePullPolicy'], 'IfNotPresent')
                    marker = doc['metadata'].get('annotations', {}).get('compute.douheng.cn/discover')
                    self.assertEqual(marker, spec.get('runtimeClassName', 'nvidia') if discovery else None)
                    affinity = spec['affinity']['nodeAffinity']['requiredDuringSchedulingIgnoredDuringExecution']
                    result[spec.get('runtimeClassName', 'default')] = [
                        term['matchFields'][0]['values'][0] for term in affinity['nodeSelectorTerms']]
                return result

            self.assertEqual(render([GPU, NPU], discovery=True), {'nvidia': ['gpu'], 'ascend': ['npu']})
            self.assertEqual(render([GPU, NPU], source='exporter'), {'nvidia': ['gpu']})
            self.assertEqual(render([NPU], source='exporter'), {})
            self.assertEqual(render([GPU, NPU], image=''), {})
            self.assertEqual(render([node('cpu', {}, {})]), {})
            self.assertEqual(render([GPU, NPU], enabled=False), {})
            self.assertEqual(render([GPU, NPU], vendor='ascend'), {'ascend': ['npu']})
            self.assertEqual(render([GPU, NPU], vendor='nvidia'), {'nvidia': ['gpu']})
            self.assertEqual(render([GPU], vendor='nvidia', classes=[]), {'default': ['gpu']})
            self.assertEqual(render([GPU], classes=[]), {})
            self.assertEqual(render([NPU], vendor='nvidia'), {})
            self.assertEqual(render([GPU, NPU], vendor='mixed'), {'nvidia': ['gpu'], 'ascend': ['npu']})
            self.assertEqual(render([GPU]), {'nvidia': ['gpu']})
            self.assertEqual(render([NPU]), {'ascend': ['npu']})
            self.assertEqual(render([GPU, NPU], classes=['nvidia']), {'nvidia': ['gpu']})
            wrong = node('four', NPU['metadata']['labels'], {'huawei.com/npu': '4'})
            empty = node('empty', GPU['metadata']['labels'], {})
            self.assertEqual(render([wrong, empty, NPU, GPU]),
                             {'ascend': ['npu'], 'nvidia': ['gpu']})
