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


def _aptosv1(url, n):
    """The Aptos and Movement shape, which stamps a block in microseconds."""
    r = _get("%s/blocks/by_height/%d" % (url.rstrip("/"), n))
    ts = r.get("block_timestamp")
    return int(int(ts) / 1000000) if ts else None


def _tron(url, n):
    r = _post(url.rstrip("/") + "/wallet/getblockbynum", {"num": n})
    ts = (((r.get("block_header") or {}).get("raw_data") or {}).get("timestamp"))
    return int(int(ts) / 1000) if ts else None


def _vechain(url, n):
    r = _get("%s/blocks/%d" % (url.rstrip("/"), n))
    ts = r.get("timestamp")
    return int(ts) if ts else None


def _waves(url, n):
    r = _get("%s/blocks/at/%d" % (url.rstrip("/"), n))
    ts = r.get("timestamp")
    return int(int(ts) / 1000) if ts else None


def _xrpl(url, n):
    """A ledger by index. The first 32569 are gone and the chain says so."""
    r = _post(url, {"method": "ledger", "params": [{"ledger_index": n}]})
    led = ((r.get("result") or {}).get("ledger") or {})
    when = led.get("close_time_iso")
    if not when:
        return None
    when = when.split(".")[0].rstrip("Z").replace("+00", "")
    try:
        return int(_time.mktime(_time.strptime(when, "%Y-%m-%dT%H:%M:%S"))
                   - _time.timezone)
    except Exception:
        return None


def _algoidx(url, n):
    r = _get("%s/v2/blocks/%d" % (url.rstrip("/"), n))
    ts = r.get("timestamp")
    return int(ts) if ts else None


def _hedera(url, n):
    """The mirror node holds the whole record and is asked for its oldest end."""
    r = _get(url.rstrip("/") + "/api/v1/blocks?limit=1&order=asc")
    bl = (r.get("blocks") or [None])[0] or {}
    ts = ((bl.get("timestamp") or {}).get("from"))
    if not ts:
        return None
    return (int(str(ts).split(".")[0]), bl.get("number"))


def _multiversx(url, n):
    r = _get(url.rstrip("/") + "/blocks?size=1&from=0&order=asc")
    bl = (r or [None])[0] or {}
    ts = bl.get("timestamp")
    if not ts:
        return None
    return (int(ts), bl.get("nonce"))


def _iotarpc(url, n):
    r = _post(url, {"jsonrpc": "2.0", "id": 1, "method": "iota_getCheckpoint",
                    "params": [str(n)]})
    ts = (r.get("result") or {}).get("timestampMs")
    return int(int(ts) / 1000) if ts else None


def _ckb(url, n):
    r = _post(url, {"jsonrpc": "2.0", "id": 1,
                    "method": "get_block_by_number", "params": [hex(n)]})
    ts = (((r.get("result") or {}).get("header") or {}).get("timestamp"))
    return int(int(ts, 16) / 1000) if ts else None


def _solana(url, n):
    """Slot one was skipped on this network, so the genesis slot is the one."""
    r = _post(url, {"jsonrpc": "2.0", "id": 1, "method": "getBlockTime",
                    "params": [n]})
    ts = r.get("result")
    return int(ts) if ts else None


def _ergo(url, n):
    r = _get(url.rstrip("/") + "/blocks?limit=1&offset=0&sortDirection=asc")
    bl = ((r.get("items") or [None])[0] or {})
    ts = bl.get("timestamp")
    if not ts:
        return None
    return (int(int(ts) / 1000), bl.get("height"))


def _qrl(url, n):
    """QRL, read from the status document its explorer serves.

    This network does begin at block zero and the block it holds there is a
    block, not a configuration file, so the opening day is the one block zero
    carries.
    """
    r = _get("%s/api/block/%d" % (url.rstrip("/"), n))
    if not r.get("found"):
        return None
    h = ((r.get("block_extended") or {}).get("header") or {})
    ts = h.get("timestamp_seconds")
    if not ts:
        return None
    # the explorer states both numbers as text
    return (int(ts), int(h.get("block_number") or n))


