

import re


def _ev(rec):
    return rec.get("evidence") or []


GATES = []


def gate(name, why):
    def wrap(fn):
        GATES.append({"name": name, "why": why, "fn": fn})
        return fn
    return wrap


@gate("stack was opened",
      "A chain scored zero for weeks because its repository layout was not one "
      "this reader knew, and that zero was published as a finding about the "
      "chain rather than a failure of the reader.")
def g_opened(rec):
    if rec.get("source_private"):
        return True, "the source is private, which is published as its own state"
    if not rec.get("running_commit"):
        return False, "no commit was resolved, so nothing was read"
    if not _ev(rec) and not rec.get("rejected"):
        return False, ("no file was examined at all, which is a reading failure "
                       "and not a finding")
    return True, "the stack was opened and files were examined"


@gate("cryptography repository reached",
      "The node repository holds a node. Reading only that one reported chains "
      "as having no key handling and no contract verification while both sat "
      "in a repository beside it.")
def g_crypto(rec):
    """The whole stack, or nothing published."""
    if rec.get("source_private"):
        return True, "not applicable to a private source"
    if rec.get("degraded"):
        return False, ("the stack could not be listed on this pass, so this "
                       "is a partial read. %s" % rec["degraded"])
    repos = rec.get("crypto_repos") or []
    read = [r for r in repos if r.get("files") is not None]
    if not read and not _ev(rec):
        return False, "no repository beyond the node was read and nothing was found"
    return True, "%d repositories beyond the node were read" % len(read)


HEX40 = re.compile(r"^[0-9a-f]{40}$")
EMPTY_BLOB = "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"


@gate("evidence carries a receipt",
      "A figure without a hash is an assertion. Every claim has to be "
      "reproducible by a stranger against the public source.")
def g_receipts(rec):
    """A hash has to be a hash, and not the hash of nothing."""
    ev = _ev(rec)
    if not ev:
        return True, "no evidence to carry receipts for"
    missing = [e for e in ev if not e.get("blob") or not e.get("url")]
    if missing:
        return False, ("%d of %d findings carry no hash or address"
                       % (len(missing), len(ev)))
    malformed = [e for e in ev if not HEX40.match(str(e.get("blob", "")).lower())]
    if malformed:
        return False, ("%d findings carry something that is not a git object "
                       "hash, for example %r"
                       % (len(malformed), str(malformed[0].get("blob"))[:24]))
    empty = [e for e in ev if str(e.get("blob", "")).lower() == EMPTY_BLOB]
    if empty:
        return False, ("%d findings hash to git's empty blob, which means the "
                       "file was never read" % len(empty))
    nocommit = [e for e in ev if not e.get("commit")]
    if nocommit:
        return False, ("%d findings name no commit, so their address resolves "
                       "nowhere" % len(nocommit))
    return True, "all %d findings carry a real hash, commit and address" % len(ev)


@gate("score follows the evidence",
      "A position has to be a function of what was found. A figure that moves "
      "without evidence moving is a figure nobody can audit.")
def g_consistent(rec):
    """A position has to follow from something, and a hash counts as something."""
    ev = _ev(rec)
    pq = [e for e in ev if e.get("schemes")]
    built = [e for e in ev if e.get("constructions")]
    behind = len(pq) + len(built)
    score = rec.get("code_score") or 0
    if score > 0 and not behind:
        return False, ("a position above zero with no finding behind it at all")
    if score == 0 and len(pq) > 6:
        return False, ("%d post quantum findings and a position of zero, which "
                       "means the findings did not reach the score" % len(pq))
    return True, ("the position follows from %d scheme findings and %d "
                  "resistant by construction" % (len(pq), len(built)))


@gate("tier was observed or carried honestly",
      "A chain dropped four fifths of its position because a load balancer "
      "restarted. A carried reading is fine. A silent one presented as fresh "
      "is not.")
