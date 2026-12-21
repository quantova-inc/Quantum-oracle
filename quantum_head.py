# -*- coding: utf-8 -*-
"""Where each chain's head is, and whether it is moving.

An endpoint answering is not a network running. A node can answer every
question put to it from a database that stopped advancing a week ago, and an
index that reads such a node as a live mainnet is publishing the opposite of
what is true. The head is asked twice a few seconds apart, and a chain that
answers without moving is recorded as answering and halted.

Eighty seven of the eighty eight networks on this board carried no height at
all, because only the one chain with a probe of its own was ever asked. Every
other network was read as mainnet on the strength of a reply.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import json as _json
import re as _re
import time as _time
import urllib.request as _url

import quantum_rpc as RPC

_UA = {"User-Agent": "GLERX-quantum-oracle/1.0 (reference index, glerx.com)"}
GAP = 4.0


def _post(url, body, timeout=18):
    h = dict(_UA)
    h["Content-Type"] = "application/json"
    req = _url.Request(url, data=_json.dumps(body).encode("utf-8"), headers=h)
    with _url.urlopen(req, timeout=timeout) as f:
        return _json.loads(f.read().decode("utf-8", "replace"))


def _get(url, timeout=18):
    req = _url.Request(url, headers=dict(_UA))
    with _url.urlopen(req, timeout=timeout) as f:
        raw = f.read().decode("utf-8", "replace")
    try:
        return _json.loads(raw)
    except Exception:
        return raw


def _int(v):
    """A height out of whatever shape it arrived in."""
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v if v > 0 else None
    if isinstance(v, float):
        return int(v) if v > 0 else None
    if isinstance(v, str):
        t = v.strip()
        try:
            if t.lower().startswith("0x"):
                n = int(t, 16)
            else:
                n = int(t)
        except Exception:
            return None
        return n if n > 0 else None
    return None


# Where a height sits in each answer. Every path here was asked before it was
# written down, exactly as the version paths were, because a number recovered
# by pattern out of a serialised answer is how a chain id once got published
# as a version.
HEIGHT = (
    ("result", "number"), ("result", "last", "seqno"),
    ("result", "Height"), ("result", "block_number"),
    ("result", "tip_block_number"), ("result",),
    ("block", "header", "height"), ("block_height",), ("blockHeight",),
    ("sync_info", "latest_block_height"),
    ("result", "sync_info", "latest_block_height"),
    ("data", "blocks"), ("data", "best_block_height"),
    ("blocks",), ("block_no",), ("fullHeight",), ("height",),
    ("stacks_tip_height",), ("blueScore",), ("virtualDaaScore",),
    ("info", "blocks"), ("ledger_version",), ("ledger_state", "state_version"),
    ("last_round",), ("lastRound",),
    ("ledger_latest_ledger",), ("core_latest_ledger",),
    ("NumTxBlocks",), ("result", "NumTxBlocks"),
    ("count",), ("data", "chain", "latestBlock", "height"),
    ("validated_ledger", "seq"), ("result", "info", "validated_ledger", "seq"),
    ("block_header", "raw_data", "number"),
    ("data", "checkpoint", "sequenceNumber"),
    ("absolute_slot",),
    # Each of these was read off the answer itself before it was written here.
    ("node_height",), ("db_height",),          # decred
    ("level",),                                 # tezos, an Octez block header
    ("last-round",),                            # algorand, hyphenated
    ("blocks", 0, "number"),                    # hedera, newest block first
    ("blocks", 0, "height"),                    # oasis
    ("block_height", 0, 1),                     # internet computer
    ("data", "bestChain", 0, "protocolState", "consensusState", "blockHeight"),
    ("number",),                                # vechain
    ("head_height",),                           # quantova
    ("blockheight",),                           # qrl
)

CHAIN_ID = (
    ("result",), ("chain_id",), ("block", "header", "chain_id"),
    ("default_node_info", "network"), ("node_info", "network"),
    ("chainId",), ("data", "chainIdentifier"), ("network_identifier", "network"),
    ("result", "chain_id"), ("genesis_hash",),
)


def _dig(ans, paths, want_int):
    if not isinstance(ans, dict):
        return _int(ans) if want_int else None
    for path in paths:
        cur = ans
        ok = True
        for k in path:
            if isinstance(k, int):
                if isinstance(cur, (list, tuple)) and len(cur) > k:
                    cur = cur[k]
                    continue
                ok = False
                break
            if isinstance(cur, dict) and k in cur:
                cur = cur[k]
            else:
                ok = False
                break
        if not ok:
            continue
        if want_int:
            n = _int(cur)
            if n:
                return n
        elif isinstance(cur, (str, int)) and str(cur).strip():
            return str(cur)[:64]
    return None


def height_from(ans):
    """A head height out of an answer, where the answer carries one."""
    return _dig(ans, HEIGHT, True)


def chain_id_from(ans):
    """The name or number a network calls itself, where it says one."""
    return _dig(ans, CHAIN_ID, False)


# Networks whose ordinary answer carries no height, each with the call that
# does. Written down one at a time and every one of them asked first.
ASK = {
    "evm":       lambda u: _post(u, {"jsonrpc": "2.0", "id": 1,
                                     "method": "eth_blockNumber", "params": []}),
    "klay":      lambda u: _post(u, {"jsonrpc": "2.0", "id": 1,
                                     "method": "klay_blockNumber", "params": []}),
    "cosmos":    lambda u: _get(u.rstrip("/").replace(
                     "/cosmos/base/tendermint/v1beta1/node_info", "") +
                     "/cosmos/base/tendermint/v1beta1/blocks/latest"),
    "substrate": lambda u: _post(u, {"jsonrpc": "2.0", "id": 1,
                                     "method": "chain_getHeader", "params": []}),
    "solana":    lambda u: _post(u, {"jsonrpc": "2.0", "id": 1,
                                     "method": "getSlot", "params": []}),
    "near":      lambda u: _post(u, {"jsonrpc": "2.0", "id": 1,
                                     "method": "status", "params": [None]}),
    "neo":       lambda u: _post(u, {"jsonrpc": "2.0", "id": 1,
                                     "method": "getblockcount", "params": []}),
    "filecoin":  lambda u: _post(u, {"jsonrpc": "2.0", "id": 1,
                                     "method": "Filecoin.ChainHead", "params": []}),
    "ckb":       lambda u: _post(u, {"jsonrpc": "2.0", "id": 1,
                                     "method": "get_tip_block_number", "params": []}),
    "nano":      lambda u: _post(u, {"action": "block_count"}),
    "fuel":      lambda u: _post(u, {"query": "{chain{latestBlock{height}}}"}),
    "xrpl":      lambda u: _post(u, {"method": "server_info", "params": [{}]}),
    "zilliqa":   lambda u: _post(u, {"jsonrpc": "2.0", "id": 1,
                                     "method": "GetBlockchainInfo", "params": [""]}),
    "radix":     lambda u: _post(u, {}),
    "suigql":    lambda u: _post(u, {"query": "{checkpoint{sequenceNumber}}"}),
    "sui":       lambda u: _post(u, {"jsonrpc": "2.0", "id": 1,
                                     "method": "sui_getLatestCheckpointSequenceNumber",
                                     "params": []}),
    "starknetid": lambda u: _post(u, {"jsonrpc": "2.0", "id": 1,
                                      "method": "starknet_blockHashAndNumber",
                                      "params": []}),
    "starknet":  lambda u: _post(u, {"jsonrpc": "2.0", "id": 1,
                                     "method": "starknet_blockHashAndNumber",
                                     "params": []}),
    "get":       lambda u: _get(u),
}

# Where the ordinary address holds no height but another one does. The address
# this index already reads is preferred wherever it carries the number.
ELSEWHERE = {
    "algorand":  ("https://mainnet-api.algonode.cloud/v2/status", "get"),
    "stellar":   ("https://horizon.stellar.org/", "get"),
    "tron":      ("https://api.trongrid.io/wallet/getnowblock", "get"),
    "tezos":     ("https://rpc.tzkt.io/mainnet/chains/main/blocks/head/header", "get"),
    "aptos":     ("https://fullnode.mainnet.aptoslabs.com/v1", "get"),
    "movement":  ("https://mainnet.movementnetwork.xyz/v1", "get"),
    "hathor":    ("https://node1.mainnet.hathor.network/v1a/status", "get"),
    "mina":      ("https://api.minascan.io/node/mainnet/v1/graphql", "graphqlmina"),
    "hedera":    ("https://mainnet-public.mirrornode.hedera.com/api/v1/blocks?limit=1&order=desc", "get"),
    "bitcoin":   ("https://mempool.space/api/blocks/tip/height", "get"),
    "icp":       ("https://ledger-api.internetcomputer.org/blocks?limit=1&offset=0", "get"),
    "oasis":     ("https://nexus.oasis.io/v1/consensus/blocks?limit=1", "get"),
    "waves":     ("https://nodes.wavesnodes.com/blocks/height", "get"),
    "multiversx": ("https://api.multiversx.com/stats", "get"),
    "iota":      ("https://api.mainnet.iota.cafe", "iota"),
    "ergo":      ("https://api.ergoplatform.com/api/v1/networkState", "get"),
    "dogecoin":  ("https://api.blockchair.com/dogecoin/stats", "get"),
    "etc":       ("https://etc.etcdesktop.com", "evm"),
    "vechain":   ("https://mainnet.vechain.org/blocks/best", "get"),
    "polygon":   ("https://polygon-bor-rpc.publicnode.com", "evm"),
    "icp":       ("https://ic-api.internetcomputer.org/api/v3/block-heights?format=json", "get"),
    "quantova":  ("http://127.0.0.1:8646/v1/node_info", "post"),
    "qrl":       ("https://explorer.theqrl.org/api/blockheight", "get"),
}
# A post with an empty body, which is the whole of what this node wants.
ASK["post"] = lambda u: _post(u, {})
ASK["iota"] = lambda u: _post(u, {
    "jsonrpc": "2.0", "id": 1,
    "method": "iota_getLatestCheckpointSequenceNumber", "params": []})

# Networks whose head this reader cannot reach, each with the reason, because
# a head nobody asked for and a head nobody can get look identical otherwise.
NO_HEAD = {
    "starknet": "no public Starknet provider still serves a block number "
                "method without a key, so the chain can be shown to be "
                "answering but not shown to be moving",
    "hathor":   "the network is a graph rather than a chain and its public "
                "node publishes no single head this reader can compare "
                "between passes",
}
ASK["graphqlmina"] = lambda u: _post(u, {
    "query": "{bestChain(maxLength:1){protocolState{consensusState{blockHeight}}}}"})


def _address(cid):
    """The address and shape this network is asked for its head."""
    if cid in ELSEWHERE:
        return ELSEWHERE[cid]
    if cid in RPC.EVM:
        return RPC.EVM[cid], "evm"
    if cid in RPC.COSMOS:
        return RPC.COSMOS[cid], "cosmos"
    if cid in RPC.SUBSTRATE:
        return RPC.SUBSTRATE[cid], "substrate"
    if cid in RPC.OWN:
        return RPC.OWN[cid]
    return None, None


def once(cid):
    """One reading of the head, with the address that gave it."""
    if cid in NO_HEAD:
        return {"height": None, "chain_id": None, "asked": None,
                "why": NO_HEAD[cid]}
    url, how = _address(cid)
    if not url:
        return {"height": None, "chain_id": None, "asked": None,
                "why": "this network has no address to ask"}
    fn = ASK.get(how) or ASK["get"]
    try:
        ans = fn(url)
    except Exception as e:
        return {"height": None, "chain_id": None, "asked": url,
                "why": "the head could not be read, %s" % type(e).__name__}
    h = height_from(ans)
    if h is None and isinstance(ans, str):
        m = _re.search(r"\d{3,}", ans)
        if m:
            h = int(m.group(0))
    if h is None and isinstance(ans, list) and ans:
        h = height_from(ans[0]) if isinstance(ans[0], dict) else None
    return {"height": h, "chain_id": chain_id_from(ans), "asked": url,
            "why": None if h else "the answer carried no head this reader could read"}


def head(cid, gap=GAP, was=None):
    """Where the head is, and whether it has moved since anyone last looked.

    Four seconds is long enough to see an Ethereum block and nowhere near long
    enough to see a Bitcoin one, so reading a chain twice a few seconds apart
    and calling it halted when the number is the same is wrong for every chain
    with a slow block. Bitcoin, Litecoin, Zcash and Monero were all being
    recorded as answering and not advancing while they were running normally.

    The strong reading is the previous pass. An hour and a half is longer than
    any block time on this board, so a head higher than it was then is a chain
    that is unquestionably producing. The four second reading is kept because
    it is a cheap positive for a fast chain and saves the comparison entirely.
    """
    a = once(cid)
    a["height_at_last_pass"] = was
    if a["height"] is None:
        a["advancing"] = None
        a["moved"] = a.get("why")
        return a
    if was is not None and a["height"] > was:
        a["advancing"] = True
        a["moved"] = ("the head is higher than it was when this index last "
                      "read it")
        return a
    _time.sleep(gap)
    b = once(cid)
    a["height_again"] = b["height"]
    if b["height"] and b["height"] > a["height"]:
        a["advancing"] = True
        a["moved"] = "the head moved while it was being asked"
        return a
    if was is not None and a["height"] == was:
        a["advancing"] = False
        a["moved"] = ("the head is exactly where it was when this index last "
                      "read it, so this network is answering and not "
                      "advancing")
        return a
    a["advancing"] = None
    a["moved"] = ("the head did not move in the %d seconds it was watched, "
                  "and there is no earlier reading to compare it with yet"
                  % gap)
    return a


if __name__ == "__main__":
    import sys
    import concurrent.futures as cf
    import quantum_chains as CH
    want = sys.argv[1:] or CH.ordered()
    print("%-13s %-16s %-10s %-22s %s"
          % ("chain", "head", "advancing", "chain id", "why"))
    got = moving = 0
    with cf.ThreadPoolExecutor(max_workers=10) as ex:
        for cid, r in zip(want, ex.map(head, want)):
            if r["height"]:
                got += 1
            if r.get("advancing"):
                moving += 1
            print("%-13s %-16s %-10s %-22s %s"
                  % (cid, r["height"] if r["height"] else "none",
                     "" if r.get("advancing") is None
                     else ("yes" if r["advancing"] else "no"),
                     (r["chain_id"] or "")[:22], (r["why"] or "")[:44]))
    print("")
    print("%d of %d networks gave a head, %d of them moved while being asked"
          % (got, len(want), moving))
