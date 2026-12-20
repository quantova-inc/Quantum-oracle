import json, subprocess, sys, time, urllib.request

UA = {"User-Agent": "GLERX-quantum-oracle/1.0",
      "Accept": "application/vnd.github+json"}


def _api(repo, token=None):
    url = "https://api.github.com/repos/" + repo
    h = dict(UA)
    if token:
        h["Authorization"] = "Bearer " + token
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=25) as f:
        return json.load(f)


def _cli(repo):
    """The signed in command line tool, used where the open interface limits."""
    r = subprocess.run(["gh", "api", "repos/" + repo], capture_output=True,
                       text=True, timeout=60)
    if r.returncode != 0:
        raise RuntimeError((r.stderr or "").strip()[:120])
    return json.loads(r.stdout)


def look(repo, token=None):
    for how in (lambda: _api(repo, token), lambda: _cli(repo)):
        try:
            d = how()
        except Exception:
            continue
        return {"ok": True, "canonical": d.get("full_name"),
                "archived": bool(d.get("archived")),
                "pushed": (d.get("pushed_at") or "")[:10],
                "stars": d.get("stargazers_count")}
    return {"ok": False}


def check(entries, token=None, pause=0.05):
    """entries is a mapping of name to a record carrying a repo field."""
    out = []
    for name, rec in sorted(entries.items()):
        repo = rec.get("repo")
        if not repo:
            out.append({"name": name, "repo": None, "state": "no repository",
                        "note": rec.get("source_note") or
                                "carried without a repository"})
            continue
        r = look(repo, token)
        if not r["ok"]:
            out.append({"name": name, "repo": repo, "state": "unreachable",
                        "note": "could not be resolved on this pass"})
        elif (r["canonical"] or "").lower() != repo.lower():
            out.append({"name": name, "repo": repo, "state": "renamed",
                        "note": "now " + r["canonical"],
                        "canonical": r["canonical"]})
        elif r["archived"]:
            out.append({"name": name, "repo": repo, "state": "archived",
                        "note": "last push " + r["pushed"]})
        else:
            out.append({"name": name, "repo": repo, "state": "ok",
                        "note": "last push " + r["pushed"]})
        time.sleep(pause)
    return out


def main(argv):
    import quantum_bridges as B
    import quantum_sdk as S
    bad = 0
    for label, reg in (("crossings", B.BRIDGES), ("signing kits", S.SDKS)):
        print("")
        print("%s" % label)
        for row in check(reg):
            if row["state"] not in ("ok", "no repository"):
                bad += 1
            flag = "    " if row["state"] in ("ok", "no repository") else "    !"
            print("%s%-16s %-46s %-12s %s"
                  % (flag, row["name"], row["repo"] or "none", row["state"],
                     row["note"]))
    print("")
    print("%d entries need attention" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
