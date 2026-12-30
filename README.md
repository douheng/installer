# 斗衡 DouHeng 安装器

[官网](https://douheng.cn/) · [使用文档](https://docs.douheng.cn/docs/) · [快速开始](https://docs.douheng.cn/docs/v1.0/start.html) · [核心仓库](https://github.com/douheng/douheng)

本仓库维护斗衡安装角色、Helm 模板和组件就绪检查。KT Web 负责收集配置，安装器在集群内部署核心服务及所选组件。

## 安装与验收

| 环境 | KT Web 操作 |
| --- | --- |
| 尚无 Kubernetes | [新建集群](https://docs.douheng.cn/docs/v1.0/kt-web.html)，选择 Kubernetes 版本并勾选斗衡，配置节点、仓库和离线制品 |
| 已有 Kubernetes | [在已有集群上安装斗衡](https://docs.douheng.cn/docs/v1.0/existing.html)，核对集群上下文和节点，选择镜像来源及平台组件 |

安装后按[验收清单](https://docs.douheng.cn/docs/v1.0/verify.html)检查节点、控制台和可选监控组件。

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
