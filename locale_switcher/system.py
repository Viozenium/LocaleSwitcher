import os
import re
import subprocess
import winreg

# --------------------------------------------------------
# Funzioni di sistema

POWERSHELL = os.path.join(
    os.environ.get("SystemRoot", r"C:\Windows"),
    "System32", "WindowsPowerShell", "v1.0", "powershell.exe",
)
TIMEOUT_COMANDO = 30


def is_valid_code(code: object) -> bool:
    return isinstance(code, str) and bool(
        re.fullmatch(r"[A-Za-z0-9]+(?:[-_][A-Za-z0-9]+)*", code)
    )


def same_locale(a: str, b: str) -> bool:
    return a.casefold() == b.casefold()


def run_command(cmd_list: list[str]) -> str:
    try:
        result = subprocess.run(
            cmd_list,
            capture_output=True,
            # Codepage usata da PowerShell
            encoding="oem",
            errors="replace",
            check=True,
            timeout=TIMEOUT_COMANDO,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        raise RuntimeError(e.stderr.strip() or "Comando fallito senza output.") from e
    except subprocess.TimeoutExpired as e:
        raise RuntimeError(
            f"Il comando non ha risposto entro {TIMEOUT_COMANDO} secondi."
        ) from e
    except Exception as e:
        raise RuntimeError(str(e)) from e


def get_current_locale() -> str:
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, r"Control Panel\International"
        ) as key:
            code, _ = winreg.QueryValueEx(key, "LocaleName")
    except OSError as e:
        raise RuntimeError(f"Impossibile leggere il locale attuale: {e}") from e
    if not is_valid_code(code):
        raise RuntimeError(f"Locale attuale non riconosciuto: {code!r}")
    return code


def set_locale_cmd(code: str) -> None:
    if not is_valid_code(code):
        raise RuntimeError(f"Codice locale non valido: {code!r}")

    run_command([
        POWERSHELL, "-NoProfile", "-NonInteractive",
        "-Command", f"Set-Culture -CultureInfo {code}",
    ])

    # Set-Culture non segnala se Windows rifiuta la modifica
    attuale = get_current_locale()
    if not same_locale(attuale, code):
        raise RuntimeError(
            f"Windows non ha applicato il locale {code}: è ancora attivo {attuale}."
        )
