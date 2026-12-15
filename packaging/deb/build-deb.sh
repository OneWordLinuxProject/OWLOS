#!/usr/bin/env bash
# Builds owlos-desktop_0.1.0_all.deb (Ubuntu 26.04 LTS compatible, zero external PyPI deps)
# Includes:
#  - owld & owl-mcpd core services + systemd user units
#  - GNOME Shell extension (owl@onewordlinux.org), Nautilus extension, Terminal AI Mode
#  - OWL-LOGO.svg branding assets (no Ubuntu Circle of Friends trademark)
#  - OWLOS Plymouth boot splash theme (registered cleanly via update-alternatives)
#  - Official Subiquity / desktop-provision branding (whitelabel.yaml + slides) & first-boot AI wizard
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VERSION="0.1.0"
PKG_NAME="owlos-desktop"
BUILD_DIR="$ROOT_DIR/build/deb-staging"
ASSETS_DIR="$ROOT_DIR/packaging/branding/generated"
OUT_DEB="$ROOT_DIR/build/${PKG_NAME}_${VERSION}_all.deb"

# 0. Generate fresh PNG assets from OWL-LOGO.svg
python3 "$ROOT_DIR/packaging/branding/generate-assets.py" "$ROOT_DIR/OWL-LOGO.svg" "$ASSETS_DIR"

rm -rf "$BUILD_DIR"
mkdir -p \
    "$BUILD_DIR/DEBIAN" \
    "$BUILD_DIR/usr/lib/python3/dist-packages" \
    "$BUILD_DIR/usr/bin" \
    "$BUILD_DIR/usr/share/gnome-shell/extensions" \
    "$BUILD_DIR/usr/share/nautilus-python/extensions" \
    "$BUILD_DIR/usr/share/glib-2.0/schemas" \
    "$BUILD_DIR/usr/share/owl" \
    "$BUILD_DIR/usr/share/pixmaps" \
    "$BUILD_DIR/usr/share/icons/hicolor/scalable/apps" \
    "$BUILD_DIR/usr/share/plymouth/themes/owlos" \
    "$BUILD_DIR/usr/share/desktop-provision/slides" \
    "$BUILD_DIR/usr/lib/systemd/user/default.target.wants" \
    "$BUILD_DIR/etc/profile.d" \
    "$BUILD_DIR/etc/xdg/autostart" \
    "$BUILD_DIR/etc/owl"

# 1. Copy Python packages
for pkg in owl_common owld owl_mcpd owl_terminal_mode owl_nautilus owl_gnome_bridge; do
    cp -r "$ROOT_DIR/src/$pkg" "$BUILD_DIR/usr/lib/python3/dist-packages/"
done
find "$BUILD_DIR/usr/lib/python3/dist-packages" -name "__pycache__" -type d -exec rm -rf {} +

# 2. Install CLI entrypoints in /usr/bin
make_bin() {
    local name="$1"
    local module="$2"
    local func="$3"
    cat > "$BUILD_DIR/usr/bin/$name" <<EOF
#!/usr/bin/env python3
from ${module} import ${func}
if __name__ == "__main__":
    ${func}()
EOF
    chmod 0755 "$BUILD_DIR/usr/bin/$name"
}

make_bin "owld" "owld.server" "main"
make_bin "owl-mcpd" "owl_mcpd.server" "main"
make_bin "owl" "owl_terminal_mode.ai_mode" "main"
make_bin "owl-fix" "owl_terminal_mode.ai_mode" "main_fix"
make_bin "owl-summarize" "owl_nautilus.summary_dialog" "main"
make_bin "owl-gnome-bridge" "owl_gnome_bridge.cli" "main"
make_bin "owl-ai-setup" "owl_gnome_bridge.ai_wizard" "main"

# 3. Install GNOME Shell extension (owl@onewordlinux.org)
cp -r "$ROOT_DIR/extensions/gnome-shell/owl@onewordlinux.org" \
      "$BUILD_DIR/usr/share/gnome-shell/extensions/"

# 4. Install Nautilus right-click extension ('OWL: Özetle')
cp "$ROOT_DIR/src/owl_nautilus/extension.py" \
   "$BUILD_DIR/usr/share/nautilus-python/extensions/owl_nautilus_ext.py"

# 5. Install Terminal AI Mode & Error Lightbulb shell hook for all users
cp "$ROOT_DIR/src/owl_terminal_mode/owl-shell-hook.sh" \
   "$BUILD_DIR/etc/profile.d/owl-shell-hook.sh"
chmod 0644 "$BUILD_DIR/etc/profile.d/owl-shell-hook.sh"

# 6. Install OWL-LOGO.svg & rendered PNG icons (Section 6.1 compliant)
cp "$ROOT_DIR/OWL-LOGO.svg" "$BUILD_DIR/usr/share/pixmaps/owlos-logo.svg"
cp "$ROOT_DIR/OWL-LOGO.svg" "$BUILD_DIR/usr/share/icons/hicolor/scalable/apps/owlos-logo.svg"
cp "$ASSETS_DIR/owl-logo-256.png" "$BUILD_DIR/usr/share/pixmaps/owlos-logo-256.png"
cp "$ASSETS_DIR/owl-logo-128.png" "$BUILD_DIR/usr/share/pixmaps/owlos-logo.png"

