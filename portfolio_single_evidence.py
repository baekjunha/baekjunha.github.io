#!/usr/bin/env python3
"""Apply the single-evidence layout to portfolio/index.html. No Git writes/network."""
import argparse, datetime, json, pathlib, re, shutil, sys

MARKER = 'portfolio-single-evidence-v1'
CARDS = ('control', 'rokoko', 'vp-shoot')
VIDEOS = ('demo-timeline','demo-tracking','demo-mocap','demo-pc-ipad','demo-camera-controls','demo-content','demo-reviewpad','demo-retarget','demo-cinecamera')

CSS = '''<style id="portfolio-single-evidence-v1">
.diagram-card .evidence-layout {display:grid;grid-template-columns:minmax(0,2fr) minmax(0,3fr);gap:clamp(16px,2.5vw,32px);align-items:start}
.diagram-card .evidence-left,.diagram-card .node-detail {min-width:0}
.diagram-card .node-detail {margin:0;padding:0 0 0 22px;border-top:0;border-left:1px solid var(--line)}
.diagram-card .node-detail>strong {display:block;font-size:19px;color:var(--accent);margin:0 0 6px}
.diagram-card .node-detail>p {margin:0 0 14px;line-height:1.65}
.diagram-card .diagram-hint {font-size:13px;font-weight:500;margin:8px 0;padding:0;border:0;background:transparent;color:var(--muted)}
.diagram-card .diagram-buttons {margin:8px 0 0;gap:6px}
.diagram-card .diagram-buttons button {font-size:13px;padding:6px 9px}
.diagram-card .diagram-buttons button[aria-pressed=true] {background:var(--board);border-color:var(--board);color:#fff}
.diagram-card .mermaid svg {width:100%;max-width:100%!important;height:auto}
.diagram-card .node-detail .single-stage {width:100%;min-width:0;aspect-ratio:16/9;display:grid;place-items:center;background:#eeeae3;border:1px solid var(--line);border-radius:7px;overflow:hidden}
.diagram-card .node-detail .single-stage :is(img,video) {display:block;width:100%;height:100%;max-width:100%;max-height:100%;margin:0;border:0;border-radius:0;object-fit:contain;background:transparent}
.diagram-card .node-detail .single-stage video {background:#20201e}
.diagram-card .node-detail .single-stage img {cursor:zoom-in}
.diagram-card .node-detail .evidence,.diagram-card .node-detail .node-photo {margin:0}
.diagram-card .node-detail figcaption {margin:7px 0 0;font-size:13px;color:var(--muted);text-align:left;line-height:1.5}
.diagram-card .node-detail figcaption strong {font-size:13px;display:inline}
.diagram-card .node-detail .media-switch {display:flex;gap:8px;align-items:center;justify-content:center;margin:10px 0 0;font-size:13px}
.diagram-card .node-detail .media-switch button {border:1px solid var(--line);border-radius:5px;background:var(--paper);padding:5px 10px;cursor:pointer;color:var(--ink);font:inherit}
.diagram-card .node-detail .media-switch button:disabled {opacity:.35;cursor:default}
.hero .skills > div {display:block;padding-block:12px}
.hero .skills > div > span {display:block}
@media(max-width:760px){.diagram-card .evidence-layout {grid-template-columns:minmax(0,1fr);gap:18px}.diagram-card .node-detail {padding:15px 0 0;border-left:0;border-top:1px solid var(--line)}}
</style>'''

# Existing videos are moved, not copied or transcoded. A fallback is explicitly
# identified as related material when there is no direct evidence for that node.
MAP = {
 'control': {'ALL': ['demo-timeline'], 'PC':['demo-pc-ipad'], 'IPAD':['demo-camera-controls','demo-pc-ipad'], 'CAM':['demo-timeline'], 'OUT':['demo-content'], 'REVIEW':['demo-reviewpad']},
 'rokoko': {'ALL':['demo-mocap'], 'CAP':['demo-mocap'], 'FBX':['demo-mocap'], 'IK':['demo-retarget'], 'SHOT':['demo-timeline']},
 'vp-shoot': {'ALL':['demo-tracking'], 'CINE':['demo-cinecamera']},
}
RELATED = {('control','CAM'),('rokoko','FBX'),('rokoko','SHOT')}
OVERVIEW = {
 'control':'VPSync 조작 화면과 Sequencer 타임라인을 통해 시스템의 실행 흐름을 확인할 수 있습니다.',
 'rokoko':'Rokoko 슈트 착용자의 움직임과 Unreal 캐릭터의 동작을 비교할 수 있습니다.',
 'vp-shoot':'실제 촬영 카메라 모니터와 Unreal 카메라 화면의 움직임을 비교할 수 있습니다.'
}

