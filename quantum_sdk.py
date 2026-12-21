# -*- coding: utf-8 -*-
"""The libraries people actually sign with, which is where protection is won or lost.

A node can carry every post quantum scheme NIST has published and protect
nobody at all. Almost no transaction is built by a node. It is built by a
wallet or a service calling a software development kit, and that kit decides
which scheme signs the bytes. If the kit offers only secp256k1 then every
transaction reaching that chain is classical, whatever the node is capable of.

Web3.js is the clearest case. It signs with ECDSA over secp256k1 and has no
post quantum path at all. A chain whose users reach it through Web3.js cannot
be credited with protecting accounts, and an index that credited it would be
describing a capability nobody is using.

So the signing kits are read the same way the nodes are. The manifest and the
source of each kit are checked for what it can actually sign with, and the
account layer of every chain depending on a classical only kit is held down to
what that kit can do. A chain is not punished for offering a classical kit
beside a post quantum one. It is held to the weaker one only where the weaker
one is all there is.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import re

# What a kit signs with, by the libraries it pulls in and the calls it makes.
# A name here is looked for in the kit's own manifest and source, never
# assumed from its reputation.
# Only schemes a quantum machine breaks count here. A hash does not belong on
# this list. Keccak and SHA are weakened by Grover and not broken by Shor, and
# a kit is expected to hash, so counting keccak256 as classical cryptography
# marked a kit with no classical signing at all as though it had one.
CLASSICAL_MARKERS = re.compile(
    r"secp256k1|secp256r1|\bed25519\b|sr25519|\becdsa\b|\bschnorr\b|"
    r"\bnoble/curves\b|noble/secp|\bbn254\b|\bbls12\b|tiny-secp|"
    r"\belliptic\b|\brsa\b|\bx25519\b",
    re.I)
PQ_MARKERS = re.compile(
    r"ml[-_]?dsa|dilithium|ml[-_]?kem|kyber|slh[-_]?dsa|sphincs|falcon|"
    r"fn[-_]?dsa|\bxmss\b|winternitz|\blms\b|liboqs|pqcrypto|pqclean",
    re.I)

# The kits each network's users actually reach it through. A kit the chain
# publishes itself is marked native, and one maintained elsewhere is third
# party, because a chain can fix the first and only ask about the second.
SDKS = {
  # Archived, with a README stating it was sunset in March 2025. It was
  # credited with more chains than any other kit in this file, so most of the
  # EVM index was hanging its account layer score off a library nobody
  # maintains. It is kept, because a great deal of deployed code still calls
  # it, and marked so a reader knows what they are looking at.
  "web3.js":        dict(name="Web3.js",       repo="web3/web3.js",            native=False,
                         archived=True, sunset="March 2025",
                         chains=["ethereum", "etc", "polygon", "arbitrum", "optimism",
                                 "scroll", "avalanche", "vechain", "tron", "hedera",
                                 "bnb", "cronos", "kaia", "harmony", "sonic",
                                 "theta", "conflux", "astar", "flow", "gnosis",
                                 "base", "blast", "linea", "mantle", "berachain",
                                 "dymension", "hyperliquid", "immutable", "kava", "metis", "monad", "oasys", "plume", "qtum", "ronin", "story", "taiko", "worldchain"]),
  "ethers.js":      dict(name="ethers.js",     repo="ethers-io/ethers.js",     native=False,
                         chains=["ethereum", "etc", "polygon", "arbitrum", "optimism",
                                 "scroll", "avalanche", "zksync", "sei", "injective",
                                 "bnb", "cronos", "kaia", "harmony", "sonic",
                                 "base", "blast", "linea", "mantle", "berachain",
                                 "dymension", "hyperliquid", "immutable", "kava", "metis", "monad", "oasys", "plume", "qtum", "ronin", "story", "taiko", "worldchain"]),
  # Alive, and it ships chain definitions covering most of the EVM networks on
  # this board, so it carries them rather than the archived kit above.
  "viem":           dict(name="viem",          repo="wevm/viem",               native=False,
                         chains=["ethereum", "etc", "polygon", "arbitrum", "optimism",
                                 "scroll", "avalanche", "bnb", "base", "blast",
                                 "linea", "mantle", "zksync", "berachain", "sonic",
                                 "cronos", "kaia", "harmony", "gnosis", "conflux",
                                 "astar", "flow", "celestia", "sei",
                                 "dymension", "hyperliquid", "immutable", "kava", "metis", "monad", "oasys", "plume", "qtum", "ronin", "story", "taiko", "worldchain"]),
  "solana-web3":    dict(name="@solana/web3.js", repo="anza-xyz/kit", native=True,
                         chains=["solana"]),
  "algosdk":        dict(name="algosdk",       repo="algorand/js-algorand-sdk", native=True,
                         chains=["algorand"]),
  # The library every QRL wallet signs through. The node is written in Python
  # and calls this for its signatures, so it is the kit that decides what an
  # ordinary holder on that network can produce.
  "qrllib":         dict(name="qrllib",        repo="theQRL/qrllib",           native=True,
                         chains=["qrl"]),
  "polkadot.js":    dict(name="polkadot.js",   repo="polkadot-js/api",         native=True,
                         chains=["polkadot",
                                 "bittensor", "astar"]),
  "cosmjs":         dict(name="CosmJS",        repo="cosmos/cosmjs",           native=True,
                         chains=["cosmos", "celestia", "sei", "injective",
                                 "osmosis", "dymension", "kava"]),
  "aptos-sdk":      dict(name="Aptos TS SDK",  repo="aptos-labs/aptos-ts-sdk", native=True,
                         chains=["aptos",
                                 "movement"]),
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
                         chains=["bitcoin", "litecoin", "dogecoin", "bch",
                                 "dash", "qtum"]),
  # the kits the remaining networks are reached through, each read the same
  # way as the rest rather than assumed from what it is generally believed to do
  # Nine networks had no signing kit listed at all, and an unread kit is
  # refused rather than assumed harmless, so the gate withheld every one of
  # them. Each repository below was checked to exist before it was written
  # here. What a kit actually signs with is read from its code like everything
  # else, so naming it decides nothing on its own.
  "daml":           dict(name="Daml",          repo="digital-asset/daml",      native=True,
                         chains=["canton"]),
  "chia-wallet-sdk": dict(name="Chia Wallet SDK", repo="xch-dev/chia-wallet-sdk", native=True,
                         chains=["chia"]),
  "dcrwallet":      dict(name="dcrwallet",     repo="decred/dcrwallet",        native=True,
                         chains=["decred"]),
  "sigma-rust":     dict(name="sigma-rust",    repo="ergoplatform/sigma-rust", native=True,
                         chains=["ergo"]),
  "fuels-ts":       dict(name="Fuels TS",      repo="FuelLabs/fuels-ts",       native=True,
                         chains=["fuel"]),
  "hathor-wallet":  dict(name="Hathor Wallet Lib", repo="HathorNetwork/hathor-wallet-lib",
                         native=True, chains=["hathor"]),
  "nano-node":      dict(name="Nano",          repo="nanocurrency/nano-node",  native=True,
                         chains=["nano"]),
  "ckb-sdk-js":     dict(name="CKB SDK",       repo="nervosnetwork/ckb-sdk-js", native=True,
                         chains=["nervos"]),
  "radix-toolkit":  dict(name="Radix Engine Toolkit",
                         repo="radixdlt/typescript-radix-engine-toolkit",
                         native=True, chains=["radix"]),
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
  # waves-transactions names no curve anywhere in its source, because it does
  # not sign. It calls signBytes in the library below, which is where the
  # signing a Waves holder actually does is written, so that is the kit that
  # answers the question this index asks.
  "waves-crypto":   dict(name="ts-lib-crypto", repo="wavesplatform/ts-lib-crypto",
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
                         chains=["cosmos", "celestia", "sei", "injective",
                                 "osmosis", "dymension", "kava"]),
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
    """What one kit can sign with, read from the kit itself.

    repo_reader is the same reader the nodes are read through, so a kit is
    held to exactly the standard a node is. Nothing is taken from the kit's
    documentation or from what it is generally believed to do.
    """
    s = SDKS[sid]
    out = {"id": sid, "name": s["name"], "repo": s["repo"], "native": s["native"],
           "chains": s["chains"], "pq": False, "classical": False,
           "schemes": [], "evidence": [], "read": False, "why": None}
    try:
        tag = repo_reader.newest_tag(s["repo"])
        # A kit that has published no release at all is still readable on the
        # branch it publishes its work on, which is what this index already
        # does for a node whose project carries no tags. Refusing to read it
        # left the kit unknown, the ceiling absent and the whole network
        # withheld, which punished the chain for how its kit tags rather than
        # for anything the kit signs with. TonWeb carries five branches and no
        # tags whatever.
        if not tag:
            tag = repo_reader.default_head(s["repo"])
            if tag:
                out["unpinned"] = True
        sha = tag[1] if tag else None
        if not sha:
            out["why"] = "the kit publishes neither a release nor a branch"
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
    """Green, amber or red, and the ceiling it puts on the chains using it.

    A kit nobody could read carried a ceiling of one, which is the same
    ceiling a kit that signs post quantum and nothing else earns, and the
    reading below takes the best kit a network has. So a network reached
    through one classical kit and one unreadable kit was credited as though
    its holders signed post quantum. Unknown is not a ceiling, it is the
    absence of one, and it is returned as such so the reading can say so.
    """
    if not kit.get("read"):
        return "unknown", None
    if kit["pq"] and kit["classical"]:
        return "amber", 0.80
    if kit["pq"]:
        return "green", 1.00
    if kit["classical"]:
        return "red", 0.00
    return "unknown", None


def unread_chains(all_chains, kits):
    """Networks whose signing kit nobody has read yet."""
    covered = set()
    for k in kits:
        covered |= set(k.get("chains") or [])
    return sorted(c for c in all_chains if c not in covered)


def ceiling_for(cid, kits):
    """The most a chain's account layer can be credited, given its kits.

    A chain reached only through classical kits cannot be credited with
    protecting an account, whatever its node holds. Where it offers a post
    quantum kit beside a classical one the better kit decides, because a user
    who wants protection can have it.
    """
    mine = [k for k in kits if cid in k.get("chains", [])]
    if not mine:
        # A chain nobody has checked must not score better than one that was.
        # Leaving the ceiling open gave forty seven networks a free pass purely
        # because their signing kit had not been registered, which rewarded the
        # gap in this index rather than anything about the chain. The account
        # layer is marked unknown instead, which neither credits nor punishes
        # and is visible on the board as a thing still to be read.
        return None, ("no signing kit has been read for this network, so what "
                      "its users actually sign with is unknown")
    best = None
    chosen = None
    for k in mine:
        v, c = verdict(k)
        if c is None:
            continue
        if best is None or c > best:
            best, chosen = c, k
    if best is None:
        return None, ("the signing kits this network is reached through could "
                      "not be read, so what its users actually sign with is "
                      "unknown")
    if best <= 0.0:
        return 0.0, ("every kit this network is reached through signs classically, "
                     "so no account on it is protected")
    return best, "the strongest kit available is %s" % (chosen["name"] if chosen else "unknown")
