#!/usr/bin/env python3
"""v11: restore three profile video previews and keyboard section navigation (requires v10)."""
import argparse, datetime, pathlib, re, shutil, sys
MARK='portfolio-navigation-v11'
VIDEOS=('demo-timeline','demo-tracking','demo-mocap')
CSS=r'''<style id="portfolio-navigation-v11">
.hero .skills{align-items:start}
.hero .skills>div{display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(3em,auto) auto;gap:6px}
.hero .skills .profile-preview{grid-area:auto;width:100%;max-width:none;margin:6px 0 0;min-width:0}
.hero .skills .profile-preview video{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:contain;background:#20201e;border:0;border-radius:6px}
.keyboard-section-guide{border-top:1px solid var(--line);margin:12px 4px 0;padding:12px 0 2px;color:var(--ink);font-size:15px;line-height:1.5}
.keyboard-section-guide>strong{display:block;margin-bottom:7px;font-size:15px;font-weight:700}
.keyboard-section-guide>span{display:flex;align-items:center;gap:7px;white-space:nowrap;margin:5px 0}
.keyboard-section-guide kbd{font:inherit;font-size:17px;font-weight:700;display:inline-grid;place-items:center;min-width:26px;height:28px;border:1px solid #a69c8f;border-radius:4px;background:#fffdfa;color:var(--ink)}
@media(max-width:1100px){.keyboard-section-guide{display:none}}
@media(max-width:760px){.hero .skills>div{grid-template-rows:auto auto auto}.hero .skills .profile-preview{max-width:none;margin-bottom:8px}}
</style>'''
JS=r'''<script id="portfolio-navigation-v11-script">
(() => {
  'use strict';
  const links=[...document.querySelectorAll('.page-index .index-links a[href^="#"]')];
  const entries=links.map(link=>({link,target:document.getElementById(link.getAttribute('href').slice(1))})).filter(x=>x.target);
  if(!entries.length)return;
  const reduce=matchMedia('(prefers-reduced-motion: reduce)');
  let requested=null,requestedAt=0,requestedY=0;
  const reset=()=>{requested=null;};
  for(const event of ['wheel','touchstart','pointerdown','hashchange','resize'])addEventListener(event,reset,{passive:true});
  function maxY(){return Math.max(0,document.documentElement.scrollHeight-window.innerHeight);}
  function targetY(entry){const margin=parseFloat(getComputedStyle(entry.target).scrollMarginTop)||24;return Math.max(0,Math.min(maxY(),window.scrollY+entry.target.getBoundingClientRect().top-margin));}
  function current(){
    if(requested!==null&&(performance.now()-requestedAt<1100||Math.abs(window.scrollY-requestedY)<4))return requested;
    requested=null;
    if(maxY()>0&&window.scrollY>=maxY()-3)return entries.length-1;
    let i=0;
    for(let j=0;j<entries.length;j++)if(entries[j].target.getBoundingClientRect().top<=80)i=j;
    return i;
  }
  document.addEventListener('keydown',e=>{
    if(e.defaultPrevented||e.isComposing||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey||!['ArrowUp','ArrowDown'].includes(e.key))return;
    const t=e.target;
    if(document.fullscreenElement||document.querySelector('dialog[open]')||(t instanceof Element&&(t.closest('input,textarea,select,video,audio,iframe,[role="slider"],[role="textbox"],dialog')||t.isContentEditable)))return;
    const i=current(),next=Math.max(0,Math.min(entries.length-1,i+(e.key==='ArrowDown'?1:-1)));
    e.preventDefault();
    if(next===i)return;
    requested=next;requestedAt=performance.now();requestedY=targetY(entries[next]);
    window.scrollTo({top:requestedY,behavior:reduce.matches?'instant':'smooth'});
  });
})();
</script>'''
GUIDE='<div class="keyboard-section-guide" aria-label="키보드 방향키로 섹션 이동"><strong>키보드 이동</strong><span><kbd>↑</kbd> 이전 섹션</span><span><kbd>↓</kbd> 다음 섹션</span></div>'

