# State of the release, 1 January 2027

The game is **not finally accepted**. Every requirement that could be built and checked on this computer has been. The rest waits for the owner and is named below. `python3 tools/requirements.py --check` prints the same list from the [record](record.json).

## Waiting for the owner

| What | Why it cannot be decided here | Requirements |
| --- | --- | --- |
| Approval of the look | Every row in [ART_GAP](../ART_GAP.md) is ready for review. Only the owner closes one | OBJ-006 |
| Eye and mouth controls in the character models | ChatGPT owns the models. None of the 213 has eye joints | CHR-015, ANM-021, ANM-022 |
| The recommended computer | Only the weakest one has been named | OPT-001 |
| People who play | Tests K to Q in [GOAL](../GOAL.md) ask for first-time players and groups of five. Robots cannot say whether a fight is fair or fun | CMB-017 |
| Permission to download Godot 4.8's export templates and Rust's x86_64 Mac library, a signing decision, and a Windows and a Linux computer | No package has been built from this version. Without the templates no client can be exported | REL-012, REL-017, OBJ-002 |
| All of the above | These rows close when the others do | OBJ-001, OBJ-008, OBJ-010, REL-001, REL-002 |

## What was run on this version

| Part | Result | Log |
| --- | --- | --- |
| Rules, client and server | 747 tests passed, none failed | [tests](evidence/tests.txt) |
| The client, offline, from an empty profile | 1236 of 1236 | [tests](evidence/tests.txt) |
| Test scenes, shaders, texts, packed files | 26 scenes, 32 shader variants, 0 errors | [tests](evidence/tests.txt) |
| The four halls, played by a pilot with four companions | Cleared, 0 falls, 0 script errors | [pilots](evidence/pilots.txt) |
| Hosting, backup under play, power cut, upgrade from the stage 2 server and back | Passed, nothing lost | [tests](evidence/tests.txt) |
| Several players, latency and packet loss | On an earlier version the same day, with robots | [network](evidence/network.txt) |
| Two game days in one sitting | On an earlier version, 49 minutes with 80 robots | [soak](evidence/soak.txt) |

## Frame time

MacBook, Apple A18 Pro, 8 GB, no fan, 1280 × 720. The game window was covered during every run, so one run with it in front is still worth making.

| State | p95, worst place |
| --- | --- |
| Cool, dry | 29.1 ms |
| Cool, rain | 28.3 ms |
| Minute 13 to 25 of play | 28.9 ms |
| Before minute 13 in the same run | 48.5 ms in Reedle's street, once, unexplained |

The rest is in [performance](evidence/performance.txt) and [BUDGETS](BUDGETS.md).

## Known faults that do not stop play

* **Look.** Waterfalls are flat. Rain clouds by day are dark and ragged. Ivy leaves in Reedle are large diamonds. Desert rooms lean to orange-red. Large town squares are bare. Ice has no mirror image of walls. Craftspeople in Old Kettle wear the same dark red.
* **People.** Long skirts are stiff when seated and cut through stair treads. Villagers do not react to a fire beside them.
* **Places.** The older towns lack the counters and rain shelter of the outer ones. No carts follow the goods between towns.
* **Online.** Only chat has a rate limit. The market is saved whole at each sale, which will cost more as it grows. Two players can avoid the market tax by trading hand to hand.
* **Not heard or held.** Nobody has listened to the sound in this version, and nobody has played it with a controller.

Every verified row carries its own limits under `defects` in the record.

## Human artistic judgement

These rows were checked against the plates by Claude and still need the owner's eye: all of ART and CMP, LGT, ATM, REN and VFX where a row speaks of beauty or mood, AUD for music and ambience, and CHR and VAR for faces and dress. The pictures to judge them by are linked from [ART_GAP](../ART_GAP.md).
