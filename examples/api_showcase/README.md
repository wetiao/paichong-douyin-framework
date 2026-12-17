# 接口总览演示插件

一个插件覆盖 `framework_sdk` 的主要读写接口，既是可运行示例，也是接口速查表。
**默认 dry-run**：只执行只读查询，写操作只写日志，不会发消息、互动或发布。

## 安装与运行

1. 把本目录复制到客户端数据目录的 `plugins/` 下（或「插件 → 安装插件…」）；
2. 在「插件」页点 **「界面」**（或双击插件行）打开本插件自绘的窗口；
3. 点 **「一键演示（自动找参数）」**：自动读取当前登录账号的资料、作品、评论并回填关键词/用户/作品/评论/链接，然后跑一遍只读接口；
4. 需要写操作时再填目标、把 `mode` 改为 `live`，用「发送测试消息 / 发布私密作品 / 删除作品」并二次确认；
5. 自检/操作结果显示在窗口结果区，同时写入插件日志。

默认参数：`mode=dry_run`、关键词「抖音」、发送账号自动取当前账号；公开只读接口不需要手动填任何参数。

## 自绘窗口

清单声明：

```json
"ui": {"entry": "build_ui", "title": "接口总览演示", "width": 780, "height": 640}
```

插件实现：

```python
def build_ui(self, ctx, window):
    import customtkinter as ctk
    ctk.CTkLabel(window.root, text="我的插件").pack()
    ctk.CTkButton(window.root, text="保存",
                  command=lambda: window.save_config({"mode": "live"})).pack()
```

`window` 提供 `root`、`config`、`account_id`、`save_config(values)`、`ui_call(fn)`、`toast(...)`、`on_close(fn)`、`close()`。
耗时操作开线程，用 `window.ui_call(...)` 回 UI 线程更新控件。

## 配置

| 键 | 说明 |
|---|---|
| `mode` | `dry_run`（默认）/ `live`；只有 live 才执行写操作 |
| `reply_text` | 收到私信时自动回复的文本（live 模式） |
| `demo_user` | 用户 UID/secUid，用于资料、关系、关注 |
| `demo_video` | 作品 ID/链接，用于评论、点赞、收藏 |
| `demo_comment` | 评论 ID，用于回复评论与二级评论 |
| `demo_keyword` | 搜索关键词 |
| `demo_link` | 分享链接，用于 `ctx.video.resolve` |
| `demo_account` / `demo_conversation` | 发送私信的目标账号与会话 |
| `demo_image_base64` | 发送图片的 base64（≤5MB） |
| `demo_sticker_url` | 收藏表情的图片地址 |
| `publish_file` / `publish_title` | 发布视频的本地文件与标题 |
| `delete_item_id` | 要删除的作品 ID |

## 接口覆盖

| 分类 | 接口 | 代码位置 |
|---|---|---|
| 事件 | `message.received`、`group.message.received`、`notification.received`、`message.unclassified`、`group.member.joined`、`comment.mentioned`、`comment.received`、`follow.received`、`manual.invoke` | `on_*` 处理器 |
| 私信 | `ctx.im.reply`、`send_text`、`send_emoji`、`send_image`、`favorite_emoji` | `on_message` / `_write_demos` |
| 账号 | `ctx.account.profile`、`works`、`is_follower`、`relation` | `self_check` |
| 互动 | `comments`、`replies`、`reply`、`like`、`collect`、`follow` | `self_check` / `_write_demos` |
| 搜索 | `ctx.search.videos`、`ctx.search.users` | `self_check` |
| 热点/推荐 | `ctx.hot.realtime`、`rising`、`ctx.feed.recommend` | `self_check` |
| 解析 | `ctx.video.resolve` | `self_check` |
| 表情 | `ctx.emoji.list`、`search`、`detail`、`random` | `self_check` |
| 发布 | `ctx.publish.video`、`ctx.publish.delete` | `_write_demos` |
| 存储/日志 | `ctx.kv.get/set/get_int/set_int/incr/delete`、`ctx.log` | `on_load` / `self_check` |

## 安全建议

- 先保持 `mode=dry_run`，确认配置无误再改 `live`；
- 发布只使用 `visibility="private"`，验证后立即删除；
- 测试互动请用测试账号，避免影响真实用户。
