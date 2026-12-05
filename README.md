# Nummos

Nummos is a Windows desktop application for small businesses in Spain. It manages clients, products and jobs, issues delivery notes and invoices, and exports invoices to PDF.

<!-- screenshot: main window with the sidebar open -->

<!-- gif: delivery note -> invoice -> PDF -->

## About

Nummos started as a tool for a real small business that needed to issue invoices without a subscription service. This repository is the study and portfolio version: it is a work in progress and is not intended for production use.

The user interface is in Spanish, and the invoicing rules follow the Spanish market (IVA, NIF, autonomous communities).

## Features

- Create and manage clients, products and jobs.
- Issue delivery notes (albaranes) and group several of them into one.
- Generate invoices with an automatic invoice number, IVA, discount and payment method.
- Export invoices to PDF, print them, or open an email draft for the client.
- Generate a monthly report and search across records.
- Keep a history of the operations made in the application.
- Light and dark themes, and default values for IVA, discount and due date.

<!-- screenshot: invoice list -->

<!-- screenshot: generated invoice PDF -->

## Tech stack

| Area | Technology |
|---|---|
| Language | Python |
| UI | PySide6 (Qt for Python) |
| Database | SQLite through SQLAlchemy |
| Validation | Pydantic |
| PDF export | ReportLab |
| Packaging | PyInstaller and Inno Setup |

## Architecture

The code is split into four areas that stay independent of each other:

- `front/`: PySide6 widgets and pages.
- `src/`: business logic and the message router.
- `database/`: SQLAlchemy models, engine and sessions.
- `validation/`: Pydantic schemas for the data going in and out.

The UI does not call the database directly. A page sends a `Message` to a `Router` (a Qt `QObject` with signals), and the managers in `src/` listen to those signals and run the matching operation. This keeps the pages simple and lets each area be changed on its own.

## Getting started

Requirements:

- Windows 10 or 11.
- Python 3.12 or 3.13. Newer versions may fail to install the dependencies because some packages do not publish wheels for them yet.

Clone the repository and create a virtual environment:

```bash
git clone https://github.com/pepecodereparamas-dev/Nummos
cd Nummos
python -m venv venv
```

Activate it:

```powershell
# PowerShell
.\venv\Scripts\Activate.ps1
```

```bash
# Git Bash
source venv/Scripts/activate
```

Install the dependencies and run the application:

```bash
python -m pip install -r requirements.txt
python main.py
```

The first time you run it, Nummos asks for your company data. The database is created in `%LOCALAPPDATA%\Nummos\nummos.db`, outside the repository.

## Building the installer

Build the application folder with PyInstaller:

```bash
pyinstaller nummos.spec
```

This creates `dist/Nummos/`. Then open `installer.iss` with [Inno Setup](https://jrsoftware.org/isinfo.php) and compile it. The installer is written to `Output/`.

The application is built in one-folder mode, so the Qt libraries stay as separate files next to the executable.

## Known limitations and roadmap

- Money amounts are stored as `float`. Migrating them to `Decimal` is planned.
- Passwords are hashed with plain SHA-256. Migrating to argon2 with rehash on login is planned.
- Login is disabled and `User` is a temporary stub.
- There is no automated test suite yet. Adding pytest is planned.
- Windows only: the database path depends on `LOCALAPPDATA`.
- The interface is available in Spanish only.
- Invoice number depends on the database id and the date. Consecutive numbering per series and year is planned.

## Working with AI

I use Claude Code as a coding assistant while learning. The rules it follows in this repository are in [CLAUDE.md](CLAUDE.md): it cannot change git history, it must explain its plan before editing, and every change has to be one I can explain myself.

## License

Nummos is released under the MIT License. See [LICENSE](LICENSE).
