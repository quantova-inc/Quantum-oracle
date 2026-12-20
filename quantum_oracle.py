import io, json, os, sys, time
import quantum_layers as QL
import quantum_repo as R
import quantum_probe as P
import quantum_confirm as CONF
import quantum_live as LIVE
import quantum_tier as TIER
import quantum_accuracy as ACC
import quantum_genesis as GEN
import quantum_chains as CH
import quantum_deps as DEP
import quantum_receipt as RC
import quantum_sovereignty as SOV
import quantum_rpc as RPC
import quantum_stack as STACK
import quantum_scan_once as ONCE
import quantum_memory as MEM
import quantum_gate as GATE
import quantum_sdk as SDK
import quantum_hash as HASH
import quantum_exposure as EXP
import quantum_bridges as BR
import quantum_params as PAR
import quantum_verify as VER
import quantum_network as NET

OUT = os.environ.get("QO_OUT", "quantum.json")

CLASSICAL_TERMS = ["secp256k1", "secp256r1", "ed25519", "sr25519", "ecdsa",
                   "schnorr", "bls12-381", "bls12_381", "bn254", "bn128",
                   "rsa", "kzg", "groth16", "x25519", "p256"]

TERMS = []
for _k, _v in sorted(QL.PQ_PRIMITIVES.items()):
    for _t in [_k] + list(_v["alias"]):
        if _t not in TERMS:
            TERMS.append(_t)

CONSTRUCTION_TERMS = sorted(QL.CONSTRUCTION_ALIAS)


REPO_LAYER = (
    ("qvm", "contracts"), ("vm", "contracts"), ("evm", "contracts"),
    ("consensus", "consensus"), ("qrc", "consensus"), ("beacon", "consensus"),
    ("crypto", "accounts"), ("primitives", "accounts"), ("sig", "accounts"),
    ("bridge", "bridges"), ("p2p", "transport"), ("net", "transport"),
    ("zk", "proofs"), ("prover", "proofs"), ("snark", "proofs"),
    ("da", "da"), ("blob", "da"),
)


def layer_of(path, repo=None):
    """Which layer of the stack a file belongs to."""
    p = path.lower()
    best = None
    for l in QL.LAYERS:
        for frag in l["paths"]:
            if frag in p:
                if best is None or len(frag) > best[0]:
                    best = (len(frag), l["id"])
                break
    if best:
        return best[1]
    r = (repo or "").lower().rsplit("/", 1)[-1]
    for frag, lid in REPO_LAYER:
        if frag in r:
            return lid
    return None


HASHES_SEEN = {}
EXPOSURE_SEEN = {}
PARAMS_SEEN = {}


