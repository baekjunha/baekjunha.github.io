#!/usr/bin/env python3
"""Portfolio v6: hide the floating index and allocate its width to the page.
Requires v5. Preserves navigation markup, media mappings, and all existing files."""
import argparse, datetime, pathlib, re, shutil, sys
MARK='portfolio-evidence-v6'
CSS='''<style id="portfolio-evidence-v6">
/* The index is deliberately hidden, not removed. */
.page-index { display:none !important; }
.site-header,.layout,.site-footer { max-width:1920px; }
.layout { display:block; width:100%; padding-inline:clamp(20px,2.5vw,44px); }
.layout > main { display:block; width:100%; max-width:none; min-width:0; margin:0; }
.diagram-card .evidence-layout {
  grid-template-columns:minmax(0,1fr) minmax(0,clamp(38%,calc(var(--stage-height) * var(--media-ratio) + 28px),70%));
}
.hero .skills .evidence { max-width:none; }
@media(max-width:760px) {
  .layout { padding-inline:20px; }
  .diagram-card .evidence-layout { grid-template-columns:minmax(0,1fr); }
}
</style>'''

def patch(s):
    if MARK in s: raise ValueError('Already updated to v6. No file changed.')
    if 'id="portfolio-evidence-v5"' not in s: raise ValueError('Apply v5 first. No file changed.')
    if s.lower().count('</head>')!=1: raise ValueError('Unexpected document head.')
    if s.count('<template id="single-media-')!=9: raise ValueError('Expected 9 video templates; no file changed.')
    old='Math.min(660,Math.max(280,Math.round(width*.42)))'
    new='Math.min(820,Math.max(280,Math.round(width*.46)))'
    if s.count(old)!=1: raise ValueError('Unexpected v5 sizing function; no file changed.')
    s=s.replace(old,new,1)
    return re.sub(r'</head>',lambda _:CSS+'\n</head>',s,count=1,flags=re.I)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('file',nargs='?',default='portfolio/index.html');p.add_argument('--dry-run',action='store_true');a=p.parse_args();path=pathlib.Path(a.file)
    try:
        raw=path.read_bytes();out=patch(raw.decode('utf-8-sig'))
        if a.dry_run: print('OK: v6 validation. No file changed.');return 0
        root=path.resolve().parent.parent;backup=root.parent/(root.name+'-portfolio-v6-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.html');shutil.copy2(path,backup)
        tmp=path.with_name(path.name+'.v6.tmp');tmp.write_bytes((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+out.encode('utf-8'));tmp.replace(path)
        print('OK: v6 applied; floating index hidden, wider content and evidence.');print('All 9 video templates and media assignments preserved.');print('Backup: '+str(backup));print('No git commit or push performed.');return 0
    except (OSError,ValueError) as e: print('STOP: '+str(e),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
