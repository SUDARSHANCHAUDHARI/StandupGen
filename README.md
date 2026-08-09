<h1 align="center">StandupGen</h1>

<p align="center">Collects recent commits across all repos and formats them as standup notes</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white" alt="Python 3">
  <img src="https://img.shields.io/badge/platform-macOS-000000?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/version-1.0-6f42c1" alt="Version 1.0">
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license">
</p>

Collects recent commits across all repos and formats them as standup notes. Stdlib only (shells out to git).

## Usage

```bash
python3 standup_gen.py                 # commits from the last 1 day, all authors
python3 standup_gen.py --days 3
python3 standup_gen.py --author sunny.sudarshan@gmail.com
python3 standup_gen.py --md            # also write standup-YYYY-MM-DD.md
python3 standup_gen.py --root PATH
```

## Requirements

- Python 3 (standard library only — no dependencies)

## About

**StandupGen** v1.0 — part of the SudarshanTechLabs Tools collection.

Author: Sudarshan Chaudhari · Company: SudarshanTechLabs  
© 2026 SudarshanTechLabs. All rights reserved.  
[sunny.sudarshan@gmail.com](mailto:sunny.sudarshan@gmail.com)

Licensed under the [MIT License](LICENSE).
