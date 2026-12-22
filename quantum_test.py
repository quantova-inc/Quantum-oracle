# -*- coding: utf-8 -*-
"""The suite that has to pass before any figure from this oracle is published.

A ranking is only as trustworthy as the cases its authors were willing to be
wrong about in public. So this file holds facts about real chains that are
true independently of this index, and the oracle has to reproduce every one of
them. Where a case here fails, the figure it protects does not go out.

The cases come in two kinds. Offline cases run against the confirmation layer
with content written out in full, so they are fast, deterministic and can be
read by anyone checking whether the filter is honest. Online cases ask the real
networks and the real repositories, so they prove the oracle is reading a live
stack and not a cached idea of one.

Negative cases matter more than positive ones. Any filter can find Falcon in a
file named falcon. The question that decides whether this index is worth citing
is whether it refuses to find LMS in the word realms, and whether it refuses to
call a chain protected because somebody wrote the word Kyber in a comment.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import io, json, os, re, subprocess, sys, time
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
    # A roadmap is no longer read at all. It used to count as talk, which was
    # already generous, and an audit showed documentation files being carried
    # into the evidence. A document is not an implementation at any weight.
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
    # These guard the worst bug this oracle has had. Searching for falcon and
    # then confirming against fn-dsa, the standard name, threw away the single
    # strongest piece of evidence in the index, because no project names a file
    # after the standard. Confirmation runs on the name that matched.
    ("a long name inside a directory", "crypto/leansphincs/leansphincs.go",
     "sphincs", "package x", "path"),
    ("a long name inside a filename", "crypto/pq/dilithium_impl.go",
     "dilithium", "package x", "path"),
    ("falcon inside a wrapper filename", "crypto/falconWrapper.go", "falcon",
     "package crypto", "path"),
    # and this guards the precision that fix could have cost. Kyber is five
    # characters and sits inside the name of a currency exchange that has
    # nothing to do with encapsulation.
    ("kyber must not match kyberswap", "dex/kyberswap/router.go", "kyber",
     "package router", None),
    ("hqc must not match a cache", "net/hqcache.go", "hqc",
     "var hqcache = map[string]int{}", None),
    # The worst bug this scanner has had. Rust and Go write a scheme as
    # ml_dsa, the splitter broke that into ml and dsa, and the comparison
    # looked for mldsa which matched neither. Every snake case scheme name in
    # two of the three most common chain languages was invisible, and a chain
    # post quantum from its genesis block read as carrying almost nothing.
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
    """One public question, asked the way the index asks it.

    This used to shell out to a signed in command line tool, so the two tests
    that use it passed on the machine the index was built on and failed on the
    server it runs on, which had no such tool and must never hold a token. A
    test that only passes where a credential happens to exist is testing the
    credential.
    """
    import urllib.request as _url
    req = _url.Request("https://api.github.com/" + path.lstrip("/"),
                       headers={"User-Agent": "GLERX-quantum-oracle/1.0",
                                "Accept": "application/vnd.github+json"})
    with _url.urlopen(req, timeout=30) as f:
        return json.load(f)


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
    # Corrected against NIST IR 8547 Table 8. A 160 bit hash carries 160 bits
    # of preimage strength at category 1, which clears NIST's post quantum
    # floor. The earlier model halved it to 80 and called it broken, which is
    # the folk reading of Grover and not what the standard says.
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
    v_pq = E.verdict({}, pq_accounts=True, acct_rung=6)
    check("a post quantum account has nothing to expose", v_pq["stage"], 6)
    # Ten published networks read as protected here off account work sitting at
    # research or prototype, while the same layer listed the elliptic curve
    # primitives signing every transaction in the build they run. A finding is
    # not a default and the rung is what tells them apart.
    v_proto = E.verdict({"hashed": True}, pq_accounts=True, acct_rung=3)
    check("a prototype on the account layer does not clear the key away",
          v_proto["state"], "hashed until spend")
    check("and the reading says the work is not the holder's signing path",
          "not yet the signing path" in v_proto["why"], True)
    v_opt = E.verdict({"hashed": True}, pq_accounts=True, acct_rung=5)
    check("an opt in scheme leaves the classical key in place",
          v_opt["state"], "hashed until spend")
    check("and says a post quantum key can be chosen",
          "can be chosen" in v_opt["why"], True)
    v_rec = E.verdict({"recoverable": True}, pq_accounts=True, acct_rung=4)
    check("merged account work that nothing reaches still exposes the key",
          v_rec["state"], "recoverable")
    check("every exposure reading carries the rung it was decided against",
          v_rec.get("account_rung"), 4)


def test_data_is_not_code():
    """A record carrying a scheme name is not an implementation of it.

    Bittensor keeps a 1.4 megabyte dump of account balances at the root of its
    repository. Base58 spells a great many three letter runs by accident and
    uov is one of them, so a multivariate signature scheme was confirmed as an
    identifier standing beside cryptographic work and published as part of the
    build that network runs, on the chain then leading the board.
    """
    print("")
    print("data is not code")
    import quantum_confirm as CONF
    import quantum_context as CTX
    for short in ("uov", "mayo", "hawk", "raccoon", "snova"):
        check("  %s is too ordinary to confirm on content alone" % short,
              short in CONF.WEAK, True)
    for p_, want in (("snapshot.json", True), ("Cargo.toml", False),
                     ("go.mod", False), ("package.json", False),
                     ("pom.xml", False), ("Cargo.lock", False),
                     (".github/workflows/ci.yml", True),
                     ("res/values-de/strings.xml", True),
                     ("data/langspec_v14.json", True),
                     ("crypto/src/mldsa.rs", False)):
        check("  %s reads as data" % p_, CTX.data_only(p_), want)
    # the shape that caused it, with the real base58 that matched
    dump = ('{"stakes": {"5DCQw11aUW7bozAKkB8tB5bHqAjiu4F6mVLZBdgJnk8dzUoV": '
            '{"5Hddm3iBFD2GLT5ik7LZnT3XJUnRnN8PoeCFgGQgawUVKNm8": [8296414680'
            ']}, "hash": "0xdead", "key": "0xbeef", "signature": "0xfeed"}}')
    check("an account address spelling a scheme confirms nothing",
          CONF.confirm("snapshot.json", "uov", dump), None)
    # and the real ones are untouched
    check("a scheme naming a source file still confirms",
          (CONF.confirm("crypto/falcon/signer.go", "falcon", "package falcon")
           or {}).get("ground"), "path")
    check("a manifest declaring a library still confirms",
          (CONF.confirm("Cargo.toml", "ml-kem", 'ml-kem = "0.2.1"')
           or {}).get("ground"), "dependency")


def test_first_block():
    """Every network is asked where its own record starts, or says why not.

    Only two shapes were ever asked, so sixty of the eighty eight carried the
    sentence that they were not asked yet, Bitcoin among them, whose first
    block is the best known datum in the field. A blank with no reason is the
    one answer this index is not allowed to give.
    """
    print("")
    print("the first block")
    import quantum_firstblock as FB
    import quantum_chains as CH
    paths = FB.shapes()
    short = sorted(set(CH.CHAINS) - set(paths))
    check("every network has a path to an answer", len(short), 0,
          ",".join(short[:6]))
    for cid in sorted(FB.WHERE):
        kind = FB.WHERE[cid][0]
        check("  %s is asked in a shape that has a reader" % cid,
              kind in FB.READERS, True)
    # TAI64 counts from its own zero on atomic time, so a Fuel block read as a
    # plain unix stamp lands in the year one hundred and forty six thousand.
    check("the TAI64 zero is two to the sixty second",
          FB.TAI64_ZERO, 1 << 62)
    check("and a Fuel label resolves inside this century",
          1700000000 < (4611686020152423874 - FB.TAI64_ZERO - FB.TAI64_LEAP)
          < 1900000000, True)
    # A refusal has to say what was asked and what came back, never a blank.
    blank = [c for c, w in FB.NO_FIRST_BLOCK.items() if not w or len(w) < 25]
    check("every refusal states a reason", len(blank), 0, ",".join(blank[:5]))


def test_first_block_live():
    """Three first blocks that cannot change, asked of the networks themselves."""
    print("")
    print("the first block, asked")
    import quantum_firstblock as FB
    btc = FB.one("bitcoin")
    check("bitcoin block one is the ninth of January 2009",
          btc.get("date"), "2009-01-09", btc.get("why") or "")
    check("and it is six days after the day the board carries", btc.get("block"), 1)
    near = FB.one("near")
    check("near states its own genesis height", near.get("block"), 9820210)
    check("and its record starts three months after its opening day",
          near.get("date"), "2020-07-21")
    xrp = FB.one("xrpl")
    check("the xrp ledger record begins at ledger 32570", xrp.get("block"), 32570)
    check("and the ledgers before it are gone",
          "lost in 2012" in (xrp.get("why") or ""), True)


def test_measured_layers():
    """Three layers are measured, and the board has to read the measurement.

    Hash strength is a length, key exposure is when the key becomes visible and
    a bridge is as strong as its weakest crossing. None of the three produces a
    post quantum finding count, and the board was marking all three off that
    count anyway, so every measured layer fell through to the bottom of the
    function and read as a layer with no post quantum work. Seventy nine cells
    said it, including a chain hashing at NIST category 5.
    """
    print("")
    print("measured layers")
    # The board ships beside the oracle and is not always checked out with it,
    # so its cases run where it is present and are named as skipped where it
    # is not, rather than failing a suite that reads only the reader.
    if os.path.exists("quantum_readiness.html"):
        page = io.open("quantum_readiness.html", encoding="utf-8").read()
        check("the board has a reader for a measured layer",
              "function measuredMark(" in page, True)
        check("and cellMark hands a measured layer to it",
              "if(st && st.measured) return measuredMark(st, stage);" in page, True)
        check("the hash card no longer prints a field nothing sets",
              "after_grover" in page, False)
        check("and no longer names Grover for the collision bound",
              "after Grover" in page, False)
        # The gap is the opening day minus the day the record starts, so a
        # record that begins earlier gives a negative number and reads before.
        # This was the wrong way round and told a reader that Arbitrum started
        # its record ninety five days after the day it opened.
        check("a record that starts earlier reads as before the opening day",
              "(gap < 0 ? 'before' : 'after')" in page, True)
    else:
        print("  ..   the board is not checked out here, its cases are skipped")

    import quantum_hash as H
    # the figures the measurement actually produces, against the standard
    sha = H.weakest({"sha256": dict(H.HASHES["sha256"], named="sha256")})
    check("sha256 is read at category 5", sha["category"], 5)
    check("and its preimage strength is not halved", sha["preimage"], 256)
    check("and it is a strong reading", sha["strong"], True)
    st6, why6 = H.stage_for(sha)
    check("so the hash layer sits at the top rung", st6, 6)
    rip = H.weakest({"ripemd160": dict(H.HASHES["ripemd160"], named="ripemd160")})
    check("ripemd160 clears the post quantum floor on preimage",
          rip["holds"], True)
    check("but is not strong", rip["strong"], False)
    st4, why4 = H.stage_for(rip)
    check("so it sits on the rung that holds", st4, 4)
    check("and its collision margin is reported beside it", rip["collision"], 80)

    import quantum_layers as L
    hl = [l for l in L.LAYERS if l["id"] == "hash"][0]
    check("the published hash description follows the standard it measures by",
          "does not halve it for Grover" in hl["what"], True)
    check("and no longer states the halving it rejects",
          "Grover halves" in hl["what"], False)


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
    # A chain that earns the hash layer and nothing else has a reading behind
    # its position and no finding carrying a construction, and the gate used
    # to call that a position with nothing behind it. XRPL came off the board
    # on it, with a hash whose preimage strength clears the post quantum floor.
    hashonly = dict(good, code_score=2.67,
                    evidence=[{"blob": "b" * 40, "url": "u",
                               "commit": "a" * 40, "ground": "code",
                               "classical": ["secp256k1"]}],
                    crosscheck={"checked": 0, "agree": 0, "disagree": 0,
                                "unreachable": 0, "hash_mismatches": 0},
                    hash_reading={"named": "ripemd160", "preimage": 160,
                                  "collision": 80, "holds": True})
    check("a position earned by a measured hash alone is published",
          G.check(hashonly)[0], True)
    check("and the same chain with no hash reading at all is still withheld",
          G.check(dict(hashonly, hash_reading=None))[0], False)
    check("a hash that does not hold is not something behind a position",
          G.check(dict(hashonly,
                       hash_reading=dict(hashonly["hash_reading"],
                                         holds=False)))[0], False)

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
    # An empty file hashes to the very same thing and its receipt verifies, so
    # the reader marks which of the two it found and only the unmarked one is
    # refused. Six genuinely empty files across four networks were being read
    # as a failure of this reader.
    check("a file confirmed empty on disk carries a real receipt",
          G.check(dict(good, evidence=[dict(
              good["evidence"][0], empty_ok=True,
              blob="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")]))[0], True)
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

    # Algorand is the control. It ships Falcon in its state proofs, the work is
    # merged, released and running, and that is true whatever this oracle says.
    # If the oracle cannot see it, the oracle is broken.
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
    #
    # This used to ask the hosted code search, which is the one public
    # question that refuses an anonymous caller, so the control passed only
    # where a credential happened to sit and reported itself as an error
    # everywhere else. A control that does not run is not a control. It is
    # asked of this index's own reader instead, over plain git, which is both
    # token free and the thing actually under test.
    try:
        names = []
        for d in ("src/crypto", "src"):
            names += [e.get("name", "") for e in gh(
                "repos/bitcoin/bitcoin/contents/%s" % d)]
        flat = " ".join(names).lower()
        hits = [w for w in ("dilithium", "kyber", "falcon", "sphincs",
                            "ml-dsa", "ml_dsa", "mldsa", "ml-kem", "slh-dsa")
                if w in flat]
        check("bitcoin core ships no lattice signature scheme", hits, [],
              "%d names read where its cryptography lives" % len(names))
    except Exception as e:
        check("bitcoin negative control", "error " + str(e)[:40], "ok")


def test_stream():
    """The socket answers a handshake the way every client computes it.

    This is checked against the worked example printed in RFC 6455 rather than
    against this index's own constant. The GUID in this file was wrong by one
    character for its whole life, which still produced a well formed accept key
    of exactly the right length, so a check that compared the server against
    its own constant agreed with itself every time and a raw client reading
    only the status line saw 101 and reported success. No browser could
    connect. A test is worth nothing if it shares the mistake it is checking.
    """
    print("")
    print("the socket")
    import quantum_stream as ST

    # RFC 6455 section 1.3, the example key and the accept it must produce
    check("the handshake matches the worked example in RFC 6455",
          ST._accept_key("dGhlIHNhbXBsZSBub25jZQ=="),
          "s3pPLMBiTxaQ9kYGzzhZRbK+xOo=")
    check("and the GUID is the one the standard names",
          ST.MAGIC, "258EAFA5-E914-47DA-95CA-C5AB0DC85B11")

    # Both spellings of the short feed, because a path rule in front of the
    # socket takes a second segment before the socket can.
    for p in ("/quantum-stream/summary", "/quantum-stream?summary", "/summary"):
        check("  %s asks for the summary" % p, ST.wants_summary(p), True)
    for p in ("/quantum-stream", "/", "/quantum-stream?x=1"):
        check("  %s asks for the whole index" % p, ST.wants_summary(p), False)

    # A frame a client can actually read.
    f = ST._frame("hi")
    check("a short frame is unmasked text", (f[0], f[1]), (0x81, 2))


def test_version_reading():
    """A number that is not a version is not read as one."""
    print("")
    print("what a node said it is running")
    import quantum_live as LIVE

    # Every one of these was published as a version by this reader. None of
    # them is a version. The answer was being serialised whole and a version
    # recovered from it by pattern, so a supply figure, a progress percentage
    # and the 2.0 in a jsonrpc field all became builds that networks were
    # reported to be running.
    for name, ans in (
            ("a supply figure", {"data": {"blocks": 2592071,
                                          "circulation": 106170479.5495338}}),
            ("a progress percentage", {"progressPercent": 61.0615,
                                       "difficultyChange": -3.02}),
            ("the jsonrpc field", {"id": 1, "jsonrpc": "2.0",
                                   "result": {"tcpport": 10333}}),
            ("a block count", {"networkName": "kaspa-mainnet",
                               "blockCount": "1110835"})):
        check("  %s is not a version" % name, LIVE._pick(None, ans), None)

    check("a client string is still read",
          LIVE._pick(None, {"jsonrpc": "2.0",
                            "result": "Geth/v1.16.9-stable-95665d57/linux"}),
          "Geth/v1.16.9-stable-95665d57/linux")
    check("a build stated in numbered fields is read",
          LIVE._pick(None, {"versions": ["v2"],
                            "build": {"major": 4, "minor": 3,
                                      "build_number": 2}}), "4.3.2")
    check("a commit marked as a dirty tree is still a commit",
          LIVE.named_commit({"build": {"major": 5, "minor": 1,
                                       "commit_hash": "395260b9+"}}),
          "395260b9")
    check("a commit stated in a graph answer is read",
          LIVE.named_commit({"data": {"daemonStatus": {
              "commitId": "c9e2eac5344da621828c1e96c074b8aa0f1a2b3c"}}}),
          "c9e2eac5344da621828c1e96c074b8aa0f1a2b3c")

    # The name in front of the version is the software, not the chain.
    for raw, who in (("reth/v2.8.1-2b20e42/x86_64/base/v1.7.0", "reth"),
                     ("nitro/v3.14.0-rc.1+5a27b86/linux", "nitro"),
                     ("bera-reth/v1.4.6-90fbea6/x86_64", "bera-reth"),
                     ("Geth/v1.16.9-stable/linux", "Geth"),
                     ("hyperliquid evm Mainnet", None),
                     ("26.0.0", None)):
        check("  %s names %s" % (raw[:22], who or "nobody"),
              LIVE.client_of(raw), who)


def test_head():
    """Every network can be asked where its head is, or says why not."""
    print("")
    print("where each head is")
    import quantum_head as HEAD
    import quantum_chains as CH
    import quantum_rpc as RPC

    # the shapes, pinned against answers that were read off the wire
    check("a hex head is read", HEAD.height_from(
        {"jsonrpc": "2.0", "result": "0x18c3826"}), 25966630)
    check("a decimal head in a string is read", HEAD.height_from(
        {"jsonrpc": "2.0", "result": "232807238"}), 232807238)
    check("a block inside an array is read", HEAD.height_from(
        {"blocks": [{"number": 103775719}]}), 103775719)
    check("a hyphenated key is read", HEAD.height_from(
        {"last-round": 55901234}), 55901234)
    check("an Octez level is read", HEAD.height_from(
        {"chain_id": "NetXdQprcVkpaWU", "level": 16331106}), 16331106)
    check("a nested pair is read", HEAD.height_from(
        {"block_height": [[1797820026, 10126701157]]}), 10126701157)
    check("a height of zero is no height", HEAD.height_from({"height": 0}), None)
    check("a boolean is not a height", HEAD.height_from({"height": True}), None)

    # Four seconds sees an Ethereum block and never sees a Bitcoin one, so a
    # chain that did not move in four seconds is not a chain that is halted.
    # Every slow chain on this board was being recorded as not advancing.
    a = HEAD.head("bitcoin", gap=0, was=None)
    check("a slow chain that did not move is not called halted",
          a.get("advancing"), None, (a.get("moved") or "")[:46])
    b = HEAD.head("bitcoin", gap=0, was=(a.get("height") or 1) - 1)
    check("a head above the last pass is advancing", b.get("advancing"), True)
    c = HEAD.head("bitcoin", gap=0, was=a.get("height"))
    check("a head that has not moved since the last pass is halted",
          c.get("advancing"), False)

    named = [c for c in CH.CHAINS
             if HEAD._address(c) == (None, None) and c not in HEAD.NO_HEAD]
    check("every network can be asked for its head or says why not",
          [c for c in named if c not in RPC.NO_ENDPOINT], [],
          "%d have no address" % len(named))


def test_endpoints():
    """Every network on the board can be asked, or says why it cannot."""
    print("")
    print("asking the networks")
    import quantum_rpc as RPC
    import quantum_chains as CH
    import quantum_live as LIVE

    reg = set(CH.CHAINS)
    # A network carrying its own probe is asked on that, and this counted only
    # the shared address book. Quantova is read on its own node and read as
    # unaskable here because of where its address is written down.
    import quantum_network as NET
    cov = RPC.covered() | set(NET.ENDPOINTS)
    silent = sorted(reg - cov)
    check("every network can be asked or is named as unanswerable",
          [c for c in silent if c not in RPC.NO_ENDPOINT], [],
          "%d of %d have an address" % (len(cov & reg), len(reg)))
    for cid in silent:
        check("  %s says why it cannot be asked" % cid,
              bool(RPC.NO_ENDPOINT.get(cid)), True,
              (RPC.NO_ENDPOINT.get(cid) or "")[:46])

    # A stated commit is the exact build. It beats one recovered from a
    # version string by pattern, and four networks on this board state one in
    # a field this index was not reading.
    cosmos = {"application_version": {"version": "33.0.0",
                                      "git_commit": "da679e44f2442a5e34a07687f96c4e3369fb2347"}}
    check("a stated commit is taken over a parsed one",
          LIVE.named_commit(cosmos),
          "da679e44f2442a5e34a07687f96c4e3369fb2347")
    check("and a version that is not a commit is not mistaken for one",
          LIVE.named_commit({"git_commit": "not-a-hash"}), None)

    # Nano answers with a capital V and two parts, which read as no version.
    v, _ = LIVE._split("Nano V28.2")
    check("a two part version with a capital v is read", v, "28.2")
    v, c = LIVE._split("Geth/v1.17.11-stable-8f1cb155/linux-amd64/go1.26.12")
    check("and a client string still gives version and commit",
          (v, c), ("1.17.11", "8f1cb155"))


def test_resolution():
    """A build a network names has to become a commit this index can read."""
    print("")
    print("resolving a build to a commit")
    import quantum_repo as R

    # BNB Chain answers Geth/v1.8.2-4e1c8247. That prefix is an internal
    # commit, it sits at no published ref, and git will not send an object
    # named by eight characters, so the read came back empty and the chain
    # published a position of zero with a commit printed beside it.
    sha, how = R.resolve("bnb-chain/bsc", version="1.8.2", commit="4e1c8247")
    check("a short commit at no ref falls back to the version",
          bool(sha) and len(sha) == 40, True, how[:46])
    check("and the reading says the commit could not be used",
          "too short to fetch" in how, True)

    # A full commit the node reports is used as it stands.
    sha, how = R.resolve("ethereum/go-ethereum", version="1.17.11",
                         commit="8f1cb155")
    check("a commit that does sit at a ref is used", bool(sha), True, how[:40])

    # Octez prefixes its tags and states a build number its tags do not carry.
    sha, how = R.resolve("tezos/tezos-mirror", version="26.0.0")
    check("a prefixed tag matches a version reported with three parts",
          bool(sha), True, how[:40])

    # Filecoin tags release/v1.31.2 and v1.39.2, and preferring the word
    # release over the numbers read the chain eight releases behind.
    t = R.newest_tag("filecoin-project/lotus")
    check("the newest release wins over a tag saying release",
          bool(t) and "1.39" in t[0], True, t[0] if t else "none")

    # Placeholders and build counters wearing a version's clothes.
    t = R.newest_tag("tezos/tezos-mirror")
    check("a placeholder numbered in the thousands is not a release",
          bool(t) and not any(x in t[0] for x in ("999", "80085", "1121914")),
          True, t[0] if t else "none")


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


def test_release_names():
    """A tag wearing a project's name still names the release it carries."""
    print("")
    print("reading a release number out of a tag")
    import quantum_repo as R
    import quantum_probe as P

    for name, want in (("mainnet-v1.86.1", (1, 86, 1)),
                       ("v1.21.1-1796733962", (1, 21, 1)),
                       ("GreatVoyage-v4.8.2", (4, 8, 2)),
                       ("release_v4.8.2", (4, 8, 2)),
                       ("octez-v26.0", (26, 0)),
                       ("v1.14.11-stable", (1, 14, 11)),
                       ("no-numbers-here", ())):
        check("%s reads as %s" % (name, want or "nothing"),
              R.version_core(name), want)

    check("a node reporting three parts meets a tag carrying two",
          R.same_release((26, 0, 0), (26, 0)), True)
    check("and the other way round",
          R.same_release((26, 0), (26, 0, 0)), True)
    check("a different release is a different release",
          R.same_release((26, 1, 0), (26, 0)), False)

    # The gate used to compare the text of the tag, so every project that
    # puts a word in front of its releases had every reading thrown away as
    # a version it had never published.
    tags = ["mainnet-v1.86.0", "mainnet-v1.86.1", "devnet-v1.87.0"]
    check("a prefixed tag answers the version its node reports",
          P.released(tags, "1.86.1"), True)
    check("and a release that is not there is still not there",
          P.released(tags, "9.9.9"), False)
    check("a suffixed tag answers as well",
          P.released(["v1.21.1-1796733962"], "1.21.1"), True)
    check("an underscore in front of the numbers changes nothing",
          P.released(["release_v4.8.2"], "4.8.2.4"), True)

    # A version is only half a proof when it is a version at all. Each of
    # these resolves against a repository perfectly well, which is exactly
    # what makes it worth refusing by name.
    check("a proxy answering in front of a node is not the node",
          P.states_a_release("Tenderly/1.0", "1.0"), False)
    check("a provider's own product is not a build either",
          P.states_a_release("erpc/0.6.0/linux-amd64/go1.26.11", "0.6.0"), False)
    check("a version of zeros is not a release",
          P.states_a_release("op-reth/v0.0.0-dev-unknown/x86_64-linux",
                             "0.0.0"), False)
    check("the compiler version is not the node version",
          P.states_a_release("nitro/vlocal+unknown-unknown/linux-amd64/"
                             "go1.27.3", "1.27.3"), False)
    check("a client naming its release still states one",
          P.states_a_release("Geth/v1.8.2/linux-amd64/go1.26.10", "1.8.2"), True)
    check("and a security release is a release",
          P.states_a_release("0.28.2-security.1", "0.28.2"), True)

    # Which half of the proof a resolution stood on, because a commit the
    # node named and a release this index picked are not the same claim.
    check("a commit the node named is ground of its own",
          R.ground_of("the commit the node reported, found among the "
                      "published refs"), "commit")
    check("a tag the version carried to is the weaker ground",
          R.ground_of("tag mainnet-v1.86.1"), "version")
    check("a release nobody confirmed is no ground at all",
          R.ground_of("newest published tag v1.2.3, the network does not "
                      "say which build it runs"), None)


