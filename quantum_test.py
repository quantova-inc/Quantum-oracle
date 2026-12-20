# -*- coding: utf-8 -*-
# GLERX quantum readiness oracle. glerx.com
import json, re, subprocess, sys, time
import quantum_confirm as CONF
import quantum_layers as QL

PASS, FAIL = [], []


def check(name, got, want, note=""):
    ok = got == want
    (PASS if ok else FAIL).append((name, got, want, note))
    print("  %-4s %-54s got %-14s want %s" % (
        "ok" if ok else "FAIL", name[:54], str(got)[:14], str(want)[:14]))
    return ok


# ----- the confirmation filter, offline and deterministic -----------------

CONFIRM_CASES = [
    # name, path, scheme, content, expected ground
    ("falcon named by the file", "crypto/falconWrapper.go", "falcon",
     "package crypto", "path"),
    ("falcon named with an underscore", "crypto/falcon_wrapper.go", "falcon",
     "package crypto", "path"),
    ("dilithium named by the directory", "crypto/pq/dilithium/sign.go",
     "dilithium", "package x", "path"),
    ("ml-dsa inside a camel identifier", "x/MLDSAVerify.go", "ml-dsa",
     "package x", "path"),
    ("a declared dependency", "go.mod", "falcon",
     "require github.com/algorand/falcon v0.1.0", "dependency"),
    ("a constant beside signature work", "crypto/merklesignature/const.go",
     "falcon", "const FalconSeedSize = 48 // signature key", "code"),
    ("a snake case call beside crypto", "crypto/x.go", "dilithium",
     "dilithium_sign(msg) /* signature */", "code"),
    # the cases that decide whether this index is honest
    ("lms must not match the word realms", "agreement/demux.go", "lms",
     "func realms() { return nil }", None),
    ("lms must not match a file called realms", "p2p/realms.go", "lms",
     "var realms = 3 // peer key", None),
    ("bike must not match the word bike", "docs/notes.md", "bike",
     "he rode his bike to the signature ceremony", None),
    ("falcon in prose with no crypto near it", "readme.md", "falcon",
     "a falcon flew past the window", None),
    ("hqc must not match a random identifier", "net/hqcache.go", "hqc",
     "var hqcache = map[string]int{} // key", None),
    ("a roadmap is not evidence at all", "docs/roadmap.md", "kyber",
     "// we may adopt kyber for key encapsulation later", None),
    ("a comment inside real code is still talk", "crypto/sig.go", "kyber",
     "// we may adopt kyber for key encapsulation later", "comment"),
    # the three severe findings from the false positive audit
    ("a vendored library is not our code",
     "vendor/github.com/cloudflare/circl/sign/dilithium/mode2/dilithium.go",
     "dilithium", "package dilithium", None),
    ("a known answer test fixture is not an implementation",
     "testdata/kat/dilithium2.rsp", "dilithium", "x", None),
    ("a fuzzing corpus is noise by design",
     "fuzz/corpus/dilithium/seed1.json", "dilithium", "x", None),
    ("the dedis kyber library is classical and must not count",
     "go.mod", "kyber", "require go.dedis.ch/kyber/v3 v3.1.0", None),
    ("npm falcon is a rest framework",
     "package.json", "falcon", '"falcon": "^3.1.0"', None),
    ("a recognised implementation does count",
     "go.mod", "falcon", "require github.com/algorand/falcon v0.1.0", "dependency"),
    # the false negative audit, every one proven against real chain source
    ("a scheme welded to its parameter set", "crates/sui-crypto/src/multisig.rs",
     "ml-dsa", "pub struct MlDsa65PublicKey {} // signature verify", "code"),
    ("kyber is five characters and must still match a path",
     "crypto/kyber768.c", "kyber", "x", "path"),
    ("and inside a directory", "crypto/kyber768/kem.c", "kyber", "x", "path"),
    ("a separated public key is cryptographic context", "crypto/sign.go",
     "ml-dsa", "k := mldsa65.GenerateKey() // public key", "code"),
    ("but a compound word is still one word",
     "dex/kyberSwapRouter.ts", "kyber", "export class KyberSwapRouter {}", None),
    ("a long name inside a directory", "crypto/leansphincs/leansphincs.go",
     "sphincs", "package x", "path"),
    ("a long name inside a filename", "crypto/pq/dilithium_impl.go",
     "dilithium", "package x", "path"),
    ("falcon inside a wrapper filename", "crypto/falconWrapper.go", "falcon",
     "package crypto", "path"),
    ("kyber must not match kyberswap", "dex/kyberswap/router.go", "kyber",
     "package router", None),
    ("hqc must not match a cache", "net/hqcache.go", "hqc",
     "var hqcache = map[string]int{}", None),
    ("snake case ml_dsa in use", "crates/qtv-daemon/src/genesis.rs", "ml-dsa",
     "use qtv_crypto::ml_dsa::sign; // signature", "code"),
    ("snake case slh_dsa in use", "crates/qtv-node/src/keys.rs", "slh-dsa",
     "let k = slh_dsa::keypair(); // public key", "code"),
    ("snake case in a path", "crates/ml_dsa/src/lib.rs", "ml-dsa",
     "x", "path"),
    ("snake case kyber", "net/handshake.rs", "ml-kem",
     "let s = ml_kem::encapsulate(pk); // key", "code"),
]


