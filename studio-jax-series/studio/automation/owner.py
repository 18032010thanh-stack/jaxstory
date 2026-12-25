"""Create an offline owner signing file. Only the public key belongs in Git."""
import base64
import os
from pathlib import Path
import subprocess
import sys
import tempfile

PUBLIC = Path(__file__).with_name('owner.pub')


def verify(challenge, signature, public=PUBLIC):
    with tempfile.TemporaryDirectory() as tmp:
        message, signed = Path(tmp)/'challenge', Path(tmp)/'signature'
        message.write_bytes(challenge.encode())
        signed.write_bytes(base64.b64decode(signature, validate=True))
        p = subprocess.run(['openssl','pkeyutl','-verify','-rawin','-pubin','-inkey',public,
                            '-in',message,'-sigfile',signed], capture_output=True)
        if p.returncode:
            raise ValueError('Invalid owner authorization for this step')


def create(target, public=PUBLIC):
    if Path(__file__).resolve().parents[2] in target.resolve().parents:
        raise ValueError('Keep the private file outside the checkout')
    if target.exists() or public.exists():
        raise ValueError('Key already exists')
    template = Path(__file__).with_name('owner.template.html').read_text()
    secret = subprocess.check_output(['openssl','genpkey','-algorithm','Ed25519','-outform','DER'])
    pem = subprocess.check_output(['openssl','pkey','-inform','DER','-pubout'], input=secret)
    with open(target, 'x', opener=lambda path, flags: os.open(path, flags, 0o600)) as f:
        f.write(template.replace('PRIVATE_KEY_PLACEHOLDER', base64.b64encode(secret).decode()))
    with open(public, 'xb') as f:
        f.write(pem)


if __name__ == '__main__':
    create(Path(sys.argv[1]))
