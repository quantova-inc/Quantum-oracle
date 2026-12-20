GENESIS = {
    "bitcoin":  ("2009-01-03", 1, "Bitcoin"),
    "xrpl":     ("2012-06-02", 1, "XRP Ledger"),
    "stellar":  ("2014-07-31", 1, "Stellar"),
    "ethereum": ("2015-07-30", 1, "Ethereum"),
    "tron":     ("2018-06-25", 1, "TRON"),
    "cosmos":   ("2019-03-13", 1, "Cosmos Hub"),
    "algorand": ("2019-06-11", 1, "Algorand"),
    "solana":   ("2020-03-16", 1, "Solana"),
    "near":     ("2020-04-22", 1, "NEAR"),
    "polkadot": ("2020-05-26", 1, "Polkadot"),
    "aptos":    ("2022-10-17", 1, "Aptos"),
    "sui":      ("2023-05-03", 1, "Sui"),
}


def age_days(cid, today=None):
    import datetime
    g = GENESIS.get(cid)
    if not g:
        return None
    d = datetime.date.fromisoformat(g[0])
    t = today or datetime.date.today()
    return (t - d).days


def ordered():
    """Oldest network first."""
    return sorted(GENESIS, key=lambda c: GENESIS[c][0])
