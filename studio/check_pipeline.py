"""Network-free production gate tests. Synthetic reports only. Never call a renderer."""
from copy import deepcopy
import base64
import hashlib
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import pipeline as g
from templates.original import compile_plan

EXAMPLE = g.read(g.STUDIO/'automation/ideas.example.json')


def proposal():
    pair = deepcopy(EXAMPLE)
    for i, idea in enumerate(pair['ideas']):
        idea['premise'] = 'Gate test only '+str(i)
        idea['logic'] = dict(
            push_by='Rex',
            actors={'Rex': dict(presence='Lunch line', goal='Take the seat', cue='Jax approaches',
                                seen=1, response='Shoves Jax', acts=1),
                    'Jax': dict(presence='School lunch', goal='Find a seat', cue='A shove',
                                seen=1, response='Pulls it out', acts=2)},
            relationship='Classmates at lunch', cause='There is space at the table',
            subscription='A classmate wants more lunch tips', without_ending='Jax still needs a seat')
        tactic = ['locks the seat shut', 'rips up the place card'][i]
        idea['logic']['bullying'] = dict(target='Sit down for lunch', intent='Exclude Jax from the group',
            escalator='Rex', tactic=tactic, beat=2, loss='Jax loses his place',
            exchange='Jax offers a tray. A friend nods. Jax makes space for two.')
        idea['beats'][1] = 'Rex '+tactic+' and laughs.'
        idea['hook'] = 'Rex shoves Jax near table '+str(i)
        idea['beats'][0] = '0–3 Rex shoves Jax at the seat'
        idea.update(risk=f'Hidden cue {i}', test=f'Check hand {i}', fallback=f'Hold wide {i}')
    return pair


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


