import json
import re

from PyQt6.QtCore import QTimer

from codex_rpc import Codex
from presentation import DEVELOPER_GUIDE, persona_context


APPROVAL_TOOL = {
    "type": "function",
    "name": "ivy_confirm_action",
    "description": "Показать действие пользователю и дождаться ответа «Да» или «Нет».",
    "inputSchema": {
        "type": "object",
        "properties": {"action": {"type": "string", "description": "Точная команда или пути и описание изменений"}},
        "required": ["action"],
        "additionalProperties": False,
    },
}

WORK_ITEMS = {"commandExecution", "fileChange", "mcpToolCall", "dynamicToolCall", "webSearch"}
TRANSPORT_ERRORS = {"responseStreamDisconnected", "responseStreamConnectionFailed"}
TRANSPORT_MESSAGE = re.compile(
    r"stream (?:disconnected|connection failed)|connection (?:reset|refused|aborted)|"
    r"network is unreachable|no route to host|failed to (?:connect|resolve)|"
    r"(?:dns|network) error", re.IGNORECASE,
)


def transport_error(error):
    if isinstance(error, dict):
        detail = error.get("codexErrorInfo")
        kind = next(iter(detail), None) if isinstance(detail, dict) else detail
        if isinstance(kind, str) and kind in TRANSPORT_ERRORS:
            fields = detail.get(kind) if isinstance(detail, dict) else None
            status = fields.get("httpStatusCode") if isinstance(fields, dict) else None
            return status is None or status >= 500
        return bool(TRANSPORT_MESSAGE.search(error.get("message") or ""))
    return bool(TRANSPORT_MESSAGE.search(str(error)))


