"""Independently read RPM with system libarchive; compare with DEB."""
import ctypes as C
import ctypes.util
import gzip
import hashlib
import os
import stat
import struct
import subprocess
import tempfile
from pathlib import Path
from urllib.request import urlopen

root = Path(__file__).resolve().parents[1]
linux = root / '00_INSTALADORES/Linux'
rpm = (linux/'nexavision-0.6.5-1.noarch.rpm')
lib = C.CDLL(ctypes.util.find_library('archive') or 'libarchive.so.13')
def bind(name, restype, *argtypes):
    fn = getattr(lib,name)
    fn.restype, fn.argtypes = restype, argtypes
    return fn
ptr = C.c_void_p
new = bind('archive_read_new',ptr)
filter_all = bind('archive_read_support_filter_all',C.c_int,ptr)
format_all = bind('archive_read_support_format_all',C.c_int,ptr)
openfile = bind('archive_read_open_filename',C.c_int,ptr,C.c_char_p,C.c_size_t)
nextentry = bind('archive_read_next_header',C.c_int,ptr,C.POINTER(ptr))
entrypath = bind('archive_entry_pathname',C.c_char_p,ptr)
entrymode = bind('archive_entry_mode',C.c_int,ptr)
read = bind('archive_read_data',C.c_ssize_t,ptr,ptr,C.c_size_t)
free = bind('archive_read_free',C.c_int,ptr)
error = bind('archive_error_string',C.c_char_p,ptr)

with tempfile.TemporaryDirectory() as temp:
    temp = Path(temp)
    source, extracted = temp/'deb', temp/'rpm'
    subprocess.run(['dpkg-deb','-x',str((linux/'NexaVision_0.6.5_all.deb')),str(source)],check=True)
    a = new()
    assert a
    assert filter_all(a) == 0 and format_all(a) == 0
    assert openfile(a,os.fsencode(rpm),65536)==0, error(a)
    seen = set()
    try:
        ent = ptr()
        buf = C.create_string_buffer(65536)
        while True:
            rc = nextentry(a,C.byref(ent))
            if rc == 1: break
            assert rc == 0,error(a)
            relpath = entrypath(ent).decode()
            assert relpath.startswith('./usr/')
            rel = Path(relpath[2:])
            assert '..' not in rel.parts and rel not in seen
            seen.add(rel)
            mode = entrymode(ent)
            orig = source/rel
            dest = extracted/rel
            assert orig.stat().st_mode == mode, rel
            if stat.S_ISDIR(mode):
                dest.mkdir(parents=True,exist_ok=True)
            else:
                dest.parent.mkdir(parents=True,exist_ok=True)
                with dest.open('wb') as out:
                    while True:
                        n = read(a,buf,len(buf))
                        assert n >= 0,error(a)
                        if n == 0: break
                        out.write(buf.raw[:n])
                assert orig.read_bytes() == dest.read_bytes(), rel
            dest.chmod(stat.S_IMODE(mode))
    finally:
        free(a)
    expected = {p.relative_to(source) for p in (source/'usr/share/nexavision').rglob('*')}
    expected |= {Path(p) for p in ('usr/bin/nexavision','usr/share/nexavision','usr/share/applications/nexavision.desktop','usr/share/icons/hicolor/scalable/apps/nexavision.svg')}
    assert seen == expected
    print(f'OK libarchive: {len(seen)} entradas; contenido y permisos idénticos al DEB')
    data = rpm.read_bytes()
    assert data[:4] == bytes.fromhex('edabeedb')
    def header(offset):
        assert data[offset:offset+4] == bytes.fromhex('8eade801')
        n,size=struct.unpack_from('>II',data,offset+8)
        start=offset+16+n*16
        entries={}
        for i in range(n):
            tag, typ, pos, count=struct.unpack_from('>IIII',data,offset+16+i*16)
            entries[tag]=(typ,pos,count)
        end=start+size
        def value(tag):
            typ,pos,count=entries[tag]
            if typ in (6,8): return data[start+pos:end].split(b'\0',1)[0]
            if typ==7: return data[start+pos:start+pos+count]
            if typ==4: return struct.unpack_from('>I',data,start+pos)[0]
        return end,value
    sigend,sig=header(96)
    mainstart=(sigend+7)&~7
    mainend,main=header(mainstart)
    assert sig(269)==hashlib.sha1(data[mainstart:mainend]).hexdigest().encode()
    assert sig(273)==hashlib.sha256(data[mainstart:mainend]).hexdigest().encode()
    assert sig(1004)==hashlib.md5(data[mainstart:]).digest()
    assert sig(1000)==len(data[mainstart:])
    assert main(1022)==b'noarch'
    assert main(1000)==b'nexavision'
    assert main(5092)==hashlib.sha256(data[mainend:]).hexdigest().encode()
    raw=gzip.decompress(data[mainend:])
    assert main(5097)==hashlib.sha256(raw).hexdigest().encode()
    assert sig(1007)==len(raw)
    print('OK encabezados, nombre/arquitectura, tamaños y hashes de carga')
    app=extracted/'usr/share/nexavision'
    with subprocess.Popen(['python3',str(app/'puente.py'),'--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) as proc:
        try:
            line=proc.stdout.readline()
            address=line.split('http://',1)[1].split(' ',1)[0]
            for f in ('index.html','app.js','models/gesture_recognizer.task','models/pose_landmarker_lite.task','models/face_landmarker.task'):
                with urlopen('http://'+address.rstrip('/')+'/'+f,timeout=10) as response:
                    assert response.status==200 and response.read()==(app/'web'/f).read_bytes()
                print('OK HTTP y bytes:',f)
        finally:
            proc.terminate()
            proc.wait(timeout=10)
    print('NO probado por rpm/dnf ni instalación nativa. Sin firma.')
