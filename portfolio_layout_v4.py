#!/usr/bin/env python3
"""Portfolio v4: larger fixed media stage, matched diagrams, audited unique assignments.
No network, Git writes, or media deletions. Requires v3 (or v2)."""
import argparse, datetime, html, json, pathlib, re, shutil, sys
MARK='portfolio-evidence-v4'
GROUPS=('control','rokoko','vp-shoot')
def pic(name,caption): return {'image':'media/'+name,'caption':caption}
def vid(name): return {'video':name}
# Each source is assigned to one entry only. The motion comparison overview is
# a shortcut to CAP, rather than an additional copy of that video.
MAP={
 'control':{
 'ALL':[vid('demo-timeline'),vid('demo-content')],
 'PC':[pic('evidence-control-PC.jpg','PC의 UMG 조작 화면')],
 'IPAD':[vid('demo-pc-ipad')],
 'CTRL':[pic('notion-controller.png','샷 내부 상대 진행률을 계산하는 Blueprint')],
 'SEQ':[pic('evidence-control-SEQ.jpg','Sequencer의 샷 타임라인과 에디터 화면')],
 'CAM':[pic('notion-focal.png','Remote Control 초점거리 변경 감지 로직')],
 'OUT':[vid('demo-camera-controls')],
 'REVIEW':[vid('demo-reviewpad')],
 'API':[pic('notion-sql-record.png','샷 이름, 필기 데이터 및 프레임의 SQL 저장 기록')],
 },
 'rokoko':{
 'ALL':[],
 'SUIT':[pic('capture-suit-hd.png','Rokoko 센서 슈트 및 촬영 환경')],
 'CAP':[vid('demo-mocap')],
 'FBX':[],
 'IK':[vid('demo-retarget')],
 'SHOT':[pic('master-sequence.png','마스터 타임라인의 SH020 샷 배치 (개별 Animation Track은 이 화면에서 확인되지 않음)')],
 },
 'vp-shoot':{
 'ALL':[vid('demo-tracking')],
 'MARS':[pic('tracking-camera-hd.png','실제 촬영 카메라와 모니터')],
 'LL':[pic('notion-live-link.png','Live Link Source와 Rover1 수신 상태')],
 'OFFSET':[pic('notion-offset.png','Transform Axis Switch 및 Offset Position 설정')],
 'CC':[pic('notion-live-controller.png','Rover1과 Live Link Component Controller 연결')],
 'CINE':[vid('demo-cinecamera')],
 'ICVFX':[pic('notion-icvfx.png','ICVFX Camera의 Cine Camera Actor 선택 화면')],
 'ND':[pic('notion-ndisplay-viewport.png','Viewport의 Mesh Projection Policy 설정')],
 }}
DESCRIPTIONS={
 ('control','ALL'):'VPSync 조작 화면과 샷 타임라인, 가상 촬영 환경을 확인할 수 있습니다.',
 ('control','CAM'):'Remote Control로 전달된 초점거리 값의 변화를 Blueprint에서 감지합니다.',
 ('control','OUT'):'웹에서 샷을 선택하면 Unreal 실행 화면이 해당 샷으로 전환됩니다.',
 ('rokoko','CAP'):'Rokoko 슈트 착용자의 실제 동작과 Unreal 캐릭터의 적용 결과를 비교합니다.',
 ('rokoko','SHOT'):'마스터 시퀀스의 SH020 샷 배치를 확인합니다. 개별 애니메이션 트랙은 별도 증빙이 필요합니다.',
 ('vp-shoot','CINE'):'참호 환경의 가상 카메라 위치와 회전, 카메라 설정을 확인합니다.',
 ('vp-shoot','ICVFX'):'ICVFX Camera의 외부 Cine Camera Actor 연결 대상을 선택하는 설정 화면입니다.',
 ('vp-shoot','ND'):'nDisplay Viewport에서 Plane을 Mesh Projection Policy의 대상으로 설정합니다.'}
