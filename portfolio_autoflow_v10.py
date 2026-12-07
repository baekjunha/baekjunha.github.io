#!/usr/bin/env python3
"""v10: visible-diagram automatic node traversal, every 1000 ms; requires v9."""
import argparse, datetime, pathlib, re, shutil, sys
MARK='portfolio-autoflow-v10'
CSS='''<style id="portfolio-autoflow-v10">
.diagram-card .auto-flow-controls{display:flex;align-items:center;gap:8px;margin:0 0 10px;min-height:44px;flex-wrap:wrap}
.diagram-card .auto-flow-controls button{font:inherit;font-size:16px;font-weight:700;min-height:44px;padding:8px 14px;border:1px solid var(--line);border-radius:6px;background:#fffdfa;color:var(--ink);cursor:pointer}
.diagram-card .auto-flow-controls button:hover{border-color:#98502f}
.diagram-card .auto-flow-controls .auto-flow-status{font-size:15px;color:var(--muted);font-variant-numeric:tabular-nums;min-width:7ch}
.diagram-card .evidence-left{height:calc(var(--stage-height) + 246px)}
@media(max-width:900px){.diagram-card .evidence-left{height:auto}}
</style>'''
JS=r'''<script id="portfolio-autoflow-v10-script">
(() => {
  'use strict';
  const orders = {
    control: ['PC','IPAD','CTRL','SEQ','CAM','OUT','REVIEW','API'],
    rokoko: ['SUIT','CAP','FBX','IK','SHOT'],
    'vp-shoot': ['MARS','LL','OFFSET','CC','CINE','ICVFX','ND']
  };
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const states = [];
  let active = null, timer = null;
  function stopTimer(){if(timer !== null){clearTimeout(timer);timer=null;}}
  function selected(s){return s.card.querySelector('.compact-diagram g.node[aria-pressed="true"]')?.dataset.evidenceId;}
  function sync(s){
    const i=s.order.indexOf(selected(s));
    s.button.textContent=s.enabled?'자동 순회 정지':'자동 순회 시작';
    s.button.setAttribute('aria-pressed',String(s.enabled));
    s.status.textContent=(i<0?'–':String(i+1))+' / '+s.order.length;
  }
  function pause(s){s.started=true;s.enabled=false;if(active===s){stopTimer();active=null;}sync(s);choose();}
  function advance(s){
    const index=s.order.indexOf(selected(s));
    selectEvidence(s.card,s.order[(index+1)%s.order.length]);sync(s);
  }
  function visibility(s){
    const r=s.card.getBoundingClientRect();
    const h=window.innerHeight || document.documentElement.clientHeight;
    return Math.max(0,Math.min(h,r.bottom)-Math.max(0,r.top))/Math.max(1,Math.min(h,r.height));
  }
  function schedule(){
    stopTimer();if(!active||document.hidden)return;
    const s=active;
    timer=setTimeout(()=>{timer=null;if(active!==s||!s.enabled||document.hidden||visibility(s)<0.35){choose();return;}advance(s);schedule();},1000);
  }
  function choose(){
    const visible=states.map(s=>({s,score:visibility(s)})).filter(x=>x.s.enabled&&x.score>=0.35).sort((a,b)=>b.score-a.score);
    const next=document.hidden?null:visible[0]?.s||null;
    if(next!==active){stopTimer();active=next;if(active){if(!active.started){active.started=true;selectEvidence(active.card,active.order[0]);sync(active);}else if(!active.order.includes(selected(active)))advance(active);schedule();}}
    else if(active&&timer===null)schedule();
  }
  for(const card of document.querySelectorAll('.diagram-card[data-diagram]')){
    const order=orders[card.dataset.diagram];
    const tools=card.querySelector('.diagram-tools');
    if(!order||!tools)continue;
    const ids=[...card.querySelectorAll('.compact-diagram g.node[data-evidence-id]')].map(n=>n.dataset.evidenceId);
    if(ids.length!==order.length||!order.every(id=>ids.includes(id)))continue;
    const controls=document.createElement('div');controls.className='auto-flow-controls';
    const button=document.createElement('button');button.type='button';
    const status=document.createElement('span');status.className='auto-flow-status';
    controls.append(button,status);tools.after(controls);
    const s={card,order,enabled:!reduced.matches,started:false,button,status};states.push(s);sync(s);
    button.addEventListener('click',()=>{
      if(s.enabled){pause(s);return;}
      s.enabled=true;sync(s);choose();
    });
    // A manual node/overview/media action always takes precedence over rotation.
    card.addEventListener('click',e=>{
      if(e.target.closest('.compact-diagram g.node,button[data-node],.media-switch button,.single-stage img,.single-stage video')){pause(s);queueMicrotask(()=>sync(s));}
    },true);
    card.addEventListener('keydown',e=>{
      if((e.key==='Enter'||e.key===' ')&&e.target.closest('.compact-diagram g.node,button[data-node],.media-switch button,.single-stage img,.single-stage video')){pause(s);queueMicrotask(()=>sync(s));}
    },true);
    // Native video controls do not consistently bubble click events.
    card.addEventListener('pointerdown',e=>{if(e.target.closest('.single-stage video'))pause(s);},true);
  }
  let raf=0;
  function refresh(){if(!raf)raf=requestAnimationFrame(()=>{raf=0;choose();});}
  addEventListener('scroll',refresh,{passive:true});addEventListener('resize',refresh);
  document.addEventListener('visibilitychange',choose);
  reduced.addEventListener('change',()=>{if(reduced.matches){for(const s of states){s.enabled=false;sync(s);}choose();}});
  choose();
})();
</script>'''

def patch(s):
    if MARK in s: raise ValueError('Already updated to v10. No file changed.')
    if 'id="portfolio-evidence-v9"' not in s: raise ValueError('Apply v9 first. No file changed.')
    if s.count('id="compact-diagram-bind"') != 1 or s.count('<template id="single-media-') != 9 or s.count('class="diagram-tools"') != 3: raise ValueError('Unexpected v9 document structure. No file changed.')
    if len(re.findall(r'</head>',s,re.I))!=1 or len(re.findall(r'</body>',s,re.I))!=1: raise ValueError('Unexpected HTML structure.')
    s=re.sub(r'</head>',lambda _:CSS+'\n</head>',s,count=1,flags=re.I)
    return re.sub(r'</body>',lambda _:JS+'\n</body>',s,count=1,flags=re.I)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('file',nargs='?',default='portfolio/index.html');p.add_argument('--dry-run',action='store_true');a=p.parse_args();path=pathlib.Path(a.file)
    try:
        raw=path.read_bytes();out=patch(raw.decode('utf-8-sig'))
        if a.dry_run: print('OK: v10 validation. No file changed.');return 0
        root=path.resolve().parent.parent;backup=root.parent/(root.name+'-portfolio-v10-backup-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.html');shutil.copy2(path,backup)
        tmp=path.with_name(path.name+'.v10.tmp');tmp.write_bytes((b'\xef\xbb\xbf' if raw.startswith(b'\xef\xbb\xbf') else b'')+out.encode('utf-8'));tmp.replace(path)
        print('OK: v10 applied; 3 diagrams, 20 nodes, 1000 ms automatic traversal.');print('Manual selection pauses automatic rotation. Existing media preserved.');print('Backup: '+str(backup));print('No git commit or push performed.');return 0
    except (OSError,ValueError) as e: print('STOP: '+str(e),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
