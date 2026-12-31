"""Regression checks for the controller -> Ansible -> core Helm values path.

Run: python -m unittest discover -s tests -p test_core_images.py
Requires PyYAML and Jinja2. Does not access a Kubernetes cluster.
"""
import ast
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest

from jinja2 import Environment, StrictUndefined
import yaml


ROOT = Path(__file__).resolve().parents[1]


def controller_config(spec, directory):
    # Exercise the real generateConfig function without importing the live
    # controller or loading Kubernetes credentials.
    tree = ast.parse((ROOT / 'controller/installRunner.py').read_text('utf-8'))
    function = next(n for n in tree.body
                    if isinstance(n, ast.FunctionDef) and n.name == 'generateConfig')
    module = ast.Module(body=[function], type_ignores=[])
    resource = {'spec': spec}
    nodes = SimpleNamespace(read=lambda: b'{"items": []}')
    client = SimpleNamespace(
        CoreV1Api=lambda: SimpleNamespace(list_node=lambda **kw: nodes),
        VersionApi=lambda: SimpleNamespace(
            get_code=lambda: SimpleNamespace(git_version='v1.26.1')))
    namespace = dict(json=json, client=client,
                     get_cluster_configuration=lambda api: resource,
                     configFile=str(directory / 'config.json'),
                     statusFile=str(directory / 'status.json'))
    exec(compile(module, 'installRunner.py', 'exec'), namespace)
    namespace['generateConfig'](object())
    return json.loads((directory / 'config.json').read_text('utf-8'))


def render_images(extra_vars, section='image'):
    defaults = yaml.safe_load(
        (ROOT / 'roles/download/defaults/main.yml').read_text('utf-8'))
    env = Environment(undefined=StrictUndefined)
    context = dict(extra_vars)
    for key in ('base_repo', 'dh_version', 'dh_image_prefix', 'ks_version', 'ks_image_pull_policy',
                'examples_bookinfo_version', 'examples_ratings_version',
                'ks_controller_manager_repo', 'ks_controller_manager_tag',
                'ks_apiserver_repo', 'ks_apiserver_tag',
                'ks_console_repo', 'ks_console_tag', 'ks_kubectl_repo',
                'ks_kubectl_tag', 'nginx_ingress_controller_repo',
                'nginx_ingress_controller_tag', 'defaultbackend_repo',
                'defaultbackend_tag', 'bookinfo_productpage_v1_repo',
                'bookinfo_productpage_v1_tag', 'bookinfo_reviews_v1_repo',
                'bookinfo_reviews_v1_tag', 'bookinfo_details_v1_repo',
                'bookinfo_details_v1_tag', 'bookinfo_ratings_v1_repo',
                'bookinfo_ratings_v1_tag'):
        if key not in context:
            context[key] = env.from_string(str(defaults[key])).render(context)
    template = (ROOT / 'roles/ks-core/ks-core/templates/'
                'custom-values-ks-core.yaml.j2').read_text('utf-8')
    return yaml.safe_load(env.from_string(template.split('\nconfig:', 1)[0])
                          .render(context))[section]


