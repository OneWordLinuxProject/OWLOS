#!/usr/bin/env bash
# OWLOS Ubuntu 26.04.1 LTS (Resolute) Layered ISO Builder
#
# Ubuntu 26.04.1 Desktop ISO'sunun resmi katmanlı squashfs yapısına tam uyumludur:
#  1) minimal.squashfs                 -> owlos-desktop (.deb), OWL-LOGO, Plymouth 'owlos' teması,
#                                         initramfs güncellemesi ve 'minimal_agent' varsayılan preset'i
#  2) minimal.standard.squashfs        -> 'semi_agentic' (Önerilen) preset katmanı
#  3) minimal.standard.owlos-full.squashfs -> 'full_agentic' (Tam Ajantik) ince preset katmanı
#  4) minimal.standard.live.squashfs   -> Subiquity / desktop-provision (whitelabel.yaml + slides)
#  5) /casper/install-sources.yaml     -> Subiquity kurulum ekranında 3 OWLOS AI Preset seçeneği
#  6) /boot/grub/grub.cfg & /.disk/info -> OWLOS (Ubuntu OneWord Remix) markalaması
#
# Kullanım:
#   sudo ./packaging/iso/build-owlos-iso.sh [/yol/ubuntu-26.04.1-desktop-amd64.iso]

set -euo pipefail

DEFAULT_ISO="/home/akay/Downloads/ubuntu-26.04.1-desktop-amd64/ubuntu-26.04.1-desktop-amd64.iso"
BASE_ISO_ARG="${1:-$DEFAULT_ISO}"

if [ "${EUID:-$(id -u)}" -ne 0 ]; then
    echo "Hata: ISO squashfs/chroot işlemleri için root yetkisi gerekir." >&2
    echo "Kullanım: sudo $0 \"$BASE_ISO_ARG\"" >&2
    exit 1
fi

if [ ! -f "$BASE_ISO_ARG" ]; then
    echo "Hata: Taban ISO bulunamadı: $BASE_ISO_ARG" >&2
    exit 1
fi

BASE_ISO="$(realpath "$BASE_ISO_ARG")"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
WORK_DIR="$ROOT_DIR/build/iso-work"
DEB_FILE="$ROOT_DIR/build/owlos-desktop_0.1.0_all.deb"
OUT_ISO="$ROOT_DIR/build/owlos-26.04.1-desktop-amd64.iso"

echo "[1/8] Güncel owlos-desktop .deb paketi (OWL-LOGO + Plymouth + Subiquity) derleniyor..."
"$ROOT_DIR/packaging/deb/build-deb.sh"

rm -rf "$WORK_DIR"
mkdir -p \
    "$WORK_DIR/iso" \
    "$WORK_DIR/minimal-root" \
    "$WORK_DIR/standard-root" \
    "$WORK_DIR/live-root" \
    "$WORK_DIR/full-overlay-root/etc/owl" \
    "$WORK_DIR/live-merged" \
    "$WORK_DIR/live-work"

cleanup() {
    for mp in \
        "$WORK_DIR/minimal-root/dev/pts" \
        "$WORK_DIR/minimal-root/dev" \
        "$WORK_DIR/minimal-root/proc" \
        "$WORK_DIR/minimal-root/sys" \
        "$WORK_DIR/live-merged/dev/pts" \
        "$WORK_DIR/live-merged/dev" \
        "$WORK_DIR/live-merged/proc" \
        "$WORK_DIR/live-merged/sys" \
        "$WORK_DIR/live-merged"; do
        umount -lf "$mp" 2>/dev/null || true
    done
}
trap cleanup EXIT

echo "[2/8] Ubuntu 26.04.1 ISO çıkartılıyor..."
xorriso -osirrox on -indev "$BASE_ISO" -extract / "$WORK_DIR/iso"
chmod -R u+w "$WORK_DIR/iso"

MIN_SQ="$WORK_DIR/iso/casper/minimal.squashfs"
STD_SQ="$WORK_DIR/iso/casper/minimal.standard.squashfs"
LIVE_SQ="$WORK_DIR/iso/casper/minimal.standard.live.squashfs"

if [ ! -f "$MIN_SQ" ] || [ ! -f "$STD_SQ" ] || [ ! -f "$LIVE_SQ" ]; then
    echo "Hata: Beklenen Ubuntu 26.04.1 katmanlı squashfs dosyaları bulunamadı." >&2
    exit 1
fi

echo "[3/8] minimal.squashfs açılıyor ve owlos-desktop + Plymouth + OWL-LOGO kuruluyor..."
unsquashfs -f -d "$WORK_DIR/minimal-root" "$MIN_SQ"
cp "$DEB_FILE" "$WORK_DIR/minimal-root/tmp/owlos-desktop.deb"

