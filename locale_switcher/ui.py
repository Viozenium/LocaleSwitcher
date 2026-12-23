import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from . import __app_name__, __version__
from .config import LOCALI, THEMES
from .formatting import build_preview
from .session import LocaleSession
from .system import get_current_locale

# --------------------------------------------------------
# Classe principale

FONT = "Segoe UI"
ICONA = Path(__file__).with_name("icon.ico")

class LocaleSwitcher(tk.Tk):

    def __init__(self, session: LocaleSession):
        super().__init__()
        self.session = session
        self.locali: list[dict] = LOCALI
        self._occupato = False
        self._chiusura_richiesta = False
        self._dark_mode = True
        self._theme = THEMES["dark"]

        self.title(__app_name__)
        self.resizable(False, False)
        self._set_icon()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self._build_ui()
        self._apply_theme()
        self._refresh_status()

    def _set_icon(self):
        try:
            self.iconbitmap(str(ICONA))
        except tk.TclError:
            pass

    # --------------------------------------------------
    # UI

    def _build_ui(self):
        self._root_frame = tk.Frame(self, padx=18, pady=14)
        self._root_frame.pack(fill="both", expand=True)

        # --------------------------------------------------------
        # Intestazione
        
        top = tk.Frame(self._root_frame)
        top.pack(fill="x")

        self._lbl_title = tk.Label(
            top, text=f"  {__app_name__}", font=(FONT, 12, "bold")
        )
        self._lbl_title.pack(side="left")

        self._btn_theme = tk.Button(
            top,
            text="☀",
            width=3,
            relief="flat",
            cursor="hand2",
            command=self._toggle_theme,
        )
        self._btn_theme.pack(side="right")

        self._sep1 = tk.Frame(self._root_frame, height=1)
        self._sep1.pack(fill="x", pady=8)

        # --------------------------------------------------------
        # Stato corrente
        
        status = tk.Frame(self._root_frame)
        status.pack(fill="x")

        self._lbl_stato = tk.Label(status, text="Locale attivo:", font=(FONT, 9))
        self._lbl_stato.pack(side="left")

        self._lbl_current = tk.Label(status, text="…", font=(FONT, 9, "bold"))
        self._lbl_current.pack(side="left", padx=6)

        self._lbl_preview = tk.Label(self._root_frame, text="", font=(FONT, 8))
        self._lbl_preview.pack(anchor="w", pady=(2, 6))

        self._sep2 = tk.Frame(self._root_frame, height=1)
        self._sep2.pack(fill="x", pady=6)

        # --------------------------------------------------------
        # Pulsanti locali
        
        self._lbl_sel = tk.Label(
            self._root_frame, text="Seleziona locale:", font=(FONT, 9)
        )
        self._lbl_sel.pack(anchor="w", pady=(0, 4))

        self._locale_buttons: list[tk.Button] = []
        for entry in self.locali:
            nome = entry.get("nome", entry["codice"])
            codice = entry["codice"]
            btn = tk.Button(
                self._root_frame,
                text=f"{nome}  ({codice})",
                width=30,
                relief="flat",
                cursor="hand2",
                command=lambda c=codice: self._on_set_locale(c),
            )
            btn.pack(pady=2, fill="x")
            self._locale_buttons.append(btn)

        self._sep3 = tk.Frame(self._root_frame, height=1)
        self._sep3.pack(fill="x", pady=8)

        # --------------------------------------------------------
        # Piede
        
        foot = tk.Frame(self._root_frame)
        foot.pack(fill="x")

        self._lbl_ver = tk.Label(foot, text=f"v{__version__}", font=(FONT, 7))
        self._lbl_ver.pack(side="left")

        self._btn_exit = tk.Button(
            foot,
            text="Esci",
            width=10,
            relief="flat",
            cursor="hand2",
            command=self._on_close,
        )
        self._btn_exit.pack(side="right")

    # --------------------------------------------------
    # Tema

    def _apply_theme(self):
        t = self._theme
        self.configure(bg=t["bg"])
        self._root_frame.configure(bg=t["bg"])

        for w in (self._lbl_title, self._lbl_stato, self._lbl_sel, self._lbl_ver):
            w.configure(bg=t["bg"], fg=t["fg"])

        self._lbl_current.configure(bg=t["bg"], fg=t["accent"])
        self._lbl_preview.configure(bg=t["bg"], fg=t["fg_dim"])

        for frame in self._root_frame.winfo_children():
            if isinstance(frame, tk.Frame):
                frame.configure(bg=t["bg"])

        for sep in (self._sep1, self._sep2, self._sep3):
            sep.configure(bg=t["sep"])

        for btn in self._locale_buttons:
            btn.configure(
                bg=t["btn_bg"],
                fg=t["fg"],
                activebackground=t["btn_active"],
                activeforeground=t["fg"],
                disabledforeground=t["fg_dim"],
            )

        for btn in (self._btn_theme, self._btn_exit):
            btn.configure(
                bg=t["btn_bg"],
                fg=t["fg"],
                activebackground=t["btn_active"],
                activeforeground=t["fg"],
                disabledforeground=t["fg_dim"],
            )

    def _toggle_theme(self):
        self._dark_mode = not self._dark_mode
        self._theme = THEMES["dark" if self._dark_mode else "light"]
        self._btn_theme.config(text="☀" if self._dark_mode else "🌙")
        self._apply_theme()

    # --------------------------------------------------
    # Stato / anteprima

    def _refresh_status(self):
        try:
            shown = get_current_locale()
        except RuntimeError:
            shown = "Sconosciuto"
        self._lbl_current.config(text=shown)
        self._lbl_preview.config(text=build_preview(shown))

    def show_recovery_notice(self):
        messagebox.showinfo(
            __app_name__,
            "Il locale attivo era stato impostato da una sessione di "
            f"{__app_name__} che non lo ha ripristinato.\n\n"
            f"Alla chiusura verrà ripristinato {self.session.locale_originale}.",
        )

    # --------------------------------------------------
    # Operazioni in background

    def _run_in_background(self, testo: str, lavoro, al_termine):
        self._set_busy(True)
        self._lbl_current.config(text=testo)
        esito: queue.Queue = queue.Queue()

        def worker():
            try:
                lavoro()
            except Exception as e:
                esito.put(e)
            else:
                esito.put(None)

        threading.Thread(target=worker).start()
        self._poll(esito, al_termine)

    def _poll(self, esito: queue.Queue, al_termine):
        try:
            errore = esito.get_nowait()
        except queue.Empty:
            self.after(50, self._poll, esito, al_termine)
            return
        self._set_busy(False)
        self._refresh_status()
        al_termine(errore)

    def _set_busy(self, busy: bool):
        self._occupato = busy
        for btn in (*self._locale_buttons, self._btn_exit):
            btn.config(state="disabled" if busy else "normal")

    # --------------------------------------------------
    # Cambio locale

    def _on_set_locale(self, code: str):
        self._run_in_background(
            "Applicazione…",
            lambda: self.session.set_locale(code),
            lambda errore: self._after_set_locale(code, errore),
        )

    def _after_set_locale(self, code: str, errore: Exception | None):
        if self._chiusura_richiesta:
            self._on_close()
        elif errore:
            messagebox.showerror("Errore", str(errore))
        else:
            messagebox.showinfo("Successo", f"Locale impostato: {code}")

    # --------------------------------------------------
    # Chiusura e ripristino

    def _on_close(self):
        if self._occupato:
            self._chiusura_richiesta = True
            return
        if not self.session.needs_restore:
            self.destroy()
            return
        self._run_in_background(
            "Ripristino…", self.session.restore, self._after_restore
        )

    def _after_restore(self, errore: Exception | None):
        if errore and messagebox.askretrycancel(
            "Ripristino non riuscito",
            f"Impossibile ripristinare {self.session.locale_originale}:\n{errore}\n\n"
            "Premi Annulla per chiudere comunque: il ripristino verrà "
            f"riproposto al prossimo avvio di {__app_name__}.",
        ):
            self._on_close()
        else:
            self.destroy()
