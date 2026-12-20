import base64, re
import quantum_context as CTX

# A term has to stand on its own. These boundaries are what stop lms matching
# realms and bike matching the word bike.
def token(term):
    t = re.escape(term)
    return re.compile(r"(?<![0-9A-Za-z_])" + t + r"(?![0-9A-Za-z_])", re.I)


WEAK = {"lms", "hss", "bike", "hqc", "frodo", "picnic"}


def flat(x):
    """A name with its punctuation removed, so ml-dsa meets MLDSAVerify."""
    return re.sub(r"[^0-9a-z]", "", (x or "").lower())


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

MANIFESTS = ("go.mod", "go.sum", "cargo.toml", "cargo.lock", "package.json",
             "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
             "requirements.txt", "pyproject.toml", "poetry.lock", "pipfile",
             "gemfile", "gemfile.lock", "pom.xml", "build.gradle",
             "build.gradle.kts", "build.sbt", "cmakelists.txt",
             "conanfile.txt", "conanfile.py", "flake.nix", "default.nix",
             "dune", "dune-project", "cabal.project", "stack.yaml",
             "composer.json", "pubspec.yaml", "mix.exs", "project.clj",
             "vcpkg.json", "meson.build")

CRYPTO_NEAR = re.compile(
    r"sign|verif|pub[ _-]?key|public[ _-]?key|priv[ _-]?key|"
    r"private[ _-]?key|secret[ _-]?key|key[ _-]?pair|key[ _-]?gen|"
    r"generate[ _-]?key|derive[ _-]?key|signature|encapsulat|decapsulat|"
    r"\bkem\b|digest|hash|cipher|scheme|crypto|prove|proof|commit|"
    r"\bnonce\b|\bseed\b|\bentropy\b", re.I)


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
    """Why this hit counts, or nothing at all if it does not."""
    p = (path or "").lower()
    if not CTX.ours(path):
        return None
    base = p.rsplit("/", 1)[-1]
    rx = token(term)

    weak_term = term.lower() in WEAK

    for seg in (path or "").replace("\\", "/").split("/"):
        parts = re.split(r"[._\-]", seg)
        parts += re.findall(r"[A-Z]+(?![a-z])|[A-Z][a-z0-9]+|^[a-z0-9]+", seg)
        names = set(x.lower() for x in parts if x)
        names |= set(flat(x) for x in parts if x)
        names.add(seg.lower())
        names.add(flat(seg))
        want_f = flat(term)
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
    lines = content.splitlines()
    want = flat(term)
    for i, ln in enumerate(lines):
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
