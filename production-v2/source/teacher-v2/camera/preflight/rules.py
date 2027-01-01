"""Teacher39 technical contracts. No Blender or image dependencies."""
import math
def faults(r):
    bad=[]
    def require(ok,code):
        if not ok:bad.append(code)
    require(r['k']==0 and r['f']==2*r['i'] and 0<=r['i']<1180,'CLOCK')
    if r['engine']=='CYCLES':
        require(r['spp']>=6 and r['denoise'],'NOISE')
        require(not r['animated'],'SEED_FLICKER')
    if r['n']==2:require(r['hardware']>=15,'MIC_DETAIL')
    require(r['res']==[1080,1920,100],'RESOLUTION')
    require(all(math.isfinite(x) for x in r['pos']) and math.dist(r['pos'],[0]*3)>.001
            and 1<=r['lens']<=250 and (r['n'] in (0,8,12) or r['delta']<3),'CAMERA')
    require(r['led']==r['led0'],'LED')
    if r['n'] in (12,14,17,20):
        require(bool(r['led']) and r['led'][0]=='Personal mic LED stays ON','TRANSMITTER')
    if r['source'] is not None:require(r['actor']==r['source'],'V1_FACE')
    require(r['block_style'],'BLOCK_STYLE')
    require(not r['locale_leaks'],'DE_CH_TEXT')
    require(not r["old_name"],"VI_NAME")
    require(not r['backwards'],'TEXT')
    for role,name in {'Redhead':'11-body.png','Davis':'12-body.png','Principal':'13-body.png'}.items():
        if role in r['wardrobe']:require(r['wardrobe'][role]==name,'CLOTH_'+role)
    if r['n']==0:
        require({'Redhead','Davis'}<=r['wardrobe'].keys() and bool(r['source']),'CAST')
        require(len(r['books'])==4,'BOOKS')
        require(len(r['feet'])==2 and all(abs(z-.01)<.05 for z in r['feet'])
                and all(abs(a)%360<2 for a in r['angles']),'STANDING')
    require(math.isfinite(r['exposure']) and r['exposure']>=-1.5,'EXPOSURE')
    return bad

def holds(rows):
    result=[]
    for i,r in enumerate(rows):
        if not i or r['state']!=rows[i-1]['state'] or r['n']!=rows[i-1]['n']:start=i
        if i-start==14:result.append(rows[start]['i'])
    return result
