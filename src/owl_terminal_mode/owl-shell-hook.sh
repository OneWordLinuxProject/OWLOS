#!/usr/bin/env bash
# OWLOS Mevcut Terminal Entegrasyonu (GNOME Terminal / Ptyxis — Bash & Zsh)
# Kullanım: source /path/to/owl-shell-hook.sh
#   - `owl`           -> Mevcut terminal içinde AI Modu'na geçer
#   - `owl Firefox kur` -> Tek seferlik doğal dil komutu
#   - Hatalı komutlarda otomatik 💡 İpucu gösterir (`owl-fix` ile Çözüm)

_owl_runtime_dir() {
    if [ -n "${OWL_RUNTIME_DIR:-}" ]; then
        printf '%s' "$OWL_RUNTIME_DIR"
    elif [ -n "${XDG_RUNTIME_DIR:-}" ]; then
        printf '%s/owl' "$XDG_RUNTIME_DIR"
    else
        printf '/tmp/owl-%s' "$(id -u)"
    fi
}

_owl_record_error() {
    local exit_code="$?"
    if [ "$exit_code" -eq 0 ]; then
        return 0
    fi

    local last_cmd=""
    if [ -n "${BASH_VERSION:-}" ]; then
        last_cmd="$(HISTTIMEFORMAT= history 1 | sed 's/^[ ]*[0-9]\+[ ]*//')"
    elif [ -n "${ZSH_VERSION:-}" ]; then
        last_cmd="$(fc -ln -1 2>/dev/null)"
    fi

    case "$last_cmd" in
        owl*|*owl_terminal_mode*) return "$exit_code" ;;
    esac

    local rdir
    rdir="$(_owl_runtime_dir)"
    mkdir -p "$rdir"
    chmod 700 "$rdir" 2>/dev/null || true

    python3 - "$rdir/last_error.json" "$exit_code" "$last_cmd" <<'PY' 2>/dev/null || true
import json, sys, time
path, code, cmd = sys.argv[1], int(sys.argv[2]), sys.argv[3]
with open(path, "w", encoding="utf-8") as fh:
    json.dump({"command": cmd, "exit_code": code, "stderr": "", "timestamp": time.time()}, fh, ensure_ascii=False)
PY

    printf '\033[1;33m💡 [OWL İpucu]\033[0m Komut hata verdi (kod: %s). Hata ayrıntısı ve Çözüm için: \033[1mowl-fix\033[0m\n' "$exit_code" >&2
    return "$exit_code"
}

if [ -n "${BASH_VERSION:-}" ]; then
    case "${PROMPT_COMMAND:-}" in
        *_owl_record_error*) ;;
        "") PROMPT_COMMAND="_owl_record_error" ;;
        *) PROMPT_COMMAND="_owl_record_error; $PROMPT_COMMAND" ;;
    esac
elif [ -n "${ZSH_VERSION:-}" ]; then
    autoload -Uz add-zsh-hook 2>/dev/null || true
    add-zsh-hook precmd _owl_record_error 2>/dev/null || true
fi
