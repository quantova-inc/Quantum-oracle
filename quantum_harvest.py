# -*- coding: utf-8 -*-
"""Writes the pinned stack listing from an organisation listing already read.

The index reads repositories over plain git, which needs no account and has no
quota, except for one question git cannot answer, which is what a project
publishes. That listing is pinned in quantum_pinned_data so the index never
needs a credential to get it. This writes that file.

Only the repositories that can ever be read are kept. A fork belongs to the
project it was taken from, a website or a tutorial is not part of a stack, and
a repository that serves no layer is never opened, so none of the three can
change a reading and leaving them out changes no result. What is left is small
enough that a person can check it against the organisation by eye, which is
the point of pinning it rather than asking for it.

Run it after a pass that listed the organisations. It merges, so an older pin
survives where a newer listing is missing.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import io
import json
import os
import sys
import time

import quantum_stack as S
import quantum_chains as CH
import quantum_pinned as PINNED

CACHE = os.environ.get("QS_CACHE",
                       os.path.join(os.path.expanduser("~"),
                                    ".glerx-quantum-orgs.json"))
OUT = os.environ.get("QP_OUT", "quantum_pinned_data.py")

HEAD = '''# -*- coding: utf-8 -*-
"""What each project publishes, recorded so the index never has to ask.

Written by quantum_harvest from organisation listings. Every entry names the
day it was taken. A repository that is a fork, that serves no layer of a stack,
or that is a website or a tutorial is left out, because the index never opens
one and so it cannot change a reading.

Check any line of it against the organisation named in it. That is why it is
here in the open rather than behind an account.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.

ORGS = {
'''


def readable(full, desc, fork, nodes):
    """Whether this repository could ever be opened by the index."""
    if full.lower() in nodes:
        return True
    if fork:
        return False
    if not S.is_stack(full, desc):
        return False
    return bool(S.role_of(full))


def main():
    try:
        with io.open(CACHE, encoding="utf-8") as fh:
            cache = json.load(fh)
    except Exception as e:
        print("no organisation listing to harvest, %s" % e)
        return 1

    nodes = {(c.get("repo") or "").lower()
             for c in CH.CHAINS.values() if c.get("repo")}
    today = time.strftime("%Y-%m-%d")

    orgs = dict(PINNED.ORGS)
    added = kept = 0
    for org, v in sorted(cache.items()):
        rows = v.get("repos") or []
        if not rows:
            continue
        picked = [[full, (desc or "").strip()[:120], bool(fork)]
                  for full, desc, fork in rows
                  if readable(full, desc, fork, nodes)]
        if not picked:
            continue
        picked.sort(key=lambda r: r[0])
        was = orgs.get(org.lower(), {}).get("repos")
        if was and [r[0] for r in was] == [r[0] for r in picked]:
            kept += 1
            continue
        orgs[org.lower()] = {"taken": today, "repos": picked}
        added += 1

    body = [HEAD]
    for org in sorted(orgs):
        e = orgs[org]
        body.append('    %r: {\n        "taken": %r,\n        "repos": [\n'
                    % (org, e["taken"]))
        for full, desc, fork in e["repos"]:
            body.append("            [%r, %r, %r],\n" % (full, desc, fork))
        body.append("        ]},\n")
    body.append("}\n")

    with io.open(OUT, "w", encoding="utf-8") as fh:
        fh.write("".join(body))

    total = sum(len(e["repos"]) for e in orgs.values())
    print("pinned %d organisations, %d repositories, %d refreshed, %d unchanged"
          % (len(orgs), total, added, kept))
    missing = sorted({S.org_of(r) for r in nodes} - set(orgs))
    if missing:
        print("no listing yet for %d, %s"
              % (len(missing), ", ".join(missing[:12])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
