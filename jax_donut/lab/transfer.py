"""One-time encrypted delivery. Only the ephemeral runner holds the receiving key."""
import os, io, sys, zipfile, hashlib, subprocess as sp
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey as Key, X25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes,serialization as ser
def pub(k):
    return k.public_key().public_bytes(ser.Encoding.Raw,ser.PublicFormat.Raw)
def cipher(k,p):
    shared=k.exchange(X25519PublicKey.from_public_bytes(p))
    return AESGCM(HKDF(hashes.SHA256(),32,None,b'jax-next-once').derive(shared))
def git(*args,data=None):
    return sp.check_output(['git',*args],input=data).decode().strip()
mode=sys.argv[1]
if mode=='send':
    run,peer,root=sys.argv[2:]
    root=Path(root)
    names=Path(__file__).with_name('faces.txt').read_text().splitlines()
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w',8) as z:
        with zipfile.ZipFile(next(root.rglob('Roblox Starter Rigs.zip'))) as a:
            z.writestr('rig.blend',a.read('Roblox Starter Rigs/Rigs/Starter_Blocky_Rig.blend'))
        with zipfile.ZipFile(next(root.rglob('Roblox HD Faces.zip'))) as a:
            for i,n in enumerate(names):
                z.writestr(f'{i}.png',a.read('Roblox HD Faces/'+n+'.png'))
    k=Key.generate()
    nonce=os.urandom(12)
    encrypted=pub(k)+nonce+cipher(k,bytes.fromhex(peer)).encrypt(nonce,stream.getvalue(),run.encode())
    blob=git('hash-object','-w','--stdin',data=encrypted)
    tree=git('mktree',data=f'100644 blob {blob}\tsealed\n'.encode())
    commit=git('commit-tree',tree,'-m','One-use encrypted inputs')
    git('push','origin',commit+':refs/heads/lab-inbox-'+run)
else:
    tmp=Path(os.environ['RUNNER_TEMP'])
    private=tmp/'single.key'
    if mode=='init':
        k=Key.generate()
        private.write_bytes(k.private_bytes(ser.Encoding.Raw,ser.PrivateFormat.Raw,ser.NoEncryption()))
        private.chmod(0o600)
        (tmp/'public.txt').write_text(pub(k).hex())
        print('peer='+pub(k).hex())
    else:
        run=os.environ['GITHUB_RUN_ID']+'-'+os.environ['PART']
        key=Key.from_private_bytes(private.read_bytes())
        private.unlink()
        data=sp.check_output(['git','show','FETCH_HEAD:sealed'])
        plain=cipher(key,data[:32]).decrypt(data[32:44],data[44:],run.encode())
        with zipfile.ZipFile(io.BytesIO(plain)) as z:
            for name in ['rig.blend']+[f'{i}.png' for i in range(30)]:
                (tmp/name).write_bytes(z.read(name))
        assert hashlib.sha256((tmp/'rig.blend').read_bytes()).hexdigest()=='6f96b429484ef276c6b60249a170fbdad39ad6ea2514b1d1a2f70d1c599ca06e'