def patch(s):
    if MARK in s: raise ValueError('Already updated to v11. No file changed.')
    if 'id="portfolio-autoflow-v10"' not in s: raise ValueError('Apply v10 first. No file changed.')
    if s.count('<template id="single-media-')!=9:raise ValueError('Expected 9 existing video templates.')
    # Existing template content is reused without renaming or modifying the media files.
    figures=[]
    for vid in VIDEOS:
        pattern=r'<template\s+id="single-media-'+re.escape(vid)+r'"[^>]*>\s*(<figure\b[\s\S]*?</figure>)\s*</template>'
        m=re.search(pattern,s,re.I)
        if not m:raise ValueError('Missing video template: '+vid)
        fig=m[1]
        if len(re.findall(r'<video\b',fig,re.I))!=1:raise ValueError('Unexpected video template: '+vid)
        fig=re.sub(r'<figure\b[^>]*>',f'<figure class="evidence profile-preview" id="profile-preview-{vid}">',fig,count=1,flags=re.I)
        fig=re.sub(r'<figcaption\b[^>]*>[\s\S]*?</figcaption>','',fig,flags=re.I)
        # Standard controls and muted inline playback. Existing video-previews.js observes data-preview.
        if not re.search(r'<video\b[^>]*\bdata-preview\b',fig,re.I):fig=re.sub(r'<video\b','<video data-preview',fig,count=1,flags=re.I)
        figures.append(fig)
    profile=re.search(r'<section\b(?=[^>]*\bid=["\']profile["\'])[^>]*>[\s\S]*?</section>',s,re.I)
    if not profile:raise ValueError('Profile section not found.')
    block=profile[0]
    skills=re.search(r'<div\b[^>]*\bclass=["\'][^"\']*\bskills\b[^"\']*["\'][^>]*>\s*(<div\b[^>]*>\s*<strong\b[^>]*>[\s\S]*?</strong>\s*<span\b[^>]*>[\s\S]*?</span>\s*</div>\s*){3}</div>',block,re.I)
    if not skills:raise ValueError('Expected three existing skill rows; no file changed.')
    i=iter(figures)
    updated,n=re.subn(r'(</span>)(\s*</div>)',lambda m:m[1]+next(i)+m[2],skills[0],flags=re.I)
    if n!=3:raise ValueError('Unexpected skills markup.')
    block=block[:skills.start()]+updated+block[skills.end():]
    s=s[:profile.start()]+block+s[profile.end():]
    pattern=r'(<nav\b[^>]*\bclass=["\'][^"\']*\bpage-index\b[^"\']*["\'][^>]*>[\s\S]*?)(</nav>)'
    s,n=re.subn(pattern,lambda m:m[1]+GUIDE+m[2],s,count=1,flags=re.I)
    if n!=1:raise ValueError('Index not found.')
    if len(re.findall(r'</head>',s,re.I))!=1 or len(re.findall(r'</body>',s,re.I))!=1:raise ValueError('Unexpected HTML structure.')
    s=re.sub(r'</head>',lambda _:CSS+'\n</head>',s,count=1,flags=re.I)
    return re.sub(r'</body>',lambda _:JS+'\n</body>',s,count=1,flags=re.I)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('file',nargs='?',default='portfolio/index.html');p.add_argument('--dry-run',action='store_true');a=p.parse_args();path=pathlib.Path(a.file)
    try:
        raw=path.read_bytes();out=patch(raw.decode('utf-8-sig'))
        if a.dry_run:print('OK: v11 validation. No file changed.');return 0
        root=path.resolve().parent.parent;backup=root.parent/(root.name+'-portfolio-v11-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.html');shutil.copy2(path,backup)
        tmp=path.with_name(path.name+'.v11.tmp');tmp.write_bytes((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+out.encode('utf-8'));tmp.replace(path)
        print('OK: v11 applied; 3 profile video previews and Up/Down keyboard section navigation.');print('Backup: '+str(backup));print('No git commit or push performed.');return 0
    except (OSError,ValueError) as e:print('STOP: '+str(e),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
