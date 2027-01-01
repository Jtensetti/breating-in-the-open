# Load and reconnection on Mac

28 December 2026 · Apple Silicon · six CPU cores reported by the test · Rust release profile · [source at the tested revision](https://github.com/Jtensetti/breating-in-the-open/tree/ae514eeb96e63beb8f8197083439e0f5d12370c1). [Measurement logs](stage2/last-20261228.txt) · [Requirements](GOAL.md) · [Map size and working memory](STAGE2_DISTANCE.md)

Bots and server processes ran on the same Mac over the local network stack. Bots sent input through the game protocol. No Godot windows rendered the participants. Each world process simulated its area, alongside a coordinator process and the bot processes. The tests ran in sequence after the gameplay journeys and Rust tests. A brief editorial review in Claude Code overlapped the additional comparison with 1,000 players on two processes.

## Movement, combat and trade

Over 35 seconds with four world processes, 1,100 of 1,100 bots stayed connected throughout the measurement window after warm-up. Of these, 560 received a combat task. During the latter part of the run the test counted living participants within 60 m of the battle site. The median was 252 and the minimum was 64. The count reveals neither how well participants could see each other nor how many attacked at once.

The busiest process averaged 8.8 ms per step. No process dropped a step. The log shows 346 direct trade completion messages, 844 market responses and 2,072 area transfers between processes. Both parties can receive a completion message for one trade. A market response may concern something other than a purchase. Seven reconnections occurred. The longest silence was 560 ms. All 1,100 final bags matched the ledger.

## Interruptions during play

A second test ran 600 bots for 45 seconds with five forced interruptions across three world processes. Each interrupted process was replaced. At the lowest point, 425 players remained connected. There were 966 reconnections and the longest silence was 2,545 ms. All 600 bags matched the ledger afterwards. The log recorded 266 direct trade messages and 3,270 area transfers between processes. The test did not interrupt the database or cut power to the entire computer.

## Comparing process counts

Each row represents a separate 22-second run with 300 combat assignments. Milliseconds show the highest average among world processes after warm-up. To keep pace, at least 99 percent of players must remain connected, the average must stay below 25 ms and at most two ticks may be lost. The game runs at 30 steps per second. The automatic verdict covers timing only. The bags column counts final states reconciled out of all bots launched. Check discrepancies and missing responses separately.

| Processes | Started | Lowest online | ms per step | Dropped ticks | Bags matched | Mismatches | Kept pace |
|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 1000 | 1000 | 12.1 | 0 | 1000 | 0 | Yes |
| 1 | 1400 | 1400 | 16.6 | 0 | 1400 | 0 | Yes |
| 1 | 1800 | 1800 | 23.6 | 0 | 1800 | 0 | Yes |
| 1 | 2200 | 2200 | 35.7 | 5 | 2200 | 0 | No |
| 2 | 1000 | 1000 | 7.3 | 0 | 1000 | 0 | Yes |
| 2 | 1800 | 1800 | 16.5 | 0 | 1800 | 0 | Yes |
| 2 | 2400 | 2400 | 33.2 | 3 | 2400 | 0 | No |
| 4 | 1000 | 1000 | 6.2 | 0 | 1000 | 0 | Yes |
| 4 | 2500 | 2500 | 20.7 | 1 | 2500 | 0 | Yes |
| 4 | 3000 | 3000 | 41.4 | 20 | 3000 | 0 | No |

With one world process, the last passing run had 1,800 players and the first failure had 2,200. With two processes the corresponding counts were 1,800 and 2,400. With four they were 2,500 and 3,000. The gaps differ between runs. They identify ranges for further testing without establishing an exact player limit. Even at 2,500 a single step took up to 119 ms. At 3,000 all four processes averaged over 25 ms and lost 20 ticks in total. Run longer trials between 2,500 and 3,000 with both dispersed and concentrated populations. Compare time spent on simulation, visibility and snapshot delivery.

The server's CPU timer reads Linux files in `/proc`. Zero readings in the Mac log mean unavailable data. Load, individual dropped ticks and connection status remain visible separately. Running bots on the same machine prevents isolation of the first component to exhaust CPU time. Repeat on separate hardware over longer windows with real network distances and a mix of graphical clients before quoting operational capacity.

## Shared view and delay, 1 January 2027

[Log](production/evidence/network.txt). Three clients in one world compared what they saw. They agreed on each other's position within 0.03 m, on 133 residents within 0.02 m and on every creature within 100 m. All three read the same health from a wounded creature. A jump reached a neighbour's client in about 0.1 seconds. With 100 ms of added round trip and 2% loss it took about 0.3 seconds. A client that vanished without a goodbye stood in the world for 13 seconds before the others lost sight of it, then came back to the same place with the same bag.

The load test from December gave 1,100 connected of 1,100, a median of 413 near the battle site, 6.7 ms per step in the busiest process and no dropped step. Each bot received 107 kbit/s. Killing five world processes under 600 bots left every bag equal to the ledger. One, two and four processes carried 1,000 bots at 13.4, 9.6 and 6.3 ms. The upper limits were not searched again.

## Reproduction

Build the server with `cargo build --frozen --release -p server`. Run one test at a time in a separate temporary directory for test worlds. The second command terminates five of the test's own subprocesses. These commands retain the historical test identifiers.

```sh
target/release/server robot last --antal 1100 --strid 560 --noder 4 --tid 35 --port 21000
target/release/server robot last --antal 600 --strid 260 --noder 3 --tid 45 --doda 5 --port 22000
target/release/server robot last --antal 1000 --strid 300 --noder 1 --tid 22 --port 21200 --kapacitet
target/release/server robot prov --del delat --port 23400
python3 tools/soak.py target/release/server
```

Vary the player and node counts according to the table. Follow [verifiera.py](../tools/verifiera.py) and stop each series when it falls behind. Runs with two and four processes at 1,000 bots are additional comparisons. The [bot code](../server/src/robot.rs) gives the exact conditions determining each result.
