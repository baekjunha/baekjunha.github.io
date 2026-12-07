#!/usr/bin/env python3
"""v9: readable diagram labels and controls; requires v8. No media or Git changes."""
import argparse, datetime, html, json, pathlib, re, shutil, sys
MARK='portfolio-evidence-v9'
CSS=r'''<style id="portfolio-evidence-v9">
/* Keep the v7 fixed stage. Give the interaction a visible entry point. */
body{font-size:18px;line-height:1.65}
.site-header,.site-footer{font-size:16px}
.page-index .index-title{font-size:16px;font-weight:750}
.page-index .index-links a,.page-index .index-links a[data-index-level="child"]{font-size:15px;line-height:1.45}
.tag,.number,.eyebrow,.kicker{font-size:15px}
.credits summary,.credits p,.contribution dd,.reference-note,.reference-card a,.section .muted{font-size:17px;line-height:1.6}
.diagram-card>h4{font-size:22px;line-height:1.4;margin-bottom:16px}
.diagram-card .evidence-left{justify-content:flex-start;height:calc(var(--stage-height) + 190px)}
.diagram-card .diagram-tools{display:flex;flex-wrap:wrap;align-items:center;gap:10px 12px;margin:0 0 14px}
.diagram-card .diagram-tools .diagram-hint{font-size:17px!important;font-weight:650!important;line-height:1.45!important;margin:0!important;padding:0!important;color:var(--ink);border:0!important;background:transparent!important;flex:1 1 155px}
.diagram-card .diagram-tools .diagram-buttons{margin:0;gap:7px;flex-wrap:wrap}
.diagram-card .diagram-tools .diagram-buttons button{font-size:16px;line-height:1.4;min-height:42px;padding:8px 12px}
.diagram-card .diagram-tools .diagram-buttons button[data-node="ALL"]{font-size:16px;font-weight:700;min-height:44px;padding:9px 14px;border:1px solid #98502f;color:#713b25;background:#f4e8dd;border-radius:6px}
.diagram-card .diagram-tools .diagram-buttons button[data-node="ALL"][aria-pressed="true"]{background:var(--board);color:#fff;border-color:var(--board)}
.diagram-card[data-diagram] .evidence-left .compact-diagram{height:var(--stage-height);width:100%;max-width:none;margin:0 auto;overflow:visible}
.diagram-card .compact-diagram g.node text{font-size:17px;font-weight:550;fill:var(--ink);pointer-events:none}
.diagram-card .compact-diagram g.node rect{stroke-width:1.2}
.diagram-card .compact-diagram g.node[aria-pressed="true"]>rect,.diagram-card .compact-diagram g.node:focus-visible>rect{stroke:#ff6a00!important;stroke-width:2.8!important;fill:#fff0e5!important}
.diagram-card .compact-diagram g.node:hover>rect{stroke:#98502f;stroke-width:2}
.diagram-card .node-detail{grid-template-rows:36px 66px auto 44px;font-size:18px}
.diagram-card .node-detail>strong{font-size:23px;line-height:1.4;overflow:visible}
.diagram-card .node-detail>p{font-size:18px;line-height:1.5}
.diagram-card .node-detail .media-slot{height:calc(var(--stage-height) + 54px)}
.diagram-card .node-detail .media-slot figcaption,.diagram-card .node-detail .media-slot figcaption strong{font-size:16px;line-height:1.45;font-weight:500}
.diagram-card .node-detail .media-slot figcaption{height:49px}
.diagram-card .node-detail .media-switch{height:44px;font-size:16px;gap:12px}
.diagram-card .node-detail .media-switch button{font-size:16px;min-height:40px;padding:6px 13px}
.diagram-card .no-evidence{font-size:17px;line-height:1.5}
.evidence figcaption,.reference-card figcaption,.reference-card figcaption strong{font-size:17px;line-height:1.5}
.lightbox button{font-size:16px;min-height:42px}
@media(max-width:900px){.diagram-card .evidence-layout{grid-template-columns:minmax(0,1fr);gap:14px;--stage-height:clamp(240px,63cqw,460px)}.diagram-card .evidence-left{height:auto}.diagram-card[data-diagram] .evidence-left .compact-diagram{height:auto;max-width:480px}.diagram-card[data-diagram="rokoko"] .evidence-left .compact-diagram,.diagram-card[data-diagram="vp-shoot"] .evidence-left .compact-diagram{max-width:330px}.diagram-card .node-detail{padding:12px 0 0;border-top:1px solid var(--line);border-left:0;grid-template-rows:36px 88px auto 44px}.diagram-card .node-detail>strong{font-size:21px}.diagram-card .node-detail>p{font-size:17px}.diagram-card .node-detail .media-slot{height:calc(var(--stage-height) + 74px)}.diagram-card .node-detail .media-slot figcaption{height:69px}.diagram-card .diagram-tools .diagram-hint{font-size:16px!important}}
</style>'''

