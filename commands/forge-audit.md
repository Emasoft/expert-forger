---
description: Examine a forged expert, or a plugin from elsewhere, and write its audit
argument-hint: "[plugin folder]"
---

Plugin argument (may be empty): $ARGUMENTS

Load the `forge-router` skill for the rules of a run, then `forge-verify`.

- No plugin was given, or it lies in `<workspace>/out/` of a run: do the check, exam, repair and audit steps (parts 1 to 5).
- Any other plugin was not forged here: follow part 6. It gets the checks, an exam on its field and an audit. Say first what cannot be examined without the sources it was built from.
