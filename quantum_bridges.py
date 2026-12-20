
BRIDGES = {
  "wormhole": dict(
      name="Wormhole", repo="wormhole-foundation/wormhole",
      secured_by="a guardian set of nineteen signers",
      scheme="secp256k1 ECDSA", kind="committee",
      chains=["ethereum", "solana", "aptos", "sui", "near", "algorand",
              "polygon", "avalanche", "arbitrum", "optimism", "base", "bnb",
              "celestia", "sei", "injective", "cosmos", "scroll", "blast"]),
  "layerzero": dict(
      name="LayerZero", repo="LayerZero-Labs/LayerZero-v2",
      secured_by="a decentralised verifier network and an executor",
      scheme="secp256k1 ECDSA", kind="oracle and relayer",
      chains=["ethereum", "polygon", "avalanche", "arbitrum", "optimism",
              "base", "bnb", "aptos", "sei", "scroll", "linea", "mantle",
              "blast", "zksync", "berachain", "sonic"]),
  "axelar": dict(
      name="Axelar", repo="axelarnetwork/axelar-core",
      secured_by="a proof of stake validator set signing with threshold keys",
      scheme="secp256k1 ECDSA, ed25519", kind="threshold committee",
      chains=["ethereum", "cosmos", "polygon", "avalanche", "arbitrum",
              "optimism", "base", "bnb", "filecoin", "linea", "scroll"]),
  "ibc": dict(
      name="IBC", repo="lfdt-ibc/ibc-go",
      secured_by="a light client verifying the other chain's own consensus",
      scheme="ed25519, secp256k1", kind="light client",
      chains=["cosmos", "celestia", "sei", "injective", "ethereum"]),
  "op-bridge": dict(
      name="OP Stack bridge", repo="ethereum-optimism/optimism",
      secured_by="a fault proof settled on the chain below",
      scheme="secp256k1 ECDSA, keccak commitments", kind="rollup settlement",
      chains=["optimism", "base", "blast", "mantle"]),
  "nitro-bridge": dict(
      name="Arbitrum bridge", repo="OffchainLabs/nitro-contracts",
      secured_by="an interactive fraud proof settled on the chain below",
      scheme="secp256k1 ECDSA, keccak commitments", kind="rollup settlement",
      chains=["arbitrum"]),
  "zksync-bridge": dict(
      name="zkSync bridge", repo="matter-labs/era-contracts",
      secured_by="a validity proof verified on the chain below",
      scheme="BN254 pairing verifier", kind="rollup settlement",
      chains=["zksync"]),
  "starkgate": dict(
      name="StarkGate", repo="starknet-foundation/starkgate-contracts",
      secured_by="a STARK proof verified on the chain below",
      scheme="hash based STARK, verified through a classical contract",
      kind="rollup settlement", chains=["starknet"]),
  "polygon-pos": dict(
      name="Polygon PoS bridge", repo="maticnetwork/pos-portal",
      secured_by="a validator set checkpointing to the chain below",
      scheme="secp256k1 ECDSA", kind="committee",
      chains=["polygon"]),
  "ccip": dict(
      name="Chainlink CCIP", repo="smartcontractkit/chainlink-ccip",
      secured_by="a decentralised oracle network plus a separate risk network",
      scheme="secp256k1 ECDSA", kind="oracle committee",
      chains=["ethereum", "polygon", "avalanche", "arbitrum", "optimism",
              "base", "bnb", "gnosis", "scroll", "linea", "mantle", "blast",
              "zksync", "sonic", "berachain", "solana", "aptos", "sui", "ton",
              "stellar", "near", "sei", "hedera", "kaia", "tron", "conflux",
              "filecoin", "astar", "cronos"]),
  "across": dict(
      name="Across", repo="across-protocol/contracts",
      secured_by="relayers fronting funds, settled by an optimistic oracle",
      scheme="secp256k1 ECDSA", kind="optimistic",
      chains=["ethereum", "polygon", "arbitrum", "optimism", "base", "blast",
              "linea", "scroll", "zksync", "mantle"]),
  "hop": dict(
      name="Hop", repo="hop-protocol/contracts",
      secured_by="bonders posting collateral, settled through the chain below",
      scheme="secp256k1 ECDSA", kind="bonded relayer",
      chains=["ethereum", "polygon", "arbitrum", "optimism", "base", "gnosis"]),
  "debridge": dict(
      name="deBridge", repo="debridge-finance/debridge-contracts-v1",
      secured_by="a validator set signing transfer approvals",
      scheme="secp256k1 ECDSA", kind="committee",
      chains=["ethereum", "polygon", "avalanche", "arbitrum", "optimism",
              "base", "bnb", "solana", "sonic", "berachain"]),
  "celer": dict(
      name="Celer cBridge", repo="celer-network/sgn-v2-contracts",
      secured_by="a state guardian network of staked validators",
      scheme="secp256k1 ECDSA", kind="committee",
      chains=["ethereum", "polygon", "avalanche", "arbitrum", "optimism",
              "base", "bnb", "gnosis", "linea", "scroll"]),
  "stargate": dict(
      name="Stargate", repo="stargate-protocol/stargate-v2",
      secured_by="LayerZero messaging underneath, with unified liquidity",
      scheme="secp256k1 ECDSA", kind="oracle and relayer",
      chains=["ethereum", "polygon", "avalanche", "arbitrum", "optimism",
              "base", "bnb", "linea", "mantle", "scroll", "sonic"]),
  "omni": dict(
      name="NEAR Omni Bridge", repo="Near-One/omni-bridge",
      secured_by="threshold ECDSA outbound, light clients on three chains "
                 "inbound and Wormhole for the rest",
      scheme="threshold secp256k1 ECDSA", kind="threshold committee",
      chains=["ethereum", "near", "solana", "bnb", "arbitrum", "base"]),
  "wbtc": dict(
      name="Wrapped Bitcoin", repo=None,
      secured_by="a named custodian holding the bitcoin",
      scheme="custodial, no cryptographic bridge", kind="custodial",
      source_note="no public repository this reader can open",
      chains=["bitcoin", "ethereum"]),
  "tbtc": dict(
      name="tBTC", repo="threshold-network/tbtc-v2",
      secured_by="a threshold signing group holding the bitcoin",
      scheme="threshold secp256k1 ECDSA", kind="threshold committee",
      chains=["bitcoin", "ethereum", "arbitrum", "base", "optimism", "polygon"]),
  "qbridge": dict(
      name="Quantova bridge guard", repo="Quantova/bridge-guard-tron",
      secured_by="a committee attesting with LMS, each signer also checked "
                 "on secp256k1",
      scheme="LMS hash based signatures, hybrid with secp256k1 ECDSA",
      kind="committee", deployment="TRON Nile test network only",
      standard="ERC-8443, status draft",
      chains=["quantova"]),
}

