# Twelve residents of Old Kettle

A pilot from 31 December 2026. Twelve people live a whole day each around the fire in Old Kettle. You can pick one, follow them from bed to work to supper and find the same person there tomorrow. The pilot stops at twelve.

## Follow someone

Start a new traveller with **Appearance → Starting point → Old Kettle** and play alone. The village is where you land. A game day lasts 24 minutes, so one hour in the village is one minute for you. Press **X** to walk. Residents walk at exactly your walking pace.

| Resident | Work | Sleeps in | Leaves for work |
|---|---|---|---|
| Pask Harrow | Day watch at the bell | Shared with Tolly | 04:50 |
| Tolly Harrow | Night watch at the bell | Shared with Pask | 16:50 |
| Marl Cotter | Cook, at the stove and the larder | The kitchen | 05:00 |
| Corin Thatch | Reads letters aloud on the settle | Shared with Greta | 07:00 |
| Tansy Fallow | Keeps seeds and argues with Corin | The kitchen | 07:05 |
| Dun Tarrow | Smith's hand at the anvil | Shared with Cass | 05:40 |
| Posy Tull | Stable hand at the manger | Shared with Hask | 05:43 |
| Cass Garrow | Splits wood | Shared with Dun | 05:47 |
| Hask Kerrin | Joiner at the bench | Shared with Posy | 05:50 |
| Sib Rowe | Weaver at the loom | Shared with Jem | 05:54 |
| Greta Marrable | Stone carver | Shared with Corin | 05:57 |
| Jem Gorse | Washer at the trough | Shared with Sib | 06:01 |

The workers stop for a meal by the fire around noon and are home in bed soon after 18:10. The guards relieve each other at 04:50 and 16:50. Each waits until the other has arrived. Pask and Tolly look alike on purpose. Ask for a name if it matters.

Press **E** to talk. Somebody on the road stops for eight seconds and turns to you, up to twenty seconds on one walk. Then they go on, and they still arrive on time. Six homes are open. Marl's has the stove. While Marl is out or asleep you can cook there with your own ingredients. You can rest on a bed there when nobody is in it.

## How it works

- The server owns the permanent number, appearance seed, home, bed, job and timetable in [`kettle.rs`](../server/src/innehall/kettle.rs). Interruptions are saved in the world ledger under the new key `kettle_v1`. Worlds without the key open as before. Existing numbers and journals are unchanged.
- A place follows from the timetable, world time and saved interruptions. Each walk is replayed with the player's own movement step from its fixed departure, through that day's rain. An unwatched resident and a watched one therefore walk the same road.
- A loaded body walks for itself. It may lean on its pace by less than two percent to keep the appointment. It is never placed anew while somebody watches.
- When two workers share the village, the viewer's worker shows relayed steps one per tick. Late, bunched steps no longer make a walk lurch.
- The client draws hair, face paint, hat, coat, layers, height and shade from the seed, within the Hearthbound's clay, soot, brass and wool. Phase, stride and work rhythm belong to the person. Ground speed drives the walk clip. The clip never moves anyone.
- Client, server and world nodes need protocol 10. Update them together.

## Limits

- The bodies are **placeholder performers**. They use the townsfolk parts on the existing rig until the measured rigs and motion data arrive.
- Residents cannot be hurt, pushed or set alight. They keep their appointments instead of fleeing.
- They do not step aside for a traveller or for each other.
- Whether a person is recognisable after a day away needs a human test. None has been done.

## Tests and capture

```bash
cargo test --release -p server kettle
```

```bash
cargo test --release -p server --test kettle_day -- --nocapture
```

The first command covers the timetable, the roads and full days watched, unwatched, with thirty departures, and across a worker handoff. The second runs real server processes with two clients, two nodes, a normal restart and a crash on the road.

`resident` in [`auto.gd`](../spel/prov/auto.gd) follows one person on a running server and saves a picture at each hour you list.

| 03:00 | 05:57 | 10:00 | 12:54 |
|---|---|---|---|
| ![Sib Rowe asleep](stage2/sib-rowe-0300.png) | ![Sib Rowe on the way to work](stage2/sib-rowe-0557.png) | ![Sib Rowe at the loom](stage2/sib-rowe-1000.png) | ![Sib Rowe at the midday meal](stage2/sib-rowe-1254.png) |
