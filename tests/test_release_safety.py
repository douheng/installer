"""Offline bootstrap and webhook regressions. No Kubernetes credentials needed."""
import base64
import json
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / 'roles/ks-core/ks-core/files/ks-core'
ARCHIVE = ROOT / 'roles/ks-devops/files/ks-devops/charts/ks-devops-0.2.2.tgz'


class OfflineTelemetryTest(unittest.TestCase):
    def test_telemetry_requires_explicit_opt_in(self):
        play = yaml.safe_load((ROOT / 'playbooks/telemetry.yaml').read_text())[0]
        role = next(r for r in play['roles'] if isinstance(r, dict) and r['role'] == 'telemetry')
        self.assertIn('telemetry_enabled | default(false) | bool', role['when'])


def render(chart, values=None, only=None):
    cmd = ['helm', 'template', 'probe', str(chart), '-n', 'offline-test', '-f', '-']
    if only:
        cmd.extend(['--show-only', only])
    result = subprocess.check_output(cmd, input=json.dumps(values or {}).encode())
    return [d for d in yaml.safe_load_all(result) if d]


def webhook(docs):
    return next(d['data'] for d in docs if d.get('kind') == 'Secret'
                and d['metadata']['name'] == 's2i-webhook-server-cert')


class ReleaseChecks(unittest.TestCase):
    def test_no_key_material(self):
        with tarfile.open(ARCHIVE) as archive:
            for entry in archive:
                if entry.isfile():
                    self.assertFalse(re.search(rb'-----BEGIN [A-Z ]*PRIVATE KEY-----',
                                               archive.extractfile(entry).read()), entry.name)
        welcome = (ROOT / 'roles/check-result/templates/welcome.j2').read_text('utf8')
        self.assertNotIn('b64decode', welcome)
        self.assertIn('Password: P@88w0rd', welcome)
        self.assertNotIn('initAdminPassword', welcome)


@unittest.skipUnless(shutil.which('helm'), 'Helm 3 required')
class OfflineCharts(unittest.TestCase):
    def test_bootstrap(self):
        path = 'templates/account.yaml'
        one, two = render(CORE, only=path), render(CORE, only=path)
        self.assertEqual([x['kind'] for x in one], ['Secret', 'User'])
        self.assertEqual(one[1]['spec']['password'], 'P@88w0rd')
        self.assertEqual(one[1]['spec']['password'], two[1]['spec']['password'])
        self.assertTrue(base64.b64decode(one[0]['data']['initAdminPassword']).decode()
                        == one[1]['spec']['password'])
        given, = render(CORE, {'adminPassword': 'example-only'}, path)
        self.assertTrue(given['spec']['password'] == 'example-only')
        with tempfile.TemporaryDirectory() as temp:
            chart = Path(temp) / 'core'
            shutil.copytree(CORE, chart)
            f = chart / path
            text = f.read_text('utf8').replace(
                '(lookup "iam.kubesphere.io/v1alpha2" "User" "" "admin")', '(dict "kind" "User")')
            f.write_text(text, encoding='utf8')
            self.assertFalse(any(d.get('kind') == 'User' and d['metadata']['name'] == 'admin'
                                 for d in render(chart)))

    def test_console_settings(self):
        path = 'templates/ks-console-config.yml'
        def salt(values):
            cfg, = render(CORE, values, path)
            return yaml.safe_load(cfg['data']['local_config.yaml'])['client']['encryptKey']
        self.assertTrue(salt({}) and salt({}) == salt({}))
        self.assertEqual(salt({'console': {'encryptKey': 'custom'}}), 'custom')

    def test_cookie_key(self):
        path = 'templates/console-cookie.yaml'
        first, = render(CORE, only=path)
        second, = render(CORE, only=path)
        key = first['data']['signing-key']
        self.assertGreaterEqual(len(base64.b64decode(key)), 32)
        self.assertTrue(key != second['data']['signing-key'])
        deploy, = [doc for doc in render(CORE, only='templates/ks-console.yml') if doc['kind'] == 'Deployment']
        env = deploy['spec']['template']['spec']['containers'][0]['env']
        ref = next(v for v in env if v['name'] == 'DOUHENG_COOKIE_KEY')
        self.assertEqual(ref['valueFrom']['secretKeyRef']['name'], first['metadata']['name'])
        with tempfile.TemporaryDirectory() as temp:
            chart = Path(temp) / 'core'
            shutil.copytree(CORE, chart)
            f = chart / path
            f.write_text(f.read_text('utf8').replace(
                'lookup "v1" "Secret" .Release.Namespace $name', '.Values.mockSecret'),
                encoding='utf8')
            reused, = render(chart, {'mockSecret': first}, path)
            self.assertTrue(reused['data'] == first['data'])

    def test_webhook(self):
        path = 'charts/s2i/templates/operator.yaml'
        docs = render(ARCHIVE, only=path)
        first = webhook(docs)
        self.assertTrue(first['tls.key'] != webhook(render(ARCHIVE, only=path))['tls.key'])
        clients = [w['clientConfig'] for d in docs for w in d.get('webhooks', [])]
        self.assertEqual(len(clients), 4)
        self.assertTrue(all(w['caBundle'] == first['caBundle'] for w in clients))
        custom = {k: base64.b64decode(first[v]).decode() for k, v in
                  [('key', 'tls.key'), ('certificate', 'tls.crt'), ('caBundle', 'caBundle')]}
        override = {'s2i': {'s2ioperator': {'secret': custom}}}
        self.assertTrue(webhook(render(ARCHIVE, override, path)) == first)
        with tempfile.TemporaryDirectory() as temp, tarfile.open(ARCHIVE) as bundle:
            chart = Path(temp)
            (chart / 'templates').mkdir()
            for item in ['Chart.yaml', 'values.yaml', 'templates/operator.yaml']:
                text = bundle.extractfile('ks-devops/charts/s2i/' + item).read().decode()
                text = text.replace('(lookup "v1" "Secret" .Release.Namespace "s2i-webhook-server-cert")',
                                    '.Values.mockSecret')
                (chart / item).write_text(text, encoding='utf8')
            self.assertTrue(webhook(render(chart, {'mockSecret': {'data': first}})) == first)
