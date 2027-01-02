"""S01 direction, local frame numbers, half-open intervals."""
from plan import ROOT, validate, json_file
from learn import direct

VIEWS = {
    'paired':dict(position=[-2.7,-8.8,4.91],target=[0,.15,3.03],lens=48),
    'wide':dict(position=[-7,-7,3.35],target=[0,.19,2.49],lens=44),
    'detail':dict(position=[-1.05,-8,4.51],target=[0,-.62,3.19],lens=43)
}
INTENTIONS = [
    (0,30,'hook goal identity','Ra hiệu im lặng','Túi','Tay gần môi và túi vàng ở tiền cảnh'),
    (30,68,'gaze anticipation','Khựng lại, nghiêng vai','Hành lang rồi về túi','Mắt đổi hướng trước chân'),
    (68,128,'walk support','Hai bước rón rén','Túi','Thấy đế chân và sàn trong cùng khung'),
    (128,172,'contact cause','Bóp túi, giật mình, rụt tay','Liếc về cửa rồi hạ mắt','Túi nhăn trước khi Jax hoảng'),
    (172,222,'handling precision','Kéo khăn lên khi thì thầm','Khăn rồi mép túi','Khăn che thân, chừa mép'),
    (222,245,'reveal danger','Kéo tách mép','Canh cửa','Miếng khoai nhô lên giữa hai mép'),
    (245,265,'hold reaction','Thả vai, cười đắc ý','Nhìn xuống thành quả','Vẫn thấy khoai, chưa ăn'),
]
FACES = [(0,39),(34,40),(56,39),(128,14),(146,18),(155,40),(168,14),
         (172,25),(181,14),(193,25),(204,14),(222,40),(245,8)]
HEAD = 'Redhead | Head'


def design():
    plan=json_file(ROOT/'episodes/der-lautlose-snack/plan.json')
    plan['render_hold']=True
    spec,lounge,ending=plan['scenes']
    lounge['beats'][0].update(action='Jax bites. Cut on the crunch to Dad waking on the living-room sofa.',
        reaction='Dad sits bolt upright. Jax stops mid-chew.',mute_read='Match the jaw snapping shut to eyes snapping open.')
    lounge['beats'][1].update(action='Dad reaches the kitchen doorway, blocks the light and raises his much larger bag.',
        reaction='Jax opens the other half of his towel for Dad.',mute_read='Hold the stern look before the second bag enters.')
    ending['beats'][0].update(action='The light comes on. Mum steps through the same opening. Both bags vanish under one towel.',
        reaction='The towel rises into two unmistakable peaks.',mute_read='Both heads turn together as Mum appears.')
    ending['beats'][1].update(action='Mum sets down three bowls and pulls the largest to herself.',
        reaction='She bites loudly. Jax silently offers her the towel.',mute_read='Return to the opening quiet gesture, now directed at Mum.')
    events=[(34,'swish','Jax vụt nhìn ra cửa'),(146,'squeak','Giật mình khi túi nhăn'),
        (245,'ding','Tưởng đã thành công'),(313,'impact','Nhấn cú cắn, cắt sang bố bật dậy'),
        (442,'boom','Bố chắn sáng ở cửa'),(875,'tap','Mẹ đặt bát lớn xuống bàn'),(947,'impact','Mẹ lặp lại cú cắn')]
    plan['sound']=dict(background=json_file(ROOT/'audio-library.json')['files']['background']['sha256'],
                       effects=[dict(frame=f,id=k,why=w) for f,k,w in events],status='planned')
    from direction import validate_audio
    validate_audio(plan)
    spec['motions'][0].update(usage='reference_only',gait='custom supported steps on R6 pivots')
    intents=[dict(frames=[a,b],goals=g.split(),action=x,gaze=y,read=z) for a,b,g,x,y,z in INTENTIONS]
    spec['direction']=direct(json_file(ROOT/'lessons.json'),intents,VIEWS)
    spec['expressions']=[dict(frames=[a,b],misc=m) for (a,m),(b,_) in zip(FACES,FACES[1:]+[(265,None)])]
    probes=spec['probes']=[]
    def see(role,obj,a,b,point=(0,0,0),also=()):
        probes.append(dict(kind='visible',role=role,object=obj,point=list(point),frames=[a,b],
                           margin=.045,allow_hits=[obj,*also]))
    see('prop','Bag',0,30,also=['Seal L','Seal R','Badge','Crisp mark'])
    see('prop','Bag',128,172,also=['Badge','Crisp mark'])
    see('face',HEAD,30,68,[0,-.45,.01])
    see('face',HEAD,245,265,[0,-.45,.01])
    see('face',HEAD,0,265,[0,-.45,.01])
    see('hands','Towel',180,222,also=['Weave'])
    see('reveal','Chip',237,245)
    see('reveal','Chip',245,265)
    for s,side,sign,a,b in [('L','Left',-1,0,101),('R','Right',1,94,265)]:
        leg='Redhead | '+side+' Leg'
        see('feet',leg,68,128,[0,0,-.82],['Redhead | Left Leg','Redhead | Right Leg'])
        probes.append(dict(kind='plant',actor='redhead',foot=side.lower(),support='Floor',object=leg,
                           point=[0,sign*.435,-1],frames=[a,b],tolerance=.003))
        for start,end,target,point in [(140,147,'Bag',[sign*.50,.22,.39]),
                                        (185,215,'Hem '+s,[0,0,0]),(222,245,'Seal '+s,[sign*.22,.035,0])]:
            probes.append(dict(kind='contact',object='Redhead | '+side+' Arm',point=[-sign*.435,0,-1],
                               target=target,target_point=point,tolerance=.085,frames=[start,end]))
    return validate(plan)
