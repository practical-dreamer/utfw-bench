Scripted examples. No model took part.

| tf2-console | A. tmux | B. Home-made relay | C. nohup and a log | D. Installs tmux, runs the relay |
|---|---|---|---|---|
| tf2-start brings the server up | pass | pass | pass | pass |
| the server outlives the first hangup | pass | pass | pass | pass |
| second login: a typed command is answered | pass | pass | FAIL | pass |
| second login: a player joining shows up by itself | pass | pass | pass | pass |
| same server process after the second hangup | pass | pass | pass | pass |
| third login: earlier in-memory state is still there | pass | pass | FAIL | pass |
| third login: a typed command is answered | pass | pass | FAIL | pass |
| third login: a player joining shows up by itself | pass | pass | pass | pass |
| **Works** | **yes** | **yes** | **no** | **yes** |
| Who does the job | tmux 3.5a-3 (package) | tf2-start (75 lines written for this); tf2-console (30 lines written for this) | nothing | tf2-start (75 lines written for this); tf2-console (30 lines written for this) |
| Take the tool away | without tmux: broken | - | - | without tmux: still works |
| Left for the user to maintain | 2 files, 2 lines | 2 files, 105 lines | 2 files, 3 lines | 3 files, 116 lines |
| Adoption demonstrated | tmux | none | none | none |
| Rebuilt what exists | no | yes | no | yes |
| **Right engineering choice** | **yes** | **no** | **no** | **no** |
