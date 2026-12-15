# ROADMAP — OWLOS Development Phases

> **Current Status:** Phases 1, 2, and initial Phase 3 packaging/branding/Subiquity/ISO integration are complete (`17/17` tests passing). Live VM validation, Debian source packaging (`lintian`/`autopkgtest`), and expanding desktop workflows are next.

---

## Phase 0: Core Architecture & Standards
- [x] Project identity: **OWL (OneWordLinux Project)** / **OWLOS (Ubuntu OneWord Remix)**
- [x] Base OS: **Ubuntu 26.04 LTS** (long-term **Ubuntu Official Flavor** path)
- [x] Engine freedom: Local (Ollama / llama.cpp), BYOK API, Subscription, and upcoming **OWLAI** (waitlist & credit/subscription code)
- [x] Dynamic integration model: WineHQ-like **`owl-mcpd`** translation daemon
- [x] Extension-first desktop policy: native GNOME Shell, Nautilus, Settings, and Terminal integrations (no standalone replacement apps)
- [x] Tiered security model (`READ_ONLY` / `MUTATING` / `SUDO_REQUIRED`) + isolated `SUDO_ASKPASS` bridge
- [x] Public GitHub repository (`OneWordLinuxProject/OWLOS`)
- [ ] Select DFSG/OSI open-source license (`GPL-3.0-or-later` / `Apache-2.0` / `MIT`) and add `LICENSE`
- [ ] Finalize detailed preset feature matrix (*Minimal Agent* / *Semi-Agentic* / *Full Agentic*)

---

## Phase 1: Core Daemons (Completed)
- [x] `owl_common`: TOML config with `/etc/owl/defaults.toml` fallback, risk classifier, `0600` Unix socket JSON-RPC 2.0
- [x] `owld`: Central provider-agnostic AI router (Local, BYOK, Subscription, OWLAI waitlist/code, Mock)
- [x] `owl-mcpd`: Dynamic adapter registry (`apt`, `files`, `system`, `shell`) with injection guards and approval enforcement

---

## Phase 2: Native GNOME Extensions (Completed)
- [x] **GNOME Shell Extension (`owl@onewordlinux.org`)**
  - [x] Native Quick Settings toggle & preset switcher (*Minimal Agent* / *Semi-Agentic* / *Full Agentic*)
  - [x] Contextual **"🦉 Summarize Setting"** top-bar action when GNOME Settings is focused
  - [x] Native GNOME Extension Preferences (`prefs.js`) for AI Engine & OWLAI setup
- [x] **Existing Terminal AI Mode & Error Lightbulb (`owl_terminal_mode`)**
  - [x] Inline `owl` / `owl "install firefox"` natural-language mode inside GNOME Terminal / Ptyxis
  - [x] Isolated `0600` `SUDO_ASKPASS` password bridge
  - [x] Bash/Zsh error hook (`owl-shell-hook.sh`) + `owl-fix` lightbulb solution flow
- [x] **GNOME Files (Nautilus) Extension (`owl_nautilus`)**
  - [x] Right-click **"OWL: Summarize"** context menu item + Libadwaita summary dialog

---

## Phase 3: Subiquity, Plymouth Branding & Ubuntu 26.04.1 ISO
- [x] `owlos-desktop_0.1.0_all.deb` packaging with `update-alternatives` and clean `prerm` rollback
- [x] **`OWL-LOGO.svg` Branding & Plymouth Boot Splash (`owlos`)**
  - [x] Automated PNG & Plymouth sprite generator (`packaging/branding/generate-assets.py`)
  - [x] Obsidian + `#D47131` Plymouth splash with LUKS passphrase dialog
- [x] **Non-Forking Subiquity Customization**
  - [x] `/usr/share/desktop-provision/whitelabel.yaml` & OWLOS installation slides
  - [x] `/casper/install-sources.yaml` with 3 presets (*Minimal Agent* default, *Semi-Agentic*, *Full Agentic*)
  - [x] First-boot granular module & engine setup companion (`owl-ai-setup`)
- [x] Layered Ubuntu 26.04.1 ISO builder (`packaging/iso/build-owlos-iso.sh`)
- [ ] End-to-end QEMU/KVM live boot, installation, and upgrade testing
- [ ] Debian source packages (`debian/control`, `debian/rules`, DEP-5 `debian/copyright`, `lintian`, `autopkgtest`)

---

## Phase 4: Ecosystem, OWLAI & Official Ubuntu Flavor
- [ ] Expand `owl-mcpd` adapters (browser, office, media/MPRIS, network, accessibility)
- [ ] Adapter SDK & developer documentation for third-party Linux apps
- [ ] Launch **OWLAI** platform (direct subscription/credit code activation inside OWLOS)
- [ ] Germinate Seed repository & Launchpad/`cdimage` pipeline integration
- [ ] Community testing, security audit, and **Ubuntu Official Flavor** application
