#!/bin/bash
# Run a command in a network room of its own that holds only the computer itself. Proves that nothing needs the internet.
exec unshare -rn python3 -c '
import fcntl, socket, struct, sys, os
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
r = struct.pack("16sh14x", b"lo", 0)
f = struct.unpack("16sh14x", fcntl.ioctl(s, 0x8913, r))[1]
fcntl.ioctl(s, 0x8914, struct.pack("16sh14x", b"lo", f | 1))
kort = [n for _, n in socket.if_nameindex()]
print("Network cards in the test:", kort, flush=True)
assert kort == ["lo"]
os.execvp(sys.argv[1], sys.argv[1:])
' "$@"