def g_tier(rec):
    """Recomputed from the evidence, not read from the record's own claim."""
    if rec.get("tier") in (None, ""):
        return False, "no tier was decided"
    hours = rec.get("stale_hours")
    if hours is not None:
        if not isinstance(hours, (int, float)) or hours < 0:
            return False, ("the carried reading has an impossible age, %r"
                           % (hours,))
        if hours > 168:
            return False, ("the reading is %.0f hours old, past the week this "
                           "index will carry one" % hours)
        if not rec.get("stale"):
            return False, ("the reading carries an age of %.1f hours but is "
                           "not marked carried, so it would print as observed "
                           "this pass" % hours)
    if rec.get("tier") == "none":
        return False, ("no network answered and none could be carried, so this "
                       "chain is unplaced rather than low")
    if rec.get("stale") and not rec.get("stale_hours"):
        return False, "a carried reading with no age on it"
    return True, ("tier %s%s" % (rec["tier"],
                  ", carried %.1f hours" % rec["stale_hours"]
                  if rec.get("stale") else ", observed this pass"))


@gate("no post quantum claim on a chain with none",
      "Bitcoin and the chains like it ship no post quantum signature scheme. "
      "If this index ever reports one, the index is broken and must say so "
      "rather than publish it.")
def g_negative(rec):
    KNOWN_CLASSICAL = {"bitcoin", "litecoin", "dogecoin", "bch", "monero", "zcash"}
    if rec.get("chain") not in KNOWN_CLASSICAL:
        return True, "not a negative control"
    live = [e for e in _ev(rec)
            if e.get("schemes") and e.get("ground") in ("path", "dependency")]
    if live:
        return False, ("a post quantum scheme is being reported in %s, which "
                       "contradicts a known fact and means this reader is "
                       "wrong" % rec.get("name"))
    return True, "negative control holds"


def check(rec):
    """Every gate, run against one chain."""
    results, passed = [], True
    for g in GATES:
        try:
            ok, detail = g["fn"](rec)
        except Exception as e:
            ok, detail = False, "the gate itself failed, %s" % str(e)[:70]
        results.append({"gate": g["name"], "passed": bool(ok),
                        "detail": detail, "why": g["why"]})
        if not ok:
            passed = False
    return passed, results


@gate("agrees with the independent reader",
      "Two readers written separately must agree before a finding is "
      "published. The first run of the second reader disagreed with the first "
      "on five claims and was wrong on all of them, which is the technique "
      "working rather than failing.")
def g_crosscheck(rec):
    """The keystone, and it was failing open."""
    cc = rec.get("crosscheck")
    # every scheme on every finding, which is what the oracle now submits
    pq = [sch for e in _ev(rec) for sch in (e.get("schemes") or [])]
    if not pq:
        return True, "no scheme findings to cross check"
    if not cc:
        return False, ("no cross check ran, and a check that did not run is "
                       "not a check that agreed")
    if cc.get("error"):
        return False, ("the cross check failed, %s" % str(cc["error"])[:70])
    if cc.get("hash_mismatches"):
        return False, ("%d findings carry a hash that does not match the "
                       "public source" % cc["hash_mismatches"])
    checked = cc.get("checked") or 0
    if checked < len(pq):
        return False, ("only %d of %d published findings were cross checked, "
                       "so the rest were never seen by the second reader"
                       % (checked, len(pq)))
    unreachable = cc.get("unreachable") or 0
    if unreachable:
        return False, ("%d findings could not be fetched by the second reader, "
                       "so their receipts do not resolve" % unreachable)
    disagree = cc.get("disagree") or 0
    if disagree:
        return False, ("the two readers differ on %d of %d findings"
                       % (disagree, checked))
    return True, ("both readers agree on all %d findings, no hash mismatch"
                  % checked)


@gate("the signing kit was read",
      "An unknown kit was treated as an unrestricted one, so a chain nobody "
      "had checked outscored every chain that was. Being unexamined must "
      "never beat being examined.")
def g_sdk(rec):
    if rec.get("sdk_unknown"):
        return False, ("no signing kit has been read for this network, so "
                       "what its users actually sign with is unknown")
    if rec.get("sdk_ceiling") is None:
        return False, "the signing kit ceiling could not be computed"
    return True, (rec.get("sdk_note") or "the signing kit was read")


def apply(rows):
    """Withhold every figure that cannot pass, and say which gate stopped it."""
    held = 0
    for rec in rows:
        ok, results = check(rec)
        rec["gates"] = results
        rec["published"] = ok
        if not ok:
            failed = [r["gate"] for r in results if not r["passed"]]
            rec["withheld_because"] = failed
            rec["position_withheld"] = rec.get("position")
            rec["code_withheld"] = rec.get("code_score")
            rec["position"] = None
            rec["code_score"] = None
            held += 1
    return rows, held