def scan_tree(repo, sha, head, tree_size=None, origin=None):
    """Every confirmed piece of evidence in one repository at one commit."""
    root = R.checkout(repo, sha, head, tree_size=tree_size)
    if not root:
        return [], 0, None
    kept, rejected = [], 0
    for rel, full in R.walk(root):
        body = None
        hits = []
        for term in TERMS:
            inpath = term.lower() in rel.lower()
            if not inpath:
                if body is None:
                    body = R.slurp(full) or ""
                if term.lower() not in body.lower():
                    continue
            if body is None:
                body = R.slurp(full) or ""
            why = CONF.confirm(rel, term, body)
            if why:
                hits.append({"scheme": QL.ALIAS_TO_PRIMITIVE.get(term, term),
                             "matched": term, "ground": why["ground"],
                             "weight": why["weight"], "why": why["why"],
                             "line": why.get("line")})
            else:
                rejected += 1
        if body is None:
            body = R.slurp(full) or ""
        for pk, pv in PAR.read(body, rel).items():
            PARAMS_SEEN.setdefault(pk, dict(pv, path=rel, repo=repo,
                                            url=R.permalink(repo, sha, rel)))
        if PAR.hybrid_in(body, rel):
            PARAMS_SEEN.setdefault("_hybrid", {"path": rel, "repo": repo,
                                               "url": R.permalink(repo, sha, rel)})

        # when this chain's keys become visible, read from the code that
        # derives an address and the code that recovers a key from a signature
        if body is None:
            body = R.slurp(full) or ""
        _xs = EXP.read_file(rel, body)
        for k in _xs:
            EXPOSURE_SEEN.setdefault(k, {
                "path": rel, "repo": repo, "commit": sha,
                "url": R.permalink(repo, sha, rel)})

        if body is None:
            body = R.slurp(full) or ""
        for hk, hv in HASH.found(body, rel).items():
            HASHES_SEEN.setdefault(hk, hv)

        # the same file is asked what classical cryptography it still holds
        legacy = []
        for term in CLASSICAL_TERMS:
            if body is None:
                body = R.slurp(full) or ""
            if term.lower() not in rel.lower() and term.lower() not in body.lower():
                continue
            why = CONF.confirm(rel, term, body)
            if why and why["ground"] in ("path", "dependency", "code"):
                nm = term
                if nm not in [l["scheme"] for l in legacy]:
                    legacy.append({"scheme": nm, "ground": why["ground"],
                                   "line": why.get("line")})
        # resistant by construction, where nothing in the file contradicts it
        built = []
        if not hits:
            for term in CONSTRUCTION_TERMS:
                canon = QL.CONSTRUCTION_ALIAS[term]
                spec = QL.PQ_CONSTRUCTIONS[canon]
                if body is None:
                    body = R.slurp(full) or ""
                if term.lower() not in rel.lower() and term.lower() not in body.lower():
                    continue
                why = CONF.confirm(rel, term, body)
                if not why or why["ground"] == "comment":
                    continue
                low = body.lower()
                if any(c in low for c in spec["contradicted_by"]):
                    continue
                if canon not in [b["scheme"] for b in built]:
                    built.append({"scheme": canon, "matched": term,
                                  "ground": why["ground"],
                                  "weight": min(why["weight"], 0.75),
                                  "why": "resistant by construction, %s" % spec["what"],
                                  "line": why.get("line")})
        if built:
            # a construction counts only on the layers it actually protects
            lid = layer_of(rel, repo)
            allowed = set()
            for b in built:
                allowed |= set(QL.CONSTRUCTION_LAYERS.get(b["scheme"], []))
            if lid and lid not in allowed:
                built = []
            elif not lid and allowed:
                lid = sorted(allowed)[0]
        if built:
            for _b in built:
                _b["weight"] = CONF.CTX.weight_for(rel, _b["weight"])
            top2 = max(built, key=lambda b: b["weight"])
            kept.append({
                "path": rel, "layer": lid,
                "schemes": [],
                "constructions": sorted(set(b["scheme"] for b in built)),
                "confirmed": built, "ground": top2["ground"],
                "strength": top2["weight"], "construction": True,
                "in_running_build": True,
                "classical": [l["scheme"] for l in legacy],
                "repo": repo, "commit": sha, "origin": origin or "node",
                "serves": sorted(allowed) if allowed else ([lid] if lid else []),
                "blob": RC.blob_hash(body or ""),
                "url": R.permalink(repo, sha, rel, top2.get("line")),
            })
            continue
        if legacy and not hits:
            kept.append({
                "path": rel, "layer": layer_of(rel, repo),
                "schemes": [], "confirmed": [], "ground": "classical",
                "strength": 0.0, "in_running_build": True,
                "classical": [l["scheme"] for l in legacy],
                "repo": repo, "commit": sha, "origin": origin or "node",
                "blob": RC.blob_hash(body or ""),
                "url": R.permalink(repo, sha, rel, legacy[0].get("line")),
            })
            continue
        if not hits:
            continue
        order = {"path": 3, "dependency": 3, "code": 2, "comment": 1}
        top = max(hits, key=lambda h: order.get(h["ground"], 0))
        for _h in hits:
            _h["weight"] = CONF.CTX.weight_for(rel, _h["weight"])
        top["weight"] = CONF.CTX.weight_for(rel, top["weight"])
        kept.append({
            "path": rel, "layer": layer_of(rel, repo),
            "schemes": sorted(set(h["scheme"] for h in hits)),
            "confirmed": hits, "ground": top["ground"],
            "strength": top["weight"],
            "in_running_build": True,
            "classical": [l["scheme"] for l in legacy],
            "repo": repo, "commit": sha, "origin": origin or "node",
            "blob": RC.blob_hash(body or ""),
            "url": R.permalink(repo, sha, rel, top.get("line")),
        })
    return kept, rejected, root


