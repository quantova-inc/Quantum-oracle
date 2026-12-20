import hashlib, json


def blob_hash(text):
    """Git's object hash for a file's contents."""
    if isinstance(text, str):
        text = text.encode("utf-8")
    h = hashlib.sha1()
    h.update(b"blob %d\0" % len(text))
    h.update(text)
    return h.hexdigest()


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
    """One hash over every receipt, so a whole run can be compared in a line."""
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
    """Rebuild a chain's position from its receipts alone."""
    return model_fn(rec)