# 7. Install OWLOS Plymouth boot splash theme
cp "$ROOT_DIR/packaging/plymouth/owlos/owlos.plymouth" "$BUILD_DIR/usr/share/plymouth/themes/owlos/"
cp "$ROOT_DIR/packaging/plymouth/owlos/owlos.script" "$BUILD_DIR/usr/share/plymouth/themes/owlos/"
cp "$ASSETS_DIR/owl-logo-192.png" "$BUILD_DIR/usr/share/plymouth/themes/owlos/"
cp "$ASSETS_DIR/progress_box.png" "$BUILD_DIR/usr/share/plymouth/themes/owlos/"
cp "$ASSETS_DIR/progress_bar.png" "$BUILD_DIR/usr/share/plymouth/themes/owlos/"
cp "$ASSETS_DIR/entry.png" "$BUILD_DIR/usr/share/plymouth/themes/owlos/"
cp "$ASSETS_DIR/bullet.png" "$BUILD_DIR/usr/share/plymouth/themes/owlos/"

# 8. Install Subiquity / desktop-provision branding (whitelabel.yaml + slides) & first-boot AI wizard
cp "$ROOT_DIR/packaging/subiquity/whitelabel.yaml" "$BUILD_DIR/usr/share/desktop-provision/whitelabel.yaml"
cp "$ROOT_DIR/packaging/subiquity/slides/"*.html "$BUILD_DIR/usr/share/desktop-provision/slides/"
cp "$ASSETS_DIR/owl-logo-256.png" "$BUILD_DIR/usr/share/desktop-provision/slides/owl-logo-256.png"
cp "$ROOT_DIR/OWL-LOGO.svg" "$BUILD_DIR/usr/share/desktop-provision/slides/owl-logo.svg"
cp "$ROOT_DIR/packaging/subiquity/owlos-ai-setup.desktop" "$BUILD_DIR/etc/xdg/autostart/"

# 9. Install systemd user units & enable them by default for graphical sessions
cp "$ROOT_DIR/packaging/systemd/owl-mcpd.service" "$BUILD_DIR/usr/lib/systemd/user/"
cp "$ROOT_DIR/packaging/systemd/owld.service" "$BUILD_DIR/usr/lib/systemd/user/"
ln -s ../owl-mcpd.service "$BUILD_DIR/usr/lib/systemd/user/default.target.wants/owl-mcpd.service"
ln -s ../owld.service "$BUILD_DIR/usr/lib/systemd/user/default.target.wants/owld.service"

# 10. Install GSettings schema override & Subiquity preset helper
cp "$ROOT_DIR/packaging/deb/99_owlos.gschema.override" \
   "$BUILD_DIR/usr/share/glib-2.0/schemas/"
cp "$ROOT_DIR/packaging/subiquity/apply-preset.py" \
   "$BUILD_DIR/usr/share/owl/apply-preset.py"
chmod 0755 "$BUILD_DIR/usr/share/owl/apply-preset.py"

# 11. DEBIAN control, postinst, and prerm (clean rollback on apt purge per Section 6.7)
cat > "$BUILD_DIR/DEBIAN/control" <<EOF
Package: ${PKG_NAME}
Version: ${VERSION}
Section: utils
Priority: optional
Architecture: all
Maintainer: OWL — OneWordLinux Project <dev@onewordlinux.org>
Depends: python3 (>= 3.12), python3-gi, gir1.2-gtk-4.0, gir1.2-adw-1
Recommends: python3-nautilus, gnome-shell, plymouth, plymouth-label
Description: OWLOS (Ubuntu OneWord Remix) core AI daemons, GNOME extensions & branding
 Installs owld (central AI router), owl-mcpd (WineHQ-like dynamic MCP translator),
 GNOME Shell extension (owl@onewordlinux.org), Nautilus right-click 'Özetle',
 existing Terminal AI Mode + Error Lightbulb, OWL-LOGO branding, OWLOS Plymouth
 boot splash theme, and modular Subiquity desktop-provision configuration.
EOF

cat > "$BUILD_DIR/DEBIAN/postinst" <<'EOF'
#!/bin/sh
set -e

if [ -d /usr/share/glib-2.0/schemas ] && command -v glib-compile-schemas >/dev/null 2>&1; then
    glib-compile-schemas /usr/share/glib-2.0/schemas || true
fi

# Register OWLOS Plymouth boot splash via Debian alternatives (no core Ubuntu files overwritten)
if command -v update-alternatives >/dev/null 2>&1 && [ -f /usr/share/plymouth/themes/owlos/owlos.plymouth ]; then
    update-alternatives --install \
        /usr/share/plymouth/themes/default.plymouth default.plymouth \
        /usr/share/plymouth/themes/owlos/owlos.plymouth 200 || true
    update-alternatives --set default.plymouth \
        /usr/share/plymouth/themes/owlos/owlos.plymouth || true
fi

# Section 6.5 Opt-in privacy default: minimal_agent until user selects otherwise
if [ ! -f /etc/owl/defaults.toml ] && [ -x /usr/share/owl/apply-preset.py ]; then
    /usr/share/owl/apply-preset.py --preset minimal_agent --target /etc/owl/defaults.toml || true
fi

exit 0
EOF
chmod 0755 "$BUILD_DIR/DEBIAN/postinst"

cat > "$BUILD_DIR/DEBIAN/prerm" <<'EOF'
#!/bin/sh
set -e
if [ "$1" = "remove" ] || [ "$1" = "purge" ]; then
    if command -v update-alternatives >/dev/null 2>&1; then
        update-alternatives --remove default.plymouth \
            /usr/share/plymouth/themes/owlos/owlos.plymouth || true
    fi
fi
exit 0
EOF
chmod 0755 "$BUILD_DIR/DEBIAN/prerm"

mkdir -p "$(dirname "$OUT_DEB")"
dpkg-deb --build --root-owner-group "$BUILD_DIR" "$OUT_DEB"
echo "[OWLOS] Paket oluşturuldu: $OUT_DEB"
