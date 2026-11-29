import json
import os
import shutil
import socket
import subprocess
import threading
from pathlib import Path

from PyQt6.QtCore import QObject, pyqtSignal


def codex_executable():
    direct = shutil.which("codex.exe")
    if direct:
        return direct
    npm = Path(os.environ["APPDATA"]) / "npm" / "node_modules" / "@openai" / "codex"
    for candidate in npm.glob("**/vendor/*/bin/codex.exe"):
        return str(candidate)
    raise FileNotFoundError("Не найден локальный codex.exe")


class RpcError(Exception):
    pass


class Codex(QObject):
    received = pyqtSignal(object)
    failed = pyqtSignal(str)
    start_failed = pyqtSignal(str)
    health_checked = pyqtSignal(object, object, bool)

    def __init__(self, root):
        super().__init__()
        self.root = root
        self.callbacks = {}
        self.next_id = 0
        self.process = None
        self.reader = None
        self.stopping = False
        self.received.connect(self.dispatch)

    def start(self):
        self.stopping = False
        try:
            with (self.root / "codex.log").open("ab") as log:
                process = subprocess.Popen(
                    [codex_executable(), "app-server", "--listen", "stdio://"],
                    cwd=self.root,
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log,
                    encoding="utf-8", errors="replace", bufsize=1,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
            self.process = process
            self.reader = threading.Thread(target=self.read, args=(process,), daemon=True)
            self.reader.start()
            return True
        except OSError as error:
            self.start_failed.emit(str(error))
            return False

    def check_health(self, token):
        process = self.process

        def reachable(address):
            try:
                with socket.create_connection(address, timeout=3):
                    return True
            except OSError:
                return False

        def check():
            exit_code = process.poll() if process is not None else None
            online = False
            if exit_code is None:
                # Bound the whole check even if the system DNS resolver stalls.
                connected = threading.Event()

                def probe(address):
                    if reachable(address):
                        connected.set()

                # A separate HTTPS probe handles networks that block external DNS.
                endpoints = (("1.1.1.1", 53), ("openai.com", 443))
                for address in endpoints:
                    threading.Thread(target=probe, args=(address,), daemon=True).start()
                online = connected.wait(timeout=3.2)
                exit_code = process.poll() if process is not None else None
            self.health_checked.emit(token, exit_code, online)

        threading.Thread(target=check, daemon=True).start()

    def read(self, process):
        try:
            with process.stdout:
                for line in process.stdout:
                    if self.stopping or process is not self.process:
                        break
                    try:
                        message = json.loads(line)
                        if isinstance(message, dict):
                            self.received.emit((process, message))
                    except ValueError:
                        with (self.root / "codex.log").open("a", encoding="utf-8") as log:
                            log.write(line)
        finally:
            code = process.poll()
            if not self.stopping and process is self.process:
                self.received.emit((process, {"disconnected": code}))

    def write(self, message):
        try:
            if self.process is None or self.process.poll() is not None:
                raise OSError("Codex отключён")
            self.process.stdin.write(json.dumps(message, ensure_ascii=False) + "\n")
            self.process.stdin.flush()
            return True
        except (OSError, ValueError) as error:
            self.failed.emit(str(error))
            return False

    def request(self, method, params, callback):
        self.next_id += 1
        identifier = self.next_id
        self.callbacks[identifier] = callback
        if not self.write({"id": identifier, "method": method, "params": params}):
            self.callbacks.pop(identifier, None)

    def notify(self, method):
        return self.write({"method": method})

    def reply(self, identifier, result=None, error=None):
        body = {"result": result} if error is None else {"error": error}
        return self.write({"id": identifier, **body})

    event = pyqtSignal(object)

    def dispatch(self, packet):
        process, message = packet
        if process is not self.process or self.stopping:
            return
        if "disconnected" in message:
            self.callbacks.clear()
            code = message["disconnected"]
            detail = "Поток Codex отключён." if code is None else f"Codex завершился с кодом {code}."
            self.failed.emit(f"{detail} Подробности в codex.log.")
            return
        if "method" in message:
            self.event.emit(message)
        else:
            callback = self.callbacks.pop(message.get("id"), None)
            if callback:
                error = message.get("error")
                callback(RpcError(error.get("message", str(error))) if error else None,
                         message.get("result"))

    def stop(self):
        self.stopping = True
        self.callbacks.clear()
        process, self.process = self.process, None
        reader, self.reader = self.reader, None
        if process and process.poll() is None:
            process.terminate()
        if reader:
            reader.join(timeout=0.1)
