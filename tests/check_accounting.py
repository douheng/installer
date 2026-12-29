"""Run with PyYAML and promtool. Uses no live cluster or Prometheus server."""
from pathlib import Path
import subprocess
import tempfile

import yaml


def series(key, value=1):
    return {'series': key, 'values': f'{value}x3'}


rules = yaml.safe_load((Path(__file__).resolve().parents[1] / 'roles/ks-monitor/templates/compute-alerts.yaml.j2').read_text('utf8'))
group = next(g for g in rules['spec']['groups'] if g['name'] == 'douheng.accounting')
pod = 'namespace="demo",pod="chat"'
gpu = 'node="n1",resource="nvidia_com_gpu"'
uid = 'uid="123"'
base = f'{pod},{gpu},{uid}'
labels = 'pool="test",device="A100",creator="alice"'
observed = f'{pod},{gpu},{labels}'
samples = [
    series('kube_pod_container_resource_requests{' + base + ',container="vllm"}', 2),
    series('kube_pod_status_phase{' + pod + ',' + uid + ',phase="Running"}'),
    series('kube_pod_info{' + pod + ',' + uid + ',node="n1"}'),
    series('kube_node_labels{node="n1",label_compute_douheng_cn_pool="test",label_compute_douheng_cn_model="A100"}'),
    series('kube_pod_annotations{' + pod + ',' + uid + ',annotation_kubesphere_io_creator="alice"}'),
    series('DCGM_FI_DEV_GPU_UTIL{' + pod + ',UUID="gpu-a"}', 80),
    series('DCGM_FI_DEV_GPU_UTIL{exported_namespace="demo",exported_pod="chat",UUID="gpu-b"}', 5),
]


def check(name, group_labels, value):
    return {'expr': name, 'eval_time': '2m',
            'exp_samples': [{'labels': name + '{' + group_labels + '}', 'value': value}]}


npu = pod + ',node="n1",resource="huawei_com_npu"'
chip = 'node="n1",namespace="monitoring",pod="exporter",exported_namespace="demo",pod_name="chat"'
tests = [
    {'interval': '1m', 'input_series': samples[1:3] + [
        series('kube_pod_container_resource_requests{' + npu + ',' + uid + ',container="dev"}', 8),
        series('npu_chip_info_utilization{' + chip + ',id="0"}', 0),
        series('npu_chip_info_utilization{' + chip + ',id="1"}', 60),
        series('npu_chip_info_utilization{' + chip + ',id="1",job="duplicate"}', 60),
        series('npu_chip_info_utilization{' + chip.replace('n1', 'n2') + ',id="2"}', 99),
    ], 'promql_expr_test': [
        check('douheng:gpu_cards', npu + ',' + uid, 8),
        check('douheng:gpu_observed', npu, 2),
        check('douheng:gpu_busy', npu, 60),
        check('douheng:gpu_idle', npu, 1),
    ]},
    {'interval': '1m', 'input_series': samples, 'promql_expr_test': [
        check('douheng:gpu_cards', base + ',' + labels, 2),
        check('douheng:gpu_observed', observed, 2),
        check('douheng:gpu_idle', observed, 1),
        check('douheng:gpu_busy', observed, 85),
    ]},
    {'interval': '1m', 'input_series': samples[:3], 'promql_expr_test': [
        check('douheng:gpu_cards', base, 2),
        {'expr': 'douheng:gpu_idle', 'eval_time': '2m', 'exp_samples': []},
    ]},
]

with tempfile.TemporaryDirectory() as root:
    Path(root, 'rules.yaml').write_text(yaml.safe_dump({'groups': [group]}))
    Path(root, 'test.yaml').write_text(yaml.safe_dump({'rule_files': ['rules.yaml'], 'tests': tests}))
    subprocess.run(['promtool', 'test', 'rules', 'test.yaml'], cwd=root, check=True)