def diagram(group,items):
 labels={n['id']:n['label'] for n in items}
 if group=='control':
  w,h=390,340
  nodes=[('PC',24,6,144,48,['PC · UMG']),('IPAD',220,6,166,48,['iPad','Remote Control']),('CTRL',56,88,278,48,['BP_VPSessionController']),('SEQ',3,176,124,56,['Master','Sequencer']),('CAM',133,176,124,56,['Camera','· Light']),('REVIEW',263,176,124,56,['Review 캡처','Shot / Frame']),('OUT',49,282,162,50,['실시간 콘텐츠']),('API',263,282,124,50,['Review API','· SQL'])]
  edges=['M96 54 V71 H135 V88','M303 54 V71 H255 V88','M195 136 V156 H65 V176','M195 136 V176','M195 156 H325 V176','M65 232 V257 H91 V282','M195 232 V257 H169 V282','M325 232 V282']
 else:
  names={'rokoko':[('SUIT','Rokoko Suit'),('CAP','동작 녹화'),('FBX','FBX Export'),('IK','IK Retarget'),('SHOT','Sequencer · SH020')], 'vp-shoot':[('MARS','VIVE Mars CamTrack'),('LL','Live Link'),('OFFSET','Transform 보정'),('CC','Live Link Controller'),('CINE','CineCamera'),('ICVFX','ICVFX Camera'),('ND','nDisplay Viewport')]}[group]
  w,h=300,350;nh=40 if len(names)==5 else 36;step=(h-16-nh)/(len(names)-1)
  nodes=[(nid,12,8+i*step,276,nh,[name]) for i,(nid,name) in enumerate(names)]
  edges=[f'M150 {8+i*step+nh:.2f} V{8+(i+1)*step:.2f}' for i in range(len(names)-1)]
 if {n[0] for n in nodes}!=set(labels)-{'ALL'}:raise ValueError('Unexpected node IDs: '+group)
 marker='compact-arrow-'+group
 out=[f'<svg class="compact-diagram" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMin meet" xmlns="http://www.w3.org/2000/svg" aria-label="클릭 가능한 시스템 구조도">',f'<defs><marker id="{marker}" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto" markerUnits="userSpaceOnUse"><path d="M0 0 L6 3 L0 6 Z" fill="#98502f"/></marker></defs>']
 for d in edges:out.append(f'<path class="edge" d="{d}" marker-end="url(#{marker})"/>')
 for nid,x,y,nw,nh,lines in nodes:
  out.append(f'<g class="node" data-evidence-id="{nid}" role="button" tabindex="0" aria-pressed="false" aria-label="{html.escape(labels[nid],quote=True)}"><rect x="{x:.2f}" y="{y:.2f}" width="{nw:.2f}" height="{nh:.2f}"/>')
  for j,line in enumerate(lines):out.append(f'<text x="{x+nw/2:.2f}" y="{y+nh/2+5+(j-(len(lines)-1)/2)*20:.2f}" text-anchor="middle">{html.escape(line)}</text>')
  out.append('</g>')
 return ''.join(out)+'</svg>'

