# Development log

Newest first.

## 2026-11-03

**Did**
- Wrote `src/msla/first_call.py`: sends one photo and a prompt to a local vision model through the Ollama Python client and saves the full response under `runs/`.
- First run failed with `ConnectionError: Failed to connect to Ollama`.

**Learned**
- The Python package is only a client. It needs the Ollama server running at `http://localhost:11434`; on Windows that server is started by the Ollama tray app.
- The traceback showed the script itself was fine: it reached the `ollama.chat(...)` call and failed there.
- Cause and fix: _fill in what you found (not installed, app not running, model not pulled, proxy)._

**Next**
- Get a successful first call; compare two runs (load time, identical output at temperature 0); count image tokens.
- Commit the PRD v0.2 and ADRs 0001-0003.

## 2026-10-26

**Did**
- Wrote PRD v0.1: user, problem, build outline, metrics, non-goals, risks.
- Decided on a workflow-first design (ADR-0001) and local-first models (ADR-0002).

**Learned**
- A metric must say what is counted and divided by what. "100% of accepted outputs pass validation" is true by definition; the real numbers are first-try and after-repair pass rates.
- Telling the model to say `unknown` needs its own metrics, otherwise "always unknown" would look perfect.

**Next**
- PRD v0.2, then the first local vision call.