class CoreImagesTest(unittest.TestCase):
    def test_inference_targets(self):
        for device, arch in [('gpu','amd64'), ('gpu','arm64'), ('npu','arm64')]:
            image = 'internal.local/ai/' + device + ':tested'
            seed = dict(runtimes=[dict(id=device, tool='vllm', arch=arch, device=device, image=image)])
            with tempfile.TemporaryDirectory() as directory:
                cfg = controller_config(dict(ai_projects=['demo'], ai_studio_catalog=seed,
                                             ai_vllm_image=image), Path(directory))
                ai = render_images(cfg, 'ai')
                self.assertEqual(ai['catalog'], seed)
                self.assertEqual(ai['image'], image)
                seed['runtimes'][0].update(arch='amd64', device='npu')
                with self.assertRaises(ValueError):
                    controller_config(dict(ai_studio_catalog=seed), Path(directory))

    def test_compute_settings(self):
        endpoint = 'http://prometheus.monitoring.svc:9090'
        settings = dict(local_registry='registry.test:5000', namespace_override='team',
                        compute={'enabled': True, 'vendor': 'ascend', 'agent': {'enabled': True},
                                 'monitoring': {'mode': 'external', 'endpoint': endpoint}})
        with tempfile.TemporaryDirectory() as directory:
            config = controller_config(settings, Path(directory))
            self.assertEqual(config['common']['monitoring'], dict(type='external', endpoint=endpoint))
            self.assertEqual(render_images(config, 'ai')['prometheus'], endpoint)
            self.assertEqual(render_images(config, 'computeAgentImage'),
                             'registry.test:5000/team/dh-compute-agent:v1.0.0')
            self.assertEqual(render_images(config, 'computeVendor'), 'ascend')
            self.assertEqual(render_images(config, 'computeNPUSource'), 'auto')
            self.assertIs(render_images(config, 'computeAgentDiscovery'), False)
            settings['compute']['agent']['dynamicDiscovery'] = True
            refreshed = controller_config(settings, Path(directory))
            self.assertIs(render_images(refreshed, 'computeAgentDiscovery'), True)
            self.assertEqual(render_images(refreshed, 'computeAgentImage'),
                             render_images(config, 'computeAgentImage'))
            monitor = settings['compute']['monitoring']
            monitor['accountingRules'] = {'namespace': 'monitoring', 'labels': {'release': 'metrics'}}
            self.assertEqual(controller_config(settings, Path(directory))['compute']['monitoring'], monitor)
            monitor['accountingRules'] = {'namespace': 'monitoring'}
            with self.assertRaises(ValueError):
                controller_config(settings, Path(directory))
            del monitor['accountingRules']
            settings['compute']['npuSource'] = 'invalid'
            with self.assertRaises(ValueError):
                controller_config(settings, Path(directory))
            settings['compute']['npuSource'] = 'exporter'
            self.assertEqual(render_images(controller_config(settings, Path(directory)), 'computeNPUSource'), 'exporter')
            settings['compute']['monitoring'] = {'mode': 'internal'}
            config = controller_config(settings, Path(directory))
            self.assertTrue(config['monitoring']['enabled'])
            self.assertEqual(config['common']['monitoring']['type'], 'internal')
        self.assertTrue(render_images({}, 'computeEnabled'))
        self.assertFalse(render_images({'compute': {'enabled': False}}, 'computeEnabled'))
        self.assertEqual(render_images({'compute_agent_image': 'legacy'}, 'computeAgentImage'), 'legacy')
        self.assertEqual(render_images({'compute_agent_image': 'legacy', 'compute': {'agent': {'enabled': False}}},
                                       'computeAgentImage'), '')

    def test_accounting_uses_cluster_monitoring_unless_overridden(self):
        self.assertEqual(render_images({}, 'ai')['prometheus'],
                         'http://prometheus-operated.kubesphere-monitoring-system.svc:9090')
        settings = {'common': {'monitoring': {'endpoint': 'http://cluster.svc:9090'}}}
        self.assertEqual(render_images(settings, 'ai')['prometheus'], 'http://cluster.svc:9090')
        settings['ai_prometheus'] = 'http://metrics.svc:9090'
        self.assertEqual(render_images(settings, 'ai')['prometheus'], 'http://metrics.svc:9090')

    def test_offline_catalog_scope_and_architecture(self):
        for arch in ['amd64', 'arm64', 'multi']:
            seed = dict(runtimes=[dict(id='lab', tool='jupyterlab', arch=arch,
                                       image='registry.local/ai/lab:1', projects=['dev'])],
                        profiles=[dict(id='cpu', runtime='lab', projects=['dev'])])
            with tempfile.TemporaryDirectory() as directory:
                cfg = controller_config(dict(ai_projects=['dev'], ai_studio_catalog=seed), Path(directory))
                values = render_images(cfg, 'ai')
                self.assertEqual(values['catalog'], seed)
                self.assertEqual(values['image'], '')
                with self.assertRaisesRegex(ValueError, 'unopened'):
                    controller_config(dict(ai_studio_catalog=seed), Path(directory))
                seed['profiles'][0]['runtime'] = 'unknown'
                with self.assertRaisesRegex(ValueError, 'registered'):
                    controller_config(dict(ai_projects=['dev'], ai_studio_catalog=seed), Path(directory))

    def test_catalog_seed(self):
        seed = dict(proxy=False, runtimes=[dict(arch="arm64", id="lab")], profiles=[])
        with tempfile.TemporaryDirectory() as directory:
            cfg = controller_config(dict(ai_studio_catalog=seed), Path(directory))
        self.assertEqual(render_images(cfg, 'ai')['catalog'], seed)

    def test_studio_without_vllm(self):
        settings = dict(ai_projects=['dev'], ai_workspace_class='fast', ai_workspace_gi=64, ai_jupyter_image='local/lab:v1.5.0',
                        ai_code_image='local/code:v1.5.0', ai_studio_domain='dev.example.org')
        with tempfile.TemporaryDirectory() as directory:
            values = render_images(controller_config(settings, Path(directory)), 'ai')
        self.assertEqual(values, dict(projects=['dev'], workspaceClass='fast', workspaceGi=64, scanImage='', image='', jupyter='local/lab:v1.5.0',
                                     code='local/code:v1.5.0', domain='dev.example.org',
                                     prometheus='http://prometheus-operated.kubesphere-monitoring-system.svc:9090'))

    def test_inference_is_opt_in_and_survives_install(self):
        defaults = render_images({}, 'ai')
        self.assertEqual(defaults['projects'], [])
        self.assertEqual(defaults['image'], '')
        settings = {'ai_projects': ['demo', 'inference'],
                    'ai_vllm_image': 'registry.local:5000/ai/vllm:v0.11.0',
                    'ai_model_scan_image': 'registry.local:5000/ai/python:3.10',
                    'ai_prometheus': 'http://metrics.svc:9090'}
        with tempfile.TemporaryDirectory() as directory:
            config = controller_config(settings, Path(directory))
        self.assertEqual(render_images(config, 'ai'), {
            'jupyter': '', 'code': '', 'domain': '', 'workspaceClass': '', 'workspaceGi': 20,
            'projects': settings['ai_projects'], 'image': settings['ai_vllm_image'],
            'scanImage': settings['ai_model_scan_image'],
            'prometheus': settings['ai_prometheus']})

    def test_default_policy_is_local_first(self):
        values = render_images({})
        self.assertEqual(values['pullPolicy'], 'IfNotPresent')
        self.assertEqual(values['ks_console_tag'], 'v1.0.0')

    def test_release_defaults_match_installer_and_chart(self):
        chart = ROOT / 'roles/ks-core/ks-core/files/ks-core'
        metadata = yaml.safe_load((chart / 'Chart.yaml').read_text('utf-8'))
        self.assertEqual(metadata['version'], '1.0.0')
        self.assertEqual(metadata['appVersion'], 'v1.0.0')
        images = yaml.safe_load((chart / 'values.yaml').read_text('utf-8'))['image']
        defaults = render_images({})
        for key in ('ks_console_tag', 'ks_apiserver_tag', 'ks_controller_manager_tag'):
            self.assertEqual(images[key], metadata['appVersion'])
            self.assertEqual(defaults[key], metadata['appVersion'])
        manifest = (ROOT / 'deploy/kubesphere-installer.yaml').read_text('utf-8')
        self.assertIn('image: dh-installer:' + metadata['appVersion'], manifest)

    def test_patch_survives_controller_and_repeated_render(self):
        patch = yaml.safe_load(
            (ROOT / 'deploy/douheng-core-images-patch.yaml').read_text('utf-8'))
        for _ in range(2):
            with tempfile.TemporaryDirectory() as directory:
                config = controller_config(dict(patch['spec']), Path(directory))
            values = render_images(config)
            self.assertEqual(values['ks_console_repo'], 'dh-console')
            self.assertEqual(values['ks_console_tag'], 'v1.0.0')
            self.assertEqual(values['pullPolicy'], 'IfNotPresent')
            self.assertEqual(values['ks_apiserver_tag'], 'v1.0.0')
            self.assertEqual(values['ks_controller_manager_tag'], 'v1.0.0')

    def test_explicit_policy_and_all_component_overrides(self):
        config = {'ks_image_pull_policy': 'Always'}
        for component in ('console', 'apiserver', 'controller_manager'):
            config['ks_' + component + '_repo'] = 'registry.test/ps-' + component
            config['ks_' + component + '_tag'] = 'v2.0.0'
        values = render_images(config)
        self.assertEqual(values['pullPolicy'], 'Always')
        for key, value in config.items():
            if key != 'ks_image_pull_policy':
                self.assertEqual(values[key], value)

    def test_installer_reuses_cached_image(self):
        manifest = ROOT / 'deploy/kubesphere-installer.yaml'
        deployments = [doc for doc in yaml.safe_load_all(manifest.read_text('utf-8'))
                       if doc and doc['kind'] == 'Deployment'
                       and doc['metadata']['name'] == 'dh-installer']
        self.assertEqual(len(deployments), 1)
        containers = deployments[0]['spec']['template']['spec']['containers']
        self.assertEqual([c['imagePullPolicy'] for c in containers
                          if c['name'] == 'installer'], ['IfNotPresent'])

    def test_service_migration_uses_shared_values_at_every_stage(self):
        path = ROOT / 'roles/ks-core/ks-core/tasks/service-migration.yaml'
        tasks = yaml.safe_load(path.read_text('utf-8'))
        upgrades = []
        for task in tasks:
            for step in task.get('block', [task]):
                command = step.get('command', '')
                if isinstance(command, dict):
                    command = ' '.join(command['argv'])
                if '/helm upgrade' in command:
                    upgrades.append(command)
        self.assertEqual(len(upgrades), 3)
        for command in upgrades:
            self.assertIn('-f {{ kubesphere_dir }}/ks-core/custom-values-ks-core.yaml', command)
            self.assertNotIn('image.pullPolicy', command)

    def test_three_deployments_use_shared_policy(self):
        chart = ROOT / 'roles/ks-core/ks-core/files/ks-core/templates'
        for name in ('ks-console.yml', 'ks-apiserver.yml',
                     'ks-controller-manager.yaml'):
            self.assertIn('imagePullPolicy: {{ .Values.image.pullPolicy }}',
                          (chart / name).read_text('utf-8'))


if __name__ == '__main__':
    unittest.main()
