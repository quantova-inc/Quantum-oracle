# -*- coding: utf-8 -*-
"""A socket anybody can plug into, carrying this index as it changes.
"""
# This file is part of the GLERX quantum readiness oracle, built and
# operated by GLERX at glerx.com. It is not affiliated with any other
# index, tracker or oracle.
#
# A figure that can only be read by opening a page is a figure other systems
# cannot use. An index meant to be cited by exchanges, custodians and other
# trackers has to be reachable by a machine, and reachable without asking
# anybody for permission first.
#
# So the findings are published on a plain web socket. A reader connects, is
# handed the whole index immediately so it has a complete picture before any
# change arrives, and then receives a message whenever a figure moves. There
# is no account, no key and no registration. The same facts the page shows are
# the facts that come down this socket, because both read the one file.
#
# Written against the standard library alone, like everything else here, so
# anybody who clones this repository can run their own copy of the socket
# without installing anything.
import base64, hashlib, io, json, os, socket, struct, threading, time

HOST = os.environ.get("QSTREAM_HOST", "127.0.0.1")
PORT = int(os.environ.get("QSTREAM_PORT", "8778"))
FILE = os.environ.get("QSTREAM_FILE", "quantum.json")
# how often the file is checked for a change, in seconds
EVERY = float(os.environ.get("QSTREAM_EVERY", "5"))

# the string every web socket handshake is signed against, from RFC 6455
# RFC 6455 section 1.3. The last group is C5AB0DC85B11. An earlier version of
# this file carried 5AB0DC85B11F, the same characters shifted by one, which is
# still a well formed GUID and produces a well formed accept key of exactly the
# right length. Every check written here compared the server against the same
# wrong constant and agreed with itself, and a raw client that reads only the
# status line saw 101 and called it proven. No real client could connect,
# because every one of them computes this value independently and refuses a
# handshake that does not match.
MAGIC = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

_clients = []
_lock = threading.Lock()
_state = {"written": None, "digest": None, "doc": None}


def _accept_key(key):
    return base64.b64encode(
        hashlib.sha1((key + MAGIC).encode("utf-8")).digest()).decode("ascii")


def _handshake(conn):
    """Answer the upgrade, or refuse a connection that is not a web socket."""
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(1024)
        if not chunk:
            return False, None
        data += chunk
        if len(data) > 16384:
            return False, None
    head = data.decode("latin-1", "replace")
    key = None
    path = "/"
    for i, line in enumerate(head.split("\r\n")):
        if i == 0 and " " in line:
            path = line.split(" ")[1]
        if line.lower().startswith("sec-websocket-key:"):
            key = line.split(":", 1)[1].strip()
    if not key:
        conn.sendall(b"HTTP/1.1 400 Bad Request\r\n"
                     b"Content-Type: text/plain\r\n\r\n"
                     b"this endpoint speaks web sockets\n")
        return False, None
    conn.sendall(("HTTP/1.1 101 Switching Protocols\r\n"
                  "Upgrade: websocket\r\n"
                  "Connection: Upgrade\r\n"
                  "Sec-WebSocket-Accept: %s\r\n\r\n"
                  % _accept_key(key)).encode("ascii"))
    return True, path


def _frame(payload):
    """One text frame. A server never masks what it sends."""
    b = payload.encode("utf-8")
    n = len(b)
    if n < 126:
        head = struct.pack("!BB", 0x81, n)
    elif n < (1 << 16):
        head = struct.pack("!BBH", 0x81, 126, n)
    else:
        head = struct.pack("!BBQ", 0x81, 127, n)
    return head + b


def _send(conn, obj):
    conn.sendall(_frame(json.dumps(obj, ensure_ascii=False)))


# What the file looked like last time it was opened. The index is nineteen
# megabytes and is rewritten once a week, and this ran every five seconds, so
# the service read, encoded, hashed and parsed the whole document seventeen
# thousand times a day to discover each time that nothing had moved. The mark
# on the file says that for nothing.
_seen = {"mtime": None, "size": None}


