(() => {
  'use strict';

  // The flight engine owns the pose, permissions, sound and pause state. This is its instrument panel.
  window.TesseractFlightDeck = function FlightDeck(props) {
    const {React:r, hud, dimensionName, chip, worldReadout, presets, activePreset,
      onSelectPreset, onPrevDimension, onNextDimension, onRecenter, onExit, onPause,
      onPanel, onSensor, sensorAvailable, sensorActive, panelOpen, isTouch,
      boostHandlers, riftHandlers, flightProfile, fragmentsActivated} = props;
    const e=r.createElement, tools=r.useRef(null), showButton=r.useRef(null), hadDrawer=r.useRef(false);
    const [hidden,setHidden]=r.useState(false);
    const [instruments,setInstruments]=r.useState(false);
    function fold() { if(tools.current)tools.current.open=false; }
    function hide() { fold();setHidden(true); }
    function tool(label,action) {
      return e('button',{type:'button',onClick:()=>{fold();action();}},label);
    }
    r.useEffect(()=>{
      function key(ev) {
        if(panelOpen || ev.ctrlKey || ev.metaKey || ev.altKey || ev.repeat ||
          ev.target.closest?.('input,textarea,select,[contenteditable=true]'))return;
        if(ev.key.toLowerCase()==='h') {fold();setHidden(was=>!was);}
        if(ev.key==='Escape' && tools.current?.open) {
          ev.preventDefault();ev.stopImmediatePropagation();fold();tools.current.firstElementChild.focus();
        }
      }
      function outside(ev) {
        if(tools.current && !tools.current.contains(ev.target))fold();
      }
      window.addEventListener('keydown',key,true);
      document.addEventListener('pointerdown',outside,true);
      return ()=>{window.removeEventListener('keydown',key,true);document.removeEventListener('pointerdown',outside,true);};
    },[panelOpen]);
    r.useEffect(()=>{if(hidden)showButton.current?.focus({preventScroll:true});},[hidden]);
    r.useEffect(()=>{
      const drawer=panelOpen && document.querySelector('.deck-panel:not([inert])');
      if(drawer) {
        hadDrawer.current=true;
        drawer.querySelector('button[aria-label^="Close"]')?.focus({preventScroll:true});
      } else if(!panelOpen && hadDrawer.current) {
        tools.current?.firstElementChild?.focus({preventScroll:true});
        hadDrawer.current=false;
      }
    },[panelOpen]);
    if(panelOpen)return null;
    if(hidden)return e('button',{className:'deck-show',ref:showButton,type:'button',onClick:()=>setHidden(false)},'Show controls');
    const active=presets[activePreset];
    const tone=active.slug==='critical-line'?'gold':active.slug==='space-of-tori'?'teal':'ice';
    const instrument=worldReadout || (dimensionName==='Tesseract' ? {label:'Fragments recovered',value:String(fragmentsActivated)}
      : {label:'Flight profile',value:flightProfile});
    const sensorText=chip.label==='SPATIAL'?'Sensor':chip.label==='SENSOR'?'Sensor':'Manual';
    const detail={LOCKED:'Locked',ACQUIRING:'Finding face',CALIBRATING:'Calibrating','SIGNAL LOST':'Signal lost','SENSOR FAILED':'Sensor failed'};
    const controlText=detail[chip.detail]||'';
    return e('div',{className:'flight-deck','data-tone':tone},
      e('div',{className:'deck-top'},
        e('div',{className:'deck-nav'},
          e('button',{type:'button',className:'deck-back','aria-label':'Return to entrance',title:'Return to entrance',onClick:onExit},'←'),
          e('div',{className:'deck-picker'},e('select',{'aria-label':'Flight world',value:activePreset,onChange:ev=>onSelectPreset(Number(ev.target.value))},
            presets.map((p,i)=>e('option',{key:p.name,value:i},p.name)))),
          e('div',{className:'deck-step'},
            e('button',{type:'button','aria-label':'Previous dimension',title:'Previous world',onClick:onPrevDimension},'‹'),
            e('button',{type:'button','aria-label':'Next dimension',title:'Next world',onClick:onNextDimension},'›'))),
        e('span',{className:'deck-source','data-state':chip.tone,title:[chip.label,chip.detail].join(' · ')},
          e('i',{'aria-hidden':true}),sensorText,controlText&&e('span',null,controlText))),
      dimensionName==='Tesseract' && hud.marker && e('span',{className:'deck-marker','data-visible':hud.marker.onScreen,style:{left:hud.marker.x,top:hud.marker.y}},
        !hud.marker.onScreen&&e('i',{'aria-hidden':true,style:{transform:'rotate('+hud.marker.angle+'rad)'}},'→'),Math.round(hud.marker.distance)+' m'),
      hud.riftState!=='READY'&&e('span',{className:'deck-rift'},hud.riftState==='CHARGING'?'Rift '+Math.round(hud.riftCharge*100)+'%':hud.riftState==='COOLDOWN'?'Rift recharging':'Rift jump'),
      e('div',{className:'deck-bottom'},
        e('div',{className:'deck-telemetry'},e('small',null,instrument.label),e('output',null,instrument.value)),
        isTouch&&e('div',{className:'deck-touch'},
          e('button',{type:'button',...boostHandlers},'Boost'),
          riftHandlers&&e('button',{type:'button',...riftHandlers},'Rift')),
        e('div',{className:'deck-actions'},
          e('button',{type:'button',className:'deck-pause','aria-label':'Pause flight',title:'Pause flight',onClick:onPause},e('span',{'aria-hidden':true})),
          e('details',{ref:tools,className:'deck-tools'},e('summary',null,'Flight tools'),
            e('div',{className:'deck-menu'},
              e('button',{type:'button',onClick:()=>setInstruments(v=>!v),'aria-expanded':instruments},instruments?'Hide instruments':'Flight instruments'),
              instruments&&e('dl',null,
                e('dt',null,'Speed'),e('dd',null,hud.speed.toFixed(1)),
                e('dt',null,'Heading'),e('dd',null,((hud.yaw*180/Math.PI%360+360)%360).toFixed(0)+'°'),
                e('dt',null,'Altitude'),e('dd',null,hud.altitude.toFixed(1)),
                e('dt',null,'Profile'),e('dd',null,flightProfile)),
              sensorAvailable&&tool(sensorActive?'Turn off Sensor':'Enable Sensor',onSensor),
              onRecenter&&tool('Recenter',onRecenter),
              active.slug&&tool('Return to start',()=>onSelectPreset(activePreset)),
              tool('Flight settings',()=>onPanel('controls')),tool('Shader editor',()=>onPanel('shader')),
              tool('Recovered lore',()=>onPanel('lore')),
              props.showVoice&&tool(props.voiceStatus==='connected'?'Disconnect voice':'Connect voice',props.onToggleVoice),
              tool('Hide controls',hide))))));
  };
})();