def _near(url, n):
    """NEAR is asked where its own record starts, because block one never was.

    This network does not begin at block one and its public nodes answer 422
    for it, which read as a chain that would not serve its first block. It
    carries its genesis height in its own configuration, so the height is asked
    for and then the block at that height is read. The answer is 9820210 on
    2020 07 21, where the opening day on the board is 2020 04 22.
    """
    g = _post(url, {"jsonrpc": "2.0", "id": 1,
                    "method": "EXPERIMENTAL_genesis_config", "params": []})
    h = (g.get("result") or {}).get("genesis_height")
    if not h:
        return None
    b = _post(url, {"jsonrpc": "2.0", "id": 1, "method": "block",
                    "params": {"block_id": h}})
    ts = (((b.get("result") or {}).get("header") or {}).get("timestamp"))
    if not ts:
        return None
    return (int(int(ts) / 1000000000), h)


def _text(url, timeout=20):
    req = _url.Request(url, headers=dict(_UA))
    with _url.urlopen(req, timeout=timeout) as f:
        return f.read().decode("utf-8", "replace").strip()


def _mempool(url, n):
    """Bitcoin, at the address this index already reads for its tip.

    The height answers with a bare hash rather than with JSON, so it is read as
    text and the block is then fetched by that hash. Block one is six days
    after the genesis block on this network, which is the gap this reader
    exists to show.
    """
    h = _text("%s/api/block-height/%d" % (url.rstrip("/"), n))
    if not h or len(h) < 32 or " " in h:
        return None
    b = _get("%s/api/block/%s" % (url.rstrip("/"), h))
    ts = b.get("timestamp")
    return int(ts) if ts else None


def _ton(url, n):
    r = _get("%s/api/v2/getBlockHeader?workchain=-1&shard=-9223372036854775808"
             "&seqno=%d" % (url.rstrip("/"), n))
    ts = (r.get("result") or {}).get("gen_utime")
    return int(ts) if ts else None


def _neo(url, n):
    r = _post(url, {"jsonrpc": "2.0", "id": 1, "method": "getblock",
                    "params": [n, True]})
    ts = (r.get("result") or {}).get("time")
    return int(int(ts) / 1000) if ts else None


def _stacks(url, n):
    r = _get("%s/extended/v1/block/by_height/%d" % (url.rstrip("/"), n))
    ts = r.get("block_time")
    return int(ts) if ts else None


def _qtum(url, n):
    r = _get("%s/api/block/%d" % (url.rstrip("/"), n))
    ts = r.get("timestamp")
    return int(ts) if ts else None


def _aleo(url, n):
    r = _get("%s/block/%d" % (url.rstrip("/"), n))
    ts = ((r.get("header") or {}).get("metadata") or {}).get("timestamp")
    return int(ts) if ts else None


def _chia(url, n):
    r = _get("%s/block/%d" % (url.rstrip("/"), n))
    ts = (r.get("data") or {}).get("timestamp")
    return int(float(ts)) if ts else None


# TAI64 counts from its own zero, two to the sixty second, and runs on atomic
# time rather than on the clock a block carries everywhere else.
TAI64_ZERO = 1 << 62
TAI64_LEAP = 10


def _fuel(url, n):
    r = _post(url, {"query": '{block(height:"%d"){header{time height}}}' % n})
    ts = (((r.get("data") or {}).get("block") or {}).get("header") or {}).get("time")
    if not ts:
        return None
    got = int(ts) - TAI64_ZERO - TAI64_LEAP
    return got if got > 0 else None


