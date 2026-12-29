# 外部 Prometheus 算力计量

内置监控随安装加载计量规则。外部监控默认只读。使用 Prometheus Operator 时，确认目标命名空间、ruleNamespaceSelector 和 ruleSelector，确认尚无同名记录规则，再在安装配置的 spec 下按实际环境填写。例如

```yaml
compute:
  monitoring:
    mode: external
    endpoint: http://prometheus-operated.monitoring.svc:9090
    accountingRules:
      namespace: monitoring
      labels:
        release: kube-prometheus-stack
```

显式配置 accountingRules 后，安装器需要目标命名空间的 PrometheusRule 写权限，仅应用 douheng-compute-accounting。规则来自镜像内 roles/ks-monitor/templates/compute-alerts.yaml.j2 的 spec.groups 中 douheng.accounting 组，无需拉取新镜像，适用于 AMD64 和 ARM64。移除配置不会删除已有规则。普通 Prometheus 可将该组单独放在规则文件的 groups 下，由监控管理员加载。

在 Prometheus 规则页确认五条 douheng:gpu_ 记录规则均正常，每分钟求值一次。需有 kube-state-metrics 的容器资源请求、Pod 阶段及信息指标。利用率还依赖带 Pod 归属的 DCGM 或 NPU Exporter 采样。启用后从新样本开始累计，不补历史。代理不支持 /api/v1/rules 时页面无法核验规则。
