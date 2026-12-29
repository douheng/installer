> 以下配置适用于全新安装。核心命名空间为 `douheng-system`，算力 CRD 组为 `compute.douheng.cn`。已有 `panshu-system` 或 `kubesphere-system` 的集群不能直接替换镜像升级。更改 CRD 组不会自动迁移旧对象，升级前需另行备份和迁移自研资源、权限、标签及配置，并核对持久卷绑定。验证迁移结果前请保留原 CRD 和命名空间。

# 核心镜像与拉取策略持久化

ks-installer 的 shell-operator 监听 ClusterConfiguration 的 add/update 事件，过滤字段为 `.spec`。安装器重新启动后的对象同步也可能触发执行。核心角色会重新生成 Helm values 并执行 `helm upgrade --install ks-core`，不会把 Deployment 上的手工修改反向写入 ClusterConfiguration。

`roles/download/defaults/main.yml` 原本指定 `ks_image_pull_policy: Always`，优先于 Chart 自带的 `IfNotPresent`。因此两个现象都可以由安装器重新应用期望配置解释；Kubernetes 普通的 Pod/节点重启本身不会把 Deployment 中保存的镜像或拉取策略改回旧值。应从安装器日志、Deployment managedFields 及 Helm release 确认实际写入方；外部 GitOps 也可能覆盖这些字段。

## 已有 v3.4.1 集群

先备份当前配置：

```powershell
kubectl -n douheng-system get cc ks-installer -o yaml > ks-installer-before.yaml
```

在仓库根目录执行：

```powershell
kubectl -n douheng-system patch cc ks-installer --type merge --patch-file ks-installer/deploy/douheng-core-images-patch.yaml
```

该 merge patch 仅配置 Console 镜像及三个核心 Deployment 的公共拉取策略，保留其他已有配置和两个后端的镜像选择。现有 v3.4.1 安装器已经支持这些顶层变量：控制器把 `spec` 写成 Ansible extra vars，模板把它们写入 Helm values。因此现有集群采用该修复不必先替换安装器镜像（前提是当前集群已采用斗衡核心命名空间）。

若镜像位于私有仓库，请先把补丁中的 `ks_console_repo` 改为实际地址，例如 `registry.example.com/douheng/dh-console`，标签仍填 `v1.1.0`。`dh-console` 是未限定仓库名，不是“本机 Docker Desktop 镜像”的引用。使用本地镜像时，须将镜像导入每个可能运行 Console 的节点所用的容器运行时；Docker Desktop 的本机镜像不会自动出现在远端集群的 containerd 中。

## 新安装与二开镜像

默认拉取策略现已改为 `IfNotPresent`。新安装配置显式声明了该策略，并给出三个核心组件的 `*_repo`、`*_tag` 覆盖示例。不要把带 `:tag` 的完整镜像名放入 `*_repo`。

如需替换后端，在同一个 ClusterConfiguration.spec 中设置 `ks_apiserver_repo`、`ks_apiserver_tag`、`ks_controller_manager_repo`、`ks_controller_manager_tag`。所有核心组件共用 `ks_image_pull_policy`，可显式选 `Always`、`IfNotPresent` 或 `Never`。

## 验证与回退

```powershell
kubectl -n douheng-system logs deploy/dh-installer --tail=200
kubectl -n douheng-system get deploy dh-console dh-apiserver dh-controller-manager -o custom-columns='NAME:.metadata.name,IMAGE:.spec.template.spec.containers[*].image,PULL:.spec.template.spec.containers[*].imagePullPolicy'
kubectl -n douheng-system rollout status deploy/dh-console
```

记录生效结果，在维护窗口重启安装器后再次检查相同字段；需要完整集群重启验证时安排维护窗口。不要为了修复镜像问题删除安装器或取消正常的核心资源调谐。

回退也应修改 ClusterConfiguration 的这些字段。需要重新使用默认镜像时，可以用 merge patch 将新增的 `ks_console_repo`、`ks_console_tag` 设为 `null`；公共策略可以继续保持 `IfNotPresent`。同一个标签更换镜像内容时，`IfNotPresent` 可能复用节点上的旧镜像，应发布新标签或使用不可变 digest 方案；当前 repo/tag 配置按标签拼接，不直接支持完整 digest 覆盖。

已有 DouHeng 集群可使用 KT 替换旧安装器。KT 会等待旧 Deployment 及其 Pod 退出。
如果直接使用独立安装清单，先删除旧安装器，再应用清单。

```sh
kubectl -n douheng-system delete deployment ks-installer --ignore-not-found --cascade=foreground --wait --timeout=180s
kubectl apply -f deploy/kubesphere-installer.yaml
```

### 核心 Service 地址迁移

新装集群会直接创建 `dh-apiserver`、`dh-console` 和 `dh-controller-manager`。
已有集群升级后会暂时保留旧 Service。每对新旧 Service 使用同一组 Pod，旧
Console Service 在过渡期继续占用原来的 NodePort。安装器会先验证新控制器
地址的 TLS，再将准入 Webhook 切到新地址。

确认集群代理、成员集群 Agent、自动化脚本和自定义 OAuth 回调等调用方都已迁移后，
在 `ClusterConfiguration.spec`（KT YAML 的 `ClusterConfiguration` 文档）中设置：

