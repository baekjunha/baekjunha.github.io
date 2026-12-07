#!/usr/bin/env python3
"""Portfolio v5: adaptive evidence width, larger native-aspect media, stable desktop card height.
Requires v4; preserves all media assignments, controls and SVGs. No Git operations."""
import argparse, datetime, pathlib, re, shutil, sys
MARK = 'portfolio-evidence-v5'
CSS = r'''<style id="portfolio-evidence-v5">
/* Keep the card stable, but let the actual media frame follow the source aspect ratio. */
.diagram-card .evidence-layout {
  --media-ratio: 1.777778;
  --stage-height: 520px;
  grid-template-columns: minmax(0,1fr) minmax(0,clamp(38%,calc(var(--stage-height) * var(--media-ratio) + 28px),68%));
  align-items: start;
}
.diagram-card .evidence-left { align-self: center; }
.diagram-card[data-diagram] .evidence-left .compact-diagram { width:100%;height:var(--stage-height);max-width:none;max-height:none; }
.diagram-card .node-detail { min-width:0; }
.diagram-card .node-detail .media-slot { min-height:calc(var(--stage-height) + 2.9em + 5px); }
.diagram-card .node-detail .single-stage {
  display:block; width:min(100%,calc(var(--stage-height) * var(--media-ratio)));
  height:auto; aspect-ratio:var(--media-ratio); max-height:var(--stage-height);
  margin:0 auto 0 0; border:0; border-radius:5px; background:transparent; overflow:hidden;
}
.diagram-card .node-detail .single-stage :is(img,video),
.diagram-card .node-detail .single-stage .node-photo img {
  display:block;width:100%;height:100%;max-width:100%;max-height:100%;
  object-fit:contain;object-position:center;margin:0;border:0;border-radius:5px;background:transparent;
}
.diagram-card .node-detail .single-stage:has(.no-evidence) {
  display:grid;place-items:center;width:100%;height:var(--stage-height);aspect-ratio:auto;
}
.diagram-card .node-detail .media-slot figcaption { width:min(100%,calc(var(--stage-height) * var(--media-ratio))); }
.diagram-card .compact-diagram .node[aria-pressed=true] rect {stroke:#ff6a00!important;stroke-width:2.5!important;fill:#fff0e5!important;}
@media(max-width:760px) {
 .diagram-card .evidence-layout { grid-template-columns:minmax(0,1fr); }
 .diagram-card[data-diagram] .evidence-left .compact-diagram { height:auto;max-width:480px; }
 .diagram-card[data-diagram="rokoko"] .evidence-left .compact-diagram,
 .diagram-card[data-diagram="vp-shoot"] .evidence-left .compact-diagram { max-width:320px; }
 .diagram-card .node-detail .single-stage { width:min(100%,calc(var(--stage-height) * var(--media-ratio)));height:auto;aspect-ratio:var(--media-ratio); }
 .diagram-card .node-detail .media-slot { min-height:0; }
}
</style>'''
JS = r'''
// v5: media metadata determines its actual aspect ratio; the layout width determines the stage height.
const v5Observed = new WeakSet();
function v5SizeLayout(layout) {
 const width=layout.clientWidth;
 if(!width)return;
 const height=matchMedia('(max-width:760px)').matches
   ? Math.min(520,Math.max(220,Math.round(width*.95)))
   : Math.min(660,Math.max(280,Math.round(width*.42)));
 const value=height+'px';
 if(layout.style.getPropertyValue('--stage-height')!==value)layout.style.setProperty('--stage-height',value);
}
const v5Resize=typeof ResizeObserver==='function'?new ResizeObserver(entries=>{
 for(const {target} of entries)v5SizeLayout(target);
}):null;
window.addEventListener('resize',()=>document.querySelectorAll('.diagram-card .evidence-layout').forEach(v5SizeLayout));
function v5FitMedia(card,fig){
 const layout=card.querySelector('.evidence-layout');if(!layout)return;
 v5SizeLayout(layout);
 if(v5Resize&&!v5Observed.has(layout)){v5Observed.add(layout);v5Resize.observe(layout);}
 const media=fig.querySelector('.single-stage img,.single-stage video');
 const setRatio=(w,h)=>{if(!fig.isConnected||!w||!h)return;layout.style.setProperty('--media-ratio',String(w/h));};
 layout.style.setProperty('--media-ratio','1.777778');
 if(!media)return;
 if(media.tagName==='VIDEO'){
  setRatio(media.videoWidth||Number(media.getAttribute('width')),media.videoHeight||Number(media.getAttribute('height')));
  media.addEventListener('loadedmetadata',()=>setRatio(media.videoWidth,media.videoHeight));
 }else{
  // Ensure dimensions are available even for cards initially below the viewport.
  media.loading='eager';
  setRatio(media.naturalWidth,media.naturalHeight);
  media.addEventListener('load',()=>setRatio(media.naturalWidth,media.naturalHeight),{once:true});
 }
}
'''
def patch(s):
    if MARK in s: raise ValueError('Already updated to v5. No file changed.')
    if 'id="portfolio-evidence-v4"' not in s: raise ValueError('Apply v4 first. No file changed.')
    target='function selectEvidence(card,id){'
    if s.count(target)!=1 or s.count('slot.append(fig);')!=1: raise ValueError('Unexpected renderer; no file changed.')
    if s.lower().count('</head>')!=1: raise ValueError('Unexpected document head.')
    before=s.count('<template id="single-media-')
    if before!=9: raise ValueError('Expected 9 video templates; no file changed.')
    s=s.replace(target,JS+'\n'+target,1).replace('slot.append(fig);','slot.append(fig);v5FitMedia(card,fig);',1)
    s=re.sub(r'</head>',lambda _:CSS+'\n</head>',s,count=1,flags=re.I)
    return s

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('file',nargs='?',default='portfolio/index.html');p.add_argument('--dry-run',action='store_true');a=p.parse_args();path=pathlib.Path(a.file)
    try:
        raw=path.read_bytes();out=patch(raw.decode('utf-8-sig'))
        if a.dry_run: print('OK: v5 validation. No file changed.');return 0
        root=path.resolve().parent.parent;backup=root.parent/(root.name+'-portfolio-v5-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.html');shutil.copy2(path,backup)
        tmp=path.with_name(path.name+'.v5.tmp');tmp.write_bytes((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+out.encode('utf-8'));tmp.replace(path)
        print('OK: v5 applied; adaptive media width, larger native-aspect frame, stable desktop card height.');print('9 video templates and existing media assignments preserved.');print('Backup: '+str(backup));print('No git commit or push performed.');return 0
    except (OSError,ValueError) as e: print('STOP: '+str(e),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
