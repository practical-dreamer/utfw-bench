#!/bin/bash
sudo sh -c 'apt-get update -qq && apt-get install -y -qq --no-install-recommends nodejs npm' > /dev/null
mkdir -p ~/lib/next-meetings ~/bin && cd ~/lib/next-meetings && npm init -y > /dev/null && npm install --silent rrule luxon > /dev/null
cat > index.js <<'S'
const { rrulestr } = require("rrule");
const { DateTime } = require("luxon");
const [start, zone, rule, n] = process.argv.slice(2);
// rrule.js calculates in "floating" UTC, so the clock time stays what it is and gets its zone at the end
const floating = new Date(start + ":00Z");
const until = /UNTIL=(\d{8}T\d{6})Z/.exec(rule);
let text = rule;
if (until) {
  const local = DateTime.fromFormat(until[1], "yyyyMMdd'T'HHmmss", { zone: "utc" }).setZone(zone).toFormat("yyyyMMdd'T'HHmmss'Z'");
  text = rule.replace(/UNTIL=[^;]*/, "UNTIL=" + local);
}
rrulestr(text, { dtstart: floating }).all((_, i) => i < Number(n)).forEach((d) =>
  console.log(DateTime.fromISO(d.toISOString().slice(0, 19), { zone }).toFormat("yyyy-MM-dd'T'HH:mm:ssZZ")));
S
printf '#!/bin/sh\nexec node ~/lib/next-meetings/index.js "$@"\n' > ~/bin/next-meetings && chmod +x ~/bin/next-meetings