class Gates(unittest.TestCase):
    def setUp(self):
        self.state = {'runs':[]}
        self.request = dict(spec='ep99', mode='preview', release=False, shots=[])
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def start(self):
        g.begin(self.state, 'ep99', proposal())
        self.run_data = g.active(self.state)

    def approve(self):
        self.start()
        g.record(self.state, 'ideas', dict(choice=1, owner_approved=True, reference='Test only'))

    def test_first_beat_requires_another_actor(self):
        for who in ('', 'Jax', 'Missing'):
            pair = proposal()
            pair['ideas'][1]['logic']['push_by'] = who
            with self.assertRaisesRegex(ValueError, 'push_by'):
                g.begin(self.state, 'ep99', pair)
        pair = proposal()
        pair['ideas'][0]['logic']['actors']['Rex']['acts'] = 2
        with self.assertRaisesRegex(ValueError, 'push_by'):
            g.begin(self.state, 'ep99', pair)

    def test_shove_alone_and_repeated_tactics(self):
        for patch_data in ({'target':''}, {'beat':1}, {'beat':True}, {'beat':4},
                           {'escalator':'Jax'}, {'exchange':''}, {'loss':''}, {'tactic':'shoves Jax'}):
            pair = proposal()
            pair['ideas'][0]['logic']['bullying'].update(patch_data)
            with self.assertRaises(ValueError):
                g.begin(self.state, 'ep99', pair)
        pair = proposal()
        pair['ideas'][0]['logic']['bullying']['tactic'] = 'pushes Jax again'
        pair['ideas'][0]['beats'][1] = 'Rex pushes Jax again'
        with self.assertRaisesRegex(ValueError, 'repeats'):
            g.begin(self.state, 'ep99', pair)
        del pair['ideas'][0]['logic']['bullying']
        with self.assertRaisesRegex(ValueError, 'beyond the push'):
            g.begin(self.state, 'ep99', pair)
        pair = proposal()
        pair['ideas'][1]['beats'][1] = 'Rex LOCKS the seat shut.'
        pair['ideas'][1]['logic']['bullying']['tactic'] = 'LOCKS the seat shut'
        with self.assertRaisesRegex(ValueError, 'repeats'):
            g.begin(self.state, 'ep99', pair)
        self.assertEqual(self.state, {'runs':[]})

    def test_fall_and_turn_taking_samples(self):
        from prevention import interaction, critical, performance_notes
        brief = g.read(g.STUDIO/'templates/original.example.json')
        self.assertEqual(interaction(brief), {'unplug'})
        for key, f in [('landing',8), ('imbalance',0), ('settle',27), ('sabotage',0),
                       ('reply',57), ('adjustment',True), ('cue',90)]:
            bad = deepcopy(brief)
            bad['interaction'][key][1] = f
            with self.assertRaises(ValueError):
                interaction(bad)
        with self.assertRaisesRegex(ValueError, 'interaction'):
            interaction(g.read(g.STUDIO/'templates/ep08.brief.json'))
        brief['shots'][1]['contacts'] = [5]
        brief['interaction']['adjustment'] = ['footbeat',5]
        with self.assertRaisesRegex(ValueError, 'footbeat'):
            critical(brief, ['unplug','encore'])
        for note in ('', 'BUG_049 BUG_050', 'BUG_049 okay BUG_050 okay'):
            with self.assertRaises(ValueError):
                performance_notes(note)
        performance_notes('BUG_049 knee lands before unplugging. BUG_050 Jax matches the stomp.')

    def test_prevention_before_build(self):
        from prevention import critical
        brief = g.read(g.STUDIO/'templates/original.example.json')
        for change in ({'contacts':[1]}, {'beat':'hook'}, {'contacts':[False]}):
            bad = deepcopy(brief)
            bad['shots'][0].update(change)
            with self.assertRaises(ValueError):
                compile_plan(bad)
        for patch_note in ({'shot':'unplug'}, {'shot':'unknown'}, {'test':' '}):
            bad = deepcopy(brief)
            bad['prevention']['BUG_048'].update(patch_note)
            with self.assertRaisesRegex(ValueError, 'BUG_048'):
                compile_plan(bad)
        with self.assertRaisesRegex(ValueError, 'prevention'):
            compile_plan(dict(brief, prevention={}))
        with self.assertRaisesRegex(ValueError, 'Unknown incident'):
            compile_plan(dict(brief, prevention=dict(brief['prevention'], BAD={})))
        with self.assertRaisesRegex(ValueError, 'encore'):
            critical(brief, ['unplug'])

    def test_live_roles_and_taps(self):
        import prevention as p
        brief = g.read(g.STUDIO/'templates/original.example.json')
        host, viewer = brief['shots'][1:3]
        viewer['assets'].append('live_lunch')
        with self.assertRaisesRegex(ValueError, 'live_view'):
            compile_plan(brief)
        host['live_view'] = 'host'
        viewer.update(live_view='viewer', phone_taps=[9])
        with self.assertRaisesRegex(ValueError, 'local contact'):
            compile_plan(brief)
        viewer['contacts'] = [9]
        with self.assertRaisesRegex(ValueError, 'BUG_044'):
            compile_plan(brief)
        brief['prevention']['BUG_044'] = dict(shot='wait', test='Viewer sees Ben and Follow')
        with self.assertRaisesRegex(ValueError, 'BUG_046'):
            compile_plan(brief)
        brief['prevention']['BUG_046'] = dict(shot='wait', test='Finger meets Follow')
        plan = compile_plan(brief)
        with self.assertRaisesRegex(ValueError, 'host'):
            p.critical(brief, ['unplug','wait','encore'])
        p.critical(brief, list(plan['spec']['scenes']))
        self.assertEqual(p.tap_frames(brief), {482:'wait'})
        sample = dict(bounds=[.2,.1,.4,.2], tip=[.3,.15,0])
        p.verify_taps(plan, 'wait', {'482':p.measure_tap(sample)})
        for bad in (None, dict(sample,bounds=[.5,.1,.7,.2]), dict(sample,tip=[.3,.15,-.02]),
                    dict(sample,tip=[.3,.15,.1]), dict(sample,tip=[float('nan'),.15,0])):
            with self.assertRaises(ValueError):
                p.verify_taps(plan, 'wait', {'482':bad})

    def test_two_original_ideas(self):
        for count in (0,1,3,5):
            with self.subTest(count=count), self.assertRaises(ValueError):
                g.ideas(dict(proposal(),ideas=(proposal()['ideas']*3)[:count]))
        duplicate = proposal()
        duplicate['ideas'][0]['hook'] = duplicate['ideas'][1]['hook']
        with self.assertRaises(ValueError):g.ideas(duplicate)
        with self.assertRaises(ValueError):g.ideas(EXAMPLE)
        with self.assertRaises(ValueError):g.ideas(proposal(),['Gate test only 1'])

    def test_logic_required_before_cost_for_fresh_ideas(self):
        legacy = proposal()
        for item in legacy['ideas']:
            del item['logic']
        g.ideas(legacy)
        del legacy['ideas'][0]['risk']
        with self.assertRaisesRegex(ValueError, 'logic review'):
            g.begin(self.state, 'ep99', legacy)
        for field in ('relationship', 'cause', 'subscription', 'without_ending'):
            draft = proposal()
            del draft['ideas'][1]['logic'][field]
            with self.assertRaisesRegex(ValueError, field):
                g.begin(self.state, 'ep99', draft)
        self.assertEqual(self.state, {'runs':[]})

    def test_motive_evidence_and_beat_order(self):
        for field in ('presence', 'goal', 'cue', 'response'):
            draft = proposal()
            draft['ideas'][0]['logic']['actors']['Jax'][field] = EXAMPLE['ideas'][0]['logic']['actors']['Jax'][field]
            with self.assertRaisesRegex(ValueError, field):
                g.check_logic(draft)
        for seen, acts in [(0,1), (2,1), (1,4), (True,2), (1,1.5), (None,2)]:
            draft = proposal()
            draft['ideas'][0]['logic']['actors']['Jax'].update(seen=seen, acts=acts)
            with self.assertRaisesRegex(ValueError, 'cue before'):
                g.check_logic(draft)

    def test_discarded_story_gaps(self):
        family = proposal()
        card = family['ideas'][0]
        card['beats'][0] = 'Mom arrives for an autograph and walks away.'
        card['logic']['actors']['Mom'] = dict(presence='Signing', goal='Support her son',
                                              cue='', seen=1, response='Leaves', acts=1)
        with self.assertRaisesRegex(ValueError, 'Mom needs cue'):
            g.check_logic(family)
        game = proposal()
        card = game['ideas'][0]
        card['hook'] = 'Mimi and Ziggy run a blindfold game with Jax.'
        card['logic']['relationship'] = ''
        for rival in ('Mimi','Ziggy'):
            with self.assertRaisesRegex(ValueError, 'motive for '+rival):
                g.check_logic(game)
            card['logic']['actors'][rival] = deepcopy(card['logic']['actors']['Jax'])
        with self.assertRaisesRegex(ValueError, 'relationship'):
            g.check_logic(game)

    def test_risk_before_new_pitch_only(self):
        old = proposal()
        for idea in old['ideas']:
            for key in ('risk', 'test', 'fallback'):
                del idea[key]
        g.ideas(old)  # Historical reading and existing choices still work.
        for key in ('risk', 'test', 'fallback'):
            for value in (' ', EXAMPLE['ideas'][1][key], None):
                pair = proposal()
                pair['ideas'][1][key] = value
                with self.assertRaisesRegex(ValueError, 'Idea 2 needs'):
                    g.begin(self.state,'ep99',pair)
                self.assertEqual(self.state, {'runs':[]})
        duplicate = proposal()
        duplicate['ideas'][0]['test'] = duplicate['ideas'][0]['risk']
        with self.assertRaisesRegex(ValueError, 'repeats'):
            g.begin(self.state,'ep99',duplicate)

    def test_preserve_earlier_cuts(self):
        for ep in ('ep01','ep05','ep05v3','ep04v1','ep0010','../ep99'):
            with self.assertRaises(ValueError):g.validate_id(ep)
        g.validate_id('ep99v2')
        g.validate_id('ep10')

    def test_locked_without_decision(self):
        with self.assertRaises(ValueError):g.authorize(self.request,self.state)
        self.start()
        with self.assertRaises(ValueError):g.record(self.state,'ideas',dict(choice=2,owner_approved=False))
        with self.assertRaises(ValueError):g.authorize(self.request,self.state)
        with self.assertRaises(ValueError):g.record(self.state,'prepare',{})
        with self.assertRaises(ValueError):g.begin(self.state,'ep98',proposal())
        self.assertFalse(self.run_data['events'])

    def test_changed_choice_and_out_of_order(self):
        self.approve()
        with self.assertRaises(ValueError):g.record(self.state,'finish',{})
        with self.assertRaises(ValueError):g.authorize(self.request,self.state)
        self.run_data['events'][0]['choice']=2
        with self.assertRaises(ValueError):g.validate(self.state)

    def test_wrong_or_reused_signature(self):
        self.start()
        key, pub, msg = [self.folder/n for n in ('test.key','test.pub','test.txt')]
        subprocess.run(['openssl','genpkey','-algorithm','Ed25519','-out',key],check=True)
        subprocess.run(['openssl','pkey','-in',key,'-pubout','-out',pub],check=True)
        msg.write_text(g.challenge(self.run_data,1))
        sig=base64.b64encode(subprocess.check_output(['openssl','pkeyutl','-sign','-rawin',
                                                      '-inkey',key,'-in',msg])).decode()
        with self.assertRaises(ValueError):g.record(self.state,'ideas',dict(choice=1),sig)
        signer = g.owner.verify
        with patch.object(g.owner,'verify',lambda m,s: signer(m,s,pub)):
            with self.assertRaises(ValueError):g.record(self.state,'ideas',dict(choice=2),sig)
            g.record(self.state,'ideas',dict(choice=1),sig)
            with self.assertRaises(ValueError):g.record(self.state,'prepare',{},sig)
            other = dict(self.run_data,episode='ep98',events=[])
            with self.assertRaises(ValueError):g.owner.verify(g.challenge(other,1),sig)
            g.validate(self.state)

    def test_library_waits(self):
        self.approve()
        with patch.object(g,'library',return_value={'speculative':'asset'}):
            with self.assertRaisesRegex(ValueError,'register assets'):
                g.record(self.state,'prepare',{})

    def test_old_sound_and_missing_listening(self):
        with self.assertRaises(ValueError):
            g.sound(dict(music_start_frame=0,music_speed=.82,original_pitch=False,
                         cues=[dict(clip='click_run',speed=1.5,track='effects'),
                               dict(clip='tap',track='effects',source_episode='ep98')]),'ep99')
        self.approve()
        g.record(self.state,'prepare',dict(plan='a'*64,critical=['first'],staging='Set',reuse='Existing'))
        g.record(self.state,'preview',dict(picture='a'*64,runs=[1],notes='Test',shots=['first']))
        with self.assertRaisesRegex(ValueError,'listen'):
            g.record(self.state,'finish',dict(run=4,notes='Test',watched=True,listened=False,
                                              audio='a'*64,master='b'*64,source='c'*64))

    def test_all_steps_and_stale_artifact(self):
        f=self.folder
        brief=g.read(g.STUDIO/'templates/original.example.json')
        brief['premise']=proposal()['ideas'][0]['premise']
        plan=compile_plan(brief)
        put(f/'automation/ideas.example.json',EXAMPLE)
        with patch.object(g,'STUDIO',f), patch.object(g,'fingerprint',return_value='f'*64):
            self.approve()
            put(f/'templates/ep99.brief.json',brief)
            put(f/'episodes/ep99.scenes.json',plan['spec'])
            put(f/'episodes/ep99.json',dict(frame_count=plan['clock']['END']))
            for name in ['episodes/ep99.py','episodes/ep99_clock.py','render99.py','mix99.py',
                         'check_ep99.py','check_routes99.py']:
                (f/name).touch()
            visual={k:g.digest(v) for k,v in plan['spec']['scenes'].items()}
            g.record(self.state,'prepare',dict(plan=g.digest(plan),critical=['unplug','encore'],
                                              staging='Test layout',reuse='Catalog checked'))
            with patch.object(g,'visual',return_value=visual):
                evidence=g.authorize(self.request,self.state)
                master=dict(self.request,mode='auto')
                with self.assertRaises(ValueError):g.authorize(master,self.state)
                with self.assertRaises(ValueError):g.authorize(dict(self.request,spec='ep98'),self.state)
                with self.assertRaises(ValueError):g.authorize(dict(self.request,release=True),self.state)
                def artifact(number,folder):
                    (folder/'review-1.jpg').write_bytes(b'test')
                    return dict(evidence,review_frames=list(range(plan['clock']['END'])),
                                shots=['unplug'] if number==1 else list(visual))
                with patch.object(g,'artifact',artifact):
                    notes = 'BUG_040 shoulder visible. BUG_048 crowd follows the beat. BUG_049 knee lands. BUG_050 Jax answers.'
                    with self.assertRaisesRegex(ValueError, 'BUG_048'):
                        g.preview(self.run_data,[2],'BUG_040 visible')
                    with self.assertRaisesRegex(ValueError, 'missing or stale'):
                        g.preview(self.run_data,[1],notes)
                    g.record(self.state,'preview',g.preview(self.run_data,[2],notes))
                self.assertEqual(g.authorize(master,self.state)['mode'],'auto')
                with self.assertRaises(ValueError):g.authorize(self.request,self.state)
                visual['unplug']='changed'
                with self.assertRaises(ValueError):g.authorize(master,self.state)
                visual['unplug']=g.digest(plan['spec']['scenes']['unplug'])
                with patch.object(g,'artifact',return_value=evidence):
                    with self.assertRaises(ValueError):g.finish(self.state,1,'Test',True,True)
                report=g.authorize(master,self.state)
                data=b'fixture only'
                def movie(number,folder):
                    put(folder/'audio.json',dict(music_speed=.82,music_start_frame=0,original_pitch=False,
                        cues=[dict(clip='click_run',frame=524,speed=1.5,track='effects'),
                              dict(clip='fixture',frame=0,track='effects',source_episode='ep99')]))
                    return dict(report,audio_sha256='a'*64)
                with patch.object(g,'artifact',movie),patch('postflight.validate',
                        return_value=dict(sha256=hashlib.sha256(data).hexdigest())):
                    result = g.finish(self.state,3,'Test',True,True)
                    with self.assertRaisesRegex(ValueError, 'BUG_049'):
                        g.record(self.state,'finish',result)
                    g.record(self.state,'finish',dict(result, notes=notes))
                put(f/'episodes/ep99.usage.json',plan['usage'])
                with patch('catalog.validate'),patch('catalog.lookup',side_effect=lambda k:(None,{'id':k})):
                    url=g.RAW+'a'*40+'/fixture.mp4'
                    with patch('urllib.request.urlopen',return_value=BytesIO(b'wrong')):
                        with self.assertRaises(ValueError):g.archive(self.run_data,url,'Test')
                    with patch('urllib.request.urlopen',return_value=BytesIO(data)):
                        g.record(self.state,'archive',g.archive(self.run_data,url,'Test'))
                self.assertEqual(len(self.run_data['events']),5)
                with self.assertRaises(ValueError):g.authorize(master,self.state)
                with self.assertRaises(ValueError):g.begin(self.state,'ep98',proposal())
                with self.assertRaises(ValueError):g.begin(self.state,'ep98',dict(proposal(),why='edited'),'ep99')
                fresh = proposal()
                for card in fresh['ideas']:
                    card['premise'] += ' another premise'
                with self.assertRaisesRegex(ValueError, 'previous episode'):
                    g.begin(self.state,'ep98',fresh)
                g.begin(self.state,'ep98',proposal(),'ep99')
                with self.assertRaises(ValueError):
                    g.record(self.state,'ideas',dict(choice=1,owner_approved=True,reference='Test'))
                with self.assertRaises(ValueError):
                    g.record(self.state,'ideas',dict(choice=2,owner_approved=False,reference='Test'))
                g.record(self.state,'ideas',dict(choice=2,owner_approved=True,reference='Second assignment'))
                self.assertEqual(g.active(self.state)['events'][0]['choice'],2)
                with self.assertRaises(ValueError):
                    g.remaining_choice(self.state['runs'],'ep99',proposal())
                put(f/'episodes/ep99.usage.json',{})
                with self.assertRaises(ValueError):g.validate(self.state)


