# -*- coding: utf-8 -*-
"""A public endpoint for every network on the board.

A chain that cannot be asked what it is running cannot be placed, and a chain
that cannot be placed shows a dash on every layer. Forty nine of the sixty two
networks here were in that state for no better reason than that nobody had
written their address down.

Every endpoint below is public, free and documented by the project itself.
Nothing here needs a key, an account or a plan. That is what the open part of
open source is for, and an index that leaves a chain unread while its node is
answering questions all day has no excuse.

Networks are grouped by the shape of the question rather than by the chain,
because an Ethereum compatible node answers web3_clientVersion whoever runs
it, a Cosmos node answers on a rest path, and a Substrate node answers
system_version. Three shapes cover most of the board.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.

# Ethereum compatible, asked over JSON-RPC for the client string
EVM = {
  "ethereum":  "https://ethereum-rpc.publicnode.com",
  "etc":       "https://etc.rivet.link",
  "bnb":       "https://bsc-dataseed.bnbchain.org",
  "polygon":   "https://polygon-rpc.com",
  "avalanche": "https://api.avax.network/ext/bc/C/rpc",
  "gnosis":    "https://rpc.gnosischain.com",
  "cronos":    "https://evm.cronos.org",
  "kaia":      "https://public-en.node.kaia.io",
  "harmony":   "https://api.harmony.one",
  "sonic":     "https://rpc.soniclabs.com",
  "theta":     "https://eth-rpc-api.thetatoken.org/rpc",
  "conflux":   "https://evm.confluxrpc.com",
  "astar":     "https://evm.astar.network",
  "flow":      "https://mainnet.evm.nodes.onflow.org",
  "arbitrum":  "https://arb1.arbitrum.io/rpc",
  "optimism":  "https://mainnet.optimism.io",
  "base":      "https://mainnet.base.org",
  "linea":     "https://rpc.linea.build",
  "mantle":    "https://rpc.mantle.xyz",
  "scroll":    "https://rpc.scroll.io",
  "zksync":    "https://mainnet.era.zksync.io",
  "berachain": "https://rpc.berachain.com",
  "vechain":   "https://mainnet.vechain.org",
  # Added after a count showed twenty seven of the eighty eight networks on
  # this board could not be asked what they run at all. A chain nobody can ask
  # has no confirmed running build, so it was unplaced and withheld, and the
  # reader saw a gap where the reason belonged. Each address below was asked
  # before it was written here and answered with a client string.
  "taiko":      "https://rpc.mainnet.taiko.xyz",
  "metis":      "https://andromeda.metis.io/?owner=1088",
  "immutable":  "https://rpc.immutable.com",
  "ronin":      "https://api.roninchain.com/rpc",
  "worldchain": "https://worldchain-mainnet.g.alchemy.com/public",
  "story":      "https://mainnet.storyrpc.io",
  "plume":      "https://rpc.plume.org",
  "oasys":      "https://rpc.mainnet.oasys.games",
  "monad":      "https://rpc.monad.xyz",
  "hyperliquid":"https://rpc.hyperliquid.xyz/evm",
}

# Cosmos SDK, asked over REST for the node info document
COSMOS = {
  "cosmos":    "https://cosmos-rest.publicnode.com",
  "injective": "https://sentry.lcd.injective.network",
  "celestia":  "https://celestia-rest.publicnode.com",
  "sei":       "https://sei-rest.publicnode.com",
  # These three answer with a name, a version and the git commit the build was
  # made from, which is the whole of the first half of the proof in one reply.
  "osmosis":   "https://osmosis-rest.publicnode.com",
  "kava":      "https://kava-rest.publicnode.com",
  "dymension": "https://dymension.api.onfinality.io/rest/public",
}

# Substrate, asked over JSON-RPC for the runtime version string
SUBSTRATE = {
  "polkadot":  "https://rpc.polkadot.io",
  "bittensor": "https://entrypoint-finney.opentensor.ai:443",
}

# Everything with a shape of its own, named with the method that answers
OWN = {
  "bitcoin":   ("https://mempool.space/api/v1/difficulty-adjustment", "get"),
  "litecoin":  ("https://litecoinspace.org/api/blocks/tip/height", "get"),
  "dogecoin":  ("https://dogechain.info/api/v1/block/count", "get"),
  "bch":       ("https://api.blockchair.com/bitcoin-cash/stats", "get"),
  "zcash":     ("https://api.blockchair.com/zcash/stats", "get"),
  "monero":    ("https://api.blockchair.com/monero/stats", "get"),
  "xrpl":      ("https://s1.ripple.com:51234/", "xrpl"),
  "stellar":   ("https://horizon.stellar.org/", "get"),
  "algorand":  ("https://mainnet-api.algonode.cloud/versions", "get"),
  "cardano":   ("https://api.koios.rest/api/v1/tip", "get"),
  # The head of the chain says a block is being made and says nothing about
  # the build making it, so Tezos was read from its tags instead and that
  # project publishes placeholders numbered in the tens of thousands. An
  # Octez node states its version outright.
  "tezos":     ("https://rpc.tzkt.io/mainnet/version", "get"),
  "near":      ("https://rpc.mainnet.near.org", "near"),
  "solana":    ("https://api.mainnet-beta.solana.com", "solana"),
  "aptos":     ("https://fullnode.mainnet.aptoslabs.com/v1", "get"),
  "sui":       ("https://graphql.mainnet.sui.io/graphql", "suigql"),
  "ton":       ("https://toncenter.com/api/v2/getMasterchainInfo", "get"),
  "tron":      ("https://api.trongrid.io/wallet/getnodeinfo", "get"),
  "hedera":    ("https://mainnet-public.mirrornode.hedera.com/api/v1/network/nodes?limit=1", "get"),
  "icp":       ("https://ic0.app/api/v2/status", "get"),
  "filecoin":  ("https://api.node.glif.io/rpc/v1", "filecoin"),
  "stacks":    ("https://api.hiro.so/v2/info", "get"),
  "kaspa":     ("https://api.kaspa.org/info/blockdag", "get"),
  "mina":      ("https://api.minascan.io/node/mainnet/v1/graphql", "get"),
  "multiversx":("https://api.multiversx.com/network/config", "get"),
  "waves":     ("https://nodes.wavesnodes.com/node/version", "get"),
  "neo":       ("https://mainnet1.neo.coz.io:443", "neo"),
  "zilliqa":   ("https://api.zilliqa.com/", "zilliqa"),
  "iota":      ("https://api.mainnet.iota.cafe", "sui"),
  "oasis":     ("https://nexus.oasis.io/v1/", "get"),
  "starknet":  ("https://starknet-mainnet.public.blastapi.io", "starknet"),
  "aleo":      ("https://api.explorer.provable.com/v1/mainnet/latest/height", "get"),
  "dash":      ("https://api.blockchair.com/dash/stats", "get"),
  "decred":    ("https://dcrdata.decred.org/api/status", "get"),
  "ergo":      ("https://api.ergoplatform.com/info", "get"),
  "hathor":    ("https://node1.mainnet.hathor.network/v1a/version", "get"),
  # The QRL node states its own version in the status document its explorer
  # serves, so this network answers the first half of the proof outright.
  "qrl":       ("https://explorer.theqrl.org/api/status", "get"),
  "qtum":      ("https://qtum.info/api/info", "get"),
  "movement":  ("https://mainnet.movementnetwork.xyz/v1", "get"),
  "radix":     ("https://mainnet.radixdlt.com/status/gateway-status", "radix"),
  "nervos":    ("https://mainnet.ckb.dev/rpc", "ckb"),
  "nano":      ("https://rpc.nano.to", "nano"),
  "fuel":      ("https://mainnet.fuel.network/v1/graphql", "fuel"),
}


# Networks that cannot be asked, with the reason, because an unanswerable
# network and an unasked one look identical on a board and are not the same
# thing at all. A reader is owed the difference.
NO_ENDPOINT = {
  "chia":     "the full node RPC is secured with mutual TLS by design and is "
              "not exposed to the internet, so no public address answers what "
              "a Chia node is running",
  "canton":   "the network is permissioned and its scan interface refuses an "
              "anonymous caller, so what its validators run cannot be read "
              "from outside",
  "blast":    "every public address this network had has been withdrawn. Two "
              "providers answer that they no longer serve it, a third serves "
              "only paying callers, and the project's own address no longer "
              "resolves anywhere, so nothing can be asked what this network "
              "is running",
  "kadena":   "no address this network publishes resolves. The whole of the "
              "domain its nodes were served on has gone, so there is nothing "
              "left to ask",
}


# A single address is a single point of failure, and ten networks went silent
# on this board because one operator was down or had moved. Each network keeps
# a second and sometimes a third address, tried in turn, so one provider going
# away costs the index nothing.
FALLBACK = {
  "dogecoin":  [("https://api.blockchair.com/dogecoin/stats", "get")],
  "etc":       [("https://etc.etcdesktop.com", "evm"),
                ("https://besu-de.etc-network.info", "evm")],
  "vechain":   [("https://mainnet.vechain.org/blocks/best", "get")],
  # Kaia answers klay_clientVersion rather than the Ethereum spelling, which
  # is the only reason it read as silent on a node that was answering all day.
  "kaia":      [("https://public-en.node.kaia.io", "klay")],
  "tezos":     [("https://mainnet.smartpy.io/version", "get"),
                ("https://rpc.tzkt.io/mainnet/chains/main/blocks/head/header", "get")],
  "polygon":   [("https://1rpc.io/matic", "evm"),
                ("https://polygon-bor-rpc.publicnode.com", "evm")],
  "mina":      [("https://api.minascan.io/node/mainnet/v1/graphql", "graphql"),
                ("https://api.blockberry.one/mina-mainnet/v1/block/latest", "get")],
  "starknet":  [("https://starknet.drpc.org", "starknetid"),
                ("https://free-rpc.nethermind.io/mainnet-juno", "starknet"),
                ("https://rpc.starknet.lava.build", "starknet")],
  "sui":       [("https://fullnode.mainnet.sui.io:443", "suiid"),
                ("https://sui-rpc.publicnode.com", "suiid")],
  # every public Blast address this index knew is gone. The two providers that
  # ran one answer that they have withdrawn it, a third serves only paying
  # callers and the project's own address no longer resolves anywhere. The
  # chain is left unplaced and says so rather than carrying a figure read from
  # a release nobody confirmed is running.
  "iota":      [("https://api.mainnet.iota.cafe", "suiid")],
}


def all_endpoints():
    """Every network and the addresses it can be asked on."""
    out = {}
    for cid, url in EVM.items():
        out.setdefault(cid, []).append((url, "evm"))
    for cid, url in COSMOS.items():
        out.setdefault(cid, []).append(
            (url.rstrip("/") + "/cosmos/base/tendermint/v1beta1/node_info", "get"))
    for cid, url in SUBSTRATE.items():
        out.setdefault(cid, []).append((url, "substrate"))
    for cid, (url, how) in OWN.items():
        out.setdefault(cid, []).append((url, how))
    for cid, lst in FALLBACK.items():
        for url, how in lst:
            if (url, how) not in out.setdefault(cid, []):
                out[cid].append((url, how))
    return out


def covered():
    return set(all_endpoints())


import concurrent.futures as _fut
import json as _json
import urllib.request as _url

_UA = {"User-Agent": "GLERX-quantum-oracle/1.0 (reference index, glerx.com)"}


def _fetch(url, body=None, timeout=18):
    h = dict(_UA)
    data = None
    if body is not None:
        data = _json.dumps(body).encode("utf-8")
        h["Content-Type"] = "application/json"
    req = _url.Request(url, data=data, headers=h)
    with _url.urlopen(req, timeout=timeout) as f:
        raw = f.read().decode("utf-8", "replace")
    try:
        return _json.loads(raw)
    except Exception:
        return raw


def _fetch_header(url, body, name):
    """An answer plus one of its response headers.

    Sui withdrew JSON-RPC from every public full node and its graph interface
    publishes no version field at all, so the network read as silent and was
    withheld while it was answering every request put to it. Every answer it
    gives carries the build in a header, the release and the commit it was made
    from, and a header is the network's own statement exactly as a body is.
    """
    h = dict(_UA)
    h["Content-Type"] = "application/json"
    req = _url.Request(url, data=_json.dumps(body).encode("utf-8"), headers=h)
    with _url.urlopen(req, timeout=18) as f:
        said = f.headers.get(name)
        raw = f.read().decode("utf-8", "replace")
    try:
        out = _json.loads(raw)
    except Exception:
        out = None
    if not isinstance(out, dict):
        out = {}
    if said:
        out["version"] = said
    return out


# Each shape, asked the way that shape expects. The answer is returned whole
# and read elsewhere, so adding a network means adding an address rather than
# teaching this file about another chain.
def ask(url, how):
    if how == "evm":
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "web3_clientVersion", "params": []})
    if how == "substrate":
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "system_version", "params": []})
    if how == "solana":
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "getVersion", "params": []})
    if how == "near":
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "status", "params": [None]})
    if how == "sui":
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "rpc.discover", "params": []})
    if how == "xrpl":
        return _fetch(url, {"method": "server_info", "params": [{}]})
    if how == "filecoin":
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "Filecoin.Version", "params": []})
    if how == "neo":
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "getversion", "params": []})
    if how == "zilliqa":
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "GetBlockchainInfo", "params": [""]})
    if how == "klay":
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "klay_clientVersion", "params": []})
    if how == "suigql":
        return _fetch_header(url, {"query": "{chainIdentifier}"},
                             "x-sui-rpc-version")
    if how == "suiid":
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "sui_getChainIdentifier", "params": []})
    if how == "graphql":
        return _fetch(url, {"query": "{ daemonStatus { commitId } }"})
    if how == "starknet":
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "starknet_specVersion", "params": []})
    if how == "starknetid":
        # Not every Starknet provider serves the version method, and the two
        # that did have both gone. Asking which chain is answering proves the
        # network is up, which is what the tier is read from, and the build
        # then comes from the newest tag like any network that will not say.
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "starknet_chainId", "params": []})
    if how == "radix":
        # the gateway answers only to a post, and an empty body is the whole
        # of the request it wants
        return _fetch(url, {})
    if how == "ckb":
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "local_node_info", "params": []})
    if how == "nano":
        return _fetch(url, {"action": "version"})
    if how == "fuel":
        return _fetch(url, {"query": "{nodeInfo{nodeVersion}}"})
    return _fetch(url)


def answers(cid):
    """Whether a network answers, and what it said, without reading into it."""
    for url, how in all_endpoints().get(cid, []):
        try:
            a = ask(url, how)
        except Exception as e:
            continue
        if a is None:
            continue
        if isinstance(a, dict) and a.get("error") and not a.get("result"):
            continue
        return {"ok": True, "endpoint": url, "how": how, "answer": a}
    return {"ok": False, "endpoint": None, "how": None, "answer": None}


def sweep(cids, workers=10):
    """Every network asked at once, so the whole board is read in a minute."""
    out = {}
    with _fut.ThreadPoolExecutor(max_workers=workers) as ex:
        for cid, r in zip(cids, ex.map(answers, cids)):
            out[cid] = r
    return out
