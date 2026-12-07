#!/usr/bin/env python3
"""Portfolio v7: stable evidence stage and compact restored index. Requires v6."""
import argparse, datetime, json, pathlib, re, shutil, sys
MARK='portfolio-evidence-v7'
CSS=r'''<style id="portfolio-evidence-v7">
/* A single responsive grid. Media selection never changes the columns or height. */
.site-header,.layout,.site-footer{max-width:1760px;width:100%;padding-inline:clamp(20px,2.2vw,36px)}
.layout{display:grid;grid-template-columns:minmax(0,1fr) 156px;column-gap:26px;align-items:start}
.layout>main{grid-column:1;grid-row:1;display:block;width:100%;max-width:none;min-width:0;margin:0}
.page-index{display:block!important;grid-column:2;grid-row:1;position:sticky;top:24px;align-self:start;margin-top:32px;padding:12px 10px;background:transparent;color:var(--ink);border:1px solid var(--line);border-radius:8px;overflow:auto;max-height:calc(100vh - 48px)}
.page-index .index-title{display:block;margin:0 8px 8px;color:var(--muted);font-size:12px;font-weight:650;letter-spacing:0}
.page-index .index-links{display:flex;flex-direction:column;flex-wrap:nowrap;gap:2px;width:auto}
.page-index .index-links a{display:block;padding:7px 8px;color:var(--muted);font-size:13px;line-height:1.4;border-radius:4px;white-space:nowrap;text-decoration:none;box-shadow:none}
.page-index .index-links a[data-index-level="child"]{padding-left:18px;font-size:12px}
.page-index .index-links a.active,.page-index .index-links a:hover{background:#f0e7dc;color:var(--ink)}
.page-index .index-links a.active{box-shadow:inset 2px 0 #ff6a00;font-weight:650}
.hero .skills{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin-top:20px}
.hero .skills>div{display:block;padding:12px 0;border-top:1px solid var(--line);border-bottom:0}
.hero .skills>div>span{display:block;line-height:1.55}
.diagram-card .evidence-layout{container-type:inline-size;--stage-height:clamp(260px,32vw,540px);display:grid;grid-template-columns:minmax(0,36fr) minmax(0,64fr);gap:18px;align-items:start}
@supports(height:1cqw){.diagram-card .evidence-layout{--stage-height:clamp(240px,39cqw,540px)}}
.diagram-card .evidence-left{align-self:start;display:flex;flex-direction:column;justify-content:center;min-width:0;height:calc(var(--stage-height) + 8.6rem)}
.diagram-card[data-diagram] .evidence-left .compact-diagram{display:block;width:100%;height:var(--stage-height);max-width:none;max-height:none;flex:none;margin:0 auto;overflow:visible}
.diagram-card .node-detail{align-self:start;display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:30px 54px auto 32px;gap:0;min-width:0;padding:0 0 0 16px;border-left:1px solid var(--line);border-top:0}
.diagram-card .node-detail>strong{display:block;height:1.5em;min-height:0;line-height:1.4;margin:0;font-size:19px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.diagram-card .node-detail>p{height:100%;min-height:0;line-height:1.5;margin:0;overflow:auto;padding:3px 0 5px}
.diagram-card .node-detail .media-slot{width:100%;height:calc(var(--stage-height) + 2.9em + 5px);min-height:0;min-width:0}
.diagram-card .node-detail .media-slot figure{width:100%;margin:0;min-width:0}
.diagram-card .node-detail .single-stage,.diagram-card .node-detail .single-stage:has(.no-evidence){display:grid;place-items:center;width:100%;height:var(--stage-height);max-height:none;aspect-ratio:auto;margin:0;border:0;border-radius:0;background:transparent;overflow:hidden;min-width:0;min-height:0}
.diagram-card .node-detail .single-stage :is(img,video),.diagram-card .node-detail .single-stage .node-photo img{display:block;width:100%;height:100%;max-width:100%;max-height:100%;min-width:0;min-height:0;object-fit:contain;object-position:center;margin:0;border:0;border-radius:4px;background:transparent}
/* Explicit 100% box for video keeps native controls accessible, no crop. */
.diagram-card .node-detail .single-stage video{width:100%;height:100%;background:transparent}
.diagram-card .node-detail .media-slot figcaption{width:100%;height:2.9em;line-height:1.45;margin:5px 0 0;overflow:auto;text-align:left}
.diagram-card .node-detail .media-switch{height:32px;margin:0;justify-content:center;align-items:center}
.diagram-card .node-detail .media-switch[aria-hidden=true]{visibility:hidden;pointer-events:none}
@media(max-width:1100px){.layout{display:block}.page-index{position:static;margin:16px 0 0;max-height:none;padding:8px}.page-index .index-title{display:none}.page-index .index-links{flex-direction:row;flex-wrap:wrap}.page-index .index-links a[data-index-level="child"]{padding-left:8px;font-size:13px}}
@media(max-width:760px){.layout{padding-inline:18px}.hero .skills{grid-template-columns:1fr;gap:0}.hero .skills>div{padding:9px 0}.diagram-card .evidence-layout{grid-template-columns:minmax(0,1fr);gap:12px;--stage-height:clamp(210px,63cqw,450px)}.diagram-card .evidence-left{height:auto;justify-content:start}.diagram-card[data-diagram] .evidence-left .compact-diagram{width:100%;height:auto;max-width:440px}.diagram-card[data-diagram="rokoko"] .evidence-left .compact-diagram,.diagram-card[data-diagram="vp-shoot"] .evidence-left .compact-diagram{max-width:290px}.diagram-card .node-detail{padding:10px 0 0;border-top:1px solid var(--line);border-left:0;grid-template-rows:30px 72px auto 32px}}
</style>'''
LABELS={'profile':'프로필','vpsync':'VPSync','control':'촬영 제어','review':'ReviewPad','rokoko':'모션캡처','vp-shoot':'카메라 트래킹','references':'참고자료','contact':'연락처'}
CHILDREN={'control','review','rokoko'}
def patch(s):
 if MARK in s: raise ValueError('Already updated to v7. No file changed.')
 if 'id="portfolio-evidence-v6"' not in s: raise ValueError('Apply v6 first. No file changed.')
 if s.lower().count('</head>')!=1 or s.count('<template id="single-media-')!=9: raise ValueError('Unexpected document structure. No file changed.')
 for v in (5,6):
  s,n=re.subn(r'<style\s+id="portfolio-evidence-v'+str(v)+r'">[\s\S]*?</style>','',s,count=1)
  if n!=1: raise ValueError('Missing previous style v'+str(v))
 # Remove the adaptive media-size observer entirely rather than fighting inline variables.
 s,n=re.subn(r'// v5: media metadata determines[\s\S]*?(?=function selectEvidence\(card,id\)\{)','',s,count=1)
 if n!=1 or s.count('slot.append(fig);v5FitMedia(card,fig);')!=1: raise ValueError('Unexpected v5 renderer. No file changed.')
 s=s.replace('slot.append(fig);v5FitMedia(card,fig);','slot.append(fig);',1)
 # Preserve index link targets and existing scroll-highlight code; simplify only labels.
 nav_pattern=r'(<nav\b[^>]*\bclass=["\'][^"\']*\bpage-index\b[^"\']*["\'][^>]*>)([\s\S]*?)(</nav>)'
 def nav_edit(m):
  inner=m[2]
  inner=re.sub(r'(<span\b[^>]*class=["\']index-title["\'][^>]*>)[\s\S]*?(</span>)',r'\g<1>목차\2',inner)
  def label(a):
   start,key=a[1],a[2]
   if key not in LABELS: return a[0]
   if key in CHILDREN and 'data-index-level=' not in start: start=start[:-1]+' data-index-level="child">'
   return start+LABELS[key]+a[3]
  inner=re.sub(r'(<a\b[^>]*\bhref=["\']#([^"\']+)["\'][^>]*>)[\s\S]*?(</a>)',label,inner)
  return m[1]+inner+m[3]
 s,n=re.subn(nav_pattern,nav_edit,s,count=1)
 if n!=1: raise ValueError('Index navigation not found. No file changed.')
 # Remove redundant subsection numbering; top-level PROJECT 01 / 02 remain.
 s=re.sub(r'(<h3\b[^>]*>)\s*0[12]-\d+\.\s*',r'\1',s)
 return re.sub(r'</head>',lambda _:CSS+'\n</head>',s,count=1,flags=re.I)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('file',nargs='?',default='portfolio/index.html');p.add_argument('--dry-run',action='store_true');a=p.parse_args();path=pathlib.Path(a.file)
 try:
  raw=path.read_bytes();out=patch(raw.decode('utf-8-sig'))
  if a.dry_run: print('OK: v7 validation. No file changed.');return 0
  root=path.resolve().parent.parent;backup=root.parent/(root.name+'-portfolio-v7-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.html');shutil.copy2(path,backup)
  tmp=path.with_name(path.name+'.v7.tmp');tmp.write_bytes((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+out.encode('utf-8'));tmp.replace(path)
  print('OK: v7 applied; stable 36:64 layout, restored compact index, simplified headings.');print('All 9 video templates and media assignments preserved.');print('Backup: '+str(backup));print('No git commit or push performed.');return 0
 except (OSError,ValueError) as e: print('STOP: '+str(e),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
