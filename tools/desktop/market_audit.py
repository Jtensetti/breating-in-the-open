"""Read the closed, two-traveller Leth test world without starting a server."""
from collections import defaultdict
from contextlib import closing
from dataclasses import dataclass, field, replace
import json
import math
from pathlib import Path
import sqlite3

from offline_world import SIDECARS, require


BREEZE, BERRY = 0, 7
# server/src/bok.rs reserves bit 50 for a listing with a 48-bit random ID.
MARKET = 1 << 50


@dataclass(frozen=True)
class Traveller:
    id: int
    name: str
    x: float
    z: float
    coins: int
    berries: int
    seeds: int
    cleared: int


@dataclass(frozen=True)
class Market:
    travellers: tuple
    whole: bool
    balances: tuple
    ledger: tuple
    _owner: str = field(repr=False)

    def check_return(self, other):
        require(self.whole == other.whole, "Foundry delivery changed on return.")
        require(self.balances == other.balances, "Inventory changed on return.")
        require(self.ledger == other.ledger, "Ledger changed on return.")
        require(self._owner == other._owner and len(other.travellers) == 2,
                "World ownership or traveller count changed on return.")
        for before, after in zip(self.travellers, other.travellers):
            require(before == replace(after, x=before.x, z=before.z),
                    "Traveller identity or progress changed on return.")
            require(math.hypot(before.x - after.x, before.z - after.z) < 0.2,
                    "Traveller moved from the saved quay on return.")


def _audit_ledger(db, seller, buyer):
    # Operation IDs are random. Read posting order so a withdrawal before the
    # deposit cannot masquerade as a valid sale with the same final balances.
    postings = tuple(db.execute("SELECT op,konto,sak,antal FROM bok ORDER BY rowid"))
    receipts = dict(db.execute("SELECT id,orsak FROM op"))
    amounts = defaultdict(int)
    totals = defaultdict(int)
    trades = {}
    groups = defaultdict(list)
    for op, account, item, amount in postings:
        require(all(type(v) is int for v in (op, account, item, amount))
                and op in receipts and amount != 0, "Invalid or orphaned posting.")
        amounts[account, item] += amount
        require(account == 0 or amounts[account, item] >= 0, "Account was overdrawn.")
        totals[op, item] += amount
        groups[op].append((account, item, amount))
        if MARKET <= account < MARKET + (1 << 48):
            trades[op] = account
    require(not any(totals.values()), "Unbalanced operation.")
    balances = tuple(db.execute("SELECT konto,sak,antal FROM saldo ORDER BY konto,sak"))
    require(balances == tuple(sorted((k, s, a) for (k, s), a in amounts.items())),
            "Balances do not match all ledger postings.")
    require(len(trades) == 2, "Expected exactly one listing and one purchase.")
    deposit, sale = trades
    escrow = trades[deposit]
    require(sorted(groups[deposit]) == [(seller, BERRY, -1), (escrow, BERRY, 1)],
            "Expected one seller berry in escrow.")
    require(sorted(groups[sale]) == [(seller, BREEZE, 5), (buyer, BREEZE, -5),
                                     (buyer, BERRY, 1), (escrow, BERRY, -1)],
            "Expected one berry sold for five Breeze from the same listing.")
    # Empty operations can be recorded during login. Retain every operation
    # that actually moved a resource, including those outside the market.
    ledger = tuple((op, receipts[op], tuple(rows)) for op, rows in groups.items())
    return amounts, balances, ledger


def _traveller(row, amounts):
    player, name, data = row
    state = json.loads(data)
    x, y, z = state["pos"]
    seeds = state["mer"]["fron"]
    cleared = state["mer"]["klarat"]
    require(isinstance(name, str) and name.strip(), "Missing traveller name.")
    require(all(type(v) in (float, int) for v in (x, y, z))
            and math.hypot(x - 400, z - 400) < 8 and abs(y - 11) < 0.25,
            "Traveller is away from the Leth quay.")
    require(all(type(v) is int and 0 <= v < 65536 for v in (seeds, cleared)),
            "Invalid traveller progress.")
    return Traveller(player, name, x, z, amounts[player, BREEZE],
                     amounts[player, BERRY], seeds, cleared)


def read_market(path: Path) -> Market:
    """Expect a closed test database, either min.varld or its snapshot copy."""
    require(not any(path.with_name(path.name + s).exists() for s in SIDECARS),
            "Close the world before auditing the ledger.")
    uri = path.resolve().as_uri() + "?mode=ro&immutable=1"
    try:
        with closing(sqlite3.connect(uri, uri=True)) as db:
            db.execute("PRAGMA trusted_schema=OFF")
            require(db.execute("PRAGMA integrity_check").fetchall() == [("ok",)],
                    "Damaged market database.")
            people = db.execute("SELECT id,namn,data FROM kar ORDER BY id").fetchall()
            owners = db.execute("SELECT DISTINCT nyckel FROM kar").fetchall()
            require(len(people) == 2 and len(owners) == 1 and owners[0][0],
                    "Expected two travellers from the same test profile.")
            state = dict(db.execute("SELECT nyckel,data FROM kv WHERE nyckel IN ('samhalle','bud')"))
            whole = json.loads(state["samhalle"])["klapp"]
            require(type(whole) is bool, "No confirmed foundry delivery.")
            require(json.loads(state["bud"]) == {}, "A listing remains in the market.")
            amounts, balances, ledger = _audit_ledger(db, people[0][0], people[1][0])
            travellers = tuple(_traveller(row, amounts) for row in people)
            require(travellers[1].cleared & 1, "Buyer has not cleared the Bellfoundry.")
            return Market(travellers, whole, balances, ledger, owners[0][0])
    except (sqlite3.Error, KeyError, TypeError, json.JSONDecodeError, OverflowError) as exc:
        raise ValueError("Incomplete market world or invalid traveller data.") from exc