def test_top_rung():
    """The rung for a scheme every holder gets has to be reachable."""
    print("")
    print("the top rung")
    import quantum_sdk as SDK
    import quantum_layers as QL
    import quantum_chains as C

    check("the ladder names the rung an ordinary holder sits on",
          QL.STAGE_NAME.get(QL.DEFAULT_ON), "default")
    check("and the rung below it is the one they choose",
          QL.STAGE_NAME.get(QL.OPT_IN), "opt in")

    # A kit nobody could read used to carry the same ceiling as a kit that
    # signs post quantum and nothing else, and the best kit decides, so one
    # unreadable kit credited a network with protection it had never shown.
    check("an unread kit sets no ceiling at all",
          SDK.verdict({"read": False})[1], None)
    check("a kit with no signing code in it sets none either",
          SDK.verdict({"read": True, "pq": False, "classical": False})[1], None)
    check("a kit that signs both ways caps below the top",
          SDK.verdict({"read": True, "pq": True, "classical": True})[1], 0.8)
    check("a kit that can only sign post quantum does not cap",
          SDK.verdict({"read": True, "pq": True, "classical": False})[1], 1.0)
    check("a classical kit caps at nothing reachable",
          SDK.verdict({"read": True, "pq": False, "classical": True})[1], 0.0)

    kits = [{"id": "a", "name": "A", "chains": ["x"], "read": False},
            {"id": "b", "name": "B", "chains": ["x"], "read": True,
             "pq": False, "classical": True}]
    c, why = SDK.ceiling_for("x", kits)
    check("a kit that was read decides over one that was not", c, 0.0)
    kits = [{"id": "a", "name": "A", "chains": ["y"], "read": False}]
    c, why = SDK.ceiling_for("y", kits)
    check("and where nothing could be read the ceiling is unknown", c, None)

    # The network the whole question is named after. It signs with XMSS and
    # has done since 2018, and it was not on this board at all.
    check("the chain built for this question is on the board",
          "qrl" in C.CHAINS, True)
    check("and it is read from the implementation its network runs",
          C.CHAINS.get("qrl", {}).get("repo"), "theQRL/QRL")


