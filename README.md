# 盗墓笔录 · DaomuBilu 2.3.2

公开协作仓库，欢迎大家一起完善这款 Godot 4.8 原创安卓离线单机盗墓游戏。当前公开版本为 2.3.2，包含 12 墓、7 个结局、18 个原音效。

- [文本源码审阅快照](AI_SOURCE_REVIEW.md)：核心 GDScript、正式入口与配置，便于 AI 和开发者阅读。
- [接手说明](HANDOFF.md)：已验收、待测和下一步建议。
- `DaomuBilu-2.3.2-full.zip.part01` 至 `part06`：完整可编译源码、全部美术音频、工具与验收记录。

## 恢复完整工程

```bash
git clone https://github.com/xqi552/DaomuBilu.git
cd DaomuBilu
python3 restore_project.py
```

脚本验证各分卷及完整 ZIP 的 SHA-256，解压到 `DaomuBilu_2.3.2/`。使用 Godot 4.8 打开其中的 `project/project.godot`。安卓正式发布签名密钥及密码不在仓库中。

## 参与开发

- 在 [Issues](https://github.com/xqi552/DaomuBilu/issues) 报告问题、提出建议，附上复现步骤和设备环境。
- Fork 仓库并在独立分支开发，使用 [Pull Requests](https://github.com/xqi552/DaomuBilu/pulls) 提交改进与测试结果，等待维护者审查。
- 保持固定 ID 与存档兼容，避免加入未经授权的素材、签名密钥或其他敏感信息。

目前完整工程以分卷方式提供；提交代码改动请包括原始文件路径及对应补丁，方便合并。项目授权协议尚未另行公布。
