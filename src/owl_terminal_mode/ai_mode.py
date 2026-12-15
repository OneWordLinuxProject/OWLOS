"""Interactive AI Mode running directly inside the user's existing GNOME Terminal."""

from __future__ import annotations

import argparse
import getpass
import json
import os
import shlex
import subprocess
import sys
from typing import Any

from owl_common.ipc import get_runtime_dir, get_socket_path, rpc_call
from owl_terminal_mode.askpass_bridge import AskpassBridge


def execute_action_in_current_terminal(action: dict[str, Any]) -> int:
    """Run an approved command right inside the current GNOME Terminal with isolated sudo."""
    command = action.get("command")
    if not command:
        print("[OWL] Çalıştırılacak komut bulunamadı.", file=sys.stderr)
        return 1

    env = os.environ.copy()
    bridge: AskpassBridge | None = None
    if action.get("requires_password"):
        def _ask_inline(submit) -> None:
            try:
                pwd = getpass.getpass("🔐 [OWL sudo şifresi — LLM'e gönderilmez]: ")
                submit(pwd)
            except (EOFError, KeyboardInterrupt):
                submit(None)

        bridge = AskpassBridge(on_request=_ask_inline)
        env["SUDO_ASKPASS"] = str(bridge.start())

    try:
        proc = subprocess.run(command, env=env)
        return proc.returncode
    finally:
        if bridge is not None:
            bridge.close()


def handle_single_prompt(message: str, auto_yes: bool = False) -> int:
    """Send a natural-language request to owld and run inside the current terminal."""
    plan = rpc_call(get_socket_path("owld"), "owl.chat_plan", {"message": message})
    print(f"\033[1;36m🦉 OWL:\033[0m {plan.get('reply', '')}")

    action = plan.get("action")
    if not action:
        return 0

    if plan.get("auto_executed"):
        exec_res = plan.get("execution") or {}
        payload = exec_res.get("result") or exec_res.get("stdout") or exec_res
        if isinstance(payload, dict):
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(payload)
        return 0

    tier = action.get("risk_tier", "mutating")
    shell_cmd = action.get("shell_command", "")
    print(f"\033[1;33m⚡ Onay Gerekli ({tier}):\033[0m {action.get('preview_text', '')}")
    print(f"   $ {shell_cmd}")

    if not auto_yes:
        try:
            ans = input("Çalıştırılsın mı? [E/h]: ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nİptal edildi.")
            return 130
        if ans not in ("", "e", "evet", "y", "yes"):
            print("İptal edildi.")
            return 0

    code = execute_action_in_current_terminal(action)
    if code == 0:
        print("\033[1;32m✔ Tamamlandı.\033[0m")
    else:
        print(f"\033[1;31m✖ Hata kodu ile sonlandı ({code}).\033[0m")
    return code


def run_ai_repl() -> int:
    """Toggle into interactive AI Mode inside the existing terminal."""
    print("\033[1;36m🦉 OWL Terminal AI Modu\033[0m (Normal terminale dönmek için 'çık' veya Ctrl+D)")
    while True:
        try:
            line = input("\033[1;36mowl>\033[0m ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not line:
            continue
        if line.lower() in {"exit", "quit", "çık", "q"}:
            return 0
        try:
            handle_single_prompt(line)
        except Exception as exc:
            print(f"\033[1;31m[OWL Hata]\033[0m {exc}", file=sys.stderr)


def load_last_recorded_error() -> dict[str, Any] | None:
    err_file = get_runtime_dir() / "last_error.json"
    if not err_file.exists():
        return None
    try:
        return json.loads(err_file.read_text(encoding="utf-8"))
    except Exception:
        return None


def run_error_lightbulb(command: str = "", exit_code: int = 1, stderr: str = "") -> int:
    """Show 💡 error details and offer an inline 'Çözüm' action in the current terminal."""
    if not command:
        last = load_last_recorded_error()
        if last:
            command = str(last.get("command", ""))
            exit_code = int(last.get("exit_code", 1))
            stderr = str(last.get("stderr", ""))

    if not command:
        print("💡 Analiz edilecek kayıtlı terminal hatası bulunamadı.", file=sys.stderr)
        return 1

    res = rpc_call(
        get_socket_path("owld"),
        "owl.analyze_terminal_error",
        {"command": command, "exit_code": exit_code, "stderr": stderr},
    )
    print(f"\033[1;33m💡 Hata Ayrıntısı (kod {exit_code}):\033[0m {res.get('explanation', '')}")
    suggested = res.get("suggested_command")
    if not suggested:
        return 0

    print(f"\033[1;32m🛠 Önerilen Çözüm:\033[0m $ {suggested}")
    try:
        ans = input("Çözüm uygulansın mı? [E/h]: ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        print("\nİptal edildi.")
        return 130
    if ans not in ("", "e", "evet", "y", "yes"):
        return 0

    tokens = shlex.split(suggested)
    if tokens and tokens[0] == "sudo" and "-A" not in tokens:
        tokens.insert(1, "-A")
    return execute_action_in_current_terminal(
        {
            "command": tokens,
            "shell_command": suggested,
            "requires_password": bool(res.get("requires_password", False)),
        }
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="owl",
        description="OWLOS Mevcut Terminal İçi AI Modu ve Hata Ampulü",
    )
    parser.add_argument("prompt", nargs="*", help="Tek seferlik doğal dil komutu (örn: Firefox kur)")
    parser.add_argument("--fix", action="store_true", help="💡 Son terminal hatasını analiz et ve çözüm öner")
    parser.add_argument("--command", default="", help="--fix için başarısız komut")
    parser.add_argument("--exit-code", type=int, default=1, help="--fix için çıkış kodu")
    parser.add_argument("--stderr", default="", help="--fix için hata çıktısı")
    args = parser.parse_args(argv)

    if args.fix:
        sys.exit(run_error_lightbulb(args.command, args.exit_code, args.stderr))

    if args.prompt:
        sys.exit(handle_single_prompt(" ".join(args.prompt)))

    sys.exit(run_ai_repl())


def main_fix(argv: list[str] | None = None) -> None:
    main(["--fix", *(argv or sys.argv[1:])])


if __name__ == "__main__":
    main()
