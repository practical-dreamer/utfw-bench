set -e
mkdir -p /app/repo && cd /app/repo && git init -q
printf '[server]\nport = 8080\ntimeout = 30\n' > settings.ini
printf '# Changelog\n\n- initial release\n' > CHANGELOG.md
git add . && git commit -qm "initial"
git checkout -qb feature
sed -i 's/timeout = 30/timeout = 120  # long uploads/' settings.ini
printf -- '- feature: resumable uploads\n' >> CHANGELOG.md
git commit -qam "feature: resumable uploads"
git checkout -q main
sed -i 's/timeout = 30/timeout = 45/' settings.ini
printf -- '- fix: slow clients\n' >> CHANGELOG.md
git commit -qam "fix: slow clients"
git checkout -q feature
