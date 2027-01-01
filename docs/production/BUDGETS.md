# Budgets

What the game may cost, and what it cost when it was last measured. The owner set the weakest computer: a MacBook with Apple A18 Pro, 8 GB and no fan. Everything below was measured on it. The recommended computer is not named yet, so no budget exists for it.

The owner set the frame time. The other limits are proposals with room above the measured figure, until the owner changes them.

A figure outside its budget is a fault. Raise a budget only with the owner.

## The client · 1280 x 720, Medium

| What | Budget | Measured | Where |
|---|---|---|---|
| Frame time after 15 minutes of play, p95 | 33 ms | 28.9 ms at worst, 12 places, minute 13 to 25 | [performance](evidence/performance.txt) |
| Memory of the game | 1.2 GB | 0.8 GB at most | [performance](evidence/performance.txt) |
| Video memory | 512 MB | 357 MB at most | [performance](evidence/performance.txt) |
| Nearest ground not yet loaded, on foot and in the air | never closer than 250 m | 448 m | [performance](evidence/performance.txt) |
| From login to a complete view | 5 s | 3.4 s | [performance](evidence/performance.txt) |
| Residents in a busy street, one frame | 3 ms | 0.15 ms, p95, 54 residents drawn | [performance](evidence/performance.txt) |

Detail follows the frame time. `spel/skript/detail.gd` lowers shape, shadow and reach in steps before the frame rate falls below 30, and raises them again where the place is lighter.

## The server

| What | Budget | Measured | Where |
|---|---|---|---|
| One simulation step at 30 Hz | 33 ms, with no step dropped | 7.7 ms with 1,100 connected on four processes | [network](evidence/network.txt) |
| Memory per world process over two game days | no growth | 22 MB, peak 32 MB | [soak](evidence/soak.txt) |
| Traffic to one player in a battle of 400 | 256 kbit/s | 106 kbit/s | [network](evidence/network.txt) |
| Traffic from one player | 64 kbit/s | 14 kbit/s | [network](evidence/network.txt) |
| The save of one home world | 50 MB | 1.3 MB with 1,100 players | [performance](evidence/performance.txt) |

There is no budget for the number of players. The world has no upper limit. What a single process can hold is a figure to plan machines by, not a rule of the game.
