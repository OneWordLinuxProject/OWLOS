"""CLI bridge used by GNOME Shell extension (owl@onewordlinux.org) to talk to owld."""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
import sys

from owl_common.config import load_config, save_config
from owl_common.ipc import get_socket_path, rpc_call


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="owl-gnome-bridge")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status")
    sub.add_parser("get-config")

    p_preset = sub.add_parser("set-preset")
    p_preset.add_argument("preset", choices=["full_agentic", "semi_agentic", "minimal_agent"])

    p_set = sub.add_parser("set-config")
    p_set.add_argument("--json", required=True, dest="payload_json")

    p_sum = sub.add_parser("summarize-setting")
    p_sum.add_argument("--title", required=True)

    args = parser.parse_args(argv)

    if args.cmd == "status":
        try:
            res = rpc_call(get_socket_path("owld"), "owl.status", timeout=2.0)
            print(json.dumps(res, ensure_ascii=False))
        except Exception as exc:
            print(json.dumps({"status": "offline", "error": str(exc)}, ensure_ascii=False))
        return

    if args.cmd == "get-config":
        cfg = load_config()
        print(json.dumps({"provider": asdict(cfg.provider), "agent": asdict(cfg.agent)}, ensure_ascii=False))
        return

    if args.cmd == "set-preset":
        cfg = load_config()
        cfg.apply_preset(args.preset)
        save_config(cfg)
        try:
            rpc_call(get_socket_path("owld"), "owl.reload_config", timeout=2.0)
        except Exception:
            pass
        print(json.dumps({"ok": True, "preset": cfg.agent.preset}, ensure_ascii=False))
        return

    if args.cmd == "set-config":
        payload = json.loads(args.payload_json)
        cfg = load_config()
        for k, v in payload.get("provider", {}).items():
            if hasattr(cfg.provider, k):
                setattr(cfg.provider, k, v)
        for k, v in payload.get("agent", {}).items():
            if hasattr(cfg.agent, k):
                setattr(cfg.agent, k, v)
        save_config(cfg)
        try:
            rpc_call(get_socket_path("owld"), "owl.reload_config", timeout=2.0)
        except Exception:
            pass
        print(json.dumps({"ok": True}, ensure_ascii=False))
        return

    if args.cmd == "summarize-setting":
        res = rpc_call(
            get_socket_path("owld"),
            "owl.summarize_setting",
            {"title": args.title},
            timeout=20.0,
        )
        print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