def read_stack(repo, sha, head, tree_size=None):
    """The node, its pinned dependencies, and the rest of the stack the chain publishes."""
    kept, rejected, extra = read_source(repo, sha, head, tree_size)
    seen = {repo.lower()}
    for d in extra:
        seen.add((d.get("repo") or "").lower())
    degraded = None
    try:
        rows = STACK.org_repos(STACK.org_of(repo))
    except LookupError as e:
        rows, degraded = [], str(e)[:140]
    except Exception as e:
        rows, degraded = [], "the organisation listing failed, %s" % str(e)[:90]
    if degraded:
        extra.append({"repo": None, "files": None, "degraded": degraded})
    if not rows:
        return kept, rejected, extra
    for item in STACK.assemble(repo, rows):
        rp = item["repo"]
        if rp.lower() in seen:
            continue
        seen.add(rp.lower())
        try:
            t = R.newest_tag(rp)
            if not t:
                continue
            d2, head2, paths2 = R.tree(rp, t[1])
            priv, _ = ACC.is_private(paths2)
            if priv:
                continue
            k2, r2, _root = scan_tree(rp, t[1], head2, len(paths2),
                                      origin="stack")
            for e in k2:
                if e.get("construction"):
                    continue
                own = layer_of(e["path"])
                if own:
                    e["layer"] = own
                    e["serves"] = [own]
                else:
                    e["layer"] = item["layers"][0] if item["layers"] else None
                    e["serves"] = list(item["layers"])
            kept += k2
            rejected += r2
            extra.append({"repo": rp, "commit": t[1], "pinned": False,
                          "files": len(k2), "serves": item["layers"],
                          "why": item["why"]})
        except Exception:
            continue
    return kept, rejected, extra


def read_source(repo, sha, head, tree_size=None):
    """The node, and the repositories it keeps its cryptography in."""
    kept, rejected, root = scan_tree(repo, sha, head, tree_size, origin="node")
    node_root = root
    extra = []
    if root:
        try:
            deps, outside = DEP.walk_deps(repo, root, R)
        except Exception:
            deps, outside = [], {}
        for dep_repo, rev in deps:
            try:
                dsha = rev
                if not dsha:
                    t = R.newest_tag(dep_repo)
                    dsha = t[1] if t else None
                if not dsha:
                    continue
                d2, head2, paths2 = R.tree(dep_repo, dsha)
                k2, r2, _ = scan_tree(dep_repo, dsha, head2, len(paths2),
                                      origin="dependency")
                kept += k2
                rejected += r2
                extra.append({"repo": dep_repo, "commit": dsha,
                              "pinned": bool(rev), "files": len(k2)})
            except Exception:
                extra.append({"repo": dep_repo, "commit": rev,
                              "pinned": bool(rev), "files": None,
                              "error": "could not be read"})
    # the findings are written down, so the source goes
    if not R.KEEP_SOURCE and node_root:
        freed = ONCE.discard(node_root)
        if freed:
            extra.append({"repo": repo, "freed_bytes": freed,
                          "note": "working copy removed once its findings "
                                  "were recorded"})
    return kept, rejected, extra


_MEM = MEM.load()


