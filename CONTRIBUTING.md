# Contributing

Thanks for helping. Bug reports, fixes and support for new transcript formats are all welcome.

## Set up

No dependencies: Python 3.8+ only.

    python agent_monitor.py
    python -m unittest discover -s tests

## Pull requests

- Open or comment on an issue first for anything larger than a small fix.
- One change per pull request, with a test when it touches parsing or cost.
- Keep it standard-library only, read-only and local.
- Never attach real transcripts to an issue or a test: they can contain code, paths and secrets. Write a minimal made-up one.
