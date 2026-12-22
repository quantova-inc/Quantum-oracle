# -*- coding: utf-8 -*-
"""Reading a public repository with no key, no account and no rate limit.

This oracle is meant to be published, so it cannot hold a credential. A token
committed to a public repository is a token handed to everyone who clones it,
and telling each operator to bring their own only moves the danger somewhere
else. Git itself solves this, because a public repository is readable over the
plain protocol by anybody, without authentication and without a quota.

Reading the repository this way is also simply better than asking an interface
about it.

A search index is built by somebody else, on their schedule, and it is not
complete. Asked for falcon in one chain's repository it answered with sixty one
files, most of which were the word rather than the scheme. The tree at the
commit that chain is running holds exactly two falcon files. The tree is the
truth and the index is an opinion about it.

A tree is also fetched at a commit rather than at a branch, so what is read is
what is running and not what has landed since. And it is quick. A tree arrives
in about a second and a half, where the interface took six minutes for one
chain, which is the difference between an index that refreshes hourly and one
that refreshes twice a day.

Nothing here writes to a network or needs an account on one.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import os, re, subprocess, tempfile, time
import quantum_cache as CACHE

# Not the system temporary directory. systemd clears it by age, and a half
# cleared clone never heals, because a fetch only re-initialises when the git
# directory is missing entirely. A damaged config fails identically forever.
WORK = os.environ.get(
    "QR_WORK",
    "/var/lib/glerx-quantum/repos" if os.path.isdir("/var/lib") and
    os.access("/var/lib", os.W_OK)
    else os.path.join(tempfile.gettempdir(), "glerx-quantum-repos"))

# A working copy is deleted once its findings are written down, so a pass
# holds one repository at a time rather than all of them. Set this to zero to
# keep them, which is only useful while developing.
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
    """Every tag and branch the repository publishes, with no account.

    This is how a version a network reports becomes a commit. A node saying it
    runs five point one point two is matched against the tag of that name, and
    the tag carries the commit, so the claim becomes checkable.
    """
    hit = CACHE.get("refs", repo, ttl=CACHE.TTL_REFS)
    if hit is not None:
        return hit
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
    return CACHE.put("refs", repo, got)


def version_core(name):
    """The release numbers out of a tag or a version, wherever they sit.

    A project that prefixes its tags, mainnet-v1.86.1 and GreatVoyage-v4.8.2
    among them, names the same release as a node reporting 1.86.1 or 4.8.2.
    Read from the front of the name only, every one of those matched nothing.
    """
    m = re.search(r"v?(\d+(?:\.\d+){0,3})", str(name or ""), re.I)
    if not m:
        return ()
    got = []
    for seg in m.group(1).split(".")[:3]:
        mm = re.match(r"(\d+)", seg)
        if not mm:
            break
        got.append(int(mm.group(1)))
    return tuple(got)


def same_release(a, b):
    """Whether two release numbers name the same release.

    A node reporting 26.0.0 and a project tagging v26.0 are the same release,
    because the build number a node states is not a number the project writes
    into its tag.
    """
    if not a or not b:
        return False
    if a == b:
        return True
    if len(a) == 3 and a[2] == 0 and b == a[:2]:
        return True
    if len(b) == 3 and b[2] == 0 and a == b[:2]:
        return True
    return False


def ground_of(how):
    """Which half of the proof a resolution stood on.

    A commit the node named is the whole of the first half in one reply. A
    version the node named, carried to the tag the project published under
    that name, is the same proof one step weaker, because an operator can
    build a changed tree and report the release number unchanged. Anything
    else is a release this index chose, not one the network confirmed.
    """
    h = str(how or "")
    if h.startswith("the commit the node reported"):
        return "commit"
    if h.startswith("tag "):
        return "version"
    return None


def resolve(repo, version=None, commit=None):
    """A commit, out of whatever the network was able to say about itself.

    A commit given by the node is taken as it stands and only lengthened. A
    version is matched against the published tags, loosely enough that a node
    reporting three parts meets a tag carrying four.

    A short commit that sits at no published ref used to be returned anyway,
    and nothing downstream could do a thing with it. Git will not send an
    object named by an eight character prefix, because a fetch has to name a
    whole object id, so the read came back empty and the chain scored zero
    with a commit printed beside it. BNB Chain reports
    Geth/v1.8.2-4e1c8247, that prefix is an internal commit rather than the
    tag's, and the project publishes v1.8.2 at a commit this index can read
    perfectly well. The same shape emptied Filecoin. A version that resolves
    is now preferred over a commit that cannot be fetched, and the reading
    says which of the two it used.
    """
    r = refs(repo)
    if commit:
        for sha in r.values():
            if sha.startswith(commit.lower()):
                return sha, "the commit the node reported, found among the published refs"
        if len(commit) >= 40:
            return commit.lower(), ("the commit the node reported, not matching "
                                    "any published ref")
        if not version:
            return None, ("the node reported %s, which is too short to fetch "
                          "and sits at no published ref, and it named no "
                          "version to fall back on" % commit)
        # fall through to the version, and say so in the note below
    if not version:
        return None, "the node gave neither a version nor a commit"
    short = bool(commit) and len(commit) < 40
    note = (" (the commit %s the node reported sits at no published ref and "
            "is too short to fetch)" % commit) if short else ""
    v = version.lstrip("vV")
    for name, sha in r.items():
        if name.lstrip("vV") == v:
            return sha, "tag %s%s" % (name, note)
    # A node reports 5.1.2 and the project tags v5.1.2-stable, so the parts
    # are compared as numbers with whatever word trails them removed. Comparing
    # the text instead left every tagged release unmatched.
    core = version_core(v)
    cands = [(n, sh) for n, sh in r.items()
             if core and version_core(n) == core]
    if not cands:
        cands = [(n, sh) for n, sh in r.items()
                 if core and same_release(core, version_core(n))]
    if cands:
        # a stable tag is preferred over a beta or a candidate carrying the
        # same numbers, because a network running the numbers is running the
        # release rather than the test of it
        cands.sort(key=lambda kv: (0 if "stable" in kv[0] else
                                   2 if re.search(r"beta|rc|alpha|dev", kv[0]) else 1))
        return cands[0][1], "tag %s%s" % (cands[0][0], note)
    return None, "no published tag carries version %s%s" % (version, note)


def fetch_tree(repo, sha):
    """The tree at one commit, without the contents of any file in it.

    The filter is what keeps this cheap. Git sends the shape of the repository
    and holds every file back until one is actually asked for, so a repository
    of several gigabytes costs a few megabytes to look at.
    """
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
            # the network reported a commit the public repository will not
            # serve, which is itself a finding. Aptos mainnet does this. The
            # caller is told rather than handed a silent empty tree.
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


# The directories a chain keeps its cryptography in. Pulling only these is what
# makes a full read cheap. A repository of three thousand files has perhaps two
# hundred that could carry a signature scheme, and the rest are documentation,
# tests of unrelated things and vendored dependencies.
# Every ecosystem lays a repository out differently. Go puts its packages at
# the top, Rust puts them under crates, a javascript workspace uses packages,
# and a chain written in any of them may keep its node under node or core. A
# list of Go shaped names found nothing at all in a Rust workspace, so the
# containers every ecosystem uses are listed beside the parts that hold
# cryptography.
CONTAINERS = ("crates", "src", "packages", "lib", "libs", "modules", "pkg",
              "internal", "core", "node", "chain", "runtime", "client",
              "components", "apps", "services")
INTEREST = CONTAINERS + (
            "crypto", "consensus", "signature", "validator", "p2p", "network",
            "keys", "account", "wallet", "vm", "precompile", "bridge", "light",
            "protocol", "primitives", "cipher", "pqc", "quantum", "merkle",
            "stateproof", "zk", "proof", "transport", "noise", "tls")

# A repository small enough to read whole is read whole, because choosing
# directories can only lose files and costs nothing to skip.
# Guessing which directories hold cryptography was wrong four times over. Go
# chains use crypto at the top, Rust uses crates, Polkadot uses substrate and
# cumulus, the Cosmos SDK uses x and app. Every guess that missed produced a
# score of zero that looked like a finding rather than a failure, which is the
# worst kind of bug an index can have. So the tree is read whole, and the
# directory list is kept only for repositories too large to take at once.
WHOLE_UNDER = 20000

MANIFEST_NAMES = ("go.mod", "Cargo.toml", "package.json", "requirements.txt",
                  "pyproject.toml", "pom.xml", "build.gradle", "CMakeLists.txt")


def candidates(paths, terms):
    """The files worth opening, out of the whole tree.

    A path naming a scheme is taken whatever it sits under, because that is the
    strongest evidence there is. Beyond those, only files inside the parts of
    the tree that hold cryptography are opened, together with the build files
    that declare what the project is made against.
    """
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
    """Bring the contents of these files down in as few round trips as can be.

    A partial clone holds the shape of the repository and none of its contents,
    so asking for a file one at a time costs a round trip each. Asking for them
    together costs one.
    """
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
    """Put the parts of the tree that can hold cryptography onto disk.

    Asking for files one at a time over a partial clone costs a round trip
    each, which for one chain ran past ten minutes. A sparse checkout asks for
    all of them together and takes about four seconds, so the whole index can
    be read in the time one chain used to take. The working copy is kept
    between passes, and a second pass at the same commit costs nothing.
    """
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


# A chain is written in whatever its authors chose. Reading only the languages
# this scanner was first built against meant Cardano's Haskell and Mina's
# OCaml were walked straight past, and both were published as carrying no post
# quantum work when neither had been opened at all. Every language a network
# in this index is written in belongs here, and a new one is added before that
# network is scored rather than after.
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
    # contract and chain specific. Several of these hold hundreds of real
    # files. TON keeps 788 .tolk files in its own crypto directory, Flow has
    # 314 .cdc, and a formal specification in .tla is where one chain states
    # what its consensus actually proves.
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


# The part of the list above that is a language rather than a declaration. A
# manifest states what a build is made against and a container recipe states
# how to run something built somewhere else, and neither of those is the thing
# that runs on a network. Held apart so a reader can ask whether a repository
# holds any code at all, which is a different question from whether it holds
# files, and one that nothing here could ask before.
MANIFEST_EXTS = (".mod", ".sum", ".toml", ".json", ".lock", ".nix", ".gradle",
                 ".xml", ".opam", ".yaml", ".yml", ".sbt", ".kts", ".cmake",
                 ".bzl", ".cabal")
CODE_EXTS = tuple(e for e in SOURCE_EXTS if e not in MANIFEST_EXTS)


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
            # A symbolic link is not a file in the tree. Git stores the target
            # path at that address, so a stranger checking the receipt gets the
            # hash of the link while this reader opened it, followed it, and
            # hashed whatever it points at. The two can never agree. What the
            # link points at is walked in its own right, so nothing is lost by
            # passing the link over, and QRL's wallet alone keeps seven hundred
            # of them under the directory its iOS dependencies install into.
            if os.path.islink(full):
                continue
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


def default_head(repo):
    """The head of the branch a project publishes its work on.

    Read only where a project has published no release whatever. Three of the
    networks on this board run software whose repository carries branches and
    no tags at all, so there was no version to resolve and no tag to fall back
    to, and each one read as a chain with no code in it. The head of a branch
    is not proof of what a network runs, so it is marked unpinned exactly as a
    newest tag is and caps every layer below mainnet. It is still the project's
    own published work rather than nothing.
    """
    try:
        r = refs(repo)
    except Exception:
        return None
    for name in ("main", "master", "develop", "trunk"):
        if r.get(name):
            return name, r[name]
    return None


def newest_tag(repo):
    """The highest version the project has published, as a name and a commit.

    Used only where a network refuses to say which build it runs. What comes
    back is the project's own newest release, which is the most favourable
    reading available to that chain, and it is marked unpinned so nobody
    mistakes it for a statement about the running network.
    """
    import re as _re
    try:
        r = refs(repo)
    except Exception:
        return None
    # Only a tag shaped like a version counts. A branch named after a pull
    # request carries digits too, and one of them was being read as release
    # six thousand seven hundred and thirty five.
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
        # a project may prefix its tags, mainnet-v1.2.3 and testnet-v1.2.3
        # among them, so the version is looked for anywhere in the name rather
        # than only at the front. Sui publishes no tag this reader would have
        # accepted otherwise and came back with nothing at all.
        if not _re.search(r"v?\d+\.\d+(\.\d+)?", name):
            continue
        if _re.search(r"test|dev|rc|alpha|beta", name, _re.I) and not _re.search(
                r"main|stable|release", name, _re.I):
            continue
        nums = [int(x) for x in _re.findall(r"\d+", name)[:3]]
        if not nums:
            continue
        while len(nums) < 3:
            nums.append(0)
        # A monorepo tags more than its node. Sui publishes sui-graphql-v2024
        # beside mainnet-v1, and taken on numbers alone the graphql component
        # wins because its version is a year. A tag naming the production
        # network is preferred over any other, whatever the numbers say.
        # A tag carrying a compiled artifact is not a tag carrying source.
        # Arbitrum publishes v3.2.0-binary-release pointing at a tree holding
        # one README, and preferring the word release picked it over the code.
        if _re.search(r"binary|docker|image|artifact|nightly", name, _re.I):
            continue
        # Naming the production network outranks the numbers, because Sui
        # publishes sui-graphql-v2024 beside mainnet-v1 and a year beats a one.
        # The words release and stable used to sit here too and they say
        # nothing about which component a tag belongs to, only which channel,
        # so release/v1.31.2 outranked v1.39.2 and Filecoin was read eight
        # releases behind the build its own nodes report. They are a tie break
        # between tags carrying the same numbers instead.
        # A release tag writes its version as a version, either on its own or
        # straight after a v. A tag that puts words in front of the numbers is
        # usually naming something else that happens to be numbered: Filecoin
        # publishes ntwk-nerpa-11.04.0 for a test network and BNB Chain
        # publishes fusion-audit-4.0 for an audit, and on numbers alone both
        # outranked every real release those projects have ever made.
        vee = 1 if _re.match(r"^(v|[a-z]*[-/]v)?\d+\.\d+", name, _re.I) else 0
        # Two shapes that are not releases however they are written. A major
        # in the hundreds of thousands is a build counter wearing a version's
        # clothes, as in Tezos's v1121914.0, and a version made only of nines
        # is the placeholder a project uses for an unreleased branch, as in
        # etherlink-v999.999. Both outranked every real release of the project
        # publishing them. A four digit major is left alone, because TON and
        # the Internet Computer number their releases by year.
        # A release numbers its major in the tens, or by the year. Anything
        # between the two is a build counter or a joke, and Tezos publishes
        # both: v1121914.0 counting builds, etherlink-v999.999 holding a place
        # and octez-v80085.1235 amusing somebody. Each one outranked every
        # real release of the project publishing it. Years are left alone
        # because TON and the Internet Computer number releases by year.
        if nums[0] > 100 and not (2000 <= nums[0] <= 2100):
            continue
        net = 1 if _re.search(r"mainnet", name, _re.I) else 0
        rel = 1 if _re.search(r"stable|release", name, _re.I) else 0
        pre = 1 if _re.search(r"alpha|beta|rc|dev|pre", name, _re.I) else 0
        # The version shape outranks the network word. Aptos publishes
        # aptos-node-mainnet_20221115.0, a date from 2022 carrying the word
        # mainnet, and it beat every release the project has made since.
        key = (vee, net, nums[0], nums[1], nums[2], rel, -pre)
        if best is None or key > best[0]:
            best = (key, name, r.get(name + "^{}", sha))
    return (best[1], best[2]) if best else None
