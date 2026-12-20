import re

# scheme, parameter, and the NIST category it claims
LEVELS = {
    # FIPS 204, lattice signatures
    "ml-dsa-44":  {"scheme": "ml-dsa", "category": 2, "equiv": "AES-128",
                   "note": "the lowest of the three standardised sets"},
    "ml-dsa-65":  {"scheme": "ml-dsa", "category": 3, "equiv": "AES-192",
                   "note": "the middle set, a common default"},
    "ml-dsa-87":  {"scheme": "ml-dsa", "category": 5, "equiv": "AES-256",
                   "note": "the highest standardised set"},
    # FIPS 203, lattice encapsulation
    "ml-kem-512":  {"scheme": "ml-kem", "category": 1, "equiv": "AES-128",
                    "note": "the lowest of the three standardised sets"},
    "ml-kem-768":  {"scheme": "ml-kem", "category": 3, "equiv": "AES-192",
                    "note": "the middle set, a common default"},
    "ml-kem-1024": {"scheme": "ml-kem", "category": 5, "equiv": "AES-256",
                    "note": "the highest standardised set"},
    # FIPS 206 draft, lattice signatures over NTRU
    "falcon-512":  {"scheme": "fn-dsa", "category": 1, "equiv": "AES-128",
                    "note": "small signatures, the lower parameter set"},
    "falcon-1024": {"scheme": "fn-dsa", "category": 5, "equiv": "AES-256",
                    "note": "small signatures, the higher parameter set"},
    "fn-dsa-512":  {"scheme": "fn-dsa", "category": 1, "equiv": "AES-128",
                    "note": "small signatures, the lower parameter set"},
    "fn-dsa-1024": {"scheme": "fn-dsa", "category": 5, "equiv": "AES-256",
                    "note": "small signatures, the higher parameter set"},
    # FIPS 205, hash based signatures
    "slh-dsa-128s": {"scheme": "slh-dsa", "category": 1, "equiv": "AES-128",
                     "note": "small signatures, slower to sign"},
    "slh-dsa-128f": {"scheme": "slh-dsa", "category": 1, "equiv": "AES-128",
                     "note": "fast signing, larger signatures"},
    "slh-dsa-192s": {"scheme": "slh-dsa", "category": 3, "equiv": "AES-192",
                     "note": "small signatures, slower to sign"},
    "slh-dsa-192f": {"scheme": "slh-dsa", "category": 3, "equiv": "AES-192",
                     "note": "fast signing, larger signatures"},
    "slh-dsa-256s": {"scheme": "slh-dsa", "category": 5, "equiv": "AES-256",
                     "note": "small signatures, slower to sign"},
    "slh-dsa-256f": {"scheme": "slh-dsa", "category": 5, "equiv": "AES-256",
                     "note": "fast signing, larger signatures"},
}

# how a project actually writes them, which is rarely how the standard does
SPELLINGS = {
    "ml-dsa-44": ["mldsa44", "ml_dsa_44", "dilithium2", "dilithium-2"],
    "ml-dsa-65": ["mldsa65", "ml_dsa_65", "dilithium3", "dilithium-3"],
    "ml-dsa-87": ["mldsa87", "ml_dsa_87", "dilithium5", "dilithium-5"],
    "ml-kem-512": ["mlkem512", "ml_kem_512", "kyber512", "kyber-512"],
    "ml-kem-768": ["mlkem768", "ml_kem_768", "kyber768", "kyber-768"],
    "ml-kem-1024": ["mlkem1024", "ml_kem_1024", "kyber1024", "kyber-1024"],
    "falcon-512": ["falcon512", "falcon_512"],
    "falcon-1024": ["falcon1024", "falcon_1024"],
    "slh-dsa-128s": ["sphincs128s", "sphincssha2128ssimple", "sphincsshake128ssimple"],
    "slh-dsa-128f": ["sphincs128f", "sphincssha2128fsimple", "sphincsshake128fsimple"],
    "slh-dsa-192s": ["sphincs192s", "sphincssha2192ssimple"],
    "slh-dsa-192f": ["sphincs192f", "sphincssha2192fsimple"],
    "slh-dsa-256s": ["sphincs256s", "sphincssha2256ssimple"],
    "slh-dsa-256f": ["sphincs256f", "sphincssha2256fsimple"],
}

HYBRID = re.compile(
    r"hybrid[_-]?(signature|signing|sig\b|keyexchange|key_exchange|kem|"
    r"certificate|cert\b|pubkey|publickey)|"
    r"(signature|signing|kem|key)[_-]?hybrid|"
    r"(ecdsa|ed25519|secp256k1|x25519)[_-]?\+?[_-]?(ml[_-]?dsa|ml[_-]?kem|"
    r"dilithium|kyber|falcon|sphincs)|"
    r"(ml[_-]?dsa|ml[_-]?kem|dilithium|kyber)[_-]?\+?[_-]?(ecdsa|ed25519|"
    r"secp256k1|x25519)|dual[_-]?signature|composite[_-]?(sig|key)|"
    r"x25519mlkem|p256[_-]?mlkem|secp256r1mlkem", re.I)


def flat(x):
    return re.sub(r"[^a-z0-9]", "", (x or "").lower())


def read(text, path=""):
    """Every parameter set named in one file."""
    blob = flat((text or "")[:400000]) + flat(path)
    out = {}
    for canon, spellings in SPELLINGS.items():
        for sp in [canon] + spellings:
            if flat(sp) in blob:
                out[canon] = dict(LEVELS[canon], named=sp)
                break
    return out


# a post quantum scheme has to be present for a hybrid claim to mean anything
PQ_NEAR = re.compile(r"ml[_-]?dsa|ml[_-]?kem|dilithium|kyber|falcon|sphincs|"
                     r"slh[_-]?dsa|fn[_-]?dsa|xmss", re.I)


def hybrid_in(text, path=""):
    """Whether this file really pairs a classical scheme with a post quantum one."""
    body = (text or "")[:200000]
    m = HYBRID.search(body) or HYBRID.search(path or "")
    if not m:
        return False
    return bool(PQ_NEAR.search(body) or PQ_NEAR.search(path or ""))


def summarise(found, hybrid=False):
    """The weakest category a chain actually chose, which is the one that binds."""
    if not found:
        return None
    worst = min(found.values(), key=lambda v: v["category"])
    best = max(found.values(), key=lambda v: v["category"])
    return {
        "lowest_category": worst["category"],
        "lowest_named": worst["named"],
        "lowest_equiv": worst["equiv"],
        "highest_category": best["category"],
        "highest_named": best["named"],
        "sets": sorted(found),
        "hybrid": hybrid,
        "why": ("the lowest parameter set in use is %s at NIST category %d, "
                "about the work of breaking %s"
                % (worst["named"], worst["category"], worst["equiv"])),
    }
