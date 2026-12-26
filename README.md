# 晴空之室 · GPT-chan

Windows 版 Codex 的独立主题。基于 [sunmy0619 的晴空之室 v0.2.5](https://github.com/sunmy0619/codex-sunroom-theme/tree/v0.2.5)，保留窗景、字体和白龙娘，把用量统计放在输入框下方。

![浅色模式下的白龙娘与会话统计条](docs/gallery/gptchan-light.png)

[深色预览](docs/gallery/gptchan-dark.png) · [窄窗口预览](docs/gallery/gptchan-narrow.png) · [完整使用手册](docs/guide.md)

预览由实际主题在模拟聊天页上渲染，文字与数值为示例。客户端更新可能改变输入框或侧栏结构。

## 安装

需要微软商店版 ChatGPT / Codex、Windows 和带有 `pythonw.exe` 的 Python 3.11 或更新版本。下载 [本分支 ZIP](https://github.com/Kaede-Rei/codex-sunroom-theme/archive/refs/heads/main.zip) 或使用本仓库的本地副本。请保留完整目录，包括 `runtime.json`。

1. 在含 `manage.py` 的目录打开 PowerShell，运行 `python -B manage.py check`。它会核对运行文件、商店客户端和启动入口。
2. 保存当前工作，从系统托盘完全退出 ChatGPT / Codex，然后运行 `python -B manage.py install`。无需管理员权限。
3. 双击桌面上的 **晴空之室 · GPT-chan**。在本地项目里打开已有对话，等到 Codex 报告用量后查看输入框下方。设置位于「晴空之室设置 → 房间 → 上下文占用」。

安装器将运行文件复制到 `%LOCALAPPDATA%\SunroomGPTChan`，快捷方式调用安装目录内的 `start.py`。原版的 `SunroomCandidate` 目录和官方应用文件保持不变。两个主题入口不能同时运行。启动器通过继承的匿名调试管道在应用页面加载本地脚本，请只运行你信任的版本。

| 操作 | 做法 |
| --- | --- |
| 临时用回官方界面 | 从托盘退出后，通过官方快捷方式重新打开 |
| 更新 | 从新版本目录重新执行检查和安装。只拉取源码不会更新已安装副本 |
| 撤销最近一次升级 | 完全退出后执行 `python -B manage.py rollback`，需要已有升级备份 |
| 卸载 | 完全退出后执行 `python -B manage.py uninstall`，保留用户偏好和自选图 |

## 如何读统计条

在「房间 → 上下文占用」勾选希望显示的字段。默认五项全开，至少保留一项，选择「关闭」可暂停统计并记住之前的组合。窄窗口只折叠暂时放不下的字段，悬停明细也只显示你勾选的项目。

- 输入和输出取当前会话累计计数。缓存命中是已缓存输入占累计输入的比例，缓存写入不计入命中。
- 速率取同一轮相邻两次不同读数的输出差值除以经过的秒数，包含工具等待。仅显示间隔为 0.25 至 120 秒的有效估计。数据不足时显示「—」。
- 上下文按最近一次用量与窗口上限计算，达到 90% 时圆环变为琥珀色。窄窗口会自动折叠部分字段，悬停或用 Tab 聚焦即可查看明细。
- 关闭用量显示会停止读取统计。默认关闭「悄悄话」，主题和统计条不需要额外 MCP、Hook 或 API 密钥。若要单独使用悄悄话，请先看[接入说明](docs/guide.md)，该可选功能还需要 Python 的 `cryptography` 包。

## 悄悄话按需启动

开启总开关并选中至少一个发言阶段，保存后主题会启动本地收件管道。关闭总开关或取消两个阶段并保存，管道和工作线程即停止。重新开启不必重启主题，第一次配置 MCP 和 Stop 钩子时仍可能需要重开客户端。主题不会自动删除项目配置，也不控制由 Codex 启动的 MCP 进程。

## 构建与测试

[Windows 自动构建](https://github.com/Kaede-Rei/codex-sunroom-theme/actions/workflows/windows.yml) 在推送到 `main`、提交拉取请求或手动运行时触发。Python 3.11 和 3.14 的测试都通过后，从对应运行的 Artifacts 下载 `Sunroom-GPTChan-Windows`，解压外层文件得到主题 ZIP 和同名 `.sha256` 文件。自动构建使用模拟页面和临时目录，不会在真实聊天中发消息，也不会自动发布 Release。

## 开发与致谢

运行 `python -B tools/package.py --output dist` 生成 Windows 包。修改运行文件后，先审阅改动，再用 `python -B tools/package.py --refresh --output dist` 更新本地清单并打包。安装校验针对文件原始字节，请保留 `.gitattributes`。

- [原版](https://github.com/sunmy0619/codex-sunroom-theme)提供启动、窗景、动作与本地会话识别。本分支沿用上游已集成的跨盘启动和窗口兼容修复。
- 参考 [Sunroom Overture](https://github.com/JinYu-utokyo/sunroom-overture) 的用量预警、待更新状态和角色布局，以及 [Windows 维护版](https://github.com/wlxlx666/codex-sunroom-theme) 的事件驱动刷新策略。独立实现统计条和会话计数读取，保留上游角色尺寸随窗口收缩的行为。
- 代码按 [MIT](LICENSE) 提供。角色设计来自 ZipZipPipe，沿用晴空之室原有二创素材。窗景、角色和包含这些素材的预览按 [CC BY-NC-SA 4.0](art-license.txt) 分享。另见[字体说明](sunroom-fonts-notice.txt)和[第三方致谢](third-party.md)。

本项目为社区定制版本，与 OpenAI 官方产品发布无关。