def test_confirm():
    print("confirmation filter, offline")
    for name, path, scheme, content, want in CONFIRM_CASES:
        r = CONF.confirm(path, scheme, content)
        check(name, r["ground"] if r else None, want)


# ----- the scoring model --------------------------------------------------

def test_score():
    print("")
    print("scoring model")
    everything = dict((l["id"], {"stage": QL.TOP}) for l in QL.LAYERS)
    check("every layer on by default scores 100", QL.score(everything)[0], 100.0)
    nothing = dict((l["id"], {"stage": 0}) for l in QL.LAYERS)
    check("nothing anywhere scores 0", QL.score(nothing)[0], 0.0)
    na = dict((l["id"], {"stage": QL.TOP}) for l in QL.LAYERS)
    na["da"] = {"n/a": True}
    s, outof = QL.score(na)
    check("a layer that does not apply is removed from the total", outof,
          float(QL.TOTAL_WEIGHT - QL.LAYER_BY_ID["da"]["weight"]))
    check("and does not cost the chain anything", s, 100.0)
    check("weights sum to one hundred", QL.TOTAL_WEIGHT, 100)
    # the ladder must never let a merged pull request outrank a live release
    merged = QL.stage_from_evidence([{"kind": "merged"}])
    live = QL.stage_from_evidence([{"kind": "release"}])
    check("a live release outranks a merged change", live > merged, True)
    onlytalk = QL.stage_from_evidence([{"kind": "issue"}])
    check("an issue alone stays at research", onlytalk, 1)
    mixed = QL.stage_from_evidence([{"kind": "issue"}, {"kind": "release"}])
    check("the furthest evidence wins over the nearest", mixed, 5)


# ----- the live stack, online --------------------------------------------

def gh(path):
    r = subprocess.run(["gh", "api", path], capture_output=True, text=True,
                       timeout=90)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip()[:160])
    return json.loads(r.stdout)


