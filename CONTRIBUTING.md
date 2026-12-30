# 参与斗衡 / Contributing

1. 先搜索[已有问题](https://github.com/douheng/douheng/issues)。报告时请说明仓库、产品版本、架构、操作系统、Kubernetes 版本与最短复现步骤。请勿上传令牌、密码、私钥或完整 kubeconfig。
2. 从 `main` 创建工作分支。每个 PR 聚焦一个问题，保留原作者声明和许可，说明兼容性、验证结果与回退办法。
3. 在仓库根目录运行下列检查，并对改动路径做实际验证。未验证的环境请明确列出。

```sh
python -m unittest discover -s tests -p test_compatibility.py
```

Open a focused pull request with reproduction steps, tests and expected behavior. Redact credentials and avoid posting vulnerabilities in public issues.

[项目说明](README.md) · [路线图](ROADMAP.md)


---

## 上游历史贡献说明（仅供参考）

# Contributing

Welcome to kubesphere/ks-installer! To learn more about contributing to the [ks-installer code repo](README.md), check out the [Developer Guide](https://github.com/kubesphere/community/tree/master/developer-guide/development).

The [KubeSphere community repo](https://github.com/kubesphere/community) contains information about how to get started, how the community organizes, and more.

# Manual Test

If you want to test against a component with `ks-installer`. Please follow these steps:

* Create a new git feature branch
* Change the Docker image tags of your desired component in file [main.yml](roles/download/defaults/main.yml)
* Build the Docker image of `ks-installer`
    * Please provide a accessible image path, e.g. `make all -e REPO=surenpi/ks-installer`
* Create a Kubernetes cluster without KubeSphere
    * Install a [k3s](https://github.com/k3s-io/k3s/) might be easy solution for the test purpose
* Install the ks-installer
    * Switch the image to your desired one in file `deploy/kubesphere-installer.yaml`
    * Install it via: `kubectl apply -f deploy/`

## DouHeng contributions

Read [LICENSING.md](LICENSING.md) before contributing. For files listed under the DouHeng Community License, agree on contribution and redistribution rights in writing before submission. This notice does not relicense existing contributions.