# What a crossing rests on, and what that means when the machine arrives.
STRENGTH = {
    # The scheme string is the key, so a correction without a matching entry
    # would silently drop the crossing to unknown and lose its rating.
    "LMS hash based signatures, hybrid with secp256k1 ECDSA": (
        "mixed", "attestations are signed with a hash based scheme that no "
                 "known quantum algorithm breaks, and each signer is also "
                 "checked on an elliptic curve key, so the hybrid is only as "
                 "strong as whichever half an attacker need not defeat"),
    "LMS hash based signatures": (
        "strong", "attestations are signed with a stateful hash based scheme "
                  "that no known quantum algorithm breaks"),
    "custodial, no cryptographic bridge": (
        "weak", "a named company holds the asset, so the crossing fails if "
                "that company does, with no cryptography involved either way"),
    "threshold secp256k1 ECDSA": (
        "weak", "the signing group holds elliptic curve shares, and a machine "
                "that can break one share type can reconstruct the key"),
    "hash based STARK, verified through a classical contract": (
        "mixed", "the proof itself is hash based and resistant, and the "
                 "contract verifying it is not, so the crossing is only as "
                 "strong as the chain it settles on"),
    "SLH-DSA hash based signatures": (
        "strong", "attestations are signed with a hash based scheme that no "
                  "known quantum algorithm breaks"),
    "BN254 pairing verifier": (
        "weak", "the verifier rests on a pairing, which falls to the same "
                "machine that takes the signatures"),
    "secp256k1 ECDSA": (
        "weak", "the keys releasing funds are elliptic curve keys, so a "
                "machine that can forge one can drain the crossing"),
    "secp256k1 ECDSA, ed25519": (
        "weak", "every key in the committee is elliptic curve"),
    "ed25519, secp256k1": (
        "weak", "the light client verifies signatures that a quantum machine "
                "can forge, so a forged header is accepted as real"),
    "secp256k1 ECDSA, keccak commitments": (
        "mixed", "the commitments are hash based and hold, while the keys "
                 "authorising withdrawals do not"),
}


def strength_of(bridge):
    return STRENGTH.get(bridge.get("scheme", ""),
                        ("unknown", "what secures this crossing has not been read"))


def for_chain(cid):
    """Every crossing this network can be reached through."""
    out = []
    for bid, b in BRIDGES.items():
        if cid in b.get("chains", []):
            s, why = strength_of(b)
            out.append(dict(b, id=bid, strength=s, why=why,
                            url=("https://github.com/" + b["repo"])
                                if b.get("repo") else None))
    order = {"strong": 0, "mixed": 1, "unknown": 2, "weak": 3}
    return sorted(out, key=lambda x: order.get(x["strength"], 9))


def weakest_for(cid):
    """The crossing that decides, which is the weakest one in use."""
    bs = for_chain(cid)
    if not bs:
        return None
    return bs[-1]
