# Contributing to pmax-audit-cli

Thanks for your interest in contributing! This guide covers development setup, how to add new audit checks, and PR guidelines.

## Development Setup

1. **Fork and clone** the repository:

   ```bash
   git clone https://github.com/YOUR_USERNAME/pmax-audit-cli.git
   cd pmax-audit-cli
   ```

2. **Create a virtual environment** and install dev dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -e ".[dev]"
   ```

3. **Run the test suite** (all tests use mocked API calls — no credentials needed):

   ```bash
   pytest -v
   ```

4. **Run the linter**:

   ```bash
   ruff check pmax_audit/ tests/
   ```

## Adding a New Audit Check

To add a new check to an existing audit dimension:

1. **Add the check logic** in the appropriate audit module under `pmax_audit/audits/`.
   - Each check should return `AuditFinding` objects with a unique `rule_id` (e.g., `CHECK_AG_008`).
   - Include a `recommendation` — this is what the user sees when something fails.

2. **Write tests** in the corresponding `tests/test_*.py` file:
   - Test that the check fires on invalid input.
   - Test that the check does not fire on valid input.
   - Use realistic mock data from `tests/fixtures/`.

3. **Update documentation**:
   - Add the check to `docs/audit-checks-reference.md`.
   - If it affects scoring or changes behavior, update `docs/interpreting-results.md`.

## Code Style

- **Type hints** on all function signatures.
- **Docstrings** on all public functions and classes.
- No `print()` — use Rich console or Python `logging`.
- Keep files under ~250 lines.
- Audit modules must be independent — no cross-imports between audit files.
- Run `ruff check` and fix any issues before submitting.

## Testing

All Google Ads API calls must be mocked. No real API calls should ever run in tests.

Use the fixtures in `tests/fixtures/` and create new mock data that looks realistic — plausible campaign names, reasonable metrics, actual Google Ads field types.

## Pull Request Guidelines

- Keep PRs focused — one feature or fix per PR.
- Include a clear description of what changed and why.
- Make sure CI passes (tests + linting).
- Update relevant documentation for user-facing changes.

## Reporting Issues

Found a bug or have a feature request? Open an issue with:

- A clear description of the problem or feature.
- Steps to reproduce (for bugs).
- Expected vs actual behavior.
- Your Python version and OS.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
