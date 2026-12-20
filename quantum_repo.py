import os, re, subprocess, tempfile, time

WORK = os.environ.get(
    "QR_WORK",
    "/var/lib/glerx-quantum/repos" if os.path.isdir("/var/lib") and
    os.access("/var/lib", os.W_OK)
    else os.path.join(tempfile.gettempdir(), "glerx-quantum-repos"))

KEEP_SOURCE = os.environ.get("QR_KEEP", "") == "1"
ENV = dict(os.environ)
ENV["GIT_TERMINAL_PROMPT"] = "0"
ENV["GIT_ASKPASS"] = "true"
ENV["GCM_INTERACTIVE"] = "never"


def _git(args, cwd=None, timeout=300):
    r = subprocess.run(["git"] + args, cwd=cwd, env=ENV, timeout=timeout,
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout).strip()[:220])
    return r.stdout


def url_of(repo):
    """The plain address of a repository named owner over name."""
    if repo.startswith("http") or repo.startswith("git@"):
        return repo
    return "https://github.com/" + repo


def local(repo):
    return os.path.join(WORK, re.sub(r"[^A-Za-z0-9]+", "_", repo))


def refs(repo):
    """Every tag and branch the repository publishes, with no account."""
    out = _git(["ls-remote", "--tags", "--heads", url_of(repo)], timeout=120)
    got = {}
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) != 2:
            continue
        sha, ref = parts[0].strip(), parts[1].strip()
        # an annotated tag is published twice, once bare and once peeled, and
        # the peeled one points at the commit rather than the tag object
        name = ref.replace("refs/tags/", "").replace("refs/heads/", "")
        if name.endswith("^{}"):
            got[name[:-3]] = sha
        elif name not in got:
            got[name] = sha
    return got


def resolve(repo, version=None, commit=None):
    """A commit, out of whatever the network was able to say about itself."""
    r = refs(repo)
    if commit:
        for sha in r.values():
            if sha.startswith(commit.lower()):
                return sha, "the commit the node reported, found among the published refs"
        return commit.lower(), "the commit the node reported, not matching any published ref"
    if not version:
        return None, "the node gave neither a version nor a commit"
    v = version.lstrip("vV")
    for name, sha in r.items():
        if name.lstrip("vV") == v:
            return sha, "tag %s" % name
    def parts(x):
        got = []
        for seg in str(x).lstrip("vV").split(".")[:3]:
            m = re.match(r"(\d+)", seg)
            if not m:
                break
            got.append(int(m.group(1)))
        return tuple(got)

    core = parts(v)
    cands = [(n, sh) for n, sh in r.items()
             if core and parts(n) == core]
    if cands:
        cands.sort(key=lambda kv: (0 if "stable" in kv[0] else
                                   2 if re.search(r"beta|rc|alpha|dev", kv[0]) else 1))
        return cands[0][1], "tag %s" % cands[0][0]
    return None, "no published tag carries version %s" % version


def fetch_tree(repo, sha):
    """The tree at one commit, without the contents of any file in it."""
    d = local(repo)
    if not os.path.isdir(os.path.join(d, ".git")):
        os.makedirs(d, exist_ok=True)
        _git(["init", "-q"], cwd=d)
        _git(["remote", "add", "origin", url_of(repo)], cwd=d)
    try:
        _git(["fetch", "-q", "--depth=1", "--filter=blob:none", "origin", sha],
             cwd=d, timeout=600)
        head = "FETCH_HEAD"
    except RuntimeError as e:
        if "not our ref" in str(e):
            raise RuntimeError("the commit the network reported is not in the "
                               "public repository")
        # some hosts refuse a fetch of a bare commit, so the whole shape is
        # taken and the commit is found inside it
        _git(["fetch", "-q", "--filter=blob:none", "--tags", "origin"],
             cwd=d, timeout=900)
        head = sha
    return d, head


def tree(repo, sha):
    """Every path in the repository at that commit."""
    d, head = fetch_tree(repo, sha)
    out = _git(["ls-tree", "-r", head, "--name-only"], cwd=d, timeout=180)
    return d, head, [p for p in out.splitlines() if p]


