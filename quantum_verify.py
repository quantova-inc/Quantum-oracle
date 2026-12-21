# -*- coding: utf-8 -*-
"""A second reader, built to disagree with the first.

Everything in this index so far was written by one hand, and a test written by
the hand that wrote the bug tends to pass. Twenty six of them did, while forty
three chains were being read wrong, because the test and the fault shared an
assumption about how a scheme name is spelled.

The answer used in aviation and in cryptographic certification is two
implementations that must agree. Where they do, the finding stands. Where they
differ, one of them is wrong and the finding is held back until it is known
which. That is the only technique that reliably catches a fault neither the
author nor their tests can see.

So this file shares no code with the scanner. It reaches the file by a
different route, over the raw host rather than through a clone. It matches by
a different method, tokenising the source and comparing words rather than
splitting identifiers and rejoining them. It recomputes the hash itself. It
knows nothing about layers, scores or tiers, and it answers exactly one
question for each claim the scanner made, which is whether that scheme really
appears in that file at that commit.

A disagreement is reported and never resolved here. Deciding which reader is
right is a person's job.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import concurrent.futures as fut
import hashlib, json, re, sys, time, urllib.request
import quantum_cache as CACHE

RAW = "https://raw.githubusercontent.com/%s/%s/%s"
UA = {"User-Agent": "GLERX-quantum-verifier/1.0 (independent check)"}

# The schemes, written out again from the standards rather than imported, so a
# mistake in the scanner's table cannot travel into the check of that table.
SCHEMES = {
    "ml-dsa":   ["mldsa", "ml dsa", "dilithium", "crystalsdilithium"],
    "ml-kem":   ["mlkem", "ml kem", "kyber", "crystalskyber"],
    "slh-dsa":  ["slhdsa", "slh dsa", "sphincs", "sphincsplus"],
    "fn-dsa":   ["fndsa", "fn dsa", "falcon"],
    "xmss":     ["xmss", "xmssmt"],
    "lms":      ["lms", "hss", "lmots"],
    "winternitz": ["winternitz", "wots"],
    "frodo":    ["frodo", "frodokem"],
    "bike":     ["bike"],
    "hqc":      ["hqc"],
    "classic-mceliece": ["mceliece", "classicmceliece"],
    "picnic":   ["picnic"],
    "sqisign":  ["sqisign"],
    # Streamlined NTRU Prime is what Decred's mixing actually imports, as
    # sntrup4591761. This reader had no entry for the family at all, so it
    # looked for the bare word ntru, did not find it, and reported five real
    # findings as absent. The whole chain was then withheld on a disagreement
    # that was this reader's fault rather than the scanner's.
    "ntru":     ["ntru", "ntruprime", "sntrup", "ntruhps", "ntruhrss",
                 "streamlinedntruprime"],
}

# Words in the file that make a cryptographic reading of a name credible. The
# scanner looks at two lines either side; this one looks at the whole file,
# which is a different question and will sometimes give a different answer.
CRYPTO = re.compile(r"sign|verif|key|signature|crypto|cipher|digest|hash|"
                    r"encapsulat|kem|scheme|proof|commit", re.I)

# Tokenising rather than splitting. Every run of letters and digits in the
# file becomes a word, punctuation and case are discarded, and a scheme is
# present if its name is one of those words. ml_dsa, mlDsa, ML-DSA and
# MLDSAVerify all reduce the same way, and realms never reduces to lms.
# An identifier carries its underscores. Dropping them before the word is
# formed turns ml_dsa into ml and dsa and loses the name entirely, which is
# the fault that hid a whole chain from the scanner. This reader was written
# fresh and made the same mistake on its first run, which is the clearest
# argument there is for having two of them.
WORD = re.compile(r"[A-Za-z][A-Za-z0-9_]*")
CAMEL = re.compile(r"[A-Z]+(?![a-z])|[A-Z][a-z0-9]*|[a-z0-9]+")


def pieces(raw):
    """Every reading of one identifier, whole and broken."""
    out = {raw.lower(), re.sub(r"[^a-z0-9]", "", raw.lower())}
    for part in raw.split("_"):
        if part:
            out.add(part.lower())
            out.add(re.sub(r"[^a-z0-9]", "", part.lower()))
    bits = CAMEL.findall(raw)
    for i in range(len(bits)):
        out.add(bits[i].lower())
        if i + 1 < len(bits):
            out.add((bits[i] + bits[i + 1]).lower())
    return out


def words(text):
    out = set()
    for raw in WORD.findall(text or ""):
        out |= pieces(raw)
    return out


# A manifest declares what a project depends on and holds no cryptography by
# its nature, so the test for cryptographic work in the file refuses every one
# of them. A dependency on a post quantum library is exactly the kind of claim
# this reader exists to confirm, and three chains were withheld over a go.mod
# and two Cargo.toml files naming the very scheme their repository is called
# after.
MANIFEST = re.compile(
    r"(^|/)(go\.(mod|sum)|cargo\.(toml|lock)|package(-lock)?\.json|"
    r"pyproject\.toml|requirements[^/]*\.txt|gemfile(\.lock)?|poetry\.lock|"
    r"pom\.xml|build\.gradle[^/]*|yarn\.lock|pnpm-lock\.yaml|"
    r"composer\.(json|lock)|mix\.exs|packages\.config)$"
    r"|\.csproj$|\.cabal$|\.nimble$", re.I)


def present(scheme, path, text):
    """Whether this scheme really appears in this file, decided independently."""
    names = SCHEMES.get(scheme, [scheme])
    flat_path = re.sub(r"[^a-z0-9]", "", (path or "").lower())
    bag = words(text)
    seg_bag = set()
    for seg in re.split(r"[/]+", path or ""):
        if seg:
            seg_bag |= pieces(seg)
        for sub in re.split(r"[._\-]+", seg):
            if sub:
                seg_bag |= pieces(sub)
    # The text with punctuation taken out, for two spellings the word bag
    # cannot hold. A hyphen ends a word, so ml-dsa becomes ml and dsa and the
    # name is gone, and a parameter set runs the number into the name, so
    # MlDsa87 becomes mldsa87 and sntrup4591761 becomes exactly that. Stellar
    # writes both in the same repository and this reader found neither, so
    # three real findings were reported absent and the chain was withheld.
    flat_text = re.sub(r"[^a-z0-9]", "", (text or "").lower())

    def carried(flat):
        """Whether a word in this file is this name, or this name and a number."""
        if flat in bag:
            return True
        for w in bag:
            if w.startswith(flat) and w[len(flat):].isdigit():
                return True
        return False

    for n in names:
        flat = re.sub(r"[^a-z0-9]", "", n)
        if flat in seg_bag:
            return True, "named by the path"
        if len(flat) >= 6 and flat in flat_path:
            return True, "named inside the path"
        if carried(flat):
            if CRYPTO.search(text or ""):
                return True, "named in a file that does cryptographic work"
            if MANIFEST.search(path or ""):
                return True, "named as a dependency in a manifest"
            return False, "named, but nothing cryptographic in the file"
        # A name of five characters or more, found in the file with its
        # punctuation removed. Short names are left to the word bag, because
        # lms inside realms is exactly what that bag exists to refuse.
        if len(flat) >= 5 and flat in flat_text:
            if CRYPTO.search(text or ""):
                return True, "named in a file that does cryptographic work"
            if MANIFEST.search(path or ""):
                return True, "named as a dependency in a manifest"
            return False, "named, but nothing cryptographic in the file"
    return False, "not present"


def blob(text):
    b = text.encode("utf-8") if isinstance(text, str) else text
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(b))
    h.update(b)
    return h.hexdigest()


def fetch(repo, commit, path, tries=4):
    """A file at a commit as bytes, retried, because one refusal is no answer.

    Nothing retried anywhere before this, and a measured two in three hundred
    raw fetches fail outright. With a gate that withholds a whole chain on a
    single unreachable receipt, that put a quarter of the board out of reach
    on ordinary network weather rather than on anything about the chains.
    """
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(RAW % (repo, commit, path), headers=UA)
            with urllib.request.urlopen(req, timeout=30) as f:
                # bytes, because the hash has to be of the file the host
                # served and not of what came back from a decoder. Replacing
                # an undecodable byte and encoding the result again gives a
                # hash of something that is in no repository, and this reader
                # would then refuse a receipt that was right.
                return f.read()
        except Exception as e:
            last = e
            time.sleep(min(8, 0.6 * (2 ** i)))
    raise last


# A verdict depends on the rules in this file as much as on the file it reads,
# so the cache is keyed on both. It was keyed on the file alone and held with
# no expiry, so every verdict this reader had ever reached was served back for
# ever. When the reader was taught the NTRU family and learned to read a
# hyphenated name and a parameter number, twelve networks stayed withheld on
# verdicts it no longer held, over findings that were right all along. This
# number goes up whenever present() or SCHEMES changes, and whenever the
# way a file is fetched or hashed changes, because a verdict held under
# the old hashing is an answer to a different question.
RULES = "4"


def check(claim):
    """One claim from the scanner, answered without using any of its code."""
    key = "%s|%s|%s|%s|%s" % (RULES, claim.get("repo"), claim.get("commit"),
                              claim.get("path"), claim.get("scheme"))
    hit = CACHE.get("verify", key)
    if hit is not None:
        out = dict(claim)
        out.update(hit)
        return out
    out = dict(claim)
    out["agrees"] = None
    out["verifier"] = None
    try:
        raw = fetch(claim["repo"], claim["commit"], claim["path"])
    except Exception as e:
        out["verifier"] = "the file could not be fetched, %s" % type(e).__name__
        return out
    got = blob(raw)
    out["blob_recomputed"] = got
    out["blob_matches"] = (got == claim.get("blob")) if claim.get("blob") else None
    ok, why = present(claim.get("scheme"), claim.get("path"),
                      raw.decode("utf-8", "replace"))
    out["verifier"] = why
    out["agrees"] = bool(ok)
    CACHE.put("verify", key, {"agrees": out["agrees"], "verifier": why,
                              "blob_recomputed": got,
                              "blob_matches": out.get("blob_matches")})
    return out


def run(receipts, workers=8, limit=None):
    rs = receipts[:limit] if limit else receipts
    with fut.ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(check, rs))


def report(results):
    agree = [r for r in results if r.get("agrees") is True]
    differ = [r for r in results if r.get("agrees") is False]
    failed = [r for r in results if r.get("agrees") is None]
    hashes = [r for r in results if r.get("blob_matches") is False]
    return {"checked": len(results), "agree": len(agree),
            "disagree": len(differ), "unreachable": len(failed),
            "hash_mismatches": len(hashes),
            "disagreements": differ[:40], "bad_hashes": hashes[:20]}