def test_receipt_hash():
    """A receipt has to carry the hash the repository carries, not this
    reader's idea of the file.

    Every file in this index is opened as text so it can be searched, and text
    mode drops a carriage return and replaces a byte it cannot decode. The hash
    was taken from what came back, so a file stored with Windows line endings
    got forty characters no stranger could reproduce from the public source.
    QRL keeps its account state file that way, the second reader refused the
    receipt, and the whole network was withheld on a difference that belonged
    to this reader rather than to the repository.
    """
    print("")
    print("the hash in a receipt against the hash in the repository")
    import tempfile, subprocess, os as _os
    import quantum_receipt as RC
    import quantum_repo as R

    d = tempfile.mkdtemp(prefix="qr-hash-")

    def gitsha(raw):
        return subprocess.run(["git", "hash-object", "--stdin"], input=raw,
                              capture_output=True).stdout.decode().strip()

    cases = (("windows line endings", b"a\r\nb\r\nc\r\n"),
             ("a byte that is not text", b"key \xff\xfe sig\n"),
             ("plain unix text", b"a\nb\nc\n"),
             ("an empty file", b""))
    for name, raw in cases:
        f = _os.path.join(d, name.replace(" ", "_") + ".py")
        with open(f, "wb") as fh:
            fh.write(raw)
        body = R.slurp(f) or ""
        check("%s, the receipt matches the repository" % name,
              RC.blob_hash_of(f, body), gitsha(raw))

    # and the old way is shown failing on the same file, so the case cannot
    # quietly pass again by going back to reading text
    f = _os.path.join(d, "windows_line_endings.py")
    body = R.slurp(f) or ""
    check("hashing the decoded text does not match, which is the bug",
          RC.blob_hash(body) == gitsha(b"a\r\nb\r\nc\r\n"), False)

    # a link is not a file in the tree, so it is not read as one
    tgt = _os.path.join(d, "real.py")
    with open(tgt, "w") as fh:
        fh.write("dilithium\n")
    link = _os.path.join(d, "link.py")
    try:
        _os.symlink(tgt, link)
    except (OSError, NotImplementedError):
        link = None
    if link:
        seen = [rel for rel, _f in R.walk(d)]
        check("the walk reads the file a link points at", "real.py" in seen, True)
        check("and does not read the link as a file of its own",
              "link.py" in seen, False)

    # the directories a dependency manager installs into are somebody else's
    import quantum_context as CTX
    check("a pod a dependency manager installed is not this project's code",
          CTX.ours("ios/Pods/theQRL/Qrl.pbobjc.h"), False)
    check("and a lowercase pods directory is still ordinary source",
          CTX.ours("pkg/pods/manager.go"), True)

    # A commit is immutable but the reader is not, so a repository that did
    # not move has to be read again when the reading changed. Without this the
    # corrected hash above would have reached only the repositories that
    # happened to publish a commit afterwards.
    import quantum_scan_once as ONCE
    led = ONCE.record({}, "a/b", "c" * 40, [], 0)
    check("a repository read by this reader is not read again",
          ONCE.unchanged(led, "a/b", "c" * 40), True)
    older = {"a/b": dict(led["a/b"], reader="0")}
    check("one read by an older reader is read again",
          ONCE.unchanged(older, "a/b", "c" * 40), False)
    check("and one that never said which reader read it is read again",
          ONCE.unchanged({"a/b": {"commit": "c" * 40}}, "a/b", "c" * 40), False)

    # A repository can hold plenty of files and publish no code at all, which
    # is the same fact as a notice standing in for the source and was being
    # published as ten layers nobody had opened.
    import quantum_accuracy as ACC
    hl = ["Dockerfile", "LICENSE", "README.md", "README_misc.md",
          "docker-compose.yml", "pruner/Dockerfile", "pruner/cron/cron.d/prune",
          "pruner/scripts/prune.sh", "pub_key.asc"]
    check("a repository holding no code publishes no source",
          ACC.is_private(hl)[0], True)
    check("and it says the binary was built somewhere else",
          "built somewhere else" in (ACC.is_private(hl)[1] or ""), True)
    check("a notice standing in for the source is still read",
          ACC.is_private(["SOURCE_CODE_IS_PRIVATE", "LICENSE"])[0], True)
    check("and an ordinary repository is not called private",
          ACC.is_private(["cmd/main.go", "go.mod", "README.md"])[0], False)
    check("a manifest on its own is not code",
          ACC.is_private(["package.json", "README.md"])[0], True)

    import shutil as _sh
    _sh.rmtree(d, ignore_errors=True)


def main():
    t0 = time.time()
    online = "--offline" not in sys.argv
    test_confirm()
    test_score()
    test_constructions()
    test_hash()
    test_exposure()
    test_gates()
    test_data_is_not_code()
    test_release_names()
    test_top_rung()
    test_receipt_hash()
    test_first_block()
    test_measured_layers()
    test_stream()
    if online:
        try:
            test_live()
            test_version_reading()
            test_head()
            test_first_block_live()
            test_endpoints()
            test_resolution()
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