class Engine:
    def setup_engine(self):
        self.loaded = set()
        self.pending = {}
        self.file_changes = {}
        self.streams = {}
        self.answer = None
        self.turn_callback = None
        self.turn_id = None
        self.stop_requested = False
        self.interrupt_sent = False
        self.active = None
        self.ready = False
        self.reconnecting = False
        self.connection_error = False
        self.reconnect_timer = QTimer(self)
        self.reconnect_timer.setSingleShot(True)
        self.reconnect_timer.setInterval(2000)
        self.reconnect_timer.timeout.connect(self.connect_engine)
        self.health_timer = QTimer(self, interval=10000)
        self.health_timer.timeout.connect(self.check_health)
        self.health_token = None
        self.probing = False
        self.offline_checks = 0
        self.waiting_for_network = False
        self.rpc = Codex(self.root)
        self.rpc.health_checked.connect(self.health_checked)
        self.rpc.event.connect(self.on_event)
        self.rpc.failed.connect(self.on_failure)
        self.rpc.start_failed.connect(self.on_connection_error)
        self.connect_engine()
        self.health_timer.start()
        self.check_health()

    def connect_engine(self):
        if self.waiting_for_network:
            self.check_health()
            return
        self.connection_error = False
        if self.rpc.start():
            self.rpc.request(
                "initialize",
                {"clientInfo": {"name": "ivy_ui", "title": "Айви", "version": "1.0.0"},
                 "capabilities": {"experimentalApi": True, "requestAttestation": False,
                                  "requiredHumanApproval": True}},
                self.initialized,
            )

    def check_health(self):
        if self.probing:
            return
        self.probing = True
        self.rpc.check_health(self.health_token)

    def health_checked(self, token, exit_code, online):
        self.probing = False
        if not self.health_timer.isActive():
            return
        if exit_code is None:
            self.show_network_status(online)
        if token is not self.health_token:
            return
        if exit_code is not None:
            self.on_failure("Codex завершился с кодом {code}.", code=exit_code)
        elif self.waiting_for_network:
            if online:
                self.waiting_for_network = False
                self.connect_engine()
        elif self.active:
            self.offline_checks = 0 if online else self.offline_checks + 1
            if self.offline_checks >= 2:
                self.on_failure("Соединение с интернетом потеряно.", offline=True)

    def restart_engine(self):
        self.on_failure("Движок Codex перезапущен вручную.", manual=True)
        self.reconnect_timer.stop()
        self.connect_engine()

    def update_engine_status_tooltip(self):
        key, values = self.engine_status_hint
        text = self.tr(key)
        self.status.setToolTip(text.format(**values) if values else text)

    def set_engine_status_tooltip(self, key="", **values):
        self.engine_status_hint = (key, values)
        self.update_engine_status_tooltip()

    def on_connection_error(self, message):
        self.rpc.stop()
        self.reconnecting = False
        self.connection_error = True
        self.set_engine_status_tooltip(message)
        self.update_status()

    def initialized(self, error, result):
        if error:
            if transport_error(error):
                self.on_failure(str(error))
            else:
                self.on_connection_error(str(error))
            return
        if self.rpc.notify("initialized"):
            self.ready = True
            self.reconnecting = False
            self.set_engine_status_tooltip()
            self.update_status()
            self.fetch_models()
            self.fetch_limits()

    def fetch_limits(self):
        if not self.ready:
            return

        def received(error, result):
            self.limits_error = str(error) if error else None
            self.show_limits(self.limit_snapshot if error else result.get("rateLimits") or {})

        self.rpc.request("account/rateLimits/read", None, received)

    def fetch_models(self, cursor=None):
        def received(error, result):
            if error:
                self.set_engine_status_tooltip(str(error))
                return
            for model in result["data"]:
                value = model["model"]
                self.models.add_option(model["displayName"], value)
            if result.get("nextCursor"):
                self.fetch_models(result["nextCursor"])
        self.rpc.request("model/list", {"cursor": cursor}, received)

    def on_failure(self, reason, *, offline=False, manual=False, **values):
        message = self.tr(reason).format(**values) if values else self.tr(reason)
        self.health_token = object()
        self.waiting_for_network = offline
        self.rpc.stop()
        old_chat = self.active
        partial = self.response_text()
        self.ready = False
        self.reconnecting = not manual
        self.active = None
        self.loaded.clear()
        self.pending.clear()
        self.file_changes.clear()
        self.streams.clear()
        self.answer = None
        self.turn_id = None
        self.stop_requested = False
        self.interrupt_sent = False
        self.set_engine_status_tooltip(reason, **values)
        if not offline:
            self.reconnect_timer.start()
        if old_chat:
            if partial.strip():
                self.add_message(old_chat, "assistant", partial)
            self.add_message(old_chat, "system", message)
        self.update_status()
        self.render()
        if self.turn_callback:
            callback, self.turn_callback = self.turn_callback, None
            callback("", message)

    def start_turn(self, chat, content, on_complete=None):
        model = self.models.value
        cwd = str(self.workdir)
        auto = self.mode.value
        policy = "never" if auto else "on-request"
        turn_style = persona_context(self.persona, self.language)
        content = [*content, {
            "type": "text",
            "text": turn_style,
            "text_elements": [],
        }]
        self.active = chat["id"]
        self.turn_callback = on_complete
        self.health_token = object()
        self.offline_checks = 0
        self.activity_stage = "Готовлю..."
        self.update_status()

        def turn_started(error, result):
            if self.active != chat["id"]:
                return
            if error:
                self.finish_or_reconnect(error)
            else:
                self.turn_id = result["turn"]["id"]
                self.send_interrupt()

        def send_turn():
            self.rpc.request(
                "turn/start",
                {"threadId": chat["thread_id"], "input": content, "model": model, "cwd": cwd,
                 "approvalPolicy": policy, "approvalsReviewer": "user",
                 "sandboxPolicy": {"type": "dangerFullAccess"}},
                turn_started,
            )

        def thread_ready(error, result):
            if error:
                self.finish_or_reconnect(error)
                return
            thread = result["thread"]
            self.loaded.add(thread["id"])
            chat["thread_id"] = thread["id"]
            self.save(chat)
            if self.stop_requested:
                self.finish_turn(interrupted=True)
            else:
                send_turn()

        thread_id = chat.get("thread_id")
        if thread_id in self.loaded:
            send_turn()
        else:
            params = {
                "model": model, "cwd": cwd, "sandbox": "danger-full-access",
                "approvalPolicy": policy, "approvalsReviewer": "user",
                "developerInstructions": DEVELOPER_GUIDE + "\n\n" + (
                    "В режиме on-request перед каждой командой или операцией записи "
                    "покажи конкретную команду или пути и дождись явного согласия. "
                    "Вызови ivy_confirm_action один раз для каждого действия, если его "
                    "не остановит встроенное одобрение Codex. Если инструмент недоступен, "
                    "опиши действие в чате и заверши ход до получения ответа пользователя. "
                    "Отказ означает, что действие выполнять нельзя. "
                    "В режиме never инструмент подтверждения не вызывай."
                ),
            }
            if thread_id:
                params.update(threadId=thread_id, excludeTurns=True)
            else:
                params["dynamicTools"] = [APPROVAL_TOOL]
            self.rpc.request("thread/resume" if thread_id else "thread/start", params, thread_ready)

    def interrupt_turn(self):
        if not self.active or self.stop_requested:
            return
        self.stop_requested = True
        self.update_status()
        self.send_interrupt()

    def send_interrupt(self):
        if not (self.active and self.turn_id and self.stop_requested) or self.interrupt_sent:
            return
        chat = self.chats[self.active]
        turn_id = self.turn_id
        self.interrupt_sent = True

        def interrupted(error, _):
            if not error or self.turn_id != turn_id:
                return
            self.stop_requested = False
            self.interrupt_sent = False
            self.update_status()
            self.activity_stage = "Не удалось остановить ход. Можно повторить."
            if self.active == self.current:
                self.activity.show_stage(self.tr(self.activity_stage))

        self.rpc.request("turn/interrupt", {"threadId": chat["thread_id"], "turnId": turn_id}, interrupted)

    def response_text(self):
        if self.streams:
            return next(reversed(self.streams.values()))
        return self.answer[2] if self.answer else ""

    def finish_or_reconnect(self, error, interrupted=False):
        if error and not interrupted and transport_error(error):
            message = error.get("message") if isinstance(error, dict) else str(error)
            self.on_failure(message or "Поток Codex отключён.")
        else:
            message = error.get("message") if isinstance(error, dict) else error
            self.finish_turn(message, interrupted)

    def finish_turn(self, error=None, interrupted=False):
        identifier = self.active
        self.active = None
        self.health_token = None
        result = self.answer[2] if self.answer and not (error or interrupted) else ""
        if identifier and self.answer and (self.answer[0] == "final_answer" or not interrupted):
            _, item_id, text = self.answer
            self.add_message(identifier, "assistant", text, item_id)
        elif identifier and interrupted:
            self.add_message(identifier, "system", self.tr("Запрос остановлен."))
        self.streams.clear()
        self.answer = None
        self.turn_id = None
        self.stop_requested = False
        self.interrupt_sent = False
        self.pending.clear()
        self.file_changes.clear()
        if error and identifier:
            self.add_message(identifier, "system", error)
        self.update_status()
        self.render()
        if self.turn_callback:
            callback, self.turn_callback = self.turn_callback, None
            callback(result, error or (self.tr("Запрос остановлен.") if interrupted else None))

    def on_event(self, message):
        method = message["method"]
        params = message.get("params", {})
        if "id" in message:
            self.on_request(message["id"], method, params)
            return
        if method == "account/rateLimits/updated":
            snapshot = params.get("rateLimits") or {}
            if snapshot.get("limitId") in (None, "codex"):
                self.show_limits(snapshot)
            return
        if method == "serverRequest/resolved":
            if self.pending.pop(params["requestId"], None):
                self.update_status()
                self.render()
            return
        if not self.active or self.chats[self.active].get("thread_id") != params.get("threadId"):
            return
        if method == "turn/started":
            self.turn_id = params["turn"]["id"]
            self.send_interrupt()
            return
        event_turn = params.get("turnId") or params.get("turn", {}).get("id")
        if self.turn_id and event_turn and self.turn_id != event_turn:
            return
        if method == "error" and params.get("willRetry") is False:
            error = params.get("error")
            if error and transport_error(error):
                self.on_failure(error.get("message") or "Поток Codex отключён.")
        elif method == "item/agentMessage/delta":
            item_id = params["itemId"]
            self.streams[item_id] = self.streams.get(item_id, "") + params["delta"]
            if self.active == self.current and not self.stream_refresh.isActive():
                self.stream_refresh.start(110)
        elif method in ("item/started", "item/completed"):
            item = params["item"]
            if item["type"] in WORK_ITEMS:
                self.mark_working()
            if item["type"] == "fileChange":
                self.file_changes[item["id"]] = [change["path"] for change in item["changes"]]
            if method == "item/completed" and item["type"] == "agentMessage":
                self.streams.pop(item["id"], None)
                phase, text = item.get("phase"), item.get("text", "")
                if text.strip() and (
                    phase == "final_answer" or not self.answer or self.answer[0] != "final_answer"
                ):
                    self.answer = (phase, item["id"], text)
                if self.active == self.current and not self.stream_refresh.isActive():
                    self.stream_refresh.start(110)
        elif method == "turn/completed":
            turn = params["turn"]
            error = turn.get("error")
            self.finish_or_reconnect(error, turn.get("status") == "interrupted")
            self.fetch_limits()

    def mark_working(self):
        if self.activity_stage != "Работаю...":
            self.activity_stage = "Работаю..."
            if self.active == self.current:
                self.activity.show_stage(self.tr(self.activity_stage))

    def on_request(self, identifier, method, params):
        headings = {
            "item/commandExecution/requestApproval": "Выполнить команду?",
            "item/fileChange/requestApproval": "Изменить файлы?",
            "item/permissions/requestApproval": "Предоставить разрешения на этот ход?",
        }
        is_current = self.active and self.chats[self.active]["thread_id"] == params.get("threadId")
        if method == "item/tool/call" and params.get("tool") == APPROVAL_TOOL["name"]:
            arguments = params.get("arguments")
            action = arguments.get("action") if isinstance(arguments, dict) else None
            if isinstance(action, str) and action.strip() and is_current:
                self.mark_working()
                self.pending[identifier] = (self.active, method, params, "Разрешить действие?", action)
                self.update_status()
                self.render()
                return
            self.rpc.reply(identifier, {"success": False, "contentItems": [
                {"type": "inputText", "text": "Действие не указано. Разрешение не выдано."}
            ]})
            return
        if method not in headings or not is_current:
            self.rpc.reply(identifier, error={"code": -32601, "message": "Unsupported client request"})
            return
        details = [params.get("reason"), params.get("command"), params.get("cwd"),
                   params.get("grantRoot")]
        details.extend(self.file_changes.get(params.get("itemId"), []))
        for field in ("permissions", "networkApprovalContext"):
            if params.get(field):
                details.append(json.dumps(params[field], ensure_ascii=False, indent=2))
        description = "\n".join(dict.fromkeys(detail for detail in details if detail))
        self.mark_working()
        self.pending[identifier] = (self.active, method, params, headings[method], description)
        self.update_status()
        self.render()

    def approve(self, identifier, accept):
        request = self.pending.pop(identifier, None)
        if request is None:
            return
        chat, method, params, heading, description = request
        if method == "item/permissions/requestApproval":
            grant = {key: value for key, value in params["permissions"].items() if value is not None}
            result = {"permissions": grant if accept else {}, "scope": "turn"}
        elif method == "item/tool/call":
            result = {"success": True, "contentItems": [
                {"type": "inputText", "text": "Действие одобрено." if accept else "Действие отклонено."}
            ]}
        else:
            result = {"decision": "accept" if accept else "decline"}
        if self.rpc.reply(identifier, result) and chat:
            verdict = self.tr("Одобрено" if accept else "Отклонено")
            self.add_message(chat, "system", f"{verdict}. {self.tr(heading)}",
                             approval={"heading": heading, "detail": description,
                                       "command": params.get("command"), "cwd": params.get("cwd"),
                                       "paths": self.file_changes.get(params.get("itemId"), []),
                                       "accepted": accept})
        self.update_status()
        self.render()
