# Repository Guidelines

## Project Structure & Module Organization
- `backend/` hosts the FastAPI service; start from `backend/main.py` and keep shared parsing utilities in `backend/parsers/`.
- `flutter_app/` contains the Flutter client; widgets and state live in `lib/`, Linux desktop scaffolding in `linux/`, and smoke tests in `test/`.
- `test/` provides PDF fixtures plus manual parser scripts—run them from this directory so relative paths resolve.
- `start_all.sh` is the quickest way to boot both tiers; it expects the Python virtualenv at `venv/` to exist.

## Build, Test, and Development Commands
- `python -m venv venv && source venv/bin/activate` to (re)create and activate the backend environment.
- `pip install -r backend/requirements.txt` syncs backend dependencies; rerun after parser additions.
- `uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000` launches the API with autoreload for iterative work.
- `cd flutter_app && flutter pub get` prepares Dart packages, and `flutter run -d linux` starts the desktop shell.
- `./start_all.sh` clears stale uvicorn instances, boots the API, then runs the Flutter client.
- `cd flutter_app && flutter test` executes the existing widget smoke test; add more cases as features expand.

## Coding Style & Naming Conventions
- Follow PEP 8 for backend code: 4-space indents, snake_case functions/modules, PascalCase classes, and explicit type hints on FastAPI responses.
- Keep parser helpers side-effect free and document assumptions with concise docstrings; prefer explicit imports from `parsers`.
- In Dart, honor the lints defined in `analysis_options.yaml`; run `flutter analyze` and `dart format lib test` before submitting.
- Name Flutter files with `snake_case.dart` and widgets with `PascalCase` for clarity.

## Testing Guidelines
- Use the scripts in `test/` for quick parser checks (`python test/contents_analyzer.py`), ensuring the bundled PDF fixture remains alongside them.
- Formalize backend coverage with focused `pytest` cases under `test/` when you add parsing logic or new response models; validate unhappy-path PDFs.
- Frontend work must keep `flutter test` green and should add widget or integration tests that exercise new interactions or platform channels.

## Commit & Pull Request Guidelines
- With no existing history, start each commit subject in the imperative mood (e.g., “Add enhanced parser logging”) and keep the summary under 72 characters.
- Group backend and Flutter changes in separate paragraphs and reference related issues (`Refs: #123`).
- Pull requests should describe API/UI impact, note any new commands or migrations, include test command output snippets, and attach screenshots for visual updates.