def patch(s):
 if MARK in s:raise ValueError('Already updated to v9. No file changed.')
 if 'id="portfolio-evidence-v8"' not in s:raise ValueError('Apply v8 first. No file changed.')
 if s.lower().count('</head>')!=1 or s.count('<template id="single-media-')!=9:raise ValueError('Unexpected document structure.')
 m=re.search(r'\bconst\s+evidenceData\s*=\s*',s)
 if not m:raise ValueError('evidenceData not found.')
 data,end=json.JSONDecoder().raw_decode(s[m.end():]);end+=m.end()
 if set(data)!={'control','rokoko','vp-shoot'}:raise ValueError('Unexpected diagram groups.')
 before=[(g,n['id'],n.get('media',[])) for g,items in data.items() for n in items]
 info={'control':('VPSync 시연 영상','조작 화면·샷 타임라인과 가상 촬영 환경 영상.'),'rokoko':('모션캡처 비교 영상','Rokoko 착용자와 Unreal 캐릭터의 동작 비교.'),'vp-shoot':('카메라 트래킹 비교 영상','실제 카메라와 Unreal 카메라 화면 비교.')}
 for g,items in data.items():
  allnodes=[n for n in items if n['id']=='ALL']
  if len(allnodes)!=1:raise ValueError('Overview node missing: '+g)
  allnodes[0]['label'],allnodes[0]['description']=info[g]
 assert before==[(g,n['id'],n.get('media',[])) for g,items in data.items() for n in items]
 s=s[:m.end()]+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+s[end:]
 for g in info:
  pattern=r'(<section\b[^>]*\bdata-diagram=["\']'+re.escape(g)+r'["\'][^>]*>[\s\S]*?<div class="evidence-left">(?:\s*<template\b[^>]*>[\s\S]*?</template>\s*)?)(<svg\b[^>]*class="compact-diagram"[^>]*>[\s\S]*?</svg>)(<p class="diagram-hint">[\s\S]*?</p>)(<div\b[^>]*class="diagram-buttons"[^>]*>[\s\S]*?</div>)'
  def edit(mm):
   btn,n=re.subn(r'(<button\b[^>]*data-node="ALL"[^>]*>)[\s\S]*?(</button>)',r'\g<1>시연 영상 보기\2',mm[4],count=1)
   if n!=1:raise ValueError('Overview button missing: '+g)
   return mm[1]+'<div class="diagram-tools"><p class="diagram-hint">구조도에서 항목을 선택하세요.</p>'+btn+'</div>'+diagram(g,data[g])
  s,n=re.subn(pattern,edit,s,count=1)
  if n!=1:raise ValueError('Unexpected diagram layout: '+g)
 s=s.replace('전체 시연은 좌측 버튼에서 확인할 수 있습니다.','시연 영상은 구조도 위 버튼에서 확인할 수 있습니다.')
 return re.sub(r'</head>',lambda _:CSS+'\n</head>',s,count=1,flags=re.I)

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('file',nargs='?',default='portfolio/index.html');p.add_argument('--dry-run',action='store_true');a=p.parse_args();path=pathlib.Path(a.file)
 try:
  raw=path.read_bytes();out=patch(raw.decode('utf-8-sig'))
  if a.dry_run:print('OK: v9 validation. No file changed.');return 0
  root=path.resolve().parent.parent;backup=root.parent/(root.name+'-portfolio-v9-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.html');shutil.copy2(path,backup)
  tmp=path.with_name(path.name+'.v9.tmp');tmp.write_bytes((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+out.encode('utf-8'));tmp.replace(path)
  print('OK: v9 applied; readable labels and controls, accurate demo names.');print('Fixed media layout, 20 nodes and 9 video templates preserved.');print('Backup: '+str(backup));print('No git commit or push performed.');return 0
 except (OSError,ValueError,KeyError,TypeError,AssertionError) as e:print('STOP: '+str(e),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
