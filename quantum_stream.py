import base64, hashlib, io, json, os, socket, struct, threading, time

HOST = os.environ.get("QSTREAM_HOST", "127.0.0.1")
PORT = int(os.environ.get("QSTREAM_PORT", "8778"))
FILE = os.environ.get("QSTREAM_FILE", "quantum.json")
# how often the file is checked for a change, in seconds
EVERY = float(os.environ.get("QSTREAM_EVERY", "5"))

# the string every web socket handshake is signed against, from RFC 6455
MAGIC = "258EAFA5-E914-47DA-95CA-5AB0DC85B11F"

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


def _read_file():
    """The index as it stands, with a digest so a change is obvious."""
    try:
        raw = io.open(FILE, encoding="utf-8").read()
    except Exception:
        return None
    try:
        doc = json.loads(raw)
    except Exception:
        return None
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
            _send(conn, _summary(st["doc"]) if path.rstrip("/").endswith("summary")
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
    while True:
        conn, addr = s.accept()
        conn.settimeout(300)
        threading.Thread(target=_client, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    serve()
