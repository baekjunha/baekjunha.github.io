#!/usr/bin/env python3
"""Apply the v3 feedback to the existing compact-v2 portfolio, without Git writes."""
import argparse, datetime, json, pathlib, re, shutil, sys
MARK='portfolio-evidence-v3'
GROUPS=('control','rokoko','vp-shoot')
# Only connect a clip to a node if the original clip description supports it.
# Clips that are not direct evidence remain available in the overview gallery.
DIRECT={'control':{'PC':['demo-pc-ipad'],'IPAD':['demo-pc-ipad','demo-camera-controls'],'REVIEW':['demo-reviewpad']},'rokoko':{'CAP':['demo-mocap'],'IK':['demo-retarget']},'vp-shoot':{'CINE':['demo-cinecamera']}}
OVERVIEW={'control':['demo-timeline','demo-pc-ipad','demo-camera-controls','demo-reviewpad','demo-content'],'rokoko':['demo-mocap','demo-retarget'],'vp-shoot':['demo-tracking','demo-cinecamera']}
CSS='''<style id="portfolio-evidence-v3">
.diagram-card .evidence-layout{grid-template-columns:minmax(0,2fr) minmax(0,3fr);align-items:center;gap:clamp(14px,2vw,26px)}
.diagram-card .evidence-left{align-self:center}
.diagram-card .compact-diagram{max-width:520px;width:100%;height:auto}
.diagram-card[data-diagram="rokoko"] .compact-diagram,.diagram-card[data-diagram="vp-shoot"] .compact-diagram{max-width:284px}
.compact-diagram .node[aria-pressed="true"] rect,.compact-diagram .node:focus-visible rect{stroke:#ff6a00!important;stroke-width:2.5!important;fill:#fff0e5!important}
.diagram-card .node-detail{align-self:start;display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:auto auto auto auto;gap:0}
.diagram-card .node-detail>strong{min-height:1.5em;margin:0 0 4px}
.diagram-card .node-detail>p{height:3em;line-height:1.5;margin:0 0 8px;overflow:auto}
.diagram-card .node-detail .single-stage{display:grid;place-items:center;width:100%;height:clamp(210px,26vw,365px);aspect-ratio:auto;background:transparent;border:1px solid var(--line);border-radius:5px;overflow:hidden}
.diagram-card .node-detail .single-stage :is(img,video){width:100%;height:100%;max-width:100%;max-height:100%;object-fit:contain;margin:0;background:transparent;border:0;border-radius:0}
.diagram-card .node-detail .single-stage video{background:#20201e}
.diagram-card .node-detail .media-slot{min-width:0}
.diagram-card .node-detail .media-slot figure{margin:0}
.diagram-card .node-detail .media-slot figcaption{height:2.9em;overflow:auto;margin:5px 0 0;line-height:1.45;text-align:left}
.diagram-card .node-detail .media-switch{height:32px;margin:4px 0 0;justify-content:center}
.diagram-card .node-detail .media-switch[aria-hidden="true"]{visibility:hidden;pointer-events:none}
.diagram-card .no-evidence{font-size:13px;color:var(--muted);text-align:center;padding:16px;max-width:100%}
@media(max-width:760px){.diagram-card .evidence-layout{grid-template-columns:minmax(0,1fr);gap:12px}.diagram-card .compact-diagram{max-width:520px}.diagram-card[data-diagram="rokoko"] .compact-diagram,.diagram-card[data-diagram="vp-shoot"] .compact-diagram{max-width:284px}.diagram-card .node-detail>p{height:4.5em}.diagram-card .node-detail .single-stage{height:auto;aspect-ratio:16/9}.diagram-card .node-detail .single-stage :is(img,video){min-height:0}}
</style>'''
RENDER=r'''function selectEvidence(card,id){
 const n=evidenceData[card.dataset.diagram].find(x=>x.id===id);if(!n)return;
 card.querySelectorAll('button[data-node]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.node===id)));
 card.querySelectorAll('g.node[data-evidence-id]').forEach(node=>node.setAttribute('aria-pressed',String(node.dataset.evidenceId===id)));
 const panel=card.querySelector('.node-detail');stopMedia(panel);
 const h=document.createElement('strong');h.textContent=n.label;const p=document.createElement('p');p.textContent=n.description;panel.append(h,p);
 const slot=document.createElement('div');slot.className='media-slot';panel.append(slot);
 const media=n.media||[];let index=0;
 function show(){stopMedia(slot);let fig;
  if(media.length){fig=mediaFigure(media[index]);if(!fig.querySelector('figcaption')){const cap=document.createElement('figcaption');cap.textContent=fig.querySelector('video')?.getAttribute('aria-label')||n.label;fig.append(cap);}}
  else {fig=document.createElement('figure');const stage=document.createElement('div');stage.className='single-stage';const note=document.createElement('span');note.className='no-evidence';note.textContent='이 항목에 직접 대응하는 시각 자료는 아직 등록되지 않았습니다.';stage.append(note);const cap=document.createElement('figcaption');cap.textContent='전체 시연은 좌측 버튼에서 확인할 수 있습니다.';fig.append(stage,cap);}
  slot.append(fig);
 }
 const nav=document.createElement('div');nav.className='media-switch';const prev=document.createElement('button'),next=document.createElement('button'),count=document.createElement('span');prev.type=next.type='button';prev.textContent='이전 자료';next.textContent='다음 자료';count.setAttribute('aria-live','polite');
 function sync(){const hidden=media.length<2;nav.setAttribute('aria-hidden',String(hidden));prev.disabled=hidden||index===0;next.disabled=hidden||index===media.length-1;count.textContent=media.length?`${index+1} / ${media.length}`:'';}
 prev.onclick=()=>{if(index>0){index--;show();sync();}};next.onclick=()=>{if(index<media.length-1){index++;show();sync();}};nav.append(prev,count,next);panel.append(nav);show();sync();
}
'''
def patch(s):
 if MARK in s: raise ValueError('Already updated to v3. No file changed.')
 if 'portfolio-compact-v2' not in s: raise ValueError('Apply compact v2 first. No file changed.')
 m=re.search(r'\bconst\s+evidenceData\s*=\s*',s)
 if not m:raise ValueError('evidenceData not found')
 data,end=json.JSONDecoder().raw_decode(s[m.end():]);end+=m.end()
 if set(data)!=set(GROUPS):raise ValueError('Unexpected diagram groups')
 allvid={v for vv in OVERVIEW.values() for v in vv}
 for v in allvid:
  if s.count('id="single-media-'+v+'"')!=1:raise ValueError('Missing or duplicate template '+v)
 images_before={(g,n['id'],x['image']) for g,items in data.items() for n in items for x in n.get('media',[]) if x.get('image')}
 for g,items in data.items():
  if not any(n['id']=='ALL' for n in items):raise ValueError('Missing overview '+g)
  for n in items:
   if n['id']=='ALL':
    n['description']={'control':'전체 작동 흐름과 PC·iPad 제어, 촬영 검토 및 가상 촬영 환경을 확인할 수 있습니다.','rokoko':'실제 동작과 캐릭터 적용 결과, IK Retargeter 작업 화면을 확인할 수 있습니다.','vp-shoot':'실제 카메라와 Unreal 카메라의 움직임 및 가상 카메라 작업 화면을 확인할 수 있습니다.'}[g]
    n['media']=[{'video':v} for v in OVERVIEW[g]]
   else:
    images=[x for x in n.get('media',[]) if x.get('image')]
    videos=[{'video':v} for v in DIRECT[g].get(n['id'],[])]
    n['media']=videos+images
 assert images_before=={(g,n['id'],x['image']) for g,items in data.items() for n in items for x in n.get('media',[]) if x.get('image')}
 s=s[:m.end()]+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+s[end:]
 s,n=re.subn(r'function selectEvidence\(card,id\)\{[\s\S]*?\n\}(?=\s*document\.querySelectorAll\(\'\.diagram-card\'\))',lambda _:RENDER.rstrip(),s,count=1)
 if n!=1:raise ValueError('Unexpected selection renderer. No file changed.')
 if s.lower().count('</head>')!=1:raise ValueError('Unexpected head')
 return re.sub(r'</head>',lambda _:CSS+'\n</head>',s,count=1,flags=re.I)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('file',nargs='?',default='portfolio/index.html');p.add_argument('--dry-run',action='store_true');a=p.parse_args();path=pathlib.Path(a.file)
 try:
  raw=path.read_bytes();out=patch(raw.decode('utf-8-sig'))
  if a.dry_run:print('OK: v3 patch validated. No file changed.');return 0
  root=path.resolve().parent.parent;backup=root.parent/(root.name+'-portfolio-v3-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.html');shutil.copy2(path,backup)
  tmp=path.with_name(path.name+'.v3.tmp');tmp.write_bytes((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+out.encode('utf-8'));tmp.replace(path)
  print('OK: v3 applied; fixed media frame, larger diagrams, conservative evidence mapping.');print('Backup: '+str(backup));print('No git commit or push performed.');return 0
 except (OSError,ValueError,KeyError,TypeError,AssertionError) as e:print('STOP: '+str(e),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
