from pathlib import Path
import hashlib,os
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.fernet import Fernet
folder=Path(os.environ['SOURCE_DIR'])
key=serialization.load_pem_private_key((folder/'ephemeral.pem').read_bytes(),password=None)
for ep,h in [('slipper','858081d80f674dd3f87313e3d3d0fcb2227ee45ff66bd906ad453104df575ccb'),
             ('pick-dad','a3e6343d0fe286eb1ab4a21549f554f2ad5bf39a6d8568d1f0c6d65dce742306')]:
    data=(folder/(ep+'.enc')).read_bytes()
    k=key.decrypt(data[:384],padding.OAEP(mgf=padding.MGF1(hashes.SHA256()),algorithm=hashes.SHA256(),label=None))
    audio=Fernet(k).decrypt(data[384:])
    assert hashlib.sha256(audio).hexdigest()==h
    (folder/(ep+'.m4a')).write_bytes(audio)
