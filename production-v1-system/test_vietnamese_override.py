"""Data-only policy tests, no render; generated synthetic evidence."""
from pathlib import Path
from tempfile import TemporaryDirectory
from copy import deepcopy
import json,hashlib
import family_policy as f
def write(root,name,data):
    p=root/name;p.write_text(data)
    return {'path':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def verify():
    with TemporaryDirectory() as d:
        p=Path(d)
        script=write(p,'script.txt','Synthetic language-policy fixture.')
        a={'schema':1,'scope':'episode_specific_owner_language_override','project_id':'jax_family','episode_id':'fixture-ep','source_sha256':'a'*64,'script':'vi','voice':'vi','subtitle':'vi','owner_message_ref':'synthetic-test-only','decision':'synthetic owner approval test'}
        approval=write(p,'approval.json',json.dumps(a))
        c={'project':{'id':'jax_family','lifecycle':'new'},'source_sha256':'a'*64,'language_policy':{'mode':f.FAMILY_VI_MODE,'episode_id':'fixture-ep','script':'vi','voice':'vi','subtitle':'vi','why':'synthetic test','owner_approval':approval},'dialogue_script':script,'script_language_review':'synthetic test only'}
        s={'episode':'fixture-ep','resolution':[1080,1920]}
        deps=['script.txt','approval.json']
        out=f.language(p,c,s,deps)
        assert out['delivery_language']=='vi' and out['owner_language_approval_sha256']==approval['sha256']
        en=deepcopy(c);en['language_policy']={'mode':f.EN_MODE,'script':'en','voice':'en','subtitle':'en'}
        assert f.language(p,en,s,deps)['delivery_language']=='en'
        hist=deepcopy(c);hist['project']['lifecycle']='historic';hist['language_policy']['mode']=f.HISTORIC_MODE;hist['language_policy']['historic_system_commit']=f.LEGACY_VI_SYSTEM
        assert f.language(p,hist,s,deps)['delivery_language']=='vi'
        rejects=[]
        def bad(label,mut):
            obj,ss,dd,aa=deepcopy(c),deepcopy(s),list(deps),deepcopy(a)
            mut(obj,ss,dd,aa)
            ref=write(p,'approval.json',json.dumps(aa))
            if obj['language_policy'].get('owner_approval')==approval:obj['language_policy']['owner_approval']=ref
            try:f.language(p,obj,ss,dd)
            except (ValueError,KeyError,TypeError):rejects.append(label)
            else:raise AssertionError(label)
        bad('wrong approval source',lambda c,s,d,a:a.update(source_sha256='b'*64))
        bad('wrong approval episode',lambda c,s,d,a:a.update(episode_id='elsewhere'))
        bad('wrong job episode',lambda c,s,d,a:s.update(episode='elsewhere'))
        bad('missing dependency',lambda c,s,d,a:d.remove('approval.json'))
        bad('unbound approval hash',lambda c,s,d,a:c['language_policy']['owner_approval'].update(sha256='b'*64))
        bad('wrong project',lambda c,s,d,a:c['project'].update(id='other'))
        bad('wrong lifecycle',lambda c,s,d,a:c['project'].update(lifecycle='historic'))
        bad('wrong spoken language',lambda c,s,d,a:c['language_policy'].update(voice='en'))
        bad('approval language mismatch',lambda c,s,d,a:a.update(subtitle='en'))
        bad('empty owner message',lambda c,s,d,a:a.update(owner_message_ref=''))
        bad('missing dialogue review',lambda c,s,d,a:c.update(script_language_review=''))
        bad('new historic bypass',lambda c,s,d,a:c['language_policy'].update(mode=f.HISTORIC_MODE,historic_system_commit=f.LEGACY_VI_SYSTEM))
        print(json.dumps({'pass':['new scoped VI','English default','existing historic'],'rejected':rejects,'no_render':True}))
if __name__=='__main__':verify()
