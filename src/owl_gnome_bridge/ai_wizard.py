"""OWLOS First-Boot / Installer Companion AI Setup Wizard (GTK4 / Libadwaita).

Runs once after Subiquity installation (or on demand via `owl-ai-setup`) so users can
fine-tune individual AI modules on top of their Subiquity preset (Tam Ajantik / Yarı
Ajantik / Minimum Ajan) and pick their AI engine (Local / BYOK / Subscription / OWLAI).
Complies with Section 6.5 (opt-in privacy: zero cloud calls without explicit choice).
"""

from __future__ import annotations

from pathlib import Path
import sys

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gtk

from owl_common.config import OwlConfig, get_config_path, load_config, save_config
from owl_common.ipc import get_socket_path, rpc_call


PRESETS = [
    ("minimal_agent", "Minimum Ajan (Gizlilik Öncelikli / Varsayılan)"),
    ("semi_agentic", "Yarı Ajantik (Önerilen)"),
    ("full_agentic", "Tam Ajantik"),
]

PROVIDERS = [
    ("local", "Yerel Model (Ollama / llama.cpp — Tam Gizlilik)"),
    ("byok", "Kendi API Anahtarım (BYOK: OpenAI / Gemini / Anthropic)"),
    ("subscription", "Mevcut Aboneliğim"),
    ("owlai", "OWLAI (Waitlist'e Kaydol / Erişim Kodu Gir)"),
    ("mock", "Şimdilik Pasif / Çevrimdışı Demo"),
]


