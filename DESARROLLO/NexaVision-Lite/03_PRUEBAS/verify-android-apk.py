"""Independent verification of APK v2/v3 RSA SHA-256 signature and data digest."""
import hashlib, struct, zipfile, sys
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import padding
p=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'INSTALADORES/Android/NexaVision-Lite-Android-0.7.0-prueba.apk'
data=p.read_bytes()
with zipfile.ZipFile(p) as z:
    assert z.testzip() is None
    assert z.read('classes.dex').startswith(b'dex\n')
    assert z.read('AndroidManifest.xml')[:4]==b'\x03\x00\x08\x00'
    print('OK CRC, DEX and binary manifest; entries:',len(z.namelist()))
    print('Native libraries:',sum(n.startswith('lib/') for n in z.namelist()))
print('SHA256:',hashlib.sha256(data).hexdigest())
eocd=data.rfind(b'PK\x05\x06')
assert eocd>=0 and eocd+22+struct.unpack_from('<H',data,eocd+20)[0]==len(data)
central=struct.unpack_from('<I',data,eocd+16)[0]
assert data[central-16:central]==b'APK Sig Block 42'
size=struct.unpack_from('<Q',data,central-24)[0]
start=central-size-8
assert struct.unpack_from('<Q',data,start)[0]==size
def lp(b,i=0):
    n=struct.unpack_from('<I',b,i)[0]
    end=i+4+n
    assert end<=len(b)
    return b[i+4:end],end
pos=start+8
verified=0
while pos<central-24:
    n=struct.unpack_from('<Q',data,pos)[0]
    kind=struct.unpack_from('<I',data,pos+8)[0]
    val=data[pos+12:pos+8+n]
    pos+=8+n
    if kind not in (0x7109871a,0xf05368c0):continue
    signers,_=lp(val)
    signer,finish=lp(signers);assert finish==len(signers)
    signed,j=lp(signer)
    if kind==0xf05368c0:
        min_sdk,max_sdk=struct.unpack_from('<II',signer,j);j+=8
        print('v3 signer SDK interval:',min_sdk,max_sdk)
    signatures,j=lp(signer,j)
    pub,j=lp(signer,j);assert j==len(signer)
    digs,k=lp(signed);certs,k=lp(signed,k)
    cert,_=lp(certs)
    cert=x509.load_der_x509_certificate(cert)
    assert cert.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)==pub
    record,_=lp(signatures)
    alg=struct.unpack_from('<I',record)[0]
    sig,_=lp(record,4)
    assert alg in (0x0101,0x0103),hex(alg)
    pad=padding.PKCS1v15() if alg==0x0103 else padding.PSS(mgf=padding.MGF1(hashes.SHA256()),salt_length=32)
    cert.public_key().verify(sig,signed,pad,hashes.SHA256())
    digestrecord,_=lp(digs);assert struct.unpack_from('<I',digestrecord)[0]==alg
    expected,_=lp(digestrecord,4)
    end=bytearray(data[eocd:]);struct.pack_into('<I',end,16,start)
    chunks=[]
    for section in (data[:start],data[central:eocd],end):
        for offset in range(0,len(section),1024*1024):
            chunk=section[offset:offset+1024*1024]
            chunks.append(hashlib.sha256(b'\xa5'+struct.pack('<I',len(chunk))+chunk).digest())
    actual=hashlib.sha256(b'\x5a'+struct.pack('<I',len(chunks))+b''.join(chunks)).digest()
    assert actual==expected
    print('OK signature and signed APK data digest:',hex(kind),'certificate:',cert.fingerprint(hashes.SHA256()).hex())
    verified+=1
assert verified
print('No device installation tested.')