def test_constructions():
    """Resistance by shape, and the limits on claiming it."""
    print("")
    print("resistance by construction")
    import quantum_layers as Q
    check("a hash based proof system is recorded", "stark" in Q.PQ_CONSTRUCTIONS, True)
    check("and its low degree test", "fri" in Q.PQ_CONSTRUCTIONS, True)
    # the rule that stops a hash inflating every layer at once
    check("sha3 counts only toward hash strength",
          Q.CONSTRUCTION_LAYERS.get("sha3"), ["hash"])
    check("keccak counts only toward hash strength",
          Q.CONSTRUCTION_LAYERS.get("keccak"), ["hash"])
    check("a stark counts toward proofs, never accounts",
          "accounts" in Q.CONSTRUCTION_LAYERS.get("stark", []), False)
    check("and does count toward proofs",
          "proofs" in Q.CONSTRUCTION_LAYERS.get("stark", []), True)
    # a proof system that also names a pairing is not resistant
    check("a pairing contradicts a stark claim",
          "bn254" in Q.PQ_CONSTRUCTIONS["stark"]["contradicted_by"], True)
    check("and contradicts a fri claim",
          "kzg" in Q.PQ_CONSTRUCTIONS["fri"]["contradicted_by"], True)


def test_hash():
    """Hash strength is measured, and measured only where it decides something."""
    print("")
    print("hash strength")
    import quantum_hash as H
    btc = H.weakest(H.found("uint160 h = Hash160(pk); ripemd160(sha256(x))",
                            "src/address/key_io.cpp"))
    check("bitcoin addresses carry 160 bit preimage strength",
          btc["preimage"], 160)
    check("which is NIST category 1", btc["category"], 1)
    check("and clears the post quantum floor", btc["holds"], True)
    check("while its collision strength is 80 bits", btc["collision"], 80)
    check("so it is not at the category 5 bar", btc["strong"], False)
    eth = H.weakest(H.found("d := crypto.Keccak256(x)", "crypto/crypto.go"))
    check("keccak256 carries 256 bit preimage strength", eth["preimage"], 256)
    check("at category 5", eth["category"], 5)
    check("which is the strongest bar", eth["strong"], True)
    # FIPS 203 requires SHAKE128 inside ML-KEM, so a chain adopting the
    # standard must never be marked weak for having done so.
    shake = H.weakest(H.found("shake128_absorb(ctx)", "crypto/sha3.go"))
    check("shake128 clears the floor rather than failing", shake["holds"], True)
    # the two false positives that nearly shipped
    check("a test file is not consensus code",
          H.in_consensus_path("crypto/secp256k1/libsecp256k1/src/tests.c"), False)
    check("nor is a vendored library",
          H.in_consensus_path("vendor/lib/md5.c"), False)
    check("nor a download checksum script",
          H.in_consensus_path("scripts/checksum.sh"), False)
    param = H.found("static void test_sha256_eq(const secp256k1_sha256 *sha1,",
                    "crypto/x.go")
    check("a parameter named sha1 is not the sha1 algorithm",
          "sha1" in param, False)
    check("but sha1 actually called is",
          "sha1" in H.found("h := sha1.Sum(d)", "crypto/x.go"), True)


def test_exposure():
    """When keys become visible, read from use rather than from presence."""
    print("")
    print("key exposure")
    import quantum_exposure as E
    btc_addr = E.read_file("src/key_io.cpp", "CScriptID(Hash160(pubkey))")
    check("a hashed address is seen", btc_addr.get("hashed"), True)
    btc_msg = E.read_file("src/key.cpp",
                          "secp256k1_ecdsa_recover // signmessage support")
    check("recovery off the transaction path does not count as exposure",
          btc_msg.get("recoverable"), None)
    eth_tx = E.read_file("core/types/transaction_signing.go",
                         "pub, err := crypto.Ecrecover(h, sig)")
    check("recovery on the transaction path does", eth_tx.get("recoverable"), True)
    v_btc = E.verdict({"hashed": True})
    check("bitcoin reads as hashed until spend", v_btc["state"], "hashed until spend")
    v_eth = E.verdict({"recoverable": True, "hashed": True})
    check("ethereum reads as recoverable despite a hashed address",
          v_eth["state"], "recoverable")
    check("and carries no window", v_eth["window"], "none for anyone who has spent")
    v_pq = E.verdict({}, pq_accounts=True)
    check("a post quantum account has nothing to expose", v_pq["stage"], 6)


