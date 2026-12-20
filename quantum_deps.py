import re

# a git dependency in a Cargo manifest or lock file, with its pinned commit
CARGO_GIT = re.compile(
    r'(?P<name>[A-Za-z0-9_-]+)\s*=\s*\{[^}]*?git\s*=\s*"(?P<url>[^"]+)"'
    r'(?:[^}]*?rev\s*=\s*"(?P<rev>[0-9a-fA-F]{7,40})")?[^}]*\}', re.S)
CARGO_LOCK = re.compile(
    r'name\s*=\s*"(?P<name>[^"]+)"\s*\n\s*version\s*=\s*"[^"]*"\s*\n\s*'
    r'source\s*=\s*"git\+(?P<url>[^"?]+)(?:\?rev=(?P<rev>[0-9a-fA-F]{7,40}))?')
# a go module path, which carries its host and owner in the name itself
GO_REQ = re.compile(r'^\s*(?P<url>(?:github\.com|gitlab\.com)/[\w.\-]+/[\w.\-]+)'
                    r'\s+v(?P<ver>[\w.\-+]+)', re.M)
# a javascript dependency held in a repository rather than in the registry
NPM_GIT = re.compile(r'"(?P<name>[^"]+)"\s*:\s*"(?:github:|git\+)?'
                     r'(?P<url>[^"]*github\.com[^"]+)"')

MANIFESTS = ("Cargo.toml", "Cargo.lock", "go.mod", "go.sum", "package.json",
             "cabal.project", "stack.yaml", "pom.xml", "build.gradle")


def owner_of(url):
    m = re.search(r"github\.com[/:]([^/]+)/([^/\s\".]+)", url or "")
    if not m:
        return None, None
    return m.group(1), m.group(2).replace(".git", "")


def from_text(path, text):
    """Every repository a manifest points at, with the commit where pinned."""
    out = {}
    base = path.rsplit("/", 1)[-1].lower()
    if base == "cargo.toml":
        for m in CARGO_GIT.finditer(text):
            o, r = owner_of(m.group("url"))
            if o:
                out.setdefault("%s/%s" % (o, r), m.group("rev"))
    elif base == "cargo.lock":
        for m in CARGO_LOCK.finditer(text):
            o, r = owner_of(m.group("url"))
            if o:
                out.setdefault("%s/%s" % (o, r), m.group("rev"))
    elif base in ("go.mod", "go.sum"):
        for m in GO_REQ.finditer(text):
            o, r = owner_of("https://" + m.group("url"))
            if o:
                out.setdefault("%s/%s" % (o, r), None)
    elif base == "package.json":
        for m in NPM_GIT.finditer(text):
            o, r = owner_of(m.group("url"))
            if o:
                out.setdefault("%s/%s" % (o, r), None)
    return out


def same_house(repo, dep):
    """Whether a dependency belongs to the chain that pulls it in."""
    a = (repo or "").split("/")[0].lower()
    b = (dep or "").split("/")[0].lower()
    if not a or not b:
        return False
    if a == b:
        return True
    try:
        import quantum_stack as _st
        if b in _st.SIBLINGS.get(a, []) or a in _st.SIBLINGS.get(b, []):
            return True
    except Exception:
        pass
    a2 = re.sub(r"[^a-z0-9]", "", a)
    b2 = re.sub(r"[^a-z0-9]", "", b)
    return a2 in b2 or b2 in a2


def walk_deps(repo, root, reader, limit=6):
    """The chain's own cryptography repositories, found through its manifests."""
    import os
    found, outside = {}, {}
    for base, dirs, files in os.walk(root):
        if ".git" in dirs:
            dirs.remove(".git")
        for f in files:
            if f not in MANIFESTS:
                continue
            full = os.path.join(base, f)
            try:
                if os.path.getsize(full) > 4 * 1024 * 1024:
                    continue
            except OSError:
                continue
            text = reader.slurp(full)
            if not text:
                continue
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            for dep, rev in from_text(rel, text).items():
                if dep.lower() == (repo or "").lower():
                    continue
                if same_house(repo, dep):
                    if dep not in found or (rev and not found[dep]):
                        found[dep] = rev
                else:
                    outside.setdefault(dep, rev)
    picked = sorted(found.items(), key=lambda kv: (kv[1] is None, kv[0]))[:limit]
    return picked, outside
