from cryptography.hazmat.primitives.asymmetric import rsa,padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes, serialization
from pathlib import Path
import json,os,hashlib,base64,sys,time,urllib.request

def canonical(obj):return json.dumps(obj,sort_keys=True,separators=(",",":")).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def enc64(b):return base64.b64encode(b).decode("ascii")
def dec64(s):return base64.b64decode(s,validate=True)
def fingerprint(pub):return digest(pub.public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo))
def keygen(private,pub):
    key=rsa.generate_private_key(public_exponent=65537,key_size=3072)
    with os.fdopen(os.open(private,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),'wb') as f:
        f.write(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
    Path(pub).write_bytes(key.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo))
    return fingerprint(key.public_key())
def oaep():return padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),algorithm=hashes.SHA256(),label=b'JAX-FAMILY-TRANSPORT-V1')
def encrypt(pubpath,raw,context):
    pub=serialization.load_pem_public_key(Path(pubpath).read_bytes())
    if not isinstance(pub,rsa.RSAPublicKey) or pub.key_size <3072:raise ValueError('key type')
    key=AESGCM.generate_key(bit_length=256);nonce=os.urandom(12)
    header={'schema':1,'suite':'RSA-OAEP-SHA256/AES-256-GCM','recipient':fingerprint(pub),'context':context}
    return canonical({'header':header,'wrapped':enc64(pub.encrypt(key,oaep())),'nonce':enc64(nonce),'ciphertext':enc64(AESGCM(key).encrypt(nonce,raw,canonical(header)))})
def decrypt(privpath,blob,expected):
    obj=json.loads(blob);header=obj['header']
    key=serialization.load_pem_private_key(Path(privpath).read_bytes(),password=None)
    if header!={'schema':1,'suite':'RSA-OAEP-SHA256/AES-256-GCM','recipient':fingerprint(key.public_key()),'context':expected}:raise ValueError('authenticated context mismatch')
    aes=key.decrypt(dec64(obj['wrapped']),oaep())
    return AESGCM(aes).decrypt(dec64(obj['nonce']),dec64(obj['ciphertext']),canonical(header))
def envctx():
    return {'repository':os.environ['GITHUB_REPOSITORY'],'run_id':os.environ['GITHUB_RUN_ID'],'run_attempt':os.environ['GITHUB_RUN_ATTEMPT'],'job':os.environ['GITHUB_JOB'],'workflow_commit':os.environ['GITHUB_SHA']}
def runner_key(folder):
    folder=Path(folder);folder.mkdir(mode=0o700,parents=True,exist_ok=False);pub=folder/'public'
    pub.mkdir()
    fpr=keygen(folder/'runner-private.pem',pub/'runner-public.pem')
    ctx=envctx();ctx['challenge']=os.urandom(32).hex()
    (pub/'context.json').write_bytes(canonical({'context':ctx,'fingerprint':fpr}))
def wait_probe(folder,rootpub,url):
    folder=Path(folder);ctx=json.loads((folder/'public/context.json').read_bytes())['context'];assert all(ctx[k]==v for k,v in envctx().items())
    for _ in range(90):
        try:
            req=urllib.request.Request(url+'?nonce='+str(time.time_ns()),headers={'Cache-Control':'no-cache','User-Agent':'jax-transport-probe'})
            with urllib.request.urlopen(req,timeout=8) as response: blob=dec64(response.read().decode().strip())
            raw=decrypt(folder/'runner-private.pem',blob,{**ctx,'direction':'in'})
            assert raw==canonical({'scope':'synthetic-code-only','challenge':ctx['challenge']})
            result=canonical({'scope':'synthetic-code-only','challenge':ctx['challenge'],'input_sha256':digest(raw),'result':'verified'})
            (folder/'output.enc').write_bytes(encrypt(rootpub,result,{**ctx,'direction':'out'}))
            print('JAX_ENCRYPTED_TRANSPORT_SYNTHETIC_PASS')
            return
        except Exception:time.sleep(5)
    raise RuntimeError('encrypted probe input unavailable or invalid')
if __name__=='__main__':
    c=sys.argv[1]
    if c=='keygen':print(keygen(*sys.argv[2:]))
    elif c=='runner-key':runner_key(*sys.argv[2:])
    elif c=='wait-probe':wait_probe(*sys.argv[2:])
    else:raise ValueError('unknown command')

