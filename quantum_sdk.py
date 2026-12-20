import re

CLASSICAL_MARKERS = re.compile(
    r"secp256k1|secp256r1|\bed25519\b|sr25519|\becdsa\b|\bschnorr\b|"
    r"\bnoble/curves\b|noble/secp|\bbn254\b|\bbls12\b|tiny-secp|"
    r"\belliptic\b|\brsa\b|\bx25519\b",
    re.I)
PQ_MARKERS = re.compile(
    r"ml[-_]?dsa|dilithium|ml[-_]?kem|kyber|slh[-_]?dsa|sphincs|falcon|"
    r"fn[-_]?dsa|\bxmss\b|winternitz|\blms\b|liboqs|pqcrypto|pqclean",
    re.I)

SDKS = {
  "web3.js":        dict(name="Web3.js",       repo="web3/web3.js",            native=False,
                         archived=True, sunset="March 2025",
                         chains=["ethereum", "etc", "polygon", "arbitrum", "optimism",
                                 "scroll", "avalanche", "vechain", "tron", "hedera",
                                 "bnb", "cronos", "kaia", "harmony", "sonic",
                                 "theta", "conflux", "astar", "flow", "gnosis",
                                 "base", "blast", "linea", "mantle", "berachain"]),
  "ethers.js":      dict(name="ethers.js",     repo="ethers-io/ethers.js",     native=False,
                         chains=["ethereum", "etc", "polygon", "arbitrum", "optimism",
                                 "scroll", "avalanche", "zksync", "sei", "injective",
                                 "bnb", "cronos", "kaia", "harmony", "sonic",
                                 "base", "blast", "linea", "mantle", "berachain"]),
  # Alive, and it ships chain definitions covering most of the EVM networks on
  # this board, so it carries them rather than the archived kit above.
  "viem":           dict(name="viem",          repo="wevm/viem",               native=False,
                         chains=["ethereum", "etc", "polygon", "arbitrum", "optimism",
                                 "scroll", "avalanche", "bnb", "base", "blast",
                                 "linea", "mantle", "zksync", "berachain", "sonic",
                                 "cronos", "kaia", "harmony", "gnosis", "conflux",
                                 "astar", "flow", "celestia", "sei"]),
  "solana-web3":    dict(name="@solana/web3.js", repo="anza-xyz/kit", native=True,
                         chains=["solana"]),
  "algosdk":        dict(name="algosdk",       repo="algorand/js-algorand-sdk", native=True,
                         chains=["algorand"]),
  "polkadot.js":    dict(name="polkadot.js",   repo="polkadot-js/api",         native=True,
                         chains=["polkadot"]),
  "cosmjs":         dict(name="CosmJS",        repo="cosmos/cosmjs",           native=True,
                         chains=["cosmos", "celestia", "sei", "injective"]),
  "aptos-sdk":      dict(name="Aptos TS SDK",  repo="aptos-labs/aptos-ts-sdk", native=True,
                         chains=["aptos"]),
  "sui-sdk":        dict(name="Sui TS SDK",    repo="MystenLabs/ts-sdks",      native=True,
                         chains=["sui"]),
  "xrpl.js":        dict(name="xrpl.js",       repo="XRPLF/xrpl.js",           native=True,
                         chains=["xrpl"]),
  "stellar-sdk":    dict(name="Stellar SDK",   repo="stellar/js-stellar-sdk",  native=True,
                         chains=["stellar"]),
  "near-api-js":    dict(name="near-api-js",   repo="near/near-api-js",        native=True,
                         chains=["near"]),
  "cardano-sl":     dict(name="Cardano Serialization", repo="Emurgo/cardano-serialization-lib",
                         native=False, chains=["cardano"]),
  "tronweb":        dict(name="TronWeb",       repo="tronprotocol/tronweb",    native=True,
                         chains=["tron"]),
  "bitcoinjs":      dict(name="bitcoinjs-lib", repo="bitcoinjs/bitcoinjs-lib", native=False,
                         chains=["bitcoin", "litecoin", "dogecoin", "bch"]),
  # the kits the remaining networks are reached through, each read the same
  # way as the rest rather than assumed from what it is generally believed to do
  "zilliqa-js":     dict(name="zilliqa-js",    repo="Zilliqa/zilliqa-developer", native=True,
                         chains=["zilliqa"]),
  "tonweb":         dict(name="TonWeb",        repo="toncenter/tonweb",         native=True,
                         chains=["ton"]),
  "dfinity-agent":  dict(name="agent-js",      repo="dfinity/icp-js-core",         native=True,
                         chains=["icp"]),
  "mina-signer":    dict(name="mina-signer",   repo="o1-labs/o1js",             native=True,
                         chains=["mina"]),
  "stacks.js":      dict(name="Stacks.js",     repo="stx-labs/stacks.js",    native=True,
                         chains=["stacks"]),
  "neon-js":        dict(name="neon-js",       repo="CityOfZion/neon-js",       native=True,
                         chains=["neo"]),
  "waves-tx":       dict(name="waves-transactions", repo="wavesplatform/waves-transactions",
                         native=True, chains=["waves"]),
  "mx-sdk-js":      dict(name="mx-sdk-js",     repo="multiversx/mx-sdk-js-core", native=True,
                         chains=["multiversx"]),
  "starknet.js":    dict(name="starknet.js",   repo="starknet-foundation/starknet.js",  native=True,
                         chains=["starknet"]),
  "filecoin-js":    dict(name="filecoin.js",   repo="hugomrdias/filecoin",
                         native=False, chains=["filecoin"]),
  "monero-ts":      dict(name="monero-ts",     repo="woodser/monero-ts",        native=False,
                         chains=["monero"]),
  "zcash-rust":     dict(name="librustzcash",  repo="zcash/librustzcash",       native=True,
                         chains=["zcash"]),
  "kaspa-wasm":     dict(name="rusty-kaspa wasm", repo="kaspanet/rusty-kaspa",  native=True,
                         chains=["kaspa"]),
  "iota-sdk":       dict(name="IOTA SDK",      repo="iotaledger/iota",      native=True,
                         chains=["iota"]),
  "oasis-sdk":      dict(name="Oasis SDK",     repo="oasisprotocol/oasis-sdk",  native=True,
                         chains=["oasis"]),
  "pact-lang-api":  dict(name="pact-lang-api", repo="kadena-community/kadena.js",  native=True,
                         chains=["kadena"]),
  "aleo-sdk":       dict(name="Provable SDK",  repo="ProvableHQ/sdk",           native=True,
                         chains=["aleo"]),
  "tezos-taquito":  dict(name="Taquito",       repo="ecadlabs/taquito",         native=False,
                         chains=["tezos"]),
  # the two canonical names that are no longer where everyone assumes
  "web3.py":        dict(name="web3.py",       repo="ApeWorX/web3.py",          native=False,
                         chains=["ethereum", "polygon", "arbitrum", "optimism",
                                 "base", "bnb", "avalanche", "gnosis"]),
  "web3j":          dict(name="web3j",         repo="LFDT-web3j/web3j",         native=False,
                         chains=["ethereum", "polygon", "bnb", "avalanche",
                                 "arbitrum", "optimism", "base"]),
  "solders":        dict(name="solders",       repo="kevinheavey/solders",      native=False,
                         chains=["solana"]),
  "cosmpy":         dict(name="CosmPy",        repo="fetchai/cosmpy",           native=False,
                         chains=["cosmos", "celestia", "sei", "injective"]),
  "injective-ts":   dict(name="injective-ts",  repo="InjectiveLabs/injective-ts", native=True,
                         chains=["injective"]),
  "sei-js":         dict(name="sei-js",        repo="sei-protocol/sei-js",      native=True,
                         chains=["sei"]),
  "qcore.js":       dict(name="QCore.js",      repo="Quantova/QCore.js",       native=True,
                         chains=["quantova"]),
  "qcore.rs":       dict(name="QCore.rs",      repo="Quantova/QCore.rs",       native=True,
                         chains=["quantova"]),
  "qcore.py":       dict(name="QCore.py",      repo="Quantova/QCore.py",       native=True,
                         chains=["quantova"]),
}


