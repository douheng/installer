# PanShu Installer 第三方来源

本项目基于 [KubeSphere Installer](https://github.com/kubesphere/ks-installer) 修改。原项目代码适用 Apache License 2.0，具体文件另有许可的按其原文执行。原作者的声明保留在相关文件中。上游项目未因此为本发行版提供担保或背书。

## 安装器与 Helm

安装器包含 Ansible 角色和 Chart。运行时另包含 shell-operator、kubectl、Helm、Python 和 Ansible 等。镜像清单引用的外部组件、模型、驱动和离线包需按实际交付版本单独核查。以下为当前仓库中内嵌的 Chart 归档。

- `roles/common/files/elasticsearch-curator/elasticsearch-curator-1.3.3.tgz` — elasticsearch-curator 1.3.3
- `roles/common/files/opensearch/opensearch-2.6.0.tgz` — opensearch 2.11.0
- `roles/common/files/opensearch/opensearch-curator-1.3.3.tgz` — opensearch-curator 0.0.5
- `roles/common/files/opensearch/opensearch-dashboards-2.6.0.tgz` — opensearch-dashboards 2.9.0
- `roles/ks-devops/files/ks-devops/charts/argo-cd-4.4.0.tgz` — argo-cd 4.4.0, redis-ha 4.12.17
- `roles/ks-devops/files/ks-devops/charts/ks-devops-0.2.2.tgz` — ks-devops 0.2.2, jenkins 0.19.6, s2i 1.16.3
- `roles/ks-istio/files/jaeger/jaeger-operator-2.29.0.tgz` — jaeger-operator 2.29.0
- `roles/ks-istio/files/kiali/kiali-operator-1.50.1.tgz` — kiali-operator 1.50.1

本文件是来源索引。发布者需按实际分发物附上各组件要求的许可全文、声明和对应源码或获取方式。依赖清单本身不能替代这些材料。

## Helm 归档许可索引

归档名为交付兼容标识，版本按包内 Chart.yaml 列出。PanShu 于 2026 年修改 ks-devops 内嵌 S2I 的 values.yaml 和 templates/operator.yaml，删除共享凭据并改为安装时签发。同一归档内的 Jenkins 密码模板改为在一次渲染中复用，DevOps 两个工作负载通过 Secret 挂载配置并使用本次安装的存储和 Jenkins 凭据。其余七个 Chart 归档未改写。

以下为上游项目的 Apache 2.0 文本。分支引用仅供溯源，不能证明历史打包版本或本地变更的完整归属。OpenSearch Curator 及内嵌 Jenkins、Redis HA、S2I 的具体发行来源需在分发前复核。许可不涵盖外部模型和驱动。

- [helm/charts @ master](https://github.com/helm/charts/blob/master/LICENSE) · [随附文本](third-party/chart-licenses/helm_charts_master.txt)
- [opensearch-project/helm-charts @ opensearch-2.11.0](https://github.com/opensearch-project/helm-charts/blob/opensearch-2.11.0/LICENSE.txt) · [随附文本](third-party/chart-licenses/opensearch-project_helm-charts_opensearch-2.11.0.txt)
- [opensearch-project/helm-charts @ opensearch-dashboards-2.9.0](https://github.com/opensearch-project/helm-charts/blob/opensearch-dashboards-2.9.0/LICENSE.txt) · [随附文本](third-party/chart-licenses/opensearch-project_helm-charts_opensearch-dashboards-2.9.0.txt)
- [argoproj/argo-helm @ argo-cd-4.4.0](https://github.com/argoproj/argo-helm/blob/argo-cd-4.4.0/LICENSE) · [随附文本](third-party/chart-licenses/argoproj_argo-helm_argo-cd-4.4.0.txt)
- [DandyDeveloper/charts @ master](https://github.com/DandyDeveloper/charts/blob/master/LICENSE) · [随附文本](third-party/chart-licenses/DandyDeveloper_charts_master.txt)
- [kubesphere/ks-devops @ master](https://github.com/kubesphere/ks-devops/blob/master/LICENSE) · [随附文本](third-party/chart-licenses/kubesphere_ks-devops_master.txt)
- [jenkinsci/helm-charts @ main](https://github.com/jenkinsci/helm-charts/blob/main/LICENSE) · [随附文本](third-party/chart-licenses/jenkinsci_helm-charts_main.txt)
- [kubesphere/s2ioperator @ master](https://github.com/kubesphere/s2ioperator/blob/master/LICENSE) · [随附文本](third-party/chart-licenses/kubesphere_s2ioperator_master.txt)
- [jaegertracing/helm-charts @ jaeger-operator-2.29.0](https://github.com/jaegertracing/helm-charts/blob/jaeger-operator-2.29.0/LICENSE) · [随附文本](third-party/chart-licenses/jaegertracing_helm-charts_jaeger-operator-2.29.0.txt)
- [kiali/helm-charts @ v1.50.1](https://github.com/kiali/helm-charts/blob/v1.50.1/LICENSE) · [随附文本](third-party/chart-licenses/kiali_helm-charts_v1.50.1.txt)

## Istio 1.14.6

PanShu 于 2026 年重新封装 linux-amd64 和 linux-arm64 归档，移除携带演示私钥的 samples/certs 和 samples/jwt-server。保留根目录 LICENSE、istioctl 和安装清单。归档名兼容原离线安装路径，压缩包校验值已改变。

## 归档比对记录

[原始包与哈希](third-party/CHARTS.md)按 KubeSphere Installer 固定提交核对。Curator 的直接来源可追溯至该快照。这不等同于确认其独立发布者。内嵌 Jenkins、Redis HA、S2I 的原始内容也以该快照为准。不得据此推定其包含或引用的全部镜像、模型和其他第三方材料都由同一许可证覆盖。