def test_gates():
    """The gate must withhold rather than publish a figure it cannot stand behind."""
    print("")
    print("publication gate")
    import quantum_gate as G
    unread = {"chain": "x", "name": "X", "tier": "mainnet", "running_commit": None,
              "evidence": [], "rejected": 0}
    ok, _ = G.check(unread)
    check("a chain that was never read is withheld", ok, False)
    noplace = {"chain": "x", "name": "X", "tier": "none",
               "running_commit": "a" * 40, "evidence": [{"blob": "b", "url": "u"}],
               "rejected": 1, "code_score": 0}
    ok2, _ = G.check(noplace)
    check("a chain with no reachable network is withheld", ok2, False)
    btc = {"chain": "bitcoin", "name": "Bitcoin", "tier": "mainnet",
           "running_commit": "a" * 40, "rejected": 3, "code_score": 0,
           "evidence": [{"blob": "b", "url": "u", "schemes": ["ml-dsa"],
                         "ground": "path"}]}
    ok3, res = G.check(btc)
    check("a post quantum claim on bitcoin stops the run", ok3, False)
    good = {"chain": "x", "name": "X", "tier": "mainnet",
            "running_commit": "a" * 40, "rejected": 2, "code_score": 10,
            "evidence": [{"blob": "b" * 40, "url": "u", "commit": "a" * 40,
                          "schemes": ["ml-dsa"], "ground": "path"}],
            "crypto_repos": [{"files": 3, "pinned": True}],
            "sdk_ceiling": 0.8, "sdk_unknown": False,
            "crosscheck": {"checked": 1, "agree": 1, "disagree": 0,
                           "unreachable": 0, "hash_mismatches": 0}}
    ok4, _ = G.check(good)
    check("a complete reading is published", ok4, True)
    # every attack the integrity audit landed, now held
    check("a cross check that never ran is not agreement",
          G.check(dict(good, crosscheck=None))[0], False)
    check("a cross check that errored is not agreement",
          G.check(dict(good, crosscheck={"error": "rate limited"}))[0], False)
    check("a blob that is not a git hash is refused",
          G.check(dict(good, evidence=[dict(good["evidence"][0],
                                            blob="not-a-hash")]))[0], False)
    check("git's empty blob means the file was never read",
          G.check(dict(good, evidence=[dict(
              good["evidence"][0],
              blob="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")]))[0], False)
    check("evidence naming no commit resolves nowhere",
          G.check(dict(good, evidence=[{"blob": "b" * 40, "url": "u",
                                        "schemes": ["ml-dsa"],
                                        "ground": "path"}]))[0], False)
    check("an age with no carried flag would print as fresh",
          G.check(dict(good, stale_hours=160))[0], False)
    check("half the findings cross checked is not all of them",
          G.check(dict(good, evidence=[dict(good["evidence"][0])
                                       for _ in range(4)]))[0], False)
    check("receipts the second reader could not fetch",
          G.check(dict(good, crosscheck=dict(good["crosscheck"],
                                             unreachable=3)))[0], False)
    # the failure a public service meets on every pass
    check("a throttled read is a partial read and is withheld",
          G.check(dict(good, degraded="the organisation listing could not be "
                                      "read, which is almost always a rate "
                                      "limit"))[0], False)
    check("an unread signing kit is withheld, not given a free pass",
          G.check(dict(good, sdk_unknown=True))[0], False)


