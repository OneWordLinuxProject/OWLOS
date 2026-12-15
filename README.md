<p align="center">
  <img src="./packaging/branding/generated/owl-logo-256.png" width="180" alt="OWLOS Logo" />
</p>

<h1 align="center">OWLOS — OneWordLinuxOS</h1>

<p align="center">
  <strong>OWL (OneWordLinux Project) • Ubuntu OneWord Remix (Ubuntu 26.04 LTS)</strong><br/>
  <em>A privacy-first, Ubuntu-based desktop distribution that integrates contextual AI directly into native GNOME apps via modular extensions.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Base-Ubuntu%2026.04%20LTS-D47131?style=flat-square" alt="Ubuntu 26.04 LTS" />
  <img src="https://img.shields.io/badge/Status-Active%20Development-2ea44f?style=flat-square" alt="Active Development" />
  <img src="https://img.shields.io/badge/UI-Native%20GNOME%20Extensions-4A86CF?style=flat-square" alt="Native GNOME Extensions" />
  <img src="https://img.shields.io/badge/Core-Python%203%20Stdlib-3776AB?style=flat-square" alt="Python 3 Stdlib" />
  <img src="https://img.shields.io/badge/Path-Ubuntu%20Official%20Flavor-121216?style=flat-square" alt="Ubuntu Official Flavor Path" />
</p>

---

## Overview

**OWLOS (Ubuntu OneWord Remix)** brings single-word, context-aware AI workflows into Ubuntu Desktop without forcing bloated standalone apps or cloud lock-in.

- **Extension-First Desktop:** Instead of replacing Ubuntu's native apps, OWLOS enhances existing GNOME apps—Files (Nautilus), GNOME Settings, GNOME Shell, and your existing Terminal.
- **Opt-In Control from Install:** Right inside Ubuntu's installer (**Subiquity**), users choose between **Minimal Agent** *(privacy-first default)*, **Semi-Agentic**, or **Full Agentic**, and can toggle individual modules at any time.
- **Engine Freedom:** Run **Local Models** (Ollama / llama.cpp), bring your own **API Key (BYOK)** (OpenAI / Gemini / Anthropic), connect an existing **Subscription**, or join the upcoming **OWLAI** platform (waitlist & subscription/credit code activation).
- **Ubuntu Official Flavor Path:** Zero forks of Ubuntu core packages or Subiquity—built cleanly with standard `.deb` packaging, Debian alternatives, and native GNOME extensions.

---

## Key Components

| Component | Description |
| --- | --- |
| **GNOME Shell Extension (`owl@onewordlinux.org`)** | Adds an OWL AI Quick Settings menu for switching presets, displays a contextual **"🦉 Summarize Setting"** button in the top bar whenever **GNOME Settings** is focused, and exposes native configuration in GNOME Extensions Preferences (`prefs.js`). |
| **Native Terminal AI Mode (`owl` & `owl-fix`)** | Runs directly inside your existing GNOME Terminal / Ptyxis (`owl "install firefox"` or interactive `owl>` mode). Detects failed commands with a 💡 hint and one-step **Fix** action. `sudo` passwords are collected via an isolated `0600` `SUDO_ASKPASS` bridge and **never** sent to any model or log. |
| **GNOME Files (Nautilus) Extension** | Adds a right-click **"OWL: Summarize"** action to documents in Nautilus. |
| **`owl-mcpd` (Dynamic Translation Layer)** | WineHQ-inspired compatibility daemon that translates standardized MCP tool calls into native Linux interfaces (`APT`, filesystem, `GSettings`, controlled shell) so existing apps work without custom rewrites. |
| **`owld` (Central AI Router)** | Provider-agnostic local daemon abstracting Local (Ollama / llama.cpp), BYOK API, Subscription, and OWLAI engines behind a private `0600` Unix Domain Socket JSON-RPC API. |
| **Subiquity & Plymouth Branding** | Non-forking Subiquity customization (`whitelabel.yaml`, slides, `install-sources.yaml` presets) and an obsidian + `#D47131` Plymouth boot splash featuring `OWL-LOGO.svg`. |

---

## Quick Start (Development & Testing)

Requirements: Ubuntu 26.04+, Python 3.12+, `python3-gi`, `gir1.2-gtk-4.0`, `gir1.2-adw-1` (zero external PyPI dependencies).

```bash
# 1. Run the automated test suite
PYTHONPATH=src pytest -v tests/

# 2. Start the core daemons
PYTHONPATH=src python3 -m owl_mcpd.server &
PYTHONPATH=src python3 -m owld.server &

# 3. Try Terminal AI Mode inside your current terminal
PYTHONPATH=src python3 -m owl_terminal_mode.ai_mode "system info"
PYTHONPATH=src python3 -m owl_terminal_mode.ai_mode "install firefox"

# 4. Enable the Terminal Error Lightbulb hook in your shell
source src/owl_terminal_mode/owl-shell-hook.sh
```

---

## Building the `.deb` Package & Ubuntu 26.04.1 ISO

```bash
# 1. Build owlos-desktop_0.1.0_all.deb (no root required)
./packaging/deb/build-deb.sh

# 2. Remaster an official Ubuntu 26.04.1 LTS Desktop ISO with OWLOS
sudo ./packaging/iso/build-owlos-iso.sh /path/to/ubuntu-26.04.1-desktop-amd64.iso
```

See [packaging/iso/README.md](./packaging/iso/README.md) for detailed ISO build instructions.

---

## Repository Layout

```text
OWLOS/
├── OWL-LOGO.svg                              # Original OWLOS shield emblem (vector)
├── src/
│   ├── owl_common/                           # Config, presets, tiered security, 0600 Unix IPC
│   ├── owld/                                 # Central AI router (Local, BYOK, Subscription, OWLAI, Mock)
│   ├── owl_mcpd/                             # WineHQ-like dynamic MCP-to-Linux translation daemon
│   ├── owl_terminal_mode/                    # Existing Terminal AI Mode, askpass bridge, 💡 lightbulb
│   ├── owl_nautilus/                         # Nautilus right-click 'OWL: Summarize' extension
│   └── owl_gnome_bridge/                     # GNOME Shell CLI bridge & first-boot AI setup wizard
├── extensions/gnome-shell/
│   └── owl@onewordlinux.org/                 # Native GNOME Shell extension (Quick Settings, Summarize Setting, prefs.js)
├── packaging/
│   ├── branding/                             # OWL-LOGO PNG & Plymouth sprite generator
│   ├── plymouth/owlos/                       # OWLOS Plymouth boot splash theme
│   ├── subiquity/                            # whitelabel.yaml, slides, install-sources.yaml generator
│   ├── deb/                                  # owlos-desktop .deb builder & GSettings override
│   ├── iso/                                  # Ubuntu 26.04.1 layered ISO builder
│   └── systemd/                              # owld & owl-mcpd systemd user units
└── tests/                                    # Pytest unit and integration suite
```

---

## Documentation

- **[ARCHITECTURE.md](./ARCHITECTURE.md)** — System architecture, `owld` / `owl-mcpd` design, security isolation, and GNOME / Subiquity integration.
- **[ROADMAP.md](./ROADMAP.md)** — Project milestones and release phases.
- **[CONTRIBUTING.md](./CONTRIBUTING.md)** — Contribution workflow and Ubuntu Official Flavor technical compliance standards.
