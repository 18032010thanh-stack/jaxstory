"""Exact existing R16 authoring source overlay, adds only R17 source material/light call."""
import sys,hashlib
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);raw=src.read_bytes();assert hashlib.sha256(raw).hexdigest()=='9cd1f6dcaccda8e675004f4d0fc41db989fcd4a8585934bed3367c33171c50cf'
needle=b'    apply_owner_bright_cartoon(S)\n';assert raw.count(needle)==1
new=needle+b'    pack_stage_data()\n    from source_look_r17 import apply_source_look\n    apply_source_look(S,output_proof=arg.output.parent/"source-look-r17-author-proof.json")\n'
dst.write_bytes(raw.replace(needle,new));print('Exact R16 source action preserved and only source-specific material/light call attached')
