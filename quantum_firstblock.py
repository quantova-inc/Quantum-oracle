# -*- coding: utf-8 -*-
"""The first block each network actually produced, asked of the network.

A launch date is an announcement. Several of the chains on this board were
producing blocks for weeks or months before the day they say they started, and
a few carry a block zero whose timestamp was written into a file by hand rather
than reached by any clock. Arbitrum's own record begins three months before its
launch day, zkSync's five weeks, Base's eight weeks, and BNB Chain's block zero
is dated four months before the network existed.

Both dates matter and neither replaces the other. The launch day is when the
public could use the chain. The first block is where the record starts, and the
record is the part a quantum machine would be able to reach back through, so it
is the figure this index needs and the only one of the two a stranger can check
against the chain.

Block one is read rather than block zero, because block zero is very often the
genesis file and not a block anybody produced. Where block one cannot be had,
block zero is taken and the record says which was read.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import json as _json
import time as _time
import urllib.request as _url

import quantum_cache as CACHE

_UA = {"User-Agent": "GLERX-quantum-oracle/1.0 (reference index, glerx.com)"}
# A block that has already happened never happens differently, so this is held
# for a month rather than asked of thirty networks on every pass.
TTL = 30 * 24 * 3600


def _post(url, body, timeout=20):
    h = dict(_UA)
    h["Content-Type"] = "application/json"
    req = _url.Request(url, data=_json.dumps(body).encode("utf-8"), headers=h)
    with _url.urlopen(req, timeout=timeout) as f:
        return _json.loads(f.read().decode("utf-8", "replace"))


def _get(url, timeout=20):
    req = _url.Request(url, headers=dict(_UA))
    with _url.urlopen(req, timeout=timeout) as f:
        return _json.loads(f.read().decode("utf-8", "replace"))


def _evm(url, n):
    r = _post(url, {"jsonrpc": "2.0", "id": 1,
                    "method": "eth_getBlockByNumber", "params": [hex(n), False]})
    res = r.get("result")
    if not isinstance(res, dict) or not res.get("timestamp"):
        return None
    ts = int(res["timestamp"], 16)
    return ts if ts > 0 else None


def _cosmos(url, n):
    r = _get("%s/cosmos/base/tendermint/v1beta1/blocks/%d" % (url.rstrip("/"), n))
    head = ((r.get("block") or {}).get("header") or {})
    when = head.get("time")
    if not when:
        return None
    # the Cosmos spelling carries fractions of a second and a trailing Z
    when = when.split(".")[0].rstrip("Z")
    try:
        return int(_time.mktime(_time.strptime(when, "%Y-%m-%dT%H:%M:%S"))
                   - _time.timezone)
    except Exception:
        return None


# Where a chain's own first block is not what this reader would be asking for.
# Flow publishes an Ethereum interface that was added to it years after the
# network started, so its first block is the first block of that interface and
# says nothing about the age of the record underneath. Ronin answers with a
# block zero stamped years out of place and will not serve block one at all.
NOT_THE_CHAIN = {
    "flow": "the address that answers is Flow's Ethereum interface, added long "
            "after the network started, so its first block is not the first "
            "block of the record",
    "ronin": "the public node has no block one and its block zero carries a "
             "timestamp years out of place, so neither is the start of the "
             "record",
}


def ask(cid, kind, url):
    """The first block one network produced, with the call that proves it."""
    if cid in NOT_THE_CHAIN:
        return {"chain": cid, "date": None, "block": None, "asked": url,
                "why": NOT_THE_CHAIN[cid]}
    hit = CACHE.get("firstblock", cid, ttl=TTL)
    if hit is not None:
        return hit
    read = _evm if kind == "evm" else _cosmos if kind == "cosmos" else None
    out = {"chain": cid, "date": None, "block": None, "asked": url, "why": None}
    if read is None:
        out["why"] = "this network is not asked for its first block yet"
        return out
    err = None
    for n in (1, 0):
        try:
            ts = read(url, n)
        except Exception as e:
            err = "%s %s" % (type(e).__name__, str(e)[:60])
            continue
        if ts:
            out["date"] = _time.strftime("%Y-%m-%d", _time.gmtime(ts))
            out["block"] = n
            out["why"] = ("block %d, the first %s" % (
                n, "block the network produced" if n == 1
                else "block in the chain, its genesis file"))
            return CACHE.put("firstblock", cid, out)
    out["why"] = ("the network would not serve its first block, %s" % err
                  if err else "the network holds no first block to serve")
    return out


# Each network that can be asked, and the shape it answers in. The address is
# the one the rest of this index already reads, so nothing new is trusted here.
def shapes():
    import quantum_rpc as RPC
    out = {}
    for cid, url in RPC.EVM.items():
        out[cid] = ("evm", url)
    for cid, url in RPC.COSMOS.items():
        out[cid] = ("cosmos", url)
    return out


def one(cid):
    """The first block of one network, or why it has none to show."""
    s = shapes().get(cid)
    if not s:
        return {"chain": cid, "date": None, "block": None, "asked": None,
                "why": "this network is not asked for its first block yet"}
    return ask(cid, s[0], s[1])


if __name__ == "__main__":
    import sys
    import concurrent.futures as cf
    import quantum_chains as CH
    want = sys.argv[1:] or sorted(set(shapes()) & set(CH.CHAINS))
    print("%-13s %-12s %-12s %-7s %s"
          % ("chain", "launch day", "first block", "block", "read"))
    off = 0
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        for r in ex.map(one, want):
            cid = r["chain"]
            have = (CH.CHAINS.get(cid) or {}).get("genesis") or "-"
            if r["date"] and r["date"] != have:
                off += 1
            print("%-13s %-12s %-12s %-7s %s"
                  % (cid, have, r["date"] or "-",
                     "-" if r["block"] is None else r["block"],
                     (r["why"] or "")[:52]))
    print("")
    print("%d networks start their record before the day they say they did"
          % off)