mount --bind /dev "$WORK_DIR/minimal-root/dev"
mount --bind /dev/pts "$WORK_DIR/minimal-root/dev/pts"
mount -t proc proc "$WORK_DIR/minimal-root/proc"
mount -t sysfs sysfs "$WORK_DIR/minimal-root/sys"

chroot "$WORK_DIR/minimal-root" /bin/bash -euo pipefail -c '
    dpkg -i --force-depends /tmp/owlos-desktop.deb
    rm -f /tmp/owlos-desktop.deb

    # Varsayılan gizlilik preset (Section 6.5): minimal_agent
    /usr/share/owl/apply-preset.py --preset minimal_agent --target /etc/owl/defaults.toml

    # GSettings şemalarını derle (GNOME Shell eklentisi otomatik etkin)
    if command -v glib-compile-schemas >/dev/null 2>&1; then
        glib-compile-schemas /usr/share/glib-2.0/schemas || true
    fi

    # GNOME "Hakkında" & sistem logosu için /etc/os-release içinde LOGO=owlos-logo katmanı
    if [ -f /usr/lib/os-release ]; then
        sed -i "s/^LOGO=.*/LOGO=owlos-logo/" /usr/lib/os-release || true
    fi

    # Hedef kurulum initramfs içine OWLOS Plymouth temasını göm
    if command -v update-initramfs >/dev/null 2>&1; then
        update-initramfs -u -k all || true
    fi
'

umount -lf "$WORK_DIR/minimal-root/dev/pts" || true
umount -lf "$WORK_DIR/minimal-root/dev" || true
umount -lf "$WORK_DIR/minimal-root/proc" || true
umount -lf "$WORK_DIR/minimal-root/sys" || true

echo "[4/8] Preset katmanları hazırlanıyor (Yarı Ajantik & Tam Ajantik)..."
# 4a) minimal.standard.squashfs -> semi_agentic preset
unsquashfs -f -d "$WORK_DIR/standard-root" "$STD_SQ"
mkdir -p "$WORK_DIR/standard-root/etc/owl"
PYTHONPATH="$ROOT_DIR/src" python3 "$ROOT_DIR/packaging/subiquity/apply-preset.py" \
    --preset semi_agentic --target "$WORK_DIR/standard-root/etc/owl/defaults.toml"

# 4b) minimal.standard.owlos-full.squashfs -> ince full_agentic delta katmanı
PYTHONPATH="$ROOT_DIR/src" python3 "$ROOT_DIR/packaging/subiquity/apply-preset.py" \
    --preset full_agentic --target "$WORK_DIR/full-overlay-root/etc/owl/defaults.toml"

echo "[5/8] Live oturum ve Subiquity özelleştirmesi (minimal.standard.live.squashfs + live initrd)..."
unsquashfs -f -d "$WORK_DIR/live-root" "$LIVE_SQ"
mkdir -p "$WORK_DIR/live-root/usr/share/desktop-provision/slides"
cp "$ROOT_DIR/packaging/subiquity/whitelabel.yaml" \
   "$WORK_DIR/live-root/usr/share/desktop-provision/whitelabel.yaml"
cp "$ROOT_DIR/packaging/subiquity/slides/"*.html \
   "$WORK_DIR/live-root/usr/share/desktop-provision/slides/"
cp "$ROOT_DIR/packaging/branding/generated/owl-logo-256.png" \
   "$WORK_DIR/live-root/usr/share/desktop-provision/slides/owl-logo-256.png"
cp "$ROOT_DIR/OWL-LOGO.svg" \
   "$WORK_DIR/live-root/usr/share/desktop-provision/slides/owl-logo.svg"

# Live CD Plymouth açılış ekranı için /casper/initrd güncellemesi (overlayfs chroot)
if mount -t overlay overlay \
    -o "lowerdir=$WORK_DIR/standard-root:$WORK_DIR/minimal-root,upperdir=$WORK_DIR/live-root,workdir=$WORK_DIR/live-work" \
    "$WORK_DIR/live-merged" 2>/dev/null; then
    mount --bind /dev "$WORK_DIR/live-merged/dev"
    mount --bind /dev/pts "$WORK_DIR/live-merged/dev/pts"
    mount -t proc proc "$WORK_DIR/live-merged/proc"
    mount -t sysfs sysfs "$WORK_DIR/live-merged/sys"

    if chroot "$WORK_DIR/live-merged" /bin/bash -c 'command -v update-initramfs >/dev/null 2>&1 && update-initramfs -c -k all' 2>/dev/null; then
        NEW_INITRD="$(ls -1 "$WORK_DIR/live-merged/boot/initrd.img-"* 2>/dev/null | head -n 1 || true)"
        if [ -n "$NEW_INITRD" ] && [ -f "$NEW_INITRD" ]; then
            cp "$NEW_INITRD" "$WORK_DIR/iso/casper/initrd"
            echo "  ✔ Live /casper/initrd OWLOS Plymouth temasıyla güncellendi."
        fi
    else
        echo "  ℹ Live initrd güncellenemedi, taban /casper/initrd korundu (hedef kurulum initramfs güncellendi)."
    fi

    cleanup
