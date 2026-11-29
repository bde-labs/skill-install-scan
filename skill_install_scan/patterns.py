import re
from typing import List
from .report import Finding

FLAGS = re.IGNORECASE | re.ASCII
DOWNLOAD = re.compile(r'(?<![A-Za-z0-9_-])(?:curl|wget)(?![A-Za-z0-9_-])', FLAGS)
PIPE_TARGET = re.compile(r'\|[ \t]*(?:sudo[ \t]+sh|sudo[ \t]+bash|sh|bash|zsh)(?![A-Za-z0-9_-])', FLAGS)
SUDO = re.compile(r'(?<![A-Za-z0-9_-])sudo[ \t]+(?:apt-get|apt|yum|dnf|pip3|pip|npm|gem)(?![A-Za-z0-9_-])', FLAGS)
INSTALL = re.compile(r'[ \t]install(?![A-Za-z0-9_-])', FLAGS)
PIP = re.compile(r'(?<![A-Za-z0-9_-])pip3?[ \t]+install(?![A-Za-z0-9_-])', FLAGS)
NPM = re.compile(r'(?<![A-Za-z0-9_-])npm[ \t]+install(?![A-Za-z0-9_-])', FLAGS)
PIP_URL = re.compile(r'''[ \t]["']?(?:git\+|https?://)''', FLAGS)
NPM_URL = re.compile(r'''[ \t]["']?(?:git\+|github:|https?://)''', FLAGS)
CURL = re.compile(r'(?<![A-Za-z0-9_-])curl(?![A-Za-z0-9_-])', FLAGS)
OUTPUT = re.compile(r'(?<![A-Za-z0-9_-])(?:-o|--output)(?![A-Za-z0-9_-])', FLAGS)
WGET = re.compile(r'(?<![A-Za-z0-9_-])wget(?![A-Za-z0-9_-])', FLAGS)
HTTP = re.compile(r'https?://', FLAGS)
HEADING = re.compile(r'^[ ]{0,3}#{1,6}([ \t]|$)', FLAGS)
FENCE = re.compile(r'^[ ]{0,3}(`{3,}|~{3,})', FLAGS)


def follows(first: re.Pattern, second: re.Pattern, text: str) -> bool:
    start = first.search(text)
    return bool(start and second.search(text, start.end()))


def install_from_url(line: str) -> bool:
    return any(follows(PIP, PIP_URL, segment) or follows(NPM, NPM_URL, segment)
               for segment in line.split('#'))


def find_findings(path: str, text: str, kind: str) -> List[Finding]:
    findings = []  # type: List[Finding]
    heading = ''
    fence = ''
    for number, line in enumerate(text.splitlines(), 1):
        location = 'installer' if kind == 'installer' else ('install-section' if any(word in heading.lower() for word in ('install', 'setup', 'set up')) else 'elsewhere')
        for name, matched in (('pipe-to-shell', follows(DOWNLOAD, PIPE_TARGET, line)), ('sudo-install', follows(SUDO, INSTALL, line)), ('install-from-url', install_from_url(line)), ('download-to-file', follows(CURL, OUTPUT, line) or (WGET.search(line) and HTTP.search(line) and '|' not in line))):
            if matched:
                findings.append(Finding(path, number, name, location))
        marker = FENCE.match(line)
        if marker:
            if not fence:
                fence = marker.group(1)
            elif (fence[0] == marker.group(1)[0] and len(marker.group(1)) >= len(fence)
                  and not line[marker.end():].strip()):
                fence = ''
        elif not fence and HEADING.match(line):
            heading = line
    return findings
