# -*- coding: utf-8 -*-
"""A receipt for every claim, so one figure can be checked without trust.

An aggregator asking to be cited has to answer one question from a reader who
believes none of it. Show me, for this single claim, exactly what you read and
how I confirm it myself. Anything that cannot answer that is an opinion with a
number attached.

So every finding carries a receipt. The receipt names the repository, the
commit, the file, the hash of the file's contents, the scheme that was found,
the line it was found on, and the ground it was confirmed on. From those a
reader runs three commands against the public internet, with no account and no
cooperation from this index, and either gets the same hash or does not.

A receipt is a fact and nothing more. It does not say the chain is secure. It
says this file, at this commit, contained this string, and here is how to see
that for yourself. Judgments are built on top of receipts by a published
function, and are recomputable by anyone holding the receipts.

The hash is git's own object hash for the file's contents, which is what the
repository already publishes, so verification needs nothing this index made up.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import hashlib, json, os


def blob_hash(text):
    """Git's object hash for a file's contents.

    Computed the way git computes it, so a reader comparing against the
    repository is comparing like with like rather than against a digest only
    this index knows how to produce.
    """
    if isinstance(text, str):
        text = text.encode("utf-8")
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(text))
    h.update(text)
    return h.hexdigest()


def blob_hash_of(full, body=None):
    """Git's object hash for a file as the repository actually stores it.

    Read as bytes, because the hash has to be of what is in the repository and
    not of what came back from a decoder. A file is opened as text everywhere
    else in this index so it can be searched, and text mode turns a carriage
    return into nothing and a byte it cannot decode into a replacement
    character. Hashing that produces forty characters nobody can reproduce
    from the public source, which is the one thing a receipt exists to allow.

    QRL keeps the file holding its account state with Windows line endings. Its
    receipt pointed a reader at a hash the reader could never get, the second
    reader refused it, and the whole network was withheld on a difference that
    was this reader's and not the repository's.
    """
    try:
        with open(full, "rb") as fh:
            return blob_hash(fh.read())
    except OSError:
        # unreadable, so the hash is whatever the caller managed to read, and
        # the empty blob gate downstream already refuses the nothing case
        return blob_hash(body or "")


def real_empty(full, body):
    """Whether a file hashes to git's empty blob because it is empty.

    An empty file has a real hash and a stranger checking it against the
    repository gets the same forty characters back. A file that could not be
    opened produces the very same hash and means nothing at all. The two look
    identical in a receipt, so the difference is asked of the file on disk
    rather than guessed at. Several projects keep empty files whose names carry
    the evidence, a package marker inside a directory named for the scheme it
    holds, and those were being read as failures of this reader.
    """
    if body:
        return False
    try:
        return os.path.getsize(full) == 0
    except OSError:
        return False


def make(repo, commit, path, scheme, ground, line=None, blob=None, body=None):
    """One receipt, holding only what a reader can check themselves."""
    if blob is None and body is not None:
        blob = blob_hash(body)
    return {
        "repo": repo,
        "commit": commit,
        "path": path,
        "blob": blob,
        "scheme": scheme,
        "ground": ground,
        "line": line,
        "url": "https://github.com/%s/blob/%s/%s%s" % (
            repo, commit, path, ("#L%d" % line) if line else ""),
        "verify": [
            "git ls-remote https://github.com/%s | grep %s" % (repo, (commit or "")[:12]),
            "curl -s https://raw.githubusercontent.com/%s/%s/%s | git hash-object --stdin"
            % (repo, commit, path),
            "expect %s" % blob,
        ],
    }


def digest(receipts):
    """One hash over every receipt, so a whole run can be compared in a line.

    Receipts are sorted before hashing so two runs that found the same things
    in a different order produce the same digest. A run that differs here
    found something different, which is the only thing worth being told.
    """
    rows = sorted(
        "%s|%s|%s|%s|%s" % (r.get("repo"), r.get("commit"), r.get("path"),
                            r.get("blob"), r.get("scheme"))
        for r in receipts)
    h = hashlib.sha256()
    for row in rows:
        h.update(row.encode("utf-8"))
        h.update(b"\n")
    return h.hexdigest()


def collect(doc):
    """Every receipt in a finished run, and the digest over all of them."""
    out = []
    for rec in doc.get("by", []):
        for ev in rec.get("evidence", []):
            # the commit of the repository the file is in, falling back to the
            # chain's only where the evidence came from the node itself
            commit = ev.get("commit") or rec.get("running_commit")
            for c in (ev.get("confirmed") or []):
                out.append(make(
                    repo=ev.get("repo") or rec.get("repo"),
                    commit=commit, path=ev.get("path"),
                    scheme=c.get("scheme"), ground=c.get("ground"),
                    line=c.get("line"), blob=ev.get("blob")))
    return out, digest(out)


def recompute(rec, model_fn):
    """Rebuild a chain's position from its receipts alone.

    This is what makes the score a fact rather than an assertion. A reader
    holding the receipts and the published function reaches the same number
    without running the scanner, and a number that cannot be reached this way
    is a number this index should not be publishing.
    """
    return model_fn(rec)
