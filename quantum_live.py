# -*- coding: utf-8 -*-
"""What the network is actually running, asked of the network itself.

Every other ranking of quantum readiness is built on what a project says about
itself, on a roadmap page, a blog post or a press release. This one refuses all
of it. A chain moves on this index only when the code that carries the work is
the code the network is running at the moment the file is written.

That is a chain of four proofs and a layer has to pass all of them before it
counts as live.

First the network is asked what version it runs. Most of them answer with a
version string and a good number answer with the exact commit, because a node
is built from a commit and says so.

Second that version is resolved to a commit in the public repository, through a
release tag where the node gives only a tag.

Third the tree of that commit is read and the work has to be present in it. A
pull request merged last week is not running anywhere if the network is still
on a build from March, and this is the step where that chain of reasoning
breaks for most of the projects that claim readiness.

Fourth, where the chain gates a feature behind a fork height or a feature flag,
the chain is asked whether the gate is open. Code that ships switched off is
code that protects nobody.

A layer that passes all four is live. A layer whose work is merged but absent
from the running build stops below mainnet no matter how finished the work is.
Nothing is taken on trust and nothing is inferred from a claim.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import json, re, urllib.request, urllib.error

UA = {"User-Agent": "GLERX-quantum-oracle/1.0 (reference index, glerx.com)"}
T = 25


def _get(url, body=None, hdr=None):
    h = dict(UA)
    if hdr:
        h.update(hdr)
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=T) as f:
        raw = f.read().decode("utf-8", "replace")
    try:
        return json.loads(raw)
    except Exception:
        return raw


def _rpc(url, method, params=None):
    r = _get(url, {"jsonrpc": "2.0", "id": 1, "method": method,
                   "params": params if params is not None else []})
    if isinstance(r, dict) and r.get("error"):
        raise RuntimeError(str(r["error"]))
    return r.get("result") if isinstance(r, dict) else r


# A commit is forty hex characters and a short one is seven or more. A node that
# puts one in its version string is handing over the strongest proof there is,
# so it is pulled out wherever it appears.
# A commit is forty hex characters and a short one is seven or more. A node
# built from a commit usually says so, either after its version or inside
# brackets, and that is the strongest proof this reader can be handed. A run of
# plain digits is a version fragment rather than a commit, so a commit has to
# carry at least one letter.
HEX = re.compile(r"(?<![0-9a-zA-Z])([0-9a-f]{7,40})(?![0-9a-zA-Z])")
# only the numeric core of the version is taken, because the part after it is
# very often the commit and must stay free to be read as one
# Three numbers and a lower case v was too narrow by exactly two networks.
# Nano answers "Nano V28.2", which has a capital letter and two parts, so it
# read as a network running nothing at all.
CORE = re.compile(r"\bv?(\d+\.\d+(?:\.\d+){0,2})", re.I)


# Where a network states the commit outright rather than leaving it inside a
# version string. A stated commit is better evidence than a parsed one and is
# taken ahead of it, and the Cosmos networks on this board all state one.
NAMED_COMMIT = (("git_hash",), ("application_version", "git_commit"),
                ("default_node_info", "git_commit"), ("git_commit",),
                ("release_info", "image_tag"),
                ("data", "daemonStatus", "commitId"),
                ("daemonStatus", "commitId"),
                # Algorand states its commit inside the same object it states
                # its build in, and marks a tree with uncommitted changes by
                # putting a plus on the end of it.
                ("build", "commit_hash"), ("commit_hash",))


def named_commit(ans):
    """The commit a network named itself, where it named one."""
    if not isinstance(ans, dict):
        return None
    for path in NAMED_COMMIT:
        cur = ans
        for k in path:
            if not isinstance(cur, dict) or k not in cur:
                cur = None
                break
            cur = cur[k]
        if isinstance(cur, str):
            # A trailing plus is a note that the tree had uncommitted changes
            # when the build was made. It is not part of the object id.
            got = cur.lower().strip().rstrip("+*")
            if re.fullmatch(r"[0-9a-f]{7,40}", got):
                return got
    return None


# The name in front of the version in a node's answer is the implementation,
# not the chain. Base answers reth, Arbitrum answers nitro, Linea answers Geth
# and Mantle answers a reth of its own. That name is a fact about the running
# network and it was being thrown away whole, because the version beside it did
# not match a tag the chain had published and the pair went out together. The
# version is right to discard. The name of the software is not.
CLIENT = re.compile(
    r"^\s*([A-Za-z][A-Za-z0-9]*(?:[-_][A-Za-z0-9]+)*)[/@]", re.I)


def client_of(raw):
    """The implementation that answered, where the answer names one."""
    m = CLIENT.match(str(raw or ""))
    if not m:
        return None
    name = m.group(1)
    # a bare version with no name in front of it names nothing
    if name.lower() in ("v", "version", "jsonrpc"):
        return None
    return name


def _split(raw):
    """The version and the commit, out of whatever the node answered with."""
    s = str(raw or "")
    m = CORE.search(s)
    ver = m.group(1) if m else None
    commit = None
    for c in HEX.findall(s.lower()):
        if c.isdigit() or not re.search(r"[a-f]", c):
            continue
        commit = c
        break
    return ver, commit


# How each network is asked. The repository is where the answer has to be
# resolved to a commit, and it is the repository the node itself is built from
# rather than a documentation or website repository.
CHAINS = {
    "ethereum": {
        "name": "Ethereum", "sym": "ETH", "layer": 1,
        "repo": "ethereum/go-ethereum",
        "ask": lambda: _rpc("https://ethereum-rpc.publicnode.com", "web3_clientVersion"),
    },
    "bitcoin": {
        "name": "Bitcoin", "sym": "BTC", "layer": 1,
        "repo": "bitcoin/bitcoin",
        "ask": lambda: (_get("https://mempool.space/api/v1/difficulty-adjustment") and "see node survey"),
    },
    "solana": {
        "name": "Solana", "sym": "SOL", "layer": 1,
        "repo": "anza-xyz/agave",
        "ask": lambda: _rpc("https://api.mainnet-beta.solana.com", "getVersion"),
    },
    "polkadot": {
        "name": "Polkadot", "sym": "DOT", "layer": 1,
        "repo": "paritytech/polkadot-sdk",
        "ask": lambda: _rpc("https://rpc.polkadot.io", "system_version"),
    },
    "aptos": {
        "name": "Aptos", "sym": "APT", "layer": 1,
        "repo": "aptos-labs/aptos-core",
        "ask": lambda: _get("https://fullnode.mainnet.aptoslabs.com/v1"),
    },
    "near": {
        "name": "NEAR", "sym": "NEAR", "layer": 1,
        "repo": "near/nearcore",
        "ask": lambda: _rpc("https://rpc.mainnet.near.org", "status", [None]),
    },
    "cosmos": {
        "name": "Cosmos Hub", "sym": "ATOM", "layer": 1,
        "repo": "cosmos/gaia",
        "ask": lambda: _get("https://cosmos-rest.publicnode.com/cosmos/base/tendermint/v1beta1/node_info"),
    },
    "xrpl": {
        "name": "XRP Ledger", "sym": "XRP", "layer": 1,
        "repo": "XRPLF/rippled",
        "ask": lambda: _get("https://s2.ripple.com:51234/", {"method": "server_info", "params": [{}]}),
    },
    "stellar": {
        "name": "Stellar", "sym": "XLM", "layer": 1,
        "repo": "stellar/stellar-core",
        "ask": lambda: _get("https://horizon.stellar.org/"),
    },
    "algorand": {
        "name": "Algorand", "sym": "ALGO", "layer": 1,
        "repo": "algorand/go-algorand",
        "ask": lambda: _get("https://mainnet-api.algonode.cloud/versions"),
    },
    "tron": {
        "name": "TRON", "sym": "TRX", "layer": 1,
        "repo": "tronprotocol/java-tron",
        "ask": lambda: _get("https://api.trongrid.io/wallet/getnodeinfo"),
    },
    "sui": {
        "name": "Sui", "sym": "SUI", "layer": 1,
        "repo": "MystenLabs/sui",
        "ask": lambda: _rpc("https://fullnode.mainnet.sui.io:443", "rpc.discover"),
    },
}

# Where the version sits in each answer, because every one of them puts it
# somewhere different.
def _pick(cid, ans):
    if ans is None:
        return None
    if isinstance(ans, str):
        return ans
    if not isinstance(ans, dict):
        return str(ans)
    # Octez states its version in three numbered fields rather than a string.
    # Taken apart by path the first one found was build, which is nearly
    # always zero, so Tezos read as running version zero and fell back to the
    # newest tag, and that project's tag space holds placeholders numbered in
    # the tens of thousands.
    vd = ans.get("version")
    if isinstance(vd, dict) and "major" in vd:
        return "%s.%s.%s" % (vd.get("major", 0), vd.get("minor", 0),
                             vd.get("build", 0))
    # Algorand spells the same idea with a different third field.
    bd = ans.get("build")
    if isinstance(bd, dict) and "major" in bd:
        return "%s.%s.%s" % (bd.get("major", 0), bd.get("minor", 0),
                             bd.get("build_number", bd.get("build", 0)))
    # Where each shape keeps what it is running. A path that is not listed
    # here falls through to the whole answer serialised as text, and a version
    # was then recovered from it by pattern alone. That worked often enough to
    # hide that it was working by accident, and on the networks added to this
    # board most recently it recovered a block height or a chain id and read it
    # as a version. Each shape below was asked before it was written down.
    for path in (("solana-core",), ("version", "build"), ("version",),
                 ("git_hash",), ("build_version",), ("core_version",),
                 ("application_version", "version"),
                 ("default_node_info", "version"),
                 ("info", "build_version"), ("result", "info", "build_version"),
                 ("genesis",), ("build",), ("configNodeInfo", "codeVersion"),
                 ("node_info", "version"),
                 # the Ethereum spelling, which answers with the client string
                 # directly and was being read out of a serialised dictionary
                 ("result", "version"), ("result",),
                 # Radix states the build its gateway was made from
                 ("release_info", "release_version"),
                 # Nano names the node rather than a version field
                 ("node_vendor",),
                 # Fuel answers a graph query
                 ("data", "nodeInfo", "nodeVersion"),
                 # Filecoin spells it with a capital, and reading the whole
                 # answer as text instead recovered the 2.0 out of the
                 # jsonrpc field and published it as the version Filecoin runs
                 ("result", "Version")):
        cur = ans
        ok = True
        for k in path:
            if isinstance(cur, dict) and k in cur:
                cur = cur[k]
            else:
                ok = False
                break
        if ok and isinstance(cur, (str, int, float)):
            return str(cur)
    # Nothing listed above matched, and there the reading stops. This used to
    # fall through to the whole answer serialised as text and recover a version
    # from it by pattern, which is how a Dash supply figure of a hundred and
    # six million became a version, how a Bitcoin progress percentage became
    # one, and how the 2.0 in a jsonrpc field became the version three separate
    # networks were reported to be running. Every one of those was a number
    # with nothing to do with any build. An answer this reader cannot place is
    # an answer it has not read, and saying so is the only honest result.
    return None


def running(cid):
    """Ask one network what it is running, and keep the whole answer."""
    c = CHAINS[cid]
    out = {"chain": cid, "name": c["name"], "sym": c["sym"], "repo": c["repo"],
           "raw": None, "version": None, "commit": None, "ok": False, "why": None}
    try:
        ans = c["ask"]()
    except Exception as e:
        out["why"] = "the network did not answer, %s" % type(e).__name__
        return out
    # A commit a network states outright is taken ahead of anything parsed out
    # of a version string. This read one spelling of that field and every other
    # one was reached only because the whole answer was being serialised and
    # searched, which is the behaviour that also invented versions out of
    # supply figures. Each spelling is now asked for by name.
    out["commit"] = named_commit(ans)
    raw = _pick(cid, ans)
    out["raw"] = (raw or "")[:300]
    v, cm = _split(raw)
    out["version"] = v
    if cm and not out["commit"]:
        out["commit"] = cm
    out["ok"] = bool(out["version"] or out["commit"])
    if not out["ok"]:
        out["why"] = "the answer carried no version this reader could read"
    return out


if __name__ == "__main__":
    import sys
    want = sys.argv[1:] or sorted(CHAINS)
    print("%-12s %-9s %-22s %-42s %s" % ("chain", "symbol", "version", "commit", "answered with"))
    live = 0
    withc = 0
    for cid in want:
        if cid not in CHAINS:
            continue
        r = running(cid)
        if r["ok"]:
            live += 1
        if r["commit"]:
            withc += 1
        print("%-12s %-9s %-22s %-42s %s" % (
            cid, r["sym"], (r["version"] or "none")[:22],
            (r["commit"] or "none")[:42], (r["raw"] or r["why"] or "")[:60]))
    print("")
    print("%d of %d networks answered, %d handed over an exact commit"
          % (live, len(want), withc))
