# OWLOS 26.04.1 LTS ISO Build Guide

## 1. Build the `.deb` Package (No Root Required)

```bash
./packaging/deb/build-deb.sh
```

Output: `build/owlos-desktop_0.1.0_all.deb`

Installed paths (Ubuntu 26.04 LTS standard locations):
- `/usr/lib/python3/dist-packages/` → `owl_common`, `owld`, `owl_mcpd`, `owl_terminal_mode`, `owl_nautilus`, `owl_gnome_bridge`
- `/usr/bin/` → `owld`, `owl-mcpd`, `owl`, `owl-fix`, `owl-summarize`, `owl-gnome-bridge`, `owl-ai-setup`
- `/usr/share/gnome-shell/extensions/owl@onewordlinux.org/` → Native GNOME Shell extension (Quick Settings + **"🦉 Summarize Setting"**)
- `/usr/share/nautilus-python/extensions/owl_nautilus_ext.py` → Nautilus right-click **"OWL: Summarize"**
- `/etc/profile.d/owl-shell-hook.sh` → Existing Terminal AI Mode & 💡 error lightbulb hook
- `/usr/share/plymouth/themes/owlos/` → OWLOS Plymouth boot splash theme (`update-alternatives`)
- `/usr/share/desktop-provision/` → Official Subiquity `whitelabel.yaml` & installation slides
- `/usr/lib/systemd/user/` → `owl-mcpd.service` & `owld.service` (auto-enabled for graphical user sessions)
- `/usr/share/glib-2.0/schemas/99_owlos.gschema.override` → Auto-enables `owl@onewordlinux.org` in GNOME Shell

## 2. Remaster an Official Ubuntu 26.04.1 LTS Desktop ISO

1. Download the official **Ubuntu 26.04.1 LTS Desktop (amd64)** ISO.
2. Run the layered ISO builder:

```bash
sudo ./packaging/iso/build-owlos-iso.sh /path/to/ubuntu-26.04.1-desktop-amd64.iso
```

Output: `build/owlos-26.04.1-desktop-amd64.iso` (bootable hybrid UEFI + BIOS image ready for QEMU/KVM, VirtualBox, or USB).
