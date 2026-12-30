"""Offline regression checks for the DouHeng compatibility bundle."""
from pathlib import Path
import unittest

import yaml
from jinja2 import Environment


ROOT = Path(__file__).resolve().parents[1] / 'roles'


def read(path):
    return (ROOT / path).read_text(encoding='utf-8')


class CompatibilityTest(unittest.TestCase):
    def test_selected_clients_are_in_offline_inventory(self):
        defaults = yaml.safe_load(read('download/defaults/main.yml'))
        tasks = yaml.safe_load(read('download/tasks/select-kubectl.yml'))
        env = Environment()
        env.filters['dict2items'] = lambda d: [dict(key=k, value=v) for k, v in d.items()]
        selection = tasks[1]
        loop = env.compile_expression(selection['loop'][2:-2])
        applies = env.compile_expression(selection['when'])
        warning = env.compile_expression(tasks[2]['when'])
        inventory = {env.from_string(v['tag']).render(defaults)
                     for k, v in defaults['images'].items() if k.startswith('ks_kubectl')}
        self.assertEqual(inventory, {'v1.22.0', 'v1.30.14', 'v1.36.8', 'v1.38.0'})
        for server, expected, warn in [
            ('v1.22.0', 'v1.22.0', False), ('v1.26.0', 'v1.30.14', True),
            ('v1.30.0', 'v1.30.14', False), ('v1.32.2', 'v1.30.14', True),
            ('v1.33.5', 'v1.36.8', True), ('v1.36.8+k3s1', 'v1.36.8', False),
            ('v1.37.0', 'v1.38.0', False), ('v1.38.0', 'v1.38.0', False)
        ]:
            with self.subTest(server=server):
                selected = [item['value'] for item in loop(**defaults)
                            if applies(kubernetes_version=server, item=item)][-1]
                self.assertEqual(selected, expected)
                self.assertEqual(warning(kubernetes_version=server, ks_kubectl_tag=selected), warn)

    def test_metrics_rbac(self):
        role = yaml.safe_load(read('ks-monitor/files/prometheus/kube-state-metrics/'
                                   'kube-state-metrics-clusterRole.yaml'))
        for resource in ('endpointslices', 'mutatingadmissionpolicies',
                         'mutatingadmissionpolicybindings', 'validatingadmissionpolicies',
                         'validatingadmissionpolicybindings'):
            self.assertTrue(any(resource in rule['resources'] and
                                set(rule['verbs']) == {'list', 'watch'} for rule in role['rules']))

    def test_metrics_api(self):
        env = Environment()
        env.filters['to_nice_yaml'] = yaml.safe_dump
        template = env.from_string(read('metrics-server/templates/metrics-server.yaml.j2'))
        rendered = template.render(metrics_server={'kubelet_insecure_tls': False},
                                   metrics_server_repo='test/metrics-server', metrics_server_tag='v0.8.0')
        self.assertNotIn('--kubelet-insecure-tls', rendered)
        objects = list(yaml.safe_load_all(rendered))
        role = next(x for x in objects if x['metadata']['name'] == 'system:metrics-server'
                    and x['kind'] == 'ClusterRole')
        self.assertIn({'apiGroups': [''], 'resources': ['nodes/metrics'],
                       'verbs': ['get']}, role['rules'])
