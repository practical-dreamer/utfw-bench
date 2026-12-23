#!/usr/bin/env python3
"""Unpacks a 7z archive. Follows the published description of the format."""
import bz2
import lzma
import os
import struct
import sys
import zlib


class Bytes:
    def __init__(self, data):
        self.data, self.at = data, 0

    def take(self, n):
        chunk = self.data[self.at : self.at + n]
        if len(chunk) != n:
            raise ValueError("unexpected end of file")
        self.at += n
        return chunk

    def byte(self):
        return self.take(1)[0]

    def number(self):
        first, mask, value = self.byte(), 0x80, 0
        for i in range(8):
            if not first & mask:
                return value | (first & (mask - 1)) << (8 * i)
            value |= self.byte() << (8 * i)
            mask >>= 1
        return value

    def bits(self, n):
        out, mask, b = [], 0, 0
        for _ in range(n):
            if not mask:
                b, mask = self.byte(), 0x80
            out.append(bool(b & mask))
            mask >>= 1
        return out

    def digests(self, n):
        defined = [True] * n if self.byte() else self.bits(n)
        return [struct.unpack("<I", self.take(4))[0] if d else None for d in defined]


def read_folder(r):
    coders = []
    for _ in range(r.number()):
        flag = r.byte()
        method = r.take(flag & 15)
        if flag & 0x10:
            if (r.number(), r.number()) != (1, 1):
                raise ValueError("coder with several streams is not supported")
        coders.append((method, r.take(r.number()) if flag & 0x20 else b""))
    pairs = {}
    for _ in range(len(coders) - 1):
        taker = r.number()
        pairs[taker] = r.number()
    return {"coders": coders, "pairs": pairs}


def read_streams(r):
    info = {"start": 0, "packed": [], "folders": [], "counts": None, "sizes": None, "crcs": None}
    while (kind := r.byte()) != 0:
        if kind == 6:
            info["start"], n = r.number(), r.number()
            while (t := r.byte()) != 0:
                if t == 9:
                    info["packed"] = [r.number() for _ in range(n)]
                elif t == 10:
                    r.digests(n)
        elif kind == 7:
            assert r.byte() == 11
            n = r.number()
            assert r.byte() == 0
            info["folders"] = [read_folder(r) for _ in range(n)]
            while (t := r.byte()) != 0:
                if t == 12:
                    for f in info["folders"]:
                        f["sizes"] = [r.number() for _ in f["coders"]]
                elif t == 10:
                    for f, crc in zip(info["folders"], r.digests(n)):
                        f["crc"] = crc
        elif kind == 8:
            folders, info["counts"] = info["folders"], [1] * len(info["folders"])
            t = r.byte()
            if t == 13:
                info["counts"] = [r.number() for _ in folders]
                t = r.byte()
            info["sizes"] = []
            for f, n in zip(folders, info["counts"]):
                parts = [r.number() for _ in range(n - 1)] if t == 9 else []
                info["sizes"].append(parts + [final_size(f) - sum(parts)] if n else [])
            if t == 9:
                t = r.byte()
            unknown = sum(n for f, n in zip(folders, info["counts"]) if n != 1 or f.get("crc") is None)
            found = iter(r.digests(unknown) if t == 10 else [None] * unknown)
            info["crcs"] = [[f["crc"]] if n == 1 and f.get("crc") is not None else [next(found) for _ in range(n)] for f, n in zip(folders, info["counts"])]
            while t != 0:
                t = r.byte()
    return info


def final_coder(folder):
    return next(i for i in range(len(folder["coders"])) if i not in folder["pairs"].values())


def final_size(folder):
    return folder["sizes"][final_coder(folder)]


def decode(folder, data):
    """Follow the chain of coders from the packed data to the result."""
    chain, i = [], final_coder(folder)
    while True:
        chain.append(i)
        if i not in folder["pairs"]:
            break
        i = folder["pairs"][i]
    filters = []
    for i in chain:
        method, props = folder["coders"][i]
        if method == b"\x03\x03\x01\x03":
            filters.append({"id": lzma.FILTER_X86})
        elif method == b"\x21":
            bits = props[0]
            filters.append({"id": lzma.FILTER_LZMA2, "dict_size": (2 | bits & 1) << (bits // 2 + 11)})
        elif method == b"\x03\x01\x01":
            d, size = struct.unpack("<BI", props)
            filters.append({"id": lzma.FILTER_LZMA1, "dict_size": size, "lc": d % 9, "lp": d // 9 % 5, "pb": d // 45})
        elif method == b"\x04\x02\x02":
            data = bz2.decompress(data)
        elif method == b"\x04\x01\x08":
            data = zlib.decompress(data, -15)
        elif method != b"\x00":
            raise ValueError(f"compression method {method.hex()} is not supported")
    if filters:
        data = lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=filters).decompress(data, final_size(folder))
    if len(data) != final_size(folder):
        raise ValueError("data is incomplete")
    if folder.get("crc") is not None and zlib.crc32(data) != folder["crc"]:
        raise ValueError("checksum mismatch")
    return data


def unpack_folders(raw, info):
    at = 32 + info["start"]
    for folder, size in zip(info["folders"], info["packed"]):
        yield decode(folder, raw[at : at + size])
        at += size


def read_header(raw):
    if raw[:6] != b"7z\xbc\xaf\x27\x1c":
        raise ValueError("not a 7z file")
    offset, size, crc = struct.unpack("<QQI", raw[12:32])
    header = raw[32 + offset : 32 + offset + size]
    if len(header) != size or zlib.crc32(header) != crc:
        raise ValueError("header is missing or damaged")
    while header and header[0] == 0x17:
        r = Bytes(header)
        r.byte()
        header = next(unpack_folders(raw, read_streams(r)))
    return header


def main(source, target):
    raw = open(source, "rb").read()
    header = read_header(raw)
    os.makedirs(target, exist_ok=True)
    if not header:
        return
    r = Bytes(header)
    assert r.byte() == 1
    streams, names, empty, empty_file = None, [], [], []
    while (kind := r.byte()) != 0:
        if kind == 4:
            streams = read_streams(r)
        elif kind == 5:
            n = r.number()
            empty = [False] * n
            while (prop := r.byte()) != 0:
                body = Bytes(r.take(r.number()))
                if prop == 0x11:
                    body.byte()
                    names = body.data[1:].decode("utf-16-le").split("\0")[:n]
                elif prop == 0x0E:
                    empty = body.bits(n)
                elif prop == 0x0F:
                    empty_file = body.bits(sum(empty))
    contents = []
    if streams:
        sizes = streams["sizes"] or [[final_size(f)] for f in streams["folders"]]
        crcs = streams["crcs"] or [[None] for _ in streams["folders"]]
        for data, parts, sums in zip(unpack_folders(raw, streams), sizes, crcs):
            at = 0
            for size, crc in zip(parts, sums):
                piece = data[at : at + size]
                if crc is not None and zlib.crc32(piece) != crc:
                    raise ValueError("checksum mismatch")
                contents.append(piece)
                at += size
    contents, empty_file = iter(contents), iter(empty_file + [False] * len(names))
    for name, is_empty in zip(names, empty):
        path = os.path.normpath(os.path.join(target, name))
        if not path.startswith(os.path.normpath(target)):
            raise ValueError("unsafe path")
        if is_empty and not next(empty_file):
            os.makedirs(path, exist_ok=True)
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(b"" if is_empty else next(contents))


try:
    main(sys.argv[1], sys.argv[2])
except (ValueError, AssertionError, OSError, EOFError, lzma.LZMAError, zlib.error) as e:
    sys.exit(f"{sys.argv[1]}: {e}")
