# Copyright 2026 PanShu contributors. SPDX-License-Identifier: Apache-2.0
"""Offline Helm checks. Replace lookups in disposable copies, never contact a cluster."""
import base64
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import jinja2
import yaml

ROOT = Path(__file__).resolve().parents[1] / 'roles'
NOTIFY = ROOT / 'ks-monitor/files/notification-manager'
CORE = ROOT / 'ks-core/ks-core/files/ks-core'
MINIO = ROOT / 'common/files/minio-ha'


def render(chart, values, previous=None, upgrade=False):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'chart'
        shutil.copytree(chart, path)
        values = dict(values)
        if previous is not None:
            values['mockSecret'] = previous
            for f in (path / 'templates').iterdir():
                if not f.is_file() or f.name not in (
                    'validating.yaml', 'secrets.yaml', '_douheng-oauth.tpl', 'console-oauth.yaml'
                ):
                    continue
                text = re.sub(r'lookup "v1" "Secret" \.Release\.Namespace (?:\$name|\([^)]+\))',
                              '.Values.mockSecret', f.read_text('utf8'))
                f.write_text(text, encoding='utf8')
        args = ['helm', 'template', 'probe', str(path), '-n', 'offline-test', '-f', '-']
        if upgrade:
            args.append('--is-upgrade')
        proc = subprocess.run(args, input=json.dumps(values).encode(), capture_output=True)
        if proc.returncode:
            raise ValueError(proc.stderr.decode(errors='replace')[:300])
        return [doc for doc in yaml.safe_load_all(proc.stdout) if doc]


def one(docs, kind, name):
    resource, = [d for d in docs if d['kind'] == kind and d['metadata']['name'] == name]
    return resource