def read_kit(sid, repo_reader):
    """What one kit can sign with, read from the kit itself."""
    s = SDKS[sid]
    out = {"id": sid, "name": s["name"], "repo": s["repo"], "native": s["native"],
           "chains": s["chains"], "pq": False, "classical": False,
           "schemes": [], "evidence": [], "read": False, "why": None}
    try:
        tag = repo_reader.newest_tag(s["repo"])
        sha = tag[1] if tag else None
        if not sha:
            out["why"] = "no released tag to read"
            return out
        d, head, paths = repo_reader.tree(s["repo"], sha)
        root = repo_reader.checkout(s["repo"], sha, head, tree_size=len(paths))
        if not root:
            out["why"] = "the kit could not be checked out"
            return out
        out["read"] = True
        out["version"] = tag[0]
        out["commit"] = sha
        for rel, full in repo_reader.walk(root):
            body = repo_reader.slurp(full)
            if not body:
                continue
            if PQ_MARKERS.search(rel) or PQ_MARKERS.search(body):
                out["pq"] = True
                m = PQ_MARKERS.search(rel) or PQ_MARKERS.search(body)
                sch = m.group(0).lower()
                if sch not in out["schemes"]:
                    out["schemes"].append(sch)
                if len(out["evidence"]) < 6:
                    out["evidence"].append({
                        "path": rel, "scheme": sch,
                        "url": repo_reader.permalink(s["repo"], sha, rel)})
            if CLASSICAL_MARKERS.search(rel) or CLASSICAL_MARKERS.search(body):
                out["classical"] = True
    except Exception as e:
        out["why"] = "could not be read, %s" % str(e)[:90]
    if not out["why"]:
        out["why"] = ("signs post quantum" if out["pq"] else
                      "signs with classical cryptography only" if out["classical"]
                      else "no signing scheme found")
    return out


def verdict(kit):
    """Green, amber or red, and the ceiling it puts on the chains using it."""
    if not kit.get("read"):
        return "unknown", 1.0
    if kit["pq"] and kit["classical"]:
        return "amber", 0.80
    if kit["pq"]:
        return "green", 1.00
    if kit["classical"]:
        return "red", 0.00
    return "unknown", 1.0


def unread_chains(all_chains, kits):
    """Networks whose signing kit nobody has read yet."""
    covered = set()
    for k in kits:
        covered |= set(k.get("chains") or [])
    return sorted(c for c in all_chains if c not in covered)


def ceiling_for(cid, kits):
    """The most a chain's account layer can be credited, given its kits."""
    mine = [k for k in kits if cid in k.get("chains", [])]
    if not mine:
        return None, ("no signing kit has been read for this network, so what "
                      "its users actually sign with is unknown")
    best = 0.0
    chosen = None
    for k in mine:
        v, c = verdict(k)
        if c > best:
            best, chosen = c, k
    if best <= 0.0:
        return 0.0, ("every kit this network is reached through signs classically, "
                     "so no account on it is protected")
    return best, "the strongest kit available is %s" % (chosen["name"] if chosen else "unknown")
