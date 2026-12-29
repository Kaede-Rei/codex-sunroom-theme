# 晴空之室更新日志

## 0.2.5-gptchan.12 · 公式长对话与发送过渡

- 缩小代码块和工具栏样式的匹配范围，避免滚动区或窗口状态变化时重新检查整篇回复
- 独立公式首次排版后保留实测高度，离屏时由浏览器跳过内部渲染，宽公式保留横向滚动条，行内公式和表格不折叠
- 多窗口轮询复用页面和消息节点列表，每次重新检查可见性与聊天归属，同一轮操作内切换聊天也会立即失效
- 输入法组词期间合并光标定位，发送和停止切换时局部更新按钮与图标
- 发送时能识别的只读输入框及替换外壳继续保留配色和间距，移除误报的原生外观提示，编辑器恢复前不接受输入框操作和用量数据

## 0.2.5-gptchan.11 · 消息刷新和输入响应

- 输入框工具栏替换发送按钮时只更新按钮标记，普通编辑和底栏移动结束后省去整页扫描，发送和停止状态切换仍立即校验
- 图表加入、移除和嵌套变化时保留其他卡片的可见性监听，减少反复测量离屏内容
- 缓存悬浮悄悄话的避让对象，停下后重新测量实际位置，消息结构或标记变化时重新查找，收起或切换聊天时清理
- 公式段落和代码正文单独绘制，保留宽公式、横向滚动、语法高亮和原生文本选择
- 扩展渲染回归测试，覆盖工具栏反复重建、图表挂载、气泡避让对象失效与超宽内容

## 0.2.5-gptchan.10 · 连续滚动与快速编辑

- 滚动期间暂时隐藏保留的悬浮悄悄话，结束后只检查一次避让位置，切换聊天会取消待处理的定位
- 长按删除或快速输入时减少光标测量、视线与光效重绘，停下后对齐输入框小龙娘
- 将代码块、复制工具栏和行内代码分开匹配，减少长消息重新加载时的样式计算
- 输入区、工具栏和底栏连续调整时优先检查局部尺寸和操作状态，结束后统一校验，保留发送、停止、切换聊天及多编辑器保护
- 统计条只监听与可用宽度和内容尺寸相关的变化，避免草稿换行触发重复排版
- 新增连续删除、状态切换、重复滚动和悄悄话恢复的回归测试

## 0.2.5-gptchan.9 · 阅读与交互性能

- 静置阅读和窗口失焦时停止背景逐帧刷新，回到聊天或点击后短暂恢复，保留输入框小龙娘和视线反馈
- 生成回复、交互卡片靠近视口时暂停大面积像素重绘，离屏卡片不再持续监听尺寸变化
- 工作提示改用独立的小画布，视线和云朵未变化时跳过重复绘制
- 图表更新颜色和样式时跳过重复的控件检查，减少公式、代码和表格刷新时的正文样式匹配
- 启动时直接准备当前时段的场景，减少图片解码、像素读取和设置入口的重复扫描
- 新增绘制次数回归测试，覆盖空闲、卡片、工作状态、输入、失焦和唤醒

## 0.2.5-gptchan.8 · 桌面切换与渲染性能

- 小龙娘跟随输入框上沿定位，修复切回虚拟桌面后用量条重新出现导致的下沉，保留提问卡和工具栏避让
- 图片、图表和公式连续更新时只检查变动部分，保留会话切换、上下文和悄悄话的归属校验
- 滚动、输入和卡片调整大小期间暂停大面积像素重绘，内容稳定后从原进度继续，保留眨眼、视线和状态反馈
- 只检查视口附近的交互卡片，移除输入框下方重复的背景模糊，保留蓝紫渐变

## 0.2.5-gptchan.7 · 交互卡片

- 修复交互图表和筛选卡片仍显示米白底的问题，统一加载区、卡片背景、正文、分隔线与表单描边的明暗配色
- 使用 Codex 提供的颜色变量为嵌入内容配色，保留图表数据色、警告色和内容自定样式
- 交互卡片滚到输入框上方时，小龙娘会暂时避让，滚开或收起后恢复

## 0.2.5-gptchan.6 · 浮动导航与分页用量

- 窄窗口中的会话侧栏、设置导航、搜索框和悬停预览跟随场景与明暗模式，保留其他弹窗的原生样式
- 识别分页会话日志文件名中的附加 UUID，修复本地有完整用量却显示「暂无记录」的问题
- 定期复核可见会话的日志位置，在新旧文件并存时按索引读取，切换文件时重新计算速率

