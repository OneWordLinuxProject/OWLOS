# Contributing to OWLOS (Ubuntu OneWord Remix)

Thank you for your interest in **OWL (OneWordLinux Project)** and **OWLOS**!

Because OWLOS is designed from day one to meet the technical, legal, and packaging standards required for a future **Ubuntu Official Flavor** application, all contributors and maintainers must adhere to the architecture and compliance guidelines below.

---

## 1. Core Architectural Principles

1. **Ubuntu 26.04 LTS Foundation:** All packaging, desktop integrations, and services target Ubuntu 26.04 LTS (GNOME / Wayland).
2. **Extension-First Desktop (No Standalone Replacement Apps):** Enhance existing GNOME applications (GNOME Shell, GNOME Files / Nautilus, GNOME Settings, and existing Terminal) via native extensions, D-Bus/IPC services, and configuration packages rather than shipping competing standalone GUI apps.
3. **Provider Agnosticism:** Desktop extensions must never hardcode a single AI vendor. All inference requests go through `owld`, supporting Local (Ollama / llama.cpp), BYOK API keys, Subscriptions, and OWLAI.
4. **Zero External PyPI Dependencies:** Core Python packages (`owl_common`, `owld`, `owl_mcpd`) must rely strictly on the Python 3 standard library and packages already available in official Ubuntu 26.04 repositories (`python3-gi`, `gir1.2-gtk-4.0`, `gir1.2-adw-1`, `python3-nautilus`).

---

## 2. Ubuntu Official Flavor & Technical Compliance Standards

### 2.1. Trademark, Naming & Visual Identity
- **No Ubuntu Circle of Friends Logo:** Until official flavor recognition is granted by Canonical, the Ubuntu "Circle of Friends" emblem—even modified, recolored, or derived—must **never** be used. Use only original **OWL** branding (`OWL-LOGO.svg` and derived assets).
- **Naming Convention:** During the community Remix phase, refer to the distribution as **"OWLOS"** or **"Ubuntu OneWord Remix"** in packages, UI strings, and documentation—never directly as "Ubuntu OneWord".
- **Clean System Identity:** Branding such as Plymouth themes and system icons must be packaged cleanly (e.g., via `update-alternatives` and standard icon paths) without breaking Ubuntu's core identity or upgrade metadata.

### 2.2. 100% Official Ubuntu Archive & Packaging Standards
- **No External PPAs or Pip Installs in Final Builds:** PPAs may be used during early Remix testing, but every package destined for an Official Flavor ISO (`owld`, `owl-mcpd`, GNOME extensions, branding) must meet Ubuntu `main`/`universe` archive quality standards—never pulling runtime dependencies via `pip install`, third-party `.deb` downloads, or `curl | bash`.
- **Debian Policy & Lintian:** Each component should transition into clean Debian source packages (`debian/control`, `debian/rules`, DEP-5 `debian/copyright`) passing `lintian` without critical errors.
- **Germinate Seed & Meta-Package Architecture:** Package selection must remain compatible with Ubuntu's **Germinate (Seed)** workflow and install cleanly via a single meta-package (`owlos-desktop`).

### 2.3. Core System & Subiquity Integrity
- **Zero Forking Policy:** Ubuntu's kernel, `systemd`, `apt`, `snapd`, `gnome-shell`, and `nautilus` packages must **never** be forked. All OWLOS features integrate cleanly via extensions, systemd user units, D-Bus/IPC daemons, and schema overrides.
- **Non-Forking Subiquity Integration:** Never fork Subiquity / `ubuntu-desktop-bootstrap`. Customize the installer strictly through official hooks (`/usr/share/desktop-provision/whitelabel.yaml`, `/usr/share/desktop-provision/slides/`, `/casper/install-sources.yaml`, and modular first-boot setup).

### 2.4. Build Infrastructure & Upgrade Path
- **Standard Build Tooling:** ISO pipelines must align with Ubuntu's official **`livecd-rootfs`**, **`ubuntu-image`**, Launchpad, and **`cdimage`** conventions.
- **Clean Upgrades (`do-release-upgrade`):** Avoid manual file overrides that conflict with Debian package ownership or break release-to-release Ubuntu upgrades.

### 2.5. Security, Privacy & Privilege Isolation
- **Opt-In Privacy by Default:** Out of the box, OWLOS defaults to passive/local **Minimal Agent** mode. Zero data may be transmitted to external cloud APIs (BYOK, Subscription, or OWLAI) without explicit user opt-in.
- **Tiered Approval Policy:** `READ_ONLY` operations may run automatically; `MUTATING` and `SUDO_REQUIRED` operations must always require explicit user confirmation.
- **Password Isolation:** `sudo` and administrative credentials must be handled via Polkit or an isolated `0600` local `SUDO_ASKPASS` bridge—never exposed to model prompts, chat history, logs, or external networks.
- **AppArmor & Least Privilege:** `owld` and `owl-mcpd` run as unprivileged user services respecting Ubuntu's default AppArmor profiles.

### 2.6. Open-Source Licensing (DFSG & OSI)
- **Free Software Requirement:** All OS client code, daemons, extensions, and packaging scripts targeting the Ubuntu archive must use a **DFSG** and **OSI**-approved license (e.g., `GPL-3.0-or-later`, `Apache-2.0`, or `MIT`).
- **Service Independence:** While a future hosted **OWLAI** backend may be commercial, all OWLOS client code must remain 100% open source and fully functional with free local backends (Ollama / llama.cpp).

### 2.7. Quality Assurance & Clean Removal
- **Automated Testing:** Every core component must ship unit and integration tests (ready for Debian `debian/tests` / `autopkgtest`). Run `PYTHONPATH=src pytest -v tests/` before opening a pull request.
- **Clean Rollback (`apt purge`):** Removing OWLOS packages must cleanly restore the standard Ubuntu GNOME desktop (including Plymouth alternatives) with no leftover breakage.
