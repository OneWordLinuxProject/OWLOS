"""End-to-end IPC tests for owld + owl-mcpd over Unix Domain Sockets."""

import asyncio
from pathlib import Path

from owl_common.config import OwlConfig, ProviderConfig, save_config
from owl_common.ipc import async_rpc_call
from owl_mcpd.server import OwlMcpdServer
from owld.providers.owlai import OWLAIProvider, is_valid_owlai_code
from owld.server import OwldServer


def test_owld_and_mcpd_end_to_end(tmp_path: Path) -> None:
    async def _run() -> None:
        mcpd_sock = tmp_path / "owl-mcpd.sock"
        owld_sock = tmp_path / "owld.sock"
        cfg_path = tmp_path / "config.toml"
        save_config(OwlConfig(), cfg_path)

        mcpd = OwlMcpdServer(socket_path=mcpd_sock)
        owld = OwldServer(socket_path=owld_sock, mcpd_socket_path=mcpd_sock, config_path=cfg_path)
        await mcpd.start()
        await owld.start()

        try:
            # 1. Status check
            status = await async_rpc_call(owld_sock, "owl.status")
            assert status["service"] == "owld"
            assert status["mcpd_connected"] is True

            # 2. Terminal AI Mode: "install firefox" -> SUDO_REQUIRED, requires approval & password
            plan = await async_rpc_call(owld_sock, "owl.chat_plan", {"message": "install firefox"})
            assert plan["auto_executed"] is False
            assert plan["action"]["tool_name"] == "apt.install"
            assert plan["action"]["risk_tier"] == "sudo_required"
            assert plan["action"]["requires_approval"] is True
            assert plan["action"]["requires_password"] is True
            assert plan["action"]["shell_command"] == "sudo apt-get install -y firefox"

            # 3. Read-only intent: "system info" -> auto-executes
            sys_plan = await async_rpc_call(owld_sock, "owl.chat_plan", {"message": "system info"})
            assert sys_plan["auto_executed"] is True
            assert sys_plan["execution"]["status"] == "ok"
            assert "kernel" in sys_plan["execution"]["result"]

            # 4. Nautilus right-click summarize
            sample = tmp_path / "notes.md"
            sample.write_text("OWLOS is an Ubuntu 26.04 LTS distribution with native GNOME AI extensions.", encoding="utf-8")
            summary = await async_rpc_call(owld_sock, "owl.summarize_file", {"path": str(sample)})
            assert "Summary" in summary["summary"]

            # 4b. GNOME Settings contextual 'Summarize Setting'
            setting_sum = await async_rpc_call(
                owld_sock, "owl.summarize_setting", {"title": "Power — Settings"}
            )
            assert setting_sum["title"] == "Power — Settings"
            assert "Summary" in setting_sum["summary"]

            # 5. Terminal lightbulb error diagnosis
            diag = await async_rpc_call(
                owld_sock,
                "owl.analyze_terminal_error",
                {
                    "command": "apt install htop",
                    "exit_code": 100,
                    "stderr": "E: Could not open lock file - Permission denied",
                },
            )
            assert diag["suggested_command"] == "sudo apt install htop"
            assert diag["risk_tier"] == "sudo_required"
            assert diag["requires_password"] is True
        finally:
            await owld.stop()
            await mcpd.stop()

    asyncio.run(_run())


def test_owlai_waitlist_and_code_validation() -> None:
    prov = OWLAIProvider(ProviderConfig(kind="owlai", owlai_waitlist_email="dev@owl.org"))
    res = prov.complete("sys", "hello")
    assert "waitlist" in res.text.lower()
    assert "dev@owl.org" in res.text
    assert is_valid_owlai_code("OWL-AB12-CD34") is True
    assert is_valid_owlai_code("invalid-code") is False
