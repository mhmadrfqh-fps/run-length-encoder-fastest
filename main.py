import os


def encode(data):
    n = len(data)
    if n == 0:
        return b""
    if data == data[:1] * n:
        return data[:1] + str(n).encode()

    # Parallel (SWAR) run detection with big integers: every mask below
    # holds one bit (bit 0) per input byte, and each operation runs in C
    # over the whole line at once.
    x = int.from_bytes(data)
    p01 = int.from_bytes(b"\x01" * n)
    pdf = int.from_bytes(b"\xdf" * (n - 1) + b"\x00")
    p20 = p01 << 5

    # e has bit 0 of byte i set iff data[i] == data[i + 1].
    # Byte i of x ^ (x << 8) is data[i] ^ data[i + 1], which is 0..31 for
    # lowercase letters (the last byte is data[-1]). Adding 0xdf per byte
    # (0 in the last byte, so nothing carries) sets bit 5 exactly where
    # that xor is nonzero, i.e. where the neighbours differ; the last
    # byte keeps bit 5 of a lowercase letter, so e's last bit is 0.
    e = (((x ^ (x << 8)) + pdf) & p20 ^ p20) >> 5
    if not e:
        # Every run has length 1.
        out = bytearray(2 * n)
        out[::2] = data
        out[1::2] = b"1" * n
        return bytes(out)

    # s marks run starts: byte 0, and every byte whose predecessor differs.
    s = (e >> 8) ^ p01

    # m becomes M_L, the starts of runs of length at least L, for
    # L = 2..10. aval sums M_1..M_10, so at a run start its byte holds
    # min(run length, 10) and elsewhere 0. OR-ing in 0x30 turns that
    # into the digit character, with ':' (0x30 + 10) as a placeholder
    # for runs of length at least 10.
    m = s
    aval = s
    es = e
    m10 = 0
    for _ in range(9):
        m &= es
        if not m:
            break
        aval += m
        es <<= 8
    else:
        m10 = m
    digits = (aval | (s << 4) | (s << 5)).to_bytes(n, "big")
    digits = digits.translate(None, delete=b"\x00")

    # Expand each start bit of s to a full 0xff byte, keep the letter
    # there and delete the zeros: the run letters in order. digits and
    # letters have the same length (one entry per run), so interleaving
    # them gives the encoding, apart from any ':' placeholders.
    p03 = p01 | (p01 << 1)
    p0f = p03 | (p03 << 2)
    t = (s | (s << 1)) & p03
    t = (t | (t << 2)) & p0f
    t |= t << 4
    letters = (x & t).to_bytes(n, "big").translate(None, delete=b"\x00")

    out = bytearray(2 * len(letters))
    out[::2] = letters
    out[1::2] = digits
    if not m10:
        return bytes(out)
    if not (m10 & es):
        # es is e << 72 here, so m10 & es would mark runs of length at
        # least 11; with none, every placeholder is a run of exactly 10.
        return bytes(out).replace(b":", b"10")

    # Resolve placeholders: a placeholder run starts where m10 has a bit
    # and ends at the next run start marked in s (or at the end).
    s_bytes = s.to_bytes(n, "big")
    m10_bytes = m10.to_bytes(n, "big")
    lengths = []
    pos = m10_bytes.find(1)
    while pos != -1:
        nxt = s_bytes.find(1, pos + 1)
        lengths.append((n if nxt == -1 else nxt) - pos)
        pos = m10_bytes.find(1, pos + 1)
    pieces = bytes(out).split(b":")
    parts = [None] * (2 * len(pieces) - 1)
    parts[::2] = pieces
    parts[1::2] = [str(length).encode() for length in lengths]
    return b"".join(parts)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read().rstrip(b"\r\n")
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as f:
        f.write(encode(data))


main()
