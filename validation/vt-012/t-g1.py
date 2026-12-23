# VT-012, row G-1: raw octets to the socket of the helper, as the session user.
# Standard input: two lines, the password of the requester (not used) and a
# password that no account has. Each case is one connection. "accepted" means
# that a response arrived and the connection stayed open; "closed" means that
# the helper closed the connection without a response.
import socket
import struct
import sys
import time

sys.stdin.readline()
wrong = sys.stdin.readline().rstrip("\n").encode()


def message(kind, content=b""):
    body = bytes([kind]) + content
    return struct.pack(">H", len(body)) + body


def field(tag, value):
    return bytes([tag]) + struct.pack(">H", len(value)) + value


def request(operation, *fields):
    return message(2, struct.pack(">H", operation) + b"".join(fields))


HELLO = message(1, field(1, b"\x00\x01"))
NEW = b"notused-value"


def receive(s):
    """The next message of the helper, or None when it closed."""
    try:
        head = s.recv(2, socket.MSG_WAITALL)
        if len(head) < 2:
            return None
        return head + s.recv(struct.unpack(">H", head)[0], socket.MSG_WAITALL)
    except ConnectionError:
        return None


def connect(hello=True):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(20)
    s.connect("/var/run/kulea/helper.sock")
    if hello:
        s.sendall(HELLO)
        if receive(s) != message(0x81, field(1, b"\x00\x01")):
            raise SystemExit("no hello reply")
    return s


def send(s, octets):
    try:
        s.sendall(octets)
    except ConnectionError:
        return None
    return receive(s)


def show(title, answer):
    print(f"{title}: " + ("closed" if answer is None else f"accepted, response {answer.hex()}"), flush=True)


print("--- requests of the grammar, each on a connection of its own", flush=True)
valid = [
    ("OP-05 suspend", request(5, field(3, b"\x01"))),
    ("OP-05 hibernate", request(5, field(3, b"\x02"))),
    ("OP-14", request(14, field(2, b"std1"), field(4, NEW))),
    ("OP-20", request(20)),
    ("OP-32", request(32, field(2, b"second"))),
]
for title, octets in valid:
    s = connect()
    show(title, send(s, octets))
    s.close()
    time.sleep(0.5)

s = connect()
show("OP-20, before the authentication message", send(s, request(20)))
show("authentication message (a wrong password)", send(s, message(3, field(5, wrong))))
s.close()
time.sleep(0.5)

print("--- messages that are refused", flush=True)
bad = [
    ("unknown operation 7", request(7)),
    ("unknown field 9 in OP-20", request(20, field(9, b"x"))),
    ("missing field: OP-05 without the action", request(5)),
    ("repeated field: two actions", request(5, field(3, b"\x01"), field(3, b"\x01"))),
    ("length 4095, a message of 4097 octets", struct.pack(">H", 4095) + bytes(4095)),
    ("length 0", struct.pack(">H", 0)),
    ("second encoding: fields in another order", request(14, field(4, NEW), field(2, b"std1"))),
    ("second encoding: enumeration of two octets", request(5, field(3, b"\x00\x01"))),
    ("second encoding: an octet after the message", message(2, struct.pack(">H", 20) + b"\x00")),
    ("unknown kind 9", message(9)),
    ("authentication without a pending request", message(3, field(5, wrong))),
    ("a second hello", HELLO),
    ("two requests at once", request(20) + request(20)),
]
for title, octets in bad:
    s = connect()
    show(title, send(s, octets))
    s.close()
    time.sleep(0.5)

for title, octets in [("request before hello", request(20)),
                      ("hello of version 2", message(1, field(1, b"\x00\x02"))),
                      ("hello with a version of one octet", message(1, field(1, b"\x01")))]:
    s = connect(hello=False)
    show(title, send(s, octets))
    s.close()
    time.sleep(0.5)
