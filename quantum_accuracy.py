# -*- coding: utf-8 -*-
"""How much of a chain was actually read, published beside what was found.

A tick on a layer is worth nothing on its own. It matters whether the reader
opened the node, followed the chain into the repositories its cryptography
lives in, and could tie all of it to the build the network is running. Two
chains can both show a green consensus layer where one was read completely and
the other was read through a single file in a repository nobody could pin.

So coverage is scored separately from result and printed next to it. A low
figure is not an accusation against the chain. It is this index admitting how
far it got, which is the difference between a measurement and a guess.

Nothing here can raise a chain's position. It only says how much weight the
position carries.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.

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


# A repository that holds a notice instead of a codebase. Injective publishes
# one file called SOURCE_CODE_IS_PRIVATE where its node should be, and several
# projects do something similar. This is not a reading failure and it is not a
# finding about cryptography. It is a chain that nobody outside it can audit,
# which for an index built on reading code is the most consequential fact
# there is about that chain, so it gets a state of its own rather than being
# filed under unread.
PRIVATE_MARKERS = ("source_code_is_private", "private", "proprietary",
                   "closed_source", "code_is_private")


def is_private(paths):
    """Whether a repository publishes something other than its source.

    Returns a whole clause rather than a word, because the two ways a project
    can fail to publish its code read as different sentences and the board
    prints the sentence.
    """
    import quantum_repo as R
    real = [p for p in (paths or [])
            if not p.lower().endswith((".md", ".txt", ".license", ".gitignore"))
            and "license" not in p.lower()]
    for p in (paths or []):
        stem = p.rsplit("/", 1)[-1].lower().replace("-", "_").replace(".", "_")
        for m in PRIVATE_MARKERS:
            if m in stem:
                return True, ("the repository holds %s where its code should be"
                              % p)
    if not real and paths:
        return True, ("the repository holds %s where its code should be"
                      % (paths[0] if paths else "a notice"))
    # A repository can carry plenty of files and still publish no code at all.
    # The Hyperliquid node repository holds two container recipes, a compose
    # file, a cron entry, a prune script, two readmes, a licence and a signing
    # key, and not one file in any language this index reads. What that network
    # runs is a binary built somewhere else, which is the same fact as a notice
    # standing in for the source and was being published as ten layers nobody
    # had opened.
    if paths and not any(str(p).lower().endswith(R.CODE_EXTS)
                         for p in paths):
        return True, ("the repository holds no file in any language this index "
                      "reads, so what the network runs was built somewhere "
                      "else and published as a binary")
    if len(real) > 3:
        return False, None
    return False, None


def mark(layer_state, pinned, read_ok):
    """The one character a cell shows, and what it is allowed to claim.

    Four states and they are not interchangeable. A cross says this layer rests
    on cryptography a quantum machine breaks. A dash says this reader could not
    see the layer at all. Printing the first where the second is true is the
    mistake that makes an index worthless, so a chain that was not read shows
    dashes and never crosses.
    """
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