def read(repo, sha, path, head=None):
    """One file as it stood at that commit."""
    d = local(repo)
    h = head or "FETCH_HEAD"
    try:
        return _git(["cat-file", "-p", "%s:%s" % (h, path)], cwd=d, timeout=120)
    except RuntimeError:
        return None


def permalink(repo, sha, path=None, line=None):
    """The address a reader opens to see the same thing this oracle saw."""
    base = "https://github.com/%s" % repo
    if not path:
        return "%s/commit/%s" % (base, sha)
    u = "%s/blob/%s/%s" % (base, sha, path)
    return u + ("#L%d" % line if line else "")


CONTAINERS = ("crates", "src", "packages", "lib", "libs", "modules", "pkg",
              "internal", "core", "node", "chain", "runtime", "client",
              "components", "apps", "services")
INTEREST = CONTAINERS + (
            "crypto", "consensus", "signature", "validator", "p2p", "network",
            "keys", "account", "wallet", "vm", "precompile", "bridge", "light",
            "protocol", "primitives", "cipher", "pqc", "quantum", "merkle",
            "stateproof", "zk", "proof", "transport", "noise", "tls")

WHOLE_UNDER = 20000

MANIFEST_NAMES = ("go.mod", "Cargo.toml", "package.json", "requirements.txt",
                  "pyproject.toml", "pom.xml", "build.gradle", "CMakeLists.txt")


def candidates(paths, terms):
    """The files worth opening, out of the whole tree."""
    import re as _re
    named, inside, manifests = [], [], []
    low_terms = [t.lower() for t in terms]
    for p in paths:
        lp = p.lower()
        base = lp.rsplit("/", 1)[-1]
        if base in [m.lower() for m in MANIFEST_NAMES]:
            manifests.append(p)
            continue
        if any(t in _re.sub(r"[^0-9a-z]", "", lp) for t in
               [_re.sub(r"[^0-9a-z]", "", t) for t in low_terms if len(t) >= 6]):
            named.append(p)
            continue
        if any(t in lp for t in low_terms):
            named.append(p)
            continue
        if not lp.endswith((".go", ".rs", ".c", ".cc", ".cpp", ".h", ".hpp",
                            ".py", ".java", ".ts", ".js", ".sol", ".kt", ".cs")):
            continue
        seg = lp.split("/")
        if any(any(i in s for i in INTEREST) for s in seg[:-1]):
            inside.append(p)
    return named, inside, manifests


def pull(repo, sha, paths, head=None, chunk=400):
    """Bring the contents of these files down in as few round trips as can be."""
    d = local(repo)
    h = head or "FETCH_HEAD"
    got = {}
    paths = list(paths)
    for i in range(0, len(paths), chunk):
        batch = paths[i:i + chunk]
        spec = "".join("%s:%s\n" % (h, p) for p in batch)
        try:
            r = subprocess.run(["git", "cat-file", "--batch"], cwd=d, env=ENV,
                               input=spec, capture_output=True, text=True,
                               timeout=600, errors="replace")
        except Exception:
            continue
        out = r.stdout
        pos = 0
        for p in batch:
            nl = out.find("\n", pos)
            if nl < 0:
                break
            head_line = out[pos:nl]
            bits = head_line.split()
            if len(bits) < 3 or bits[1] != "blob":
                pos = nl + 1
                continue
            try:
                size = int(bits[2])
            except ValueError:
                pos = nl + 1
                continue
            body = out[nl + 1:nl + 1 + size]
            got[p] = (bits[0], body)
            pos = nl + 1 + size + 1
    return got


