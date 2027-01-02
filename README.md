<div align="center">
  <img src="assets/paichong-icon.png" width="96" height="96" alt="派虫抖音框架">
  <h1>派虫抖音框架</h1>
  <p><strong>Windows 抖音多账号自动化框架｜私信自动回复 · 评论自动回复 · 群消息 · 作品发布 · 直播福袋 · 同城推荐 · Python 插件 SDK</strong></p>
  <p><sub>Douyin Multi-Account Automation Framework for Windows</sub></p>
  <p>
    <a href="https://github.com/wetiao/douyin-comment-auto-reply-framework/releases/latest"><img alt="latest release" src="https://img.shields.io/github/v/release/wetiao/douyin-comment-auto-reply-framework?label=release&color=23845B"></a>
    <img alt="platform" src="https://img.shields.io/badge/platform-Windows%2010%2F11%20x64-1677FF">
    <img alt="status" src="https://img.shields.io/badge/status-public%20beta%20free-23845B">
    <img alt="license" src="https://img.shields.io/badge/license-proprietary%20EULA-E5484D">
    <img alt="plugin SDK" src="https://img.shields.io/badge/plugin%20SDK-4.9.0-1677FF">
  </p>
</div>

> [!IMPORTANT]
> **本仓库不包含框架核心源代码。** 这里只提供编译后的发行包、使用文档、插件 SDK、示例和问题反馈入口。派虫抖音框架是闭源专有软件，不是开源项目。
>
> **当前为公开测试阶段，不收取软件使用费。** 客户端首次使用仍需要测试授权码；授权、版本通知和问题反馈请加 QQ 群 **316795106**。
>
> 本项目与抖音、字节跳动及其关联公司没有任何隶属、合作或官方授权关系。使用自动化软件存在账号限制或封禁风险，请阅读[免责声明](DISCLAIMER.md)和[许可协议](LICENSE.md)。

派虫抖音框架是一个面向 Windows 的抖音多账号自动化桌面工具。它通过抖音 App 扫码登录，集中管理多个账号的私信、群消息、评论、互动通知和作品，并提供 Python 插件 SDK。常见使用场景包括抖音私信自动回复、抖音评论自动回复、抖音群消息管理、抖音直播福袋自动参与、抖音同城推荐流采集、抖音自动发布作品与批量互动；也可作为抖音机器人、抖音客服与自媒体运营自动化的插件底座。

当前版本 **4.32.1**（2027-01-02）　·　插件 SDK **4.9.0**　·　Windows 10/11 64 位

**本次更新**　完善客户端「接口列表」：内置能力清单由 63 条增至 83 条，补齐群聊管理、首次私信/@成员/分享/链接卡片、同城推荐流与直播福袋接口，现已覆盖 `framework_sdk` Context 的全部公开能力。插件 SDK 4.9.0、Skill 1.15.0、接口总览示例 1.3.0 保持不变。

**日志中的原始报文和复制内容可能含登录凭证、个人信息或业务数据，请勿直接分享。** 排查问题时请使用「导出诊断日志」，检查后只分享相关片段。诊断包不包含报文缓存。