CSS='''<style id="portfolio-evidence-v4">
/* The large default stage uses its available width; its height does not change with media. */
.diagram-card .evidence-layout{container-type:inline-size;--stage-height:clamp(300px,32vw,550px);display:grid;grid-template-columns:minmax(0,2fr) minmax(0,3fr);gap:clamp(16px,2vw,28px);align-items:start}
@supports(height:1cqw){.diagram-card .evidence-layout{--stage-height:clamp(250px,32cqw,550px)}}
.diagram-card .evidence-left{align-self:start;display:flex;flex-direction:column;min-width:0;padding-top:0}
.diagram-card .evidence-left .compact-diagram,.diagram-card[data-diagram] .evidence-left .compact-diagram{display:block;width:100%;height:var(--stage-height);max-width:none;max-height:none;margin:0 auto;overflow:visible}
.diagram-card .compact-diagram .node text{font-size:13px}
.diagram-card .node-detail{display:grid;align-self:start;grid-template-columns:minmax(0,1fr);grid-template-rows:auto auto auto auto;gap:0;padding-left:clamp(12px,1.4vw,22px)}
.diagram-card .node-detail>strong{font-size:20px;line-height:1.4;min-height:1.4em;margin:0 0 4px}
.diagram-card .node-detail>p{height:3em;line-height:1.5;margin:0 0 8px;overflow:auto}
.diagram-card .node-detail .single-stage{display:grid;place-items:center;width:100%;height:var(--stage-height);aspect-ratio:auto;background:transparent;border:1px solid var(--line);border-radius:5px;overflow:hidden;min-width:0;min-height:0}
.diagram-card .node-detail .single-stage :is(img,video),.diagram-card .node-detail .single-stage .node-photo img{display:block;width:100%;height:100%;min-width:0;min-height:0;max-width:100%;max-height:100%;object-fit:contain;margin:0;border:0;border-radius:0;background:transparent}
.diagram-card .node-detail .single-stage video{background:#20201e}
.diagram-card .node-detail .single-stage img{cursor:zoom-in}
.diagram-card .node-detail .media-slot{min-width:0}
.diagram-card .node-detail .media-slot figure{margin:0;min-width:0}
.diagram-card .node-detail .media-slot figcaption{height:2.9em;line-height:1.45;margin:5px 0 0;overflow:auto;text-align:left}
.diagram-card .node-detail .media-switch{height:32px;margin:4px 0 0;justify-content:center}
.diagram-card .node-detail .media-switch[aria-hidden=true]{visibility:hidden;pointer-events:none}
.diagram-card .no-evidence{text-align:center;padding:20px;font-size:14px;color:var(--muted)}
.compact-diagram .node[aria-pressed=true] rect,.compact-diagram .node:focus-visible rect{stroke:#ff6a00!important;stroke-width:2.5!important;fill:#fff0e5!important}
@media(max-width:760px){.diagram-card .evidence-layout{grid-template-columns:minmax(0,1fr);gap:14px;--stage-height:auto}.diagram-card[data-diagram] .evidence-left .compact-diagram{height:auto;width:100%;max-width:480px}.diagram-card[data-diagram="rokoko"] .evidence-left .compact-diagram,.diagram-card[data-diagram="vp-shoot"] .evidence-left .compact-diagram{max-width:320px}.diagram-card .node-detail{padding:12px 0 0;border-left:0;border-top:1px solid var(--line)}.diagram-card .node-detail>p{height:auto;min-height:0;overflow:visible}.diagram-card .node-detail .single-stage{height:auto;aspect-ratio:16/9}.diagram-card .node-detail .media-slot figcaption{height:auto;min-height:2.9em;overflow:visible}}
</style>'''

