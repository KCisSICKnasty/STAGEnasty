from contextlib import ExitStack
from mmap import ACCESS_READ, mmap
from pathlib import Path, PureWindowsPath
import os
import struct
import sys
import zlib


def profile_sources(instance, profile, mods):
    def component(value):
        if len(asset_key(value)) != 1 or PureWindowsPath(value).name != value:
            raise ValueError(f"Invalid profile or mod folder: {value}")
        return value

    folder = instance / "profiles" / component(profile)
    def enabled(filename, prefix):
        lines = (folder / filename).read_text(encoding="utf-8-sig").splitlines()
        return [line[1:].strip() for line in lines if line.startswith(prefix)]

    active = {Path(name).stem.casefold(): i for i, name in
              enumerate(enabled("plugins.txt", "*"))}
    requested = {component(name).casefold() for name in mods}
    roots = []
    winners = {}
    for name in enabled("modlist.txt", "+"):
        if name.casefold() not in requested:
            continue
        root = instance / "mods" / component(name)
        if not root.is_dir():
            raise FileNotFoundError(root)
        roots.append(root)
        requested.remove(name.casefold())
        for path in root.glob("*.ba2"):
            stem, _, suffix = path.stem.casefold().rpartition(" - ")
            if stem in active and (suffix == "main" or suffix.startswith("textures")):
                winners.setdefault(path.name.casefold(), (active[stem], path))
    if requested:
        raise ValueError(f"Disabled or unknown mods: {sorted(requested)}")
    return roots, [p for _, p in sorted(winners.values())]


def asset_key(value):
    path = PureWindowsPath(value)
    if path.anchor or not path.parts or ".." in path.parts or ":" in value:
        raise ValueError(f"Invalid asset path: {value}")
    return tuple(part.lower() for part in path.parts)


class ArchiveIndex:
    def __init__(self, path, stack):
        self.path = path.resolve()
        stream = stack.enter_context(self.path.open("rb"))
        self.data = stack.enter_context(mmap(stream.fileno(), 0, access=ACCESS_READ))
        magic, version, kind, count, names_offset = struct.unpack_from("<4sI4sIQ", self.data)
        if magic != b"BTDX" or version not in (1, 7, 8) or kind not in (b"GNRL", b"DX10"):
            raise ValueError(f"Unsupported Fallout 4 BA2 header: {self.path}")
        if not 24 <= names_offset <= len(self.data) or count > (len(self.data) - names_offset) // 2:
            raise ValueError(f"Invalid BA2 name table: {self.path}")
        self.kind = kind
        self.entries = {}
        offset = 24
        for _ in range(count):
            if kind == b"GNRL":
                fields = struct.unpack_from("<I4sIIQIII", self.data, offset)
                entry = fields[4:7]
                offset += 36
            else:
                fields = struct.unpack_from("<I4sIBBHHHBBH", self.data, offset)
                offset += 24
                chunk_count, chunk_size = fields[4:6]
                if chunk_size != 24 or not chunk_count:
                    raise ValueError(f"Invalid BA2 texture chunk layout: {self.path}")
                chunks = []
                for _ in range(chunk_count):
                    chunks.append(struct.unpack_from("<QIIHHI", self.data, offset))
                    offset += 24
                entry = (*fields[6:10], chunks, bool(fields[10] & 1))
            length, = struct.unpack_from("<H", self.data, names_offset)
            names_offset += 2
            name_end = names_offset + length
            if name_end > len(self.data):
                raise ValueError(f"Truncated BA2 name table: {self.path}")
            name = self.data[names_offset:name_end].decode("cp1252")
            names_offset = name_end
            key = asset_key(name)
            if key in self.entries:
                raise ValueError(f"Duplicate BA2 member: {name}")
            self.entries[key] = entry

    def read(self, key):
        entry = self.entries[key]
        if self.kind == b"GNRL":
            offset, packed, size = entry
            raw = self.data[offset:offset + (packed or size)]
            payload = zlib.decompress(raw) if packed else raw
            if len(payload) != size:
                raise ValueError(f"Incorrect BA2 member length: {'/'.join(key)}")
            return payload

        mer = os.environ.get("STAGENASTY_MERGENASTY", r"D:\Claude\MERGEnasty\src")
        if mer not in sys.path:
            sys.path.insert(0, mer)
        from mergenasty.ba2.archive import _build_dds

        height, width, mips, fmt, chunks, cubemap = entry
        for offset, packed, size, *_ in chunks:
            if offset + (packed or size) > len(self.data):
                raise ValueError(f"Truncated BA2 texture: {'/'.join(key)}")
        return _build_dds(height, width, mips, fmt, chunks, self.data, cubemap=cubemap)


class AssetSources(ExitStack):
    def __init__(self, root, archives, cache):
        super().__init__()
        self.root = root
        self.roots = [root] if root else []
        self.archive_paths = archives
        self.cache = cache

    def __enter__(self):
        super().__enter__()
        try:
            self.archives = [ArchiveIndex(path, self) for path in self.archive_paths]
        except Exception:
            self.close()
            raise
        return self

    def resolve(self, value):
        key = asset_key(value)
        for root in self.roots:
            loose = root.joinpath(*key)
            if loose.is_file():
                return loose, str(loose)
        for archive in reversed(self.archives):
            if key in archive.entries:
                target = self.cache.joinpath(*key)
                if not target.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(archive.read(key))
                return target, f"{archive.path} :: {'/'.join(key)}"
        return None, "/".join(key)