**从 4.26.0 或更早版本升级**　这些版本未记录卸载操作，残留文件可能被当作新插件加载。升级后请先在「插件」页核对启用状态和运行模式，再恢复账号。详见[插件管理与升级注意事项](docs/quickstart.md#插件状态与恢复)。

## 下载

已安装客户端可在「设置 → 版本与更新」检查更新。首次安装可从本仓库的 **Releases** 或官网下载。

| 文件 | GitHub Releases | 官网镜像 |
|---|---|---|
| 派虫抖音框架 4.32.1（Windows x64） | [下载客户端](https://github.com/wetiao/douyin-comment-auto-reply-framework/releases/download/v4.32.1/paichong-douyin-framework-4.32.1-win64.zip) | [官网下载](https://app.paibug.site/download/paichong-douyin-framework-4.32.1-win64.zip) |
| 接口总览演示插件 1.3.0 | [下载插件](https://github.com/wetiao/douyin-comment-auto-reply-framework/releases/download/v4.32.1/api_showcase-1.3.0.zip) | [官网下载](https://app.paibug.site/download/api_showcase-1.3.0.zip) |
| 插件开发 Skill 1.15.0 | [下载 Skill](https://github.com/wetiao/douyin-comment-auto-reply-framework/releases/download/v4.32.1/paichong-plugin-skill-1.15.0.zip) | [官网下载](https://app.paibug.site/download/paichong-plugin-skill-1.15.0.zip) |
| SHA-256 校验清单 | [查看校验值](https://github.com/wetiao/douyin-comment-auto-reply-framework/releases/download/v4.32.1/SHA256SUMS.txt) | [官网校验值](https://app.paibug.site/download/SHA256SUMS.txt) |
| 全部版本 | [Releases](https://github.com/wetiao/douyin-comment-auto-reply-framework/releases) | [官网下载页](https://app.paibug.site/#download) |

- **完整解压后再运行**。不要只复制 `派虫抖音框架.exe`，`_internal` 与 `依赖` 目录必须保留在程序旁边。
- **体验多账号操作**　将 `api_showcase-1.3.0.zip` 拖入主窗口，或通过「插件 → 导入包…」导入。打开「界面」，在「操作账号」中选择昵称和 UID，确认模式为 `dry_run` 后进行只读演示。
- 首次启动会要求激活。公开测试期间可免费领取测试授权码，请加 **QQ 群 316795106**（群号、群二维码和官网入口也显示在客户端内）。
- 只从本仓库 Releases、官网或官方 QQ 群获取安装包。不要使用来源不明的“破解版”或二次打包版本。

## 主要能力

- **账号与登录**：桌面图形界面、多账号管理、抖音 App 扫码登录，无需先在浏览器里登录。
- **私信与群消息**：实时收件、历史消息读取、去重、会话列表；支持文字、图片、表情、分享等消息类型。
- **互动通知**：评论、提及、关注、点赞等互动通知集中接收，可交给插件自动处理。
- **评论与回复**：发表一级评论、回复一级/二级评论、删除评论、评论点赞；支持通过插件做批量任务，并对评论的公开可见性做只读核对。
- **直播福袋**：读取直播间福袋详情与参与条件，自动进入直播间、发送条件口令、参与免费福袋，并在开奖后查询中奖结果；支持手动测试与自动循环。
- **同城推荐**：通过安卓协议读取官方同城推荐流和城市列表，支持自动定位、城市码切换与首屏/续页加载。
- **账号关系**：关注/取消关注、粉丝与关注列表、作品详情与用户资料查询。
- **内容创作**：使用主站会话上传并发布作品、删除作品；支持私密、好友和公开可见性参数。
- **搜索与发现**：关键词搜索、热点、推荐流、同城推荐、城市列表、分享链接解析、表情目录。
- **插件系统**：插件 SDK 4.9.0 支持选择操作账号、清单校验、自定义插件窗口、事件订阅和手动派发；客户端接口列表覆盖 83 个公开能力；视频搜索支持 `search_id` 批次透传。
- **自动化接口**：插件直接调用进程内 `ctx.*` 接口。本机 HTTP 接口默认关闭。
- **自动更新**：客户端内检查、下载、SHA-256 与签名校验，替换失败自动回滚。
- **本地数据**：账号会话快照、日志、插件和配置保存在本机数据目录，可随客户端迁移。

## 抖音评论自动回复与私信自动回复

框架提供多账号收件、评论读取与回复、评论点赞、互动通知和事件派发；业务插件可以组合成评论关键词自动回复、评论区批量回复、私信关键词回复和群消息回复。

常用接口：

- 读取评论：`ctx.interaction.comments(video_id, cursor="0", count=20)`
- 回复评论：`ctx.interaction.reply(video_id, comment_id, text)`
- 发表评论：`ctx.interaction.comment(video_id, text)`
- 私信回复：`ctx.im.reply(message, text)`
- 私信发送：`ctx.im.send_text(account_id, conversation_id, text)`

评论自动回复类插件建议先在测试作品和测试账号验证公开可见性，再逐步启用批量任务；平台可能对评论进行审核或限制可见范围。

## 适用场景

如果你正在搜索以下能力，这个项目可能符合需求：

- 抖音多账号管理 / 多账号私信 / 多开抖音桌面客户端
- 抖音私信自动回复 / 抖音自动私信 / 关键词回复 / 粉丝私信管理
- 抖音评论自动回复 / 抖音评论区自动回复 / 评论批量回复 / 评论点赞
- 抖音群消息助手 / 群成员管理 / 群邀请
- 抖音直播福袋助手 / 自动抢福袋 / 开奖查询
- 抖音同城推荐流 / 城市列表 / 同城作品
- 抖音自动发布作品 / 作品删除 / 分享链接解析
- 抖音 Python 插件开发 / 插件 SDK / 本机自动化

## 快速开始

1. 从上面的下载链接取得 ZIP，解压到普通可写目录，双击 `派虫抖音框架.exe`。
2. Windows 如显示“未知发布者”提示，请先确认文件来自本仓库 Releases、官网或官方 QQ 群。
3. 加入 **QQ 群 316795106**，按群内说明获取**公开测试授权码**。
4. 打开「设置 → 激活/续费」，粘贴授权码完成激活。
5. 打开「账号管理 → 添加账号」，用抖音 App 扫码并确认。如需二次身份验证，请按提示完成，保留扫码窗口并等待登录结果。
6. 在「概览」「日志」「消息」「插件」页查看收件、互动和插件状态；设置页可检查版本更新。

更完整的步骤和常见问题见 [快速开始](docs/quickstart.md)。

默认数据目录：`%LOCALAPPDATA%\PaiChongDouyin\data`。请不要把该目录、登录快照或授权码发给别人。

## 评论发布与公开可见性

评论提交回执“已受理”不等于评论已经公开显示。平台可能按作品把新评论放入审核、折叠或有限可见状态。更换到可正常展示评论的目标作品后，批量发布可以继续按正常流程进行。

框架在评论受理后会只读核对平台评论状态；未公开展示的评论不会按成功处理，也不会因此自动重发。详见 [评论发布与公开可见性说明](docs/comment-visibility.md)。

## 插件开发

本仓库公开了插件 SDK、清单 Schema、接口手册和示例插件；**框架核心源代码仍然私有**。

- 安装包：[paichong_framework_sdk-4.9.0-py3-none-any.whl](assets/paichong_framework_sdk-4.9.0-py3-none-any.whl)
- 接口手册：[插件 SDK 接口手册](docs/plugin-sdk.md)
- 界面规范：[插件 UI 规范](docs/ui-guidelines.md)
- 示例插件：[api_showcase](examples/api_showcase/README.md)
- 清单 Schema：[plugin-manifest.schema.json](assets/plugin-manifest.schema.json)

开发多账号插件时，用 `ctx.accounts.list()` 读取当前租户的已登录账号，再用 `ctx.accounts.use(account_id)` 取得独立的账号上下文。参见[选择已登录账号](docs/plugin-sdk.md#选择已登录账号)。

使用 AI 助手开发插件时，可下载**插件开发 Skill 1.15.0**（包含 SDK、手册、示例、`SKILL.md` 和自动更新脚本）。每次使用前运行 `python scripts/sync_update.py --apply`，会按官网签名清单或 GitHub Release 检查并更新 Skill 文档、示例和资产。示例默认使用 `dry_run`，会实际执行只读查询。切换到 `live` 后，接口自检也会执行已配置的发送、互动、发布和删除操作。

业务插件统一放在 `<数据目录>\plugins\<插件名>\`，可通过客户端「插件 → 插件文件夹」直接打开；把插件 ZIP 或包含 `manifest.json` 的插件目录拖入主窗口即可导入/复制到该目录。启动或插件页刷新会自动发现新目录，修改已有插件后右键「重新加载」。Skill 已指示 AI 在开发时直接写入这个统一目录；直播玩法插件仍放在独立的 `<数据目录>\直播玩法\plugins\`。

## 公开测试说明

- 当前公开测试不收取软件使用费；客户端激活是为公测授权、设备绑定和版本管理保留的机制，不是付费墙。
- 免费测试授权码请从 QQ 群 **316795106** 获取。授权码、机器码和登录会话属于个人敏感信息，不要公开发布。
- 测试期间功能、接口和平台行为可能变化；不提供 SLA 或可用性保证。
- 软件仅供学习与个人研究使用，请勿用于商业或违法用途；请遵守抖音平台规则并控制操作频率。
- 批量任务和评论发布前，建议先确认目标作品允许正常评论/公开显示，避免对同一已受理评论重复提交。
- 公开测试结束后是否继续免费、是否调整授权方式，以作者后续公告为准。

## 常见问题

<details>
<summary><strong>这是开源项目吗？</strong></summary>

不是。本仓库是公开发行与文档页面，不包含框架核心源代码，也没有使用 MIT、Apache、GPL 等开源许可。插件 SDK、文档和示例公开，是为了让开发者可以开发插件。

</details>

<details>
<summary><strong>现在收费吗？怎么获取授权码？</strong></summary>

当前公开测试不收费。客户端仍需输入测试授权码；请加 QQ 群 **316795106** 获取，并按群内说明完成激活。公开测试结束后的授权方式以官方公告为准。

</details>

<details>
<summary><strong>评论显示“平台已受理”，但别人看不到？</strong></summary>

平台受理不代表公开展示。平台可能按作品进行审核、折叠或限制可见性。框架会以只读方式检查评论状态；如果评论持续不公开，应停止该作品的批量任务，先核对原评论，不要重复发送。参见[评论发布与公开可见性说明](docs/comment-visibility.md)。

</details>

<details>
<summary><strong>为什么客户端要求激活？</strong></summary>

激活用于登记公测授权、绑定设备和提供后续更新支持。未激活时客户端会限制功能；激活完成后即可使用公开测试功能。机器码不包含原始硬件信息，可在激活窗口复制。

</details>

<details>
<summary><strong>支持 macOS 或 Linux 吗？</strong></summary>

当前只提供 Windows 10/11 64 位客户端。浏览器登录不是前提条件；账号通过抖音 App 扫码登录。

</details>

<details>
<summary><strong>支持抖音直播福袋和同城推荐吗？</strong></summary>

支持。直播福袋提供福袋详情、进入直播间、发送条件口令、参与免费福袋和开奖查询；同城推荐提供官方同城推荐流与城市列表。自动福袋只处理免费口令福袋，粉丝团、付费礼物等条件会跳过。参见[直播福袋版本说明](https://github.com/wetiao/douyin-comment-auto-reply-framework/releases/tag/v4.32.0)和[插件 SDK 接口手册](docs/plugin-sdk.md)。

</details>

<details>
<summary><strong>可以做抖音私信自动回复和评论自动回复吗？</strong></summary>

可以。框架负责多账号收件、去重和通知派发，插件通过 `ctx.im`、`ctx.interaction` 和事件订阅实现私信回复、评论回复、关键词回复及批量互动。示例和接口说明见[插件 SDK 接口手册](docs/plugin-sdk.md)与[快速开始](docs/quickstart.md)。

</details>

<details>
<summary><strong>支持 AI 辅助开发插件吗？</strong></summary>

支持。项目提供插件 SDK、接口手册、清单 Schema、示例插件和插件开发 Skill；Skill 包含 `SKILL.md`、参考文档、示例与自动更新脚本，可配合 AI 助手生成或修改业务插件。

</details>

<details>
<summary><strong>如何反馈问题？</strong></summary>

可以在本仓库 Issues 提交问题，或加入 QQ 群 **316795106** 反馈。提交前请查看快速开始中的排查说明；不要发送 Cookie、session、授权码、机器码、密码、私信正文或评论正文。需要日志时，请在「日志 → 导出诊断日志」导出文件。发送前请检查内容、遮挡个人信息，只分享与问题相关的片段。

</details>

<details>
<summary><strong>使用自动化有什么风险？</strong></summary>

可能需要应对平台验证，也可能触发账号限制或封禁。请使用合规的操作频率，优先在测试账号上验证，并自行评估风险。软件按现状提供，作者不对账号封禁、数据丢失或平台规则变化承担责任。完整说明见[免责声明](DISCLAIMER.md)和[许可协议](LICENSE.md)。

</details>

## 常见搜索关键词

抖音多账号管理软件、抖音私信自动回复、抖音评论自动回复、抖音群消息助手、抖音自动发布作品、抖音直播福袋助手、抖音抢福袋、抖音同城推荐、抖音 Python 插件、抖音插件 SDK、抖音桌面客户端、Windows 抖音自动化工具。

English: Douyin multi-account automation, Douyin auto reply, Douyin private message bot, Douyin comment automation, Douyin live lucky bag, Douyin same-city feed, Douyin plugin SDK, Douyin desktop app for Windows.

## 文档

- [快速开始](docs/quickstart.md)
- [评论发布与公开可见性说明](docs/comment-visibility.md)
- [插件 SDK 接口手册](docs/plugin-sdk.md)
- [插件 UI 规范](docs/ui-guidelines.md)
- [示例插件](examples/api_showcase/README.md)
- [更新日志](CHANGELOG.md)
- 官网文档：[快速开始](https://app.paibug.site/docs/quickstart.html) · [插件 SDK 手册](https://app.paibug.site/docs/plugin-sdk.html)

## 支持与联系

| 渠道 | 信息 |
|---|---|
| QQ 交流群 | **316795106**（公开测试授权、版本通知、问题反馈） |
| 官网 | <https://app.paibug.site/> |
| 论坛/社区 | <https://app.paibug.site/community/> |
| 问题反馈 | [本仓库 Issues](https://github.com/wetiao/douyin-comment-auto-reply-framework/issues) |

<p>
  <img src="assets/qq-group.png" width="260" alt="派虫抖音框架交流群 316795106">
</p>

如果这个项目对你有帮助，欢迎给仓库点一个 Star ⭐，这有助于让更多需要抖音多账号、私信自动回复、评论自动回复和直播福袋工具的人找到项目。

## 许可证与声明

- [最终用户许可协议（公开测试版）](LICENSE.md)
- [免责声明](DISCLAIMER.md)
- [隐私说明](PRIVACY.md)
- [第三方组件与许可说明](THIRD-PARTY-NOTICES.md)
- [贡献说明](CONTRIBUTING.md)（不接收框架源代码贡献）
- [安全报告](SECURITY.md)

派虫抖音框架为专有软件，版权归作者所有。除许可协议明确授予的权利外，保留所有权利。本仓库不授予任何获取、修改或反向工程框架核心源代码的权利。

<p align="center"><sub>© 2026 派虫抖音框架 · 请在遵守平台规则的前提下使用</sub></p>
