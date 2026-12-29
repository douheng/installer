import ast
import os
import runpy
import unittest
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as Obj
from unittest.mock import Mock

import yaml


ROOT = Path(__file__).resolve().parents[1]
MONITOR = ROOT / 'roles/ks-monitor'


class ColdInstall(unittest.TestCase):
    def test_permissions_before_operator(self):
        tasks = yaml.safe_load((MONITOR / 'tasks/prometheus-operator.yaml').read_text())
        self.assertEqual(tasks[2]['loop'], ['serviceAccount', 'clusterRole', 'clusterRoleBinding'])
        self.assertIn('SubjectAccessReview', tasks[3]['command']['stdin'])
        self.assertIn("stdout == 'true'", tasks[3]['until'])
        self.assertIn('fileglob', tasks[4]['loop'])

    def test_localpv_recovery(self):
        recover = runpy.run_path(str(MONITOR / 'files/recover_localpv.py'))['recover']
        meta = Obj(name='prometheus-k8s-db-prometheus-k8s-0', uid='claim1', namespace='test',
                   annotations={'volume.kubernetes.io/storage-provisioner': 'openebs.io/local'},
                   deletion_timestamp=None)
        pvc = Obj(metadata=meta, status=Obj(phase='Pending'), spec=Obj(volume_name=None))
        api = Mock()
        event = Obj(message='pods "init-pvc-claim1" already exists', last_timestamp=10)
        api.list_namespaced_event.return_value.items = [event]
        pod = Obj(metadata=Obj(uid='helper1', deletion_timestamp=None, creation_timestamp=9),
                  status=Obj(phase='Succeeded'))
        api.read_namespaced_pod.return_value = pod
        for obj, attr, value in [(pvc.status, 'phase', 'Bound'), (pod.status, 'phase', 'Running'),
                                 (meta, 'name', 'unrelated'), (meta, 'annotations', {}),
                                 (event, 'last_timestamp', 8), (event, 'message', 'unrelated'),
                                 (pvc.spec, 'volume_name', 'pv1')]:
            old = getattr(obj, attr)
            setattr(obj, attr, value)
            self.assertFalse(recover(api, pvc, str))
            setattr(obj, attr, old)
        api.delete_namespaced_pod.assert_not_called()
        self.assertTrue(recover(api, pvc, str))
        api.delete_namespaced_pod.assert_called_once_with(
            'init-pvc-claim1', 'kube-system', body='helper1', _request_timeout=6)

    def test_task_failure_marker(self):
        tree = ast.parse((ROOT / 'controller/installRunner.py').read_text(encoding='utf-8'))
        tree.body = [x for x in tree.body if isinstance(x, ast.FunctionDef)
                     and x.name in ('mark_failure', 'getResultInfo')]
        with TemporaryDirectory() as directory:
            task = Obj(installRunner=lambda: Obj(rc=2, status='failed'))
            env = dict(os=os, playbookBasePath=directory, ThreadPoolExecutor=ThreadPoolExecutor,
                       as_completed=as_completed, logging=Mock(), infoGetter=Obj(),
                       generateTaskLists=lambda: {'monitoring': task})
            exec(compile(tree, 'installRunner.py', 'exec'), env)
            self.assertTrue(env['getResultInfo']())
            self.assertEqual((Path(directory) / 'douheng_failed').read_text().strip(),
                             'DOUHENG_FAILED monitoring rc=2')