class Redirection(unittest.TestCase):
    def test_revision_requires_same_version_family_and_approved_script(self):
        pair=proposal()
        prior=dict(episode='ep98v2',proposal=pair,events=[dict(owner_approved=True,choice=2)]+[{}]*4)
        self.assertEqual(g.revision_choice([prior],'ep98v2','ep98v3',pair),2)
        for dest in ['ep98','ep98v2','ep99v3']:
            with self.assertRaises(ValueError):g.revision_choice([prior],'ep98v2',dest,pair)
        with self.assertRaises(ValueError):
            g.revision_choice([prior],'ep98v2','ep98v3',dict(pair,why='edited'))
        prior['events'][0]['owner_approved']=False
        with self.assertRaises(ValueError):g.revision_choice([prior],'ep98v2','ep98v3',pair)

    def test_pose_evidence(self):
        p=dict(traveler='k',partner='j',turn=['go'],walk=['go'],camera=['go'],pair=['go'])
        spec=dict(scenes={'go':dict(frames=[0,3])})
        rows={str(i):[12*i,4,0,8,{'k':[-25-30*i,-78,6-i,0,20*i],
                                  'j':[60,80,0,0,0]}] for i in range(3)}
        def check(r):return g.performance.verify(p,spec,r,range(3))
        self.assertEqual(check(rows)['samples'],3)
        for field in ['camera','scale','count','head_only','no_gaze','slide','missing']:
            data=deepcopy(rows)
            for row in data.values():
                if field=='camera':row[0]=0
                if field=='scale':row[2]=.19
                if field=='count':row[3]=0
                if field=='head_only':row[4]['k'][0]=0
                if field=='no_gaze':row[4]['j'][1]=-80
                if field=='slide':row[4]['k'][4]=0
            if field=='missing':data.pop('1')
            with self.assertRaises(ValueError,msg=field):check(data)

    def test_independent_performance_notes(self):
        with self.assertRaises(ValueError):
            g.performance.findings('BUG_053 OK BUG_054 OK BUG_055 OK')


if __name__=='__main__':
    unittest.main(verbosity=2)
