# StandupGen

Collects recent commits across all repos and formats them as standup notes. Stdlib Python (uses `git`).

```bash
python3 standup_gen.py                 # last 1 day, all authors
python3 standup_gen.py --days 3
python3 standup_gen.py --author sunny.sudarshan@gmail.com
python3 standup_gen.py --md            # also write standup-YYYY-MM-DD.md
python3 standup_gen.py --root PATH
```

Groups commits by repo (most-active first), skips merge commits. Terminal output by default; `--md` writes a shareable markdown file.