## 0.2.5-gptchan.5 · 阅读区与悄悄话

- 统一代码卡片、吸顶工具栏、流式占位、行内代码、表头、引用和回到底部按钮的浅色与深色外观，保留原生换行、复制和语法高亮
- 菜单、搜索框、设置页、统计分隔线和悄悄话气泡跟随明暗变化，窄窗口下语言选择与插画分开布局
- 宿主刷新时恢复被移除的主题与字体样式，文件预览、终端、差异视图和嵌入应用保留原生内容
- 修复 Windows 下带引号的中文答复可能丢失收尾气泡的问题，安装检查同时验证启动器隔离环境中的可选依赖

## 0.2.5-gptchan.4 · 发送过渡与输入区配色

- 发送时短暂切换编辑器会保留输入区底色，编辑器不可用时立即暂停输入交互和用量显示
- 设备与项目选择栏、提问卡片跟随主题明暗，小龙娘避开上方控件，空间不足时暂时隐藏
- 统计数字和悬停明细使用界面字体，切换字体后重新计算可显示的字段
- 侧栏按图标位置识别默认文件夹，保留自定义图案、远程标记和旁边的状态图标

## 0.2.5-gptchan.3 · 窗景过渡与内容留白

- 窗景边缘、侧栏和标题栏使用同一组渐变色，补齐窗口圆角底色，去掉输入框下方露出的原生底色
- 给侧栏的晴空之室入口留出左右和底部间距，修复应用重置外边距后按钮贴边的问题
- 调整回复中表格两端、普通代码块和引用的留白，保留表格原有的横向滚动
- 安装和回退后通知 Windows 刷新桌面快捷方式图标，保留其他程序的图标缓存

## 0.2.5-gptchan.2 · 可选统计字段与按需启停

- 输入、输出、缓存命中、速率、上下文支持独立勾选，预览和悬停明细跟随选择。保留原有显示模式与旧设置。
- 悄悄话按已保存的开关和发言阶段启停，停用后释放主题收件管道及工作线程。重新开启时获取当前聊天的静音状态。
- GitHub Actions 在 Windows 上用 Python 3.11 与 3.14 测试，通过后打包并上传 ZIP 和 SHA-256 校验文件。
- 切换会话时先核对本地路由和窗口归属，新聊天忽略旧会话残留的挂载点。重复用量上报保留原采样时间。
- 隔离单个窗口的连接异常，重新连接时恢复统计通道。回复正文只替换文本时，跳过无关的页面扫描。
- 侧栏或输入区调整尺寸后重新定位白龙娘。主区域隐藏时移除悬浮角色，设置入口被替换时恢复入口。
- 兼容 Windows 以短路径记录的会话目录，校验时仍要求文件实际位于本机的会话目录中。
- 换用不同 Python 安装路径重装同一版时，重建桌面快捷方式。

## 0.2.5-gptchan.1 · 白龙娘与会话统计条

- 在输入框下方显示会话输入输出、缓存命中率、估算速率与上下文占用，支持 90% 提醒及窄窗口折叠。
- 白龙娘默认在左侧等候，跟随光标，缩小窗口时同步缩小。按帧合并界面更新，空闲时每 65 秒兜底检查，降低失焦后的绘制频率。
- 采用独立目录和桌面入口，固定运行文件的换行格式，新增打包工具及用量测试。

## v0.2.5 · 拖动后的窗景与侧栏底部按钮（2026-12-26）

- 切换布局时释放旧的主题定位样式，让聊天区跟随原生分隔线。窗景边缘沿用当前明暗底色，避免透明间隙透出深色底层。
- 侧栏底部的 Skydive 按钮被裁切时，晴空之室设置让出空间。输入框有工具区时显示小图标，侧栏恢复空间后设置按钮回到原处。
- 覆盖中英文、减少动态效果、连续拖动与还原、紧凑和宽松侧栏的模拟页面检查。仅处理界面布局，Skydive 进程启动和登录后的连接仍需反馈者复测。

## v0.2.4 · Windows 启动和页面兼容修复（2026-12-22）

