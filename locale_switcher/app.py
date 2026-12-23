import tkinter as tk
from tkinter import messagebox

from . import __app_name__
from .session import LocaleSession
from .ui import LocaleSwitcher

# --------------------------------------------------------
# Entry point


def main():
    session = LocaleSession()
    try:
        da_recuperare = session.start()
    except RuntimeError as e:
        _root = tk.Tk()
        _root.withdraw()
        messagebox.showerror(__app_name__, str(e))
        _root.destroy()
        return

    app = LocaleSwitcher(session)
    if da_recuperare:
        app.after(100, app.show_recovery_notice)

    try:
        app.mainloop()
    except BaseException:
        # Ripristino in caso di uscita anomala
        session.restore()
        raise
