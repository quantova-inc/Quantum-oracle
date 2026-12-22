# -*- coding: utf-8 -*-
"""The oracle behind the quantum readiness index.

It joins the two halves every other ranking leaves apart. One half is the
public source, read at the commit a network is running. The other is the
network itself, asked what it is running at this moment. A finding counts only
where both agree, so a scheme merged last week and absent from the build
mainnet runs is recorded as merged and not as protecting anyone.

Nothing here needs an account. Public source is read over plain git, which has
no quota and no credential, so this file can be published and run by anybody
against the same networks and reach the same figures. That is the point. A
ranking nobody can reproduce is a ranking nobody should cite.

Every figure carries the address it came from, down to the hash of the blob
that was read, so a reader who doubts a position can open it and see what the
oracle saw.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import copy, io, json, os, re, sys, time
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
import quantum_firstblock as FB
import quantum_context as CTX
import quantum_head as HEAD

OUT = os.environ.get("QO_OUT", "quantum.json")

# The schemes a quantum machine breaks. These are looked for with the same
# care as the post quantum ones, because a chain that has moved its signatures
# and left ed25519 holding its node handshake has not moved. Finding where
# classical cryptography survives inside a stack that advertises itself as
# protected is the part of this index nobody else publishes.
CLASSICAL_TERMS = ["secp256k1", "secp256r1", "ed25519", "sr25519", "ecdsa",
                   "schnorr", "bls12-381", "bls12_381", "bn254", "bn128",
                   "rsa", "kzg", "groth16", "x25519", "p256"]

TERMS = []
for _k, _v in sorted(QL.PQ_PRIMITIVES.items()):
    for _t in [_k] + list(_v["alias"]):
        if _t not in TERMS:
            TERMS.append(_t)

# A construction is resistant by its shape rather than by its name, so it is
# looked for separately and only counted where nothing in the same file
# contradicts it. A prover naming FRI beside a pairing curve is a mixture and
# the curve decides.
CONSTRUCTION_TERMS = sorted(QL.CONSTRUCTION_ALIAS)


# A repository can name the layer by itself. A dependency called QVM is the
# contract layer whatever its files are called, and one called QRC-CONSENSUS
# is consensus. This is read only where the file's own path says nothing,
# because the file is the better evidence where it speaks.
REPO_LAYER = (
    ("qvm", "contracts"), ("vm", "contracts"), ("evm", "contracts"),
    ("consensus", "consensus"), ("qrc", "consensus"), ("beacon", "consensus"),
    ("crypto", "accounts"), ("primitives", "accounts"), ("sig", "accounts"),
    ("bridge", "bridges"), ("p2p", "transport"), ("net", "transport"),
    ("zk", "proofs"), ("prover", "proofs"), ("snark", "proofs"),
    ("da", "da"), ("blob", "da"),
)


def layer_of(path, repo=None):
    """Which layer of the stack a file belongs to.

    The file's own path decides where it can. Where it cannot, the repository
    the file came from decides, because a chain that keeps its virtual machine
    in a repository called QVM has told us which layer that code serves. A
    file that neither can place is left unplaced and counted, rather than
    pushed onto a layer it may not belong to.
    """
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
    # A file sitting in a cryptography directory with nothing else to place it
    # is a signing primitive, because that is what those directories hold. A
    # quarter of every finding was landing on no layer at all and the sample
    # was Ed25519, secp256k1 and the key classes beside them.
    if re.search(r"(^|/)(crypto|cryptography|crypt|primitives|cipher)[a-z0-9_]*(/|$)", p):
        return "accounts"
    return None


# What a signing kit can do is a ceiling on the account layers, because a
# lattice signature nobody can produce protects nobody. It is a ceiling and not
# an eraser. These rungs are read off the published ladder rather than arrived
# at by arithmetic on a rung number, which is what produced a cap of zero and
# read merged running code as no code at all.
#   4  merged and running, which is what the chain itself did
#   5  available on mainnet to those who choose it, which needs a kit
#   6  every participant covered, which needs it to be the default
def _clearest(cite):
    """How well one file stands for what a layer is doing.

    Lowest first. The project's own code before anybody else's, the
    implementation before the test that exercises it, and code before a
    comment about code.
    """
    path = cite.get("path") or ""
    return (0 if CTX.ours(path) else 1,
            1 if CTX.exercising(path) else 0,
            {"code": 0, "path": 1, "dependency": 2, "comment": 3}.get(
                cite.get("ground"), 4),
            len(path))


SDK_RUNG_NONE = 4
SDK_RUNG_PARTIAL = 5
SDK_RUNG_UNREAD = 4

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
        # which parameter set, because ml-dsa-44 and ml-dsa-87 are two NIST
        # categories apart and an index naming only the scheme says they are
        # the same thing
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

        # every hash the file names, with its length, so the layer is measured
        # rather than counted. A chain hashing its addresses to 160 bits has
        # 80 bits against Grover whatever it signs with.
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
                # Held apart from schemes. Writing a Merkle tree into the same
                # field as a lattice signature made every one of Bitcoin's
                # findings read as post quantum work, which trips the negative
                # control and withholds Bitcoin, Litecoin and Zcash with the
                # message that this reader is wrong. It was right.
                "schemes": [],
                "constructions": sorted(set(b["scheme"] for b in built)),
                "confirmed": built, "ground": top2["ground"],
                "strength": top2["weight"], "construction": True,
                "in_running_build": True,
                "classical": [l["scheme"] for l in legacy],
                "repo": repo, "commit": sha, "origin": origin or "node",
                "serves": sorted(allowed) if allowed else ([lid] if lid else []),
                "blob": RC.blob_hash_of(full, body),
                "empty_ok": RC.real_empty(full, body),
                # whose code this is and whether it runs or only
                # exercises, decided by the rules every reader
                # here shares rather than by the page guessing
                "ours": CTX.ours(rel), "exercising": CTX.exercising(rel),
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
                "blob": RC.blob_hash_of(full, body),
                "empty_ok": RC.real_empty(full, body),
                # whose code this is and whether it runs or only
                # exercises, decided by the rules every reader
                # here shares rather than by the page guessing
                "ours": CTX.ours(rel), "exercising": CTX.exercising(rel),
                "url": R.permalink(repo, sha, rel, legacy[0].get("line")),
            })
            continue
        if not hits:
            continue
        order = {"path": 3, "dependency": 3, "code": 2, "comment": 1}
        top = max(hits, key=lambda h: order.get(h["ground"], 0))
        # A file that exercises the code rather than being the code counts for
        # less. This was written, published as working, and called by nothing,
        # so every test file kept full weight and read as running on mainnet.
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
            # the commit of the repository this file is in, which is not the
            # chain's commit once the stack is being read. Recording the
            # chain's commit against a file in another repository produced
            # addresses that resolve nowhere, and a receipt that cannot be
            # opened is worth nothing at all.
            "repo": repo, "commit": sha, "origin": origin or "node",
            # the hash git itself would give this file, so a reader verifies
            # against the repository rather than against anything this index
            # invented. Without it a receipt cannot be checked and is worth
            # nothing, which is the whole purpose of carrying one.
            "blob": RC.blob_hash_of(full, body),
            "empty_ok": RC.real_empty(full, body),
            # whose code this is and whether it runs or only exercises,
            # decided by the rules every reader here shares rather than
            # by the page guessing at it
            "ours": CTX.ours(rel), "exercising": CTX.exercising(rel),
            "url": R.permalink(repo, sha, rel, top.get("line")),
        })
    return kept, rejected, root


def read_stack(repo, sha, head, tree_size=None):
    """The node, its pinned dependencies, and the rest of the stack the chain
    publishes.

    A node holds a node. The signing kit, the virtual machine, the contract
    compiler and the primitives all live in repositories of their own, and
    reading only the node reported chains with no key handling and no contract
    verification when both were sitting in a repository beside it. Each one is
    read, and where a file's own path cannot place it the repository's role
    does, because a repository called QVM serves the contract layer whatever
    its files are named.
    """
    kept, rejected, extra = read_source(repo, sha, head, tree_size)
    seen = {repo.lower()}
    for d in extra:
        seen.add((d.get("repo") or "").lower())
    degraded = None
    try:
        rows = STACK.org_repos(STACK.org_of(repo))
    except LookupError as e:
        # The stack could not be listed, so what follows is a partial read and
        # has to be marked as one rather than published as a complete reading
        # of a chain that simply has little.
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
                # A primitives library serves every layer built on it. Q-Crypto
                # carries the signing, the key derivation and the hashing, and
                # filing all of it under the first of those left key exposure
                # and hash strength reading classical on a chain that has both.
                # Where the file's own path names a layer that wins, and where
                # it does not the file counts for every layer its repository
                # serves.
                if e.get("construction"):
                    # A construction already knows which layers it protects,
                    # and overwriting that with the repository's role moved a
                    # SHA3 call in a signing kit onto the account layer, which
                    # is the eight layer inflation this index already fixed
                    # once and then reintroduced from a different direction.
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
    """The node, and the repositories it keeps its cryptography in.

    A node repository is rarely where the signing happens, so the manifests in
    it are read for the libraries the chain publishes itself, and each of those
    is scanned at the commit the chain pins it to. Evidence carries which
    repository it came from, because a reader checking a position needs to know
    whether the work is in the node or in a crate beside it.
    """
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
        # The launch day is an announcement. The first block is where the
        # record starts, and the record is the part a quantum machine would be
        # able to reach back through, so both are carried and neither is
        # allowed to stand in for the other.
        "first_block": None, "first_block_at": None, "first_block_why": None,
        "first_block_days": None,
        "head_why": None, "head_asked": None, "height_at_last_pass": None,
        "reported_by_node": None, "client": None,
        "node_lang": base.get("node"), "contract_lang": base.get("contract"),
        "settles": base.get("settles"),
        "read_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "tier": "none", "chain_id": None, "height": None, "advancing": None,
        "running_commit": None, "commit_url": None, "resolved_by": None,
        "version": None, "operators": None, "agree": None, "split": False,
        "spread": None, "discarded": None, "build_pinned": False,
        "pinned_by": None,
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
            # What the node actually said, kept whole. The version is checked
            # against the tags the project published and thrown out where it
            # does not match, which is right, and it was taking the answer with
            # it. Sixty one networks carried no record of what they replied at
            # all, and most of them had replied with something true.
            rec["reported_by_node"] = (raw or "")[:200] or None
            rec["client"] = LIVE.client_of(raw)
            # A commit the network stated outright beats one parsed out of a
            # version string. This read one such field and the Cosmos networks
            # name a different one, so three chains that hand over their exact
            # build had the commit thrown away and a version guessed instead.
            named = LIVE.named_commit(ans)
            if named:
                c = named
            return v, c, raw
        pr = P.ask_all(cid, pick)
        # Where no operator is listed for cross checking, the network is still
        # asked on its own public address. Sixty one of these were written down
        # and never connected, so fifty one chains read as having no network at
        # all and the gate withheld every one of them. One answer is weaker
        # evidence than three agreeing, and it is far stronger than none.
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
        # A network that answered is a network that is running, whether or not
        # it was willing to say which build. Bitcoin is read through a survey
        # of its nodes and names no version at all, and treating that as no
        # network put the oldest chain in the index on the bottom tier.
        rec["tier"] = "mainnet" if (pr.get("answered") or 0) > 0 else "none"
        rec["operators"] = pr.get("answered")
        rec["named_build"] = bool(pr.get("version") or pr.get("commit"))
        sha = pr.get("commit")
        rec["build_pinned"] = bool(sha)

    # Where the head is and whether it is moving. Eighty seven of the eighty
    # eight networks here carried no height at all, because only the one chain
    # with a probe of its own was ever asked, and every other network was being
    # read as a live mainnet on the strength of an endpoint replying. An
    # endpoint replies perfectly well from a node that stopped a week ago.
    try:
        was = ((_PREV.get(cid) or {}).get("height")) if _PREV else None
        hd = HEAD.head(cid, was=was)
        if hd.get("height") is not None:
            rec["height"] = hd["height"]
            rec["advancing"] = hd.get("advancing")
        rec["head_why"] = hd.get("moved")
        rec["head_asked"] = hd.get("asked")
        rec["height_at_last_pass"] = hd.get("height_at_last_pass")
        if hd.get("chain_id") and not rec.get("chain_id"):
            rec["chain_id"] = hd["chain_id"]
    except Exception as e:
        rec["head_why"] = ("the head could not be read, %s" % str(e)[:60])

    # The chain's own record of when it started. Asked of the chain rather
    # than taken from a launch announcement, and held for a month because a
    # block that has already happened never happens differently.
    try:
        fb = FB.one(cid)
        rec["first_block_at"] = fb.get("date")
        rec["first_block"] = fb.get("block")
        rec["first_block_why"] = fb.get("why")
    except Exception as e:
        rec["first_block_why"] = ("the first block could not be read, %s"
                                  % str(e)[:60])

    # a brief outage is not a change in the network
    rec, carried = MEM.carry(_MEM, cid, rec)

    # half two, the source at that commit
    repo = cfg.get("repo", "")
    head = None
    if repo:
        try:
            resolved, how = R.resolve(repo, version=rec["version"], commit=sha)
            # On what ground the build is pinned, rather than whether a commit
            # happened to be named. A version the network stated, carried to
            # the tag the project published under that name, is the same two
            # halves as a commit one step weaker, because an operator can
            # build a changed tree and report the release number unchanged.
            # Seventeen networks were read at the exact release their own
            # nodes reported and then held at prototype on the strength of a
            # field that was never about the proof.
            rec["pinned_by"] = R.ground_of(how) if resolved else None
            rec["build_pinned"] = bool(rec["pinned_by"])
            if not resolved:
                # The network answers but will not say which build it runs, so
                # the newest release is read instead and the chain is marked as
                # unpinned. That caps every layer below mainnet, because code a
                # project published is not proof of code a network is running.
                # A chain that starts publishing its build commit is pinned on
                # the next pass with no change here.
                newest = R.newest_tag(repo)
                if newest:
                    resolved, how = newest[1], (
                        "newest published tag %s, the network does not say "
                        "which build it runs" % newest[0])
                    rec["build_pinned"] = False
                else:
                    # A project that has published no release at all leaves
                    # nothing to resolve and nothing to fall back to, and three
                    # networks here read as having no code for that reason
                    # alone. The branch the project publishes its work on is
                    # read instead, marked unpinned like any unresolved build.
                    branch = R.default_head(repo)
                    if branch:
                        resolved, how = branch[1], (
                            "the head of branch %s, the project has published "
                            "no release and the network does not say which "
                            "build it runs" % branch[0])
                        rec["build_pinned"] = False
            if resolved:
                try:
                    d, head, paths = R.tree(repo, resolved)
                except Exception:
                    # The commit a node names is sometimes in no public
                    # repository at all, because whoever runs that node built
                    # from a fork or from a tree they never pushed. Four of the
                    # networks on this board name such a commit, and every one
                    # of them was read as having no code whatever, which is a
                    # statement about the operator's build server rather than
                    # about the chain. The version is read instead and the
                    # chain is marked unpinned, which caps every layer below
                    # mainnet and says plainly which commit went missing.
                    alt, althow = None, None
                    if rec["version"]:
                        alt, althow = R.resolve(repo, version=rec["version"],
                                                commit=None)
                    if not alt:
                        newest = R.newest_tag(repo)
                        if newest:
                            alt = newest[1]
                            althow = "newest published tag %s" % newest[0]
                    if not alt or alt == resolved:
                        raise
                    rec["unpublished_commit"] = resolved
                    rec["pinned_by"] = None
                    resolved, how = alt, (
                        "%s, because the commit the network named, %s, is in "
                        "no public repository"
                        % (althow, rec["unpublished_commit"][:12]))
                    rec["build_pinned"] = False
                    d, head, paths = R.tree(repo, resolved)
                rec["running_commit"] = resolved
                rec["resolved_by"] = how
                rec["commit_url"] = R.permalink(repo, resolved)
                priv, note = ACC.is_private(paths)
                if priv:
                    rec["source_private"] = True
                    rec["note"] = ("the source is not public. %s, so no one "
                                   "outside this project can verify what its "
                                   "network runs."
                                   % (note or "the repository holds a notice "
                                              "where its code should be"))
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
        # The published model shipped a ladder this code never consulted, so
        # a reader holding the receipts and the model could not reach the same
        # number. The rung now comes from the ladder that is published.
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
    # The signing kit decides what reaches the chain. A node that can verify a
    # lattice signature protects nobody if every wallet calls a library that
    # can only produce an elliptic curve one, so the account layer is held to
    # the strongest kit the network can actually be reached through. A chain
    # offering a post quantum kit beside a classical one keeps the better of
    # the two, because a user who wants protection can have it.
    try:
        kits = json.load(io.open("quantum_sdks.json", encoding="utf-8"))["kits"]
    except Exception:
        kits = []
    if kits:
        ceiling, why = SDK.ceiling_for(cid, kits)
        rec["sdk_ceiling"] = ceiling
        rec["sdk_note"] = why
        if ceiling is None:
            # Thirty three of sixty two chains had no kit read, and an
            # unknown ceiling left them uncapped while every chain that was
            # checked got cut. Being unexamined must never outscore being
            # examined, so an unknown kit caps at what a classical one would
            # until somebody reads it.
            for lid in ("accounts", "recovery"):
                st = stages.get(lid)
                if st and st.get("stage", 0) > SDK_RUNG_UNREAD:
                    st["stage"] = SDK_RUNG_UNREAD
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
                # A ceiling caps a rung. It does not delete the work.
                # Multiplying the rung by the ceiling meant a kit that signs
                # classically, a ceiling of zero, took the rung down to zero
                # with it, and the layer then read as a layer where no post
                # quantum work was found at all. Ethereum carries four such
                # findings on its account layer and Dash nine, every one of
                # them merged and in the running build, and all of them were
                # being erased by the state of somebody's wallet library. What
                # a classical kit actually means is that the work cannot be
                # reached, so the rung stops below reachable and says so.
                st["stage"] = min(before, SDK_RUNG_NONE if ceiling <= 0
                                  else SDK_RUNG_PARTIAL)
                st["capped_by_sdk"] = True
                st["stage_before_sdk"] = before
    # The top rung, which nothing on this board could reach. The ladder this
    # index publishes carries a rung for a scheme an ordinary holder gets
    # rather than one they can choose, and no evidence was ever marked as
    # reaching it, so every network stopped one rung below the top however
    # much of its stack was post quantum, and the exposure layer, which only
    # calls a key safe at that rung, could never call one safe.
    #
    # A holder gets post quantum by default when there is nothing else to
    # get, and that is three things this index already measures. The work is
    # in the build the network runs. Nothing classical is left on the layer.
    # And the strongest signing kit on the network cannot produce a classical
    # signature at all, which is what a ceiling of one means and is true of
    # exactly one kit in the fifty two read here.
    acct = stages.get("accounts")
    if (acct and acct.get("stage") == QL.OPT_IN
            and not acct.get("classical")
            and rec.get("build_pinned")
            and rec.get("sdk_ceiling") is not None
            and rec["sdk_ceiling"] >= 1.0):
        acct["stage"] = QL.DEFAULT_ON
        acct["default_on"] = True
        acct["why"] = ("every account on this network signs post quantum, "
                       "because the only signing kit it has cannot produce "
                       "a classical signature")

    # the hash layer is decided by length, not by how many files mention one
    hsum = HASH.weakest(HASHES_SEEN)
    hstage, hwhy = HASH.stage_for(hsum)
    rec["hash_reading"] = hsum
    rec["hash_why"] = hwhy
    if "hash" in stages:
        # The reading published here is preimage and collision strength, the
        # two figures the measurement actually produces. It used to publish a
        # field called after_grover that nothing in quantum_hash ever sets, so
        # the board printed the word undefined on eighty one networks and
        # coloured a category 5 hash red for failing a comparison against a
        # missing number. The name was wrong as well as empty, because NIST IR
        # 8547 does not halve a hash for Grover and this index follows it.
        stages["hash"] = dict(stages["hash"], stage=hstage,
                              measured=True, why=hwhy,
                              bits=(hsum or {}).get("bits"),
                              preimage=(hsum or {}).get("preimage"),
                              collision=(hsum or {}).get("collision"),
                              category=(hsum or {}).get("category"),
                              holds=(hsum or {}).get("holds"),
                              named=(hsum or {}).get("named"))

    # Key exposure is decided by when the key becomes visible, not by whether
    # a post quantum scheme appears somewhere nearby.
    acct_pq = bool([e for e in rec["evidence"]
                    if e.get("schemes") and not e.get("construction")
                    and "accounts" in (e.get("serves") or [e.get("layer")])])
    # The rung the account layer actually reached, because a finding there is
    # not the same thing as a holder with no classical key.
    acct_rung = (stages.get("accounts") or {}).get("stage") or 0
    xv = EXP.verdict(dict((k, True) for k in EXPOSURE_SEEN),
                     pq_accounts=acct_pq, acct_rung=acct_rung)
    xv["cited"] = [dict(EXPOSURE_SEEN[k], signal=k) for k in EXPOSURE_SEEN]
    rec["exposure"] = xv
    if "exposure" in stages:
        stages["exposure"] = dict(stages["exposure"], stage=xv["stage"],
                                  measured=True, state=xv["state"],
                                  window=xv["window"], why=xv["why"],
                                  account_rung=xv.get("account_rung"))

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

    # Every crossing this network can be reached through, read as its own
    # stack. A chain can move its own signatures and still be reachable
    # through a committee holding elliptic curve keys, and its holders are
    # protected by the weaker of the two.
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
                                     strength=worst["strength"],
                                     crossings=len(cross),
                                     weakest=worst["name"],
                                     why=worst["why"],
                                     scheme=worst["scheme"],
                                     url=worst["url"])

    # Both sides of every layer, each cited to the file it came from. A chain
    # is not a single number. It carries work that protects it and
    # cryptography that does not, often on the same layer, and netting the two
    # into one figure hides the thing a reader most needs to see. So the
    # strong side and the weak side are published side by side with their
    # addresses, and the figure is only a summary of what is shown.
    for lid, st in stages.items():
        strong, weak = [], []
        for e in rec["evidence"]:
            serves = e.get("serves") or ([e.get("layer")] if e.get("layer") else [])
            if lid not in serves:
                continue
            cite = {"path": e.get("path"), "repo": e.get("repo"),
                    "url": e.get("url"), "blob": e.get("blob"),
                    "ground": e.get("ground"), "ours": e.get("ours"),
                    "exercising": e.get("exercising")}
            if e.get("schemes"):
                strong.append(dict(cite, schemes=e["schemes"],
                                   by_construction=bool(e.get("construction"))))
            for c in (e.get("classical") or []):
                weak.append(dict(cite, scheme=c,
                                 breaks=QL.CLASSICAL_PRIMITIVES.get(c, "")))
        # The clearest file first, because the board links the first one and
        # lists the first few. A reader opening a layer should land on the
        # project's own implementation, not on a test that merely calls it or
        # on a library vendored into the tree, and both were arriving at the
        # top of the list because nothing had ever been put in order. The order
        # uses the same two rules every reader in this index shares, so what a
        # dot opens and what the weighting trusts are the same file.
        strong.sort(key=_clearest)
        weak.sort(key=_clearest)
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

    # Remembered only once the whole reading is done, so a carried tier is
    # backed by a commit that resolved rather than by a bare endpoint reply.
    # It ran two hundred and sixty lines earlier, which is why every one of
    # the fifty seven stored entries carried a running_commit of None.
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


# How often a pass that is still running publishes what it has. A whole pass
# takes about ninety minutes and the index was written once, at the end, so a
# reader watching the board saw nothing at all for an hour and a half and then
# everything at once. The board now grows in front of them.
PUBLISH_EVERY = float(os.environ.get("QO_PUBLISH_EVERY", "60"))


_PREV = {}


def previous():
    """The index as it was left by the last pass, read once.

    A pass takes an hour and a half and publishes what it has every minute, so
    for most of that time the board held only the chains read so far and every
    chain still to come had vanished from it. A reader watching the board saw
    networks disappear and come back. What the last pass read is still the last
    thing anybody read of those networks, so it is carried until this pass
    reaches them, marked with the hour it was read so nobody mistakes it for a
    reading taken now.
    """
    try:
        with io.open(OUT, encoding="utf-8") as fh:
            was = json.load(fh)
    except Exception:
        return {}
    out = {}
    for r in was.get("by") or []:
        if isinstance(r, dict) and r.get("chain"):
            r["carried"] = True
            out[r["chain"]] = r
    return out


def main(argv):
    names = CH.ordered()
    want = [a for a in argv if a in names] or names
    rows = []
    t0 = time.time()
    last = 0.0
    prev = previous()
    global _PREV
    _PREV = prev
    for cid in want:
        try:
            rec = scan(cid)
            crosscheck(rec)
            rows.append(rec)
        except Exception as e:
            print("%-10s failed, %s" % (cid, str(e)[:110]))
        # What has been read so far, published on its own copy so the gates
        # cannot zero a score on a record this pass is still working with.
        if rows and time.time() - last > PUBLISH_EVERY:
            try:
                publish(copy.deepcopy(rows), t0, len(want),
                        quiet=True, prev=prev)
                last = time.time()
            except Exception as e:
                print("partial publish failed, %s" % str(e)[:90])
    # The last write carries the previous pass too, because a network that
    # threw an error this pass should hold its last reading rather than drop
    # off the board altogether.
    publish(rows, t0, len(want), prev=prev)
    return 0


def crosscheck(rec):
    """The second reader, run once as a chain is read rather than at the end.

    This used to run over every chain in one sweep after the whole pass, which
    was fine while the index was written once. A pass that publishes what it
    has every minute would have re run the second reader over every chain read
    so far, every minute, which is the same work a number of times equal to
    the number of chains left.
    """
    try:
        # Four hundred and twenty three findings carry more than one scheme,
        # and only the first ever reached the second reader.
        rs = [RC.make(repo=e.get("repo") or rec.get("repo"),
                      commit=e.get("commit") or rec.get("running_commit"),
                      path=e.get("path"), scheme=sch,
                      ground=e.get("ground"), blob=e.get("blob"))
              for e in (rec.get("evidence") or [])
              for sch in (e.get("schemes") or [])]
        if rs:
            # The cap used to be sixty while the gate demands every published
            # finding be checked, so the sixteen largest networks were
            # unpublishable on arithmetic alone whatever the second reader
            # found. Tezos publishes four hundred and fifty four findings and
            # Hedera six hundred and fifteen. Either the cap goes or those
            # chains never appear, and a figure nobody checked is not one this
            # index should carry, so the cap goes.
            res = VER.run(rs, workers=8)
            rec["crosscheck"] = VER.report(res)
            rec["crosscheck"]["submitted"] = len(rs)
    except Exception as e:
        rec["crosscheck"] = {"error": str(e)[:90]}
    return rec


def summary_of(doc):
    """One row per network, small enough for somebody else to serve.

    The index itself is twenty two megabytes because every finding carries its
    file, its hash and its address, which is what makes a figure checkable. No
    aggregator is going to fetch that on a schedule, so nobody could carry this
    board even though all of it is public. This is the same reading with the
    receipts replaced by the counts and the addresses, every headline figure a
    reader would quote, and it is a few hundred kilobytes. Anything here can be
    opened out to the full evidence in the index under the same chain name.
    """
    out = []
    for r in doc.get("by") or []:
        held = [g.get("gate") for g in (r.get("gates") or [])
                if not g.get("passed")]
        lay = {}
        for lid, st in (r.get("layers") or {}).items():
            lay[lid] = {"stage": st.get("stage"),
                        "rung": st.get("ladder_rung"),
                        "post_quantum_files": st.get("strong_count"),
                        "classical_files": st.get("weak_count"),
                        "capped_by_signing_kit": bool(st.get("capped_by_sdk")),
                        # Three of the ten layers are measured rather than
                        # counted, and a reader painting a row off this file
                        # has to tell a measurement that came back empty from
                        # one that was never taken. Without these a measured
                        # layer carried only its counts, both of them zero,
                        # and every such layer read as a layer nobody opened.
                        "measured": bool(st.get("measured")),
                        "why": st.get("why"),
                        "named": st.get("named"),
                        "state": st.get("state"),
                        "weakest": st.get("weakest"),
                        "strength": st.get("strength")}
        sv = r.get("sovereignty") or {}
        hr = r.get("hash_reading") or {}
        ex = r.get("exposure") or {}
        pm = r.get("parameters") or {}
        cc = r.get("crosscheck") or {}
        out.append({
            "chain": r.get("chain"), "name": r.get("name"),
            "symbol": r.get("sym"), "layer": r.get("layer"),
            "published": bool(r.get("published")),
            "withheld_because": held or None,
            "rank": r.get("rank"), "position": r.get("position"),
            "stage": r.get("stage"), "stage_name": r.get("stage_name"),
            "weakest_layer": r.get("weakest_name"),
            "accuracy": r.get("coverage"), "accuracy_band": r.get("coverage_band"),
            "tier": r.get("tier"), "chain_id": r.get("chain_id"),
            "height": r.get("height"), "advancing": r.get("advancing"),
            "advancing_why": r.get("head_why"),
            "height_at_last_pass": r.get("height_at_last_pass"),
            "version": r.get("version"),
            "reported_by_node": r.get("reported_by_node"),
            "client": r.get("client"),
            "running_commit": r.get("running_commit"),
            "commit_url": r.get("commit_url"),
            "resolved_by": r.get("resolved_by"),
            "build_pinned": bool(r.get("build_pinned")),
            "pinned_by": r.get("pinned_by"),
            "operators_asked": r.get("operators"), "operators_agreeing": r.get("agree"),
            "operators_split": bool(r.get("split")),
            "repo": r.get("repo"), "repo_url": r.get("repo_url"),
            "repositories_beyond_the_node": len(r.get("crypto_repos") or []),
            "findings": len(r.get("evidence") or []),
            "candidates_rejected": r.get("rejected"),
            "post_quantum_schemes": r.get("primitives") or [],
            "weakest_parameter_set": pm.get("lowest_named"),
            "weakest_parameter_category": pm.get("lowest_category"),
            "weakest_hash": hr.get("named"),
            "weakest_hash_bits": hr.get("bits"),
            "weakest_hash_preimage_bits": hr.get("preimage"),
            "weakest_hash_collision_bits": hr.get("collision"),
            "weakest_hash_nist_category": hr.get("category"),
            "key_exposure": ex.get("state"), "key_exposure_window": ex.get("window"),
            "signing_kit_ceiling": r.get("sdk_ceiling"),
            "signing_kit_note": r.get("sdk_note"),
            "second_reader_checked": cc.get("checked"),
            "second_reader_agreed": cc.get("agree"),
            "second_reader_differed": cc.get("disagree"),
            "opened_to_the_public": r.get("genesis"),
            "days_since_opening": r.get("age_days"),
            "record_starts": r.get("first_block_at"),
            "days_of_record": r.get("first_block_days"),
            "node_language": r.get("node_lang"),
            "contract_language": r.get("contract_lang"),
            "source_private": bool(r.get("source_private")),
            "carried_from_earlier_pass": bool(r.get("carried")),
            "read_at": r.get("read_at"),
            # Whose work the stack is, on each of the four axes. The board
            # above this file is two boards, one for a network running its own
            # node and virtual machine and one for a network running somebody
            # else's, and nothing here said which a row belonged to. Every
            # network read as derived. The commits a fork shares with its
            # upstream stay in the index, because that is a receipt.
            "sovereignty": {"tier": sv.get("tier"), "owns": sv.get("owns"),
                            "derived_from": sv.get("derived_from"),
                            "axes": sv.get("axes")},
            "layers": lay,
        })
    return {
        "what": "GLERX quantum readiness, one row for each network on the "
                "board. Every figure here is a reading of the code the network "
                "is running, and the full evidence behind each one, file by "
                "file with a git hash and an address, is in quantum.json under "
                "the same chain name.",
        "by": "GLERX, glerx.com",
        "index": "https://glerx.com/quantum.json",
        "board": "https://glerx.com/quantum-readiness/",
        "stream": "wss://glerx.com/quantum-stream",
        "written": doc.get("written"),
        "reading": doc.get("reading"),
        "read_so_far": doc.get("read_so_far"),
        "networks_expected": doc.get("networks_expected"),
        "stages": doc.get("model", {}).get("stages"),
        "layers": [{"id": l["id"], "name": l["name"], "code": l.get("code"),
                    "weight": l.get("weight"), "what": l.get("what")}
                   for l in doc.get("model", {}).get("layers") or []],
        "networks": out,
    }


def publish(rows, t0, expected, quiet=False, prev=None):
    """Everything read so far, gated and written where the site serves it."""
    import datetime
    fresh = len(rows)
    # Whatever this pass has not reached yet, as the last pass left it. A board
    # that drops a network while it is being re read is a board that is wrong
    # about that network for an hour.
    if prev:
        got = set(r.get("chain") for r in rows)
        rows = rows + [prev[c] for c in prev if c not in got]
    today = datetime.date.today()
    for r in rows:
        if r.get("genesis"):
            try:
                r["age_days"] = (today - datetime.date.fromisoformat(r["genesis"])).days
            except Exception:
                pass
        if r.get("first_block_at"):
            try:
                r["first_block_days"] = (
                    today - datetime.date.fromisoformat(r["first_block_at"])).days
            except Exception:
                pass
    # The coverage figure had a module, a band and a mark, and no caller.
    # It was being recomputed in the page's javascript instead, so the number
    # a reader saw was never the number this index had calculated.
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

    rows, held = GATE.apply(rows)
    if not quiet:
        print("")
        print("publication gate: %d of %d chains cleared, %d withheld"
              % (len(rows) - held, len(rows), held))
    rows = TIER.order(rows)
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    doc = {"written": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
           "took_seconds": round(time.time() - t0, 1),
           # A reader has to be able to tell a board that is still being read
           # from a finished one, so a pass that has not reached every network
           # says so and says how many it is still working through.
           "reading": fresh < expected,
           "read_so_far": fresh,
           # how many of the rows below were read by an earlier pass and are
           # being carried until this one reaches them
           "carried": len([r for r in rows if r.get("carried")]),
           "networks_expected": expected,
           "model": {"layers": QL.LAYERS, "stages": QL.STAGES,
                     "tiers": TIER.TIERS, "weight_total": QL.TOTAL_WEIGHT,
                     "languages": CH.by_language(),
                     "sovereignty_axes": ["node", "vm", "language", "sdk"]},
           "by": rows}
    MEM.save(_MEM)
    # Written beside the live file and moved into place in one step, because
    # this path is served to the public while it is being written. A reader
    # who arrived halfway through an in place write of nineteen megabytes was
    # handed truncated JSON, which is a wrong answer from an index whose only
    # claim is that it is never wrong. A rename on one filesystem is atomic,
    # so a reader gets the previous index or the new one and never a piece.
    part = OUT + ".part"
    with io.open(part, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(doc, ensure_ascii=False, indent=1))
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(part, OUT)
    # and the short form beside it, written the same way, because a reader who
    # cannot fetch twenty two megabytes still has to be able to carry this.
    try:
        sm = OUT.replace(".json", "-summary.json")
        if sm == OUT:
            sm = OUT + ".summary"
        spart = sm + ".part"
        with io.open(spart, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(summary_of(doc), ensure_ascii=False, indent=1))
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(spart, sm)
    except Exception as e:
        print("summary could not be written, %s" % str(e)[:90])
    if not quiet:
        print("")
        print("wrote %s, %d networks in %.1fs"
              % (OUT, len(rows), time.time() - t0))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