def scan(cid, verbose=True):
    """One network, read on both halves, placed by stage and scored."""
    global HASHES_SEEN, EXPOSURE_SEEN, PARAMS_SEEN
    HASHES_SEEN = {}
    EXPOSURE_SEEN = {}
    PARAMS_SEEN = {}
    base = dict(CH.CHAINS.get(cid) or {})
    cfg = dict(base)
    cfg.update(NET.ENDPOINTS.get(cid) or {})
    if not cfg.get("repo"):
        cfg.update(LIVE.CHAINS.get(cid) or {})
    g = (base.get("genesis"),) if base.get("genesis") else GEN.GENESIS.get(cid)
    rec = {
        "chain": cid,
        "name": cfg.get("name", cid), "sym": cfg.get("sym", ""),
        "layer": cfg.get("layer", 1), "repo": cfg.get("repo", ""),
        "repo_url": "https://github.com/" + cfg.get("repo", ""),
        "genesis": g[0] if g else None,
        "age_days": None,
        "node_lang": base.get("node"), "contract_lang": base.get("contract"),
        "settles": base.get("settles"),
        "read_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "tier": "none", "chain_id": None, "height": None, "advancing": None,
        "running_commit": None, "commit_url": None, "resolved_by": None,
        "version": None, "operators": None, "agree": None, "split": False,
        "spread": None, "discarded": None, "build_pinned": False,
        "evidence": [], "rejected": 0, "primitives": [], "layers": {},
        "crypto_repos": [], "source_private": False, "stale": False,
        "sdk_ceiling": 1.0, "sdk_note": None, "sdk_unknown": False,
        "bridges": [], "bridge_weakest": None, "single_operator": None,
        "parameters": None, "hybrid": False, "degraded": None,
        "note": None,
    }

    # half one, what is running
    if cid in NET.ENDPOINTS:
        n, moving = NET.advancing(cid)
        rec.update({"tier": n["tier"], "chain_id": n["chain_id"],
                    "height": n["height"], "advancing": moving,
                    "version": n["version"], "build_pinned": n["build_pinned"],
                    "note": n["why"]})
        sha = n.get("commit")
    else:
        def pick(ans):
            raw = LIVE._pick(None, ans)
            v, c = LIVE._split(raw)
            if isinstance(ans, dict) and isinstance(ans.get("git_hash"), str):
                c = ans["git_hash"].lower()
            return v, c, raw
        pr = P.ask_all(cid, pick)
        if not pr.get("answered"):
            got = RPC.answers(cid)
            if got.get("ok"):
                v, c, raw = pick(got["answer"])
                pr = {"asked": 1, "answered": 1, "agree": 1, "split": False,
                      "version": v, "commit": c, "spread": None,
                      "single_operator": got.get("endpoint"),
                      "readings": [{"operator": got.get("endpoint"), "ok": True,
                                    "version": v, "commit": c,
                                    "raw": (raw or "")[:200]}]}
                rec["single_operator"] = got.get("endpoint")
        tags = []
        try:
            tags = [t for t in R.refs(cfg.get("repo", "")) if not t.endswith("^{}")]
        except Exception:
            pass
        pr = P.winnow(pr, tags)
        rec.update({"version": pr.get("version"), "operators": pr.get("answered"),
                    "agree": pr.get("agree"), "split": pr.get("split"),
                    "spread": pr.get("spread"), "discarded": pr.get("discarded")})
        rec["tier"] = "mainnet" if (pr.get("answered") or 0) > 0 else "none"
        rec["operators"] = pr.get("answered")
        rec["named_build"] = bool(pr.get("version") or pr.get("commit"))
        sha = pr.get("commit")
        rec["build_pinned"] = bool(sha)

    # a brief outage is not a change in the network
    rec, carried = MEM.carry(_MEM, cid, rec)

    # half two, the source at that commit
    repo = cfg.get("repo", "")
    head = None
    if repo:
        try:
            resolved, how = R.resolve(repo, version=rec["version"], commit=sha)
            if not resolved:
                newest = R.newest_tag(repo)
                if newest:
                    resolved, how = newest[1], (
                        "newest published tag %s, the network does not say "
                        "which build it runs" % newest[0])
                    rec["build_pinned"] = False
            if resolved:
                rec["running_commit"] = resolved
                rec["resolved_by"] = how
                rec["commit_url"] = R.permalink(repo, resolved)
                d, head, paths = R.tree(repo, resolved)
                priv, note = ACC.is_private(paths)
                if priv:
                    rec["source_private"] = True
                    rec["note"] = ("the source is not public. The repository "
                                   "holds %s where its code should be, so no "
                                   "one outside this project can verify what "
                                   "its network runs." % (note or "a notice"))
                ev, rej, extra = read_stack(repo, resolved, head, len(paths))
                rec["evidence"] = ev
                rec["rejected"] = rej
                rec["crypto_repos"] = extra
                rec["degraded"] = next((d.get("degraded") for d in extra
                                        if d.get("degraded")), None)
                rec["primitives"] = sorted(set(
                    s for e in ev for s in e["schemes"]))
        except Exception as e:
            rec["note"] = (rec["note"] or "") + " source could not be read, %s" % str(e)[:90]

    # the rung each layer reached
    byl = {}
    for e in rec["evidence"]:
        for lid in (e.get("serves") or ([e["layer"]] if e.get("layer") else [])):
            if lid:
                byl.setdefault(lid, []).append(e)
    stages = {}
    for lid, evs in byl.items():
        best = max(e["strength"] for e in evs)
        residue = sorted(set(c for e in evs for c in (e.get("classical") or [])))
        # a scheme named only in a comment is a plan, not an implementation
        stage = 5 if best >= 1.0 else 4 if best >= 0.8 else 2
        if not rec["build_pinned"]:
            stage = min(stage, 3)
        ladder = QL.stage_from_evidence(
            [{"kind": "release" if e.get("in_running_build") else "merged"}
             for e in evs if e.get("schemes")])
        pq_files = sum(1 for e in evs if e.get("schemes"))
        stage = min(stage, ladder) if pq_files else stage
        stages[lid] = {"stage": stage if pq_files else 0,
                       "ladder_rung": ladder,
                       "files": pq_files, "live_files": pq_files,
                       "strength": round(best, 2),
                       "classical": residue,
                       "classical_files": sum(1 for e in evs if e.get("classical"))}
    for l in QL.LAYERS:
        stages.setdefault(l["id"], {"stage": 0, "files": 0, "live_files": 0,
                                    "strength": 0, "classical": [],
                                    "classical_files": 0})
    try:
        kits = json.load(io.open("quantum_sdks.json", encoding="utf-8"))["kits"]
    except Exception:
        kits = []
    if kits:
        ceiling, why = SDK.ceiling_for(cid, kits)
        rec["sdk_ceiling"] = ceiling
        rec["sdk_note"] = why
        if ceiling is None:
            for lid in ("accounts", "recovery"):
                st = stages.get(lid)
                if st and st.get("stage", 0) > 3:
                    st["stage"] = 3
                    st["capped_by_unknown_sdk"] = True
            # unknown is not the same as unrestricted. The account layers are
            # marked so a reader sees the gap rather than a figure built on it.
            rec["sdk_unknown"] = True
            for lid in ("accounts", "recovery"):
                if lid in stages:
                    stages[lid] = dict(stages[lid], sdk_unknown=True)
        elif ceiling < 1.0:
            for lid in ("accounts", "recovery"):
                st = stages.get(lid)
                if not st:
                    continue
                before = st.get("stage", 0)
                import math as _m
                st["stage"] = int(_m.floor(before * ceiling))
                st["capped_by_sdk"] = True
                st["stage_before_sdk"] = before
    # the hash layer is decided by length, not by how many files mention one
    hsum = HASH.weakest(HASHES_SEEN)
    hstage, hwhy = HASH.stage_for(hsum)
    rec["hash_reading"] = hsum
    rec["hash_why"] = hwhy
    if "hash" in stages:
        stages["hash"] = dict(stages["hash"], stage=hstage,
                              measured=True, why=hwhy,
                              bits=(hsum or {}).get("bits"),
                              after_grover=(hsum or {}).get("after_grover"),
                              named=(hsum or {}).get("named"))

    # Key exposure is decided by when the key becomes visible, not by whether
    # a post quantum scheme appears somewhere nearby.
    acct_pq = bool([e for e in rec["evidence"]
                    if e.get("schemes") and not e.get("construction")
                    and "accounts" in (e.get("serves") or [e.get("layer")])])
    xv = EXP.verdict(dict((k, True) for k in EXPOSURE_SEEN), pq_accounts=acct_pq)
    xv["cited"] = [dict(EXPOSURE_SEEN[k], signal=k) for k in EXPOSURE_SEEN]
    rec["exposure"] = xv
    if "exposure" in stages:
        stages["exposure"] = dict(stages["exposure"], stage=xv["stage"],
                                  measured=True, state=xv["state"],
                                  window=xv["window"], why=xv["why"])

    # the parameter sets actually chosen, and whether any of it is hybrid
    hyb = "_hybrid" in PARAMS_SEEN
    sets = dict((k, v) for k, v in PARAMS_SEEN.items() if k != "_hybrid")
    psum = PAR.summarise(sets, hyb)
    if psum:
        psum["cited"] = [{"set": k, "path": v.get("path"), "url": v.get("url")}
                         for k, v in sorted(sets.items())][:10]
    rec["parameters"] = psum
    rec["hybrid"] = hyb
    if hyb:
        rec["hybrid_cited"] = PARAMS_SEEN["_hybrid"].get("url")
    # a chain signing at category 1 carries less margin than one at category 5,
    # and the index says so rather than treating both as simply post quantum
    if psum and psum["lowest_category"] <= 2:
        for lid in ("accounts", "exposure"):
            if lid in stages and stages[lid].get("stage", 0) >= 4:
                stages[lid] = dict(stages[lid],
                                   category_note=psum["why"],
                                   lowest_category=psum["lowest_category"])

    cross = BR.for_chain(cid)
    rec["bridges"] = cross
    if cross:
        worst = cross[-1]
        rec["bridge_weakest"] = worst
        order = {"strong": 6, "mixed": 3, "unknown": 0, "weak": 0}
        bstage = order.get(worst["strength"], 0)
        if "bridges" in stages:
            stages["bridges"] = dict(stages["bridges"], stage=bstage,
                                     measured=True,
                                     crossings=len(cross),
                                     weakest=worst["name"],
                                     why=worst["why"],
                                     scheme=worst["scheme"],
                                     url=worst["url"])

    for lid, st in stages.items():
        strong, weak = [], []
        for e in rec["evidence"]:
            serves = e.get("serves") or ([e.get("layer")] if e.get("layer") else [])
            if lid not in serves:
                continue
            cite = {"path": e.get("path"), "repo": e.get("repo"),
                    "url": e.get("url"), "blob": e.get("blob"),
                    "ground": e.get("ground")}
            if e.get("schemes"):
                strong.append(dict(cite, schemes=e["schemes"],
                                   by_construction=bool(e.get("construction"))))
            for c in (e.get("classical") or []):
                weak.append(dict(cite, scheme=c,
                                 breaks=QL.CLASSICAL_PRIMITIVES.get(c, "")))
        st["strong"] = strong[:24]
        st["weak"] = weak[:24]
        st["strong_count"] = len(strong)
        st["weak_count"] = len(weak)

    rec["layers"] = stages
    raw, outof = QL.score(stages)
    rec["code_score"] = raw
    rec["position"] = TIER.capped(raw, rec["tier"])
    hi, lo = QL.headline_stage(stages)
    rec["stage"], rec["stage_name"] = hi, QL.STAGE_NAME[hi]
    rec["weakest"], rec["weakest_name"] = lo, QL.STAGE_NAME[lo]

    if not carried and rec.get("tier") not in (None, "", "none"):
        MEM.remember(_MEM, cid, rec)

    if verbose:
        print("%-10s %-6s %-8s code %6.2f  placed %6.2f  kept %3d  out %3d  %s"
              % (cid, rec["sym"], rec["tier"], raw, rec["position"],
                 len(rec["evidence"]), rec["rejected"],
                 (rec["running_commit"] or "no commit")[:12]))
    return rec


