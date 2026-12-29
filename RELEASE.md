# DouHeng 离线安装与升级

## 初始登录

KT 和安装器仍读取 `/kubesphere/playbooks/kubesphere_running`。完成提示只展示入口、账号及取密方式。新建 admin 未显式提供密码时随机生成。已有账号继续使用原密码。使用自定义密码或密码哈希时，请使用对应的原始口令，哈希无法用于直接登录。

仅在受信任的管理员终端执行，勿将输出放进日志、截图或工单。

```sh
kubectl -n douheng-system get secret kubesphere-secret -o jsonpath='{.data.initAdminPassword}' | base64 -d
```

若绕过安装器直接使用核心 Helm Chart，且新装时未指定密码，改读同命名空间的 `<release>-bootstrap-admin` Secret 的同名字段。登录后立即修改密码并按内部策略清理初始凭据。Helm 历史和安装器工作目录同样需要访问控制。升级已有账号时不存在初始字段属于正常情况。

## 控制台

控制台兼容参数 encryptKey 会发送给浏览器，只用于协议兼容，不能代替 HTTPS。Chart 跨副本使用同一值，优先保留已配置值。升级后若旧页面登录失败，请刷新后重试。独立部署多个副本时配置共同的 DOUHENG_CONSOLE_SALT 或 client.encryptKey。

## DevOps 可选组件

S2I 由 Helm 本地生成证书，无需联网或安装 cert-manager。升级时通过 lookup 读取本命名空间内已有证书，旧共享私钥应替换。若提供自定义证书，请同时指定 s2i.s2ioperator.secret 下的 caBundle、certificate 和 key，勿把值提交到 Git。离线 helm template 看不到现有 Secret，每次渲染会新签发，重复应用静态清单时应保留原渲染结果或配置独立证书。使用 helm upgrade 时不要复用含旧共享凭据的参数。升级前检查 webhook 可用性，升级后核验证书和服务健康。旧镜像、release 历史及离线包可能保留旧值，不能用于恢复旧共享私钥。

## 发布

上游工作流归档在 .github/upstream-workflows，不自动运行。重新启用前需审查触发条件、写权限、Secrets 和镜像目标。使用已复核的源码快照创建新公开仓库，避免直接公开包含历史凭据的开发仓库。保留原有署名及许可文本。重新构建受影响的镜像并更新离线清单和校验值后，先验证新装、升级和回滚。

## 控制台会话

服务端 Cookie 签名通过环境变量 `DOUHENG_COOKIE_KEY` 配置，不得写入浏览器可读的 client 配置。Helm 为本发行实例生成并复用 `<release>-console-cookie` Secret。初次切换旧签名或主动轮换后需重新登录。轮换时更新 Secret 并滚动重启全部控制台副本。仅用 helm template 离线渲染时无法读取现有 Secret，请保护渲染结果并在升级时保留原密钥。

未使用 Chart 时，应通过受保护的运行时配置为同一部署的所有副本提供相同的随机值（至少 32 个字符）。省略时使用进程级临时密钥，重启后会话失效。不得使用公开的 encryptKey 兼作签名密钥。

## 离线凭据与升级

先保存当前 Helm values、release 版本和对应 Secret 的受控备份。不要将它们放进源码、公开工单、构建日志或通用离线包。使用已有集群 API 的 helm upgrade 才会读取在线集群中的 Secret，这个过程不需要公网。纯 helm template 无法访问集群，应安全保存首次渲染结果，不要反复用新生成的随机值覆盖已有环境。

- 内置监控的通知组件在执行监控角色时检查证书标记。旧版 2.3.0 无标记时重新签发，更新四处准入 CA 和 Pod 校验注解，原有安装钩子同步两处 CRD 转换 CA。首次迁移安排维护窗口，确认 webhook 可用、CRD 转换正常。外部监控不会走这条路径。若升级控制器跳过已启用组件，需单独核验监控角色是否执行。
- 内置 MinIO 使用 douheng-system/minio 中的 accesskey 和 secretkey。新装随机生成，升级继续使用原值。内部 DevOps、应用商店从 Secret 注入凭据。升级前确认已有 Secret 和两项数据都存在。缺失时先恢复原值，勿生成另一套密钥。旧版共用密钥应另行安排服务端及各客户端同步轮换。外置 S3 请保留 common.s3 原有端点和凭据。独立使用旧 rclone 模板需显式提供 op_minio_accesskey 和 op_minio_secretkey。
- Redis 继续使用 redis-secret 的 auth 字段。旧 Secret 不自动改值。旧内部 SonarQube 令牌初始化任务需要 sonarqube_user_passwd 或 DOUHENG_SONAR_PASSWORD，外部令牌配置不变。
- API 和控制台必须使用配套构建。console.managedOAuth 默认 auto，新安装的两个镜像版本均为正式 v1.0.0 或符合旧版兼容条件时自动创建共享 Secret。版本判断仅识别带或不带 v 的三段数字。旧安装升级不自动切换，已启用的继续复用。两端均完成升级并确认其他客户端兼容后，可在维护窗口设置 common.core.console.managedOAuth 为 true，或直接给 Helm 设置 console.managedOAuth=true。自定义构建和非标准标签也可显式启用。若保留旧镜像或旧内置客户端先保持兼容模式。自定义 OAuth 客户端仍需使用它自己的配置。
- Harbor 辅助脚本从 HARBOR_URL、HARBOR_USER 和 HARBOR_PASSWORD_FILE 取值。URL 使用带协议的地址，不带路径和用户信息。优先使用受信任的 HTTPS 和仅本人可读的密码文件。也支持 HARBOR_PASSWORD。Docker 登录地址默认从 URL 提取，可用 HARBOR_REGISTRY 覆盖。脚本不参与常规安装和升级。

已交付的历史包及日志需单独检查。若发现真实密钥暴露，应先吊销或轮换，再验证登录、令牌刷新、缓存、对象存储和监控链路。回滚时不要恢复已撤销凭据。

DevOps 子 Chart 的 devops-config 由 ConfigMap 改为同名 Secret，两个工作负载的挂载路径保持不变。默认使用当前 Jenkins 管理员 Secret 的凭据。若旧 Jenkins 持久卷中的账户已单独变更，可通过受控的 devops.jenkinsCredential 覆盖，避免将值写入公开配置。直接渲染子 Chart 时应通过 douhengS3 提供外部 S3 参数或使用能读取内部 MinIO Secret 的 Helm 安装流程。核对自行读取旧 ConfigMap 的外部脚本及 Secret 的访问权限。