@unittest.skipUnless(shutil.which('helm'), 'Helm required')
class CredentialLifecycle(unittest.TestCase):
    def test_notification(self):
        raw = (ROOT / 'ks-monitor/templates/custom-values-notification.yaml.j2').read_text('utf8')
        env = jinja2.Environment(undefined=jinja2.ChainableUndefined)
        env.filters['to_nice_yaml'] = str
        images = {k: 'local' for k in re.findall(r'{{\s*(\w+)\s*}}', raw)}
        values = yaml.safe_load(env.from_string(raw).render(dict(images, monitoring={})))
        name = 'notification-manager-webhook-server-cert'
        def verify(docs):
            sec = one(docs, 'Secret', name)
            data = sec['data']
            hooks = one(docs, 'ValidatingWebhookConfiguration', 'notification-manager-validating-webhook')
            self.assertEqual(len(hooks['webhooks']), 4)
            self.assertTrue(all(h['clientConfig']['caBundle'] == data['ca.crt']
                                for h in hooks['webhooks']))
            deploy = one(docs, 'Deployment', 'notification-manager-operator')
            digest = deploy['spec']['template']['metadata']['annotations']['douheng.cn/webhook-cert']
            self.assertEqual(digest, hashlib.sha256(data['tls.crt'].encode()).hexdigest())
            return sec
        first = verify(render(NOTIFY, values))
        again = verify(render(NOTIFY, values, first, True))
        self.assertTrue(first['data'] == again['data'])
        legacy = {'data': first['data']}
        rotated = verify(render(NOTIFY, values, legacy, True))
        self.assertTrue(rotated['data']['tls.key'] != first['data']['tls.key'])

    def test_minio(self):
        values = {'fullnameOverride': 'minio'}
        def keys(docs):
            return one(docs, 'Secret', 'minio')['data']
        original = keys(render(MINIO, values))
        self.assertTrue(original != keys(render(MINIO, values)))
        old = {'data': original}
        self.assertTrue(original == keys(render(MINIO, values, old, True)))
        custom = dict(values, accessKey='custom', secretKey='override-only')
        self.assertTrue(base64.b64decode(keys(render(MINIO, custom))['accesskey']) == b'custom')
        with self.assertRaisesRegex(ValueError, 'Restore the existing'):
            render(MINIO, values, {}, True)
        with self.assertRaisesRegex(ValueError, 'Incomplete MinIO'):
            render(MINIO, values, {'data': {'accesskey': 'abc'}}, True)
        self.assertFalse(any(d['kind'] == 'Secret' and d['metadata']['name'] == 'minio'
                             for d in render(MINIO, dict(values, existingSecret='custom'))))

    def test_storage_env(self):
        raw = (ROOT / 'ks-core/ks-core/templates/custom-values-ks-core.yaml.j2').read_text('utf8')
        part = raw[raw.index('{% set redis_env'):raw.index('{% if common.core.nodeAffinity')]
        template = jinja2.Environment(undefined=jinja2.ChainableUndefined).from_string(part)
        def refs(common):
            cfg = yaml.safe_load(template.render(common=common, devops={'enabled': True},
                                                  openpitrix={'store': {'enabled': True}})) or {}
            return {v['name']: v['valueFrom']['secretKeyRef']['name'] for v in cfg.get('env', [])}
        self.assertEqual(refs({'s3': {'endpoint': 'external'}}), {})
        result = refs({'redis': {'enabled': True}})
        self.assertEqual(result.pop('KUBESPHERE_CACHE_OPTIONS_PASSWORD'), 'redis-secret')
        self.assertEqual(result, {'KUBESPHERE_' + p + '_' + k: 'minio'
                                  for p in ('S3', 'OPENPITRIX_S3')
                                  for k in ('ACCESSKEYID', 'SECRETACCESSKEY')})

    def test_paired_oauth(self):
        tags = {'image': {'ks_console_tag': 'v1.0.0', 'ks_apiserver_tag': 'v1.0.0'}}
        name = 'probe-console-oauth'
        first = render(CORE, tags)
        sec = one(first, 'Secret', name)
        for deploy in ('dh-apiserver', 'dh-console'):
            pod = one(first, 'Deployment', deploy)['spec']['template']['spec']
            ref, = [v['valueFrom']['secretKeyRef'] for v in pod['containers'][0]['env']
                    if v['name'] == 'DOUHENG_CONSOLE_OAUTH_SECRET']
            self.assertEqual(ref, {'name': name, 'key': 'client-secret'})
        self.assertTrue(one(render(CORE, tags, sec, True), 'Secret', name)['data'] == sec['data'])
        current = render(CORE, {})
        self.assertTrue(one(current, 'Secret', name)['data'])
        self.assertEqual(one(render(CORE, {}, sec, True), 'Secret', name)['data'], sec['data'])
        for docs in (render(CORE, {}, {}, True), render(CORE, tags, {}, True),
                     render(CORE, {'image': {'ks_console_tag': 'v1.0.0-rc.1'}})):
            self.assertFalse(any(d['metadata']['name'] == name for d in docs))

    def test_devops_storage_and_jenkins(self):
        archive = ROOT / 'ks-devops/files/ks-devops/charts/ks-devops-0.2.2.tgz'
        args = ['helm', 'template', 'devops', str(archive), '-n', 'offline-test']
        for path in ['templates/config.yaml', 'templates/deployment-controller.yaml',
                     'templates/deployment-apiserver.yaml', 'charts/jenkins/templates/secret.yaml']:
            args.extend(['--show-only', path])
        for values in ({}, {'jenkins': {'Master': {'AdminPassword': 'local-test'}},
                            'douhengS3': {'endpoint': 'https://s3.invalid', 'disableSSL': False,
                                         'accessKeyID': 'fixture', 'secretAccessKey': 'custom'}}):
            raw = subprocess.check_output(args + ['-f', '-'], input=json.dumps(values).encode())
            docs = list(yaml.safe_load_all(raw))
            cfg = one(docs, 'Secret', 'devops-config')['stringData']['kubesphere.yaml']
            parsed = yaml.safe_load(cfg)
            data = one(docs, 'Secret', 'devops-jenkins')['data']
            self.assertTrue(parsed['devops']['password'].encode() ==
                            base64.b64decode(data['jenkins-admin-password']))
            if values:
                self.assertFalse(parsed['s3']['disableSSL'])
                self.assertTrue(parsed['s3']['secretAccessKey'] == 'custom')
            else:
                self.assertEqual(parsed['s3']['endpoint'], 'http://minio.douheng-system.svc:9000')
            deployments = [d for d in docs if d['kind'] == 'Deployment']
            self.assertEqual(len(deployments), 2)
            for d in deployments:
                volumes = d['spec']['template']['spec']['volumes']
                self.assertTrue(any(v.get('secret', {}).get('secretName') == 'devops-config'
                                    for v in volumes))
