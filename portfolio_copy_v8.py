#!/usr/bin/env python3
"""Portfolio v8: concise technical copy and readable typography; requires v7."""
import argparse, datetime, json, pathlib, re, shutil, sys
MARK='portfolio-evidence-v8'
CSS=r'''<style id="portfolio-evidence-v8">
/* Type hierarchy only: keep the v7 evidence grid and stage dimensions. */
body{font-size:18px;line-height:1.65}
.hero .roles{font-size:clamp(21px,2.2vw,27px);line-height:1.4}
.hero p,.section .lead{font-size:18px;line-height:1.65}
.hero .skills strong{font-size:18px;line-height:1.4}
.hero .skills > div > span{font-size:16px;line-height:1.55}
.section h3{font-size:clamp(22px,2.2vw,26px);line-height:1.4}
.diagram-card > h4,.contribution h4{font-size:20px;line-height:1.4}
.contribution dd,.credits p,.reference-section .reference-intro,.reference-note,.reference-card a,.section .muted{font-size:16px;line-height:1.6}
.tag,.number,.eyebrow,.kicker{font-size:14px;line-height:1.5}
.site-header,.site-footer{font-size:15px}
.page-index .index-title{font-size:14px;font-weight:700;line-height:1.4}
.page-index .index-links a{font-size:15px;line-height:1.45;padding-block:8px}
.page-index .index-links a[data-index-level="child"]{font-size:14px}
.diagram-card .compact-diagram .node text{font-size:14px}
.diagram-card .diagram-hint{font-size:15px!important;line-height:1.45;font-weight:500}
.diagram-card .diagram-buttons button[data-node="ALL"],.diagram-card .media-switch,.diagram-card .media-switch button{font-size:15px;line-height:1.4}
.diagram-card .node-detail{grid-template-rows:34px 64px auto 34px;font-size:17px}
.diagram-card .node-detail>strong{font-size:22px;line-height:1.4;white-space:normal;height:auto}
.diagram-card .node-detail>p{font-size:17px;line-height:1.5}
.diagram-card .node-detail .media-slot{height:calc(var(--stage-height) + 51px)}
.diagram-card .node-detail .media-slot figcaption{font-size:15px;height:46px;line-height:1.45;font-weight:500}
.diagram-card .node-detail .media-slot figcaption strong{font-size:15px;font-weight:650}
.diagram-card .node-detail .media-switch{height:34px}
.diagram-card .evidence-left{height:calc(var(--stage-height) + 183px)}
.diagram-card .no-evidence{font-size:16px}
.evidence figcaption,.reference-card figcaption,.reference-card figcaption strong{font-size:16px;line-height:1.5}
@media(max-width:1100px){.page-index .index-links a[data-index-level="child"]{font-size:14px}}
@media(max-width:760px){body{font-size:17px}.diagram-card .evidence-left{height:auto}.diagram-card .node-detail{grid-template-rows:34px 88px auto 34px}.diagram-card .node-detail>strong{font-size:20px}.diagram-card .node-detail>p{font-size:16px}.diagram-card .node-detail .media-slot{height:calc(var(--stage-height) + 67px)}.diagram-card .node-detail .media-slot figcaption{height:62px}.diagram-card .diagram-hint{font-size:14px!important}}
</style>'''
# Exact substitutions only: don't rewrite unmatched or newly authored prose.
COPY={
'Blueprint(동작 로직) · UMG(화면 UI) · Sequencer(샷 타임라인) · Remote Control(웹 제어)':'Blueprint · UMG · Sequencer · Remote Control',
'Live Link(실시간 데이터 수신) · VIVE Mars(카메라 위치 추적 장비) · nDisplay(촬영용 화면 출력) · Switchboard(출력 실행 관리)':'Live Link · VIVE Mars CamTrack · nDisplay · Switchboard',
'Rokoko(동작 기록 센서 슈트) · FBX(동작을 옮기는 파일 형식) · IK Retarget(다른 캐릭터에 동작 옮기기)':'Rokoko · FBX · IK Retargeter',
'Unreal Engine 5.7을 기반으로 실시간 콘텐츠 제어 시스템을 구현하고, 실제 카메라의 트래킹 데이터를 가상 촬영 환경에 연동했습니다.':'UE 5.7 기반 촬영 제어 시스템 구현 및 실시간 카메라 트래킹 연동.',
'Unreal Engine에서 여러 샷을 선택·재생하고 카메라와 조명을 조절하며, 촬영 검토 내용까지 저장하는 실시간 콘텐츠 제어 시스템입니다.':'PC·iPad 기반 샷 제어, 카메라·조명 조절 및 ReviewPad 기록 저장·복원 시스템.',
'Blueprint 제어 로직과 UMG 인터페이스를 구현했습니다. 샷 선택·재생, 카메라·조명 조절, ReviewPad 검토 기록의 저장·불러오기를 담당했습니다.':'Blueprint 제어 로직, UMG·Remote Control 인터페이스, ReviewPad 저장·복원 구현.',
'PC의 조작 화면과 iPad의 웹 인터페이스에서 샷을 선택하고 재생을 제어할 수 있도록 Sequencer와 Remote Control을 연동했습니다.':'Sequencer와 Remote Control을 연동해 PC·iPad에서 샷 선택 및 재생 제어.',
'촬영 검토 시 화면에 남긴 필기와 샷 이름, 재생 위치를 저장하고 다시 불러올 수 있도록 구현했습니다. 샷 내부 프레임을 전체 타임라인의 위치로 변환해 검토 시점으로 이동합니다.':'샷·프레임·필기 데이터 저장 및 복원. 샷 상대 프레임을 마스터 타임라인 위치로 변환해 검토 시점으로 이동.',
'웹 인터페이스는 HTTP로 검토 기록을 주고받고, Sequencer는 저장한 프레임으로 이동합니다.':'HTTP API · SQL 연동.',
'센서 슈트로 기록한 동작을 FBX 파일로 옮긴 뒤, Unreal의 IK Retargeter로 사람의 동작을 캐릭터의 뼈대에 맞췄습니다. VPSync에 활용한 캐릭터 애니메이션 제작 과정입니다.':'Rokoko 캡처 데이터의 FBX Export 및 IK Retargeting, VPSync 캐릭터 애니메이션 적용.',
'VIVE Mars CamTrack과 Live Link를 활용해 실제 카메라의 위치·회전을 Unreal Engine에 연동하고 Unreal의 nDisplay로 촬영 배경을 출력할 수 있도록 설정했습니다.':'VIVE Mars CamTrack·Live Link 기반 실물 카메라 Transform 연동 및 nDisplay 출력 환경 구성.',
'Live Link 소스와 카메라 연결, 좌표·회전 보정, nDisplay 구성 및 실제 카메라 움직임에 따른 가상 카메라 반응 확인.':'Live Link 연동, 좌표·회전 보정, nDisplay 구성 및 트래킹 반응 검증.',
'실물 카메라와 가상 카메라의 위치·회전을 보정하고 nDisplay에서 배경을 보여줄 화면 영역(Viewport)과 실제 카메라 시점에 맞춰 배경을 그리는 가상 카메라(ICVFX)를 설정했습니다. 에디터에서 참호 장면의 nDisplay 투영을 확인했습니다.':'실물·가상 카메라 Transform 보정, ICVFX Camera 바인딩 및 nDisplay Viewport 투영 확인.',
'전체 샷이 모인 타임라인에서 샷을 추가·삭제하고 에디터의 테스트 실행(PIE)을 다시 시작하자 버튼이 3개 → 4개 → 3개로 갱신됐습니다. 각 버튼은 해당 샷 구간을 재생합니다.':'Master Sequence의 샷 추가·삭제 후 PIE 재실행 시 샷 선택 버튼 자동 갱신 및 재생 확인.',
'구조도 노드를 선택하면 우측 자료가 바뀝니다.':'노드 선택 · 구현 자료 확인',
'구조도 노드를 선택하면 우측 자료가 변경됩니다.':'노드 선택 · 구현 자료 확인',
}
# Keep implementation details rather than dictionary definitions.
DESC={
'control':{'ALL':'PC·iPad 조작과 샷 타임라인, 가상 촬영 환경.','PC':'UMG에서 샷·재생 상태 및 카메라·조명 파라미터 제어.','IPAD':'Remote Control Web App을 통한 샷 선택 및 재생 제어.','CTRL':'현재 프레임과 샷 구간을 기준으로 상대 진행률 계산.','SEQ':'Master Sequence의 Shot Track 및 샷별 재생 구간 제어.','CAM':'Remote Control 초점거리 값 변경 감지.','OUT':'웹 인터페이스에서 샷 선택 시 Unreal 실행 화면 전환.','REVIEW':'샷·상대 프레임·필기 데이터 저장 및 복원.','API':'SQL 저장 및 HTTP API를 통한 검토 기록 연동.'},
'rokoko':{'ALL':'모션캡처 및 캐릭터 적용 시연.','SUIT':'Rokoko 센서 슈트 기반 캡처 환경.','CAP':'실제 동작과 Unreal 캐릭터 적용 결과 비교.','FBX':'Rokoko 모션 데이터 FBX Export.','IK':'IK Retargeter를 활용한 캐릭터 간 모션 전송.','SHOT':'Master Sequence 내 SH020 샷 배치.'},
'vp-shoot':{'ALL':'실제 카메라와 Unreal 카메라 움직임 비교.','MARS':'실물 카메라·모니터 및 트래킹 환경.','LL':'VIVE Mars Rover1 데이터 수신.','OFFSET':'Transform Axis Switch 및 Offset Position 설정.','CC':'Rover1 Transform을 Live Link Component Controller로 전달.','CINE':'참호 환경의 CineCamera Transform 및 설정 확인.','ICVFX':'ICVFX Camera의 External Cine Camera Actor 선택.','ND':'Viewport의 Mesh Projection Policy를 Plane으로 설정.'}}
CAPTIONS={
'PC의 UMG 조작 화면':'UMG Operator UI',
'샷 내부 상대 진행률을 계산하는 Blueprint':'샷 상대 진행률 계산 Blueprint',
'Sequencer의 샷 타임라인과 에디터 화면':'Master Sequence · Shot Track',
'Remote Control 초점거리 변경 감지 로직':'Focal Length 변경 감지 Blueprint',
'샷 이름, 필기 데이터 및 프레임의 SQL 저장 기록':'SQL 저장 기록 · ShotName / DrawingData / Frame',
'마스터 타임라인의 SH020 샷 배치 (개별 Animation Track은 이 화면에서 확인되지 않음)':'SH020 샷 배치 · 개별 Animation Track은 확인되지 않음',
'Rover1과 Live Link Component Controller 연결':'Rover1 · Live Link Component Controller',
'Live Link Source와 Rover1 수신 상태':'Live Link · Rover1 수신 상태',
'ICVFX Camera의 Cine Camera Actor 선택 화면':'External Cine Camera Actor 선택 화면',
'Viewport의 Mesh Projection Policy 설정':'Mesh Projection Policy 설정',
}
VIDEO_CAPS={'demo-timeline':'VPSync 조작 · Sequencer 타임라인','demo-content':'가상 촬영 환경','demo-pc-ipad':'PC·iPad 조작 화면 비교','demo-camera-controls':'웹 인터페이스를 통한 샷 전환','demo-reviewpad':'Unreal · iPad ReviewPad 비교','demo-mocap':'Rokoko 캡처 · Unreal 캐릭터 비교','demo-retarget':'IK Retargeter 작업 화면','demo-cinecamera':'CineCamera 위치·회전 및 설정','demo-tracking':'실물 카메라 · Unreal 화면 비교'}
def patch(s):
 if MARK in s:raise ValueError('Already updated to v8. No file changed.')
 if 'id="portfolio-evidence-v7"' not in s:raise ValueError('Apply v7 first. No file changed.')
 if s.lower().count('</head>')!=1 or s.count('<template id="single-media-')!=9:raise ValueError('Unexpected document structure. No file changed.')
 m=re.search(r'\bconst\s+evidenceData\s*=\s*',s)
 if not m:raise ValueError('evidenceData not found.')
 data,end=json.JSONDecoder().raw_decode(s[m.end():]);end+=m.end()
 if set(data)!=set(DESC):raise ValueError('Unexpected diagram groups.')
 for g,items in data.items():
  if {n['id'] for n in items}!=set(DESC[g]):raise ValueError('Unexpected node IDs: '+g)
  for n in items:
   n['description']=DESC[g][n['id']]
   if g=='rokoko' and n['id']=='FBX' and not n.get('media'):n['description']+=' 직접 작업 화면 미등록.'
   if g=='rokoko' and n['id']=='SHOT':n['description']+=' 개별 Animation Track은 별도 증빙 필요.'
   for entry in n.get('media',[]):
    if entry.get('caption') in CAPTIONS:entry['caption']=CAPTIONS[entry['caption']]
 s=s[:m.end()]+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+s[end:]
 for old,new in COPY.items():s=s.replace(old,new)
 # Only change the existing caption of each known template; preserve the video markup itself.
 for key,caption in VIDEO_CAPS.items():
  pattern=r'(<template id="single-media-'+re.escape(key)+r'"[^>]*>)([\s\S]*?)(</template>)'
  def edit(match):
   body=match[2]
   body=re.sub(r'<figcaption\b[^>]*>[\s\S]*?</figcaption>',lambda _: '<figcaption>'+caption+'</figcaption>',body,count=1)
   if '<figcaption' not in body:body=body.replace('</figure>','<figcaption>'+caption+'</figcaption></figure>',1)
   return match[1]+body+match[3]
  s,count=re.subn(pattern,edit,s,count=1)
  if count!=1:raise ValueError('Video template missing: '+key)
 return re.sub(r'</head>',lambda _:CSS+'\n</head>',s,count=1,flags=re.I)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('file',nargs='?',default='portfolio/index.html');p.add_argument('--dry-run',action='store_true');a=p.parse_args();path=pathlib.Path(a.file)
 try:
  raw=path.read_bytes();out=patch(raw.decode('utf-8-sig'))
  if a.dry_run:print('OK: v8 validation. No file changed.');return 0
  root=path.resolve().parent.parent;backup=root.parent/(root.name+'-portfolio-v8-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.html');shutil.copy2(path,backup)
  tmp=path.with_name(path.name+'.v8.tmp');tmp.write_bytes((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+out.encode('utf-8'));tmp.replace(path)
  print('OK: v8 applied; concise technical copy, readable typography, fixed evidence layout preserved.');print('All media assignments and 9 video templates preserved.');print('Backup: '+str(backup));print('No git commit or push performed.');return 0
 except (OSError,ValueError,KeyError,TypeError) as e:print('STOP: '+str(e),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
