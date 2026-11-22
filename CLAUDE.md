# CLAUDE.md

## Project
Nummos is a desktop invoicing application built with Python and PySide6.
- Data: SQLite through SQLAlchemy (`database/`). The database file lives in the user's `AppData/Local/Nummos` folder, never inside the repo.
- Validation: Pydantic schemas (`validation/`).
- Business logic and routing: `src/`.
- UI: PySide6 widgets and pages (`front/`).
- PDF export: ReportLab (`src/export_pdf/`).
- Packaging: PyInstaller (`nummos.spec`) and Inno Setup (`installer.iss`).

This is a study and portfolio project. The owner (Jose) is learning, so clarity matters more than cleverness.

## Git: read-only
- Never run commands that change the repository or the working tree through git: `add`, `commit`, `rebase`, `reset`, `checkout`, `switch`, `stash`, `merge`, `cherry-pick`, `rm`, `restore`, `tag`, `push`, `pull`, `filter-repo`.
- Allowed: `status`, `diff`, `log`, `show`, `blame`, `grep`.
- When a task needs git, write the commands in the chat and let Jose run them.

## Language
- Code, identifiers, comments, docstrings, commit message suggestions and documentation: English.
- Conversation with Jose: Spanish.
- User-facing UI text stays in Spanish and lives in `front/assets/texts.py`.

## Code style
- Match the existing style and structure of the file you are editing.
- Keep changes small and focused on the task. No unrelated refactors or renames.
- Add type hints to new or changed functions.
- Comments only where the reason is not obvious from the code. Do not write comments that describe the edit itself ("changed", "fixed", "updated", "as requested", "new:"), and never mention an assistant, AI or Claude in code, comments, docstrings or files.
- No emojis, decorative banners or separator comments.
- Do not create files that were not asked for (notes, extra READMEs, helper scripts, test files).
- Do not add dependencies without asking. If one is approved, add it to `requirements.txt`.
- Never hardcode client-specific data (company name, logo, contact details). It must come from settings.

## Architecture
- Keep the areas independent (`database/`, `validation/`, `src/`, `front/`) with direct, simple connections between them.
- No internal APIs or extra abstraction layers: that would be over-engineering for this project.
- If one area fails, the others should keep working.

## Do not touch
`.env`, `*.db`, `venv/`, `build/`, `dist/`, `Output/`.

## Known issues (do not extend these patterns)
- Passwords are hashed with plain SHA-256. Planned: argon2 with rehash on login.
- Login is disabled and `User` is a temporary stub.
- No real test suite yet. Planned: pytest.

## Workflow
1. Before editing, explain the plan briefly in Spanish.
2. One task at a time, sized to fit one commit.
3. After editing, list each changed file with what changed and why, so Jose can review the diff.
4. Suggest a commit message: English, imperative mood, title of 50 characters or fewer, optional body explaining why.
5. Run the app with `python main.py` inside the venv.

## Learning
Jose must be able to explain every change in an interview. Prefer simple, readable solutions. When you use a pattern that is not obvious, explain it in the chat, not in the code.
