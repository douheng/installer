# 斗衡 DouHeng 安装器

[官网](https://douheng.cn/) · [下载中心](https://douheng.cn/download/) · [使用文档](https://docs.douheng.cn/docs/) · [快速开始](https://docs.douheng.cn/docs/v1.0/start.html) · [核心仓库](https://github.com/douheng/douheng)

本仓库提供斗衡 DouHeng 的 Ansible 角色、Helm 模板和组件就绪检查。KT Web 负责收集配置、准备镜像，并按需创建 Kubernetes 集群。集群就绪后，安装器在集群内部署斗衡 API、控制器、控制台及所选组件。

[English](README_en.md) · [版本记录](VERSIONS.md) · [路线图](ROADMAP.md) · [参与贡献](CONTRIBUTING.md)

[直接获取 AMD64 / ARM64 制品与校验清单](https://github.com/douheng/douheng#快速安装)

![斗衡系统架构](docs/images/architecture-zh.svg)

## 安装与验收

| 环境 | KT Web 操作 |
| --- | --- |
| 尚无 Kubernetes | [新建集群](https://docs.douheng.cn/docs/v1.0/kt-web.html)，选择 Kubernetes 版本并勾选斗衡，配置节点、仓库和离线制品 |
| 已有 Kubernetes | [在已有集群上安装斗衡](https://docs.douheng.cn/docs/v1.0/existing.html)，核对集群上下文和节点，选择镜像来源及平台组件 |

~~~mermaid
flowchart LR
    A[KT Web] --> B[新建 Kubernetes 集群]
    A --> C[检测已有集群]
    B --> D[斗衡安装器]
    C --> D
    D --> E[部署核心服务和所选组件]
    E --> F[检查就绪状态]
~~~

### 提交安装前

1. **确认目标集群。** 新建时核对节点角色、CPU 架构和 Kubernetes 版本。已有集群先执行 `kubectl config current-context` 和 `kubectl get nodes`，与向导的检测结果逐项比对。
2. **确认镜像来源。** [离线安装](https://docs.douheng.cn/docs/v1.0/offline.html)时，核对制品版本和架构。复用私有仓库前确认节点能拉取对应镜像。没有仓库时，可按[部署 Zot](https://docs.douheng.cn/docs/v1.0/zot.html)准备。
3. **预览配置。** 新建集群时勾选「将斗衡 v1.0.0 配置写入 YAML」，按需选择监控、告警和算力中心。提交前在预览页核对组件和镜像仓库地址。

### 安装后验收

按[验收清单](https://docs.douheng.cn/docs/v1.0/verify.html)检查节点、控制台和可选监控组件。若节点已就绪但斗衡仍在等待，先查看平台命名空间内的副本和事件。

```sh
kubectl -n douheng-system get deploy,pods,pvc
kubectl -n douheng-system get events --sort-by=.metadata.creationTimestamp
```

遇到 `ImagePullBackOff` 时，按事件中的完整镜像地址核对仓库、标签和拉取权限。若监控 PVC 一直处于 `Pending`，使用 `kubectl describe pvc -n douheng-system <PVC名称>` 查看绑定事件和存储类。

- [核心镜像与拉取策略](docs/douheng-core-images.md) · [组件配置](deploy/cluster-configuration.yaml) · [初始登录和升级](RELEASE.md)
- 旧环境若仍使用 `panshu-system` 或 `kubesphere-system`，先备份并核对资源迁移方案。以下步骤供已采用 `douheng-system` 的集群使用。

### 旧版本离线升级

升级前备份 etcd、持久卷、Helm 版本、ClusterConfiguration 和现有配置。将配套镜像导入各节点并核对镜像 ID。仅替换安装器镜像会沿用旧权限，可能导致 Helm 渲染失败。先对照 [部署清单](deploy/kubesphere-installer.yaml) 补齐 ks-installer 缺少的只读权限，保留已有自定义规则。以下命令均应返回 yes。

```sh
sa=system:serviceaccount:douheng-system:ks-installer
kubectl auth can-i list runtimeclasses.node.k8s.io --as="$sa"
for verb in get list watch; do
  kubectl auth can-i "$verb" clusters.cluster.kubesphere.io --as="$sa"
done
```

保留原有 ClusterConfiguration，按需更新显式指定的镜像。成员集群会沿用已有 douheng-config 中的 clusterName，显式设置的 multicluster.clusterName 优先。遥测默认关闭，仅在明确配置 telemetry_enabled 为 true 时开启。升级后核对各组件的实际镜像、就绪状态、登录、成员名称、监控历史与 PVC 绑定。

## 来源与许可

基于 [KubeSphere Installer](https://github.com/kubesphere/ks-installer) 开发。默认采用 [Apache License 2.0](LICENSE)，单独列明的原创组件适用[许可范围](LICENSING.md)中的条款。部分文件沿用原名 PanShu（磐枢）。

[DouHeng Core](https://github.com/douheng/douheng) · [Console](https://github.com/douheng/console) · [项目仓库](https://github.com/douheng/installer) · [版权](COPYRIGHT) · [归属声明](NOTICE) · [修改记录](MODIFICATIONS.md) · [第三方来源](THIRD_PARTY_NOTICES.md) · [许可范围](LICENSING.md) · [商业使用](COMMERCIAL.md) · [补充说明](SUPPLEMENT.md) · [品牌使用](TRADEMARK.md)
