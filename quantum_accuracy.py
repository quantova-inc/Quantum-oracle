
# what each part of a complete reading is worth
WEIGHTS = {
    "pinned": 40,     # the running build is tied to a commit
    "node": 20,       # the node repository was opened and read
    "crypto": 20,     # the chain's own cryptography repositories were followed
    "placed": 20,     # the evidence found could be placed on the stack
}


def score(rec):
    """A coverage figure out of a hundred, with the reason for every point."""
    got, why = 0, []

    if rec.get("build_pinned") and rec.get("running_commit"):
        got += WEIGHTS["pinned"]
        why.append("the running build is pinned to a commit")
    elif rec.get("running_commit"):
        got += 12
        why.append("a release was read, but the network does not say which "
                   "build it runs")
    else:
        why.append("no commit could be resolved for this network")

    ev = rec.get("evidence") or []
    if ev:
        got += WEIGHTS["node"]
        why.append("the node repository was read")
    else:
        why.append("no source was read for this network")

    deps = rec.get("crypto_repos") or []
    read = [d for d in deps if d.get("files") is not None]
    if read:
        pinned = sum(1 for d in read if d.get("pinned"))
        got += WEIGHTS["crypto"] if pinned else WEIGHTS["crypto"] // 2
        why.append("%d dependency repositor%s followed%s"
                   % (len(read), "y" if len(read) == 1 else "ies",
                      ", pinned" if pinned else ", unpinned"))
    elif ev:
        why.append("no cryptography repository was found in the manifests")

    if ev:
        placed = sum(1 for e in ev if e.get("layer"))
        frac = placed / float(len(ev))
        got += int(round(WEIGHTS["placed"] * frac))
        why.append("%d of %d findings could be placed on the stack"
                   % (placed, len(ev)))

    return min(100, got), why


def band(n):
    """What a figure of that size means, in a word."""
    if n >= 80:
        return "complete"
    if n >= 60:
        return "good"
    if n >= 40:
        return "partial"
    if n >= 20:
        return "thin"
    return "unread"


PRIVATE_MARKERS = ("source_code_is_private", "private", "proprietary",
                   "closed_source", "code_is_private")


def is_private(paths):
    """Whether a repository holds a notice where its source should be."""
    real = [p for p in (paths or [])
            if not p.lower().endswith((".md", ".txt", ".license", ".gitignore"))
            and "license" not in p.lower()]
    if len(real) > 3:
        return False, None
    for p in (paths or []):
        stem = p.rsplit("/", 1)[-1].lower().replace("-", "_").replace(".", "_")
        for m in PRIVATE_MARKERS:
            if m in stem:
                return True, p
    if not real and paths:
        return True, (paths[0] if paths else None)
    return False, None


def mark(layer_state, pinned, read_ok):
    """The one character a cell shows, and what it is allowed to claim."""
    if read_ok == "private":
        return ("private", "the source is not public, so no one outside this "
                           "project can verify what it runs")
    if not read_ok:
        return "unread", "not assessed, this reader could not open the stack"
    st = (layer_state or {}).get("stage", 0)
    files = (layer_state or {}).get("files", 0)
    if st >= 5 and pinned:
        return "live", "post quantum and present in the build the network runs"
    if st >= 4 or (st >= 3 and files):
        return "work", "post quantum work found, not proven live on this layer"
    if files:
        return "work", "named in the source, not yet an implementation"
    return "classical", "no post quantum work found, this layer stays classical"
