"""Tiered security and command risk classification for OWLOS."""

from __future__ import annotations

from enum import Enum
import shlex


class RiskTier(str, Enum):
    """Graduated risk levels for AI-triggered operations."""

    READ_ONLY = "read_only"
    MUTATING = "mutating"
    SUDO_REQUIRED = "sudo_required"


_SUDO_BINARIES = {"sudo", "pkexec", "doas", "su"}

_SAFE_READ_ONLY_BINARIES = {
    "ls",
    "pwd",
    "whoami",
    "id",
    "uname",
    "date",
    "uptime",
    "df",
    "du",
    "free",
    "cat",
    "head",
    "tail",
    "wc",
    "grep",
    "rg",
    "find",
    "which",
    "whereis",
    "ps",
    "env",
    "echo",
    "printf",
    "stat",
    "file",
    "lsb_release",
    "hostnamectl",
    "apt-cache",
}

_DANGEROUS_SHELL_TOKENS = {">", ">>", "|", ";", "&&", "||", "`", "$("}


def requires_approval(tier: RiskTier) -> bool:
    """Read-only runs automatically; mutating and sudo always require user approval."""
    return tier in (RiskTier.MUTATING, RiskTier.SUDO_REQUIRED)


def requires_password(tier: RiskTier) -> bool:
    """Only sudo-required actions prompt for the user's password via askpass bridge."""
    return tier == RiskTier.SUDO_REQUIRED


def classify_shell_command(command: str) -> RiskTier:
    """Conservatively classify a shell command into a RiskTier."""
    stripped = command.strip()
    if not stripped:
        return RiskTier.READ_ONLY

    # Quick check for sudo/privilege escalation anywhere in a compound command
    try:
        tokens = shlex.split(stripped)
    except ValueError:
        return RiskTier.MUTATING

    if not tokens:
        return RiskTier.READ_ONLY

    if any(tok in _SUDO_BINARIES for tok in tokens):
        return RiskTier.SUDO_REQUIRED

    first = tokens[0]
    if first in {"apt", "apt-get", "dpkg"}:
        sub = tokens[1] if len(tokens) > 1 else ""
        if sub in {"search", "show", "policy", "list", "--list", "-l"}:
            return RiskTier.READ_ONLY
        return RiskTier.SUDO_REQUIRED

    if first == "systemctl":
        sub = tokens[1] if len(tokens) > 1 else ""
        if sub in {"status", "is-active", "is-enabled", "list-units"}:
            return RiskTier.READ_ONLY
        if "--user" in tokens:
            return RiskTier.MUTATING
        return RiskTier.SUDO_REQUIRED

    if first == "gsettings":
        sub = tokens[1] if len(tokens) > 1 else ""
        if sub in {"get", "list-schemas", "list-keys", "describe"}:
            return RiskTier.READ_ONLY
        return RiskTier.MUTATING

    # Shell metacharacters / redirections are conservatively treated as mutating
    if any(tok in stripped for tok in _DANGEROUS_SHELL_TOKENS):
        return RiskTier.MUTATING

    if first in _SAFE_READ_ONLY_BINARIES:
        return RiskTier.READ_ONLY

    return RiskTier.MUTATING