JS = r'''
const dialog=document.createElement('dialog');dialog.className='lightbox';document.body.append(dialog);
function enlarge(img){dialog.replaceChildren();const copy=new Image();copy.src=img.currentSrc||img.src;copy.alt=img.alt;const close=document.createElement('button');close.textContent='닫기';close.onclick=()=>dialog.close();dialog.append(copy,close);dialog.showModal();}
dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});
const mediaStates=new WeakMap();
const motion=matchMedia('(prefers-reduced-motion: reduce)');
function playIfVisible(video,state){if(state.visible&&!state.paused&&!document.hidden&&!motion.matches)video.play().catch(()=>{});}
const mediaObserver='IntersectionObserver' in window?new IntersectionObserver(entries=>{for(const entry of entries){const v=entry.target,s=mediaStates.get(v);if(!s)continue;s.visible=entry.isIntersecting;if(!s.visible||document.hidden)v.pause();else playIfVisible(v,s);}}, {threshold:.15}):null;
function watchVideo(v){const s={visible:false,paused:false};mediaStates.set(v,s);v.addEventListener('pause',()=>{if(s.visible&&!document.hidden)s.paused=true;});v.addEventListener('play',()=>{s.paused=false;});if(mediaObserver)mediaObserver.observe(v);}
document.addEventListener('visibilitychange',()=>{for(const v of document.querySelectorAll('.single-stage video')){const s=mediaStates.get(v);if(!s)continue;if(document.hidden)v.pause();else playIfVisible(v,s);}});
function stopMedia(slot){for(const v of slot.querySelectorAll('video')){if(mediaObserver)mediaObserver.unobserve(v);mediaStates.delete(v);v.pause();}slot.replaceChildren();}
function mediaFigure(entry){
 const stage=document.createElement('div');stage.className='single-stage';
 let fig;
 if(entry.video){const template=document.getElementById('single-media-'+entry.video);fig=template.content.firstElementChild.cloneNode(true);const v=fig.querySelector('video');v.removeAttribute('data-preview');v.preload='none';fig.insertBefore(stage,v);stage.append(v);if(entry.related){const note=document.createElement('figcaption');note.textContent='해당 단계의 직접 증빙이 아닌 관련 시연 영상입니다.';const old=fig.querySelector('figcaption');if(old)old.replaceWith(note);else fig.append(note);}watchVideo(v);}
 else {fig=document.createElement('figure');fig.className='node-photo';const im=new Image();im.src=entry.image;im.alt=entry.caption;im.loading='lazy';im.tabIndex=0;im.onclick=()=>enlarge(im);im.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();enlarge(im);}};stage.append(im);const cap=document.createElement('figcaption');cap.textContent=entry.caption;fig.append(stage,cap);}
 return fig;
}
function selectEvidence(card,id){
 const n=evidenceData[card.dataset.diagram].find(x=>x.id===id);if(!n)return;
 card.querySelectorAll('button[data-node]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.node===id)));
 card.querySelectorAll('g.node[data-evidence-id]').forEach(node=>node.setAttribute('aria-pressed',String(node.dataset.evidenceId===id)));
 const panel=card.querySelector('.node-detail');stopMedia(panel);
 const h=document.createElement('strong');h.textContent=n.label;const p=document.createElement('p');p.textContent=n.description;panel.append(h,p);
 const slot=document.createElement('div');slot.className='media-slot';panel.append(slot);
 const media=n.media||[];let index=0;
 function show(){stopMedia(slot);if(media.length)slot.append(mediaFigure(media[index]));}
 show();
 if(media.length>1){const nav=document.createElement('div');nav.className='media-switch';const prev=document.createElement('button'),next=document.createElement('button'),count=document.createElement('span');prev.type=next.type='button';prev.textContent='이전 자료';next.textContent='다음 자료';count.setAttribute('aria-live','polite');function sync(){prev.disabled=index===0;next.disabled=index===media.length-1;count.textContent=`${index+1} / ${media.length}`;}prev.onclick=()=>{if(index>0){index--;show();sync();}};next.onclick=()=>{if(index<media.length-1){index++;show();sync();}};nav.append(prev,count,next);panel.append(nav);sync();}
}
document.querySelectorAll('.diagram-card').forEach(card=>{card.querySelectorAll('button[data-node]').forEach(b=>b.onclick=()=>selectEvidence(card,b.dataset.node));selectEvidence(card,'ALL');});
'''

