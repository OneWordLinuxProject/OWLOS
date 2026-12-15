#!/usr/bin/env python3
"""Apply OWLOS AI preset chosen during Subiquity / Ubuntu Desktop installation."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.append("/usr/lib/python3/dist-packages")
from owl_common.config import OwlConfig, save_config


def main() -> None:
    parser = argparse.ArgumentParser(description="Apply OWLOS Subiquity AI preset")
    parser.add_argument(
        "--preset",
        choices=["full_agentic", "semi_agentic", "minimal_agent"],
        default="minimal_agent",
    )
    parser.add_argument(
        "--target",
        default="/etc/owl/defaults.toml",
        help="Target configuration file path",
    )
    args = parser.parse_args()

    cfg = OwlConfig()
    cfg.apply_preset(args.preset)
    out = save_config(cfg, Path(args.target))
    print(f"[OWLOS] Applied preset '{args.preset}' to {out}")


if __name__ == "__main__":
    main()