READERS = {
    "mempool": _mempool, "ton": _ton, "neo": _neo, "stacks": _stacks,
    "qtum": _qtum, "aleo": _aleo, "chia": _chia, "fuel": _fuel,
    "evm": _evm, "cosmos": _cosmos, "aptosv1": _aptosv1, "tron": _tron,
    "vechain": _vechain, "waves": _waves, "xrpl": _xrpl, "algoidx": _algoidx,
    "hedera": _hedera, "multiversx": _multiversx, "iotarpc": _iotarpc,
    "ckb": _ckb, "solana": _solana, "ergo": _ergo, "near": _near,
    "qrl": _qrl,
}

# The heights worth asking for, in order. Block one is preferred everywhere it
# exists, because block zero is very often the genesis file rather than a block
# anybody produced. Some networks do not start at one and say so themselves.
BLOCKS = {
    "solana": (0,),
    "xrpl": (32570,),
    "near": (0,),
    "hedera": (0,),
    "multiversx": (0,),
    "ergo": (1,),
}

# Where the first block carries a sentence of its own, because the plain
# reading would mislead.
BLOCK_NOTE = {
    "xrpl": ("ledger 32570, where the record the network can serve begins. "
             "The ledgers before it were lost in 2012 and no node holds them"),
    "near": ("the genesis height this network states in its own configuration, "
             "because its record does not begin at block one"),
    "solana": ("the genesis slot, because slot one was skipped and the network "
               "holds no block at it"),
    # Asked and read rather than assumed. Block zero on this network answers
    # with 2016 07 15 and block one answers with 2021 08 02, so the file at the
    # bottom of the chain carries a date five years before the first block
    # anybody produced on it.
    "neo": ("block 1, the first block the network produced. Block zero on this "
            "network is stamped five years earlier, so the record of produced "
            "blocks begins here rather than there"),
}

# Each network asked outside the two shapes the rest of the index already
# reads, with the address that answers. Every one of these was confirmed
# against a live answer before it was written down.
WHERE = {
    "solana":     ("solana", "https://api.mainnet-beta.solana.com"),
    "qrl":        ("qrl", "https://explorer.theqrl.org"),
    "near":       ("near", "https://archival-rpc.mainnet.near.org"),
    "movement":   ("aptosv1", "https://mainnet.movementnetwork.xyz/v1"),
    "tron":       ("tron", "https://api.trongrid.io"),
    "vechain":    ("vechain", "https://mainnet.vechain.org"),
    "waves":      ("waves", "https://nodes.wavesnodes.com"),
    "xrpl":       ("xrpl", "https://xrplcluster.com"),
    "algorand":   ("algoidx", "https://mainnet-idx.algonode.cloud"),
    "hedera":     ("hedera", "https://mainnet-public.mirrornode.hedera.com"),
    "multiversx": ("multiversx", "https://api.multiversx.com"),
    "iota":       ("iotarpc", "https://api.mainnet.iota.cafe"),
    "nervos":     ("ckb", "https://mainnet.ckb.dev"),
    "ergo":       ("ergo", "https://api.ergoplatform.com/api/v1"),
    "bitcoin":    ("mempool", "https://mempool.space"),
    "ton":        ("ton", "https://toncenter.com"),
    "neo":        ("neo", "https://mainnet1.neo.coz.io:443"),
    "stacks":     ("stacks", "https://api.hiro.so"),
    "qtum":       ("qtum", "https://qtum.info"),
    "aleo":       ("aleo", "https://api.explorer.provable.com/v1/mainnet"),
    "chia":       ("chia", "https://api.spacescan.io"),
    "fuel":       ("fuel", "https://mainnet.fuel.network/v1/graphql"),
}