def test_live():
    print("")
    print("live stack, asking the real networks")
    import quantum_live as LIVE
    answered = 0
    for cid in sorted(LIVE.CHAINS):
        try:
            r = LIVE.running(cid)
        except Exception:
            r = {"ok": False}
        if r.get("ok"):
            answered += 1
    check("most networks answer when asked what they run", answered >= 8, True,
          "%d of %d answered" % (answered, len(LIVE.CHAINS)))

    alg = LIVE.running("algorand")
    check("algorand hands over a commit", bool(alg.get("commit")), True,
          str(alg.get("commit"))[:12])
    if alg.get("commit"):
        try:
            cm = gh("repos/algorand/go-algorand/commits/%s" % alg["commit"])
            check("that commit resolves in the public repository",
                  bool(cm.get("sha")), True, cm.get("sha", "")[:12])
            f = gh("repos/algorand/go-algorand/contents/crypto/falconWrapper.go"
                   "?ref=%s" % cm["sha"])
            check("falcon is present in the build mainnet runs",
                  bool(f.get("sha")), True, "blob " + f.get("sha", "")[:10])
            txt = CONF.decode(f)
            check("and the file is readable so it can be confirmed",
                  bool(txt and len(txt) > 200), True,
                  "%d bytes" % len(txt or ""))
            r = CONF.confirm("crypto/falconWrapper.go", "falcon", txt)
            check("and confirmation accepts it", bool(r), True,
                  r["ground"] if r else "none")
        except Exception as e:
            check("algorand live chain of proof", "error " + str(e)[:40], "ok")

    # Bitcoin is the negative control. It has no post quantum signature scheme
    # on mainnet. An oracle that ever reports one is wrong and must be stopped.
    try:
        res = gh("search/code?q=dilithium+repo:bitcoin/bitcoin")
        n = res.get("total_count", 0)
        check("bitcoin core ships no lattice signature scheme", n, 0,
              "%d hits" % n)
    except Exception as e:
        check("bitcoin negative control", "error " + str(e)[:40], "ok")


def test_probe():
    print("")
    print("operator cross checking")
    import quantum_probe as P
    import quantum_live as LIVE

    def pick(ans):
        raw = LIVE._pick(None, ans)
        v, c = LIVE._split(raw)
        return v, c, raw

    r = P.ask_all("xrpl", pick)
    check("more than one operator is asked", r["asked"] >= 2, True,
          "%d asked" % r["asked"])
    check("and more than one answers", r["answered"] >= 2, True,
          "%d answered" % r["answered"])
    # a version the project never released has to be thrown out
    tags = [t["name"] for t in gh("repos/ethereum/go-ethereum/tags?per_page=100")]
    check("released tags are readable", len(tags) > 20, True,
          "%d tags" % len(tags))
    check("a real geth version is accepted", P.released(tags, "1.17.11"), True)
    check("an invented geth version is refused", P.released(tags, "10.0.0"), False)
    check("another invented version is refused", P.released(tags, "99.1.0"), False)
    n, repo = P.client_of("ethereum", "Nethermind/v1.31.11/linux-x64")
    check("the client that answered is identified", n, "nethermind")
    n2, _ = P.client_of("ethereum", "mystery/v3")
    check("an unknown client is not guessed at", n2, "unknown")

    # The standard name and the searched name must stay joined all the way to
    # confirmation. If this fails, falcon disappears from the index again.
    pairs = [("falcon", "fn-dsa"), ("sphincs", "slh-dsa"),
             ("dilithium", "ml-dsa"), ("kyber", "ml-kem")]
    for searched, standard in pairs:
        check("%s maps to %s" % (searched, standard),
              QL.ALIAS_TO_PRIMITIVE.get(searched), standard)


def main():
    t0 = time.time()
    online = "--offline" not in sys.argv
    test_confirm()
    test_score()
    test_constructions()
    test_hash()
    test_exposure()
    test_gates()
    if online:
        try:
            test_live()
            test_probe()
        except Exception as e:
            print("  online cases could not run, %s" % str(e)[:120])
    print("")
    print("%d passed, %d failed, %.1fs" % (len(PASS), len(FAIL), time.time() - t0))
    if FAIL:
        print("")
        print("failures")
        for name, got, want, note in FAIL:
            print("  %-54s got %s want %s %s" % (name[:54], got, want, note))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
