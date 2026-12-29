# 复用已有的 Ascend NPU Exporter

在已有 Prometheus 采集 NPU 指标时，将以下字段合并到 ClusterConfiguration 的 spec 下。请替换成集群内部可达的实际 Prometheus 地址。

```yaml
compute:
  enabled: true
  vendor: ascend
  npuSource: exporter
  agent:
    enabled: false
  monitoring:
    mode: external
    endpoint: http://prometheus.monitoring.svc:9090
```

- 默认 auto 保留现有 Agent 部署选择，支持读取已有 Exporter 并与 Agent 交叉核对。
- exporter 通过现有 Prometheus 查询单卡归属及序列号，不渲染 Ascend Agent。已有 Ascend Agent 的集群升级时切换此模式会移除该发布管理的 Ascend Agent。如需保留，请使用 auto。
- agent 关闭 Exporter 的单卡归属及序列号查询。利用率和进程计数仍由监控接口提供。需要 Agent 时显式设置 agent.enabled 并准备对应架构镜像。
- 混合集群可设置 vendor 为 mixed，npuSource 为 exporter 并启用 agent，以保留符合条件的 NVIDIA Agent。
- 此功能无需新增 AMD64 或 ARM64 离线镜像，不安装第二套 Exporter。外部监控模式会更新平台使用的监控地址，升级时沿用原有地址即可。

## 数据要求

通过 Prometheus 查询 npu_container_info、npu_chip_info_serial_number、npu_chip_info_process_info_num 和 npu_chip_info_utilization。建议每 30 秒抓取一次。超过 90 秒的样本不用于实时判断。缺少指标时检查采集状态和标签，不要将未知值补零。

归属需要 node、npuID、exported_namespace（未重命名时用 namespace）、pod_name、container_name 和完整的 containerID。序列号需要 node、id、serial_number。处理项目和容器信息时应限制跨项目 assignments 读取权限。
