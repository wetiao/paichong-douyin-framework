# 派虫抖音框架插件 SDK 接口手册

插件负责选择事件、设置筛选条件和实现处理函数。宿主负责收件、分类和派发，并向函数提供 `Context` 与事件对象。插件可以只观察事件，按需调用宿主能力。

使用普通扫码账号进行群聊、提及、分享和邀请，见[Web 群聊与分享](#web-群聊与分享)。这些接口从框架 4.27.0 和插件 SDK 4.6.0 开始提供。请先在「设置 → 版本与更新」检查并安装更新。

Skill 包内含 `VERSION` 和 `scripts/sync_update.py`。每次使用 Skill 开发插件前运行 `python scripts/sync_update.py --apply`：它读取官网签名更新清单的 `skill` 字段，必要时回退 GitHub 最新 Release，校验后自动更新当前 Skill 的文档、示例、SDK wheel 和脚本；已经是最新或无法联网时继续使用本地资料。

## 运行第一个插件

1. 将插件开发 Skill 解压，在含 `assets` 和 `examples` 的目录打开 PowerShell，使用 Python 3.10 或更高版本创建虚拟环境。开发构建也可直接使用 `devkit` 中的同版 wheel。

   ```powershell
   py -3 -m venv .venv
   & .\.venv\Scripts\python.exe -m pip install --upgrade --no-index --no-deps .\assets\paichong_framework_sdk-4.9.0-py3-none-any.whl
   Copy-Item -LiteralPath .\examples\api_showcase -Destination .\api_showcase -Recurse
   ```

2. 在编辑器中选择刚创建的 `.venv\Scripts\python.exe`。以支持 Python 类型提示的编辑器打开 `api_showcase/plugin.py`。在 `@on(` 内可查看事件，在 `MessageFilter(` 内可查看筛选参数；输入 `event.` 或 `ctx.` 可以查看事件字段或宿主方法。
3. 示例默认 `mode=dry_run`：只读接口会实际查询，写操作只写日志；填好目标并把 `mode` 改为 `live` 后才会真正发送、互动或发布。
4. 在「插件」页点「安装插件…」选择 `api_showcase` 目录，或用「导入包…」导入示例 ZIP。点「界面」选择操作账号、确认模式，再运行接口自检。通过本机 HTTP 派发 `manual.invoke` 时，用 `payload` 指定已登录账号和动作，例如 `{"accountId":"替换为已登录账号的 UID","action":"self_check"}`。自检按已配置的参数执行，返回摘要写入插件日志。

**在编辑器里查看错误位置。** 使用 VS Code + Pylance 时，可在工作区设置中将 `python.analysis.typeCheckingMode` 设为 `standard`。使用 Pyright 时，可在插件工程的 `pyrightconfig.json` 中设置 `{"typeCheckingMode": "standard"}`。例如，在示例中把 `"image"` 写成 `"imgae"`，编辑器会标记该筛选声明，框架加载时也会给出修正建议。

示例源代码：[插件实现](../examples/api_showcase/plugin.py)，[清单](../examples/api_showcase/manifest.json)，[接口覆盖说明](../examples/api_showcase/README.md)。

## 插件自绘窗口

插件可以创建并布局自己的窗口，框架只提供 Toplevel 容器、线程桥和配置持久化，不渲染表单。先在清单里声明入口：

```json
"ui": {
  "entry": "build_ui",
  "title": "接口总览演示",
  "width": 780,
  "height": 640
}
```

插件类实现 `build_ui(self, ctx, window)`，该方法在 Tk 主线程执行，可以直接使用 `tkinter` / `customtkinter`：

```python
def build_ui(self, ctx, window):
    import customtkinter as ctk
    ctk.CTkLabel(window.root, text="我的插件").pack()
    ctk.CTkButton(window.root, text="运行",
                  command=lambda: self.run(ctx)).pack()
```

`window` 提供：

| 成员 | 说明 |
|---|---|
| `root` | Tk/CTk Toplevel，插件自由添加控件 |
| `config` | 当前插件配置的副本 |
| `account_id` | 打开窗口时绑定的活跃账号（没有登录账号时为空字符串） |
| `save_config(values, merge=True)` | 持久化配置；不重载插件实例，插件通过 `ctx.config` 读取新值 |
| `ui_call(fn)` | 从工作线程安全地回到 UI 线程执行 |
| `toast(message, kind="info")` | 轻提示 |
| `on_close(fn)` / `close()` | 关闭回调与关闭窗口 |

插件页在清单声明了 `ui.entry` 时会显示「界面」按钮（双击插件行也可打开）。耗时操作请自行开线程，完成后用 `window.ui_call(...)` 更新控件；不要在非 UI 线程直接操作 Tk 控件。

**交付与更新**：业务插件统一放在 `<数据目录>/plugins/<插件名>/`，通过「插件 → 插件文件夹」可直接打开该目录；把 ZIP 或包含 `manifest.json` 的插件目录拖入主窗口、选择「安装插件…」或「导入包…」，框架都会把插件放到这个统一目录。AI/开发者可直接把文件写进该目录：新目录由启动或「插件 → 刷新」自动发现；修改已有插件代码后右键「重新加载」；版本增加后「更新插件」保留原配置。既有已登记的外部开发插件仍可从原路径重载，但新插件统一放入 `plugins`。

**重启与恢复**　4.26.1 起，启动扫描按租户和清单名检查状态。停用后重启或更新都不执行插件代码，手动启用会恢复原配置。卸载会移除注册和配置，保留文件并记住卸载选择；要恢复，请重新安装目录或导入 ZIP。刷新统一插件文件夹时也会遵守停用/卸载记录。直播玩法插件由独立宿主加载，放在 `<数据目录>/直播玩法/plugins/`，不混入业务插件文件夹。旧版 4.26.0 没有这项修复，升级时无法还原旧版已丢失的记录。

**界面风格**：插件窗口应与客户端保持一致——使用 `customtkinter` 控件；主色 `#1677FF`，正文 `#1D2129`，辅助文字 `#86909C`，边框 `#E5E6EB`；外边距 18–20，圆角 12；危险操作二次确认；耗时操作开线程后 `window.ui_call` 回 UI。完整规范见插件开发 Skill 的 `references/ui-guidelines.md`（源码仓库 `框架/docs/UI设计规范.md`）。

## 订阅事件

在 `Plugin` 子类的公开实例方法上使用 `@on(event_type, *, account=None, where=None)`。处理函数签名为 `(self, ctx, event)`；可使用普通函数或 `async def`。稳定的字符串名称和 SDK 顶层常量均可使用。

| 顶层常量 | 事件名 | 载荷与触发条件 |
|---|---|---|
| `EVENT_MESSAGE` | `message.received` | `MessageView`。当前账号收到的一对一私信，可进一步区分普通和陌生人收件箱。 |
| `EVENT_GROUP_MESSAGE` | `group.message.received` | `MessageView`。已登录账号的收件响应或授权通道交付了可识别的群消息。 |
| `EVENT_GROUP_MEMBER_JOINED` | `group.member.joined` | `GroupMemberJoinedEvent`。每位已识别的新成员对应一次回调。 |
| `EVENT_COMMENT_MENTIONED` | `comment.mentioned` | `CommentMentionedEvent`。一条可定位的评论提及了当前账号。 |
| `EVENT_ACCOUNT_SESSION_CHANGED` | `account.session.changed` | `AccountSessionChangedEvent`。账号会话状态发生变化。 |
| `EVENT_NOTIFICATION` | `notification.received` | `MessageView`。IM 连接上的可见平台推送、互动通知同步所得的新记录，以及宿主已授权通道交付的通知共用此事件。纯角标更新不触发回调。 |
| `EVENT_UNCLASSIFIED` | `message.unclassified` | `MessageView`。已经有消息记录，其来源信息不足或互相冲突。未知内容类型仍可属于一个已知来源。 |
| `EVENT_COMMENT` | `comment.received` | 由接入方派发的字典，字段由该接入方约定。 |
| `EVENT_FOLLOW` | `follow.received` | 由接入方派发的字典，字段由该接入方约定。 |
| `EVENT_SCHEDULE` | `schedule.cron` | 定时事件字典。`@schedule(cron)` 声明 cron 表达式，处理函数可接收 `(self, ctx)` 或 `(self, ctx, event)`；实际触发需要宿主调度方。 |
| `EVENT_MANUAL` | `manual.invoke` | 手动调用事件，由发起方提供字典载荷。 |

桌面版的 IM 连接接收群消息和可见的平台推送。收到 WebSocket 互动通知信号时，框架立即唤醒当前账号的 HTTP 同步任务，平时约每 10 秒补查一次。`notification.received` 在同步任务读到新增通知详情后交付，信号本身不会触发插件回调。`comment.received` 和 `follow.received` 需由相应接入方派发，定时任务需由宿主调度。框架内部的同步告警显示在运行日志中。

## 选择已登录账号

框架 4.26.0 和 SDK 4.5.0 起，插件可通过 `ctx.accounts` 选择执行操作的账号。`ctx.account` 仍用于查询用户、管理本人资料等操作。

| 接口 | 返回值与范围 |
|---|---|
| `ctx.accounts.list()` | 返回 `list[dict]`。只读取当前租户本地已认证的会话，按 UID 去重，排除已失效或仅留有登录快照的账号。没有可用账号时返回 `[]`。 |
| `ctx.accounts.use(account_id)` | 返回绑定该 UID 的新 `Context`。原 `ctx` 和此前选出的其他上下文保持不变。 |

编辑器将账号字典标为 `AccountInfo`，将选定账号的上下文标为 `SelectedContext`。每项包含 `accountId`（字符串 UID）、`nickname`（昵称）、`avatarUrl`（无缓存时为空字符串）和 `sessionState`（本地会话状态）。列表查询不会联网核验登录状态。选择时请传入 `accountId`，昵称可能重复。

下面的只读示例按账号查询本地已入库的最大消息序号。

```python
def local_progress(ctx):
    progress = {}
    for row in ctx.accounts.list():
        selected = ctx.accounts.use(row["accountId"])
        progress[selected.account_id] = selected.im.last_seq()
    return progress
```

在 `selected` 上调用账号资料、私信、群聊、互动、搜索、发布、代理等接口时，框架使用选中的账号。同一租户内，同一插件的各个上下文共享配置和 KV。需要按账号保存进度时，可用 `f"last_seq:{selected.account_id}"` 作为键。

原 `ctx.im` 和 `ctx.proxy` 的用法保持不变。通过 `use` 得到的上下文可省略下表中的 `account_id`，也可沿用原签名并传入相同 UID。省略 UID 时，`fetch_messages` 的翻页游标须用关键字 `cursor=` 传入。

| 原调用 | 选定账号后 |
|---|---|
| `ctx.im.send_text(account_id, conversation_id, text)` | `selected.im.send_text(conversation_id, text)` |
| `ctx.im.send_image(account_id, conversation_id, image_base64)` | `selected.im.send_image(conversation_id, image_base64)` |
| `ctx.im.send_emoji(account_id, conversation_id, emoji)` | `selected.im.send_emoji(conversation_id, emoji)` |
| `ctx.im.send_text(account_id, group_id, text, group=True)` | `selected.im.send_text(group_id, text, group=True)` |
| `ctx.group.members(account_id, group_id, cursor=cursor)` | `selected.group.members(group_id, cursor=cursor)` |
| `ctx.im.favorite_emoji(account_id, sticker_url)` | `selected.im.favorite_emoji(sticker_url)` |
| `ctx.im.fetch_messages(account_id, conversation_id, cursor=cursor)` | `selected.im.fetch_messages(conversation_id, cursor=cursor)` |
| `ctx.proxy.switch(account_id, proxy_id)` | `selected.proxy.switch(proxy_id)` |

- 传给 `use` 的账号为空、不存在或已失效时，框架抛出 `RuntimeError("PLUGIN_ACCOUNT_NOT_LOGGED_IN")`。如果账号在列出后失效，请刷新列表再选择。
- 在绑定的上下文中传入其他账号 UID，或用 `selected.im.reply(message, text)` 回复其他账号收到的消息，会抛出 `ValueError("PLUGIN_ACCOUNT_MISMATCH")`。回复限于该账号收到消息的原私聊或原群，引用也须属于同账号、同会话。

## 监听账号会话状态

需要在账号失效时暂停任务的插件，可把 `account.session.changed` 加入清单的 `triggers`，再订阅对应状态。

```python
from framework_sdk import (
    EVENT_ACCOUNT_SESSION_CHANGED, AccountSessionChangedEvent,
    AccountSessionChangedFilter, Plugin, on,
)


class SessionMonitor(Plugin):
    @on(EVENT_ACCOUNT_SESSION_CHANGED, where=AccountSessionChangedFilter(state="expired"))
    def expired(self, ctx, event: AccountSessionChangedEvent):
        ctx.log.warn("账号登录已失效，请重新扫码", account_id=event.account_id, code=event.code)
```

省略 `where` 可接收全部状态。按 `account_id` 区分账号，按 `session_id` 区分本次登录的框架本地会话。事件还提供前一状态 `previous_state`（首次可为空）、当前状态 `state`、简短状态码 `code`（可为空）和 Unix 秒时间戳 `occurred_at`。六个字段均可用于等值筛选。事件不含平台登录凭证或原始请求、响应。

| `state` | 含义 |
|---|---|
| `online` | 会话可用，包括复核恢复 |
| `checking` | 正在核验登录状态 |
| `network_error` | 临时连接异常，尚不能据此判断登录失效 |
| `verification_required` | 当前操作需要完成身份验证 |
| `expired` | 已确认登录失效，需要重新登录 |

运行中的插件接收状态变化，重复检测到相同状态不会重复通知。会话恢复后再次失效会再次通知。插件加载前错过的状态不会回放。通知不会重发此前的业务操作。回调可能在后台线程执行，更新窗口时使用 `window.ui_call(...)`。

## 筛选一条消息

```python
from framework_sdk import EVENT_GROUP_MESSAGE, Context, MessageFilter, MessageView, Plugin, on


class GroupImages(Plugin):
    @on(EVENT_GROUP_MESSAGE, where=MessageFilter(
        message_type="image", direction="in", historical=False, replayed=False
    ))
    def on_group_image(self, ctx: Context, event: MessageView) -> None:
        ctx.log.info("收到本次新增的群图片", message_type=event.message_type)
```

- `account="123"` 仅接收匹配该接收账号 ID 的事件。省略 `account` 会匹配当前租户中派发至该插件的账号。
- `where` 默认不限制字段。每个键对应事件字段，多个条件同时按等值匹配。`MessageFilter(message_type="image")` 和 `{"message_type": "image"}` 表达同一条件。
- 使用 SDK 字段名，如 `message_type`、`sender_uid`。来自本机 HTTP 接口的 `messageType` 等 JSON 名称应由宿主在派发时转换。
- 需要“图片或视频”、正文包含关键词、时间范围等条件时，在处理函数内判断，如 `if event.message_type in ("image", "video"):`。在 `where` 里传列表不会表达“或”。
- 只处理首次实时收件时，同时指定 `historical=False` 和 `replayed=False`。同日的新消息也可能在重启后本地回放。
- 四种消息事件共用 `MessageFilter` 的字段集合。评论、关注、定时和手动事件使用字典载荷；对这些事件设置 `where` 时，应按提供该事件的宿主所约定的键名和值填写。

## 按账号、群和发送人选择回复目标

### 在群成员入群或评论提及时运行插件

安装 SDK 4.9.0 后，从 `framework_sdk` 导入下列对象。类型提示会列出各自可用的筛选字段和事件属性。

```python
from framework_sdk import (
    EVENT_GROUP_MEMBER_JOINED, EVENT_COMMENT_MENTIONED, Context, Plugin, on,
    GroupMemberJoinedEvent, GroupMemberJoinedFilter,
    CommentMentionedEvent, CommentMentionedFilter,
)


class CommunityEvents(Plugin):
    @on(EVENT_GROUP_MEMBER_JOINED, account="10001",
        where=GroupMemberJoinedFilter(group_id="70001"))
    def joined(self, ctx: Context, event: GroupMemberJoinedEvent) -> None:
        ctx.log.info("成员加入指定群", group=event.group_id, member=event.member_uid)

    @on(EVENT_COMMENT_MENTIONED, account="10001",
        where=CommentMentionedFilter(video_id="80001"))
    def mentioned(self, ctx: Context, event: CommentMentionedEvent) -> None:
        ctx.log.info("作品评论提及本账号", actor=event.actor_uid, comment=event.comment_id)
```

| 参数 | 含义 |
|---|---|
| 两类事件的 `account_id`、`occurred_at` | 接收事件的扫码账号 ID、平台事件时间（Unix 秒）。 |
| `event_id`、`message_id` | 前者用于识别同一次业务事件，可用于插件自身的幂等处理。后者定位触发它的原始消息或通知。 |
| 入群的 `group_id`、`group_name` | 新成员加入的群会话 ID 和可用的群名。 |
| `member_uid`、`member_name` | 实际入群的新成员。一个平台消息包含多位新人时，框架按成员分别派发。 |
| 入群的 `reply_target` | 原群入群记录的 `MessageView`。将其传给 `ctx.im.reply` 可定位原群。普通扫码账号经核验后默认使用 Web 群回复。 |
| `inviter_uid`、`inviter_name` | 平台明确提供的邀请人。不能确定时为空字符串，通过分享入口入群不等于对方主动邀请。 |
| 提及的 `mentioned_uid`、`actor_uid`、`actor_name` | 被提及的当前账号，以及平台提供的评论人 ID 和昵称。 |
| `video_id`、`comment_id`、`comment_text` | 被提及的作品、具体评论和平台提供的评论正文。缺失的可选文本为空字符串。 |

`where` 使用 `GroupMemberJoinedFilter` 或 `CommentMentionedFilter` 中的字段精确匹配，多个条件同时生效。ID 使用字符串。筛选新成员用 `member_uid`，筛选评论人用 `actor_uid`。把群筛选的 `member_uid` 错写为 `memeber_uid` 时，可以在编辑器或插件加载诊断中定位出错的键。

专用回调只处理首次实收。历史补收和启动回放可供查看，同一次入群、同一账号在同一评论中被提及，重复到达时均不再次触发专用处理器。成员退出后再次入群，有新的入群记录时仍会触发。通用消息订阅用于观察来源，欢迎或回复等业务动作应选择相应的专用回调，避免插件在通用和专用处理器里各执行一遍。向评论区回复时应使用评论能力和评论 ID，`ctx.im.reply` 处理的是会话内回复。

框架在调用专用处理器前持久化事件 ID。处理器抛错或进程在执行中退出时，同一事件不会自动重试。需要补偿业务操作的插件可使用 `event.event_id` 记录自己的执行结果。

完整可运行代码见[示例处理器](../examples/api_showcase/plugin.py)和[接口覆盖说明](../examples/api_showcase/README.md)。

### 筛选原会话的回复目标

例如，账号 `10001` 在群 `70001` 收到用户 `20002` 的消息。下面的处理器只观察同时满足这三个条件的新消息。将示例字符串替换成实际接收事件中的 ID。即使群名或昵称发生变更，这组条件仍按 ID 匹配。

```python
from framework_sdk import EVENT_GROUP_MESSAGE, Context, MessageFilter, MessageView, Plugin, on


class SelectedGroupMember(Plugin):
    @on(EVENT_GROUP_MESSAGE, where=MessageFilter(
        account_id="10001", group_id="70001", sender_uid="20002",
        direction="in", historical=False, replayed=False,
    ))
    def on_group_message(self, ctx: Context, event: MessageView) -> None:
        ctx.log.info("匹配指定群成员", account=event.account_id, group=event.group_id,
                     sender=event.sender_uid, message=event.message_id)
```

- **指定账号收到的私信**可以订阅 `EVENT_MESSAGE`，筛选 `account_id` 和 `sender_uid`。**指定群的全部成员**可以订阅 `EVENT_GROUP_MESSAGE`，仅筛选 `account_id` 和 `group_id`。
- `group_id` 表示群会话，`sender_uid` 表示发言人。对群事件调用 `reply` 表达发回该群的意图；要给成员发私信，需要该账号与该成员之间已有的单聊会话。
- 若用 `@on(..., account="10001")` 指定账号，可省略 `where.account_id`。两处同时填写时必须一致。

处理函数收到 `event` 后可以选用下列调用。每行是一次独立操作。

| 操作 | 调用 |
|---|---|
| 向原私聊或原群回复文字 | `ctx.im.reply(event, "回复文字")` |
| 在原私聊或原群引用触发事件的消息 | `ctx.im.reply(event, "回复文字", quote_message_id=event.message_id)` |
| 在原私聊或原群引用先前收到的消息 | `ctx.im.reply(event, "回复文字", quote_message_id=saved_message_id)` |

保存引用时，将消息 ID 与 `account_id`、`source_category`、`conversation_id` 一起保存。再次引用时，原消息应属于同一账号和会话。通知事件没有可对话的目标。

## Web 群聊与分享

**适用范围。** 框架 4.27.0 在普通扫码账号的本人资料核验通过后，自动为该会话绑定 Web 群回复。无需另开开放平台粉丝群权限，也无需配置 `group-replies.json`。宿主对同一登录会话、同一账号手动绑定的群回复通道优先，影响 `ctx.im.reply` 的群回复和引用。下面的主动发送、分享和群管理方法直接用选中账号的 Web 会话。平台仍可按账号状态、群身份和目标权限拒绝操作。

**验证范围。** 本节 Web 能力只做了离线验证，尚未使用真实扫码账号核实群查询、消息投递、对端卡片展示、提及提醒、引用效果或邀请结果。

### 查询群和成员

以下方法都返回字典。普通 `ctx` 需显式传 `account_id`。用 `selected = ctx.accounts.use(account_id)` 选定账号后，可省略首个账号参数，也可以显式传入同一账号。这个规则也适用于下表之后的发送接口。所有 ID 均按字符串传入。

| 普通上下文 | 选定账号后 | 结果 |
|---|---|---|
| `ctx.group.list(account_id, *, cursor="0", limit=20)` | `selected.group.list(cursor="0", limit=20)` | 服务端返回的一页群会话，只保留群记录。 |
| `ctx.group.info(account_id, group_id)` | `selected.group.info(group_id)` | 一个群的资料，包括 `conversationId`、`name`、`participantsCount`、`ownerUid`、`isParticipant` 等。 |
| `ctx.group.members(account_id, group_id, *, cursor="0", limit=50)` | `selected.group.members(group_id, cursor="0", limit=50)` | 一页成员，含所属群的 `conversationId`。每项有 `uid`、`secUid`、`alias`、`role` 和 `roleName`。 |
| `ctx.group.invite(account_id, group_id, uid)` | `selected.group.invite(group_id, uid)` | 直接邀请一位数字 UID 对应的用户。回执包含 `state`、`reason`、`submissionAttempted`、`conversationId`、`uid` 和 `operationId`。 |

群 ID 取群资料中的 `conversationId` 或群事件的 `event.group_id`。不要传群名、群主 UID 或 `conversationShortId`。群资料的 `isParticipant` 取 `True`、`False` 或 `None`，其中 `None` 表示成员身份未知。

群列表和成员页的 `limit` 是 1 至 100 的整数。读取 `items` 后检查 `hasMore`，为真时将字符串 `nextCursor` 原样作为下一页的 `cursor`。即使本页没有群，也可能还有下一页。实际查询的 `source` 为 `"server"`，查询失败会报错。要查询本地近期对话，可用 `ctx.im.conversations()`。

### 主动发送与分享

以下方法返回 `ReceiptView`。表中的 `conversation_id` 表示收件会话。默认发往已有私聊，传 `group=True` 时使用群 ID。请用布尔值，`group="false"` 等非布尔参数会引发 `IM_CONVERSATION_TARGET_MISMATCH`。原生提及只发群，群邀请卡只发私聊。

| 普通上下文 | 选定账号后 |
|---|---|
| `ctx.im.send_text(account_id, conversation_id, text, *, group=False)` | `selected.im.send_text(conversation_id, text, group=False)` |
| `ctx.im.send_image(account_id, conversation_id, image_base64, *, group=False)` | `selected.im.send_image(conversation_id, image_base64, group=False)` |
| `ctx.im.send_emoji(account_id, conversation_id, emoji, *, group=False)` | `selected.im.send_emoji(conversation_id, emoji, group=False)` |
| `ctx.im.send_mention(account_id, conversation_id, text, mentions)` | `selected.im.send_mention(conversation_id, text, mentions)` |
| `ctx.im.share_user(account_id, conversation_id, user, *, group=False)` | `selected.im.share_user(conversation_id, user, group=False)` |
| `ctx.im.share_work(account_id, conversation_id, work, *, group=False)` | `selected.im.share_work(conversation_id, work, group=False)` |
| `ctx.im.send_link_card(account_id, conversation_id, url, *, title="", description="", cover_url="", group=False)` | `selected.im.send_link_card(conversation_id, url, title="", description="", cover_url="", group=False)` |
| `ctx.im.share_group(account_id, conversation_id, group_id)` | `selected.im.share_group(conversation_id, group_id)` |

- **群图片与表情**　图片传纯 Base64 字符串，解码后最多 5 MiB。表情传内置名称，如 `"比心"`。
- **原生提及**　`mentions` 为非空列表。每项含成员的 `uid` 和不带 `@` 的 `name`。可选的 `offset` 是插入前原始正文的 Python 字符位置，从 0 到 `len(text)`，默认 0。正文里不用预先写入提及。框架在指定位置插入 `@名字 `，同一位置按列表顺序插入，自动计算 UTF-16 高亮位置。含提及的最终正文最多 16000 个 UTF-16 码元。
- **用户名片**　`user` 是要分享的用户标识。分享本人时可用已核验的 UID 或 secUid。分享他人时优先使用 secUid，框架需查到对应资料。仅传数字 UID 时会先从互关、粉丝、关注中查找 secUid，每类最多查 4 页，每页 50 人。查不到会报 `USER_SEC_UID_NOT_FOUND`，资料不匹配也会停止。
- **作品分享**　`work` 传 15 至 22 位数字作品 ID 字符串或能解析的抖音作品链接。框架读取作品详情，按视频或图集生成分享消息。链接无法解析、作品不可读取或图集没有可用图片时会失败。
- **链接卡片**　`url` 和可选的 `cover_url` 使用 HTTP 或 HTTPS 地址。这个接口传递整张链接卡，不能为正文中任意一段文字指定蓝字跳转，也不提供自定义问答卡模板。
- **邀请**　`share_group` 向指定私聊发一张群邀请卡，`group.invite` 直接向群提交成员邀请。两者的 `accepted` 都只表示请求获受理。实际入群可通过入群事件或重新查询成员确认。结果为 `unknown` 时先核对，避免重复发送。

### 用 MockContext 离线试跑

在已安装 `framework_sdk` 4.9.0 的 Python 环境中运行。下例只记录调用，模拟查询会返回空页，模拟回执不能证明真实平台受理。

```python
from framework_sdk import Mention, MockContext, mock_message

account_id, group_id, uid = "10001", "70001", "20002"
direct = "0:1:10001:20002"
ctx = MockContext(account_id=account_id)
selected = ctx.accounts.use(account_id)

page = ctx.group.list(account_id)
while page["hasMore"]:
    page = selected.group.list(cursor=page["nextCursor"])
assert selected.group.info(group_id)["conversationId"] == group_id
assert selected.group.members(group_id)["items"] == []

text = "收到啦🙂，请查收"
mentions = [Mention(uid=uid, name="小林", offset=text.index("请"))]
receipt = selected.im.send_mention(group_id, text, mentions)
assert receipt.accepted and ctx.im.sent[-1]["mentions"][0]["offset"] == 5

event = mock_message("发我一份", account_id=account_id, conversation_id=group_id,
                     source_category="group", sender_uid=uid, message_id="901")
assert selected.im.reply(event, "已发", quote_message_id=event.message_id).accepted
assert ctx.im.send_text(account_id, group_id, "收到", group=True).accepted
assert selected.im.share_user(direct, account_id).accepted
assert selected.im.share_work(group_id, "7000000000000000001", group=True).accepted
assert selected.im.send_link_card(direct, "https://example.org", title="活动详情").accepted
assert selected.im.share_group(direct, group_id).accepted
assert selected.group.invite(group_id, uid)["state"] == "accepted"
```

### 旧宿主兼容配置

本节仅供仍在使用官方粉丝群发送通道的旧宿主维护配置。从 4.27.0 起，只有群回复通道尚未绑定时，宿主才尝试使用旧配置。它不会覆盖已绑定的 Web 或手动通道，也不会在 Web 提交失败后自动补发。

旧版官方通道依赖经营者账号的 `im.group_message` 权限、该账号在应用下的 `open_id` 和经营授权凭证（business token）。旧版接入资料见[群消息能力与授权](https://developer.open-douyin.com/docs/resource/zh-CN/mini-app/develop/tutorial/open-capabilities/management/private-domain/private-and-group-message)、[群消息 Webhook](https://developer.open-douyin.com/docs/resource/zh-cn/mini-app/develop/server/reach-marketing/instant-message/group-chat/group-message/group-fans-webhook)和[发送身份变更公告](https://developer.open-douyin.com/forum/bulletin/post/68a5727a8df1fae01b3e6b68)。

旧版配置文件为框架数据目录中的 `group-replies.json`（默认路径为 `%LOCALAPPDATA%\PaiChongDouyin\data\group-replies.json`）。每个账号单独配置一组映射。以下值均为占位符。

```json
{
  "accounts": {
    "<扫码账号的 account_id>": {
      "open_id": "<同一经营者在此应用中的 open_id>",
      "token_env": "DSH_GROUP_ACCESS_TOKEN",
      "groups": {
        "<插件收到的 event.group_id>": "<同一粉丝群的开放平台 group_id>"
      }
    }
  }
}
```

1. 映射左侧使用该账号收到的群事件中的 `group_id`。右侧使用同一个粉丝群在官方查询群信息接口返回的 `group_id`，也可以使用该群官方 Webhook 中的 `content.conversation_short_id`。工作台群列表提供的 `group_token` 是另一种参数，本配置使用 `group_id`。[官方发送群消息接口](https://developer.open-douyin.com/docs/resource/zh-CN/mini-app/develop/server/reach-marketing/instant-message/group-chat/group-message/im-group-message-send)
2. 将经营授权凭证写入 `token_env` 指定的环境变量，确保启动框架的进程可以读取它。群回复时宿主会重新读取 JSON 映射，保存后下一次群回复即生效。更换 Windows 环境变量值后，从已取得新变量的环境重新启动框架。多个经营者使用各自的变量名。
3. 插件只传入收到的 `event` 和文字。旧通道按账号和群 ID 查映射，只向列入该账号配置的粉丝群提交请求，文本长度限制为 150 字。

旧版官方通道仅支持普通文字回复。传入 `quote_message_id` 时，此通道返回 `GROUP_QUOTE_UNSUPPORTED`，不会提交一条省略引用的消息。当前 Web 群回复可按上文示例请求原生引用。

### 宿主接入其他已授权的群通道

自建宿主已有群收发授权时，可以调用 `Runtime.bind_message_feed(session_id, group_sender=send_group)` 绑定当前已登录的会话，并把返回的函数接到解码后的收件事件流。普通插件只需使用 `ctx.im.reply`。

每次发送时，宿主会以关键字调用 `send_group(account_id=..., conversation_id=..., message=..., quote_message=..., text=..., operation_id=...)`。其中 `message` 是触发回复的原始收件记录；`quote_message` 是按账号、来源和会话核对过的被引记录，普通回复时为 `None`。两条记录可以是同一群内的不同消息。

通道接入方负责按其授权接口提交，并将真实回执转换成字典（含 `state`，可附 `reason`、`messageId`）。只有底层通道能携带原消息引用时，插件的群引用请求才能发出原生引用。插件可以通过 `ReceiptView.state` 和 `reason` 处理通道返回的结果。

## MessageView 字段

下表的默认值用于手工构造 `MessageView`。实际收件由宿主填写可确认的字段。插件可以使用 `event.is_incoming` 读取入站状态。

| 字段 | 类型与构造默认值 | 含义 |
|---|---|---|
| `account_id`、`conversation_id` | `str`，必填 | 接收账号标识及会话标识。 |
| `group_id` | `str`，只读 | 群消息取所属群的 `conversation_id`，其他来源为空字符串。 |
| `message_id`、`server_message_id` | `str`，`""` | 消息标识及可取得的服务端标识。自行去重时应同时考虑账号、来源及会话。 |
| `direction`、`is_incoming` | `Direction`，`"in"`；`bool`，计算属性 | `in`、`out`；`is_incoming` 表示方向为 `in`。 |
| `source_category` | `SourceCategory`，`"unknown"` | 私信 `direct`、群消息 `group`、平台通知 `notification`、未归类 `unknown`。 |
| `inbox_source` | `InboxSource`，`"unknown"` | 私信的二级来源为普通 `normal`、陌生人 `stranger` 或未知 `unknown`。旧单聊也可缺少二级来源。 |
| `entry_source` | `EntrySource`，`"unknown"` | 对方从何处发起私信。当前收件通道没有可核实的主页、作品或直播间入口。 |
| `message_type` | `MessageType`，`"text"` | 归一化的内容类别，取值见下表。 |
| `raw_message_type` | `int \| str \| None`，`None` | 原始编号或类型名，未知类型保留原值供诊断。 |
| `text` | `str`，`""` | 可取得的文字、分享标题或卡片描述。图片、表情等可以没有文字。 |
| `sender_uid`、`sender_name` | `str`，`""` | 发送人标识和可取得的昵称。 |
| `sender_relation`、`relation_checked_at` | `SenderRelation`，`"unknown"`；`float`，`0.0` | 关系包括 `follower`、`following`、`mutual`、`unknown`。时间为本次关系证据的 Unix 秒数。 |
| `group_name`、`notification_title` | `str`，`""` | 已知的群名、平台通知标题。 |
| `occurred_at` | `float`，`0.0` | 消息原始发生时间，单位 Unix 秒。 |
| `historical`、`replayed` | `bool`，均为 `False` | 首次入库时属于历史补收；本次投递来自本地回放。两项可同时为真。 |
| `raw` | `dict`，新空字典 | 当前适配层留下的原始业务字段，键随事件来源而异。日常路由优先使用上面的稳定字段。 |

| 内容 | `message_type` 可选值 |
|---|---|
| 文字、表情消息、引用回复 | `text`、`sticker`、`quote` |
| 图片、视频、语音 | `image`、`video`、`voice` |
| 分享视频、分享图集、卡片 | `shared_video`、`shared_album`、`card` |
| 仅看一次、撤回、已读、未识别 | `view_once`、`recall`、`read`、`unknown` |

来源和类型独立，例如「群里分享的作品」可同时满足 `source_category="group"` 和 `message_type="shared_video"`。撤回、已读、语音只在输入确认了类型时标记；未知编号仍可通过 `raw_message_type` 查看。

## 上下文、状态与回执

| 接口 | 参数与结果 |
|---|---|
| `ctx.account_id`、`ctx.tenant_id`、`ctx.now` | 当前账号、租户和本次上下文创建时的 Unix 时间。插件加载期间可能尚无账号。 |
| `ctx.config.get(key, default=None)`、`ctx.config.all()` | 读取安装时的配置项或整份配置字典。 |
| `ctx.kv.get(key)`、`set(key, value)`、`delete(key)` | 按租户与插件名存取字符串，读取不存在的键返回 `None`。需要按账号记状态时，在键中加入账号标识。 |
| `ctx.kv.get_int(key, default=0)`、`set_int(key, value)`、`incr(key, amount=1)` | 读取、写入整数或增加指定值。`incr` 返回更新后的整数。 |
| `ctx.log.info(message, **fields)`、`warn(...)`、`error(message, exc_info=False, **fields)` | 记录插件日志，可附带结构化字段。 |
| `ctx.im.send_text(account_id, conversation_id, text, *, group=False)` | 默认向已有单聊发送文字，指定 `group=True` 时发往群会话，返回 `ReceiptView`。图片、表情、提及、卡片和群管理见 [Web 群聊与分享](#web-群聊与分享)。 |
| `ctx.im.reply(message, text, *, quote_message_id=None)` | 按传入的 `MessageView` 选择账号及原会话。省略关键字参数时普通回复，传入字符串消息 ID 时请求引用回复。返回 `ReceiptView`。 |
| `ctx.im.send_to(account_id, uid, text)` | 对**没有会话记录**的用户发起首条私信。会话由平台建立，成功后返回含 `conversationId` 的回执；后续消息用返回的会话走 `send_text`。选中账号时用 `ctx.selected.im.send_to(uid, text)`。 |
| `ctx.im.fetch_messages(account_id, conversation_id, cursor="")` | 先读账号的一页本地收件记录，再按会话筛选 `MessageView`。即使 `items` 为空，若 `hasMore` 为真，仍可传入 `nextCursor` 继续读取。 |
| `ctx.im.status()` | 返回当前账号私信监听状态、最近同步时间、错误与陌生人收件状态。 |
| `ctx.im.last_seq()` | 返回当前账号已入库的最大消息序号。 |
| `ctx.im.conversations(limit=20)` | 默认按本地消息聚合，`unreadSupported=false`。实验开关 `DSH_IM_SERVER_CONVERSATIONS=1` 会尝试读取服务端列表。查询失败或列表为空时返回本地结果，附 `serverError` 或 `serverEmpty`。 |
| `ctx.interaction.comment(video_id, text)` | 在指定作品下发表一条一级评论，返回 `videoId`、`operationId`、`state`、`commentId`、`commentVisible`、`verificationRequired`。 |
| `ctx.interaction.comment_like(video_id, comment_id, liked=True)` | 点赞/取消点赞评论；`root_comment_id` 用于二级回复场景。 |
| `ctx.interaction.delete_comment(video_id, comment_id)` | 删除自己发表的评论；只能删自己的，平台拒绝时抛错。 |
| `ctx.interaction.delete_comments(video_id, comment_ids, stop_on_error=False)` | 批量删除评论；逐条返回 `items`、`deleted`、`failed`。 |
| `ctx.interaction.like_comments(video_id, comment_ids, liked=True, stop_on_error=False)` | 批量点赞/取消点赞评论；逐条返回 `items`、`updated`、`failed`。 |
| `ctx.video.detail(video_id)` | 读取作品详情，返回平台字段与归一化字段。 |
| `ctx.account.own_works(cursor="0", count=20)` | 读取当前账号自己的作品，包含私密/审核状态字段。 |
| `ctx.account.relationships(kind, *, offset=0, count=20, refresh=False)` | `followers` 查询粉丝，`following` 查询关注，`friends` 查询互关。 |
| `ctx.account.follow_status(sec_uid, expected_uid)` | 核对指定用户是否已关注；两个 ID 都必填。 |
| `ctx.account.follow_verification(phase, operation_id="")` | 关注触发官方验证时，`phase` 使用 `start`、`status`、`refresh`。评论验证的查询阶段才使用 `poll`。 |
| `ctx.account.update_profile(nickname=None, signature=None, *, avatar_path=None, operation_id="")` | 修改当前账号的昵称、简介或头像；头像审核通过后展示。 |
| `ctx.interaction.comments(video_id, *, cursor="0", count=20)` | 读取一级评论；`replies`、`reply`、`like`、`collect`、`follow` 用法不变。 |
| `ctx.feed.same_city(*, city="", count=20, pull_type=1)` | 读取官方安卓同城推荐流。`city=""` 自动定位，也可传城市码；首屏 `pull_type=1`、续页 `pull_type=2`，无游标。 |
| `ctx.feed.cities()` | 返回同城城市列表：`here`、`hot`、`all`。 |
| `ctx.live_lucky.feed(*, limit=40)` | 读取官方直播推荐流房间，含 `webRid`、`roomId`、`hasLottery` 等字段。 |
| `ctx.live_lucky.scan(*, limit=40, min_wait=30, free_only=True)` | 扫描推荐流中剩余时间足够的福袋；优先只查询带 `hasLottery` 标记的房间。 |
| `ctx.live_lucky.room(web_rid)`、`enter(web_rid)`、`leave(web_rid)` | 解析直播间、进入直播间、退出直播间。`leave` 应在停止或关闭窗口时调用。 |
| `ctx.live_lucky.info(web_rid)` | 读取当前福袋的奖品、开奖时间、参与条件、`freeEligible` 与 `conditionTypes`。 |
| `ctx.live_lucky.check(web_rid, lottery_id="")` | 查询参与资格与开奖结果：`activated`、`userCondition`、`result`（`pending`/`won`/`lost`）、`prize`。 |
| `ctx.live_lucky.participate(web_rid, *, min_wait=12, send_command=True)` | 提交手动参与、发送条件口令并查询 `user_condition.has_activated`；只自动处理免费福袋。 |

`comment` 需要平台允许该账号评论。出现 `verificationRequired=true` 时，插件应停止重试并保留 `operationId`。只有在回执明确为 `not_sent`、`automaticRetryAllowed=true`、验证发生在提交和回查之前、操作号与原会话一致且验证通过等条件满足时，桌面宿主才会尝试继续原操作一次。提交结果未知时先核对，不要换操作号自动补发。

`ReceiptView` 的必填字段是 `operation_id` 和 `state`。状态有 `accepted`（平台受理）、`rejected`（平台拒绝）、`unknown`（结果待定）。`accepted` 属性仅在状态为 `accepted` 时为真。可选字段包括 `reason`、`message_id`、`server_message_id`（默认空字符串）以及 `status_code`（默认 `None`）。对端是否已读需要独立证据。

对评论和回复而言，`state="accepted"` 只表示平台受理了本次提交；平台仍可能因审核、折叠或可见范围限制而不公开展示。`commentVisible` 只有在回查确认可见时才是 `true`；未确认时不能对外宣称评论已经公开成功。

### 批量发表评论与公开可见性

平台可能按目标作品对评论进行审核或限制可见范围。同一账号在某个作品下持续受限，不代表接口或账号整体不可用；更换到允许正常展示的作品后，评论可以公开显示，批量任务可以继续按正常流程发送。

SDK 没有单独的批量发表评论方法。需要批量时，可以循环调用 `ctx.interaction.comment(video_id, text)`，每条使用独立的操作号并逐条处理回执。批量开始前，建议先在目标作品验证一条评论确实可以公开显示；遇到受理但未公开、验证未完成或结果未知时，停止该目标并核对，不要重复提交已受理的评论。

`state="accepted"` 只表示平台受理；只有 `commentVisible=true` 才表示框架已回查确认可见。

`ctx.live_lucky` 使用当前扫码账号的直播登录会话。`participate` 会提交 `condition_type=6`、发送福袋条件中的口令（如有），并在口令被识别后继续提交条件，直到 `user_condition.has_activated=true` 或超过轮询次数。粉丝团、付费礼物、分享、关注等非免费口令条件会返回 `skipped=true` 与原因，不会自动扣除账号资产。平台可能对高频福袋查询返回 444 或滑块验证，建议循环间隔 3–5 秒，不要并发扫描多个账号。

当网页互动写操作已把当前账号标记为需要验证时，评论、回复、点赞、收藏、关注、评论点赞、删除评论和资料修改等网页写入会返回 `ACCOUNT_VERIFICATION_REQUIRED`，在验证完成或重新登录之前不会继续提交。插件应停止自动重试，等待用户完成官方验证；验证入口本身不受此限制。私信与创作中心使用各自的验证链路，不受这个网页互动闸门影响。

### 修改本人资料

`ctx.account.update_profile` 修改当前登录账号的资料，不需要传入账号 ID：

```python
result = ctx.account.update_profile(
    nickname="新的昵称",
    signature="新的简介",       # 传空字符串可清空；省略则不修改
    avatar_path=r"C:\images\avatar.png",  # 省略则不修改头像
)

ctx.log.info("资料提交结果", state=result["state"],
             operation_id=result["operationId"],
             avatar_review=result.get("avatarReviewPending"))
```

| 参数 | 规则 |
|---|---|
| `nickname` | 省略或 `None` 表示不修改；字符串，最多 20 个 UTF-16 字符，不能换行或包含控制字符。 |
| `signature` | 省略或 `None` 表示不修改；字符串最多 1000 个 UTF-16 字符；空字符串表示清空。平台还会校验内容。 |
| `avatar_path` | 框架进程可读的本机图片路径。支持 JPEG/PNG/GIF/WebP/BMP，源文件最大 5 MB；框架会居中裁剪并缩放到 1080×1080 后上传。GIF/动态图取首帧。 |
| `operation_id` | 可选，省略时宿主生成 UUID。相同的操作编号和相同请求再次调用会返回已保存结果；同一编号用于不同请求会报 `PROFILE_OPERATION_CONFLICT`。 |

返回值包含 `state`（`accepted`/`rejected`）、`operationId`、`statusCode`、`statusMsg`、`changed`（修改字段列表），以及 `nickname`/`signature`/`avatarUri`。头像上传提交成功后 `avatarReviewPending=true`，表示平台仍可能处于审核阶段；请稍后通过 `ctx.account.profile` 或客户端确认实际展示。

平台业务拒绝（例如昵称不符合规则）会返回 `state="rejected"` 和平台 `statusCode`，不会自动重试。字段校验失败、网络错误或登录失效会抛出异常；网络结果未知时不会自动重发，重试前请确认或使用新的操作编号。图片上传链路经过 `/aweme/v1/web/image/upload/token` → ImageX → TOS → 最后一次 `commit/user`；头像与昵称/简介会在同一个提交请求中一并发送。

## 上传与删除作品

扫码登录一次后，私信、搜索、互动、热点、推荐、上传发布和删除使用同一个会话。发布不需要创作者中心二维码，不需要导入浏览器 Cookie，也不会启动浏览器。

| 接口 | 参数与结果 |
|---|---|
| `ctx.publish.video(file_path, *, title="", visibility="private")` | 上传本地视频并发布。返回 `itemId`、`videoId`、`link`、`visibility`、`title`，以及平台返回的 `width`、`height`、`duration`。 |
| `ctx.publish.delete(item_id)` | 删除已发布作品。返回平台原始响应；`status_code` 不为 0 时框架直接抛错，不会把失败当成功。 |
| `ctx.publish.delete_many(item_ids, stop_on_error=False)` | 批量删除作品；返回 `items`、`deleted`、`failed`，逐条记录成功/失败，默认继续处理剩余项。 |

`visibility` 只接受 `private`（仅自己可见，默认）、`friends`（好友可见）、`public`（公开）。发布前会先校验可见范围，非法值立即抛出 `INVALID_VISIBILITY`，不会发出任何网络请求。

```python
from framework_sdk import EVENT_MANUAL, Context, Plugin, on


class Publisher(Plugin):
    @on(EVENT_MANUAL)
    def publish(self, ctx: Context, event: dict) -> None:
        item = ctx.publish.video(event["file"], title="今日更新", visibility="private")
        ctx.log.info("已发布", item_id=item["itemId"], link=item["link"])
        # 测试作品清理：
        # ctx.publish.delete(item["itemId"])
```

常见错误码：

| 错误 | 含义 |
|---|---|
| `LOGIN_SESSION_EXPIRED` | 平台不再认可该账号会话（例如同一账号在别的地方重新登录过）。应提示用户重新扫码，不要重复重试上传。 |
| `PLUGIN_ACCOUNT_NOT_LOGGED_IN` | 该账号当前没有可用会话。 |
| `LICENSE_REQUIRED` | 未授权、过期或吊销时，发布与删除被阻断。 |
| `VIDEO_FILE_NOT_FOUND` / `VIDEO_FILE_EMPTY` | 本地文件不存在或为空。 |
| `INVALID_VISIBILITY` | 可见范围不是 `private`、`friends`、`public`。 |
| `CREATOR_UPLOAD_AUTH_FAILED` / `CREATOR_TOS_UPLOAD_FAILED` / `CREATOR_PUBLISH_FAILED` / `CREATOR_DELETE_FAILED` | 平台对应阶段失败，消息中带平台状态码或原因（例如 `2054` 表示平台不认可该作品）。 |

发布走创作者中心同一条纯协议链路：`upload/auth/v5` → VOD `ApplyUploadInner` → TOS 上传 → `CommitUploadInner` → `create_v2`；删除走 `aweme/delete`。请求签名由随包 Node 运行时生成，会话与主站共用。

## 清单与加载诊断

一个插件目录至少包含 `manifest.json` 和入口 Python 文件。清单需要 `name`、`version` 与 `entry`；`entry` 格式为 `文件名.py:类名`。可用 `triggers` 列出事件名，用 `permissions` 声明能力。程序实际按方法上的装饰器注册处理器。

**声明最低框架版本。** 使用 Web 群聊与分享功能的插件，在清单中填写 `"min_framework": "4.27.0"`。该字段指运行客户端的最低版本，插件自己的版本写在 `version`，开发时安装的 SDK 有独立版本号。未声明最低版本的旧插件仍可加载。

从框架 4.27.1 起，安装、导入、更新和加载会检查这一要求。版本不足时，客户端提示升级并在执行插件代码前停止，导入不兼容的 ZIP 不会覆盖原插件。请在实际运行的框架中打开「设置 → 版本与更新 → 检查更新」，升级后重新导入或打开插件。旧框架本身不会检查此字段，面向旧版分发的插件可在入口处检查自己依赖的能力。

如需编辑器补全清单键和事件名，可从开发 Skill 的 `assets/` 或开发构建的 `devkit/` 复制 `plugin-manifest.schema.json` 到插件目录，在清单顶层加入 `"$schema": "./plugin-manifest.schema.json"`。正式客户端 ZIP 未附 `devkit/`。

例如，将随包示例中群图片筛选的 `"image"` 改成 `"imgae"` 后再安装，宿主会给出下面的诊断。此处省略了机器上的目录前缀。

```text
插件 com.paichong.api_showcase · …\plugin.py:22 · ApiShowcase.on_group_image where.message_type：收到 'imgae'；可选 text、sticker、image、video、shared_video、shared_album、card、quote、view_once、voice、recall、read、unknown；你是否想写 'image'？
```

| 写法 | 应检查的位置 | 改法 |
|---|---|---|
| `@on("gruop.message.received")` | 事件名 | 使用 `EVENT_GROUP_MESSAGE`。 |
| `where={"mesage_type": "image"}` | 处理函数的 `where.mesage_type` | 改为 `message_type`。 |
| `where={"message_type": "imgae"}` | 处理函数的 `where.message_type` | 改为 `"image"`，或从编辑器候选值选择。 |
| `where={"historical": "false"}` | 处理函数的 `where.historical` | 使用 Python 布尔值 `False`。 |
| `where={"sender_uid": 20002}` | 处理函数的 `where.sender_uid` | ID 使用字符串 `"20002"`。 |
| 为 `EVENT_MESSAGE` 设置 `group_id="70001"` | 订阅事件与 `where.group_id` | 要匹配这个群，订阅 `EVENT_GROUP_MESSAGE`。 |
| 群消息处理器使用 `source_category="direct"` | 订阅事件与来源条件 | 将来源改为 `"group"`，或省略已由事件名确定的来源。 |
| `def handle(self, event): ...` | 处理函数的调用签名 | 改为 `def handle(self, ctx, event): ...`。 |
| 清单中第二个事件拼错 | `manifest.json` 的 `triggers[1]` | 使用上表中的完整事件名。清单数组下标从 0 开始。 |

正式安装或重新加载会检查声明，即使编辑器没有做静态检查也能发现上述问题。运行时需要查看实际匹配结果时，可在处理器中写一条插件日志，或使用示例的 `MockContext.run(plugin, event_type, event)` 在本地派发合成事件。
