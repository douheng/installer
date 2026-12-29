# DouHeng 离线 NVIDIA 监控

启用内置 Prometheus 后，安装器默认创建 `douheng-gpu-smi` DaemonSet、Service 和 ServiceMonitor。采集器复用当前 dh-installer 镜像，不从公网下载软件，不申请 GPU 卡数。确保监控命名空间可以拉取该镜像。

节点需预装 NVIDIA 驱动、NVIDIA Container Toolkit 和 Device Plugin。采集器使用插件的 RuntimeClass 和 NVIDIA utility 能力，在非 root 容器中执行 nvidia-smi。容器只读挂载宿主机 /lib 和 /lib64，使用宿主机 glibc 加载驱动工具。集群策略须允许这两个挂载。

安装时自动为上报了可分配 nvidia.com/gpu 且没有 nvidia.com/gpu.present 标签的节点补充标签。已有标签不会被覆盖。后续新增节点可由 GPU Feature Discovery 自动打标，也可以核对驱动后执行 `kubectl label node <节点名> nvidia.com/gpu.present=true`。如果安装时还未部署 Device Plugin，需重新执行监控配置以识别运行时，或预先指定 runtimeClassName。

配置位于 ClusterConfiguration 的 spec 下。通常无需填写。

```yaml
monitoring:
  enabled: true
  gpu:
    nvidia_smi:
      enabled: true
      # runtimeClassName: nvidia
      # image: registry.example.com/douheng/dh-installer:v1.8.0
```

启用内置 nvidia_dcgm_exporter 时自动停用本采集器。已有外部 DCGM 或自定义采集器时请显式设置 nvidia_smi.enabled 为 false，避免重复采集。外部 Prometheus 需自行对接。

每 30 秒采集型号、UUID、显存容量和用量、GPU 利用率，以及驱动支持的温度和功耗。驱动返回 N/A 的字段不会写入零值。

验证时检查 `kubectl -n kubesphere-monitoring-system get ds,svc,servicemonitor douheng-gpu-smi`，并在 Prometheus 查询 `up{job="douheng-gpu-smi"}` 和 `DCGM_FI_DEV_FB_USED_BYTES{job="douheng-gpu-smi"}`。
