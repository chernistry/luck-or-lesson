# For coding agents

This repository is the record of a finished experiment, not a project under development.

- **Do not edit** anything that `experiment/FROZEN.sha256` lists, or anything in `data/`. If you find an error there, say so in an issue; corrections go into `experiment/LUCK-LOG.md` as new lines with a date.
- `README.md`, the pages in `paper/generated/` and `MANIFEST.sha256` are written by programs. A number changed by hand is found by `check.py`.
- Run `python3 check.py` after any change. It needs no network and no key. `python3 check.py --tests` needs `pytest` and `certifi` and takes a few minutes.
- `experiment/luck.py` can ask models and spend money. Do not start `run`, `paid` or `second` unless the person you work for has asked for exactly that and has named a ceiling. As it lies here it refuses, because `oddities.py` is not the file that was frozen.
- `chance_check.py` stays one file for Python 3.9 without dependencies.
- Before you turn a failure that you meet here into a rule in this file: run `chance_check.py` on it.
