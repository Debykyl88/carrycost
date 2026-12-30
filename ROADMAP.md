# Roadmap

Each item is meant to become one GitHub issue.

## Good first issues

- **Count images in tool results.** The carry ledger only measures text.
- **Handle a subagent file vanishing while listing sessions.** `list_sessions` calls `s.stat()` without the `OSError` guard used a few lines above.
- **Test `rel_path` on Windows and POSIX paths.**

## Larger

- **Better size estimates** than characters / 4, checked against real usage numbers.
- **Price cache expiry.** A gap over 5 minutes rewrites the cache.
- **Move prices to a data file** that can be updated without editing code.
- **Free cached transcripts.** `_tails` keeps every opened session's records in memory until exit.
- **Export a session summary** (cost and tools per agent) as JSON or Markdown.
