import collections, sys, time
import quantum_chains as CH
import quantum_repo as R


def probe(cid):
    c = CH.CHAINS[cid]
    out = {"chain": cid, "sym": c["sym"], "node": c["node"], "repo": c["repo"],
           "tag": None, "tree": 0, "checked_out": 0, "source": 0,
           "exts": {}, "ok": False, "why": None}
    try:
        t = R.newest_tag(c["repo"])
        if not t:
            out["why"] = "no version tag published"
            return out
        out["tag"] = t[0]
        d, head, paths = R.tree(c["repo"], t[1])
        out["tree"] = len(paths)
        root = R.checkout(c["repo"], t[1], head, tree_size=len(paths))
        if not root:
            out["why"] = "checkout produced nothing"
            return out
        import os
        n = 0
        for base, dirs, files in os.walk(root):
            if ".git" in dirs:
                dirs.remove(".git")
            n += len(files)
        out["checked_out"] = n
        files = R.walk(root)
        out["source"] = len(files)
        ex = collections.Counter()
        for rel, full in files:
            ex["." + rel.rsplit(".", 1)[-1]] += 1
        out["exts"] = dict(ex.most_common(6))
        if out["source"] == 0:
            out["why"] = ("%d files on disk but none in a language this reader "
                          "opens" % n) if n else "nothing landed on disk"
        else:
            out["ok"] = True
    except Exception as e:
        out["why"] = str(e)[:110]
    return out


def main(argv):
    want = [a for a in argv if a in CH.CHAINS] or CH.ordered()
    rows, bad = [], []
    for cid in want:
        r = probe(cid)
        rows.append(r)
        flag = "ok " if r["ok"] else "BAD"
        print("%s %-11s %-8s tree %6d  disk %6d  source %6d  %s"
              % (flag, cid, r["node"], r["tree"], r["checked_out"], r["source"],
                 (r["why"] or ", ".join(list(r["exts"])[:4]))[:54]))
        if not r["ok"]:
            bad.append(r)
    print("")
    print("%d of %d repositories readable, %d need work"
          % (len(rows) - len(bad), len(rows), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
