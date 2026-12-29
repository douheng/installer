"""Recover only completed OpenEBS helpers blocking a Prometheus PVC."""
import re


def recover(api, claim, delete_options):
    meta = claim.metadata
    annotations = meta.annotations or {}
    if (not re.fullmatch(r'prometheus-k8s-db-prometheus-k8s-[0-9]+', meta.name)
            or claim.status.phase != 'Pending' or meta.deletion_timestamp
            or claim.spec.volume_name or not meta.uid
            or annotations.get('volume.kubernetes.io/storage-provisioner',
                               annotations.get('volume.beta.kubernetes.io/storage-provisioner')) != 'openebs.io/local'):
        return False
    name = 'init-pvc-' + meta.uid
    events = api.list_namespaced_event(
        meta.namespace, field_selector='involvedObject.uid=' + meta.uid + ',reason=ProvisioningFailed',
        _request_timeout=6).items
    conflicts = [e for e in events if 'pods "' + name + '" already exists' in (e.message or '')]
    if not conflicts:
        return False
    pod = api.read_namespaced_pod(name, 'kube-system', _request_timeout=6)
    if (pod.status.phase != 'Succeeded' or pod.metadata.deletion_timestamp
            or not any((e.last_timestamp or e.event_time or e.metadata.creation_timestamp)
                       >= pod.metadata.creation_timestamp for e in conflicts)):
        return False
    # A different helper may have been created with the same name in the meantime.
    api.delete_namespaced_pod(name, 'kube-system', body=delete_options(pod.metadata.uid),
                              _request_timeout=6)
    print('Removed completed helper', name)
    return True


def main():
    from kubernetes import client, config
    config.load_incluster_config()
    api = client.CoreV1Api()
    for claim in api.list_namespaced_persistent_volume_claim(
            'kubesphere-monitoring-system', _request_timeout=8).items:
        try:
            recover(api, claim, lambda uid: client.V1DeleteOptions(
                preconditions=client.V1Preconditions(uid=uid)))
        except client.ApiException as exc:
            if exc.status not in (404, 409):
                raise


if __name__ == '__main__':
    main()
