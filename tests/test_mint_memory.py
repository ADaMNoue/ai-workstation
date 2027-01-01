"""Проверка Mint-моста: enable_memory.py и экспорт MINT-LATEST/MINT-HISTORY."""

import base64
import importlib.util
import json
import os
import pathlib
import shutil
import socket
import subprocess
import sys
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


WORK = pathlib.Path(__file__).resolve().parent.parent
ROOT = WORK / ".test-mint-memory"
PASSWORD = "mint-test-password"


def check(condition, message):
    if not condition:
        raise AssertionError(message)
    print("  OK  " + message)


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


class FakeOpenCode(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _auth(self):
        return self.headers.get("Authorization") == "Basic " + base64.b64encode(f"opencode:{PASSWORD}".encode()).decode()

    def _json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self._auth():
            return self._json(401, {"error": "unauthorized"})
        path = urllib.parse.urlsplit(self.path).path
        if path == "/api/session":
            return self._json(200, {"data": [{"id": "ses_mint", "title": "Mint тест", "time": {"created": 100, "updated": 200}}]})
        if path == "/api/session/ses_mint/message":
            return self._json(200, {"data": [
                {"id": "msg_u", "type": "user", "time": {"created": 100}, "text": "Привет из Mint"},
                {"id": "msg_a", "type": "assistant", "time": {"created": 200}, "content": [
                    {"type": "reasoning", "text": "Скрыто"},
                    {"type": "text", "text": "Ответ Mint"},
                ]},
            ]})
        return self._json(404, {"error": "not found"})


def main():
    if ROOT.exists():
        shutil.rmtree(ROOT)
    home = ROOT / "home"
    (home / ".config" / "opencode").mkdir(parents=True)
    (home / ".local" / "state" / "opencode").mkdir(parents=True)
    env = os.environ.copy()
    env["HOME"] = str(home)
    env["USERPROFILE"] = str(home)
    env["AIWM_MEMORY_LOCAL_DIR"] = str(home / "AI Memory")
    env["AIWM_MEMORY_PREFIX"] = "MINT"
    env["AIWM_MEMORY_SOURCE"] = "на Linux Mint"
    config_path = home / ".config" / "opencode" / "opencode.json"
    config_path.write_text(json.dumps({
        "$schema": "https://opencode.ai/config.json",
        "model": "deepseek/deepseek-flash",
        "theme": "keep",
        "instructions": ["custom.md"],
    }), encoding="utf-8")
    result = subprocess.run([sys.executable, str(WORK / "tools" / "enable_memory.py")], env=env, capture_output=True, text=True)
    check(result.returncode == 0, "enable_memory.py завершился успешно")
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    instructions = cfg.get("instructions") or []
    check("custom.md" in instructions, "enable_memory.py сохранил существующие instructions")
    check("~/AI Memory/MINT-LATEST.md" in instructions, "enable_memory.py добавил MINT-LATEST")
    check("~/AI Memory/MEMORY.md" in instructions, "enable_memory.py добавил MEMORY.md")
    check("~/AI Memory/WORKLOG.md" in instructions, "enable_memory.py добавил WORKLOG.md (журнал и уроки AIW)")
    check("~/AI Memory/INDEX.md" in instructions, "enable_memory.py добавил INDEX.md (каталог блоков)")
    check("~/AI Memory/TEAM.md" in instructions, "enable_memory.py добавил TEAM.md (структуры работы агентов)")
    check(cfg.get("model") == "deepseek/deepseek-flash" and cfg.get("theme") == "keep", "enable_memory.py не изменил model/theme")
    subprocess.run([sys.executable, str(WORK / "tools" / "enable_memory.py")], env=env, capture_output=True, text=True, check=True)
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    check(len([x for x in cfg["instructions"] if x == "~/AI Memory/MEMORY.md"]) == 1, "enable_memory.py идемпотентен")
    config_path.write_text("{broken", encoding="utf-8")
    result = subprocess.run([sys.executable, str(WORK / "tools" / "enable_memory.py")], env=env, capture_output=True, text=True)
    check(result.returncode != 0 and config_path.read_text(encoding="utf-8") == "{broken", "enable_memory.py не портит некорректный JSON")

    port = free_port()
    service = {"url": f"http://127.0.0.1:{port}", "password": PASSWORD}
    (home / ".local" / "state" / "opencode" / "service.json").write_text(json.dumps(service), encoding="utf-8")
    server = ThreadingHTTPServer(("127.0.0.1", port), FakeOpenCode)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        os.environ.update({k: env[k] for k in ("HOME", "USERPROFILE", "AIWM_MEMORY_LOCAL_DIR", "AIWM_MEMORY_PREFIX", "AIWM_MEMORY_SOURCE")})
        spec = importlib.util.spec_from_file_location("mint_sync_memory", WORK / "tools" / "sync_memory.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        topics, messages = module.export_local()
        check(topics == 1 and messages == 2, "Mint-экспорт: 1 тема и 2 реплики")
        latest = (home / "AI Memory" / "MINT-LATEST.md").read_text(encoding="utf-8")
        history = (home / "AI Memory" / "MINT-HISTORY.md").read_text(encoding="utf-8")
        check("Привет из Mint" in latest and "Ответ Mint" in latest, "MINT-LATEST содержит переписку")
        check("Привет из Mint" in history and "Ответ Mint" in history, "MINT-HISTORY содержит переписку")
        check("Скрыто" not in latest and "Скрыто" not in history, "рассуждения не выгружены")
        check(not (home / "AI Memory" / "PHONE-LATEST.md").exists(), "Mint не создаёт PHONE-файлы")
        structure = module.write_work_structure()
        structure_text = (home / "AI Memory" / "Mint_work_structure.md").read_text(encoding="utf-8")
        check(structure.name == "Mint_work_structure.md", "Mint пишет свою структуру работы Mint_work_structure.md")
        check("агент: AIWL" in structure_text and "Linux Mint" in structure_text, "структура Mint заполнена (AIWL, Linux Mint)")
        check(module.TEAM_REMOTE_PATH.endswith("/AI Team"), "структура уходит в отдельную облачную папку AI Team")
        guide = module.write_memory_structure()
        guide_text = (home / "AI Memory" / "Mint_memory_structure.md").read_text(encoding="utf-8")
        check(guide.name == "Mint_memory_structure.md", "Mint пишет свой файл о работе с памятью Mint_memory_structure.md")
        check("агент: AIWL" in guide_text and "Linux Mint" in guide_text, "файл работы с памятью Mint заполнен (AIWL, Linux Mint)")
        check(module.memory_learning_enabled() is True, "обучение работе с памятью включено по умолчанию")
        team_cfg = pathlib.Path(module.TEAM_CONFIG_PATH)
        team_cfg.parent.mkdir(parents=True, exist_ok=True)
        team_cfg.write_text(json.dumps({"teamLearning": "on", "memoryLearning": "off", "teamCloudPath": ""}), encoding="utf-8")
        check(module.memory_learning_enabled() is False and module.team_learning_enabled() is True,
              "обучение работе с памятью выключается настройкой memoryLearning, структуры работы не трогает")
        print("\nALL MINT MEMORY TESTS PASSED")
        return 0
    finally:
        server.shutdown()
        server.server_close()
        shutil.rmtree(ROOT, ignore_errors=True)


if __name__ == "__main__":
    try:
        code = main()
    except Exception as exc:
        print("TEST FAILED:", repr(exc))
        code = 1
    raise SystemExit(code)
