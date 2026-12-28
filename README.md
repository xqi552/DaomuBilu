# 盗墓笔录 · DaomuBilu 2.3.2

私有协作仓库。正式游戏由 Godot 4.8 打开，12 墓、7 个结局、18 个原音效，安卓离线单机。

- [文本源码审阅快照](AI_SOURCE_REVIEW.md)：DeepSeek 可直接读取核心 GDScript、正式入口与配置。
- [接手说明](HANDOFF.md)：已验收、待测和下一步建议。
- `DaomuBilu-2.3.2-full.zip.part01` 等分卷：最新完整可编译源码、所有美术音频、工具与验收记录。仅为适配 GitHub 网页上传单文件限制；并未改变源码。

## 恢复完整工程

在授权的 GitHub 客户端克隆此私有仓库，运行：

    python3 restore_project.py

脚本验证每个分卷和完整 ZIP 的 SHA-256，自动解压到 `DaomuBilu_2.3.2/`，打开 `project/project.godot`。不含私钥、签名密码、其他云电脑资料或 APK。

DeepSeek 若使用普通聊天网页，私有 GitHub 链接不会自动授予权限。需在支持 GitHub 的编程客户端连接自己的 GitHub 账户或下载并导入文件。
