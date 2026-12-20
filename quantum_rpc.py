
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
  "blast":     "https://rpc.blast.io",
  "zksync":    "https://mainnet.era.zksync.io",
  "berachain": "https://rpc.berachain.com",
  "vechain":   "https://mainnet.vechain.org",
}

# Cosmos SDK, asked over REST for the node info document
COSMOS = {
  "cosmos":    "https://cosmos-rest.publicnode.com",
  "injective": "https://sentry.lcd.injective.network",
  "celestia":  "https://celestia-rest.publicnode.com",
  "sei":       "https://sei-rest.publicnode.com",
}

# Substrate, asked over JSON-RPC for the runtime version string
SUBSTRATE = {
  "polkadot":  "https://rpc.polkadot.io",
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
  "tezos":     ("https://rpc.tzkt.io/mainnet/chains/main/blocks/head/header", "get"),
  "near":      ("https://rpc.mainnet.near.org", "near"),
  "solana":    ("https://api.mainnet-beta.solana.com", "solana"),
  "aptos":     ("https://fullnode.mainnet.aptoslabs.com/v1", "get"),
  "sui":       ("https://fullnode.mainnet.sui.io:443", "sui"),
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
  "kadena":    ("https://api.chainweb.com/chainweb/0.0/mainnet01/cut", "get"),
  "iota":      ("https://api.mainnet.iota.cafe", "sui"),
  "oasis":     ("https://nexus.oasis.io/v1/", "get"),
  "starknet":  ("https://starknet-mainnet.public.blastapi.io", "starknet"),
  "aleo":      ("https://api.explorer.provable.com/v1/mainnet/latest/height", "get"),
}


FALLBACK = {
  "dogecoin":  [("https://api.blockchair.com/dogecoin/stats", "get")],
  "etc":       [("https://etc.etcdesktop.com", "evm"),
                ("https://besu-de.etc-network.info", "evm")],
  "vechain":   [("https://mainnet.vechain.org/blocks/best", "get")],
  # Kaia answers klay_clientVersion rather than the Ethereum spelling, which
  # is the only reason it read as silent on a node that was answering all day.
  "kaia":      [("https://public-en.node.kaia.io", "klay")],
  "kadena":    [("https://api.chainweb.com/chainweb/0.0/mainnet01/cut", "get"),
                ("https://estats.chainweb.com/info", "get")],
  "polygon":   [("https://1rpc.io/matic", "evm"),
                ("https://polygon-bor-rpc.publicnode.com", "evm")],
  "mina":      [("https://api.minascan.io/node/mainnet/v1/graphql", "graphql"),
                ("https://api.blockberry.one/mina-mainnet/v1/block/latest", "get")],
  "starknet":  [("https://free-rpc.nethermind.io/mainnet-juno", "starknet"),
                ("https://rpc.starknet.lava.build", "starknet")],
  "sui":       [("https://fullnode.mainnet.sui.io:443", "suiid"),
                ("https://sui-rpc.publicnode.com", "suiid")],
  "blast":     [("https://rpc.ankr.com/blast", "evm"),
                ("https://blastl2-mainnet.public.blastapi.io", "evm")],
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
    if how == "suiid":
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "sui_getChainIdentifier", "params": []})
    if how == "graphql":
        return _fetch(url, {"query": "{ daemonStatus { commitId } }"})
    if how == "starknet":
        return _fetch(url, {"jsonrpc": "2.0", "id": 1,
                            "method": "starknet_specVersion", "params": []})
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
