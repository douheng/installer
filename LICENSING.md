# PanShu Installer 许可范围

本声明适用于随附本清单及相应文件头的新发行物（计划首发 v1.0.0）。默认按 [Apache License 2.0](LICENSE) 提供，另有明确声明的文件和第三方组件依各自许可。只有下列带 `LicenseRef-PanShu-Community-1.0` 文件头的原创部分由作者按[磐枢社区许可协议 1.0](LICENSES/LicenseRef-PanShu-Community-1.0.txt)提供。该例外按文件列举，不覆盖整个目录。清单与文件头不一致时不能据此扩大限制。

本次发行采用混合许可。既有版本及已独立取得的开源许可继续有效。旧版已授出的同一代码权利不因新标记而消失。控制台按其自身 AGPL 条款发行。参见[商业使用说明](COMMERCIAL.md)及[第三方来源](THIRD_PARTY_NOTICES.md)。

## 发行物识别

- dh-installer 镜像及 gpu-smi.yaml.j2 渲染的清单只有在实际包含下列 Python 源码时才含有受限部分。模板本身、其余安装角色、CRD、Chart、外部镜像及监控指标不因此改许可。
- 安装器可能引用单独发行的 PanShu Core 镜像，需同时核对各镜像随附的许可清单。

## 受限文件清单（1 个）

路径相对本仓库根目录。镜像内随附文档的路径指向构建所用源码树。

- `roles/ks-monitor/files/gpu-smi.py`
