# Install Notes

Environment setup that actually worked on this machine, so it can be reproduced later.

## Machine

- Windows 11, no GPU (everything here runs on CPU)
- Python 3.11.15 (same version on Windows and inside WSL2)
- WSL2 (Ubuntu) with Docker Engine installed and running. Not needed so far; it is the fallback environment for a Linux-only dependency, and the future home for any container work.

Python 3.11 is pinned on purpose: DeepProbLog is known to break on newer Python versions (3.12+).

## Venv location: `C:\dpl-venv`, not a project-local `.venv`

The virtual environment lives outside the project folder, at `C:\dpl-venv`. This is required, not a preference: installing `torch` inside the project's own `.venv` fails on Windows because the full path (this project's folder name plus `.venv\Lib\site-packages\...`) is already long, and torch ships deeply nested license files that push it past Windows' 260-character path limit. The real fix is enabling `LongPathsEnabled` in the registry, which needs admin rights; without that, keeping the venv at a short root path avoids the problem entirely.

## Steps (Windows, native)

```
uv venv --seed --python 3.11 C:\dpl-venv
C:\dpl-venv\Scripts\activate
pip install -r requirements.txt
```

Note: `--seed` matters. Without it, uv creates the venv without pip and the `pip install` step fails.

`requirements.txt` starts with `--extra-index-url https://download.pytorch.org/whl/cpu` so pip can find the CPU-only torch wheel; a plain PyPI install would either fail or pull a much larger GPU build.

## Verify

```
problog notebooks/00_problog_basics/hello.pl
```

Expected output:

```
coin(heads):    0.5
```

ProbLog prints a probability for each query atom, never "true" or "false".

## Status / issues so far

- `pip install problog` (2.2.10) worked first try on native Windows, no compiler or SDD issues.
- `pip install torch` failed inside the project's own `.venv` with `WinError 206: filename or extension too long`. Fixed by moving the venv to `C:\dpl-venv` (see above).
- `pip install deepproblog` (2.0.6) then worked first try, including PySDD (1.0.6) — a prebuilt Windows wheel exists, so no compiler issues. This was expected to be the riskiest install of the whole project; it was not.
- A clean-venv rebuild from `requirements.txt` (at `C:\dpl-venv`) was tested and reproduces the same `hello.pl` output plus clean imports of `deepproblog`, `pysdd`, and `torch`.
