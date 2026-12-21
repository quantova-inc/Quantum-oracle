# -*- coding: utf-8 -*-
"""Scan, keep the findings, throw the source away.

An earlier shape of this reader kept every repository it had ever opened. On
one machine that reached eleven gigabytes across three hundred and fifteen
clones, with no eviction and no age policy, and it would have reached eighty
eight gigabytes at five hundred chains. It was carrying the entire public
source of the industry in order to say something about it.

None of that weight was ever needed, because the receipt is the artifact. A
finding carries the repository, the commit, the path and the hash git itself
computes for that file's contents. Anyone can fetch the file from the public
host and compute the same hash, which is the whole point of the receipt and
the reason this index can be checked by a stranger. Keeping the source to
prove something a forty character hash already proves is storage spent on
nothing.

So a scan takes the tree, reads it, writes down what it found, and deletes it.
The footprint of a pass is one repository at a time rather than all of them,
and what survives is the findings file, which is measured in megabytes.

A weekly cadence makes this cheaper still. Most repositories do not move in a
week, and asking the remote for its current commit costs one cheap call with
no clone at all. Where the commit is the one already recorded, the previous
findings stand unchanged and nothing is fetched. Only a chain that actually
moved is read again.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import json, io, os, shutil, time

LEDGER = os.environ.get("QS_LEDGER",
                        os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     "quantum_scanned.json"))


# What the findings in this ledger were read by. A commit is immutable, but
# the reader is not, and nothing here was keyed on the reader. So a fix to how
# a file is read reached only the repositories that happened to move
# afterwards, and every chain that stood still kept findings from the old
# reader for ever. The hash in a receipt was being taken from decoded text
# rather than from the file's bytes, and without this the corrected hash would
# have landed on a handful of repositories and nowhere else. The verdict cache
# in quantum_verify already learned the same lesson.
#
# Raise this whenever the reading changes, and the next pass reads everything
# again.
READER = "2"


def load_ledger():
    """What was scanned, at which commit, and when."""
    try:
        return json.load(io.open(LEDGER, encoding="utf-8"))
    except Exception:
        return {}


def save_ledger(led):
    tmp = LEDGER + ".tmp"
    io.open(tmp, "w", encoding="utf-8").write(
        json.dumps(led, ensure_ascii=False, indent=1))
    os.replace(tmp, LEDGER)


def unchanged(led, repo, commit):
    """Whether this repository is already recorded at this exact commit.

    A commit is immutable, so a repository at a commit already read has
    nothing new to say. This is what makes a weekly pass cost almost nothing
    for the chains that did not move, which in practice is most of them.
    """
    prev = led.get(repo)
    return bool(prev and commit and prev.get("commit") == commit
                and prev.get("reader") == READER)


def record(led, repo, commit, findings, rejected):
    led[repo] = {"commit": commit, "reader": READER,
                 "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                 "findings": findings, "rejected": rejected}
    return led


def discard(path):
    """Remove a working copy once its findings are written down.

    The git directory goes with it. What is kept is the record, and the record
    is what a reader checks against the public host rather than against
    anything held here.
    """
    if not path or not os.path.isdir(path):
        return 0
    size = 0
    for base, dirs, files in os.walk(path):
        for f in files:
            try:
                size += os.path.getsize(os.path.join(base, f))
            except OSError:
                pass
    shutil.rmtree(path, ignore_errors=True)
    return size


def footprint(root):
    """What the cache is holding right now, in bytes and directories."""
    if not root or not os.path.isdir(root):
        return 0, 0
    total, dirs = 0, 0
    for name in os.listdir(root):
        d = os.path.join(root, name)
        if not os.path.isdir(d):
            continue
        dirs += 1
        for base, _sub, files in os.walk(d):
            for f in files:
                try:
                    total += os.path.getsize(os.path.join(base, f))
                except OSError:
                    pass
    return total, dirs


def human(n):
    for unit in ("bytes", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return "%.1f %s" % (n, unit)
        n /= 1024.0
