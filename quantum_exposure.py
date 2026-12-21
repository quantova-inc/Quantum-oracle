# -*- coding: utf-8 -*-
"""When a chain's public keys become visible, which decides who can be robbed first.

Every signature scheme in use today falls to the same machine. What differs
between chains is how much warning their holders get, and that is decided by
when the public key appears on the ledger rather than by the scheme itself.

Three shapes, and they are not close to equivalent.

A chain that stores the public key in its account state exposes every holder
from the moment they are funded. There is no window. The keys are already
published and a machine that can break them can spend everything at once.

A chain that commits to a hash of the key and reveals the key only when the
holder first spends gives untouched funds a preimage problem to hide behind.
That is not permanent safety, and it ends the moment the holder transacts, but
it is the difference between losing everything and losing what has moved.

A chain whose signatures allow the public key to be recovered from them has
published the key of everyone who has ever transacted, whatever its addresses
look like. Ethereum works this way. The address is a hash, and it makes no
difference, because ecrecover hands the key back from any transaction that
account has ever signed.

That last case is the one trackers get wrong, because the address being a hash
looks like protection and is not. It is read here from the code that recovers
the key rather than from the code that makes the address.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
import re

# the key is handed back from a signature, so anyone who has spent is exposed
RECOVERABLE = re.compile(
    r"ecrecover|ec_recover|recover_public_key|recoverpubkey|recover_pubkey|"
    r"public_key_recover|recid|recovery_id|recovery_param|from_recoverable|"
    r"sigtopub|sig_to_pub|secp256k1_ecdsa_recover", re.I)

# the address commits to a hash of the key rather than to the key
HASHED_ADDR = re.compile(
    r"hash160|ripemd160\s*\(\s*sha256|pubkeyhash|pubkey_hash|public_key_hash|"
    r"addr_from_hash|hash_of_public|blake2b_256\s*\(\s*pub|"
    r"keccak256\s*\(\s*pub|sha256\s*\(\s*pub", re.I)

# the key itself is kept in state, so it is published at funding
STORED_KEY = re.compile(
    r"account\.public_key|accountpublickey|store_public_key|"
    r"pubkey\s*:\s*\[?u8|public_key\s*:\s*(vec|\[|bytes)|"
    r"authentication_key|auth_key|signer_public_key", re.I)

# where this question is decided
RELEVANT = re.compile(
    r"(^|/)(address|addr|account|key|keys|crypto|signature|sig|script|"
    r"idfmt|primitives|state|ledger|tx|transaction)[a-z0-9_]*(/|\.|$)", re.I)
IGNORE = re.compile(
    r"(^|/)(test|tests|testdata|fixture|mock|example|bench|docs?|vendor|"
    r"third_party|node_modules)(/|$)|_test\.[a-z]+$|(^|/)tests?[._-]", re.I)


def relevant(path):
    p = (path or "").lower()
    return bool(RELEVANT.search(p)) and not IGNORE.search(p)


# Recovery has to be on the path that validates a transaction before it means
# the chain exposes keys. Bitcoin carries secp256k1_ecdsa_recover for signing
# a message with an address, which is a wallet feature and touches no
# transaction. Ethereum recovers the sender of every transaction it processes,
# which is a different fact entirely. Reading the presence of the function and
# not where it is used put Bitcoin and Ethereum in the same state, and they
# are not in the same state.
TX_PATH = re.compile(
    r"(^|/)(core|types|transaction|tx|signer|signing|validation|verify|"
    r"consensus|state_transition|vm|evm|precompile|runtime)[a-z0-9_]*(/|\.|$)"
    r"|transaction_signing|tx_signing|sender|recover_sender", re.I)
# and the places it only ever means a wallet convenience
MSG_ONLY = re.compile(
    r"signmessage|sign_message|message_sign|verifymessage|personal_sign|"
    r"rpcwallet|wallet/rpc|misc\.cpp|key_io", re.I)


def read_file(path, text):
    """What one file says about when keys become visible."""
    if not relevant(path):
        return {}
    out = {}
    if RECOVERABLE.search(text or ""):
        p = (path or "").lower()
        body_msg = MSG_ONLY.search((text or "")[:4000]) or MSG_ONLY.search(p)
        if TX_PATH.search(p) and not body_msg:
            out["recoverable"] = True
        else:
            out["recovery_present_not_on_tx_path"] = True
    if HASHED_ADDR.search(text or ""):
        out["hashed"] = True
    if STORED_KEY.search(text or ""):
        out["stored"] = True
    return out


# The rung on the account layer at which an ordinary holder can actually hold
# a post quantum key, and the rung at which they get one without asking.
OPT_IN_RUNG = 5
DEFAULT_RUNG = 6


def verdict(signals, pq_accounts=False, acct_rung=0):
    """The exposure a chain actually carries, and the window its holders have.

    Recovery decides over hashing, because a chain whose signatures give the
    key back has published it for every account that has ever spent, and the
    address being a hash changes nothing for those accounts.

    A post quantum finding on the account layer is not the same claim as a
    chain with no classical key to expose, and this function used to treat the
    two as one. Ten published networks read as protected here off work sitting
    at research or prototype, while the very same layer listed the elliptic
    curve primitives signing every transaction in the build those networks
    run. XRP Ledger carried four of them across sixteen files and still read
    protected. This layer is twelve of the hundred points on the board, so the
    rung has to say the scheme is reachable before the key stops existing.
    """
    reach = ""
    if pq_accounts:
        if acct_rung >= DEFAULT_RUNG:
            return {"state": "protected", "window": "not applicable",
                    "why": ("accounts are signed with a post quantum scheme by "
                            "default, so there is no classical key to expose"),
                    "stage": 6, "account_rung": acct_rung}
        if acct_rung >= OPT_IN_RUNG:
            reach = (". A post quantum account key can be chosen on this "
                     "network and the classical key is still what a holder "
                     "gets by default.")
        else:
            reach = (". Post quantum account work was read in the build this "
                     "network runs and it is not yet the signing path an "
                     "ordinary holder is given.")
    if signals.get("recoverable"):
        return {"state": "recoverable", "window": "none for anyone who has spent",
                "why": ("the public key can be recovered from a signature, so "
                        "every account that has ever transacted has published "
                        "its key whatever its address looks like" + reach),
                "stage": 0, "account_rung": acct_rung}
    if signals.get("stored"):
        return {"state": "published", "window": "none",
                "why": ("the public key is held in account state, so it is "
                        "visible from the moment the account is funded" + reach),
                "stage": 0, "account_rung": acct_rung}
    if signals.get("hashed"):
        return {"state": "hashed until spend",
                "window": "until the holder first spends",
                "why": ("the chain commits to a hash of the key, so funds that "
                        "have never moved sit behind a preimage problem. That "
                        "ends at the first spend and does not protect a reused "
                        "address" + reach),
                "stage": 3, "account_rung": acct_rung}
    if signals.get("recovery_present_not_on_tx_path"):
        return {"state": "not determined", "window": "unknown",
                "why": ("key recovery code exists but was not found on the "
                        "transaction path, and no address derivation was read, "
                        "so this is left unread rather than guessed" + reach),
                "stage": 0, "account_rung": acct_rung}
    return {"state": "not determined", "window": "unknown",
            "why": "no address derivation or key recovery code was read" + reach,
            "stage": 0, "account_rung": acct_rung}