def _read_file(force=False):
    """The index as it stands, with a digest so a change is obvious.

    The file is opened only where the filesystem says it has been written
    since the last look. A rewrite always changes the modified time, and the
    index is moved into place rather than written through, so there is no
    moment where the mark has moved and the contents have not.
    """
    try:
        st = os.stat(FILE)
    except Exception:
        return None
    if not force and _seen["mtime"] == st.st_mtime_ns \
            and _seen["size"] == st.st_size:
        return None
    try:
        raw = io.open(FILE, encoding="utf-8").read()
    except Exception:
        return None
    try:
        doc = json.loads(raw)
    except Exception:
        # A half written file parses as nothing, and the mark is deliberately
        # not recorded, so the next look tries again rather than treating the
        # broken read as the current state.
        return None
    _seen["mtime"], _seen["size"] = st.st_mtime_ns, st.st_size
    return {"written": doc.get("written"),
            "digest": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
            "doc": doc}


def _summary(doc):
    """A short message, for a reader that wants to know only that it moved."""
    by = doc.get("by") or []
    pub = [r for r in by if r.get("published") is not False]
    return {"type": "update",
            "written": doc.get("written"),
            "networks": len(by),
            "published": len(pub),
            "withheld": len(by) - len(pub),
            "chains": [{"chain": r.get("chain"), "sym": r.get("sym"),
                        "tier": r.get("tier"), "position": r.get("position"),
                        "published": r.get("published") is not False}
                       for r in by]}


def wants_summary(path):
    """Whether this reader asked for the short message.

    Both spellings are accepted because only one of them survives the way a
    site is usually served. A regular expression rule matching any address
    with two segments took /quantum-stream/summary before the rule for the
    socket itself could, and answered 404, while /quantum-stream reached the
    socket perfectly well. A reader behind such a rule can ask with a query
    instead and does not have to know why.
    """
    p = (path or "").split("#", 1)[0]
    head, _, query = p.partition("?")
    if head.rstrip("/").endswith("summary"):
        return True
    return "summary" in [x.split("=")[0] for x in query.split("&") if x]


def _client(conn, addr):
    ok, path = _handshake(conn)
    if not ok:
        conn.close()
        return
    with _lock:
        _clients.append(conn)
    try:
        # the whole index on connect, so a reader never starts from nothing
        st = _state
        if st["doc"]:
            _send(conn, {"type": "hello",
                         "index": "GLERX quantum readiness oracle",
                         "site": "https://glerx.com",
                         "source": "https://github.com/quantova-inc/Quantum-oracle",
                         "written": st["written"],
                         "digest": st["digest"]})
            _send(conn, _summary(st["doc"]) if wants_summary(path)
                  else {"type": "index", "written": st["written"],
                        "digest": st["digest"], "doc": st["doc"]})
        while True:
            # a reader that says nothing is kept, a reader that closes is let go
            b = conn.recv(4096)
            if not b:
                break
            if b and (b[0] & 0x0F) == 0x8:
                break
    except Exception:
        pass
    finally:
        with _lock:
            if conn in _clients:
                _clients.remove(conn)
        try:
            conn.close()
        except Exception:
            pass


def _watch():
    """Tell every reader when the file actually changes, and only then."""
    while True:
        st = _read_file()
        if st and st["digest"] != _state.get("digest"):
            _state.update(st)
            msg = _summary(st["doc"])
            msg["digest"] = st["digest"]
            with _lock:
                dead = []
                for c in list(_clients):
                    try:
                        _send(c, msg)
                    except Exception:
                        dead.append(c)
                for c in dead:
                    if c in _clients:
                        _clients.remove(c)
        time.sleep(EVERY)


def serve():
    st = _read_file()
    if st:
        _state.update(st)
    threading.Thread(target=_watch, daemon=True).start()
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind((HOST, PORT))
    s.listen(64)
    print("quantum stream on ws://%s:%d  reading %s" % (HOST, PORT, FILE))
    print("  /         the whole index on connect, then a message on every change")
    print("  /summary  one line per network on connect, then the same changes")
    print("  ?summary  the same, for a reader served behind a path rule")
    while True:
        conn, addr = s.accept()
        conn.settimeout(300)
        threading.Thread(target=_client, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    serve()
