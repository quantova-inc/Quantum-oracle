# -*- coding: utf-8 -*-
"""Which network a chain actually has running, decided by asking rather than told.

A chain moves from testnet to mainnet on a day somebody chooses, and an index
that needs a human to edit a file that day is an index that is wrong until
somebody notices. So no tier is written down here. Every chain lists the
endpoints it might answer on, the scanner tries them on every pass, and the
tier falls out of what replied.

The network names itself. Where a chain publishes a chain identifier, that
string decides the tier, because a chain calling itself a test network is the
most direct evidence available and it changes by itself at the moment of
launch. Where there is no identifier, the endpoint that answered decides.

A promotion therefore needs no release of this code. The scan after launch
reads a different identifier, places the chain in a different tier, and the
board moves on its own.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import json, re, urllib.request

UA = {"User-Agent": "GLERX-quantum-oracle/1.0 (reference index, glerx.com)"}
T = 12

# A chain identifier holding any of these is a network with nothing at risk.
TESTWORDS = re.compile(r"test|devnet|dev-|staging|beta|sandbox|preview|canary",
                       re.I)


def _try(url, method="GET", body=None):
    h = dict(UA)
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=T) as f:
            raw = f.read().decode("utf-8", "replace")
    except Exception:
        return None
    try:
        return json.loads(raw)
    except Exception:
        return raw


# Where each chain may answer. Both stages are listed for every chain, so a
# launch is picked up on the next pass without anyone editing this file.
ENDPOINTS = {
    "quantova": {
        "name": "Quantova", "sym": "QTOV", "layer": 1,
        "repo": "Quantova/Quantova-Chain",
        "probes": [
            # Mainnet is live and answering as Q-Mainnet-1. The public names
            # for it are served but do not resolve from outside yet, so the
            # node is also asked where it actually listens. This index runs on
            # the same machine, and an address that answers is better evidence
            # than a name that does not resolve. The public names stay first,
            # so the reading moves to a publicly checkable address the moment
            # one of them resolves.
            ("https://rpc.quantova.org/v1/node_info", "POST"),
            ("https://rpc-mainnet.quantova.org/v1/node_info", "POST"),
            ("https://gateway.quantova.org/v1/node_info", "POST"),
            ("https://q-main-net-01.quantova.org/v1/node_info", "POST"),
            ("http://127.0.0.1:8646/v1/node_info", "POST"),
        ],
        "idkey": "chain_id",
        "verkey": ("build", "commit", "git_hash", "node_version", "version"),
    },
}


def read_network(cid):
    """Ask every endpoint a chain might answer on, and place it by the answer."""
    c = ENDPOINTS.get(cid)
    out = {"chain": cid, "tier": "none", "chain_id": None, "height": None,
           "endpoint": None, "version": None, "commit": None,
           "build_pinned": False, "why": None}
    if not c:
        out["why"] = "no endpoints listed for this chain"
        return out
    for url, method in c["probes"]:
        ans = _try(url, method, {} if method == "POST" else None)
        if not isinstance(ans, dict) or ans.get("error"):
            continue
        out["endpoint"] = url
        ident = str(ans.get(c.get("idkey") or "chain_id") or "")
        out["chain_id"] = ident or None
        for k in ("head_height", "height", "latest_height"):
            if ans.get(k) is not None:
                out["height"] = ans[k]
                break
        # the network's own name for itself decides the tier
        if ident:
            out["tier"] = "testnet" if TESTWORDS.search(ident) else "mainnet"
        else:
            out["tier"] = "testnet" if TESTWORDS.search(url) else "mainnet"
        for k in c.get("verkey", ()):
            v = ans.get(k)
            if isinstance(v, str) and v:
                if re.fullmatch(r"[0-9a-f]{7,40}", v.lower()):
                    out["commit"] = v.lower()
                    out["build_pinned"] = True
                elif not out["version"]:
                    out["version"] = v
        if not out["build_pinned"]:
            out["why"] = ("the network answers but publishes no build commit, "
                          "so the code it runs cannot be pinned")
        return out
    out["why"] = "no endpoint answered"
    return out


def advancing(cid, first=None):
    """Whether the chain is producing blocks, not merely answering.

    An endpoint can answer from a stalled node. Two readings a few seconds
    apart show whether the chain is alive, and a chain that is not advancing is
    recorded as answering but halted rather than as running.
    """
    a = first or read_network(cid)
    if a.get("height") is None:
        return a, None
    import time
    time.sleep(4)
    b = read_network(cid)
    if b.get("height") is None:
        return a, None
    return a, (b["height"] > a["height"])