def sovereignty_pass(rows):
    """Place every chain as its own stack or somebody else's, once per run."""
    ups, kits = {}, []
    for up in SOV.UPSTREAMS:
        try:
            ups[up] = R.refs(up)
        except Exception:
            pass
    try:
        kits = json.load(io.open("quantum_sdks.json", encoding="utf-8"))["kits"]
    except Exception:
        kits = []
    for r in rows:
        ch = CH.CHAINS.get(r["chain"]) or {}
        try:
            refs = R.refs(ch.get("repo", ""))
        except Exception:
            refs = {}
        try:
            r["sovereignty"] = SOV.assess(r["chain"], ch, refs, ups, kits)
        except Exception as e:
            r["sovereignty"] = {"tier": "unknown", "owns": 0,
                                "why": str(e)[:80], "axes": {}}
    return rows


def main(argv):
    names = CH.ordered()
    want = [a for a in argv if a in names] or names
    rows = []
    t0 = time.time()
    for cid in want:
        try:
            rows.append(scan(cid))
        except Exception as e:
            print("%-10s failed, %s" % (cid, str(e)[:110]))
    import datetime
    today = datetime.date.today()
    for r in rows:
        if r.get("genesis"):
            try:
                r["age_days"] = (today - datetime.date.fromisoformat(r["genesis"])).days
            except Exception:
                pass
    for rec in rows:
        try:
            n, why = ACC.score(rec)
            rec["coverage"] = n
            rec["coverage_band"] = ACC.band(n)
            rec["coverage_why"] = why
        except Exception as e:
            rec["coverage"] = None
            rec["coverage_why"] = ["coverage could not be computed, %s" % str(e)[:60]]

    rows = sovereignty_pass(rows)

    # nothing is published that cannot pass every gate
    for rec in rows:
        try:
            # Four hundred and twenty three findings carry more than one
            # scheme, and only the first ever reached the second reader.
            rs = [RC.make(repo=e.get("repo") or rec.get("repo"),
                          commit=e.get("commit") or rec.get("running_commit"),
                          path=e.get("path"), scheme=sch,
                          ground=e.get("ground"), blob=e.get("blob"))
                  for e in (rec.get("evidence") or [])
                  for sch in (e.get("schemes") or [])]
            if rs:
                res = VER.run(rs, workers=8)
                rec["crosscheck"] = VER.report(res)
                rec["crosscheck"]["submitted"] = len(rs)
        except Exception as e:
            rec["crosscheck"] = {"error": str(e)[:90]}
    rows, held = GATE.apply(rows)
    print("")
    print("publication gate: %d of %d chains cleared, %d withheld"
          % (len(rows) - held, len(rows), held))
    rows = TIER.order(rows)
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    doc = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "took_seconds": round(time.time() - t0, 1),
           "model": {"layers": QL.LAYERS, "stages": QL.STAGES,
                     "tiers": TIER.TIERS, "weight_total": QL.TOTAL_WEIGHT,
                     "languages": CH.by_language(),
                     "sovereignty_axes": ["node", "vm", "language", "sdk"]},
           "by": rows}
    MEM.save(_MEM)
    io.open(OUT, "w", encoding="utf-8").write(
        json.dumps(doc, ensure_ascii=False, indent=1))
    print("")
    print("wrote %s, %d networks in %.1fs" % (OUT, len(rows), time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
