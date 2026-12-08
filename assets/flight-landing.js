(() => {
  'use strict';
  function drawFlight(canvas) {
    const ctx=canvas.getContext('2d');
    if(!ctx)return ()=>{};
    const motion=matchMedia('(prefers-reduced-motion: reduce)');
    let yaw=-.38,pitch=.38,phase=.73,drag=null,auto=!motion.matches,raf=0,last=0,w=1,h=1;
    const verts=Array.from({length:16},(_,n)=>Array.from({length:4},(_,k)=>(n>>k&1)?1:-1));
    const edges=[];
    for(let n=0;n<16;n++)for(let a=0;a<4;a++)if(!(n&(1<<a)))edges.push([n,n|(1<<a),a]);
    function project([x,y,z,v]){
      const cw=Math.cos(phase),sw=Math.sin(phase),cx=Math.cos(yaw),sx=Math.sin(yaw),
        cp=Math.cos(pitch),sp=Math.sin(pitch),xw=x*cw-v*sw,vw=x*sw+v*cw;
      const four=3.85/(3.85-vw),xx=xw*four,yy=y*four,zz=z*four;
      const az=zz*cx-xx*sx,ax=xx*cx+zz*sx,ay=yy*cp-az*sp,depth=yy*sp+az*cp;
      const perspective=3.9/(4.75-depth);
      return [ax*perspective,-ay*perspective,depth,vw];
    }
    function line(a,b,color,width){
      ctx.beginPath();ctx.strokeStyle=color;ctx.lineWidth=width;ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.stroke();
    }
    function paint(){
      ctx.clearRect(0,0,w,h);
      const projected=verts.map(project);
      const xs=projected.map(p=>p[0]),ys=projected.map(p=>p[1]);
      const left=Math.min(...xs),right=Math.max(...xs),top=Math.min(...ys),bottom=Math.max(...ys);
      const wide=w>=720, viewportWidth=w*(wide ? .63 : .92);
      const scale=Math.min(viewportWidth/(right-left),h*.84/(bottom-top));
      const cx=w*(wide ? .666 : .5),cy=h*.49,mx=(left+right)/2,my=(top+bottom)/2;
      function screen([x,y,z,v]){return [cx+(x-mx)*scale,cy+(y-my)*scale,z,v];}
      const mid=verts.slice(0,8);
      for(let j=1;j<8;j++){
        const slice=mid.map(v=>screen(project([v[0],v[1],v[2],-1+j/4])));
        for(const [a,b,axis] of edges)if(a<8&&b<8)line(slice[a],slice[b],axis===1?'rgba(69,175,170,.37)':'rgba(66,135,146,.22)',.85);
      }
      const p=projected.map(screen);
      for(const [a,b,axis] of edges.slice().sort((a,b)=>p[a[0]][2]+p[a[1]][2]-p[b[0]][2]-p[b[1]][2])){
        const color=axis===3?'rgba(247,179,108,.85)':p[a][3]+p[b][3]>0?'#9fe9db':'#3f9298';
        line(p[a],p[b],color,axis===3?1.5:1.7);
      }
      for(const a of p.slice().sort((a,b)=>a[2]-b[2])){
        ctx.fillStyle=a[3]>0?'#ffbc72':'#abdcd4';ctx.beginPath();ctx.arc(a[0],a[1],Math.max(1.7,2.6+a[2]*.45),0,2*Math.PI);ctx.fill();
      }
    }
    function animate(t){
      if(auto && !drag && !document.hidden){phase+=(last?Math.min(t-last,50):0)*.000095;paint();}
      last=t;
      if(auto)raf=requestAnimationFrame(animate);
    }
    function resize(){
      const r=canvas.getBoundingClientRect(),d=Math.min(2,devicePixelRatio||1);w=r.width;h=r.height;
      if(!w||!h)return;
      canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);ctx.setTransform(d,0,0,d,0,0);paint();
    }
    const ro=new ResizeObserver(resize);ro.observe(canvas);
    const button=canvas.parentElement.querySelector('button');
    function change(on){
      auto=on;cancelAnimationFrame(raf);last=0;
      button.textContent=auto?'Pause rotation':'Rotate';button.setAttribute('aria-pressed',String(auto));
      if(auto)raf=requestAnimationFrame(animate);else paint();
    }
    button.onclick=()=>change(!auto);
    canvas.onpointerdown=e=>{drag=[e.clientX,e.clientY,yaw,pitch];canvas.setPointerCapture(e.pointerId);};
    canvas.onpointermove=e=>{if(!drag)return;yaw=drag[2]+(e.clientX-drag[0])*.009;pitch=drag[3]+(e.clientY-drag[1])*.009;paint();};
    canvas.onlostpointercapture=()=>{drag=null;};
    canvas.onkeydown=e=>{if(['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(e.key)){e.preventDefault();yaw+=(e.key==='ArrowRight'?1:e.key==='ArrowLeft'?-1:0)*.12;pitch+=(e.key==='ArrowDown'?1:e.key==='ArrowUp'?-1:0)*.12;paint();}};
    const pref=e=>change(!e.matches);motion.addEventListener('change',pref);
    resize();change(auto);
    return ()=>{cancelAnimationFrame(raf);ro.disconnect();motion.removeEventListener('change',pref);};
  }
  window.TesseractLanding=function Landing({React:r,onCamera:onSensor,onManual,isTouch,tiltAvailable,cameraAvailable,notice,presets,activePreset,onSelectPreset}){
    const e=r.createElement,canvas=r.useRef(null),film=r.useRef(null),player=r.useRef(null),[tilt,setTilt]=r.useState(false);
    const world=presets[activePreset], tesseract=world.name==='Tesseract';
    const clip=notice&&world.slug?'assets/flight-previews/'+world.slug:null;
    function watch() {
      if(!film.current||!player.current)return;
      film.current.showModal();
      player.current.play().catch(()=>{ /* The native play control remains available. */ });
    }
    function closeFilm() {
      player.current?.pause();
      film.current?.close();
    }
    r.useEffect(()=>{if(canvas.current)return drawFlight(canvas.current);},[tesseract]);
    return e('section',{className:'flight-landing',id:'main','aria-label':'Flight entrance','data-preview':tesseract?'lattice':'shader','data-world':world.slug||'tesseract','data-recording':clip?'available':undefined,style:clip?{'--flight-poster':'url('+clip+'.webp)'}:undefined},
      e('nav',{className:'flight-worlds','aria-label':'Flight worlds'},
        presets.map((preset,index)=>(index===0 || preset.slug) && e('button',{
          key:preset.name,type:'button','aria-pressed':index===activePreset,onClick:()=>onSelectPreset(index)
        },preset.name))),
      e('section',{className:'flight-stage'},
        e('div',{className:'flight-copy'},e('h1',null,tesseract?'Enter the Tesseract':world.name),
          e('p',null,tesseract?'Fly through a lattice of worldlines. Recover the memory fragments drifting inside.':world.blurb),
          notice
            ? e(r.Fragment,null,
                clip&&e('div',{className:'flight-actions'},e('button',{type:'button',className:'scene-primary',onClick:watch},'Watch flight preview',e('span',{'aria-hidden':true},'▶'))),
                e('p',{className:'flight-notice',role:'status'},notice.includes('WebGL is not available')
                  ? (clip?'Head-tracked flight needs WebGL. You can watch this recorded flight here.':'Drag the lattice to rotate it. Head-tracked flight needs WebGL.')
                  : notice))
            : e('div',{className:'flight-actions'},
                e('button',{type:'button',className:'scene-primary',onClick:onSensor,disabled:!cameraAvailable},e('i',{className:'sensor-glyph','aria-hidden':true}),'Enter with Sensor'),
                e('button',{type:'button',className:'flight-manual',onClick:()=>onManual(tilt)},'Fly manually',e('span',{'aria-hidden':true},'↗')))),
        tesseract&&e('figure',{className:'flight-figure'},e('canvas',{ref:canvas,id:'flight-object',tabIndex:0,'aria-label':'Rotating four-dimensional lattice. Drag or use arrow keys to turn it.'}),
          e('figcaption',null,e('span',null,'Drag to rotate'),e('button',{type:'button'},'Pause rotation')))),
      clip&&e('dialog',{ref:film,className:'flight-film','aria-labelledby':'flight-film-title',onClose:()=>player.current?.pause(),onCancel:()=>player.current?.pause()},
        e('div',{className:'film-bar'},e('h2',{id:'flight-film-title'},world.name),
          e('button',{type:'button',onClick:closeFilm},'Back to entrance')),
        e('video',{ref:player,key:clip,controls:true,muted:true,playsInline:true,preload:'none',poster:clip+'.webp','aria-label':world.name+' recorded flight'},
          e('source',{src:clip+'.webm',type:'video/webm'}),e('source',{src:clip+'.mp4',type:'video/mp4'}))),
      e('footer',{className:'flight-footer'},e('a',{className:'flight-source',id:'collection-guide',href:world.explorer||'research/index.html'},world.explorer?'Original explorer ↗':'Explore the collection ↗'),e('details',{className:'flight-help'},e('summary',null,'Flight controls'),
        e('div',null,e('p',null,isTouch?'Drag to steer. Hold Boost to speed up.':'Point to steer or use the arrow keys. Shift boosts. Press 7 for Critical Line or 8 for Space of Tori.'),
          isTouch&&tiltAvailable&&e('label',null,e('input',{type:'checkbox',checked:tilt,onChange:ev=>setTilt(ev.target.checked)}),' Enable tilt in manual flight'),
          e('small',null,cameraAvailable?'Move your head to steer. Video stays on this device.':'Sensor requires a supported browser and HTTPS.')))));
  };
})();
