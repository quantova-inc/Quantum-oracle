# -*- coding: utf-8 -*-
"""Every layer a chain has to carry before it is quantum secure, and the ladder
each layer climbs.

A chain is not quantum secure or not. It is a stack, and each layer of that
stack holds its own keys, its own signatures and its own commitments. A chain
can sign a user transaction with a lattice scheme and still elect its block
producer with a classical VRF, still settle a bridge on a pairing, still
commit its data with KZG. Reading only the signing scheme and calling the
chain ready is the mistake this index exists to correct.

So the stack is read layer by layer, from the keys that sign a payment to the
keys that hold a node's transport open, and a layer counts only where the code
that carries it is public and named. The position a chain takes on the index
is the sum of what every layer has reached, weighted by how much of the chain
falls if that layer breaks.

Nothing here reads a claim, a roadmap post or a marketing page. A layer moves
only on a commit, a pull request, a tagged release or a specification held in
a public repository, and the record of that move is kept with its address so a
reader can open it and check.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.

# The ladder every layer climbs. A layer sits on exactly one rung, and the rung
# is the furthest point the public code shows it has reached.
STAGES = [
    (0, "classical", "no post quantum work found in public code"),
    (1, "research", "discussion, an issue or a paper, nothing specified"),
    (2, "draft spec", "a written specification or an improvement proposal"),
    (3, "prototype", "code exists on a branch or in an open pull request"),
    (4, "testnet", "merged and running on a public test network"),
    (5, "opt in", "available on mainnet to those who choose it"),
    (6, "default", "every participant on mainnet is covered"),
]
STAGE_NAME = dict((n, s) for n, s, _ in STAGES)
STAGE_WHAT = dict((n, w) for n, _, w in STAGES)
TOP = 6
# The two rungs the rest of the index has to name rather than count to.
OPT_IN = 5
DEFAULT_ON = 6

# What each layer is, and what share of the chain goes with it. The weight is
# the damage done if that layer alone stays classical while the rest moves, so
# the keys that authorise a payment and the keys that order the chain carry
# more than the keys that hold a connection open between two nodes.
LAYERS = [
    {
        "id": "accounts",
        "name": "Account signatures",
        "code": "ACCT",
        "weight": 18,
        "what": "The scheme that signs a transaction from an ordinary holder. "
                "If this stays classical every balance on the chain can be "
                "spent by whoever holds the quantum machine.",
        # what the scanner is looking for in the code of this layer
        "paths": ["crypto/signature", "crypto/sig", "signature", "keypair",
                  "account", "wallet", "tx/sign", "transaction"],
    },
    {
        "id": "exposure",
        "name": "Key exposure",
        "code": "KEY",
        "weight": 12,
        "what": "When the classical public key becomes visible on chain. A "
                "chain that hides the key behind a hash until the first spend "
                "gives its holders time that a chain publishing the key at "
                "funding does not.",
        "paths": ["address", "hash160", "pubkey", "public_key", "publickey",
                  "script", "account_id", "idfmt", "addr", "derive"],
    },
    {
        "id": "consensus",
        "name": "Consensus and block production",
        "code": "CONS",
        "weight": 16,
        "what": "Validator signatures, the aggregation that collects them and "
                "the random function that picks who builds next. Break this "
                "and the chain can be rewritten rather than merely drained.",
        "paths": ["consensus", "validator", "vrf", "bls", "aggregate",
                  "attestation", "finality", "staking", "stake", "block",
                  "ledger", "chain", "epoch", "slot", "committee", "qrc",
                  "beacon", "fork", "proposer", "quorum"],
    },
    {
        "id": "contracts",
        "name": "Contracts and verification",
        "code": "VM",
        "weight": 10,
        "what": "The primitives a contract can call to check a signature, the "
                "precompiles behind them, permits, multisig and on chain "
                "verifiers. Contract held value is only as strong as these.",
        "paths": ["precompile", "evm", "qvm", "vm", "verifier", "multisig",
                  "permit", "ecrecover", "contract", "runtime", "wasm",
                  "container", "execution", "interpreter", "codegen"],
    },
    {
        "id": "proofs",
        "name": "Proofs and privacy",
        "code": "ZK",
        "weight": 10,
        "what": "Zero knowledge systems, the curves they are built on and the "
                "encryption of private notes. Pairing based proofs fall to the "
                "same machine that takes the signatures.",
        "paths": ["zk", "snark", "stark", "plonk", "groth16", "pairing",
                  "bn254", "bls12", "note", "encrypt"],
    },
    {
        "id": "da",
        "name": "Data availability commitments",
        "code": "DA",
        "weight": 8,
        "what": "The commitment that proves a block's data was published. KZG "
                "and every other pairing commitment is quantum broken, so a "
                "rollup resting on one inherits the break.",
        "paths": ["kzg", "blob", "commitment", "availability", "erasure",
                  "polynomial", "codec", "coded", "encoding", "store",
                  "state", "merkle", "trie"],
    },
    {
        "id": "bridges",
        "name": "Bridges and settlement",
        "code": "BRDG",
        "weight": 10,
        "what": "Light client proofs, threshold signatures and the keys that "
                "release funds on the other side. The largest losses in this "
                "industry have come through here already.",
        "paths": ["bridge", "ibc", "light_client", "lightclient", "lite_client",
                  "liteclient", "lite-client", "threshold", "mpc",
                  "settlement", "relayer", "oracle", "gateway",
                  "crosschain", "cross_chain", "peg", "checkpoint"],
    },
    {
        "id": "transport",
        "name": "Node transport and peer keys",
        "code": "P2P",
        "weight": 6,
        "what": "The handshake between nodes and the keys that identify them. "
                "Harvest now and decrypt later applies here today, because "
                "traffic captured this year can be opened later.",
        "paths": ["p2p", "libp2p", "noise", "tls", "handshake", "peer",
                  "discovery", "quic", "net", "network", "wire", "transport",
                  "gossip", "rpc", "daemon", "adversary", "keyschedule"],
    },
    {
        "id": "recovery",
        "name": "Wallet recovery and backup",
        "code": "RCVR",
        "weight": 6,
        "what": "Seed derivation, backup keys and social recovery. A chain can "
                "move its signing scheme and leave every existing holder on a "
                "classical derivation path.",
        "paths": ["bip32", "bip39", "derivation", "mnemonic", "recovery",
                  "hd", "seed", "backup", "custody", "wipe", "zeroize"],
    },
    {
        "id": "hash",
        "name": "Hash strength",
        "code": "HASH",
        "weight": 4,
        # This read Grover as a straight halving, which is the folk model and
        # the opposite of what quantum_hash.py measures. NIST IR 8547 gives
        # SHA-256 a preimage strength of 256 bits at category 5 and does not
        # halve it, and the floor it sets is category 1. The description
        # published beside the figure contradicted the figure.
        "what": "The length of the hashes the chain depends on. NIST IR 8547 "
                "sets the preimage strength and does not halve it for Grover, "
                "so category 1 clears the post quantum floor and category 5 "
                "sits at the same bar as AES-256. Collision strength is "
                "roughly half the output and answers a different question.",
        "paths": ["sha256", "keccak", "blake", "poseidon", "hash"],
    },
]
LAYER_BY_ID = dict((l["id"], l) for l in LAYERS)
TOTAL_WEIGHT = sum(l["weight"] for l in LAYERS)

# The primitives themselves. A name here in a chain's own code is the fact the
# index is built on. The standardised schemes carry their NIST name and the
# name the world still uses for them, because a repository will say Dilithium
# years after the standard renamed it.
PQ_PRIMITIVES = {
    "ml-dsa": {"family": "lattice", "std": "FIPS 204", "role": "signature",
               "alias": ["ml_dsa", "mldsa", "dilithium", "crystals-dilithium"]},
    "ml-kem": {"family": "lattice", "std": "FIPS 203", "role": "encapsulation",
               "alias": ["ml_kem", "mlkem", "kyber", "crystals-kyber"]},
    "slh-dsa": {"family": "hash", "std": "FIPS 205", "role": "signature",
                "alias": ["slh_dsa", "slhdsa", "sphincs", "sphincs+"]},
    "fn-dsa": {"family": "lattice", "std": "FIPS 206 draft", "role": "signature",
               "alias": ["fn_dsa", "fndsa", "falcon"]},
    "xmss": {"family": "hash", "std": "RFC 8391", "role": "signature",
             "alias": ["xmssmt"]},
    "lms": {"family": "hash", "std": "RFC 8554", "role": "signature",
            "alias": ["hss", "lm-ots"]},
    "winternitz": {"family": "hash", "std": "none", "role": "signature",
                   "alias": ["wots", "w-ots"]},
    "picnic": {"family": "symmetric", "std": "none", "role": "signature",
               "alias": []},
    "sqisign": {"family": "isogeny", "std": "none", "role": "signature",
                "alias": []},
    # Families and candidates that were never searched for at all. Several are
    # broken or withdrawn and are still worth finding, because a chain running
    # SIKE is carrying a scheme that fell to a classical attack in 2022 and an
    # index silent about it is not serving that chain's holders.
    "ntru": {"family": "lattice", "std": "none", "role": "encapsulation",
             "alias": ["ntruprime", "sntrup", "ntruhps", "ntruhrss"]},
    "saber": {"family": "lattice", "std": "none", "role": "encapsulation",
              "alias": ["lightsaber", "firesaber"]},
    "newhope": {"family": "lattice", "std": "none", "role": "encapsulation",
                "alias": []},
    "mayo": {"family": "multivariate", "std": "none", "role": "signature",
             "alias": []},
    "uov": {"family": "multivariate", "std": "none", "role": "signature",
            "alias": ["rainbowsig"]},
    "snova": {"family": "multivariate", "std": "none", "role": "signature",
              "alias": []},
    "hawk": {"family": "lattice", "std": "none", "role": "signature",
             "alias": []},
    "raccoon": {"family": "lattice", "std": "none", "role": "signature",
                "alias": []},
    "sike": {"family": "isogeny", "std": "withdrawn", "role": "encapsulation",
             "alias": ["sidh", "csidh"],
             "note": "broken by a classical attack in 2022, finding it is a warning"},
    "frodo": {"family": "lattice", "std": "none", "role": "encapsulation",
              "alias": ["frodokem"]},
    "bike": {"family": "code", "std": "none", "role": "encapsulation",
             "alias": []},
    "hqc": {"family": "code", "std": "FIPS draft", "role": "encapsulation",
            "alias": []},
    "classic-mceliece": {"family": "code", "std": "none",
                         "role": "encapsulation", "alias": ["mceliece"]},
}

# Quantum resistance does not only arrive as a named scheme. A proof system
# built on hashes is resistant by construction, and the project building one
# has no reason to write Dilithium anywhere in it. A STARK over FRI with a
# Merkle commitment and a sponge hash rests on nothing Shor can take, and an
# index looking only for NIST names scores it zero and reports a chain with a
# fully post quantum proof system as having none.
#
# These are claimed only where the thing they imply is absent. A proof system
# naming FRI and also naming a pairing curve is not resistant, it is a mixture,
# and the pairing decides. So each construction carries the primitives that
# would contradict it.
PQ_CONSTRUCTIONS = {
    "stark": {"family": "hash", "what": "a proof system resting on hashes alone",
              "role": "proof", "contradicted_by": ["bn254", "bls12", "kzg", "groth16", "pairing"]},
    "fri": {"family": "hash", "what": "a low degree test built on hash commitments",
            "role": "proof", "contradicted_by": ["bn254", "bls12", "kzg", "groth16", "pairing"]},
    "merkle": {"family": "hash", "what": "a commitment built from a hash tree",
               "role": "commitment", "contradicted_by": []},
    "poseidon": {"family": "hash", "what": "an arithmetisation friendly hash",
                 "role": "hash", "contradicted_by": []},
    "rescue": {"family": "hash", "what": "an arithmetisation friendly hash",
               "role": "hash", "contradicted_by": []},
    "sha3": {"family": "hash", "what": "a standard hash, weakened by Grover and not broken",
             "role": "hash", "contradicted_by": []},
    "keccak": {"family": "hash", "what": "a standard hash, weakened by Grover and not broken",
               "role": "hash", "contradicted_by": []},
    "blake3": {"family": "hash", "what": "a standard hash, weakened by Grover and not broken",
               "role": "hash", "contradicted_by": []},
    "sponge": {"family": "hash", "what": "a hash construction",
               "role": "hash", "contradicted_by": []},
    # Algorand's subset sum hash, which sits under its post quantum state
    # proofs and is declared in its own go.mod. It was in no table here, so
    # the chain furthest along on hash based signatures had the hash those
    # signatures rest on go unread.
    "sumhash": {"family": "hash", "what": "a subset sum hash used under hash "
                                          "based state proofs",
                "role": "hash", "contradicted_by": []},
    "blake2b": {"family": "hash", "what": "a standard hash, weakened by Grover "
                                          "and not broken",
                "role": "hash", "contradicted_by": []},
    "blake2s": {"family": "hash", "what": "a standard hash, weakened by Grover "
                                          "and not broken",
                "role": "hash", "contradicted_by": []},
    "shake": {"family": "hash", "what": "the extendable output function FIPS "
                                        "203 requires inside ML-KEM",
              "role": "hash", "contradicted_by": []},
    "mmr": {"family": "hash", "what": "a merkle mountain range, an append only "
                                      "hash accumulator",
            "role": "commitment", "contradicted_by": []},
    "poseidon2": {"family": "hash", "what": "an arithmetisation friendly hash",
                  "role": "hash", "contradicted_by": []},
}

# Where a construction is allowed to count. A hash based proof system really
# does make the proof layer resistant, and a Merkle commitment really does
# make a data commitment resistant. Hashing a message before signing it does
# nothing for the signature, which is taken by the curve underneath it, so a
# file using SHA3 must never read as post quantum work on an account layer.
# Counting it everywhere inflated eight layers at once on the first run.
CONSTRUCTION_LAYERS = {
    "stark": ["proofs", "da"],
    "fri": ["proofs", "da"],
    # A merkle tree used as a commitment serves data availability. A merkle
    # signature scheme is an account signature and a consensus signature, and
    # restricting merkle to commitments discarded the one chain on this board
    # actually running hash based signatures in production.
    "merkle": ["proofs", "da", "exposure", "accounts", "consensus"],
    "poseidon": ["proofs", "hash"],
    "rescue": ["proofs", "hash"],
    "sponge": ["proofs", "hash"],
    "sha3": ["hash"],
    "sumhash": ["hash", "accounts", "consensus"],
    "blake2b": ["hash"],
    "blake2s": ["hash"],
    "shake": ["hash"],
    "mmr": ["da", "proofs", "exposure"],
    "poseidon2": ["proofs", "hash"],
    "keccak": ["hash"],
    "blake3": ["hash"],
}

CONSTRUCTION_ALIAS = {}
for _k in PQ_CONSTRUCTIONS:
    CONSTRUCTION_ALIAS[_k] = _k
CONSTRUCTION_ALIAS["starks"] = "stark"
CONSTRUCTION_ALIAS["fri-pcs"] = "fri"
CONSTRUCTION_ALIAS["merkletree"] = "merkle"
CONSTRUCTION_ALIAS["merkle_tree"] = "merkle"
CONSTRUCTION_ALIAS["merklemountainrange"] = "mmr"
CONSTRUCTION_ALIAS["blake2"] = "blake2b"
CONSTRUCTION_ALIAS["shake128"] = "shake"
CONSTRUCTION_ALIAS["shake256"] = "shake"


# What a chain is standing on now. These are the schemes a quantum machine
# takes, and finding one in a layer is what makes that layer classical rather
# than simply unread.
CLASSICAL_PRIMITIVES = {
    "secp256k1": "discrete log on an elliptic curve",
    "ed25519": "discrete log on an elliptic curve",
    "sr25519": "discrete log on an elliptic curve",
    "p256": "discrete log on an elliptic curve",
    "secp256r1": "discrete log on an elliptic curve",
    "bls12-381": "pairing, broken with the curve",
    "bls12_381": "pairing, broken with the curve",
    "bn254": "pairing, broken with the curve",
    "bn128": "pairing, broken with the curve",
    "rsa": "integer factorisation",
    "kzg": "pairing commitment, broken with the curve",
    "groth16": "pairing proof, broken with the curve",
    "schnorr": "discrete log on an elliptic curve",
    "ecdsa": "discrete log on an elliptic curve",
    "x25519": "discrete log, and harvested traffic opens later",
}

ALIAS_TO_PRIMITIVE = {}
for _k, _v in PQ_PRIMITIVES.items():
    ALIAS_TO_PRIMITIVE[_k] = _k
    for _a in _v["alias"]:
        ALIAS_TO_PRIMITIVE[_a] = _k


def stage_from_evidence(ev):
    """The rung a layer sits on, decided only by what the evidence shows.

    The rule is mechanical so that two readers running it on the same evidence
    reach the same rung. Where several pieces of evidence point at different
    rungs the furthest one wins, because a chain that shipped to mainnet does
    not go back to being a draft when someone opens a new issue.
    """
    best = 0
    for e in ev:
        k = e.get("kind")
        if k == "release" and e.get("default_on"):
            best = max(best, 6)
        elif k == "release":
            best = max(best, 5)
        elif k == "merged" and e.get("testnet"):
            best = max(best, 4)
        elif k == "merged":
            best = max(best, 4)
        elif k == "code":
            # code sitting on the default branch is further along than a branch
            best = max(best, 4 if e.get("default_branch") else 3)
        elif k == "pr":
            best = max(best, 3)
        elif k == "spec":
            best = max(best, 2)
        elif k in ("issue", "discussion"):
            best = max(best, 1)
    return best


def score(layers):
    """The chain's position, out of a hundred.

    Each layer contributes its weight scaled by how far up the ladder it has
    climbed, so a chain carries a hundred only when every layer it has is on
    by default. A layer that does not apply to a chain, a data availability
    commitment on a chain that publishes no blobs, is taken out of the total
    rather than counted as a failure.
    """
    got = 0.0
    out_of = 0.0
    for l in LAYERS:
        st = layers.get(l["id"])
        if st is None or st.get("n/a"):
            continue
        out_of += l["weight"]
        got += l["weight"] * (float(st.get("stage", 0)) / TOP)
    if out_of <= 0:
        return 0.0, 0.0
    return round(100.0 * got / out_of, 2), out_of


def headline_stage(layers):
    """The one rung to print beside the chain's name.

    This is the furthest any counted layer has reached, which is how both of
    the trackers this index is measured against present it. It is printed with
    the lowest rung beside it, because the furthest layer alone flatters a
    chain whose accounts are covered and whose bridge is not.
    """
    vals = [st.get("stage", 0) for lid, st in layers.items()
            if not st.get("n/a") and lid in LAYER_BY_ID]
    if not vals:
        return 0, 0
    return max(vals), min(vals)