```yaml
common:
  core:
    services:
      cleanupLegacy: true
```

保留 `common` 和 `core` 下原有其他设置。安装器会将 NodePort 移到
`dh-console` 并清理旧 Service。切换 NodePort 时可能短暂中断。

## v1.3.0 可选推理镜像

先把独立 OCI 扩展导入私有仓库。合并以下字段到现有 ClusterConfiguration.spec，项目应已创建并限于可信操作员。基础镜像列表不包含 vLLM 或模型权重。

```yaml
ai_projects: [inference]
ai_vllm_image: registry.example.com/ai/vllm-openai:v0.11.0
ai_prometheus: http://prometheus-operated.kubesphere-monitoring-system.svc:9090
```

v1.8.0 新服务通过 spec.runtime 引用 ai_studio_catalog 中的 vLLM 镜像 ID。登记 GPU 镜像时使用 device=gpu，4090 使用 arch=amd64。950DT 使用独立验证的 device=npu、arch=arm64 镜像及 ascend RuntimeClass。先升级 ai-resources.yaml 中的 CRD，再更新后端和控制台。默认镜像用于扫描回退及旧服务。基础包不含任何推理引擎或模型权重。NVIDIA 和昇腾离线制品的制作流程见 douheng/install/extensions/vllm/README.md。

默认项目列表为空，不启动推理控制器。清空列表前先清理服务及模型登记。内置监控同步安装推理 ServiceMonitor 和卡时记录规则。打包和离线导入脚本见 douheng 同分支的 install/extensions/vllm。

## v1.8.0 可选 AI 开发实例

将所需字段合入 ClusterConfiguration.spec。导入脚本和镜像制作说明见 douheng 同版本 install/extensions/studio。镜像按需独立导入，允许只配置一种开发工具，不要求启用 vLLM。

```yaml
ai_projects: [research]
ai_jupyter_image: registry.example.com/ai/jupyterlab:v1.5.0
ai_code_image: registry.example.com/ai/code-server:v1.5.0
# ai_studio_domain: studio.example.com
```

仅开放给可信团队的专用项目，工作空间和实例凭据在项目内按 Kubernetes 权限共享。准备支持 UID 1000 写入的持久卷和镜像拉取权限。默认仅通过端口转发访问。配置域名前准备通配 DNS、支持 WebSocket 的默认 Ingress 控制器和通配 TLS 证书。GPU 编程需换用包含 CUDA 和目标框架的兼容镜像。清空项目或镜像配置前先删除实例，按需保留独立 PVC。

## v1.8.0 在线管理与离线安装

启用算力中心后，管理员可从「系统配置」选择开放项目、镜像、默认工作空间容量和存储类。首次保存前使用安装配置，ai_workspace_class 为空时使用集群默认存储类，ai_workspace_gi 默认为 20。保存后以安装命名空间下的 dh-ai-settings 为准，安装器升级不覆盖该 ConfigMap。迁移或卸载平台前请保留此对象。切换镜像和域名可能导致现有实例重新部署，建议在维护窗口操作。

使用者需有 ai.douheng.cn 的 settings 读取权限（集合访问需要 list），以及对应项目内开发实例、存储卷或推理资源的权限。开放项目不会自动授权成员。管理员还需 settings 更新、environment 读取及 imagechecks 创建权限。仅向可信平台管理员开放配置和检测操作。检测容器在安装命名空间使用默认服务账号的镜像凭证，实际业务项目也需要自己的拉取权限。检测成功只代表选定架构的一个节点能拉取并运行 /bin/true。

JupyterLab、VS Code Web 和 vLLM 均按需独立导入，基础制品不包含这些大镜像。详见同版本 douheng 仓库 install/extensions/README.md。混合集群请使用多架构索引。

### 算力中心初始化向导

新装后从系统配置进入初始化向导，依次核对控制器、开放项目、存储与访问、镜像和开发模板。已有集群以 dh-ai-settings 保存的配置为准。开放项目不会授予成员读取 Pod 或 ResourceQuota 的权限。工作台按项目分别检查这两项权限。

离线部署时使用独立的 studio 和 vllm 扩展制品，基础包不需要附带开发或推理镜像。导入时按目标节点选择 amd64 或 arm64，只有已在仓库合并多架构索引的镜像才登记为 multi。仅做开发可跳过推理。初始化检查不启动工作负载，手动检测镜像会创建临时检测容器。

### 离线导入与推理验证

在开放项目中准备只读模型卷。选择卷和相对目录导入，目录内需含 config.json、完整 safetensors 权重、分词器和对应的对话模板。模型中心只登记位置，不复制权重。扫描会顺序读取文件计算摘要，建议在低峰期导入大模型。可在安装配置中指定 ai_model_scan_image 为内网已有的 Python 3.9+ 镜像，需提供 python3 和可写的终止日志。留空沿用推理镜像。混合集群需支持卷所在节点的架构。
扫描完成后核对权重体积及模板提示，选择可用资源池部署。首次使用集群内部访问，待就绪后通过模型体验发送消息。集群内示例仅供可信网络使用，不要直接对公网开放无鉴权端口。
