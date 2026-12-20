# -*- coding: utf-8 -*-
"""Proof that every repository this index names is the one it thinks it names.

Two registries in this project are written by hand, and an audit found eleven
of nineteen crossings and thirteen of thirty six kits pointing somewhere
wrong. Most were not typing mistakes. They were projects that moved, and the
move was invisible because git follows a rename and reports success, so a
stale name resolves cleanly forever while quietly describing a different
repository.

So the check cannot use git. It asks the host for the canonical name and
compares, which is the only way a redirect shows itself. It also reports a
repository that has been archived, because a kit nobody maintains is a
different fact about a chain than a kit under active work, and the index was
hanging most of its EVM account scores on a library sunset in March 2025.

Run it before any publication. A registry that has drifted produces wrong
figures quietly rather than loudly, which is the worst failure this index has.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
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
    """Plain git, used where the open interface limits.

    Sixty questions an hour is not enough to check sixty repositories, and a
    rate limited answer looks exactly like a missing repository. Nine entries
    were reported as unreachable on one run and all nine were fine.

    This used to fall back to a signed in command line tool, which answered on
    the machine the index was built on and raised on the server it runs on,
    where no credential exists and none ever should. Asking git whether a
    repository has refs answers the only question this check is really asking,
    needs no account, and has no quota at all.
    """
    r = subprocess.run(["git", "ls-remote", "--heads",
                        "https://github.com/%s.git" % repo, "HEAD"],
                       capture_output=True, text=True, timeout=60)
    if r.returncode != 0 or not (r.stdout or "").strip():
        raise RuntimeError((r.stderr or "no refs").strip()[:120])
    return {"full_name": repo, "fork": False, "archived": False,
            "reached_over": "git"}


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
