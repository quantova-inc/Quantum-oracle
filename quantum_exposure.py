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


def verdict(signals, pq_accounts=False):
    """The exposure a chain actually carries, and the window its holders have."""
    if pq_accounts:
        return {"state": "protected", "window": "not applicable",
                "why": ("accounts are signed with a post quantum scheme, so "
                        "there is no classical key to expose"),
                "stage": 6}
    if signals.get("recoverable"):
        return {"state": "recoverable", "window": "none for anyone who has spent",
                "why": ("the public key can be recovered from a signature, so "
                        "every account that has ever transacted has published "
                        "its key whatever its address looks like"),
                "stage": 0}
    if signals.get("stored"):
        return {"state": "published", "window": "none",
                "why": ("the public key is held in account state, so it is "
                        "visible from the moment the account is funded"),
                "stage": 0}
    if signals.get("hashed"):
        return {"state": "hashed until spend",
                "window": "until the holder first spends",
                "why": ("the chain commits to a hash of the key, so funds that "
                        "have never moved sit behind a preimage problem. That "
                        "ends at the first spend and does not protect a reused "
                        "address"),
                "stage": 3}
    if signals.get("recovery_present_not_on_tx_path"):
        return {"state": "not determined", "window": "unknown",
                "why": ("key recovery code exists but was not found on the "
                        "transaction path, and no address derivation was read, "
                        "so this is left unread rather than guessed"),
                "stage": 0}
    return {"state": "not determined", "window": "unknown",
            "why": "no address derivation or key recovery code was read",
            "stage": 0}
