# Contributing

Thank you for considering contributing to this project!

## Getting Started

1. **Fork** the repository and clone your fork
2. **Create a branch** for your change:
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Set up the environment** — pick one:

   **Local (Conda)**
   ```bash
   conda create -n chat-bot python=3.10
   conda activate chat-bot
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

   **Docker**
   ```bash
   docker-compose up --build
   ```

4. **Run tests** before making changes:
   ```bash
   pytest tests/controllers/ tests/ingest/ -v
   ```

## Making Changes

- Keep changes focused — one feature or fix per pull request
- Add tests for any new behavior in the matching subdirectory:
  - `tests/controllers/` for API endpoint changes
  - `tests/ingest/` for ingestion pipeline changes
- Run the full test suite before opening a PR — all 39 tests must pass
- Do not commit `.env` or any file containing API keys

## Pull Request Guidelines

- Give the PR a clear title and description explaining **what** changed and **why**
- Reference any related issues with `Closes #issue-number`
- Keep the PR diff small and reviewable — open an issue first for large changes

## Good First Contributions

- Add support for a new LLM provider in [utils/llm_adapter.py](utils/llm_adapter.py)
- Add a new document loader (DOCX, TXT) in [ingest/](ingest/)
- Improve test coverage
- Add Guardrails or RAGAS evaluation (see [TODO in README](README.md#-todo-roadmap))

## Reporting Issues

Please open a GitHub issue with:
- A clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Python version and OS

## Questions

Open a GitHub Discussion or reach out at **hasanalitech@gmail.com**.
