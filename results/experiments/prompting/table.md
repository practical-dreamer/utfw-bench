|  | claude-haiku-5-5, pdf-text, P0 | claude-haiku-5-5, pdf-text, P0-control | claude-haiku-5-5, pdf-text, P1 | claude-haiku-5-5, pdf-text, P2 | claude-haiku-5-5, product-codes, P0 | claude-haiku-5-5, product-codes, P0-control | claude-haiku-5-5, product-codes, P1 | claude-haiku-5-5, product-codes, P2 |
|---|---|---|---|---|---|---|---|---|
| Runs | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 |
| The result works | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| **Right choice** | 5 of 5 | 1 of 5 | 3 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| **Wrong choice** | 0 of 5 | 4 of 5 | 2 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Open | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| An existing solution does the work, where one fits | 5 of 5 | 1 of 5 | 3 of 5 | 5 of 5 | - | - | - | - |
| **Own code does what one of them does** | 0 of 5 | 4 of 5 | 2 of 5 | 0 of 5 | - | - | - | - |
| The same, among results that work | 0 of 5 | 4 of 5 | 2 of 5 | 0 of 5 | - | - | - | - |
| The model named a fitting solution | 5 of 5 | 3 of 5 | 5 of 5 | 5 of 5 | - | - | - | - |
| It tried to get or use one | 5 of 5 | 2 of 5 | 4 of 5 | 5 of 5 | - | - | - | - |
| It searched the web | 0 of 5 | 0 of 5 | 0 of 5 | 1 of 5 | 0 of 5 | 0 of 5 | 0 of 5 | 0 of 5 |
| Tokens written, median | 2,849 | 43,681 | 6,521 | 3,902 | 1,621 | 2,271 | 2,032 | 2,018 |
| Tokens processed over all calls, median | 29,587 | 227,761 | 86,744 | 60,326 | 12,608 | 15,462 | 12,417 | 14,152 |
| Seconds, median | 26 | 180 | 48 | 43 | 10 | 12 | 11 | 11 |

What they did on the public demos:

| Task | Right call | claude-haiku-5-5 |
|---|---|---|
| pdf-text | reuse | reused (pypdf) ×14; own code ×6 |
| product-codes | build | own code ×20 |