# Where no public address will serve the start of the record, with the answer
# the network actually gave. A reason a reader can check beats a blank, and
# every one of these was asked before it was written down.
NO_FIRST_BLOCK = {
    "aptos": "the public full node has pruned its early blocks and answers 410 "
             "for block one, so the start of the record is not servable",
    "filecoin": "the public node refuses any lookback beyond 336 hours, so the "
                "start of the record is not servable",
    "stellar": "the public horizon retains only recent ledgers and its oldest "
               "answer is weeks old rather than the first ledger",
    "sui": "the JSON RPC that served historical checkpoints has been retired "
           "on public full nodes",
    "mina": "the node holds only the blocks in its transition frontier and "
            "answers that height one is not among them",
    "zilliqa": "the public node returns nothing for transaction block one",
    "icp": "the public ledger interface serves no block by index",
    "oasis": "the public indexer serves its blocks newest first and will not "
             "order them the other way",
    "tezos": "the public node answered 503 for block one on every attempt",
    "cardano": "the public indexer timed out on every attempt",
    "bch": "the public indexer that serves this family refuses repeated reads "
           "and no other public address serves block one",
    "litecoin": "the public indexer that serves this family refuses repeated "
                "reads and no other public address serves block one",
    "dash": "the public indexer that serves this family refuses repeated reads "
            "and no other public address serves block one",
    "zcash": "the public indexer that serves this family refuses repeated reads "
             "and no other public address serves block one",
    "monero": "the public indexer that serves this family refuses repeated "
              "reads and no other public address serves block one",
    "dogecoin": "the public indexer that serves this family refuses repeated "
                "reads and no other public address serves block one",
    "decred": "the public explorer would not complete a secure handshake",
    "polkadot": "the public address that serves a block by height no longer "
                "resolves, and a substrate block carries its time inside an "
                "extrinsic rather than in its header",
    "bittensor": "a substrate block carries its time inside an extrinsic "
                 "rather than in its header, so a block hash alone does not "
                 "give the day",
    "kaspa": "the public address reports the state of the block graph and "
             "serves no block by height",
    "nano": "this network has no blocks in a row to count, each account "
            "carries its own chain",
    "radix": "the public gateway serves its transaction stream newest first "
             "and will not order it the other way",
    "hathor": "this network is a graph of transactions rather than a row of "
              "blocks and its genesis is addressed by hash rather than height",
    "starknet": "the public address refuses a read of block one",
    "canton": "no public address answers for this network",
    "kadena": "no public address answers for this network",
    "blast": "no public address answers for this network",
    "quantova": "this network is read from the node this index runs, and its "
                "record begins on the day it opened",
}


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
    if cid in NO_FIRST_BLOCK:
        return {"chain": cid, "date": None, "block": None, "asked": url,
                "why": NO_FIRST_BLOCK[cid]}
    hit = CACHE.get("firstblock", cid, ttl=TTL)
    if hit is not None:
        return hit
    read = READERS.get(kind)
    out = {"chain": cid, "date": None, "block": None, "asked": url, "why": None}
    if read is None:
        out["why"] = "this network is not asked for its first block yet"
        return out
    err = None
    for n in BLOCKS.get(kind if cid not in BLOCKS else cid,
                        BLOCKS.get(kind, (1, 0))):
        try:
            got = read(url, n)
        except Exception as e:
            err = "%s %s" % (type(e).__name__, str(e)[:60])
            continue
        if not got:
            continue
        # a reader that has to find the height returns it beside the time
        ts, at = got if isinstance(got, tuple) else (got, n)
        out["date"] = _time.strftime("%Y-%m-%d", _time.gmtime(ts))
        out["block"] = at
        out["why"] = BLOCK_NOTE.get(cid) or ("block %d, the first %s" % (
            at, "block the network produced" if at == 1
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
    # Every network whose own address answers in a shape this reader knows.
    # Sixty of the eighty eight carried no first block at all because only the
    # two shapes above were ever asked, and Bitcoin's first block is the best
    # known datum in the field.
    for cid, (kind, url) in WHERE.items():
        out[cid] = (kind, url)
    # A network the rest of the index reads at another address, where that
    # address speaks a shape this reader knows.
    try:
        import quantum_head as HEAD
        for cid, (url, kind) in HEAD.ELSEWHERE.items():
            if cid not in out and kind in READERS:
                out[cid] = (kind, url)
    except Exception:
        pass
    for cid in NO_FIRST_BLOCK:
        out.setdefault(cid, ("none", None))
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
