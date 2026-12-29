# DouHeng Installer · 斗衡

Installation roles, offline deployment templates and accelerator checks. Derived from [KubeSphere Installer](https://github.com/kubesphere/ks-installer). Mixed licensing. [Apache 2.0](LICENSE) applies by default. [Listed original components](LICENSING.md) are source-available for free internal use. Commercial redistribution of those components requires permission under the new terms. Existing grants are preserved.

This is a DouHeng source snapshot. PanShu is the former project name used in the license files. See [LICENSING.md](LICENSING.md) for the scope of the restrictions.

[DouHeng Core](https://github.com/douheng/douheng) · [Console](https://github.com/douheng/console) · [项目仓库](https://github.com/douheng/installer) · [版权](COPYRIGHT) · [归属声明](NOTICE) · [修改记录](MODIFICATIONS.md) · [第三方来源](THIRD_PARTY_NOTICES.md) · [许可范围](LICENSING.md) · [商业使用](COMMERCIAL.md) · [补充说明](SUPPLEMENT.md) · [品牌使用](TRADEMARK.md)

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

> The following upstream documentation is retained for reference. Its release links, images, installation commands and support channels may target KubeSphere.

---

# Install KubeSphere on Existing Kubernetes Cluster

> English | [中文](README_zh.md)

In addition to supporting deploying on VM and BM, KubeSphere also supports installing on cloud-hosted and on-premises existing Kubernetes clusters.

## Prerequisites

> - Kubernetes Version: 1.20.x, 1.21.x, 1.22.x, 1.23.x (experimental);
> - CPU > 1 Core, Memory > 2 G;
> - An existing default Storage Class in your Kubernetes clusters.
> - The CSR signing feature is activated in kube-apiserver when it is started with the `--cluster-signing-cert-file` and `--cluster-signing-key-file` parameters, see [RKE installation issue](https://github.com/kubesphere/kubesphere/issues/1925#issuecomment-591698309).

1. Make sure your Kubernetes version is compatible by running `kubectl version` in your cluster node. The output looks as the following:

```bash
$ kubectl version
Client Version: version.Info{Major:"1", Minor:"19", GitVersion:"v1.19.8", GitCommit:"fd5d41537aee486160ad9b5356a9d82363273721", GitTreeState:"clean", BuildDate:"2021-02-17T12:41:51Z", GoVersion:"go1.15.8", Compiler:"gc", Platform:"linux/amd64"}
Server Version: version.Info{Major:"1", Minor:"19", GitVersion:"v1.19.8", GitCommit:"fd5d41537aee486160ad9b5356a9d82363273721", GitTreeState:"clean", BuildDate:"2021-02-17T12:33:08Z", GoVersion:"go1.15.8", Compiler:"gc", Platform:"linux/amd64"}
```

> Note: Pay attention to `Server Version` line, if `GitVersion` is greater than `v1.19.0`, it's good to go. Otherwise you need to upgrade your Kubernetes first.

2. Check if the available resources meet the minimal prerequisite in your cluster.

```bash
$ free -g
              total        used        free      shared  buff/cache   available
Mem:              16          4          10           0           3           2
Swap:             0           0           0
```

3. Check if there is a default Storage Class in your cluster. An existing Storage Class is the prerequisite for KubeSphere installation.

```bash
$ kubectl get sc
NAME                      PROVISIONER               AGE
glusterfs (default)               kubernetes.io/glusterfs   3d4h
```

If your Kubernetes cluster environment meets all requirements mentioned above, then you can start to install KubeSphere.

## To Start Deploying KubeSphere

### Minimal Installation

```bash
kubectl apply -f https://github.com/kubesphere/ks-installer/releases/download/v3.4.1/kubesphere-installer.yaml
kubectl apply -f https://github.com/kubesphere/ks-installer/releases/download/v3.4.1/cluster-configuration.yaml
```

Then inspect the logs of installation.

```bash
kubectl logs -n kubesphere-system $(kubectl get pod -n kubesphere-system -l app=ks-installer -o jsonpath='{.items[0].metadata.name}') -f
```

Sign in as `admin`. Existing accounts keep their credentials. See [bootstrap instructions](RELEASE.md) for new accounts.

```bash
kubectl get svc/ks-console -n kubesphere-system
```
### Enable Pluggable Components

> Attention:
> - KubeSphere supports enable the pluggable components before or after the installation, you can refer to the [cluster-configuration.yaml](deploy/cluster-configuration.yaml) for more details.
> - Make sure there is enough CPU and memory available in your cluster.

1. [Optional] Create the secret of certificate for Etcd in your Kubernetes cluster. This step is only needed when you want to enable Etcd monitoring.

> Note: Create the secret according to the actual Etcd certificate path of your cluster; If the Etcd has not been configured certificate, an empty secret needs to be created.

- If the Etcd has been configured with certificates, refer to the following step (The following command is an example that is only used for the cluster created by `kubeadm`):

```bash
$ kubectl -n kubesphere-monitoring-system create secret generic kube-etcd-client-certs  \
--from-file=etcd-client-ca.crt=/etc/kubernetes/pki/etcd/ca.crt  \
--from-file=etcd-client.crt=/etc/kubernetes/pki/etcd/healthcheck-client.crt  \
--from-file=etcd-client.key=/etc/kubernetes/pki/etcd/healthcheck-client.key
```

- If the Etcd has not been configured with certificates.

```bash
kubectl -n kubesphere-monitoring-system create secret generic kube-etcd-client-certs
```

2. If you already have a minimal KubeSphere setup, you still can enable the pluggable components by editing the ClusterConfiguration of ks-installer using the following command.

> Note: Please make sure there is enough CPU and memory available in your cluster.

```bash
kubectl edit cc ks-installer -n kubesphere-system
```
> Note: When you're enabling KubeEdge, please set advertiseAddress as below and expose corresponding ports correctly before you run or restart ks-installer. Please refer to [KubeEdge Guide](https://kubesphere.io/docs/pluggable-components/kubeedge/) for more details.
```yaml
kubeedge:
    cloudCore:
      cloudHub:
        advertiseAddress:
        - xxxx.xxxx.xxxx.xxxx
```

3. Inspect the logs of installation.

```bash
kubectl logs -n kubesphere-system $(kubectl get pod -n kubesphere-system -l app=ks-installer -o jsonpath='{.items[0].metadata.name}') -f
```

## Upgrade

Deploy the new version of ks-installer:
```bash
# Notice: ks-installer will automatically migrate the configuration. Do not modify the cluster configuration by yourself.

kubectl apply -f https://github.com/kubesphere/ks-installer/releases/download/v3.4.1/kubesphere-installer.yaml --force
```

> Note: If your KubeSphere version is v3.1.0 or eariler, please upgrade to v3.2.x first.
