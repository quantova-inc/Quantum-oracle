# -*- coding: utf-8 -*-
"""Asking several independent operators the same question and comparing answers.

A reading taken from one endpoint is a reading taken on trust. The operator
may be behind, may be serving a cached answer, may be running a patched build
of its own, and nothing in the answer says so. An index that a bank cites
cannot rest on one provider's word about what a network is running.

So every network is asked through operators that do not share infrastructure,
and the answers are compared. Where they agree the reading is firm and says so.
Where they disagree the disagreement is published rather than resolved by
picking a favourite, because a split between operators is a finding about the
network and not noise to be smoothed away.

A reading carries how many operators answered, how many agreed, and what each
one said, so a reader who trusts one provider over another can take the figure
apart and reach their own view.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import concurrent.futures as fut
import json, re, urllib.request
import quantum_repo as R

UA = {"User-Agent": "GLERX-quantum-oracle/1.0 (reference index, glerx.com)"}
T = 20


def _fetch(url, body=None):
    h = dict(UA)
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


def rpc(url, method, params=None):
    r = _fetch(url, {"jsonrpc": "2.0", "id": 1, "method": method,
                     "params": params if params is not None else []})
    if isinstance(r, dict) and r.get("error"):
        raise RuntimeError(str(r["error"])[:120])
    return r.get("result") if isinstance(r, dict) else r


def rest(url):
    return _fetch(url)


# Operators chosen so that no two in a row sit on the same infrastructure. A
# foundation endpoint, a public aggregator and an independent provider is three
# different ways to be wrong, which is the point of asking all three.
PROBES = {
    "ethereum": [
        ("publicnode", lambda: rpc("https://ethereum-rpc.publicnode.com", "web3_clientVersion")),
        ("llamarpc", lambda: rpc("https://eth.llamarpc.com", "web3_clientVersion")),
        ("drpc", lambda: rpc("https://eth.drpc.org", "web3_clientVersion")),
    ],
    "solana": [
        ("foundation", lambda: rpc("https://api.mainnet-beta.solana.com", "getVersion")),
        ("publicnode", lambda: rpc("https://solana-rpc.publicnode.com", "getVersion")),
    ],
    "polkadot": [
        ("parity", lambda: rpc("https://rpc.polkadot.io", "system_version")),
        ("publicnode", lambda: rpc("https://polkadot-rpc.publicnode.com", "system_version")),
    ],
    "aptos": [
        ("aptoslabs", lambda: rest("https://fullnode.mainnet.aptoslabs.com/v1")),
        ("nodereal", lambda: rest("https://aptos-mainnet-rpc.publicnode.com/v1")),
    ],
    "near": [
        ("pagoda", lambda: rpc("https://rpc.mainnet.near.org", "status", [None])),
        ("lava", lambda: rpc("https://near.lava.build", "status", [None])),
    ],
    "cosmos": [
        ("publicnode", lambda: rest("https://cosmos-rest.publicnode.com/cosmos/base/tendermint/v1beta1/node_info")),
        ("cosmos.directory", lambda: rest("https://rest.cosmos.directory/cosmoshub/cosmos/base/tendermint/v1beta1/node_info")),
    ],
    "xrpl": [
        ("ripple s1", lambda: _fetch("https://s1.ripple.com:51234/", {"method": "server_info", "params": [{}]})),
        ("ripple s2", lambda: _fetch("https://s2.ripple.com:51234/", {"method": "server_info", "params": [{}]})),
        ("xrplcluster", lambda: _fetch("https://xrplcluster.com/", {"method": "server_info", "params": [{}]})),
    ],
    "stellar": [
        ("sdf horizon", lambda: rest("https://horizon.stellar.org/")),
        ("publicnode", lambda: rest("https://stellar-horizon.publicnode.com/")),
    ],
    "algorand": [
        ("algonode", lambda: rest("https://mainnet-api.algonode.cloud/versions")),
        ("nodely", lambda: rest("https://mainnet-api.4160.nodely.io/versions")),
    ],
    "tron": [
        ("trongrid", lambda: rest("https://api.trongrid.io/wallet/getnodeinfo")),
        ("tronstack", lambda: rest("https://api.tronstack.io/wallet/getnodeinfo")),
    ],
    "sui": [
        ("mysten", lambda: rpc("https://fullnode.mainnet.sui.io:443", "suix_getLatestSuiSystemState")),
        ("blastapi", lambda: rpc("https://sui-mainnet.public.blastapi.io", "suix_getLatestSuiSystemState")),
    ],
    "bitcoin": [
        # Bitcoin publishes no version over a public interface, so the network
        # is read through a survey of reachable nodes instead. That is a better
        # reading than one node would give, because it carries the spread of
        # builds the network is actually made of.
        ("bitnodes survey", lambda: rest("https://bitnodes.io/api/v1/snapshots/latest/?field=total_nodes")),
    ],
}


def ask_all(cid, pick):
    """Every operator for one network, asked at once and compared.

    pick is the reader that turns one operator's answer into a version and a
    commit, so this function stays free of the shape each network replies in.
    """
    probes = PROBES.get(cid, [])
    out = {"asked": len(probes), "answered": 0, "readings": [],
           "agree": None, "version": None, "commit": None, "split": False}
    if not probes:
        return out

    def one(p):
        label, call = p
        try:
            return label, call(), None
        except Exception as e:
            return label, None, "%s %s" % (type(e).__name__, str(e)[:70])

    with fut.ThreadPoolExecutor(max_workers=len(probes)) as ex:
        results = list(ex.map(one, probes))

    seen = {}
    for label, ans, err in results:
        r = {"operator": label, "ok": err is None, "error": err,
             "version": None, "commit": None, "raw": None}
        if ans is not None:
            ver, commit, raw = pick(ans)
            r.update({"version": ver, "commit": commit,
                      "raw": (raw or "")[:200]})
            out["answered"] += 1
            key = (ver, commit)
            if ver or commit:
                seen[key] = seen.get(key, 0) + 1
        out["readings"].append(r)

    if seen:
        best = sorted(seen.items(), key=lambda kv: -kv[1])[0]
        out["version"], out["commit"] = best[0]
        out["agree"] = best[1]
        out["split"] = len(seen) > 1
    return out


# A proxy will answer with a version its own operator made up. One of the
# Ethereum endpoints read during this build answered Geth v10.0.0, a release
# that has never existed, while the honest endpoint beside it answered v1.17.11.
# An index that carried the first would be publishing a fiction, so a version is
# believed only where the repository it claims to come from has released it.
# Products that answer in front of a node rather than being one. A proxy
# states its own version, and that version matched against the chain's
# repository pins this index to a release nobody runs. Gnosis answers
# Tenderly/1.0 and the Gnosis project happens to have tagged 1.0rc10, so the
# board came within one pass of publishing a build read out of a product that
# has never produced a block.
PROXY = re.compile(r"\b(tenderly|drpc|erpc|quicknode|alchemy|infura|ankr|"
                   r"nodereal|chainstack|getblock|blockdaemon|llamanodes|"
                   r"blastapi|proxyd|grove|pokt)\b", re.I)

# What an operator writes where a release number belongs when there is no
# release. The Optimism endpoint answers op-reth/v0.0.0-dev-unknown, and a
# version of zeros matched against a repository finds whatever that project
# first tagged, which is the oldest code it has rather than the newest.
NOT_A_RELEASE = re.compile(r"\b(dev|unknown|local|dirty|snapshot|untagged|"
                           r"nightly)\b", re.I)


def _version_token(raw, ver):
    """The piece of the answer the version was read out of."""
    s = str(raw or "")
    for tok in re.split(r"[/\s,]+", s):
        if ver and ver in tok:
            return tok
    return s


def states_a_release(raw, ver):
    """Whether what the node answered is a release number at all.

    A version is only half a proof when it is a version. These three shapes
    are not, and each of them resolves against a repository perfectly well,
    which is what makes them worth refusing by name.
    """
    if not ver:
        return False
    core = R.version_core(ver)
    if not core or not any(core):
        return False
    if PROXY.search(str(raw or "")):
        return False
    tok = _version_token(raw, ver)
    # The Go toolchain is stated at the end of nearly every client string and
    # is the version of the compiler rather than of the node. It is read only
    # where the node named no version of its own, and there it is read as one.
    if re.match(r"go\d", tok, re.I):
        return False
    return not bool(NOT_A_RELEASE.search(tok))


def released(tags, ver):
    """Whether a version the operator claimed is one the project ever tagged.

    The comparison was made on the text of the tag, so a project that puts a
    word in front of its releases matched nothing a node ever said. Sui tags
    mainnet-v1.86.1 and its node reports 1.86.1, Injective tags
    v1.21.1-1796733962 and its node reports 1.21.1, Tron tags
    release_v4.8.2 and Octez tags octez-v26.0. Every one of those readings
    was thrown away as a version the project had never released, and the
    resolver downstream, which reads the numbers wherever they sit in the
    name, would have carried each of them to the right commit. The two
    disagreed and the stricter one ran first, so the right answer was
    discarded before anything could use it. Both now ask one function.
    """
    if not ver or not tags:
        return None
    core = R.version_core(ver)
    if not core:
        return False
    for t in tags:
        if R.same_release(core, R.version_core(t)):
            return True
    return False


def winnow(reading, tags):
    """Drop the operators whose version the project never released.

    What is dropped is kept in the record, because an operator that invents a
    version is a fact worth publishing about that operator.
    """
    if not tags:
        reading["tag_check"] = "no tags read, nothing verified"
        return reading
    kept, thrown, partial = [], [], []
    for r in reading.get("readings", []):
        if not r.get("ok") or not r.get("version"):
            kept.append(r)
            continue
        # An answer that is not a release number is thrown before it is
        # checked against the releases, because a proxy's own version and a
        # build marked dev both resolve against a repository and neither of
        # them says anything about the node that answered.
        if not states_a_release(r.get("raw"), r["version"]):
            r["claimed_version"] = r["version"]
            r["version"] = None
            r["discarded"] = "the answer does not state a release"
            partial.append(r)
            kept.append(r)
            continue
        ok = released(tags, r["version"])
        r["version_released"] = ok
        if ok is False:
            r["discarded"] = "the project never released this version"
            # A commit stands on its own. It is checked against the refs the
            # project publishes rather than against a version string, so
            # throwing it away alongside a version read a network that had
            # handed over its exact build as a network running nothing.
            # Immutable names the commit of the very tag it runs and spent
            # every pass withheld for it.
            if r.get("commit"):
                r["claimed_version"] = r["version"]
                r["version"] = None
                partial.append(r)
                kept.append(r)
            else:
                thrown.append(r)
        else:
            kept.append(r)
    reading["discarded"] = [
        {"operator": r["operator"],
         "claimed": r.get("claimed_version") or r["version"],
         "why": r["discarded"]} for r in thrown + partial]
    seen = {}
    for r in kept:
        if r.get("ok") and (r.get("version") or r.get("commit")):
            k = (r.get("version"), r.get("commit"))
            seen[k] = seen.get(k, 0) + 1
    if seen:
        best = sorted(seen.items(), key=lambda kv: -kv[1])[0]
        reading["version"], reading["commit"] = best[0]
        reading["agree"] = best[1]
        reading["split"] = len(seen) > 1
        reading["spread"] = [{"version": k[0], "commit": k[1], "operators": n}
                             for k, n in sorted(seen.items(), key=lambda kv: -kv[1])]
    else:
        # every operator was discarded, so the network has no reading at all
        # rather than the reading it had before the check was applied
        reading["version"] = None
        reading["commit"] = None
        reading["agree"] = 0
        reading["spread"] = []
    reading["tag_check"] = "checked against %d released tags" % len(tags)
    return reading


# A network with one client has one build. A network with five has five, and
# the quantum position of the whole is whatever its clients hold between them
# weighted by the share of the network each one carries. Reading Ethereum
# against go-ethereum alone was wrong, because the endpoint answering may be
# any of them and the schemes each client ships are not the same.
CLIENTS = {
    "ethereum": {
        "geth": "ethereum/go-ethereum",
        "nethermind": "NethermindEth/nethermind",
        "erigon": "erigontech/erigon",
        "reth": "paradigmxyz/reth",
        "besu": "hyperledger/besu",
    },
    "cosmos": {"gaia": "cosmos/gaia"},
    "polkadot": {"polkadot": "paritytech/polkadot-sdk"},
}


def client_of(cid, raw):
    """Which implementation answered, out of the string it answered with.

    The name comes before the version in every client this index reads, so it
    is taken from the front of the answer and matched against the clients the
    network is known to have. An answer naming none of them is recorded as
    unknown rather than guessed at, because guessing here would put a scheme
    from one codebase against a build from another.
    """
    table = CLIENTS.get(cid)
    if not table:
        return None, None
    low = str(raw or "").lower()
    for name, repo in table.items():
        if name in low:
            return name, repo
    return "unknown", None
