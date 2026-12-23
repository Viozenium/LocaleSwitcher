# LocaleSwitcher

## Italiano

Questo file eseguibile consente di modificare rapidamente il formato regionale di Windows (data, ora, numeri e valuta) tra le seguenti opzioni:

1) Italiano		– it-IT
2) Giapponese	– ja-JP
3) Inglese		– en-US

Descrizione:
Si tratta di un programma Python con interfaccia grafica (GUI) che cambia il formato regionale di Windows senza la necessità di installare ulteriori pacchetti linguistici e senza riavviare il sistema.
Il cambio è immediato; alla chiusura del programma viene ripristinato automaticamente il formato che era attivo all'avvio.

Nota: in caso di crash o arresto forzato il ripristino non avviene subito. Al successivo avvio il programma se ne accorge e ripristina il formato originale alla chiusura.

Nota: non viene modificata la "lingua per i programmi non Unicode" (locale di sistema), che richiede un riavvio.

Requisiti:
Windows. Non servono permessi di amministratore: avviando il programma con un altro account verrebbe modificato il formato di quell'account.

Creazione dell'eseguibile:
```
python -m PyInstaller --onefile --windowed --icon locale_switcher/icon.ico --add-data "locale_switcher/icon.ico;locale_switcher" locale_Switcher.py
```

---

## English

This executable allows you to quickly switch the Windows regional format (date, time, numbers and currency) among the following options:

1) Italian	– it-IT
2) Japanese	– ja-JP
3) English	– en-US

Description:
This is a Python program with a graphical user interface (GUI) that changes the Windows regional format without installing additional language packs and without restarting the system.
The change is immediate; when the program is closed, the format that was active at startup is restored automatically.

Note: after a crash or forced shutdown the format is not restored right away. On the next launch the program detects this and restores the original format when closed.

Note: the "language for non-Unicode programs" (system locale), which requires a restart, is not changed.

Requirements:
Windows. Administrator privileges are not needed: running the program as another account would change that account's format instead.

Building the executable:
```
python -m PyInstaller --onefile --windowed --icon locale_switcher/icon.ico --add-data "locale_switcher/icon.ico;locale_switcher" locale_Switcher.py
```

---

## Changelog

### Italiano

**1.3.0**
- Fix: i separatori dell'interfaccia non venivano più colorati correttamente a causa dell'ordine dei cicli in `_apply_theme` (il colore del tema veniva applicato dopo, sovrascrivendoli).
- Refactor: riorganizzato il progetto secondo una struttura Separation of Concerns — il file unico `locale_Switcher.py` è stato suddiviso nel package `locale_switcher/` (`config.py`, `system.py`, `formatting.py`, `ui.py`, `app.py`); `locale_Switcher.py` resta come semplice avvio dell'applicazione, invariato ai fini della build con PyInstaller.
- Fix: alla chiusura viene ripristinato il locale attivo all'avvio, non più sempre `it-IT`.
- Fix: il locale originale viene salvato su file (`%LOCALAPPDATA%\LocaleSwitcher\stato.json`) e recuperato al riavvio dopo un crash.
- Fix: gli errori di ripristino vengono segnalati e si può riprovare; il ripristino non viene più eseguito due volte.
- Fix: viene verificato che Windows abbia davvero applicato il locale.
- Fix: messaggi di errore di PowerShell con lettere accentate, che potevano impedire la chiusura della finestra.
- Fix: mancato avvio con il locale `zh-CN`.
- Fix: la finestra non si blocca più durante il cambio.
- Rimossa la richiesta dei permessi di amministratore, non necessari.
- Aggiunta l'icona del programma.

**Precedenti**
- Riscrittura in Python dello script di cambio locale (in sostituzione della versione PowerShell/`.bat`, rimossa dal progetto).
- Versione iniziale: script PowerShell (`Locale_Switcher.ps1`) con wrapper `.bat` per l'esecuzione senza aprire la console.

### English

**1.3.0**
- Fix: UI separators were no longer colored correctly due to the loop order in `_apply_theme` (the theme background was applied afterwards, overwriting them).
- Refactor: reorganized the project following a Separation of Concerns structure — the single `locale_Switcher.py` file was split into the `locale_switcher/` package (`config.py`, `system.py`, `formatting.py`, `ui.py`, `app.py`); `locale_Switcher.py` remains a thin launcher, unchanged for the PyInstaller build.
- Fix: closing the program restores the locale that was active at startup instead of always `it-IT`.
- Fix: the original locale is saved to a file (`%LOCALAPPDATA%\LocaleSwitcher\stato.json`) and recovered on the next launch after a crash.
- Fix: restore errors are reported and can be retried; the restore no longer runs twice.
- Fix: the program checks that Windows actually applied the locale.
- Fix: PowerShell error messages with accented letters, which could prevent the window from closing.
- Fix: startup failure with the `zh-CN` locale.
- Fix: the window no longer freezes during the change.
- Removed the administrator privileges requirement, which was not needed.
- Added the program icon.

**Previous**
- Rewrote the locale-switching script in Python (replacing the PowerShell/`.bat` version, removed from the project).
- Initial version: PowerShell script (`Locale_Switcher.ps1`) with a `.bat` wrapper to run it without opening the console.