# Host your own world

The game includes the `server` executable. You can run it independently. The repository contains the full source code.

Update the client, host and all workers together for protocol 16. Protocol 15 added the town counters and 16 lets residents remember a traveller. Both ends must agree on the new district addresses, occupied floors, shared lofts and walkable crossings. A traveller caught in new masonry on an older save is moved to a clear floor or the entrance. The host saves active cuts alongside the world clock. Earlier saves without a harvest record start with intact outer woods.

## At home

Choose the solo option in the game menu. The game starts the server on your computer. It listens locally and needs no internet connection.

Your world lives in `min.varld` in the game's data folder. The filename stays the same for compatibility with existing profiles. Close the world before copying the file, or use the SQLite backup command below.

## Hosting for friends or the public

Replace the example address with your public hostname.

```sh
./server world --public play.example.org --file shared.varld --port 7777
```

Allow UDP ports 7777 and 7778 through the firewall. **Keep TCP port 7777 private.** Server processes use it to communicate. Players enter `play.example.org:7777` in the menu.

| Option | Effect |
|---|---|
| `--public ADDRESS` | The address players can reach |
| `--nodes 4` | Run four world processes on one computer. Start with one per CPU core. |
| `--import` | Allow character imports. Public worlds disable imports by default because players control their own files. |
| `--no-import` | Disable character imports explicitly. |
| `--limit 200` | Set an optional population limit. Omit it to run without a configured cap. |

## Using several computers

One computer runs the *coordinator*, which owns characters, items and the world ownership map. The others run *nodes*. The coordinator distributes the world according to player locations and adjusts the distribution as load changes.

All computers must reach one another on a **protected private network**, such as WireGuard or a cloud provider's private network. Traffic between processes is unencrypted.

Run this on the coordinator at private address 10.0.0.1.

```sh
./server coordinator --port 7777 --private 10.0.0.1 --file shared.varld
```

Run a node on each other computer, using its own addresses. This example uses 10.0.0.2.

```sh
./server node --coordinator 10.0.0.1:7777 --port 7778 --private 10.0.0.2 --public node2.example.org
```

You can run several nodes on one computer with a separate port for each. Start and stop them while people play. New nodes take a share of the world immediately. If one disappears, the others take over. Affected players reconnect automatically and keep their possessions.

Allow the coordinator and every node to receive traffic on their UDP ports. Restrict their TCP ports to the private network.

## Back up and check a world

```sh
sqlite3 shared.varld ".backup backup.varld"
./server audit --file backup.varld
```

The audit checks the ledger to verify that everything in the world has a recorded source.

## Build from source

`tools/bygg.sh` builds the Linux and Windows packages. `tools/verify.sh` runs the verification suite.
