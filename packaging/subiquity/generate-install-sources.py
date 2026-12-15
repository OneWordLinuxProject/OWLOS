#!/usr/bin/env python3
"""Customize Ubuntu 26.04.1 /casper/install-sources.yaml for OWLOS AI Presets.

Zero external dependencies (updates the structured YAML safely without requiring PyYAML
on the host, while preserving Ubuntu's exact fsimage-layered IDs, preinstalled_langs,
and enhanced-secureboot variations).
"""

from __future__ import annotations

import argparse
from pathlib import Path


def build_owlos_install_sources(
    minimal_size: int,
    standard_size: int,
    full_size: int,
    minimal_esb_size: int | None = None,
    standard_esb_size: int | None = None,
    kernel_default: str = "linux-generic-hwe-24.04",
) -> str:
    """Render Ubuntu 26.04.1 Subiquity install-sources.yaml (version 2) with OWLOS AI Presets.

    Default is 'Minimum Ajan' (Section 6.5 opt-in privacy compliance).
    """
    m_esb = minimal_esb_size or minimal_size
    s_esb = standard_esb_size or standard_size

    langs_block = "\n".join(
        f"  - {lang}" for lang in ("de", "en", "es", "fr", "it", "pt", "ru", "zh", "''")
    )

    return f"""kernel:
  default: {kernel_default}
sources:
- default: true
  description:
    en: Minimal Ubuntu 26.04 LTS with OWLOS Minimum Agent preset (privacy-first, opt-in local AI helpers).
    tr: Gizlilik öncelikli OWLOS Minimum Ajan preset'i (yerel ve isteğe bağlı temel AI yardımcıları).
  id: ubuntu-desktop-minimal
  locale_support: langpack
  name:
    en: OWLOS — Minimum Ajan (Gizlilik Öncelikli)
    tr: OWLOS — Minimum Ajan (Gizlilik Öncelikli)
  path: minimal.squashfs
  preinstalled_langs:
{langs_block}
  size: {minimal_size}
  type: fsimage-layered
  variant: desktop
  variations:
    minimal:
      path: minimal.squashfs
      size: {minimal_size}
    minimal-enhanced-secureboot:
      path: minimal.enhanced-secureboot.squashfs
      size: {m_esb}
      snapd_system_label: enhanced-secureboot-desktop
- default: false
  description:
    en: Full Ubuntu 26.04 LTS GNOME Desktop with OWLOS Semi-Agentic preset (Nautilus, Settings & Terminal AI extensions + owl-mcpd).
    tr: Önerilen OWLOS Yarı Ajantik deneyimi (Dosyalar, Ayarlar, Terminal AI eklentileri + owl-mcpd + kademeli onay).
  id: ubuntu-desktop
  locale_support: langpack
  name:
    en: OWLOS — Yarı Ajantik (Önerilen)
    tr: OWLOS — Yarı Ajantik (Önerilen)
  path: minimal.standard.squashfs
  preinstalled_langs:
{langs_block}
  size: {standard_size}
  type: fsimage-layered
  variant: desktop
  variations:
    enhanced-secureboot:
      path: minimal.standard.enhanced-secureboot.squashfs
      size: {s_esb}
      snapd_system_label: enhanced-secureboot-desktop
    standard:
      path: minimal.standard.squashfs
      size: {standard_size}
- default: false
  description:
    en: Full Ubuntu 26.04 LTS GNOME Desktop with OWLOS Full Agentic preset (all native GNOME AI modules enabled).
    tr: Tüm OWLOS yerel GNOME AI modüllerinin açık olduğu Tam Ajantik masaüstü deneyimi.
  id: owlos-full-agentic
  locale_support: langpack
  name:
    en: OWLOS — Tam Ajantik
    tr: OWLOS — Tam Ajantik
  path: minimal.standard.owlos-full.squashfs
  preinstalled_langs: []
  size: {full_size}
  type: fsimage-layered
  variant: desktop
version: 2
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate OWLOS Subiquity install-sources.yaml")
    parser.add_argument("--casper-dir", required=True, help="ISO casper directory path")
    parser.add_argument("--out", required=True, help="Output install-sources.yaml path")
    args = parser.parse_args()

    casper = Path(args.casper_dir)

    def _read_size(stem: str, fallback: int) -> int:
        size_file = casper / f"{stem}.size"
        if size_file.exists():
            try:
                return int(size_file.read_text(encoding="utf-8").strip())
            except ValueError:
                pass
        sq = casper / f"{stem}.squashfs"
        if sq.exists():
            return sq.stat().st_size * 3
        return fallback

    min_sz = _read_size("minimal", 3436847104)
    std_sz = _read_size("minimal.standard", 4934475776)
    full_sz = _read_size("minimal.standard.owlos-full", std_sz + 1048576)
    min_esb_sz = _read_size("minimal.enhanced-secureboot", min_sz)
    std_esb_sz = _read_size("minimal.standard.enhanced-secureboot", std_sz)

    # Preserve original kernel default if present in existing install-sources.yaml
    kernel_default = "linux-generic-hwe-24.04"
    existing = casper / "install-sources.yaml"
    if existing.exists():
        for line in existing.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip().startswith("default:") and "linux-" in line:
                kernel_default = line.split(":", 1)[1].strip()
                break

    yaml_text = build_owlos_install_sources(
        minimal_size=min_sz,
        standard_size=std_sz,
        full_size=full_sz,
        minimal_esb_size=min_esb_sz,
        standard_esb_size=std_esb_sz,
        kernel_default=kernel_default,
    )
    out_path = Path(args.out)
    out_path.write_text(yaml_text, encoding="utf-8")
    print(f"[OWLOS Subiquity] Wrote {out_path}")


if __name__ == "__main__":
    main()