fi

echo "[6/8] Squashfs katmanları yeniden paketleniyor..."
rm -f "$MIN_SQ" "$STD_SQ" "$LIVE_SQ"
mksquashfs "$WORK_DIR/minimal-root" "$MIN_SQ" -comp zstd -Xcompression-level 12 -noappend
du -sx --block-size=1 "$WORK_DIR/minimal-root" | cut -f1 > "$WORK_DIR/iso/casper/minimal.size"

mksquashfs "$WORK_DIR/standard-root" "$STD_SQ" -comp zstd -Xcompression-level 12 -noappend
du -sx --block-size=1 "$WORK_DIR/standard-root" | cut -f1 > "$WORK_DIR/iso/casper/minimal.standard.size"

FULL_SQ="$WORK_DIR/iso/casper/minimal.standard.owlos-full.squashfs"
mksquashfs "$WORK_DIR/full-overlay-root" "$FULL_SQ" -comp zstd -Xcompression-level 12 -noappend
MIN_STD_SZ="$(cat "$WORK_DIR/iso/casper/minimal.standard.size")"
echo $((MIN_STD_SZ + 65536)) > "$WORK_DIR/iso/casper/minimal.standard.owlos-full.size"

mksquashfs "$WORK_DIR/live-root" "$LIVE_SQ" -comp zstd -Xcompression-level 12 -noappend
du -sx --block-size=1 "$WORK_DIR/live-root" | cut -f1 > "$WORK_DIR/iso/casper/minimal.standard.live.size"

echo "[7/8] Subiquity install-sources.yaml, GRUB menüsü ve ISO metadata güncelleniyor..."
python3 "$ROOT_DIR/packaging/subiquity/generate-install-sources.py" \
    --casper-dir "$WORK_DIR/iso/casper" \
    --out "$WORK_DIR/iso/casper/install-sources.yaml"

cat > "$WORK_DIR/iso/.disk/info" <<'EOF'
OWLOS 26.04.1 LTS "Ubuntu OneWord Remix" - amd64
EOF

cat > "$WORK_DIR/iso/boot/grub/grub.cfg" <<'EOF'
set timeout=30

loadfont unicode

set menu_color_normal=white/black
set menu_color_highlight=black/light-gray

menuentry "Try or Install OWLOS 26.04 (Ubuntu OneWord Remix)" {
    set gfxpayload=keep
    linux  /casper/vmlinuz  --- quiet splash
    initrd /casper/initrd
}
menuentry "OWLOS 26.04 (safe graphics)" {
    set gfxpayload=keep
    linux  /casper/vmlinuz nomodeset  --- quiet splash
    initrd /casper/initrd
}
grub_platform
if [ "$grub_platform" = "efi" ]; then
menuentry 'Boot from next volume' {
    exit 1
}
menuentry 'UEFI Firmware Settings' {
    fwsetup
}
fi
EOF

(
    cd "$WORK_DIR/iso"
    find . -type f ! -name md5sum.txt ! -path "./boot/*" -print0 \
        | xargs -0 md5sum > md5sum.txt || true
)

echo "[8/8] Önyüklenebilir UEFI+BIOS OWLOS 26.04.1 ISO oluşturuluyor: $OUT_ISO"
rm -f "$OUT_ISO"
xorriso \
    -indev "$BASE_ISO" \
    -outdev "$OUT_ISO" \
    -volid "OWLOS_26_04_1" \
    -boot_image any replay \
    -update_r "$WORK_DIR/iso" / \
    -commit

echo "============================================================"
echo "✔ OWLOS 26.04.1 LTS ISO hazır!"
echo "  Dosya   : $OUT_ISO"
echo "  Subiquity: Minimum Ajan / Yarı Ajantik / Tam Ajantik + whitelabel + slaytlar"
echo "  Plymouth : owlos teması (OWL-LOGO.svg)"
echo "============================================================"
