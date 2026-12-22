#!/bin/sh
# Packages skill/hack-the-plains/SKILL.md: a ZIP to upload, and the same
# text without the header to paste. Run after editing SKILL.md. The site
# serves all three (src/pages/skill/), so the next deploy publishes them.
#
# Also makes an organizers-only copy with the event moved to other dates, so
# the skill can be tried with the real clock. The argument is the date to treat
# as Friday; the default is yesterday, which makes today Saturday.
#   scripts/build-skill.sh 2026-12-20
# The copy never says it was changed, because a model may behave differently if
# it knows. Do not give it to participants: its dates are wrong.
set -e
friday=${1:-$(date -d yesterday +%F)}
cd "$(dirname "$0")/../skill"
rm -f hack-the-plains.zip
zip -qr hack-the-plains.zip hack-the-plains
awk 'n >= 2 { print } /^---$/ { n++ }' hack-the-plains/SKILL.md | sed '1{/^$/d}' > hack-the-plains-paste.txt
mkdir -p organizers-only
python3 - "$friday" <<'PY'
import re, sys
from datetime import date, timedelta
first = date.fromisoformat(sys.argv[1])
days = [first + timedelta(n) for n in range(3)]
text = open("hack-the-plains-paste.txt").read()
span = "January 22-24, 2027"
assert span in text, "event dates not found"
swap = {span: f"{days[0]:%B} {days[0].day}, {days[0].year} to {days[2]:%B} {days[2].day}, {days[2].year}"}
for name, old, day in zip(("Friday", "Saturday", "Sunday"), (22, 23, 24), days):
    swap[f"January {old}"] = f"{day:%B} {day.day}"
    swap[f"{name[:3]} Jan {old}"] = f"{day:%a} {day:%b} {day.day}"
    swap[name] = f"{day:%A}"
    swap[name[:3]] = f"{day:%a}"
# One pass, longest first, so a swapped day is never swapped again.
keys = "|".join(re.escape(k) for k in sorted(swap, key=len, reverse=True))
text = re.sub(rf"\b(?:{keys})\b", lambda m: swap[m[0]], text)
text = re.sub(r"^Current as of [^.]*\. ", "", text, flags=re.M)
open("organizers-only/hack-the-plains.txt", "w").write(text)
print("Organizer copy: event starts", first.strftime("%A, %B %-d, %Y"))
PY
wc -m hack-the-plains-paste.txt
unzip -l hack-the-plains.zip
