import json
import os
import threading
from pathlib import Path

from .system import get_current_locale, is_valid_code, same_locale, set_locale_cmd

# --------------------------------------------------------
# Sessione e ripristino del locale originale

STATE_FILE = (
    Path(os.environ.get("LOCALAPPDATA") or Path.home())
    / "LocaleSwitcher"
    / "stato.json"
)


class LocaleSession:

    def __init__(self):
        self.locale_originale: str = ""
        self._impostati: list[str] = []
        self._lock = threading.Lock()

    @property
    def needs_restore(self) -> bool:
        return bool(self._impostati)

    # Restituisce True se una sessione precedente non ha ripristinato il locale
    def start(self) -> bool:
        attuale = get_current_locale()
        salvato = self._load_state()
        if salvato:
            originale, impostati = salvato
            if any(same_locale(attuale, code) for code in impostati):
                self.locale_originale = originale
                self._impostati = impostati
                return True

        self._delete_state()
        self.locale_originale = attuale
        return False

    def set_locale(self, code: str) -> None:
        with self._lock:
            if same_locale(code, self.locale_originale):
                set_locale_cmd(self.locale_originale)
                self._forget()
                return

            if code not in self._impostati:
                self._impostati.append(code)
            self._save_state()
            set_locale_cmd(code)

    def restore(self) -> None:
        with self._lock:
            if not self._impostati:
                return
            if not same_locale(get_current_locale(), self.locale_originale):
                set_locale_cmd(self.locale_originale)
            self._forget()

    # --------------------------------------------------
    # Stato su file

    def _forget(self) -> None:
        self._impostati = []
        self._delete_state()

    def _save_state(self) -> None:
        dati = {"originale": self.locale_originale, "impostati": self._impostati}
        temporaneo = STATE_FILE.with_suffix(".tmp")
        try:
            STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
            temporaneo.write_text(json.dumps(dati), encoding="utf-8")
            os.replace(temporaneo, STATE_FILE)
        except OSError as e:
            raise RuntimeError(
                f"Locale non modificato: impossibile salvare quello originale ({e})."
            ) from e

    @staticmethod
    def _load_state() -> tuple[str, list[str]] | None:
        try:
            dati = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            originale, impostati = dati["originale"], dati["impostati"]
        except (OSError, ValueError, KeyError, TypeError):
            return None
        if not isinstance(impostati, list):
            return None
        if not all(is_valid_code(code) for code in [originale, *impostati]):
            return None
        return originale, impostati

    @staticmethod
    def _delete_state() -> None:
        try:
            STATE_FILE.unlink(missing_ok=True)
        except OSError:
            pass
