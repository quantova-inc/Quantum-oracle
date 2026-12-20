# -*- coding: utf-8 -*-
"""Reads every signing kit and writes what each one can actually sign with.

The gate refuses to publish a network whose signing kit has not been read,
because an unexamined kit was once treated as an unrestricted one and a chain
nobody had checked outscored every chain that was. That gate was doing its job
and fifty nine of the eighty eight networks were being withheld by it, because
only eighteen of the kits had ever been read and the file holding the readings
was written by hand.

This writes that file. Every kit is read the same way a node is, from its own
code at a released tag, so nothing is taken from a kit's documentation or from
what it is generally believed to do. Web3.js is credited with no post quantum
signing because its code contains none, whatever anyone says about it, and
every chain whose users sign with it carries that ceiling.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import io
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import quantum_sdk as SDK
import quantum_repo as R
import quantum_scan_once as ONCE

OUT = os.environ.get("QK_OUT", "quantum_sdks.json")


def one(sid):
    kit = SDK.read_kit(sid, R)
    kit["verdict"], kit["ceiling"] = SDK.verdict(kit)
    return kit


def main(argv):
    want = [a for a in argv if a in SDK.SDKS] or sorted(SDK.SDKS)
    t0 = time.time()
    kits = []
    # The reads are independent and most of the time is spent waiting on git,
    # so they are done several at a time. The work directory is keyed by
    # repository, so two readers never touch the same checkout.
    with ThreadPoolExecutor(max_workers=6) as ex:
        for kit in ex.map(one, want):
            kits.append(kit)
            print("%-18s %-7s %-34s %s"
                  % (kit["id"], kit["verdict"], (kit.get("version") or "")[:34],
                     (kit.get("why") or "")[:60]))
            # The checkout is thrown away once the finding is recorded. This
            # is a scanner, not a mirror.
            try:
                ONCE.discard(R.local(kit["repo"]))
            except Exception:
                pass

    kits.sort(key=lambda k: k["id"])
    doc = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "took_seconds": round(time.time() - t0, 1),
           "kits": kits}
    part = OUT + ".part"
    with io.open(part, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(part, OUT)

    read = [k for k in kits if k.get("read")]
    print("")
    print("%d of %d kits read in %.1fs, %d green, %d amber, %d red"
          % (len(read), len(kits), time.time() - t0,
             sum(1 for k in read if k["verdict"] == "green"),
             sum(1 for k in read if k["verdict"] == "amber"),
             sum(1 for k in read if k["verdict"] == "red")))
    unread = [k["id"] for k in kits if not k.get("read")]
    if unread:
        print("could not read %d, %s" % (len(unread), ", ".join(unread)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
