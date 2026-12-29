# 内嵌 Helm 包来源核对

上游 [KubeSphere Installer v3.4.1](https://github.com/kubesphere/ks-installer/tree/cdd3d677f2bbdcd8c97186bf569cbc9c1deda82d)。路径按原包保留，避免改变离线安装。哈希为本仓库文件的 SHA-256，非上游发行签名。

| 路径 | SHA-256 | 与上游关系 |
|---|---|---|
| roles/common/files/elasticsearch-curator/elasticsearch-curator-1.3.3.tgz | b08e261b14541e2615b7dd76304cb29cc9f22c63d7fb0ad2f294faab60cbd5c6 | 逐字节一致 |
| roles/common/files/opensearch/opensearch-2.6.0.tgz | 9ff533f17d928984d6cc496cca1dee346252cdfe2df118146968d8bd4db5132e | 逐字节一致 |
| roles/common/files/opensearch/opensearch-curator-1.3.3.tgz | 0542154696d4fa213dd7fe1e844584483fb4c4a42ab6c255c6281d9caf2560d2 | 逐字节一致 |
| roles/common/files/opensearch/opensearch-dashboards-2.6.0.tgz | b7e470708a94d19c4b531090761daa6483f156d2db84f75253b49e73644f3fa8 | 逐字节一致 |
| roles/ks-devops/files/ks-devops/charts/argo-cd-4.4.0.tgz | 19927877e77a057bc50a8e63ee563df11b27e989ea6666f9e21aaa3420cd532a | 逐字节一致 |
| roles/ks-devops/files/ks-devops/charts/ks-devops-0.2.2.tgz | ddf8d2f23d6daec6e104cb971673d4874c7d50c906d34394fed70aa666fa8c25 | 修改 S2I 的 values.yaml、templates/operator.yaml、Jenkins 的 templates/_helpers.tpl，以及主 Chart 的 templates/config.yaml、templates/deployment-apiserver.yaml、templates/deployment-controller.yaml |
| roles/ks-istio/files/jaeger/jaeger-operator-2.29.0.tgz | bc3afe19467ade8eeec1e64237b97251e422030b5d2d551ea448596c3c5ca8df | 逐字节一致 |
| roles/ks-istio/files/kiali/kiali-operator-1.50.1.tgz | 745f918b754280d5f926067e68eb7718d02b5de03047c0cdab6e9203b3c9fc43 | 逐字节一致 |
