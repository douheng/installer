# PanShu Installer 修改记录

PanShu 贡献者在 2026 年修改了本发行版。提供安装角色、离线部署模板和加速卡环境检查。 本次整理了品牌拼写、许可索引与镜像内的声明文件。

斗衡公开仓库以独立源码快照起始，以下修改记录中的基线提交和历史文件名来自原开发仓库。公开快照更新了斗衡品牌、安装和接口标识，保留原有版权与许可声明。

下列路径相对原开发仓库基线 `9886412bc9031d38f803dcd27a1578c01f3d18bf` 已有修改（v1.8.0 整理时）。 这里只列基线中存在且当前仍保留的修改文件。新增、删除和第三方 vendor 依赖的变更可用 `git diff --no-renames --name-status 9886412b` 核对。数据文件及锁文件的变更在此单列记录，避免破坏格式。

- `.gitignore`
- `README.md`
- `README_zh.md`
- `controller/installRunner.py`
- `deploy/cluster-configuration.yaml`
- `deploy/kubesphere-installer.yaml`
- `playbooks/metrics_server.yaml`
- `roles/check-result/tasks/main.yaml`
- `roles/check-result/templates/welcome.j2`
- `roles/common/defaults/main.yaml`
- `roles/common/files/minio-ha/templates/_helpers.tpl`
- `roles/common/files/minio-ha/templates/ingress.yaml`
- `roles/common/files/redis-ha/templates/redis-ha-pdb.yaml`
- `roles/common/files/redis-ha/values.yaml`
- `roles/common/tasks/common-install.yaml`
- `roles/common/tasks/escurator-install.yaml`
- `roles/common/tasks/fluentbit-install.yaml`
- `roles/common/tasks/get_old_config.yaml`
- `roles/common/tasks/init-namespaces.yaml`
- `roles/common/tasks/main.yaml`
- `roles/common/tasks/minio-install.yaml`
- `roles/common/tasks/minio-migration.yaml`
- `roles/common/tasks/mysql-install.yaml`
- `roles/common/tasks/openldap-install.yaml`
- `roles/common/tasks/openldap-migration.yaml`
- `roles/common/tasks/opensearch-install.yaml`
- `roles/common/tasks/pv-migration.yaml`
- `roles/common/tasks/redis-install.yaml`
- `roles/common/tasks/redis-migration.yaml`
- `roles/common/templates/etcd.yaml.j2`
- `roles/common/templates/minio.yaml.j2`
- `roles/common/templates/mysql.yaml.j2`
- `roles/common/templates/openldap.yaml.j2`
- `roles/common/templates/redis.yaml.j2`
- `roles/download/defaults/main.yml`
- `roles/edgeruntime/tasks/kubeedge.yaml`
- `roles/gatekeeper/files/gatekeeper/templates/gatekeeper-admin-podsecuritypolicy.yaml`
- `roles/gatekeeper/files/gatekeeper/templates/gatekeeper-controller-manager-poddisruptionbudget.yaml`
- `roles/gatekeeper/files/gatekeeper/templates/gatekeeper-manager-role-clusterrole.yaml`
- `roles/gatekeeper/tasks/main.yaml`
- `roles/ks-auditing/tasks/main.yaml`
- `roles/ks-core/config/tasks/ks-restart.yaml`
- `roles/ks-core/config/tasks/main.yaml`
- `roles/ks-core/config/templates/ks-alerting-migration.yaml.j2`
- `roles/ks-core/config/templates/ks-openpitrix-upgrade.yaml.j2`
- `roles/ks-core/config/templates/kubesphere-config.yaml.j2`
- `roles/ks-core/init-token/tasks/main.yaml`
- `roles/ks-core/ks-core/files/ks-core/Chart.yaml`
- `roles/ks-core/ks-core/files/ks-core/templates/NOTES.txt`
- `roles/ks-core/ks-core/files/ks-core/templates/ks-apiserver.yml`
- `roles/ks-core/ks-core/files/ks-core/templates/ks-console-config.yml`
- `roles/ks-core/ks-core/files/ks-core/templates/ks-console.yml`
- `roles/ks-core/ks-core/files/ks-core/templates/ks-controller-manager.yaml`
- `roles/ks-core/ks-core/files/ks-core/templates/ks-router-config.tpl`
- `roles/ks-core/ks-core/files/ks-core/templates/kubesphere-config.yaml`
- `roles/ks-core/ks-core/files/ks-core/templates/webhook.yaml`
- `roles/ks-core/ks-core/files/ks-core/values.yaml`
- `roles/ks-core/ks-core/tasks/main.yaml`
- `roles/ks-core/ks-core/templates/custom-values-ks-core.yaml.j2`
- `roles/ks-core/ks-core/templates/ks-upgrade.yaml.j2`
- `roles/ks-core/meta/main.yaml`
- `roles/ks-core/prepare/files/ks-init/generate-kubeconfig.sh`
- `roles/ks-core/prepare/files/ks-init/ks-vpa.yaml`
- `roles/ks-core/prepare/tasks/main.yaml`
- `roles/ks-devops/tasks/check_sonar.yaml`
- `roles/ks-devops/tasks/main.yaml`
- `roles/ks-devops/templates/argo-cd-values.yaml.j2`
- `roles/ks-devops/templates/ks-devops-values.yaml.j2`
- `roles/ks-events/tasks/main.yaml`
- `roles/ks-istio/tasks/main.yaml`
- `roles/ks-logging/tasks/logsidecar.yaml`
- `roles/ks-logging/tasks/main.yaml`
- `roles/ks-migration/tasks/main.yaml`
- `roles/ks-migration/templates/ks-devops-migration.yaml.j2`
- `roles/ks-migration/templates/ks-upgrade.yaml.j2`
- `roles/ks-monitor/files/gpu-monitoring/gpu-dashboards/nvidia-gpu-dcgm-exporter-clusterdashboard.yaml`
- `roles/ks-monitor/files/prometheus/alertmanager/alertmanager-alertmanager.yaml`
- `roles/ks-monitor/files/prometheus/alertmanager/alertmanager-podDisruptionBudget.yaml`
- `roles/ks-monitor/files/prometheus/grafana/grafana-deployment.yaml`
- `roles/ks-monitor/files/prometheus/kube-state-metrics/kube-state-metrics-clusterRole.yaml`
- `roles/ks-monitor/files/prometheus/kube-state-metrics/kube-state-metrics-deployment.yaml`
- `roles/ks-monitor/files/prometheus/kubernetes/kubernetes-prometheusRule.yaml`
- `roles/ks-monitor/files/prometheus/kubesphere/kubesphere-serviceMonitorKsApiserver.yaml`
- `roles/ks-monitor/files/prometheus/kubesphere/kubesphere-serviceMonitorKsControllerManager.yaml`
- `roles/ks-monitor/files/prometheus/node-exporter/node-exporter-daemonset.yaml`
- `roles/ks-monitor/files/prometheus/prometheus-operator/prometheus-operator-0alertmanagerConfigCustomResourceDefinition.yaml`
- `roles/ks-monitor/files/prometheus/prometheus-operator/prometheus-operator-0alertmanagerCustomResourceDefinition.yaml`
- `roles/ks-monitor/files/prometheus/prometheus-operator/prometheus-operator-0podmonitorCustomResourceDefinition.yaml`
- `roles/ks-monitor/files/prometheus/prometheus-operator/prometheus-operator-0probeCustomResourceDefinition.yaml`
- `roles/ks-monitor/files/prometheus/prometheus-operator/prometheus-operator-0prometheusCustomResourceDefinition.yaml`
- `roles/ks-monitor/files/prometheus/prometheus-operator/prometheus-operator-0prometheusruleCustomResourceDefinition.yaml`
- `roles/ks-monitor/files/prometheus/prometheus-operator/prometheus-operator-0servicemonitorCustomResourceDefinition.yaml`
- `roles/ks-monitor/files/prometheus/prometheus-operator/prometheus-operator-0thanosrulerCustomResourceDefinition.yaml`
- `roles/ks-monitor/files/prometheus/prometheus-operator/prometheus-operator-clusterRole.yaml`
- `roles/ks-monitor/files/prometheus/prometheus-operator/prometheus-operator-clusterRoleBinding.yaml`
- `roles/ks-monitor/files/prometheus/prometheus-operator/prometheus-operator-deployment.yaml`
- `roles/ks-monitor/files/prometheus/prometheus/prometheus-podDisruptionBudget.yaml`
- `roles/ks-monitor/files/prometheus/prometheus/prometheus-prometheus.yaml`
- `roles/ks-monitor/files/prometheus/thanos-ruler/thanos-ruler-podDisruptionBudget.yaml`
- `roles/ks-monitor/files/prometheus/thanos-ruler/thanos-ruler-thanosRuler.yaml`
- `roles/ks-monitor/tasks/alert-migrate.yaml`
- `roles/ks-monitor/tasks/cleanup.yaml`
- `roles/ks-monitor/tasks/etcd.yaml`
- `roles/ks-monitor/tasks/generate_manifests.yaml`
- `roles/ks-monitor/tasks/gpu-monitoring.yaml`
- `roles/ks-monitor/tasks/ks-istio-monitoring.yaml`
- `roles/ks-monitor/tasks/main.yaml`
- `roles/ks-monitor/tasks/monitoring-dashboard.yaml`
- `roles/ks-monitor/tasks/notification-manager.yaml`
- `roles/ks-monitor/tasks/prometheus-operator.yaml`
- `roles/ks-monitor/tasks/prometheus-stack.yaml`
- `roles/ks-monitor/tasks/prometheus.yaml`
- `roles/ks-monitor/tasks/thanos-ruler.yaml`
- `roles/ks-monitor/templates/alertmanager-alertmanager.yaml.j2`
- `roles/ks-monitor/templates/alertmanager-podDisruptionBudget.yaml.j2`
- `roles/ks-monitor/templates/custom-values-gpu-monitoring.yaml.j2`
- `roles/ks-monitor/templates/grafana-deployment.yaml.j2`
- `roles/ks-monitor/templates/kube-state-metrics-deployment.yaml.j2`
- `roles/ks-monitor/templates/node-exporter-daemonset.yaml.j2`
- `roles/ks-monitor/templates/prometheus-operator-deployment.yaml.j2`
- `roles/ks-monitor/templates/prometheus-podDisruptionBudget.yaml.j2`
- `roles/ks-monitor/templates/thanos-ruler-podDisruptionBudget.yaml.j2`
- `roles/ks-monitor/templates/thanos-ruler-thanosRuler.yaml.j2`
- `roles/ks-multicluster/files/kubefed/federatedcrds/configs.notification.kubesphere.io.yaml`
- `roles/ks-multicluster/files/kubefed/federatedcrds/receivers.notification.kubesphere.io.yaml`
- `roles/ks-multicluster/files/kubefed/kubefed/charts/controllermanager/templates/deployments.yaml`
- `roles/ks-multicluster/files/notification/update_federated_crds.sh`
- `roles/ks-multicluster/tasks/main.yml`
- `roles/ks-multicluster/tasks/notification-manager.yaml`
- `roles/ks-multicluster/templates/tower.yaml.j2`
- `roles/ks-network/topology/weave-scope/tasks/main.yaml`
- `roles/metrics-server/tasks/main.yml`
- `roles/metrics-server/templates/metrics-server.yaml.j2`
- `roles/openpitrix/tasks/main.yaml`
- `roles/openpitrix/templates/ks-openpitrix-import.yaml.j2`
- `roles/preinstall/tasks/main.yaml`
- `roles/telemetry/tasks/main.yaml`
- `scripts/check_cluster_status.sh`
- `scripts/kubesphere-delete.sh`

2026 年发布准备：归档上游 CI 工作流，更新初始账号、控制台公共参数和安装提示。详见 [RELEASE.md](RELEASE.md)。

## v1.8.1 许可说明准备

对[清单](LICENSING.md)中的原创实现增加单独许可标记，保留上游文本和既有授权。本说明不改变已发布的 v1.8.0。

## PanShu 公开前安全复核（2026）

通知组件按安装签发并复用证书，修改 MinIO、Redis、SonarQube 和 Harbor 凭据处理，为成对升级的控制台与 API 增加 OAuth Secret 支持。修改原内嵌 MinIO 和通知 Chart 的模板及默认配置，保留原始归属。
