"""接口总览演示插件：一份代码覆盖插件 SDK 的读写接口。

默认 `mode=dry_run`：只执行只读查询，所有写操作（发消息、互动、发布、删除）
只写日志、不真正执行。把配置改成 `mode=live` 并填好目标后，才会实际调用。

安装后向插件派发一次 `manual.invoke`（payload `{"action": "self_check"}`）即可
运行完整自检，结果会写入插件日志。
"""

from framework_sdk import (
    EVENT_COMMENT,
    EVENT_COMMENT_MENTIONED,
    EVENT_FOLLOW,
    EVENT_GROUP_MEMBER_JOINED,
    EVENT_GROUP_MESSAGE,
    EVENT_MANUAL,
    EVENT_MESSAGE,
    EVENT_NOTIFICATION,
    EVENT_UNCLASSIFIED,
    CommentMentionedEvent,
    GroupMemberJoinedEvent,
    MessageView,
    Plugin,
    on,
)


class ApiShowcase(Plugin):
    DEFAULTS = {
        "mode": "dry_run",
        "demo_keyword": "抖音",
        "reply_text": "收到，这是接口演示自动回复",
    }

    def on_load(self, ctx):
        self.mode = str(ctx.config.get("mode") or "dry_run").strip().lower()
        self.reply_text = str(ctx.config.get("reply_text") or "").strip()
        self._ui_emit = None
        ctx.log.info("接口演示插件已加载", mode=self.mode,
                     hint="在「插件」页点「界面」打开自绘窗口，或派发 manual.invoke")

    def _emit(self, text):
        sink = getattr(self, "_ui_emit", None)
        if sink is not None:
            try:
                sink(str(text))
            except Exception:
                pass

    @staticmethod
    def _live(config) -> bool:
        return str(config.get("mode") or "dry_run").strip().lower() == "live"

    # ---- 事件：覆盖全部可订阅类型 ----

    @on(EVENT_MESSAGE)
    def on_message(self, ctx, event: MessageView):
        ctx.log.info("事件 message.received", text=event.text, message_type=event.message_type,
                     conversation=event.conversation_id, sender=event.sender_uid)
        reply_text = str(ctx.config.get("reply_text") or "").strip()
        if not self._live(ctx.config) or not reply_text or not event.is_incoming:
            return
        receipt = ctx.im.reply(event, reply_text)
        ctx.log.info("ctx.im.reply 已调用", accepted=receipt.accepted,
                     message_id=receipt.message_id)
    @on(EVENT_GROUP_MESSAGE)
    def on_group_message(self, ctx, event: MessageView):
        ctx.log.info("事件 group.message.received", group=event.group_name,
                     sender=event.sender_uid, text=event.text)

    @on(EVENT_NOTIFICATION)
    def on_notification(self, ctx, event: MessageView):
        ctx.log.info("事件 notification.received", title=event.notification_title,
                     source=event.source_category)

    @on(EVENT_UNCLASSIFIED)
    def on_unclassified(self, ctx, event: MessageView):
        ctx.log.info("事件 message.unclassified", text=event.text,
                     message_type=event.message_type)

    @on(EVENT_GROUP_MEMBER_JOINED)
    def on_member_joined(self, ctx, event: GroupMemberJoinedEvent):
        ctx.log.info("事件 group.member.joined", group=event.group_id,
                     member=event.member_uid, event_id=event.event_id)

    @on(EVENT_COMMENT_MENTIONED)
    def on_comment_mentioned(self, ctx, event: CommentMentionedEvent):
        ctx.log.info("事件 comment.mentioned", video=event.video_id,
                     comment=event.comment_id, actor=event.actor_uid)

    @on(EVENT_COMMENT)
    def on_comment(self, ctx, event):
        data = event if isinstance(event, dict) else {}
        ctx.log.info("事件 comment.received", video=data.get("videoId"),
                     comment=data.get("commentId"), text=data.get("text"))

    @on(EVENT_FOLLOW)
    def on_follow(self, ctx, event):
        data = event if isinstance(event, dict) else {}
        ctx.log.info("事件 follow.received", user=data.get("userId") or data.get("uid"))

    @on(EVENT_MANUAL)
    def on_manual(self, ctx, event):
        data = event if isinstance(event, dict) else {}
        action = str(data.get("action") or "self_check")
        if action != "self_check":
            ctx.log.warn("未知的演示动作", action=action)
            return
        ctx.log.info("接口自检开始", mode=self.mode)
        self.self_check(ctx)
        ctx.log.info("接口自检结束", mode=self.mode)

    # ---- 自检：只读接口 ----

    def self_check(self, ctx, config=None):
        # 账号上下文共享配置。自检全程使用启动时的参数，避免读到下次操作的模式和目标。
        config = ctx.config.all() if config is None else config
        user = str(config.get("demo_user") or "").strip()
        video = str(config.get("demo_video") or "").strip()
        comment = str(config.get("demo_comment") or "").strip()
        keyword = str(config.get("demo_keyword") or "抖音").strip()
        link = str(config.get("demo_link") or "").strip()

        self._demo(ctx, "ctx.account.profile",
                   lambda: ctx.account.profile(user or ctx.account_id,
                                               with_works=True, count=3))
        self._demo(ctx, "ctx.account.works",
                   lambda: ctx.account.works(user or ctx.account_id, count=3))
        if user:
            self._demo(ctx, "ctx.account.is_follower",
                       lambda: ctx.account.is_follower(user))
            self._demo(ctx, "ctx.account.relation",
                       lambda: ctx.account.relation(user))

        self._demo(ctx, "ctx.search.videos",
                   lambda: ctx.search.videos(keyword, count=3))
        self._demo(ctx, "ctx.search.users",
                   lambda: ctx.search.users(keyword, count=3))
        self._demo(ctx, "ctx.hot.realtime", ctx.hot.realtime)
        self._demo(ctx, "ctx.hot.rising", ctx.hot.rising)
        self._demo(ctx, "ctx.feed.recommend",
                   lambda: ctx.feed.recommend(count=3))
        if link:
            self._demo(ctx, "ctx.video.resolve", lambda: ctx.video.resolve(link))

        if video:
            self._demo(ctx, "ctx.interaction.comments",
                       lambda: ctx.interaction.comments(video, count=3))
            if comment:
                self._demo(ctx, "ctx.interaction.replies",
                           lambda: ctx.interaction.replies(video, comment, count=3))

        self._demo(ctx, "ctx.emoji.list", lambda: ctx.emoji.list("all"))
        self._demo(ctx, "ctx.emoji.search", lambda: ctx.emoji.search("比心"))
        self._demo(ctx, "ctx.emoji.detail", lambda: ctx.emoji.detail("比心"))
        self._demo(ctx, "ctx.emoji.random", lambda: ctx.emoji.random("emoji"))

        # KV：写入、读取、自增、删除
        ctx.kv.set("showcase:last", str(ctx.now))
        ctx.log.info("ctx.kv.set/get/incr 演示",
                     last=ctx.kv.get("showcase:last"),
                     counter=ctx.kv.incr("showcase:count"),
                     int_value=ctx.kv.get_int("showcase:count", 0))
        ctx.kv.delete("showcase:last")

        self._write_demos(ctx, config, user=user, video=video, comment=comment)

    # ---- 自检：写接口（默认 dry-run） ----

    def _write_demos(self, ctx, config, *, user, video, comment):
        account = str(config.get("demo_account") or "").strip()
        conversation = str(config.get("demo_conversation") or "").strip()
        image = str(config.get("demo_image_base64") or "").strip()
        sticker = str(config.get("demo_sticker_url") or "").strip()
        publish_file = str(config.get("publish_file") or "").strip()
        delete_id = str(config.get("delete_item_id") or "").strip()
        title = str(config.get("publish_title") or "接口演示").strip()

        cases = []
        if account and conversation:
            cases += [
                ("ctx.im.send_text",
                 lambda: ctx.im.send_text(account, conversation, "接口演示")),
                ("ctx.im.send_emoji",
                 lambda: ctx.im.send_emoji(account, conversation, "比心")),
            ]
            if image:
                cases.append(("ctx.im.send_image",
                              lambda: ctx.im.send_image(account, conversation, image)))
        if sticker and account:
            cases.append(("ctx.im.favorite_emoji",
                          lambda: ctx.im.favorite_emoji(account, sticker)))
        if video:
            cases.append(("ctx.interaction.like",
                          lambda: ctx.interaction.like(video, liked=True)))
            cases.append(("ctx.interaction.collect",
                          lambda: ctx.interaction.collect(video, collected=True)))
            if comment:
                cases.append(("ctx.interaction.reply",
                              lambda: ctx.interaction.reply(video, comment, "接口演示")))
        if user:
            cases.append(("ctx.interaction.follow",
                          lambda: ctx.interaction.follow(user, followed=True)))
        if publish_file:
            cases.append(("ctx.publish.video",
                          lambda: ctx.publish.video(publish_file, title=title,
                                                    visibility="private")))
        if delete_id:
            cases.append(("ctx.publish.delete",
                          lambda: ctx.publish.delete(delete_id)))

        if not self._live(config):
            for name, _ in cases:
                ctx.log.info("dry-run：写操作未执行（mode=live 后生效）", api=name)
                self._emit("dry-run：未执行 " + name)
            if not cases:
                ctx.log.info("dry-run：未配置写操作目标，仅执行只读接口")
                self._emit("dry-run：未配置写操作目标")
            return
        for name, call in cases:
            self._demo(ctx, name, call)

    @staticmethod
    def _brief(value):
        if isinstance(value, dict):
            return "dict(keys=%s)" % ",".join(list(value)[:8])
        if isinstance(value, (list, tuple)):
            return "list(len=%d)" % len(value)
        text = str(value)
        return text[:160]

    def _record(self, ctx, name, value):
        ctx.log.info("接口演示结果", api=name, result=self._brief(value))
        self._emit("✔ %s：%s" % (name, self._brief(value)))
        return value

    @staticmethod
    def _items(result):
        rows = result.get("items") if isinstance(result, dict) else None
        return [row for row in rows if isinstance(row, dict)] if isinstance(rows, list) else []

    def _auto_demo(self, ctx, window, apply_values, config=None):
        """自动读取当前账号资料/作品/评论，回填参数并跑一遍只读接口。

        优先使用当前账号自己的作品与评论；账号没有作品时，用关键词搜索结果兜底。
        """
        config = ctx.config.all() if config is None else config
        account = str(ctx.account_id or window.account_id or "")
        if not account:
            raise RuntimeError("当前没有登录账号，请先扫码登录")
        self._record(ctx, "ctx.account.profile",
                     ctx.account.profile(account, with_works=True, count=3))
        works = self._record(ctx, "ctx.account.works",
                             ctx.account.works(account, count=5))
        works_items = self._items(works)
        first = next((item for item in works_items if item.get("videoId")), None)
        video_id = str((first or {}).get("videoId") or "")
        link = str((first or {}).get("link") or "")
        keyword = str(config.get("demo_keyword") or self.DEFAULTS["demo_keyword"])
        videos = self._record(ctx, "ctx.search.videos",
                              ctx.search.videos(keyword, count=3))
        users = self._record(ctx, "ctx.search.users",
                             ctx.search.users(keyword, count=3))
        if not video_id:
            first_video = next((item for item in self._items(videos) if item.get("videoId")), None)
            video_id = str((first_video or {}).get("videoId") or "")
            link = str((first_video or {}).get("link") or "")
        first_user = next((item for item in self._items(users) if item.get("uid")), None)
        user = str((first_user or {}).get("uid") or "")
        comment_id = ""
        if video_id:
            comments = self._record(ctx, "ctx.interaction.comments",
                                    ctx.interaction.comments(video_id, count=5))
            first_comment = next((row for row in self._items(comments) if row.get("commentId")), None)
            comment_id = str((first_comment or {}).get("commentId") or "")
            author = (first_comment or {}).get("author") or {}
            if isinstance(author, dict) and author.get("uid"):
                user = str(author["uid"])
            if comment_id:
                self._record(ctx, "ctx.interaction.replies",
                             ctx.interaction.replies(video_id, comment_id, count=3))
        user = user or account
        self._record(ctx, "ctx.account.is_follower", ctx.account.is_follower(user))
        self._record(ctx, "ctx.account.relation", ctx.account.relation(user))
        self._record(ctx, "ctx.hot.realtime", ctx.hot.realtime())
        self._record(ctx, "ctx.hot.rising", ctx.hot.rising())
        self._record(ctx, "ctx.feed.recommend", ctx.feed.recommend(count=3))
        if link:
            self._record(ctx, "ctx.video.resolve", ctx.video.resolve(link))
        self._record(ctx, "ctx.emoji.list", ctx.emoji.list("all"))
        self._record(ctx, "ctx.emoji.search", ctx.emoji.search("比心"))
        self._record(ctx, "ctx.emoji.detail", ctx.emoji.detail("比心"))
        self._record(ctx, "ctx.emoji.random", ctx.emoji.random("emoji"))
        ctx.kv.set("showcase:auto", str(ctx.now))
        self._record(ctx, "ctx.kv", {"value": ctx.kv.get("showcase:auto"),
                                     "counter": ctx.kv.incr("showcase:count")})
        ctx.kv.delete("showcase:auto")

        values = {
            "mode": str(config.get("mode") or "dry_run"),
            "demo_keyword": keyword,
            "demo_user": user,
            "demo_video": video_id,
            "demo_comment": comment_id,
            "demo_link": link,
            "demo_account": account,
            "reply_text": str(config.get("reply_text") or self.DEFAULTS["reply_text"]),
        }
        window.ui_call(lambda: apply_values(values))
        return {"account": account, "video": video_id, "comment": comment_id,
                "works": len(works_items)}

    def _demo(self, ctx, name, call):
        try:
            value = call()
        except Exception as error:
            ctx.log.warn("接口演示失败", api=name, error=str(error))
            self._emit("✘ %s：%s" % (name, error))
            return None
        ctx.log.info("接口演示结果", api=name, result=self._brief(value))
        self._emit("✔ %s：%s" % (name, self._brief(value)))
        return value

    # ---- 插件自绘窗口 ----

    def build_ui(self, ctx, window):
        """由插件自己布局窗口，框架只提供 Toplevel 与线程/配置桥。"""
        import threading

        import customtkinter as ctk

        root = window.root
        config = dict(self.DEFAULTS)
        config.update({key: value for key, value in dict(window.config).items()
                       if value not in (None, "")})
        accounts = {f"{row['nickname'] or '未命名'}（{row['accountId']}）": row["accountId"]
                    for row in ctx.accounts.list()}
        uid = str(config.get("demo_account") or window.account_id or ctx.account_id or "").strip()
        uid = uid or next(iter(accounts.values()), "")
        initial = next((name for name, value in accounts.items() if value == uid), None)
        if initial is None:
            initial = f"未登录（{uid}）" if uid else "暂无已登录账号"
            accounts[initial] = uid
        config.setdefault("demo_user", uid)
        label_font = ("Microsoft YaHei UI", 11)
        entries = {}

        head = ctk.CTkFrame(root, fg_color="transparent")
        head.pack(fill="x", padx=18, pady=(16, 4))
        ctk.CTkLabel(head, text="接口总览演示", anchor="w",
                     font=("Microsoft YaHei UI", 18, "bold")).pack(anchor="w")
        ctk.CTkLabel(
            head, anchor="w", font=("Microsoft YaHei UI", 11), text_color="#666666",
            text="选择操作账号后，点「一键演示」读取该账号的资料、作品和评论并填入参数（只读）。"
        ).pack(anchor="w", pady=(2, 0))

        form = ctk.CTkFrame(root, corner_radius=10)
        form.pack(fill="x", padx=18, pady=8)
        form.grid_columnconfigure(1, weight=1)
        form.grid_columnconfigure(3, weight=1)

        ctk.CTkLabel(form, text="模式", anchor="w", font=label_font).grid(
            row=0, column=0, sticky="w", padx=(10, 4), pady=4)
        mode = ctk.CTkOptionMenu(form, values=["dry_run", "live"], width=120)
        mode.set(str(config.get("mode") or "dry_run"))
        mode.grid(row=0, column=1, sticky="w", pady=4)

        def field(row, column, key, label, browse=False):
            ctk.CTkLabel(form, text=label, anchor="w", font=label_font).grid(
                row=row, column=column, sticky="w", padx=(10, 4), pady=4)
            holder = ctk.CTkFrame(form, fg_color="transparent")
            holder.grid(row=row, column=column + 1, sticky="ew", padx=(0, 10), pady=4)
            entry = ctk.CTkEntry(holder, height=30)
            entry.pack(side="left", fill="x", expand=True)
            if config.get(key) is not None:
                entry.insert(0, str(config.get(key)))
            if browse:
                ctk.CTkButton(holder, text="选择", width=54, height=30,
                              command=lambda e=entry: self._pick_file(e)).pack(side="left", padx=(6, 0))
            entries[key] = entry

        field(0, 2, "demo_keyword", "关键词")
        field(1, 0, "demo_user", "用户 UID")
        field(1, 2, "demo_video", "作品 ID")
        field(2, 0, "demo_comment", "评论 ID")
        field(2, 2, "demo_link", "分享链接")
        field(3, 2, "demo_conversation", "会话 ID")
        field(4, 0, "reply_text", "自动回复文本")
        field(4, 2, "publish_file", "视频文件", browse=True)
        field(5, 0, "publish_title", "发布标题")
        field(5, 2, "delete_item_id", "删除作品 ID")

        selection = ctk.StringVar(master=root, value=initial)

        def change_account(*_):
            nonlocal uid
            new_uid = accounts[selection.get()]
            if new_uid == uid:
                return
            if entries["demo_user"].get().strip() == uid:
                entries["demo_user"].delete(0, "end")
                entries["demo_user"].insert(0, new_uid)
            uid = new_uid
            entries["demo_conversation"].delete(0, "end")
            entries["delete_item_id"].delete(0, "end")

        ctk.CTkLabel(form, text="操作账号", anchor="w", font=label_font).grid(
            row=3, column=0, sticky="w", padx=(10, 4), pady=4)
        account_menu = ctk.CTkOptionMenu(form, values=list(accounts), variable=selection,
                                         dynamic_resizing=False, height=30, font=label_font)
        selection.trace_add("write", change_account)
        account_menu.grid(row=3, column=1, sticky="ew", padx=(0, 10), pady=4)

        actions = ctk.CTkFrame(root, fg_color="transparent")
        actions.pack(fill="x", padx=18, pady=(2, 6))
        status = ctk.CTkLabel(root, text="就绪", anchor="w", font=label_font,
                              text_color="#666666")
        status.pack(fill="x", padx=20)
        box = ctk.CTkTextbox(root, height=210, wrap="word")
        box.pack(fill="both", expand=True, padx=18, pady=(4, 16))
        box.configure(state="disabled")

        def append(text):
            box.configure(state="normal")
            box.insert("end", str(text) + "\n")
            box.see("end")
            box.configure(state="disabled")

        def collect():
            values = {key: entry.get().strip() for key, entry in entries.items()}
            values["mode"] = mode.get()
            values["demo_account"] = uid
            return values

        def save():
            try:
                values = window.save_config(collect())
            except Exception as error:
                append("保存配置失败：%s" % error)
                return None
            status.configure(text="配置已保存")
            append("配置已保存")
            return values

        def run(label, values, function):
            account_id = values["demo_account"]
            try:
                selected = ctx.accounts.use(account_id)
            except RuntimeError as error:
                if str(error) != "PLUGIN_ACCOUNT_NOT_LOGGED_IN":
                    raise
                status.configure(text="操作账号未登录")
                append("账号 %s 未登录，请重新登录或选择其他账号。" % account_id)
                return
            label = f"{label}（UID {account_id}）"
            status.configure(text=label + "…")
            append(label + "…")

            def work():
                try:
                    result = function(selected)
                except Exception as error:
                    window.ui_call(lambda message=str(error): (
                        append("%s 失败：%s" % (label, message)), status.configure(text="失败")))
                    return
                window.ui_call(lambda: (append("%s：%s" % (label, self._brief(result))),
                                        status.configure(text="完成")))

            threading.Thread(target=work, daemon=True).start()

        self._ui_emit = lambda text: window.ui_call(lambda: append(text))

        def apply_auto(values):
            if values["demo_account"] != uid:
                return
            for key, value in values.items():
                entry = entries.get(key)
                if entry is not None:
                    entry.delete(0, "end")
                    entry.insert(0, str(value))
            save()
            append("已自动填入账号/作品/评论参数，可继续点「运行接口自检」")

        def auto_demo():
            values = save()
            if values:
                run("一键演示", values, lambda selected: self._auto_demo(
                    selected, window, apply_auto, values))

        def run_self_check():
            values = save()
            if values:
                run("接口自检", values, lambda selected: self.self_check(selected, values))

        def send_test():
            values = save()
            if not values:
                return
            if values["mode"] != "live":
                append("dry-run：未发送（mode=live 后生效）")
                return
            if not values["demo_account"] or not values["demo_conversation"]:
                append("请选择操作账号并填写会话 ID")
                return
            run("发送测试消息", values, lambda selected: selected.im.send_text(
                values["demo_conversation"], "接口演示"))

        def publish_private():
            values = save()
            if not values:
                return
            if values["mode"] != "live":
                append("dry-run：未发布（mode=live 后生效）")
                return
            if not values["publish_file"]:
                append("请选择视频文件")
                return
            run("发布私密作品", values, lambda selected: selected.publish.video(
                values["publish_file"], title=values["publish_title"] or "接口演示",
                visibility="private"))

        def delete_item():
            values = save()
            if not values:
                return
            if values["mode"] != "live":
                append("dry-run：未删除（mode=live 后生效）")
                return
            if not values["delete_item_id"]:
                append("请填写删除作品 ID")
                return
            run("删除作品", values, lambda selected: selected.publish.delete(values["delete_item_id"]))

        for text, command, width in (
                ("一键演示（自动找参数）", auto_demo, 150),
                ("保存配置", save, 88),
                ("运行接口自检", run_self_check, 100),
                ("发送测试消息", send_test, 100),
                ("发布私密作品", publish_private, 100),
                ("删除作品", delete_item, 88)):
            ctk.CTkButton(actions, text=text, width=width, height=32,
                          command=command).pack(side="left", padx=(0, 8))

    @staticmethod
    def _pick_file(entry):
        from tkinter import filedialog
        path = filedialog.askopenfilename(
            title="选择要发布的视频",
            filetypes=[("视频", "*.mp4 *.mov *.mkv"), ("所有文件", "*.*")])
        if path:
            entry.delete(0, "end")
            entry.insert(0, path)
