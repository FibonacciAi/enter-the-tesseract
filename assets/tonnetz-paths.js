/* Draw two routes on the same triangular pitch lattice as the free-play view. */
function mountTonnetzPaths(tuning, names, sound, silence) {
  const section = document.getElementById('paths');
  const board = document.getElementById('path-board');
  const canvas = document.getElementById('paths-grid');
  const play = document.getElementById('paths-play');
  const step = document.getElementById('paths-step');
  const reading = document.getElementById('paths-read');
  const start = 2;
  const nodes = [[0,0], [1,0], [2,0], [3,0], [4,0], [0,1]].map(([a,b]) => {
    const pitch = (start + a*tuning.f + b*tuning.t) % tuning.n;
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = names[pitch];
    button.dataset.branch = b ? 'third' : 'fifths';
    button.setAttribute('aria-label','Play '+names[pitch]+(b?' on the short route':' on the long route'));
    board.append(button);
    return {a,b,pitch,button};
  });
  const sequence = [0,1,2,3,4,0,5];
  let position = -1;
  let timer = null;
  let running = false;

  function highlight(index) {
    for (const [i,node] of nodes.entries()) node.button.classList.toggle('sounding',i===index);
  }
  function stop() {
    clearTimeout(timer);
    timer=null;
    running=false;
    silence();
    play.textContent=position<0?'Play both paths':'Replay both paths';
  }
  function advance() {
    position=(position+1)%sequence.length;
    const index=sequence[position], node=nodes[index];
    highlight(index);
    sound(node.pitch);
    if(position===sequence.length-1) {
      reading.textContent='Both routes land on '+names[node.pitch]+'.';
      running=false;
      timer=null;
      play.textContent='Replay both paths';
      step.textContent='Step again';
    } else {
      const branch=position<5?'Four fifths':'One major third';
      reading.textContent=branch+' · '+names[node.pitch]+' · '+(position<5?(position+1)+' of 5':'1 of 2');
      step.textContent='Next note';
      if(running)timer=setTimeout(advance,position===4?1160:710);
    }
  }
  play.addEventListener('click',()=>{
    if(running){stop();reading.textContent='Stopped on '+names[nodes[sequence[position]].pitch]+'.';return;}
    stop();position=-1;running=true;play.textContent='Stop';advance();
  });
  step.addEventListener('click',()=>{stop();play.textContent='Replay both paths';advance();});
  nodes.forEach((node,index)=>node.button.addEventListener('click',()=>{
    stop();position=-1;play.textContent='Play both paths';step.textContent='Step through';
    highlight(index);sound(node.pitch);reading.textContent=names[node.pitch]+' · '+(index===0?'starting note':node.b?'short route':'long route');
  }));
  function leave() {
    if(running||position>=0||board.querySelector('.sounding')){
      stop();position=-1;highlight(-1);reading.textContent='Ready on D';play.textContent='Play both paths';step.textContent='Step through';
    }
  }
  new MutationObserver(()=>{if(section.inert)leave();}).observe(section,{attributes:true,attributeFilter:['inert']});
  document.addEventListener('visibilitychange',()=>{if(document.hidden)leave();});
  window.addEventListener('pagehide',leave);

  function draw() {
    const width=board.clientWidth, height=board.clientHeight;
    if(!width || !height)return;
    const dpr=Math.min(devicePixelRatio||1,2);
    canvas.width=Math.round(width*dpr); canvas.height=Math.round(height*dpr);
    const c=canvas.getContext('2d');c.setTransform(dpr,0,0,dpr,0,0);
    const spacing=Math.min((width-58)/4.5,height*.61);
    const x=(width-spacing*4)/2, y=(height+spacing*Math.sqrt(3)/2)/2;
    const xy=(a,b)=>[x+(a+b*.5)*spacing,y-b*spacing*Math.sqrt(3)/2];
    function edge(a,b,da,db) {
      c.moveTo(...xy(a,b));c.lineTo(...xy(a+da,b+db));
    }
    c.lineWidth=1;c.strokeStyle='#264b50';c.beginPath();
    const rows=Math.ceil(height/(spacing*.866))+1,cols=Math.ceil(width/spacing)+rows;
    for(let b=-rows;b<=rows;b++)for(let a=-cols;a<=cols;a++) {
      edge(a,b,1,0);edge(a,b,0,1);edge(a,b,-1,1);
    }
    c.stroke();
    c.lineWidth=5;c.lineCap='round';
    c.beginPath();c.strokeStyle='#efbc73';edge(0,0,4,0);c.stroke();
    c.beginPath();c.strokeStyle='#80d8c8';edge(0,0,0,1);c.stroke();
    for(const {a,b,button} of nodes){
      const [px,py]=xy(a,b);
      button.style.left=px+'px';button.style.top=py+'px';
    }
  }
  new ResizeObserver(draw).observe(board);
  draw();
  reading.textContent='Ready on D';
  play.disabled=false;
  step.disabled=false;
}
