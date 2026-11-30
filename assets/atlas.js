/* Shared navigation and study views. The original instruments own their renderers. */
(() => {
  'use strict';
  const root=document.documentElement;
  const directory=document.querySelector('.site-directory');
  function closeDetails(details, focus) {
    if (!details?.open) return;
    details.open=false;
    if (focus) details.querySelector('summary')?.focus();
  }
  document.addEventListener('pointerdown', event => {
    for (const open of document.querySelectorAll('.site-directory[open], .scene-tools[open]')) {
      if (!open.contains(event.target)) closeDetails(open,false);
    }
  });
  document.addEventListener('keydown', event => {
    if (event.key==='Escape') {
      const open=document.querySelector('.site-directory[open], .scene-tools[open]');
      if(open) {closeDetails(open,true);event.stopPropagation();}
    }
  });
  directory?.addEventListener('toggle',()=>root.classList.toggle('directory-open',directory.open));

  const book=document.querySelector('[data-default-view]');
  if (book) {
    const panels=Array.from(book.querySelectorAll('[data-view]'));
    const links=Array.from(book.querySelectorAll('[data-view-link]'));
    const notes=Array.from(book.querySelectorAll('[data-notes-for]'));
    const bank=book.querySelector('.tuning-bank');
    let bankTarget=null;
    function placeBank() {
      if(!bank || !bankTarget)return;
      const parent=bankTarget.querySelector(innerWidth>660 && !root.classList.contains('focus-mode')?'.scene-intro':'.scene-visual');
      if(parent && bank.parentElement!==parent)parent.append(bank);
    }
    window.addEventListener('resize',placeBank);
    const find = id => panels.find(panel=>panel.dataset.view===id ||
      document.getElementById(id)?.closest('[data-notes-for]')?.dataset.notesFor===panel.dataset.view ||
      panel.dataset.alias.split(/\s+/).includes(id) ||
      (document.getElementById(id) && panel.contains(document.getElementById(id))));
    const defaultPanel=find(book.dataset.defaultView);
    function show(id) {
      const selected=find(id)||defaultPanel;
      for(const panel of panels) {
        const active=panel===selected;
        panel.toggleAttribute('data-active',active);
        panel.inert=!active;
        panel.setAttribute('aria-hidden',String(!active));
      }
      for(const note of notes) note.hidden=note.dataset.notesFor!==selected.dataset.view;
      bankTarget=selected;placeBank();
      for (const link of links) {
        if (link.dataset.viewLink===selected.dataset.view) link.setAttribute('aria-current','true');
        else link.removeAttribute('aria-current');
      }
      // Existing canvas renderers fit to their containers on resize.
      requestAnimationFrame(()=>window.dispatchEvent(new Event('resize')));
      return selected;
    }
    function openParents(target) {
      for(let e=target?.parentElement;e;e=e.parentElement) if(e.tagName==='DETAILS') e.open=true;
    }
    function fromHash(scroll) {
      let id;
      try{id=decodeURIComponent(location.hash.slice(1));}catch{return;}
      const target=id&&document.getElementById(id);
      if(id && !find(id)) {openParents(target);return;}
      const panel=show(id||book.dataset.defaultView);
      if(id && target) openParents(target);
      if(scroll && id) requestAnimationFrame(()=>panel.scrollIntoView({block:'start'}));
    }
    for (const link of links) link.addEventListener('click',event=>{
      if(event.button!==0||event.metaKey||event.ctrlKey||event.shiftKey||event.altKey) return;
      event.preventDefault();
      if(location.hash!==link.hash) history.pushState(null,'',link.hash);
      show(link.dataset.viewLink);
      if (book.getBoundingClientRect().top < -100) book.scrollIntoView({block:'start'});
    });
    if(root.classList.contains('page-chords') || root.classList.contains('page-tonnetz')){
      const toggle=document.createElement('button');
      toggle.type='button';toggle.className='focus-toggle';toggle.textContent='Focus';
      toggle.setAttribute('aria-label','Focus on this instrument');toggle.setAttribute('aria-pressed','false');
      book.querySelector('.view-rail').append(toggle);
      let savedScroll=0;
      function focusView(on){
        if(on)savedScroll=scrollY;
        root.classList.toggle('focus-mode',on);
        toggle.textContent=on?'Exit focus':'Focus';
        toggle.setAttribute('aria-pressed',String(on));
        toggle.setAttribute('aria-label',on?'Exit focus view':'Focus on this instrument');
        placeBank();
        window.scrollTo(0,on?0:savedScroll);
        requestAnimationFrame(()=>window.dispatchEvent(new Event('resize')));
      }
      toggle.addEventListener('click',()=>focusView(!root.classList.contains('focus-mode')));
      document.addEventListener('keydown',e=>{if(e.key==='Escape' && root.classList.contains('focus-mode')){focusView(false);toggle.focus({preventScroll:true});}});
    }
    book.classList.add('is-ready');fromHash(Boolean(location.hash));
    window.addEventListener('hashchange',()=>fromHash(true));
    window.AtlasViews={show};
  }

  if(document.fonts && (root.classList.contains('page-tonnetz') || root.classList.contains('page-chords'))){
    document.fonts.ready.then(()=>window.dispatchEvent(new Event('resize')));
  }
  const mapPicks=document.querySelectorAll('[data-map-pick]');
  for(const button of mapPicks) button.addEventListener('click',()=>{
    const lab=document.getElementById('landscape-lab');
    lab.dataset.phoneMap=button.dataset.mapPick;
    for(const b of mapPicks) b.setAttribute('aria-pressed',String(b===button));
  });
  for(const fold of document.querySelectorAll('details.fold')) fold.addEventListener('toggle',()=>{
    if(fold.open) requestAnimationFrame(()=>window.dispatchEvent(new Event('resize')));
  });
  // Bookmarks into a research disclosure open it and all enclosing disclosures.
  function revealHash(){
    const id=location.hash.slice(1);
    if (!id) return;
    let target=document.getElementById(id);
    while(target){if(target.tagName==='DETAILS')target.open=true;target=target.parentElement;}
  }
  revealHash();window.addEventListener('hashchange',revealHash);

  const plates=Array.from(document.querySelectorAll('[data-plate]'));
  for(const item of document.querySelectorAll('[data-preview]')){
    const preview=()=>{
      for(const plate of plates) plate.hidden=plate.dataset.plate!==item.dataset.preview;
      for(const a of document.querySelectorAll('[data-preview]')) a.toggleAttribute('data-selected',a===item);
    };
    item.addEventListener('pointerenter',e=>{if(e.pointerType!=='touch')preview();});
    item.addEventListener('focus',preview);
  }
  document.querySelector('[data-preview]')?.setAttribute('data-selected','');

  // Keep the fullscreen field's own Hide and recovery interactions authoritative.
  if(root.classList.contains('page-inside')) {
    const cap=document.getElementById('cap');
    const sync=()=>root.classList.toggle('scene-bare',cap.classList.contains('off')||document.body.classList.contains('hide'));
    new MutationObserver(sync).observe(cap,{attributes:true,attributeFilter:['class']});
    new MutationObserver(sync).observe(document.body,{attributes:true,attributeFilter:['class']});sync();
  }
  const drawer=document.querySelector('.page-tori #kz');
  if(drawer){
    const sync=()=>root.classList.toggle('immersed',!drawer.hidden);
    new MutationObserver(sync).observe(drawer,{attributes:true,attributeFilter:['hidden']});sync();
  }
  function canvasSurface(c){
    const r=c.getBoundingClientRect(),scale=Math.min(devicePixelRatio||1,2);
    const w=Math.max(1,r.width),h=Math.max(1,r.height);
    c.width=Math.round(w*scale);c.height=Math.round(h*scale);
    const ctx=c.getContext('2d');ctx.setTransform(scale,0,0,scale,0,0);
    return {ctx,w,h};
  }
  const half=document.getElementById('half-turn-map');
  if(half){
    const rho=[.5,Math.sqrt(3)/2];
    let z=[-.46,1.12], bounds;
    const partner=([x,y])=>{const den=(2*x-1)**2+4*y*y;return [((x-2)*(2*x-1)+2*y*y)/den,3*y/den];};
    function paint(){
      const {ctx:c,w,h}=canvasSurface(half);
      const sx=Math.min(w/3.7,h/1.90),ox=w/2-.5*sx,oy=h-34;
      const X=x=>ox+x*sx,Y=y=>oy-y*sx;
      bounds={sx,ox,oy};
      function line(a,b,color,weight=1){
        c.strokeStyle=color;c.lineWidth=weight;c.beginPath();c.moveTo(X(a[0]),Y(a[1]));c.lineTo(X(b[0]),Y(b[1]));c.stroke();
      }
      function geo(p,color,weight,partial){
        const q=partner(p),dx=q[0]-p[0];
        if(Math.abs(dx)<.0001){line(partial?p:[rho[0],0],partial?q:[rho[0],3],color,weight);return;}
        const mid=(q[0]**2+q[1]**2-p[0]**2-p[1]**2)/(2*dx);
        const rad=Math.hypot(p[0]-mid,p[1]);
        const aa=partial?Math.atan2(p[1],p[0]-mid):0,bb=partial?Math.atan2(q[1],q[0]-mid):Math.PI;
        c.beginPath();c.lineWidth=weight;c.strokeStyle=color;
        for(let i=0;i<=100;i++){const u=aa+(bb-aa)*i/100,x=X(mid+rad*Math.cos(u)),y=Y(rad*Math.sin(u));if(i)c.lineTo(x,y);else c.moveTo(x,y);}c.stroke();
      }
      c.save();c.beginPath();c.rect(0,0,w,oy);c.clip();
      for(let k=-5;k<=5;k++){const t=k*.25;geo([rho[0]+t,.20], '#1e474b',1,false);}
      geo(z,'#527b79',1.2,false);geo(z,'#f7b46d',2.4,true);c.restore();
      line([-3,0],[4,0],'#586c77');
      c.font='13px Atlas, system-ui, sans-serif';c.textAlign='center';
      for(const v of [-1,0,1,2]){line([v,.025],[v,-.025],'#849498');c.fillStyle='#b5c3c7';c.fillText(String(v),X(v),oy+20);}
      const q=partner(z);
      for(const [p,label,color] of [[z,'z','#ffbc70'],[q,'M(z)','#74dfd4'],[rho,'ρ','#f2f3ee']]){
        c.beginPath();c.fillStyle=color;c.arc(X(p[0]),Y(p[1]),label==='ρ'?4:6,0,2*Math.PI);c.fill();
        c.textAlign='left';c.font='600 16px Atlas, system-ui, sans-serif';c.fillText(label,X(p[0])+10,Y(p[1])-8);
      }
      document.getElementById('half-read').textContent='z = '+z[0].toFixed(2)+' + '+z[1].toFixed(2)+'i    ·    M(z) = '+q[0].toFixed(2)+' + '+q[1].toFixed(2)+'i';
    }
    function update(x,y){z=[Math.max(-.85,Math.min(1.85,x)),Math.max(.30,Math.min(1.64,y))];paint();}
    function pick(e){const r=half.getBoundingClientRect();update((e.clientX-r.left-bounds.ox)/bounds.sx,(bounds.oy-e.clientY+r.top)/bounds.sx);}
    half.addEventListener('pointerdown',e=>{half.setPointerCapture(e.pointerId);pick(e);});
    half.addEventListener('pointermove',e=>{if(half.hasPointerCapture(e.pointerId))pick(e);});
    half.addEventListener('keydown',e=>{const d={ArrowRight:[.05,0],ArrowLeft:[-.05,0],ArrowUp:[0,.05],ArrowDown:[0,-.05]}[e.key];if(d){e.preventDefault();update(z[0]+d[0],z[1]+d[1]);}});
    document.getElementById('half-reset').onclick=()=>update(-.46,1.12);
    new ResizeObserver(paint).observe(half);paint();
  }
  const curve=document.getElementById('curvature-plot');
  if(curve){
    function paint(){
      const {ctx:c,w,h}=canvasSurface(curve),gap=16,panel=(w-gap)/2;
      for(const [i,name,k,color] of [[0,'Original',-.69577,'#ffbc70'],[1,'Hutchinson–Knopoff',.04302,'#74dfd4']]){
        const x=i*(panel+gap),m=x+panel/2,pad=10,cy=h*.55,amp=h*.25;
        c.strokeStyle='#31404a';c.lineWidth=1;c.beginPath();c.moveTo(x+pad,cy);c.lineTo(x+panel-pad,cy);c.moveTo(m,h*.20);c.lineTo(m,h*.82);c.stroke();
        c.beginPath();for(let n=0;n<=100;n++){const u=(n-50)/50,px=m+u*(panel/2-pad),py=cy-Math.sign(k)*amp*u*u;if(n)c.lineTo(px,py);else c.moveTo(px,py);}c.strokeStyle=color;c.lineWidth=2.8;c.stroke();
        c.fillStyle=color;c.beginPath();c.arc(m,cy,4,0,2*Math.PI);c.fill();
        c.textAlign='center';c.font='500 '+(w<420?12:16)+'px Atlas,system-ui,sans-serif';c.fillText(name,m,h*.13);
        c.fillStyle='#eff7f5';c.font='600 '+(w<420?17:24)+'px Atlas,system-ui,sans-serif';c.fillText((k>0?'+':'−')+Math.abs(k).toFixed(5),m,h*.94);
      }
    }
    new ResizeObserver(paint).observe(curve);paint();
  }
})();
