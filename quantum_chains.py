# -*- coding: utf-8 -*-
"""The networks this index reads, with the repository each one is built from.

Two languages matter and they are not the same language. The contract language
is what somebody writing an application on the chain uses, and it is what the
index already records. The implementation language is what the node itself is
written in, and that is the one this oracle has to know, because it decides
where the cryptography sits in the tree and what a signature scheme looks like
when it is found.

Algorand writes its contracts in TEAL and its node in Go. Cardano writes
contracts in Plutus and its node in Haskell. Reading either chain for the
scheme it signs with means reading Go and Haskell, not TEAL and Plutus. An
index grouping them by contract language would put them beside chains whose
node has nothing in common with theirs.

So both are carried, and the board is grouped by the implementation language,
because that is the code the network is actually running.

Layer 2 networks are carried with the layer they settle to, because a rollup
inherits whatever its settlement chain uses and cannot be read without it.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.

# node: the language the node is written in, which is what gets read
# contract: the language applications are written in, carried for the reader
# repo: the implementation the public network runs
CHAINS = {
  # ---- C and C++ -------------------------------------------------------
  "bitcoin":   dict(sym="BTC",  name="Bitcoin",        layer=1, genesis="2009-01-03",
                    node="C++",    contract="Script",    repo="bitcoin/bitcoin"),
  "litecoin":  dict(sym="LTC",  name="Litecoin",       layer=1, genesis="2011-10-13",
                    node="C++",    contract="Script",    repo="litecoin-project/litecoin"),
  "xrpl":      dict(sym="XRP",  name="XRP Ledger",     layer=1, genesis="2012-06-02",
                    node="C++",    contract="Native transactors", repo="XRPLF/xrpld"),
  "dogecoin":  dict(sym="DOGE", name="Dogecoin",       layer=1, genesis="2013-12-06",
                    node="C++",    contract="Script",    repo="dogecoin/dogecoin"),
  "monero":    dict(sym="XMR",  name="Monero",         layer=1, genesis="2014-04-18",
                    node="C++",    contract="none",      repo="monero-project/monero"),
  "stellar":   dict(sym="XLM",  name="Stellar",        layer=1, genesis="2015-09-30",
                    node="C++",    contract="Rust, Soroban", repo="stellar/stellar-core"),
  "zcash":     dict(sym="ZEC",  name="Zcash",          layer=1, genesis="2016-10-28",
                    node="Rust",   contract="none",      repo="ZcashFoundation/zebra"),
  "bch":       dict(sym="BCH",  name="Bitcoin Cash",   layer=1, genesis="2017-08-01",
                    node="C++",    contract="Script",    repo="bitcoin-cash-node/bitcoin-cash-node"),
  "ton":       dict(sym="TON",  name="TON",            layer=1, genesis="2020-08-15",
                    node="C++",    contract="FunC, Tact", repo="ton-blockchain/ton"),

  # ---- Go --------------------------------------------------------------
  "ethereum":  dict(sym="ETH",  name="Ethereum",       layer=1, genesis="2015-07-30",
                    node="Go",     contract="Solidity",  repo="ethereum/go-ethereum"),
  "etc":       dict(sym="ETC",  name="Ethereum Classic", layer=1, genesis="2015-07-30",
                    node="Go",     contract="Solidity",  repo="etclabscore/core-geth"),
  "vechain":   dict(sym="VET",  name="VeChain",        layer=1, genesis="2018-06-30",
                    node="Go",     contract="Solidity",  repo="vechain/thor"),
  "cosmos":    dict(sym="ATOM", name="Cosmos Hub",     layer=1, genesis="2019-03-13",
                    node="Go",     contract="Go, Rust",  repo="cosmos/gaia"),
  "algorand":  dict(sym="ALGO", name="Algorand",       layer=1, genesis="2019-06-11",
                    node="Go",     contract="TEAL",      repo="algorand/go-algorand"),
  "avalanche": dict(sym="AVAX", name="Avalanche",      layer=1, genesis="2020-09-21",
                    node="Go",     contract="Solidity",  repo="ava-labs/avalanchego"),
  "filecoin":  dict(sym="FIL",  name="Filecoin",       layer=1, genesis="2020-10-15",
                    node="Go",     contract="Solidity",  repo="filecoin-project/lotus"),
  "flow":      dict(sym="FLOW", name="Flow",           layer=1, genesis="2020-10-26",
                    node="Go",     contract="Cadence",   repo="onflow/flow-go"),
  "multiversx":dict(sym="EGLD", name="MultiversX",     layer=1, genesis="2020-07-30",
                    node="Go",     contract="Rust",      repo="multiversx/mx-chain-go"),
  "oasis":     dict(sym="ROSE", name="Oasis",          layer=1, genesis="2020-11-18",
                    node="Go",     contract="Rust",      repo="oasisprotocol/oasis-core"),
  "injective": dict(sym="INJ",  name="Injective",      layer=1, genesis="2021-11-08",
                    node="Go",     contract="Rust, Solidity", repo="InjectiveFoundation/injective-core"),
  "celestia":  dict(sym="TIA",  name="Celestia",       layer=1, genesis="2023-10-31",
                    node="Go",     contract="none",      repo="celestiaorg/celestia-node"),
  "sei":       dict(sym="SEI",  name="Sei",            layer=1, genesis="2023-08-15",
                    node="Go",     contract="Rust, Solidity", repo="sei-protocol/sei-chain"),

  # ---- Rust ------------------------------------------------------------
  "polkadot":  dict(sym="DOT",  name="Polkadot",       layer=1, genesis="2020-05-26",
                    node="Rust",   contract="Rust, ink!", repo="paritytech/polkadot-sdk"),
  "solana":    dict(sym="SOL",  name="Solana",         layer=1, genesis="2020-03-16",
                    node="Rust",   contract="Rust",      repo="anza-xyz/agave"),
  "near":      dict(sym="NEAR", name="NEAR",           layer=1, genesis="2020-04-22",
                    node="Rust",   contract="Rust, JavaScript", repo="near/nearcore"),
  "icp":       dict(sym="ICP",  name="Internet Computer", layer=1, genesis="2021-05-10",
                    node="Rust",   contract="Motoko, Rust", repo="dfinity/ic"),
  "stacks":    dict(sym="STX",  name="Stacks",         layer=1, genesis="2021-01-14",
                    node="Rust",   contract="Clarity",   repo="stacks-network/stacks-core"),
  "aptos":     dict(sym="APT",  name="Aptos",          layer=1, genesis="2022-10-17",
                    node="Rust",   contract="Move",      repo="aptos-labs/aptos-core"),
  "sui":       dict(sym="SUI",  name="Sui",            layer=1, genesis="2023-05-03",
                    node="Rust",   contract="Move",      repo="MystenLabs/sui"),
  "kaspa":     dict(sym="KAS",  name="Kaspa",          layer=1, genesis="2021-11-07",
                    node="Rust",   contract="none",      repo="kaspanet/rusty-kaspa"),
  "iota":      dict(sym="IOTA", name="IOTA",           layer=1, genesis="2025-05-05",
                    node="Rust",   contract="Move",      repo="iotaledger/iota"),
  # Mainnet opened on 20 December 2026. The date is taken from the chain
  # rather than from anybody's announcement. Q-Mainnet-1 answers, its head is
  # advancing, and the head height divided by the measured block time of about
  # a third of a second puts the first block in the morning of that day. The
  # date written here before was January, eleven months out.
  "quantova":  dict(sym="QTOV", name="Quantova",       layer=1, genesis="2026-12-20",
                    node="Rust",   contract="Quanta",    repo="Quantova/Quantova-Chain"),

  # ---- Java and C# -----------------------------------------------------
  "tron":      dict(sym="TRX",  name="TRON",           layer=1, genesis="2018-06-25",
                    node="Java",   contract="Solidity",  repo="tronprotocol/java-tron"),
  "hedera":    dict(sym="HBAR", name="Hedera",         layer=1, genesis="2019-09-16",
                    node="Java",   contract="Solidity",  repo="hiero-ledger/hiero-consensus-node"),
  "neo":       dict(sym="NEO",  name="Neo",            layer=1, genesis="2016-10-17",
                    node="C#",     contract="C#, Python", repo="neo-project/neo"),

  # ---- Haskell and OCaml ------------------------------------------------
  "cardano":   dict(sym="ADA",  name="Cardano",        layer=1, genesis="2017-09-29",
                    node="Haskell", contract="Plutus",   repo="IntersectMBO/cardano-node"),
  "tezos":     dict(sym="XTZ",  name="Tezos",          layer=1, genesis="2018-06-30",
                    node="OCaml",  contract="Michelson", repo="tezos/tezos-mirror"),
  "mina":      dict(sym="MINA", name="Mina",           layer=1, genesis="2021-03-23",
                    node="OCaml",  contract="TypeScript", repo="MinaProtocol/mina"),

  # ---- layer 2, carried with what they settle to ------------------------
  "arbitrum":  dict(sym="ARB",  name="Arbitrum One",   layer=2, genesis="2021-08-31",
                    node="Go",     contract="Solidity",  repo="OffchainLabs/nitro",
                    settles="ethereum"),
  "optimism":  dict(sym="OP",   name="OP Mainnet",     layer=2, genesis="2021-12-16",
                    node="Go",     contract="Solidity",  repo="ethereum-optimism/optimism",
                    settles="ethereum"),
  "zksync":    dict(sym="ZK",   name="zkSync Era",     layer=2, genesis="2023-03-24",
                    node="Rust",   contract="Solidity",  repo="matter-labs/zksync-era",
                    settles="ethereum"),
  "starknet":  dict(sym="STRK", name="Starknet",       layer=2, genesis="2021-11-29",
                    node="Rust",   contract="Cairo",     repo="starkware-libs/sequencer",
                    settles="ethereum"),
  "scroll":    dict(sym="SCR",  name="Scroll",         layer=2, genesis="2023-10-17",
                    node="Go",     contract="Solidity",  repo="scroll-tech/go-ethereum",
                    settles="ethereum"),
  "polygon":   dict(sym="POL",  name="Polygon PoS",    layer=1, genesis="2020-05-30",
                    node="Go",     contract="Solidity",  repo="0xPolygon/bor",
                    settles="ethereum"),
}



# ---- added after a coverage check against capitalisation ----------------
EXTRA = {
  "bnb":       dict(sym="BNB",  name="BNB Chain",      layer=1, genesis="2020-08-29",
                    node="Go",     contract="Solidity",  repo="bnb-chain/bsc"),
  "theta":     dict(sym="THETA",name="Theta Network",  layer=1, genesis="2019-03-15",
                    node="Go",     contract="Solidity",  repo="thetatoken/theta-protocol-ledger"),
  "cronos":    dict(sym="CRO",  name="Cronos",         layer=1, genesis="2021-11-08",
                    node="Go",     contract="Solidity",  repo="crypto-org-chain/cronos"),
  "kaia":      dict(sym="KAIA", name="Kaia",           layer=1, genesis="2019-06-27",
                    node="Go",     contract="Solidity",  repo="kaiachain/kaia"),
  "harmony":   dict(sym="ONE",  name="Harmony",        layer=1, genesis="2019-06-28",
                    node="Go",     contract="Solidity",  repo="harmony-one/harmony"),
  # Gnosis runs no client of its own. Its network is carried by Nethermind,
  # which is C sharp, so the language on the board is the language of the code
  # that actually runs rather than the one its ecosystem is usually filed under.
  "gnosis":    dict(sym="GNO",  name="Gnosis Chain",   layer=1, genesis="2018-10-08",
                    node="C#",     contract="Solidity",  repo="NethermindEth/nethermind"),
  "sonic":     dict(sym="S",    name="Sonic",          layer=1, genesis="2024-12-01",
                    node="Go",     contract="Solidity",  repo="0xsoniclabs/sonic"),
  "conflux":   dict(sym="CFX",  name="Conflux",        layer=1, genesis="2020-10-29",
                    node="Rust",   contract="Solidity",  repo="Conflux-Chain/conflux-rust"),
  "aleo":      dict(sym="ALEO", name="Aleo",           layer=1, genesis="2024-09-18",
                    node="Rust",   contract="Leo",       repo="aleo-labs-protocol/snarkOS"),
  "zilliqa":   dict(sym="ZIL",  name="Zilliqa",        layer=1, genesis="2019-01-31",
                    node="Rust",   contract="Scilla",    repo="Zilliqa/zq2"),
  "astar":     dict(sym="ASTR", name="Astar",          layer=2, settles="polkadot", genesis="2021-12-18",
                    node="Rust",   contract="Rust, Solidity", repo="AstarNetwork/Astar"),
  "berachain": dict(sym="BERA", name="Berachain",      layer=1, genesis="2025-02-06",
                    node="Go",     contract="Solidity",  repo="berachain/beacon-kit"),
  "kadena":    dict(sym="KDA",  name="Kadena",         layer=1, genesis="2019-11-04",
                    node="Haskell", contract="Pact",     repo="kadena-io/chainweb-node"),
  "waves":     dict(sym="WAVES",name="Waves",          layer=1, genesis="2016-11-28",
                    node="Scala",  contract="Ride",      repo="wavesplatform/Waves"),
  "linea":     dict(sym="LINEA",name="Linea",          layer=2, genesis="2023-07-11",
                    node="Java",   contract="Solidity",  repo="Consensys/linea-besu",
                    settles="ethereum"),
  "mantle":    dict(sym="MNT",  name="Mantle",         layer=2, genesis="2023-07-14",
                    node="Go",     contract="Solidity",  repo="mantlenetworkio/mantle",
                    settles="ethereum"),
  "blast":     dict(sym="BLAST",name="Blast",          layer=2, genesis="2024-02-29",
                    node="Go",     contract="Solidity",  repo="blast-io/blast",
                    settles="ethereum"),
  "base":      dict(sym="BASE", name="Base",           layer=2, genesis="2023-08-09",
                    node="Go",     contract="Solidity",  repo="ethereum-optimism/optimism",
                    settles="ethereum"),
}
CHAINS.update(EXTRA)

# A token is not a stack. USDT, USDC, LINK and the rest hold no node, no
# consensus and no signature scheme of their own. They are contracts living on
# a host chain and they inherit exactly its exposure, so ranking them beside
# networks would say nothing true about either. They are named here so a
# reader looking for them learns why they are absent.
NOT_A_CHAIN = {
  "USDT": "ethereum", "USDC": "ethereum", "LINK": "ethereum",
  "SHIB": "ethereum", "PEPE": "ethereum", "GRT": "ethereum",
  "AAVE": "ethereum", "MKR": "ethereum", "QNT": "ethereum",
  "RENDER": "solana", "WBTC": "ethereum", "UNI": "ethereum",
}

# Networks found missing by a field by field audit of the registry. Each was
# verified to have its own node implementation, a canonical repository and a
# first block date, rather than being a token on somebody else's chain.
MISSING = {
  "dash":       dict(sym="DASH", name="Dash",            layer=1, genesis="2014-01-19",
                     node="C++",    contract="none",      repo="dashpay/dash"),
  "nano":       dict(sym="XNO",  name="Nano",            layer=1, genesis="2015-10-01",
                     node="C++",    contract="none",      repo="nanocurrency/nano-node"),
  "decred":     dict(sym="DCR",  name="Decred",          layer=1, genesis="2016-02-08",
                     node="Go",     contract="none",      repo="decred/dcrd"),
  "qtum":       dict(sym="QTUM", name="Qtum",            layer=1, genesis="2017-09-08",
                     node="C++",    contract="Solidity",  repo="qtumproject/qtum"),
  "ergo":       dict(sym="ERG",  name="Ergo",            layer=1, genesis="2019-07-01",
                     node="Scala",  contract="ErgoScript", repo="ergoplatform/ergo"),
  "kava":       dict(sym="KAVA", name="Kava",            layer=1, genesis="2019-11-15",
                     node="Go",     contract="Solidity",  repo="Kava-Labs/kava"),
  "nervos":     dict(sym="CKB",  name="Nervos CKB",      layer=1, genesis="2019-11-15",
                     node="Rust",   contract="RISC-V",    repo="nervosnetwork/ckb"),
  # The chain the whole question is named after, and it was not on this
  # board. It has signed every transaction on its mainnet with XMSS, a hash
  # based scheme standardised in RFC 8391, since the day it opened in 2018.
  # An index ranking networks by the post quantum work in the build they run
  # that leaves out the one network built for nothing else is not measuring
  # the industry, it is measuring the part of it that was easy to reach.
  "qrl":        dict(sym="QRL",  name="Quantum Resistant Ledger", layer=1,
                     genesis="2018-06-26",
                     node="Python", contract="Native transactions",
                     repo="theQRL/QRL"),
  "hathor":     dict(sym="HTR",  name="Hathor",          layer=1, genesis="2020-01-03",
                     node="Python", contract="Python",    repo="HathorNetwork/hathor-core"),
  "chia":       dict(sym="XCH",  name="Chia",            layer=1, genesis="2021-03-19",
                     node="Python", contract="Chialisp",  repo="Chia-Network/chia-blockchain"),
  "osmosis":    dict(sym="OSMO", name="Osmosis",         layer=1, genesis="2021-06-18",
                     node="Go",     contract="CosmWasm",  repo="osmosis-labs/osmosis"),
  "radix":      dict(sym="XRD",  name="Radix",           layer=1, genesis="2021-07-28",
                     node="Java",   contract="Scrypto",   repo="radixdlt/babylon-node"),
  "oasys":      dict(sym="OAS",  name="Oasys",           layer=1, genesis="2022-09-29",
                     node="Go",     contract="Solidity",  repo="oasysgames/oasys-validator"),
  "bittensor":  dict(sym="TAO",  name="Bittensor",       layer=1, genesis="2023-03-20",
                     node="Rust",   contract="Solidity, ink!", repo="RaoFoundation/subtensor"),
  "canton":     dict(sym="CC",   name="Canton",          layer=1, genesis="2024-07-01",
                     node="Scala",  contract="Daml",      repo="digital-asset/canton"),
  "story":      dict(sym="IP",   name="Story",           layer=1, genesis="2025-01-19",
                     node="Go",     contract="Solidity",  repo="piplabs/story"),
  "monad":      dict(sym="MON",  name="Monad",           layer=1, genesis="2025-05-14",
                     node="C++",    contract="Solidity",  repo="category-labs/monad"),
  "dymension":  dict(sym="DYM",  name="Dymension",       layer=1, genesis="2024-02-06",
                     node="Go",     contract="Solidity",  repo="dymensionxyz/dymension"),
  # a node nobody outside the project can read is itself a finding, so it is
  # carried rather than quietly left off the board
  "hyperliquid": dict(sym="HYPE", name="Hyperliquid",    layer=1, genesis="2025-02-18",
                      node="unreadable", contract="Solidity",
                      repo="hyperliquid-dex/node", source_closed=True),
  # layer two, each carried with what it settles to
  "ronin":      dict(sym="RON",  name="Ronin",           layer=2, genesis="2021-01-25",
                     node="Go",     contract="Solidity",  repo="ronin-chain/ronin",
                     settles="ethereum"),
  "metis":      dict(sym="METIS", name="Metis",          layer=2, genesis="2021-11-18",
                     node="Go",     contract="Solidity",  repo="MetisProtocol/mvm",
                     settles="ethereum"),
  "immutable":  dict(sym="IMX",  name="Immutable zkEVM", layer=2, genesis="2023-12-11",
                     node="Go",     contract="Solidity",  repo="immutable/immutable-geth",
                     settles="ethereum"),
  "taiko":      dict(sym="TAIKO", name="Taiko",          layer=2, genesis="2024-05-25",
                     node="Go",     contract="Solidity",  repo="taikoxyz/taiko-geth",
                     settles="ethereum"),
  "worldchain": dict(sym="WLD",  name="World Chain",     layer=2, genesis="2024-06-25",
                     node="Rust",   contract="Solidity",  repo="worldcoin/world-chain",
                     settles="ethereum"),
  "fuel":       dict(sym="FUEL", name="Fuel",            layer=2, genesis="2024-08-30",
                     node="Rust",   contract="Sway",      repo="FuelLabs/fuel-core",
                     settles="ethereum"),
  "movement":   dict(sym="MOVE", name="Movement",        layer=2, genesis="2024-12-05",
                     node="Rust",   contract="Move",      repo="movement-network/movement",
                     settles="ethereum"),
  "plume":      dict(sym="PLUME", name="Plume",          layer=2, genesis="2025-02-20",
                     node="Go",     contract="Solidity",  repo="plumenetwork/plume-nitro",
                     settles="ethereum"),
}
CHAINS.update(MISSING)


def by_language():
    """The networks grouped by the language their node is written in."""
    out = {}
    for cid, c in CHAINS.items():
        out.setdefault(c["node"], []).append(cid)
    for k in out:
        out[k].sort(key=lambda x: CHAINS[x]["genesis"])
    return out


def ordered():
    """Oldest first, which is the order the board is read in."""
    return sorted(CHAINS, key=lambda c: CHAINS[c]["genesis"])