class OwlAiSetupWindow(Adw.ApplicationWindow):
    def __init__(self, app: Adw.Application) -> None:
        super().__init__(application=app, title="OWLOS — AI Yapılandırması")
        self.set_default_size(620, 620)
        self.cfg: OwlConfig = load_config()

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        root.append(Adw.HeaderBar())

        scroll = Gtk.ScrolledWindow()
        scroll.set_vexpand(True)

        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        body.set_margin_top(16)
        body.set_margin_bottom(16)
        body.set_margin_start(20)
        body.set_margin_end(20)

        # OWL-LOGO emblem header
        logo_paths = [
            Path("/usr/share/pixmaps/owlos-logo-256.png"),
            Path("/usr/share/pixmaps/owlos-logo.svg"),
            Path(__file__).resolve().parents[2] / "packaging" / "branding" / "generated" / "owl-logo-128.png",
        ]
        for lp in logo_paths:
            if lp.exists():
                pic = Gtk.Picture.new_for_filename(str(lp))
                pic.set_size_request(96, 96)
                pic.set_halign(Gtk.Align.CENTER)
                body.append(pic)
                break

        heading = Gtk.Label(label="OWLOS AI Özelliklerini Özelleştirin")
        heading.add_css_class("title-2")
        body.append(heading)

        sub = Gtk.Label(
            label="Hazır bir preset seçin veya istediğiniz AI modüllerini tek tek açıp kapatın. "
            "Açık onayınız olmadan buluta hiçbir veri gönderilmez.",
            wrap=True,
            justify=Gtk.Justification.CENTER,
        )
        sub.add_css_class("dim-label")
        body.append(sub)

        # Preset selection
        preset_grp = Adw.PreferencesGroup(title="1. Ajan Seviyesi (Preset)")
        self.preset_combo = Adw.ComboRow(title="Hazır Preset")
        self.preset_combo.set_model(Gtk.StringList.new([lbl for _, lbl in PRESETS]))
        pkeys = [k for k, _ in PRESETS]
        self.preset_combo.set_selected(pkeys.index(self.cfg.agent.preset) if self.cfg.agent.preset in pkeys else 0)
        self.preset_combo.connect("notify::selected", self._on_preset_changed)
        preset_grp.add(self.preset_combo)
        body.append(preset_grp)

        # Per-feature toggles
        mod_grp = Adw.PreferencesGroup(title="2. Özellik Bazlı Özelleştirme")
        self.sw_nautilus = Adw.SwitchRow(title="Dosyalar (Nautilus) Sağ Tık: Özetle")
        self.sw_nautilus.set_active(self.cfg.agent.nautilus_actions)
        self.sw_term = Adw.SwitchRow(title="Terminal AI Modu ve 💡 Hata Ampulü")
        self.sw_term.set_active(self.cfg.agent.terminal_lightbulb)
        self.sw_settings = Adw.SwitchRow(title="GNOME Ayarlar 'Ayarı Özetle' & Hızlı Ayarlar")
        self.sw_settings.set_active(self.cfg.agent.chat_terminal)
        self.sw_mcpd = Adw.SwitchRow(title="owl-mcpd Dinamik Uygulama Çeviri Katmanı")
        self.sw_mcpd.set_active(self.cfg.agent.mcp_daemon)
        for sw in (self.sw_nautilus, self.sw_term, self.sw_settings, self.sw_mcpd):
            mod_grp.add(sw)
        body.append(mod_grp)

        # AI Engine selection
        eng_grp = Adw.PreferencesGroup(title="3. AI Motoru Seçimi")
        self.prov_combo = Adw.ComboRow(title="Motor")
        self.prov_combo.set_model(Gtk.StringList.new([lbl for _, lbl in PROVIDERS]))
        klist = [k for k, _ in PROVIDERS]
        self.prov_combo.set_selected(klist.index(self.cfg.provider.kind) if self.cfg.provider.kind in klist else 0)
        eng_grp.add(self.prov_combo)

        self.owlai_email = Adw.EntryRow(title="OWLAI Waitlist E-posta (İsteğe Bağlı)")
        self.owlai_email.set_text(self.cfg.provider.owlai_waitlist_email)
        eng_grp.add(self.owlai_email)

        self.owlai_code = Adw.PasswordEntryRow(title="OWLAI Kredi / Abonelik Kodu (OWL-XXXX-XXXX)")
        self.owlai_code.set_text(self.cfg.provider.owlai_access_code)
        eng_grp.add(self.owlai_code)
        body.append(eng_grp)

        # Finish button
        btn_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        btn_row.set_halign(Gtk.Align.END)
        finish_btn = Gtk.Button(label="Kurulumu Tamamla ve Uygula")
        finish_btn.add_css_class("suggested-action")
        finish_btn.add_css_class("pill")
        finish_btn.connect("clicked", self._on_finish)
        btn_row.append(finish_btn)
        body.append(btn_row)

        scroll.set_child(body)
        root.append(scroll)
        self.set_content(root)

    def _on_preset_changed(self, combo: Adw.ComboRow, _pspec: object) -> None:
        idx = combo.get_selected()
        if 0 <= idx < len(PRESETS):
            self.cfg.apply_preset(PRESETS[idx][0])
            self.sw_nautilus.set_active(self.cfg.agent.nautilus_actions)
            self.sw_term.set_active(self.cfg.agent.terminal_lightbulb)
            self.sw_settings.set_active(self.cfg.agent.chat_terminal)
            self.sw_mcpd.set_active(self.cfg.agent.mcp_daemon)

    def _on_finish(self, _btn: Gtk.Button) -> None:
        self.cfg.agent.preset = PRESETS[self.preset_combo.get_selected()][0]
        self.cfg.agent.nautilus_actions = self.sw_nautilus.get_active()
        self.cfg.agent.terminal_lightbulb = self.sw_term.get_active()
        self.cfg.agent.chat_terminal = self.sw_settings.get_active()
        self.cfg.agent.mcp_daemon = self.sw_mcpd.get_active()
        self.cfg.provider.kind = PROVIDERS[self.prov_combo.get_selected()][0]
        self.cfg.provider.owlai_waitlist_email = self.owlai_email.get_text().strip()
        self.cfg.provider.owlai_access_code = self.owlai_code.get_text().strip()

        save_config(self.cfg)
        try:
            rpc_call(get_socket_path("owld"), "owl.reload_config", timeout=2.0)
        except Exception:
            pass
        self.close()


class OwlAiSetupApp(Adw.Application):
    def __init__(self) -> None:
        super().__init__(application_id="org.onewordlinux.AiSetup")

    def do_activate(self) -> None:
        win = OwlAiSetupWindow(self)
        win.present()


def main() -> None:
    if "--first-boot" in sys.argv and get_config_path().exists():
        return
    app = OwlAiSetupApp()
    app.run([sys.argv[0]])


if __name__ == "__main__":
    main()