def attr(tag, name):
    m = re.search(r'\b'+re.escape(name)+r'\s*=\s*([\"\'])(.*?)\1', tag, re.S|re.I)
    return m[2] if m else ''

def patch(s):
    if MARKER in s:
        raise ValueError('Already patched. Restore the backup first if you want to reapply.')
    scripts=list(re.finditer(r'<script\b[^>]*>[\s\S]*?</script\s*>',s,re.I))
    candidates=[m for m in scripts if re.search(r'\bconst\s+evidenceData\s*=',m[0])]
    if len(candidates)!=1: raise ValueError('Expected exactly one evidenceData script.')
    old=candidates[0][0]
    start=re.search(r'\bconst\s+evidenceData\s*=\s*',old).end()
    data,_=json.JSONDecoder().raw_decode(old[start:])
    if set(data)!=set(CARDS): raise ValueError('Unexpected diagram groups. No files changed.')
    found={}
    def pull(m):
        tag=m[0].split('>',1)[0]+'>'; vid=attr(tag,'id')
        if vid not in VIDEOS: return m[0]
        if vid in found or len(re.findall(r'<video\b',m[0],re.I))!=1: raise ValueError('Unexpected video markup: '+vid)
        found[vid]=m[0]; return ''
    s=re.sub(r'<figure\b[^>]*>[\s\S]*?</figure\s*>',pull,s,flags=re.I)
    if set(found)!=set(VIDEOS): raise ValueError('Missing videos: '+', '.join(set(VIDEOS)-set(found)))
    used=set()
    for group, items in data.items():
        if any(n.get('id')=='ALL' for n in items): raise ValueError('Unexpected existing ALL option')
        if not set(MAP[group])-{'ALL'} <= {n['id'] for n in items}: raise ValueError('Missing expected node in '+group)
        for n in items:
            media=[{'image':x['image'],'caption':x.get('caption',n['label'])} for x in n.get('photos',[]) if x.get('image')]
            if not media and n.get('image'): media=[{'image':n['image'],'caption':n['label']}]
            for vid in MAP[group].get(n['id'],[]):
                media.append({'video':vid,'related':(group,n['id']) in RELATED});used.add(vid)
            if not media: media=[{'video':MAP[group]['ALL'][0],'related':True}]
            n['media']=media
        vid=MAP[group]['ALL'][0];used.add(vid)
        items.insert(0,{'id':'ALL','label':'전체 시연','description':OVERVIEW[group],'media':[{'video':vid}]})
    if used!=set(VIDEOS): raise ValueError('Unassigned existing video: '+str(set(VIDEOS)-used))
    seen=set()
    def card(m):
        tag=m[0].split('>',1)[0]+'>'; group=attr(tag,'data-diagram')
        if 'diagram-card' not in attr(tag,'class').split() or group not in CARDS: return m[0]
        if group in seen: raise ValueError('Duplicate card '+group)
        seen.add(group)
        body=m[0][len(tag):]
        h=re.search(r'<h4\b[^>]*>[\s\S]*?</h4>',body,re.I)
        pre=re.search(r'<pre\b[^>]*>[\s\S]*?</pre>',body,re.I)
        buttons=re.search(r'<div\b[^>]*class=[\"\'][^\"\']*\bdiagram-buttons\b[^\"\']*[\"\'][^>]*>[\s\S]*?</div>',body,re.I)
        if not all([h,pre,buttons]): raise ValueError('Unexpected card markup: '+group)
        btn=buttons[0]; at=btn.index('>')+1
        if 'data-node="ALL"' in btn or "data-node='ALL'" in btn: raise ValueError('Existing ALL button')
        btn=re.sub(r'aria-pressed=([\"\'])true\1','aria-pressed="false"',btn)
        btn=btn[:at]+'<button aria-pressed="true" data-node="ALL" type="button">전체 시연</button>'+btn[at:]
        diagram=re.sub(r'\bflowchart\s+LR\b','flowchart TD',pre[0],count=1)
        return tag+h[0]+'<div class="evidence-layout"><div class="evidence-left">'+diagram+'<p class="diagram-hint">구조도 또는 아래 항목을 선택하면 우측 자료가 바뀝니다.</p>'+btn+'</div><div aria-live="polite" class="node-detail"></div></div></section>'
    # Only match sections whose opening tag is the diagram-card itself.
    s=re.sub(r'<section\b(?=[^>]*\bdata-diagram\s*=)[^>]*>[\s\S]*?</section\s*>',card,s,flags=re.I)
    if seen!=set(CARDS): raise ValueError('Missing diagram cards: '+str(set(CARDS)-seen))
    # Prior feature-navigation wrapper would override the new renderer.
    s,n=re.subn(r'<!--\s*feature-navigation-start\s*-->[\s\S]*?<!--\s*feature-navigation-end\s*-->','',s)
    if n>1: raise ValueError('Multiple old navigation blocks')
    templates='\n'.join('<template id="single-media-'+vid+'">'+found[vid]+'</template>' for vid in VIDEOS)
    new='<script>\nconst evidenceData = '+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+';\n'+JS+'\n</script>'
    if s.count(old)!=1: raise ValueError('Original evidence script changed unexpectedly')
    s=s.replace(old,templates+'\n'+new,1)
    # Preserve all other Mermaid options, replacing just the interpolation choice.
    def mermaid(m):
        init=m[0]
        if re.search(r'\bcurve\s*:',init):
            return re.sub(r'\bcurve\s*:\s*([\"\']).*?\1',"curve:'linear'",init,count=1)
        if re.search(r'\bflowchart\s*:\s*\{',init):
            return re.sub(r'(\bflowchart\s*:\s*\{)',r"\1curve:'linear',",init,count=1)
        return init.replace('{',"{flowchart:{curve:'linear'},",1)
    s,n=re.subn(r'mermaid\.initialize\(\s*\{[\s\S]*?\}\s*\)',mermaid,s,count=1)
    if n!=1: raise ValueError('Mermaid initializer not found')
    s=s.replace('아래 버튼을 클릭하면 항목별 설명과 구현 자료를 볼 수 있습니다.','아래 항목을 선택하면 시연 자료가 바뀝니다.')
    if s.lower().count('</head>')!=1: raise ValueError('Unexpected document head')
    s=re.sub(r'</head>',lambda _:CSS+'\n</head>',s,count=1,flags=re.I)
    return s

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file',nargs='?',default='portfolio/index.html')
    p.add_argument('--dry-run',action='store_true')
    args=p.parse_args(); path=pathlib.Path(args.file)
    try:
        raw=path.read_bytes(); bom=raw.startswith(b'\xef\xbb\xbf'); text=raw.decode('utf-8-sig'); output=patch(text)
        if args.dry_run: print('OK: 3 diagram cards, 9 existing videos. No file modified.');return 0
        backup=path.with_name(path.name+'.backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
        shutil.copy2(path,backup)
        tmp=path.with_name(path.name+'.single-evidence.tmp')
        tmp.write_bytes((b'\xef\xbb\xbf' if bom else b'')+output.encode('utf-8'));tmp.replace(path)
        print('OK: 3 diagram cards updated; 9 existing videos preserved.')
        print('Backup: '+str(backup)); print('Updated: '+str(path));print('No git commit or push performed.')
        return 0
    except (OSError,ValueError,KeyError,TypeError) as e:
        print('STOP: '+str(e),file=sys.stderr);return 1
if __name__=='__main__': sys.exit(main())
