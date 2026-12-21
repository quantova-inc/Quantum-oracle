# -*- coding: utf-8 -*-
"""Turning a search hit into evidence, or throwing it away.

A public code search matches text, and text is not cryptography. Asking a
repository for lms returns every file holding the word realms. Asking for bike
returns the word bike. Taken at face value those hits put a chain on an index
it has no claim to be on, which is the fault this whole project exists to
correct, so no hit is carried until it has been confirmed against the file
itself.

A hit is confirmed three ways and discarded if it passes none.

The strongest is the path. A scheme living at crypto/falcon or in a file named
falconWrapper is named by the people who wrote it, and a directory is not an
accident of prose.

Next is the dependency manifest. A chain that builds against a lattice library
declares it in go.mod or Cargo.toml, and a declaration is a fact about the
build rather than a word in a document.

Last is the content, and only where the term stands as a whole identifier
beside work that signs, verifies or carries a key. A term inside a longer word
is not a match, and a term alone in prose with nothing cryptographic near it
is not a match either.

Everything else is dropped and counted, because the number thrown away is as
much a part of the record as the number kept.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import base64, re
import quantum_context as CTX

# A term has to stand on its own. These boundaries are what stop lms matching
# realms and bike matching the word bike.
def token(term):
    t = re.escape(term)
    return re.compile(r"(?<![0-9A-Za-z_])" + t + r"(?![0-9A-Za-z_])", re.I)


# Short terms are the dangerous ones, because an ordinary English word can
# carry them. These are never confirmed on content alone and need a path or a
# declared dependency behind them.
# Falcon is a bird and a great many other things, but a repository that names
# it beside work that signs is naming the scheme, and the window below already
# requires that. The ones left here are too short or too ordinary for any
# context to rescue.
# uov is three characters and base58 spells it by accident, which put a
# multivariate signature scheme on the board for a chain whose repository
# happens to carry a dump of account balances. mayo, hawk, raccoon and snova
# are the submissions named after a condiment, a bird and an animal, and every
# one of them is an ordinary word before it is a scheme. Each of these had a
# finding on the board and not one of them was real.
WEAK = {"lms", "hss", "bike", "hqc", "frodo", "picnic",
        "uov", "mayo", "hawk", "raccoon", "snova"}


def flat(x):
    """A name with its punctuation removed, so ml-dsa meets MLDSAVerify."""
    return re.sub(r"[^0-9a-z]", "", (x or "").lower())


# A scheme is written with its parameter set welded on far more often than
# not. MlDsa65PublicKey splits to ml, dsa65 and mldsa65publickey, and the
# wanted mldsa equals none of them, so seventy one real files were refused
# including one chain's production multisig. A part that begins with the
# scheme and continues into digits is the same scheme at a parameter set.
PARAM_TAIL = re.compile(r"^(?P<stem>[a-z]+?)(?P<num>\d{2,4})(?P<rest>[a-z0-9]*)$")


def same_scheme(part, want):
    """Whether one identifier part names the scheme, with or without a size."""
    f = flat(part)
    if f == want:
        return True
    if not f.startswith(want):
        return False
    tail = f[len(want):]
    # only a parameter set may follow, never more letters, so kyberswap stays
    # refused while kyber768 is accepted
    return bool(tail) and tail[0].isdigit()

# Where a build declares what it is made of.
# Every build file this index reads, in the spelling the comparison uses,
# which is lowercase. Five of the thirteen declared here could never match
# because the comparison lowercases the basename and the list did not, so a
# Cargo.lock and a CMakeLists.txt were listed and unreachable. The build
# files of the functional ecosystems were absent entirely, so the OCaml and
# Haskell chains this index now reads could not be checked against what they
# are built from.
MANIFESTS = ("go.mod", "go.sum", "cargo.toml", "cargo.lock", "package.json",
             "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
             "requirements.txt", "pyproject.toml", "poetry.lock", "pipfile",
             "gemfile", "gemfile.lock", "pom.xml", "build.gradle",
             "build.gradle.kts", "build.sbt", "cmakelists.txt",
             "conanfile.txt", "conanfile.py", "flake.nix", "default.nix",
             "dune", "dune-project", "cabal.project", "stack.yaml",
             "composer.json", "pubspec.yaml", "mix.exs", "project.clj",
             "vcpkg.json", "meson.build")

# Words that mark a line as cryptographic rather than conversational.
# The context test that decides whether a name is cryptography or coincidence.
# It matched public_key and publickey and not "public key" with a space, so a
# line reading k := mldsa65.GenerateKey() // public key failed it, on a file
# that is plainly doing cryptography. Separators are now optional throughout.
CRYPTO_NEAR = re.compile(
    r"sign|verif|pub[ _-]?key|public[ _-]?key|priv[ _-]?key|"
    r"private[ _-]?key|secret[ _-]?key|key[ _-]?pair|key[ _-]?gen|"
    r"generate[ _-]?key|derive[ _-]?key|signature|encapsulat|decapsulat|"
    r"\bkem\b|digest|hash|cipher|scheme|crypto|prove|proof|commit|"
    r"\bnonce\b|\bseed\b|\bentropy\b", re.I)


# A package whose name collides with a scheme is not that scheme. The DEDIS
# library go.dedis.ch/kyber is elliptic curves and pairings, entirely
# classical, and it is a dependency of drand and of every chain consuming
# drand randomness. Falcon on npm is a REST framework. A manifest line claims
# a scheme only where the package is actually that scheme.
IMPOSTOR_PACKAGES = re.compile(
    r"dedis\.ch/kyber|dedis/kyber|kyberswap|kyber-network|kybernetwork|"
    r"falconframework|falcon-?rest|falcon==|\bfalcon>=|pyfalcon|"
    r"org\.falcon|falcon\.js|whirlpool|orca-so|rescue-?time|"
    r"lms-?client|lms-?api|bike-?share|picnic-?table", re.I)

# and these are the libraries that really do implement a post quantum scheme
REAL_PQ_PACKAGES = re.compile(
    r"liboqs|open-?quantum-?safe|pqcrypto|pqclean|circl|bouncycastle|"
    r"kyber-?py|pyky|ml[-_]?kem|ml[-_]?dsa|dilithium|sphincs|falcon-?sign|"
    r"fips20[345]|oqs-?provider|rustpq|pqc-?rs|kem-?rs|dsa-?rs|"
    r"algorand/falcon|quantova/q-crypto|cloudflare/circl|"
    # the crate and module names these libraries actually publish under,
    # which is rarely the name of the scheme
    r"\boqs\b|pqc[_-]?kyber|pqc[_-]?dilithium|classic-?mceliece|"
    r"pq-?crystals|crystals-?go|crystals-?rs|kyber-?rs|dilithium-?rs|"
    r"fips203|fips204|fips205|ml-?kem-?rs|ml-?dsa-?rs|slh-?dsa-?rs|"
    r"sphincsplus|sphincs-?plus|falcon-?rs|pqcrypto-?\w+|rustcrypto|"
    r"algorand/go-sumhash|sumhash", re.I)


def confirm(path, term, content):
    """Why this hit counts, or nothing at all if it does not.

    Returns the ground it was confirmed on and how strongly, or None where the
    hit is a word rather than a scheme.
    """
    p = (path or "").lower()
    # Somebody else's code sitting in the tree is not this project's running
    # implementation. A chain vendoring a library for one curve receives the
    # whole library, including schemes it never calls, and this reader was
    # publishing those as running on mainnet.
    if not CTX.ours(path):
        return None
    base = p.rsplit("/", 1)[-1]
    rx = token(term)

    # The short names were only ever checked on the content branch, so
    # modules/bike, pkg/hqc and src/lms-export all confirmed at full weight
    # through the path. The list has to guard the strongest ground as well as
    # the weakest.
    weak_term = term.lower() in WEAK

    # one, the path names it. A file is named falconWrapper.go as often as
    # falcon_wrapper.go, so the name is broken on a change of case as well as
    # on punctuation. Without that, the one file that carries the scheme is
    # the file this reader throws away.
    for seg in (path or "").replace("\\", "/").split("/"):
        parts = re.split(r"[._\-]", seg)
        parts += re.findall(r"[A-Z]+(?![a-z])|[A-Z][a-z0-9]+|^[a-z0-9]+", seg)
        # The whole name counts as well as its parts. Splitting ml_dsa into
        # ml and dsa and then looking for mldsa found neither, which made
        # every snake case scheme name in Rust and Go invisible. That one
        # omission hid a chain that is post quantum from its genesis block.
        names = set(x.lower() for x in parts if x)
        names |= set(flat(x) for x in parts if x)
        names.add(seg.lower())
        names.add(flat(seg))
        want_f = flat(term)
        # A compound word splits into parts, and one of those parts can be the
        # scheme by coincidence. KyberSwapRouter yields a bare kyber, so the
        # whole segment is checked first: where it begins with the scheme and
        # continues into more letters it is one word, not the scheme beside
        # something else.
        # A blunt rule here refused falconWrapper, which is Algorand's real
        # file and a wrapper around Falcon, while catching KyberSwapRouter.
        # Shape cannot tell them apart, because both are the scheme followed
        # by more letters. Only a list of known product names can.
        if IMPOSTOR_PACKAGES.search(seg) or IMPOSTOR_PACKAGES.search(path or ""):
            continue
        if (term.lower() in names or want_f in names
                or any(same_scheme(n, want_f) for n in names)):
            if weak_term:
                return {"ground": "path", "weight": 0.5,
                        "why": ("a directory carries this name, and the name "
                                "is short enough to be an ordinary word, so "
                                "it is not taken as an implementation")}
            return {"ground": "path", "weight": 1.0,
                    "why": "the scheme names a file or a directory in the tree"}
        # A directory called leansphincs is about SPHINCS and a file called
        # kyberswap is about a currency exchange. The difference is length. A
        # cryptographic name of six characters or more does not turn up inside
        # ordinary words, so it is allowed to match within a path component,
        # while the short ones that caused realms to read as lms are not.
        # The threshold was six characters, and kyber and mlkem are five, so
        # the two schemes at the centre of the standard were the two the path
        # rule could never reach. Five is allowed where the scheme is a known
        # name rather than an ordinary word.
        _min = 5 if flat(term) in {"kyber", "mlkem", "mldsa", "fndsa",
                                   "slhdsa", "xmss"} else 6
        if len(flat(term)) >= _min and flat(term) in flat(seg):
            return {"ground": "path", "weight": 1.0,
                    "why": "the scheme names a file or a directory in the tree"}

    # two, the build declares it, and the package really is the scheme
    if base in MANIFESTS:
        if not content:
            return None
        for ln in content.splitlines():
            if not rx.search(ln) and flat(term) not in flat(ln):
                continue
            if IMPOSTOR_PACKAGES.search(ln):
                continue
            if CTX.NEGATED.search(ln):
                continue
            # Only a recognised implementation counts. A package merely
            # carrying the name proves nothing, and npm's falcon is a REST
            # framework while go.dedis.ch/kyber is classical elliptic curve
            # work. An unrecognised name is dropped rather than carried at a
            # reduced weight, because a weight is still a claim.
            if not REAL_PQ_PACKAGES.search(ln):
                continue
            return {"ground": "dependency", "weight": 1.0,
                    "why": "the build declares a library that implements this scheme"}
        return None

    if not content:
        return None

    # three, the content carries it as an identifier beside cryptographic work
    if term.lower() in WEAK:
        return None
    # A record is not an implementation. Release notes, language specs,
    # translation tables, api descriptions, test vectors and a dump of chain
    # state all carry scheme names without implementing anything, and they were
    # being read as the running build. The path branch above still reaches a
    # data file named after a scheme, because naming one is a real signal. What
    # it can no longer do is confirm on the words inside it.
    if CTX.data_only(path):
        return None
    lines = content.splitlines()
    want = flat(term)
    for i, ln in enumerate(lines):
        # a constant is written FalconSeedSize as often as falcon_seed_size,
        # so every identifier on the line is broken into its parts and each
        # part is compared whole. Breaking the identifier rather than
        # searching inside it is what keeps realms from counting as lms.
        if not rx.search(ln):
            parts = []
            for ident in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", ln):
                parts += re.split(r"_", ident)
                parts += re.findall(r"[A-Z]+(?![a-z])|[A-Z][a-z0-9]+|^[a-z0-9]+", ident)
            whole = set(flat(x) for x in parts if x)
            for ident in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", ln):
                whole.add(flat(ident))
            if want not in whole and not any(same_scheme(w, want) for w in whole):
                continue
        window = " ".join(lines[max(0, i - 2):i + 3])
        if CRYPTO_NEAR.search(window):
            stripped = ln.strip()
            # a line that is only a comment is talk, not an implementation
            comment = stripped.startswith(("//", "#", "*", "/*", "--", ";"))
            return {"ground": "comment" if comment else "code",
                    "weight": 0.4 if comment else 0.85,
                    "line": i + 1, "text": stripped[:160],
                    "why": ("the scheme is named in a comment beside "
                            "cryptographic work") if comment else
                           ("the scheme stands as an identifier beside "
                            "cryptographic work")}
    return None


def decode(blob_json):
    """The file as text, out of what the interface hands back."""
    if not isinstance(blob_json, dict):
        return None
    if blob_json.get("encoding") == "base64" and blob_json.get("content"):
        try:
            return base64.b64decode(blob_json["content"]).decode("utf-8", "replace")
        except Exception:
            return None
    c = blob_json.get("content")
    return c if isinstance(c, str) else None
