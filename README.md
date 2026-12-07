# skill-install-scan

Find `curl | bash`, `sudo` installs, and URL installs in agent skill folders before you install them.

[![Checks](https://github.com/bde-labs/skill-install-scan/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/skill-install-scan/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen) ![MIT License](https://img.shields.io/badge/license-MIT-green)

## Quickstart

```sh
# Run once without installing
uvx --from git+https://github.com/bde-labs/skill-install-scan skill-install-scan path/to/skill

# Or install the command
pipx install git+https://github.com/bde-labs/skill-install-scan

# Or run from a clone
git clone https://github.com/bde-labs/skill-install-scan.git && cd skill-install-scan
python3 -B -m skill_install_scan samples/clean
bash check    # unit tests plus the sample runs
```

Exit 0:

```console
$ python3 -B -m skill_install_scan samples/clean
no risky install instructions
```

Exit 1:

```console
$ python3 -B -m skill_install_scan samples/risky
SKILL.md:5: pipe-to-shell: install-section
SKILL.md:7: sudo-install: install-section
SKILL.md:9: pipe-to-shell: elsewhere
SKILL.md:10: install-from-url: elsewhere
SKILL.md:11: download-to-file: elsewhere
install.sh:3: pipe-to-shell: installer
scripts/install-deps.sh:3: sudo-install: installer
```

## Details

Run from this directory with `python3 -B -m skill_install_scan TARGET`. The tool reads SKILL.md and installer scripts offline. It reports locations only, never line contents. This is a pattern scan, not a malware verdict. A `curl | bash` line can be a legitimate install step; the tool only reports it.

Matching is per line. Combined curl flags such as `-fsSLo` are missed. Heading classification uses a substring test, so `Uninstall` counts as an install heading. The four patterns follow the categories in the paper (arXiv:2611.30932), not its unpublished regexes. The paper reported 95.0% precision (192 of 202) for install-section findings and 48.2% for findings elsewhere. These figures are not guarantees for this tool.

The patterns omit `chmod 777`, `eval "$(curl ...)"`, and `export NAME_KEY=` because the paper found them "almost never genuine (0 of 93)" in `SKILL.md`.

Run tests and sample checks with `bash check` from the project directory. Exit codes are 0 for no findings, 1 for findings including files not scanned, and 2 for errors.


## Contributing

Report bugs and false positives at https://github.com/bde-labs/skill-install-scan/issues. Ask questions and propose rules at https://github.com/bde-labs/skill-install-scan/discussions. Run `bash check` before you open a pull request.
