# 接口总览演示插件

示例 1.3.0 适用于框架 4.26.0 及以上版本，使用插件 SDK 4.5.0 的多账号接口。
**默认 dry-run**：只执行只读查询，写操作只写日志，不会发消息、互动或发布。

## 安装与运行

1. 把本目录复制到客户端数据目录的 `plugins/` 下（或「插件 → 安装插件…」）；
2. 在「插件」页点 **「界面」**（或双击插件行）打开本插件自绘的窗口；
3. 在 **「操作账号」** 下拉框里根据昵称和 UID 选择账号，点 **「一键演示（自动找参数）」** 读取该账号的资料、作品和评论并回填参数。这一步只执行只读查询。
4. 先用 `dry_run` 运行接口自检，结果区会显示本次操作的 UID。确认操作账号和目标后，再按需切换到 `live`。
5. `live` 下，「发送测试消息」「发布私密作品」「删除作品」会直接执行对应操作。「运行接口自检」也会执行已配置的写操作。

## 选择操作账号

打开窗口时，插件调用 `ctx.accounts.list()` 读取本租户已登录的账号，优先显示上次保存的 `demo_account`，首次使用默认选择当前账号。已保存的账号掉线时显示「未登录」，请重新登录或手动选择其他账号。重新打开窗口可刷新列表。

每次启动窗口任务时，插件用 `ctx.accounts.use(uid)` 绑定所选账号，并保留点击时的配置。切换账号会清空会话 ID 和删除作品 ID，已经启动的任务仍使用原来选中的账号。收到私信时，自动回复沿用收件账号和原会话。

下面的示例只读取各账号的本地消息序号。

```python
for row in ctx.accounts.list():
    selected = ctx.accounts.use(row["accountId"])
    ctx.log.info("本地消息进度", account_id=selected.account_id, seq=selected.im.last_seq())
```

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
| `demo_account` | 窗口操作账号的 UID，沿用旧版「发送账号」配置 |
| `demo_conversation` | 所选账号的私信会话 ID |
| `demo_image_base64` | 发送图片的 base64（≤5MB） |
| `demo_sticker_url` | 收藏表情的图片地址 |
| `publish_file` / `publish_title` | 发布视频的本地文件与标题 |
| `delete_item_id` | 要删除的作品 ID |

## 接口覆盖

| 分类 | 接口 | 代码位置 |
|---|---|---|
| 事件 | `message.received`、`group.message.received`、`notification.received`、`message.unclassified`、`group.member.joined`、`comment.mentioned`、`comment.received`、`follow.received`、`manual.invoke` | `on_*` 处理器 |
| 多账号 | `ctx.accounts.list()`、`ctx.accounts.use(account_id)` | `build_ui` |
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