def checkout(repo, sha, head=None, dirs=None, tree_size=None):
    """Put the parts of the tree that can hold cryptography onto disk."""
    d = local(repo)
    h = head or "FETCH_HEAD"
    want = list(dirs or INTEREST)
    if tree_size is not None and tree_size < WHOLE_UNDER:
        try:
            _git(["sparse-checkout", "disable"], cwd=d, timeout=120)
        except RuntimeError:
            pass
        try:
            _git(["checkout", "-q", h], cwd=d, timeout=900)
            return d
        except RuntimeError:
            pass
    try:
        _git(["sparse-checkout", "init", "--cone"], cwd=d, timeout=120)
        _git(["sparse-checkout", "set"] + want, cwd=d, timeout=180)
    except RuntimeError:
        pass
    try:
        _git(["checkout", "-q", h], cwd=d, timeout=900)
    except RuntimeError:
        try:
            _git(["checkout", "-q", "--force", h], cwd=d, timeout=900)
        except RuntimeError:
            return None
    return d


SOURCE_EXTS = (
    # systems
    ".go", ".rs", ".c", ".cc", ".cpp", ".cxx", ".h", ".hpp", ".hh", ".zig",
    # functional
    ".hs", ".lhs", ".cabal", ".ml", ".mli", ".re", ".ex", ".exs", ".erl",
    ".hrl", ".scala", ".clj", ".fs",
    # managed
    ".java", ".kt", ".cs", ".swift", ".dart",
    # scripted
    ".py", ".ts", ".tsx", ".js", ".mjs", ".rb", ".nim",
    ".sol", ".move", ".cairo", ".clar", ".teal", ".qs", ".vy", ".fc", ".tact",
    ".tolk", ".cdc", ".mligo", ".ligo", ".jsligo", ".pact", ".circom",
    ".mo", ".leo", ".scilla", ".ride", ".ral", ".aes", ".sway", ".huff",
    # specification and interface definitions, where a chain states its shape
    ".tla", ".proto", ".thrift", ".capnp", ".fbs", ".cddl", ".asn1",
    # assembly, where a hand written primitive usually lives
    ".s", ".asm", ".S",
    # manifests, which declare what a build is made against
    ".mod", ".sum", ".toml", ".json", ".lock", ".nix", ".gradle", ".xml",
    ".opam", ".yaml", ".yml", ".cabal", ".sbt", ".kts", ".cmake", ".bzl",
)


def walk(root, exts=SOURCE_EXTS):
    """Every readable source file in the working copy, with its path."""
    out = []
    if not root or not os.path.isdir(root):
        return out
    for base, dirs, files in os.walk(root):
        if ".git" in dirs:
            dirs.remove(".git")
        for f in files:
            if not f.lower().endswith(exts):
                continue
            full = os.path.join(base, f)
            try:
                if os.path.getsize(full) > 2 * 1024 * 1024:
                    continue
            except OSError:
                continue
            out.append((os.path.relpath(full, root).replace(os.sep, "/"), full))
    return out


def slurp(full):
    """One file as text, or nothing if it is not text at all."""
    try:
        with open(full, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return None


def newest_tag(repo):
    """The highest version the project has published, as a name and a commit."""
    import re as _re
    try:
        r = refs(repo)
    except Exception:
        return None
    best = None
    heads = set()
    try:
        out = _git(["ls-remote", "--heads", url_of(repo)], timeout=120)
        for line in out.splitlines():
            bits = line.split("\t")
            if len(bits) == 2:
                heads.add(bits[1].replace("refs/heads/", "").strip())
    except Exception:
        pass
    for name, sha in r.items():
        if name.endswith("^{}") or name in heads:
            continue
        if not _re.search(r"v?\d+\.\d+(\.\d+)?", name):
            continue
        if _re.search(r"test|dev|rc|alpha", name, _re.I) and not _re.search(
                r"main|stable|release", name, _re.I):
            continue
        nums = [int(x) for x in _re.findall(r"\d+", name)[:3]]
        if not nums:
            continue
        while len(nums) < 3:
            nums.append(0)
        if _re.search(r"binary|docker|image|artifact|nightly", name, _re.I):
            continue
        rel = 1 if _re.search(r"mainnet|stable|release", name, _re.I) else 0
        pre = 1 if _re.search(r"alpha|beta|rc|dev|pre", name, _re.I) else 0
        key = (rel, nums[0], nums[1], nums[2], -pre)
        if best is None or key > best[0]:
            best = (key, name, r.get(name + "^{}", sha))
    return (best[1], best[2]) if best else None
