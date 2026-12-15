# OWLOS 26.04 LTS ISO Derleme Kılavuzu

## 1. `.deb` Paketini Derleme (Root Gerekmez)

```bash
./packaging/deb/build-deb.sh
```

Çıktı: `build/owlos-desktop_0.1.0_all.deb`

Bu paket şunları standart Ubuntu dizinlerine yerleştirir:
- `/usr/lib/python3/dist-packages/` → `owl_common`, `owld`, `owl_mcpd`, `owl_terminal_mode`, `owl_nautilus`, `owl_gnome_bridge`
- `/usr/bin/` → `owld`, `owl-mcpd`, `owl`, `owl-fix`, `owl-summarize`, `owl-gnome-bridge`
- `/usr/share/gnome-shell/extensions/owl@onewordlinux.org/` → GNOME Shell eklentisi (Hızlı Ayarlar + GNOME Ayarlar'da **"🦉 Ayarı Özetle"**)
- `/usr/share/nautilus-python/extensions/owl_nautilus_ext.py` → Dosyalar sağ tık **"OWL: Özetle"**
- `/etc/profile.d/owl-shell-hook.sh` → Mevcut Terminal içi AI Modu & 💡 hata ampulü
- `/usr/lib/systemd/user/` → `owl-mcpd.service` ve `owld.service` (oturum açılışında otomatik etkin)
- `/usr/share/glib-2.0/schemas/99_owlos.gschema.override` → GNOME Shell eklentisinin varsayılan olarak etkin gelmesi

## 2. Ubuntu 26.04 LTS ISO'ya Entegre Etme

1. Resmi **Ubuntu 26.04 LTS Desktop (amd64)** ISO dosyasını indirin (ör. `~/Downloads/ubuntu-26.04-desktop-amd64.iso`).
2. ISO derleme betiğini çalıştırın:

```bash
sudo ./packaging/iso/build-owlos-iso.sh ~/Downloads/ubuntu-26.04-desktop-amd64.iso semi_agentic
```

*(Preset seçenekleri: `full_agentic`, `semi_agentic`, `minimal_agent`)*

Çıktı: `build/owlos-26.04-desktop-amd64.iso` (UEFI + BIOS önyüklenebilir; QEMU/KVM, VirtualBox veya USB ile doğrudan test edilebilir).
