# SPDX-License-Identifier: MIT
# Fastest Run-Length Encoder (make.fun): reads one line of a-z from
# /input/<id>.in and writes its run-length encoding to /output/<id>.out.
import os
import sys

# Byte 0 stays 0, any other byte becomes 0xFF: a mask of the run ends.
_MASK = bytes([0] + [255] * 255)
# Byte 0 becomes '0', any other byte becomes LF: each run turns into
# (length - 1) zeros and one LF, so splitlines(True) gives pieces whose
# length is the run's length.
_SPLIT = bytes([48] + [10] * 255)


def encode(b):
    # Every step below runs in C; no Python bytecode runs per letter or per run.
    n = len(b)
    v = int.from_bytes(b)
    # Byte i of e is b[i] ^ b[i+1] (b[n] taken as 0): nonzero exactly where
    # a run ends, including the last letter of the line.
    e = (v ^ (v << 8)).to_bytes(n + 1)[1:]
    # Keep the letter at each run end, zero the rest, drop the zeros.
    letters = (v & int.from_bytes(e.translate(_MASK))).to_bytes(n).translate(None, b'\0')
    k = len(letters)
    buf = [0] * (2 * k)
    buf[0::2] = letters
    buf[1::2] = map(len, e.translate(_SPLIT).splitlines(True))
    return (b'%c%d' * k) % tuple(buf)


def main():
    if len(sys.argv) == 3:
        src, dst = sys.argv[1], sys.argv[2]
    else:
        name = [f for f in os.listdir('/input') if f.endswith('.in')][0]
        src = '/input/' + name
        dst = '/output/' + name[:-3] + '.out'
    with open(src, 'rb') as f:
        data = f.read()
    out = encode(data.rstrip(b'\r\n'))
    with open(dst, 'wb') as f:
        f.write(out)


main()
