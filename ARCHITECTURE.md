# ARCHITECTURE — OWLOS System Architecture

> **Base Target:** Ubuntu 26.04.1 LTS (GNOME / Wayland)  
> **Runtime Stack:** Python 3 standard library (`owld`, `owl-mcpd`, `owl_common`) + native GNOME Shell (GJS/ESM) & GTK4/Libadwaita (`PyGObject`)  
> **Local IPC:** `$XDG_RUNTIME_DIR/owl/owld.sock` and `$XDG_RUNTIME_DIR/owl/owl-mcpd.sock` (`0600` Unix Domain Socket JSON-RPC 2.0)

---

## 1. Layered Overview

```mermaid
flowchart TD
    subgraph UI["Native GNOME Extension Layer (No Standalone Replacement Apps)"]
        ShellExt["GNOME Shell Extension\n(owl@onewordlinux.org — Quick Settings & Summarize Setting)"]
        Nautilus["GNOME Files (Nautilus) Extension\n(Right-Click: OWL: Summarize)"]
        Term["Existing Terminal (GNOME Terminal / Ptyxis)\n(AI Mode + Error Lightbulb 💡 + Fix)"]
        Wizard["First-Boot AI Setup Companion\n(Per-Module Toggles & Engine Selection)"]
    end

    subgraph CORE["OWLOS Core User Daemons (systemd / Unix IPC)"]
        OWLD["owld (Central AI Router)\nProvider Abstraction & Tiered Security Policy"]
        MCPD["owl-mcpd (Dynamic Translation Layer)\nWineHQ-like MCP -> Native Linux Adapter Engine"]
    end

    subgraph PROVIDERS["AI Engines (User-Selected)"]
        Local["Local Models\n(Ollama / llama.cpp)"]
        BYOK["BYOK Cloud APIs\n(OpenAI / Gemini / Anthropic)"]
        Sub["User Subscription / OAuth"]
        OWLAI["OWLAI Platform\n(Waitlist -> Subscription / Credit Code)"]
    end

    subgraph OS["Ubuntu 26.04 System Layer"]
        APT["APT Package Management"]
        DBus["D-Bus / GSettings / XDG Portals"]
        Sys["systemd / Shell / Polkit"]
        Apps["Native Ubuntu Apps"]
    end

    ShellExt --> OWLD
    Nautilus --> OWLD
    Term --> OWLD
    Wizard --> OWLD

    OWLD --> Local
    OWLD --> BYOK
    OWLD --> Sub
    OWLD --> OWLAI

    OWLD <--> MCPD
    MCPD --> APT
    MCPD --> DBus
    MCPD --> Sys
    MCPD --> Apps
```

---

## 2. Core Components

### 2.1. `owld` — Central AI Router Daemon
The single local daemon spoken to by all OWLOS GNOME extensions.
- **Provider Abstraction:** Upper-layer extensions never know whether inference runs locally (Ollama / llama.cpp), via a user's BYOK API key, a connected subscription, or OWLAI.
- **Preset & Configuration Management:** Reads user settings from `~/.config/owl/config.toml` and cleanly falls back to Subiquity's system preset at `/etc/owl/defaults.toml`.
- **RPC Surface:** `owl.status`, `owl.reload_config`, `owl.summarize_file`, `owl.summarize_setting`, `owl.analyze_terminal_error`, `owl.chat_plan`, `owl.execute_approved_plan`.

### 2.2. `owl-mcpd` — WineHQ-Like Dynamic Translation Daemon
Rather than expecting every Linux application to ship its own MCP server, `owl-mcpd` dynamically detects available system subsystems and translates standardized MCP tool calls into native Linux interfaces:
- **`apt` adapter:** Translates package intents (`apt.install`, `apt.remove`, `apt.search`, `apt.info`) with strict package-name validation against command injection.
- **`files` adapter:** Safe read-only text inspection with size limits and binary-file rejection.
- **`system` adapter:** OS/kernel/disk inspection and GNOME `gsettings` read/write translation.
- **`shell` adapter:** Controlled command translation tagged automatically with a conservative `RiskTier`.

### 2.3. Native Terminal AI Mode & Isolated `sudo` (`owl_terminal_mode`)
- Runs inside the user's existing GNOME Terminal or Ptyxis via `owl` (interactive `owl>` mode), `owl "install firefox"` (one-shot), and `owl-fix` (error lightbulb).
- `/etc/profile.d/owl-shell-hook.sh` hooks Bash and Zsh to capture non-zero exit codes and display a 💡 hint immediately below failed commands.
- **Isolated `SUDO_ASKPASS` Bridge (`askpass_bridge.py`):** Spawns a one-shot `0600` Unix socket per sudo command. Passwords are read masked inline via `getpass`, forwarded directly to `sudo -A`, and **never** enter model prompts, logs, or shell history.

### 2.4. GNOME Shell (`owl@onewordlinux.org`) & Nautilus Integration
- **GNOME Shell Extension:** Adds an OWL AI toggle/preset menu to GNOME Quick Settings, tracks window focus to show **"🦉 Summarize Setting"** whenever `gnome-control-center` / `org.gnome.Settings` is active, and opens native configuration inside GNOME Extension Preferences (`prefs.js`).
- **Nautilus Extension:** Adds **"OWL: Summarize"** to the GNOME Files context menu (`/usr/share/nautilus-python/extensions/owl_nautilus_ext.py`).

---

## 3. Installer, Branding & Distribution (Ubuntu 26.04.1 LTS)

- **Subiquity Customization (Non-Forking):**
  - `/usr/share/desktop-provision/whitelabel.yaml` (`OWLOS (Ubuntu OneWord Remix)`, `#D47131` accent).
  - `/usr/share/desktop-provision/slides/` (custom OWLOS installation slides).
  - `/casper/install-sources.yaml` (three layered presets: **Minimal Agent** default, **Semi-Agentic**, **Full Agentic**).
- **Plymouth Boot Splash (`owlos`):**
  - Obsidian (`#121216`) + copper-orange (`#D47131`) splash featuring `OWL-LOGO.svg`, LUKS passphrase support, registered cleanly via `update-alternatives` and removed cleanly in `prerm`.
- **Layered Ubuntu 26.04.1 ISO Pipeline:**
  - `minimal.squashfs` → base `owlos-desktop` + Plymouth + `minimal_agent` default
  - `minimal.standard.squashfs` → `semi_agentic` preset layer
  - `minimal.standard.owlos-full.squashfs` → lightweight `full_agentic` delta layer
  - `minimal.standard.live.squashfs` → Subiquity `whitelabel.yaml` + slides

---

## 4. Security Model

- **Tiered Risk Classification (`owl_common/security.py`):**
  - `READ_ONLY`: Auto-executed (file summary, error analysis, `apt-cache search`, OS info).
  - `MUTATING`: Always requires explicit user approval.
  - `SUDO_REQUIRED`: Always requires explicit user approval + isolated local `SUDO_ASKPASS` password handoff.
- **Opt-In Privacy:** Default installation activates `Minimal Agent` with zero unsolicited cloud traffic.
