"""Experimental unsigned RPM v4 writer for the existing Debian payload.
Use rpmbuild for production releases; no RPM installation is performed here.
"""
import gzip
import hashlib
import os
import stat
import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LINUX = ROOT / 'INSTALADORES/Linux'
VERSION = '0.7.0'
RELEASE = '1'
NAME = 'nexavision-lite'
OUT = LINUX / f'{NAME}-{VERSION}-{RELEASE}.noarch.rpm'

def digest(data, algorithm='sha256'):
    return hashlib.new(algorithm, data).hexdigest()

def header(region, tags):
    table = []
    data = bytearray()
    for tag, (typ, value) in sorted(tags.items()):
        align = {3: 2, 4: 4}.get(typ, 1)
        data.extend(b'\0' * (-len(data) % align))
        offset = len(data)
        if typ in (3, 4):
            count = len(value)
            encoded = struct.pack('>' + ('H' if typ == 3 else 'I') * count, *value)
        elif typ == 6:
            count, encoded = 1, value.encode() + b'\0'
        elif typ == 7:
            count, encoded = len(value), value
        elif typ in (8, 9):
            count, encoded = len(value), b''.join(v.encode() + b'\0' for v in value)
        else:
            raise ValueError(typ)
        data.extend(encoded)
        table.append(struct.pack('>IIII', tag, typ, offset, count))
    entries = len(table) + 1
    region_index = struct.pack('>IIII', region, 7, len(data), 16)
    data.extend(struct.pack('>IIiI', region, 7, -entries * 16, 16))
    return b'\x8e\xad\xe8\x01' + b'\0' * 4 + struct.pack('>II', entries, len(data)) + region_index + b''.join(table) + data

def cpio_entry(name, mode, ino, mtime, body):
    name = name.encode() + b'\0'
    fields = [ino, mode, 0, 0, 1, mtime, len(body), 0, 0, 0, 0, len(name), sum(body) & 0xffffffff]
    result = b'070702' + b''.join(f'{v:08x}'.encode() for v in fields) + name
    return result + b'\0' * (-len(result) % 4) + body + b'\0' * (-len(body) % 4)

def build(tree):
    roots = ['usr/bin/nexavision-lite','usr/share/nexavision-lite','usr/share/applications/nexavision-lite.desktop','usr/share/icons/hicolor/scalable/apps/nexavision-lite.svg']
    files = set()
    for path in roots:
        node = tree / path
        files.add(node)
        if node.is_dir():
            files.update(node.rglob('*'))
    files = sorted(files)
    dirs, bases, indices, bodies, modes, mtimes, hashes, links = [], [], [], [], [], [], [], []
    entries = []
    for i, node in enumerate(files, 1):
        path = '/' + node.relative_to(tree).as_posix()
        parent = str(Path(path).parent) + '/'
        if parent not in dirs:
            dirs.append(parent)
        bases.append(node.name)
        indices.append(dirs.index(parent))
        st = node.lstat()
        if stat.S_ISDIR(st.st_mode):
            body = b''
        elif stat.S_ISREG(st.st_mode):
            body = node.read_bytes()
        else:
            raise ValueError(f'unsupported payload type: {path}')
        bodies.append(body)
        modes.append(st.st_mode)
        mtimes.append(int(st.st_mtime))
        hashes.append(digest(body) if stat.S_ISREG(st.st_mode) else '')
        links.append('')
        entries.append(cpio_entry('.'+path, modes[-1], i, mtimes[-1], body))
    raw = b''.join(entries) + cpio_entry('TRAILER!!!', 0, 0, 0, b'')
    payload = gzip.compress(raw, compresslevel=9, mtime=0)
    n = len(files)
    # RPM header tag IDs and types (RPM v4).
    tags = {
        100:(8,['C']), 1000:(6,NAME), 1001:(6,VERSION), 1002:(6,RELEASE),
        1004:(9,['NexaVision local gesture viewer']), 1005:(9,['Local browser viewer for gestures, posture and face landmarks. Python 3.9+ and a compatible browser required.']),
        1006:(4,[max(mtimes)]), 1007:(6,'portable-build'), 1009:(4,[sum(map(len,bodies))]),
        1014:(6,'See included notices'), 1016:(9,['Applications/Multimedia']), 1021:(6,'linux'), 1022:(6,'noarch'),
        1028:(4,[len(b) for b in bodies]), 1030:(3,modes), 1033:(3,[0]*n), 1034:(4,mtimes),
        1035:(8,hashes), 1036:(8,links), 1037:(4,[0]*n), 1039:(8,['root']*n), 1040:(8,['root']*n),
        1045:(4,[0xffffffff if stat.S_ISREG(m) else 0 for m in modes]),
        1047:(8,[NAME]), 1048:(4,[12,0,16777226,16777226,16777226]),
        1049:(8,['python3','/bin/sh','rpmlib(CompressedFileNames)','rpmlib(FileDigests)','rpmlib(PayloadFilesHavePrefix)']),
        1050:(8,['3.9','','3.0.4-1','4.6.0-1','4.0-1']),
        1095:(4,[1]*n), 1096:(4,list(range(1,n+1))), 1097:(8,['']*n),
        1112:(4,[8]), 1113:(8,[VERSION+'-'+RELEASE]), 1116:(4,indices), 1117:(8,bases), 1118:(8,dirs),
        1124:(6,'cpio'), 1125:(6,'gzip'), 1126:(6,'9'), 5011:(4,[8]),
        5092:(8,[digest(payload)]), 5093:(4,[8]), 5097:(8,[digest(raw)]),
    }
    main = header(63,tags)
    signed = main + payload
    sig = header(62,{269:(6,digest(main,'sha1')),273:(6,digest(main)),
                     1000:(4,[len(signed)]),1004:(7,hashlib.md5(signed).digest()),1007:(4,[len(raw)])})
    lead = struct.pack('>4sBBhh66shh16s',b'\xed\xab\xee\xdb',3,0,0,1,
                       f'{NAME}-{VERSION}-{RELEASE}'.encode(),1,5,b'\0'*16)
    OUT.write_bytes(lead + sig + b'\0'*(-len(sig)%8) + signed)
    print(f'{OUT.name}: {n} entries, {OUT.stat().st_size} bytes')

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['dpkg-deb','-x',str(LINUX/'NexaVision-Lite_0.7.0_all.deb'),tmp],check=True)
        build(Path(tmp))
