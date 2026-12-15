"""Tests for OWL-LOGO.svg branding assets, Plymouth theme, and Subiquity customization."""

from pathlib import Path
import subprocess
import sys

from owl_gnome_bridge import ai_wizard

ROOT = Path(__file__).resolve().parents[1]


def test_plymouth_theme_references_all_assets() -> None:
    ply_dir = ROOT / "packaging" / "plymouth" / "owlos"
    gen_dir = ROOT / "packaging" / "branding" / "generated"

    ply_cfg = (ply_dir / "owlos.plymouth").read_text(encoding="utf-8")
    ply_script = (ply_dir / "owlos.script").read_text(encoding="utf-8")

    assert "Name=OWLOS" in ply_cfg
    assert "/usr/share/plymouth/themes/owlos/owlos.script" in ply_cfg

    for sprite in ("owl-logo-192.png", "progress_box.png", "progress_bar.png", "entry.png", "bullet.png"):
        assert sprite in ply_script
        assert (gen_dir / sprite).exists(), f"Missing generated Plymouth sprite: {sprite}"


def test_subiquity_whitelabel_and_slides_compliance() -> None:
    wl = (ROOT / "packaging" / "subiquity" / "whitelabel.yaml").read_text(encoding="utf-8")
    assert "OWLOS (Ubuntu OneWord Remix)" in wl
    assert "#D47131" in wl
    # Section 6.1: no Circle of Friends or unauthorized plain "Ubuntu OneWord"
    assert "circle of friends" not in wl.lower()

    slides_dir = ROOT / "packaging" / "subiquity" / "slides"
    assert (slides_dir / "1-welcome.html").exists()
    assert (slides_dir / "2-gnome-extensions.html").exists()
    assert (slides_dir / "3-privacy-and-engine.html").exists()


def test_subiquity_install_sources_generator(tmp_path: Path) -> None:
    casper = tmp_path / "casper"
    casper.mkdir()
    (casper / "minimal.size").write_text("3436847104\n", encoding="utf-8")
    (casper / "minimal.standard.size").write_text("4934475776\n", encoding="utf-8")
    out_yaml = casper / "install-sources.yaml"

    res = subprocess.run(
        [
            sys.executable,
            str(ROOT / "packaging" / "subiquity" / "generate-install-sources.py"),
            "--casper-dir",
            str(casper),
            "--out",
            str(out_yaml),
        ],
        capture_output=True,
        text=True,
    )
    assert res.returncode == 0, res.stderr
    text = out_yaml.read_text(encoding="utf-8")
    assert "OWLOS — Minimum Ajan" in text
    assert "OWLOS — Yarı Ajantik" in text
    assert "OWLOS — Tam Ajantik" in text
    assert "minimal.standard.owlos-full.squashfs" in text


def test_ai_wizard_and_packaging_scripts() -> None:
    assert hasattr(ai_wizard, "OwlAiSetupApp")
    for script in (
        ROOT / "packaging" / "deb" / "build-deb.sh",
        ROOT / "packaging" / "iso" / "build-owlos-iso.sh",
    ):
        res = subprocess.run(["bash", "-n", str(script)], capture_output=True, text=True)
        assert res.returncode == 0, f"{script}: {res.stderr}"