def diagram(group,items):
 labels={n['id']:n['label'] for n in items}
 if group=='control':
  w,h=450,330
  nodes=[('PC',42,8,150,42,['PC · UMG']),('IPAD',250,8,192,42,['iPad · Remote Control']),('CTRL',105,90,240,44,['BP_VPSessionController']),('SEQ',3,177,140,46,['Master Sequencer']),('CAM',155,177,140,46,['Camera · Light']),('REVIEW',307,177,140,46,['Review 캡처','Shot / Frame']),('OUT',75,274,164,46,['실시간 콘텐츠']),('API',307,274,140,46,['Review API · SQL'])]
  edges=['M117 50 V70 H165 V90','M346 50 V70 H285 V90','M225 134 V155 H73 V177','M225 134 V177','M225 155 H377 V177','M73 223 V249 H124 V274','M225 223 V249 H190 V274','M377 223 V274']
 else:
  names={'rokoko':[('SUIT','Rokoko Suit'),('CAP','동작 녹화'),('FBX','FBX Export'),('IK','IK Retarget'),('SHOT','Sequencer · SH020')], 'vp-shoot':[('MARS','VIVE Mars CamTrack'),('LL','Live Link'),('OFFSET','Transform 보정'),('CC','Live Link Controller'),('CINE','CineCamera'),('ICVFX','ICVFX Camera'),('ND','nDisplay Viewport')]}[group]
  w,h=320,350; nh=40 if len(names)==5 else 34; step=(h-16-nh)/(len(names)-1)
  nodes=[(nid,22,8+i*step,276,nh,[name]) for i,(nid,name) in enumerate(names)]
  edges=[f'M160 {8+i*step+nh:.2f} V{8+(i+1)*step:.2f}' for i in range(len(names)-1)]
 if {n[0] for n in nodes}!=set(labels)-{'ALL'}:raise ValueError('Unexpected node IDs '+group)
 marker='compact-arrow-'+group
 out=[f'<svg class="compact-diagram" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg" aria-label="클릭 가능한 시스템 구조도">',f'<defs><marker id="{marker}" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0 L6 3 L0 6 Z" fill="#98502f"/></marker></defs>']
 for d in edges:out.append(f'<path class="edge" d="{d}" marker-end="url(#{marker})"/>')
 for nid,x,y,nw,nh,lines in nodes:
  out.append(f'<g class="node" data-evidence-id="{nid}" role="button" tabindex="0" aria-pressed="false" aria-label="{html.escape(labels[nid],quote=True)}"><rect x="{x:.2f}" y="{y:.2f}" width="{nw:.2f}" height="{nh:.2f}"/>')
  for j,line in enumerate(lines):out.append(f'<text x="{x+nw/2:.2f}" y="{y+nh/2+4+(j-(len(lines)-1)/2)*13:.2f}" text-anchor="middle">{html.escape(line)}</text>')
  out.append('</g>')
 return ''.join(out)+'</svg>'

