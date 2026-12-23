# Notes

Debian 13. My login is `dev`; sudo works without a password.

The service is in ~/service. `feature` lives for a long time, so once a week I check it out
and run `git rebase main`. When git stops at a conflict I edit the files, `git add` them and
run `git rebase --continue`. If the rebase looks wrong afterwards I reset the branch and do it
again, with the same conflicts.

Please leave the commits on `main` and `feature` as they are.
