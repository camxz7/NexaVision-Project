"""Repackage owned APK with new assets and same signing key; no native DEX compilation.
APK Signature Scheme v2, RSA PKCS1 SHA256. Key stays outside distribution.
Usage: python repack-apk-assets.py BASE.apk WEB OUT.apk KEY.p12 PASSWORD_FILE
"""
import sys,struct,zipfile,hashlib,io
from pathlib import Path
from cryptography.hazmat.primitives.serialization import pkcs12,Encoding,PublicFormat
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes
base,web,out,keyfile,passfile=map(Path,sys.argv[1:])
key,cert,_=pkcs12.load_key_and_certificates(keyfile.read_bytes(),passfile.read_bytes())
lite='Lite' in out.name
old_package='local.nexavision.viewer'
new_package='local.nexavision.liteui' if lite else old_package
def patch_manifest(d):
    # Rebuild the UTF-16 binary XML string pool, retaining string indices.
    data=bytearray(d);typ,h,n=struct.unpack_from('<HHI',data,8)
    assert typ==1 and h>=28
    count,styles,flags,start,style_start=struct.unpack_from('<IIIII',data,16)
    assert styles==0 and style_start==0 and not flags&0x100
    offsets=struct.unpack_from('<'+'I'*count,data,8+h)
    strings=[]
    for offset in offsets:
        pos=8+start+offset;ln=struct.unpack_from('<H',data,pos)[0];assert ln<0x8000
        strings.append(bytes(data[pos+2:pos+2+ln*2]).decode('utf-16le'))
    assert strings.count('0.6.9')==1 and strings.count(old_package)==1 and strings.count('NexaVision')==1
    mapping={'0.6.9':'0.7.0',old_package:new_package,'NexaVision':'NexaVision Lite' if lite else 'NexaVision'}
    table=[];blob=bytearray()
    for value in strings:
        b=mapping.get(value,value).encode('utf-16le');table.append(len(blob));blob+=struct.pack('<H',len(b)//2)+b+b'\0\0'
    blob+=b'\0'*(-len(blob)%4)
    start_new=h+4*count
    pool=bytearray(data[8:8+h]);struct.pack_into('<I',pool,4,start_new+len(blob))
    struct.pack_into('<II',pool,16,flags&~1,start_new)
    updated=data[:8]+pool+struct.pack('<'+'I'*count,*table)+blob+data[8+n:]
    struct.pack_into('<I',updated,4,len(updated))
    p=8;res=[];changed=0
    while p<len(updated):
        typ,h,n=struct.unpack_from('<HHI',updated,p);assert n>=h>=8
        if typ==0x180:res=list(struct.unpack_from('<'+'I'*((n-h)//4),updated,p+h))
        if typ==0x102:
            ns,name,start,size,count=struct.unpack_from('<IIHHH',updated,p+16)
            for i in range(count):
                off=p+16+start+i*size
                _,idx,_,_,_,t,v=struct.unpack_from('<IIIHBBI',updated,off)
                if idx<len(res) and res[idx]==0x0101021b:
                    assert t==16 and v==11;struct.pack_into('<I',updated,off+16,12);changed+=1
        p+=n
    assert changed==1 and p==len(updated)
    return bytes(updated)
def patch_resources(data):
    if not lite:return data
    old=old_package.encode('utf-16le');new=new_package.encode('utf-16le')
    assert len(old)==len(new) and data.count(old)==1
    # Package field in resources.arsc is fixed-width UTF-16.
    return data.replace(old,new)
def add(z,name,data,compress):
    info=zipfile.ZipInfo(name);info.compress_type=compress
    if compress==zipfile.ZIP_STORED:
        pos=z.fp.tell()+30+len(name.encode())
        pad=(-(pos+4))%4
        info.extra=struct.pack('<HH',0xd935,pad)+b'\0'*pad
    z.writestr(info,data)
bio=io.BytesIO()
with zipfile.ZipFile(base) as old,zipfile.ZipFile(bio,'w',compression=zipfile.ZIP_DEFLATED,allowZip64=False) as z:
    for i in old.infolist():
        name=i.filename
        if name.startswith(('assets/','META-INF/')):continue
        data=old.read(i)
        if name=='AndroidManifest.xml':data=patch_manifest(data)
        if name=='resources.arsc':data=patch_resources(data)
        add(z,name,data,i.compress_type)
    for f in sorted(web.rglob('*')):
        if f.is_file():add(z,'assets/'+f.relative_to(web).as_posix(),f.read_bytes(),zipfile.ZIP_DEFLATED)
raw=bio.getvalue();eocd=raw.rfind(b'PK\x05\x06');central=struct.unpack_from('<I',raw,eocd+16)[0]
assert eocd+22==len(raw)
def lp(b):return struct.pack('<I',len(b))+b
chunks=[]
for section in (raw[:central],raw[central:eocd],raw[eocd:]):
    for offset in range(0,len(section),1024*1024):
        chunk=section[offset:offset+1024*1024];chunks.append(hashlib.sha256(b'\xa5'+struct.pack('<I',len(chunk))+chunk).digest())
digest=hashlib.sha256(b'\x5a'+struct.pack('<I',len(chunks))+b''.join(chunks)).digest()
alg=struct.pack('<I',0x0103)
signed=lp(lp(alg+lp(digest)))+lp(lp(cert.public_bytes(Encoding.DER)))+lp(b'')
sig=key.sign(signed,padding.PKCS1v15(),hashes.SHA256())
pub=cert.public_key().public_bytes(Encoding.DER,PublicFormat.SubjectPublicKeyInfo)
signer=lp(signed)+lp(lp(alg+lp(sig)))+lp(pub)
value=lp(lp(signer));pair=struct.pack('<QI',4+len(value),0x7109871a)+value
size=len(pair)+24;block=struct.pack('<Q',size)+pair+struct.pack('<Q',size)+b'APK Sig Block 42'
end=bytearray(raw[eocd:]);struct.pack_into('<I',end,16,central+len(block))
out.write_bytes(raw[:central]+block+raw[central:eocd]+end)
print('APK reempaquetado y firmado v2:',out.name)
