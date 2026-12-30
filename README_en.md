# DouHeng Installer

[简体中文](README.md) · [Installation guide](https://docs.douheng.cn/docs/v1.0/start.html) · [Download center](https://douheng.cn/download/) · [Issues](https://github.com/douheng/douheng/issues)

KT prepares hosts and a registry. This installer applies Ansible roles and Helm templates for the API server, controllers, console and optional monitoring components.



## Install or connect

[Choose your architecture and download the matching archives and checksums](https://github.com/douheng/douheng#快速安装).

Run `uname -m` on the Linux installer host. Save the checksum file as `SHA256SUMS` next to the two archives. Verify both files before extracting only KT. For x86_64 replace the archive below with `kt-amd64.tar.gz`.

```sh
sha256sum -c SHA256SUMS && tar -xzf kt-arm64.tar.gz
```

After successful extraction, run `./kt web --bind 127.0.0.1 --port 9680` as root. Open http://127.0.0.1:9680 on that host or use an SSH tunnel. Choose a new cluster or confirm the active Kubernetes context before installing on an existing cluster. Close KT Web after installation and change the initial administrator password.

The ARM64 bundle includes KT 4.0.0, Prometheus and Alertmanager. Image platforms and artifact detection were checked. A full installation on ARM hardware is pending.

## Verify and contribute

Check `kubectl get nodes` and `kubectl -n douheng-system get deploy,pods,pvc`. For inference, confirm a ready replica and test a request. For development, run the following from this repository.

```sh
python -m unittest discover -s tests -p test_compatibility.py
```

[Version notes](VERSIONS.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md)

DouHeng builds on KubeSphere 3.4.1. KT builds on KubeKey. Review the terms for each component before redistribution.

[License](LICENSE) · [Component terms](LICENSING.md) · [Third-party notices](THIRD_PARTY_NOTICES.md)
