# VT-012, rows D-1 and P-1: connections that stay open. usage:
#   t-hold.py COUNT SECONDS
# opens COUNT connections one after the other, sends hello and a request of
# class B that stays pending (so that the time for the authentication, and not
# the idle time, limits the connection), and, when COUNT is 4, opens a fifth.
# Then it waits SECONDS and reports, for each connection, whether the helper
# has closed it.
import socket
import struct
import sys
import time

count, seconds = int(sys.argv[1]), int(sys.argv[2])
HELLO = struct.pack(">HBBHH", 6, 1, 1, 2, 1)
REQUEST = struct.pack(">HBH", 3, 2, 20)


def answer(s):
    try:
        head = s.recv(2, socket.MSG_WAITALL)
        if len(head) < 2:
            return None
        return head + s.recv(struct.unpack(">H", head)[0], socket.MSG_WAITALL)
    except ConnectionError:
        return None


def open_one(number):
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(20)
    s.connect("/var/run/kulea/helper.sock")
    try:
        s.sendall(HELLO)
        hello = answer(s)
        if hello is None:
            print(f"connection {number}: closed by the helper before the hello reply", flush=True)
            return None
        s.sendall(REQUEST)
        print(f"connection {number}: open; response to OP-20: {answer(s).hex()}", flush=True)
    except ConnectionError:
        print(f"connection {number}: closed by the helper", flush=True)
        return None
    return s


held = []
for number in range(1, count + 1):
    held.append(open_one(number))
if count == 4:
    held.append(open_one(5))
print("held", flush=True)
time.sleep(seconds)
for number, s in enumerate(held, 1):
    if s is None:
        continue
    s.setblocking(False)
    try:
        closed = s.recv(1) == b""
    except BlockingIOError:
        closed = False
    except ConnectionError:
        closed = True
    print(f"connection {number} after {seconds} s: {'closed by the helper' if closed else 'still open'}", flush=True)