- **修复部分跨盘安装时的启动误报。** 商店路径与进程路径不同，新版会核对是否为同一个文件，再检查商店包身份。若仍无法确认，启动器会停下并给出排查步骤。感谢 [@kami-poi](https://github.com/sunmy0619/codex-sunroom-theme/pull/21) 复现并提交修复，详见 [#20](https://github.com/sunmy0619/codex-sunroom-theme/issues/20)。
- **调整 ChatGPT Work 的悄悄话识别。** 已有回复的本地项目聊天可在侧栏折叠、置顶重复或输入框与消息分开显示时识别。换项目要单独连接，仍需当前模式支持工具和 Stop 钩子。[连接说明](https://github.com/sunmy0619/codex-sunroom-theme/blob/v0.2.4/docs/guide.md#chatgpt-work-和-codex-的悄悄话)
- **修复 Dot 白底、插件列表和宽侧栏布局。** 保留消息、卡片、输入框和弹窗底色。拉宽侧栏时，新聊天壁纸按比例延伸到底部。Dot 仅显示窗景。
- **减少点击 Windows 通知时多开客户端窗口的问题。** 感谢 [#18](https://github.com/sunmy0619/codex-sunroom-theme/pull/18) 的修复。

## v0.2.3 · Windows 启动权限与闪退修复（2026-12-18）

- **减少启动时的拒绝访问。** 晴空之室优先使用核验过的微软商店入口，不再把受保护的 WindowsApps 目录用作启动工作目录。如果悄悄话的连接文件被占用，本次只暂停悄悄话，主题仍可加载。
- **修复部分电脑上的启动闪退。** 使用商店入口时可保留客户端的商店身份，减少因找不到 Codex CLI 而退出的情况。感谢 [#15](https://github.com/sunmy0619/codex-sunroom-theme/issues/15) 的反馈者提供排查过程并帮忙复测。
- **缩短启动前的等待，修复中文路径。** 优先直接向 Windows 查询当前商店包。安装器会重新写入并核对桌面快捷方式，避免中文路径变成问号。
- **启动失败时更容易定位原因。** 提示会区分商店启动、主题文件读取等环节。需要反馈时，可查看本机的 `startup.log`。[启动排查](https://github.com/sunmy0619/codex-sunroom-theme/blob/v0.2.3/docs/guide.md#启动排查)

**安装或升级**　下载 [Sunroom-v0.2.3.zip](https://github.com/sunmy0619/codex-sunroom-theme/releases/download/v0.2.3/Sunroom-v0.2.3.zip)，解压到新目录。保存工作并从系统托盘完全退出 ChatGPT / Codex，在能看到 `manage.py` 的目录运行 `python -B manage.py install`，再双击桌面「晴空之室」。原有设置和自选窗景会保留。无需以管理员身份运行或修改 WindowsApps 权限。

**English**　Sunroom v0.2.3 for Windows prefers the verified Microsoft Store launch alias to reduce access errors and CLI startup failures. A locked whisper file no longer blocks the theme. This release also speeds up package lookup, fixes shortcuts with Chinese paths and adds a small local startup log. To upgrade, extract the ZIP to a new folder, quit ChatGPT / Codex from the system tray, run `python -B manage.py install` in the folder containing `manage.py`, then reopen Sunroom.

## v0.2.2 · 右键菜单与图片预览修复（2026-12-14）

- **右键时保留窗景。** 在左侧栏打开聊天菜单，背景、侧栏配色、图标和输入框样式会保留。按 Esc 或点空白处收起菜单后，可以直接继续输入。
- **关闭图片预览时不再重新加载主题。** 查看大图时，聊天的上下文读数会保留。输入框上的小龙娘暂时让开，关闭预览后回到原位。
- **减少重复绘制。** 打开和收起这些弹窗时，晴空之室会复用已有的图标。宽屏窗景两侧的取色也合并为一次读取。

**安装或升级**　下载并解压 [Sunroom-v0.2.2.zip](https://github.com/sunmy0619/codex-sunroom-theme/releases/download/v0.2.2/Sunroom-v0.2.2.zip)。保存工作，从系统托盘完全退出 Codex，在解压后的目录运行 `python -B manage.py install`，再打开桌面的「晴空之室」。已有设置会保留。

**English**　Sunroom v0.2.2 keeps the theme in place while you use sidebar menus or preview images. Closing a preview preserves the current conversation’s context meter and restores the little dragon. The update also avoids repeated icon scans and batches color sampling for wide windows. To upgrade on Windows, extract the ZIP, quit Codex from the system tray, run `python -B manage.py install` in the extracted folder, and reopen Sunroom.

## v0.2.1 · 上下文显示修复（2026-12-12）

- **修复部分聊天不显示圆环的问题。** 切换聊天、打开独立窗口或浏览长对话时，即使当前回复还没加载，晴空之室也可以通过输入框和页面信息确认聊天。切换时若标识彼此冲突，圆环会先隐藏，避免显示上一条聊天的用量。
- **说明为什么没有百分比。** 「待更新」表示正在等 Codex 报告本轮用量，「暂无记录」表示暂时读不到本地日志，主题会自动重试。若历史聊天缺少窗口大小，会显示「上限未知」，有最近计数时仍可查看。
- **修复悬停时只出现问号的问题。** 鼠标移到圆环上会保持普通指针。即使暂时没有读数，悬停或用 Tab 键聚焦也能查看原因。

**安装或升级**　下载并解压 [Sunroom-v0.2.1.zip](https://github.com/sunmy0619/codex-sunroom-theme/releases/download/v0.2.1/Sunroom-v0.2.1.zip)。保存工作，从系统托盘完全退出 Codex，在解压后的目录运行 `python -B manage.py install`，再打开桌面的「晴空之室」。已有设置会保留。[上下文占用说明](https://github.com/sunmy0619/codex-sunroom-theme/blob/v0.2.1/docs/guide.md#查看当前聊天的上下文占用)

**English**　Sunroom v0.2.1 fixes missing context meters in some local chats and separate windows. The meter now explains pending usage, unavailable local records, and unknown window limits. Hover or focus it with Tab to see details. To upgrade, extract the ZIP, quit Codex from the system tray, run `python -B manage.py install` in the extracted folder, and reopen Sunroom.

## v0.2.0 · 小龙娘与上下文占用（2026-12-12）

- **看见当前聊天还剩多少空间。** 输入框旁默认显示上下文占用百分比。悬停或用 Tab 键聚焦圆环可看精确数字。在「设置 → 房间 → 上下文占用」选择「详细」可常显已用量、窗口大小和剩余量，也可以关闭。读数来自 Codex 本机记录，随本轮用量报告更新。[读数说明](https://github.com/sunmy0619/codex-sunroom-theme/blob/v0.2.0/docs/guide.md#查看当前聊天的上下文占用)
- **小龙娘有了自己的设置页。** 她会在输入框上沿散步、打盹，工作结束后伸个懒腰。在「小龙娘」页可以预览五种动作，调整位置和互动方式。
- **把窗景调到喜欢的浓淡。** 「房间」页新增 0–100% 背景不透明度滑杆，拖动时可以预览。
- **中英文随时切换。** 设置页支持跟随 Codex、中文和英文，悄悄话的连接与测试提示也会一起切换。
- **改善界面兼容性。** 遇到无法识别的 Codex 布局时，受影响的区域会回到原生样式，重新识别后自动恢复。

**安装或升级**　下载并解压 [Sunroom-v0.2.0.zip](https://github.com/sunmy0619/codex-sunroom-theme/releases/download/v0.2.0/Sunroom-v0.2.0.zip)。保存工作，从系统托盘完全退出 Codex，在解压后的目录运行 `python -B manage.py install`，再打开桌面的「晴空之室」。需要 Windows、微软商店版 Codex 和 Python 3.11 或更新版本。[使用手册](https://github.com/sunmy0619/codex-sunroom-theme/blob/v0.2.0/docs/guide.md)

**English**　Sunroom 0.2 adds a context meter for local chats, five dragon animations, adjustable background opacity and bilingual settings. In Room, choose Compact, Detailed or Off for the context meter. Download the ZIP above, extract it, quit Codex from the system tray and run `python -B manage.py install` in the extracted folder. Start Sunroom from the desktop shortcut named 晴空之室.

## v0.1.5 · 悄悄话连接测试（2026-12-11）

- **在设置里试一条悄悄话。** 打开一条已有消息的本地项目聊天，在「晴空之室设置 → 悄悄话」开启总开关和「回答后说一句」，保存后点「连接并测试」。首次连接会为当前受信任项目补上配置。看到审阅提示时，到 Codex 的「设置 → Hooks」信任晴空之室的收尾钩子，从系统托盘完全退出，再用桌面的「晴空之室」重开并测试。
- **用六个数字认出这次的气泡。** 测试会在当前聊天发送一条带随机六位中文数字的消息，使用一次模型对话。等回答结束，对一下气泡里的「云印」。对应气泡出现在界面后，设置页才会显示「测试气泡已显示」。
- **输入框里有灰色自动建议也能直接测。** 建议里的引用会随建议一起跳过。已采纳的建议、手写草稿、主动添加的附件，以及正在执行的任务都会让测试暂停。
- **修复深色聊天顶栏下的黑带。** 重开已有长对话时，窗景现在能从标题栏平滑延伸到正文。

**升级方法**　下载并解压 [Sunroom-v0.1.5.zip](https://github.com/sunmy0619/codex-sunroom-theme/releases/download/v0.1.5/Sunroom-v0.1.5.zip)，保存工作，从系统托盘完全退出 Codex，在解压后的目录运行 `python -B manage.py install`，再打开桌面的「晴空之室」。[悄悄话使用与排查](https://github.com/sunmy0619/codex-sunroom-theme/blob/v0.1.5/docs/guide.md#在一个项目里试收尾悄悄话)

## v0.1.4 · 长聊天切换性能优化（2026-12-11）

- 打开长聊天时，主题先处理画面附近的复制、朗读、点赞等按钮。往下滚动时，后续回复的图标会随之加载。按钮尺寸统一读取，减少了浏览器反复计算布局的次数。
- 降低了悄悄话和输入框旁小龙娘的后台开销。当前聊天的静音设置发生变化时才重新同步，检查回复归属时也减少了对历史消息尺寸的读取。

在同一台 Windows 电脑上，用包含 120 条回复的合成聊天反复测试，切换后等到画面绘制的中位数从约 39–44 毫秒降至 22–29 毫秒。实际聊天还包含 Codex 读取记录的时间。这次测试中，发送消息的耗时变化很小。

从 v0.1.3 升级时，下载并解压主题包，保存工作，从系统托盘完全退出 Codex。在解压后的目录运行 `python -B manage.py install`，再打开桌面的「晴空之室」。已有偏好和自选窗景会保留。[下载 Sunroom-v0.1.4.zip](https://github.com/sunmy0619/codex-sunroom-theme/releases/download/v0.1.4/Sunroom-v0.1.4.zip)

## v0.1.3 · 窗景与光标（2026-12-11）

- **慢启动的窗口也能等到了。** 部分电脑从桌面打开晴空之室时，Codex 窗口出现得较晚，主题会提前报超时。这版合入了 0.1.3 测试包的启动修复。感谢一直陪我们复测的使用者，最初反馈问题的那台电脑已通过测试包恢复正常启动。
- **整扇窗景连起来了。** 新建聊天页在浅色下的白条、深色下的黑条都已修复。进入聊天后，窗景延伸到顶栏和输入框背后，滚动时画面连续，点进输入框仍有聚焦光圈。设置、日历等页面沿用较淡的静态窗景。
- **输入框边的小龙娘可以自己选位置。** 默认跟随框内的鼠标和打字光标。喜欢她待在一处时，打开「晴空之室设置 → 房间 → 小龙娘位置」，可以选靠左、居中、靠右，或用滑杆选一个百分比。已保存的固定位置会继续生效。

感谢 a5307314 贡献窗景延伸和小龙娘定位功能。[原始贡献 #5](https://github.com/sunmy0619/codex-sunroom-theme/pull/5) · [深色窗景 #6](https://github.com/sunmy0619/codex-sunroom-theme/pull/6) · [光标跟随 #7](https://github.com/sunmy0619/codex-sunroom-theme/pull/7) · [新建聊天顶栏 #8](https://github.com/sunmy0619/codex-sunroom-theme/pull/8)

从 v0.1.2 或 v0.1.3-rc.2 升级时，下载 **Sunroom-v0.1.3.zip** 并解压，保存工作，从系统托盘完全退出 Codex。在解压后的目录运行 `python -B manage.py install`，再双击桌面的「晴空之室」。已有偏好和自选窗景会保留。[下载 v0.1.3](https://github.com/sunmy0619/codex-sunroom-theme/releases/tag/v0.1.3)

## v0.1.2 · 慢启动超时（2026-12-10）

延长了启动期间的响应等待时间。若主题仍然超时，提示会标出停在哪一步。[发布说明](https://github.com/sunmy0619/codex-sunroom-theme/releases/tag/v0.1.2)

## v0.1.1 · 桌面入口（2026-12-09）

桌面快捷方式改名为「晴空之室」，换上蓝紫色小云图标。升级会保留字体、窗景和个人偏好。[发布说明](https://github.com/sunmy0619/codex-sunroom-theme/releases/tag/v0.1.1)