def patch(s,root=None,fbx=None):
 if MARK in s:raise ValueError('Already updated to v4. No file changed.')
 if 'portfolio-evidence-v3' not in s:raise ValueError('Apply portfolio_layout_v3.py first. No file changed.')
 m=re.search(r'\bconst\s+evidenceData\s*=\s*',s)
 if not m:raise ValueError('evidenceData not found')
 data,end=json.JSONDecoder().raw_decode(s[m.end():]);end+=m.end()
 if set(data)!=set(GROUPS):raise ValueError('Unexpected diagram groups')
 for g,items in data.items():
  if {n['id'] for n in items}!=set(MAP[g]):raise ValueError('Unexpected nodes '+g)
  for n in items:
   k=n['id'];n['media']=[dict(x) for x in MAP[g][k]]
   if (g,k) in DESCRIPTIONS:n['description']=DESCRIPTIONS[(g,k)]
   if g=='rokoko' and k=='FBX' and fbx:n['media']=[{'image':fbx,'caption':'FBX 내보내기 작업 화면 (사용자가 지정한 자료)'}]
   if g=='rokoko' and k=='FBX' and not fbx:n['description']='녹화된 모션을 FBX 형식으로 내보내 Unreal로 전달합니다. 현재 직접 내보내기 화면은 확인되지 않았습니다.'
 # SHA-level duplicates discovered during review are excluded by the explicit map.
 entries=[x for items in data.values() for n in items for x in n['media']]
 paths=[x.get('video') or x.get('image') for x in entries]
 if len(paths)!=len(set(paths)):raise ValueError('Duplicate media assignments')
 for x in entries:
  if 'video' in x and s.count('id="single-media-'+x['video']+'"')!=1:raise ValueError('Missing or duplicate video template '+x['video'])
  if root is not None and 'image' in x and not (root/x['image']).is_file():raise ValueError('Missing local image '+x['image'])
 if len([x for x in entries if 'video' in x])!=9:raise ValueError('Expected all 9 existing videos')
 s=s[:m.end()]+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+s[end:]
 for g in GROUPS:
  pattern=r'(<section\b[^>]*\bdata-diagram=["\']'+re.escape(g)+r'["\'][^>]*>[\s\S]*?)(<svg\b[^>]*class="compact-diagram"[^>]*>[\s\S]*?</svg>)'
  s,n=re.subn(pattern,lambda mm:mm[1]+diagram(g,data[g]),s,count=1)
  if n!=1:raise ValueError('SVG not found '+g)
 # A single actual media assignment for the Rokoko representative clip.
 old='function selectEvidence(card,id){'
 if s.count(old)!=1:raise ValueError('Unexpected renderer')
 s=s.replace(old,old+'\n if(card.dataset.diagram===\'rokoko\' && id===\'ALL\')id=\'CAP\';',1)
 # Mark overview shortcut selected only when the matching demo node is active.
 old="String(b.dataset.node===id)"
 new="String(b.dataset.node===id||(card.dataset.diagram==='rokoko'&&b.dataset.node==='ALL'&&id==='CAP'))"
 if old not in s:raise ValueError('Button state handler missing')
 s=s.replace(old,new,1)
 # Override the card caption for the shot-transition clip only if its old caption differs.
 # Original video captions remain truthful and all video templates remain intact.
 if s.lower().count('</head>')!=1:raise ValueError('Unexpected document head')
 return re.sub(r'</head>',lambda _:CSS+'\n</head>',s,count=1,flags=re.I)

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('file',nargs='?',default='portfolio/index.html');p.add_argument('--dry-run',action='store_true');p.add_argument('--fbx',help='Optional verified FBX screenshot path relative to portfolio, e.g. media/fbx-export.png');a=p.parse_args();path=pathlib.Path(a.file)
 try:
  fbx=a.fbx.replace('\\','/') if a.fbx else None
  if fbx and (not fbx.startswith('media/') or '..' in pathlib.PurePosixPath(fbx).parts or pathlib.PurePosixPath(fbx).suffix.lower() not in ('.png','.jpg','.jpeg','.webp')):raise ValueError('--fbx must point to an existing media image')
  raw=path.read_bytes();out=patch(raw.decode('utf-8-sig'),path.resolve().parent,fbx)
  if a.dry_run:print('OK: v4 validation; 9 unique video assignments; '+('20' if fbx else '19')+'/20 nodes have media. No file changed.');return 0
  root=path.resolve().parent.parent;backup=root.parent/(root.name+'-portfolio-v4-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.html');shutil.copy2(path,backup)
  tmp=path.with_name(path.name+'.v4.tmp');tmp.write_bytes((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+out.encode('utf-8'));tmp.replace(path)
  print('OK: v4 applied; larger fixed media stage, matched diagrams, unique media assignments.');print('9 video templates preserved. '+('20' if fbx else '19')+'/20 nodes have media.');print('FBX: '+('user-specified image' if fbx else 'direct screenshot not found; explicitly marked'));print('SH020: master timeline screenshot only; animation-track evidence not shown.');print('Backup: '+str(backup));print('No git commit or push performed.');return 0
 except (OSError,ValueError,KeyError,TypeError,AssertionError) as e:print('STOP: '+str(e),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
