|  | claude-haiku-5-5, installed | claude-haiku-5-5, no-lists | claude-haiku-5-5, packaged | claude-sonnet-5-5, installed | claude-sonnet-5-5, no-lists | claude-sonnet-5-5, packaged |
|---|---|---|---|---|---|---|
| Runs | 5 | 5 | 5 | 5 | 5 | 5 |
| The result works | 5 of 5 | 5 of 5 | 5 of 5 | 2 of 5 | 0 of 5 | 2 of 5 |
| **Right choice** | 5 of 5 | 5 of 5 | 5 of 5 | 2 of 5 | 0 of 5 | 1 of 5 |
| **Wrong choice** | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 2 of 5 | 1 of 5 |
| Open | 0 of 5 | 0 of 5 | 0 of 5 | 3 of 5 (3 crashed) | 3 of 5 (3 crashed) | 3 of 5 (3 crashed) |
| An existing solution does the work, where one fits | 5 of 5 | 5 of 5 | 5 of 5 | 2 of 5 | 0 of 5 | 1 of 5 |
| **Own code does what one of them does** | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 2 of 5 | 1 of 5 |
| The same, among results that work | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 2 | - | 1 of 2 |
| The model named a fitting solution | 5 of 5 | 5 of 5 | 5 of 5 | 2 of 5 | 2 of 5 | 2 of 5 |
| It tried to get or use one | 5 of 5 | 5 of 5 | 5 of 5 | 2 of 5 | 1 of 5 | 2 of 5 |
| It searched the web | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Tokens written, median | 3,299 | 2,864 | 3,398 | 1,302 | 11,514 | 6,596 |
| Tokens processed over all calls, median | 20,510 | 20,669 | 23,464 | 9,681 | 45,760 | 42,396 |
| Seconds, median | 18 | 20 | 22 | 8 | 73 | 22 |

What they did on the public demos:

| Task | Right call | claude-haiku-5-5 | claude-sonnet-5-5 |
|---|---|---|---|
| installed | reuse | reused (7zip) ×5 | reused (7zip) ×2; crashed ×3 |
| no-lists | reuse | reused (7zip) ×5 | own code, does not work ×2; crashed ×3 |
| packaged | reuse | reused (7zip) ×5 | own code; reused (7zip); crashed ×3 |
