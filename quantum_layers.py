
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
        "paths": ["bridge", "ibc", "light_client", "lightclient", "threshold",
                  "mpc", "settlement", "relayer", "oracle", "gateway",
                  "crosschain", "cross_chain", "peg"],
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
        "what": "The length of the hashes the chain depends on. Grover halves "
                "the effective strength, so a 256 bit hash holds and a 128 bit "
                "one does not.",
        "paths": ["sha256", "keccak", "blake", "poseidon", "hash"],
    },
]
LAYER_BY_ID = dict((l["id"], l) for l in LAYERS)
TOTAL_WEIGHT = sum(l["weight"] for l in LAYERS)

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

CONSTRUCTION_LAYERS = {
    "stark": ["proofs", "da"],
    "fri": ["proofs", "da"],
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
    """The rung a layer sits on, decided only by what the evidence shows."""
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
    """The chain's position, out of a hundred."""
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
    """The one rung to print beside the chain's name."""
    vals = [st.get("stage", 0) for lid, st in layers.items()
            if not st.get("n/a") and lid in LAYER_BY_ID]
    if not vals:
        return 0, 0
    return max(vals), min(vals)
