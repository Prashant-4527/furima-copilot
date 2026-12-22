# ADR-0003: Python tooling and Windows-native development

**Status:** Accepted  
**Date:** 2026-11-03

## Context

The project is built on a Windows 11 laptop. Reviewers should be able to reproduce results from a clean checkout. Some fine-tuning tools are Linux-first.

## Decision

- **uv** manages the environment and writes a lockfile (`uv.lock`) so installs are identical on any machine.
- Code lives in a `src/` layout as the package `msla`.
- **pytest** for tests, **ruff** for linting and formatting, **pre-commit** to run them before each commit.
- Develop natively on Windows in PowerShell and VS Code. Add WSL2 (Ubuntu) only when a training tool needs Linux, and document that change in a new ADR.
- Commits use short typed messages (`feat:`, `fix:`, `docs:`, `test:`, `chore:`). Photos, run outputs, secrets and data files are never committed (`photos/` and `runs/` are git-ignored).

## Alternatives considered

- **pip with a loose virtual environment:** no lockfile, easy to drift.
- **Poetry or conda:** workable, but slower or heavier for this scope.
- **WSL2 for everything:** adds networking steps between WSL2 and the Ollama app on Windows without a benefit yet.

## Consequences

- **Good:** fast, reproducible setup; tests and style checks from the first commit.
- **Bad or risky:** some Linux-only packages may not install on Windows; Windows paths need care (use `pathlib`).

## Revisit when

A needed package fails on Windows, or fine-tuning requires Linux.

## References

- https://docs.astral.sh/uv/
