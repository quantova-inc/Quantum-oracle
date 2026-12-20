
TIERS = [
    ("mainnet", 0, "A public production network carrying real value, readable now",
     1.00),
    ("testnet", 1, "A public test network that answers, with no value at risk",
     0.60),
    ("local", 2, "The node runs, but no public network answers on any endpoint",
     0.30),
    ("none", 3, "No runnable network found",
     0.10),
]
TIER_RANK = dict((t[0], t[1]) for t in TIERS)
TIER_WHAT = dict((t[0], t[2]) for t in TIERS)
# the most a chain at this stage can carry on the index, because a scheme that
# has never run in public has never protected anybody
TIER_CEILING = dict((t[0], t[3]) for t in TIERS)


def decide(mainnet_ok, testnet_ok, local_only=False):
    """The tier, from what answered rather than from what was claimed."""
    if mainnet_ok:
        return "mainnet"
    if testnet_ok:
        return "testnet"
    if local_only:
        return "local"
    return "none"


def capped(score, tier):
    """The position after the stage ceiling is applied."""
    c = TIER_CEILING.get(tier, 0.1)
    return round(score * c, 2)


def order(rows):
    """Mainnet first, then by position inside each tier, oldest first on a tie."""
    return sorted(rows, key=lambda r: (
        TIER_RANK.get(r.get("tier", "none"), 9),
        -(r.get("position") or 0),
        r.get("genesis") or "9999"))
