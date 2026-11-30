/* A four-semitone transposition rotates three voices while their ordered gaps stay fixed. */
"use strict";
function mountChordShapes({fit, kindOf, play, stopChord, audioContext}) {
  const byId = id => document.getElementById(id);
  const orbit = byId("voice-orbit");
  const triangle = byId("gap-grid");
  const panes = orbit.closest(".shape-panes");
  const pitchNames = ["C", "D♭", "D", "E♭", "E", "F", "F♯", "G", "G♯", "A", "B♭", "B"];
  const colors = ["#ffbe78", "#81ded1", "#bcabff"];
  const voiceLabels = panes.querySelectorAll(".voice-reading b");
  const transport = byId("orbit-play");
  const solo = byId("orbit-solo");
  const choice = byId("gap-choice");
  const status = byId("orbit-status");
  const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const tau = 2 * Math.PI;
  const middleC = 440 * 2 ** (-9 / 12);
  const third = 4;
  const turns = 3;
  const hold = .28, slide = 1.32, beat = 2.04;
  let landing = 0;
  let position = 0;
  let run = null;

  function note(semitones) {
    return pitchNames[semitones % 12] + (4 + Math.floor(semitones / 12));
  }
  function point(x, y, r, pitch) {
    const angle = pitch * tau / 12 - Math.PI / 2;
    return [x + r * Math.cos(angle), y + r * Math.sin(angle)];
  }
  function marker(ctx, x, y, r, voice) {
    ctx.beginPath();
    if (voice === 0) {
      ctx.arc(x, y, r, 0, tau);
    } else if (voice === 1) {
      ctx.moveTo(x, y - r); ctx.lineTo(x + r, y); ctx.lineTo(x, y + r); ctx.lineTo(x - r, y); ctx.closePath();
    } else {
      ctx.moveTo(x, y - r); ctx.lineTo(x + .96 * r, y + .72 * r); ctx.lineTo(x - .96 * r, y + .72 * r); ctx.closePath();
    }
  }
  function drawOrbit() {
    if (!orbit.offsetWidth) return;
    const {x:ctx, w, h} = fit(orbit);
    ctx.clearRect(0, 0, w, h);
    const cx = w / 2, cy = h / 2, r = Math.min(w, h) / 2 - 26;
    if (r < 14) return;
    const display = reduceMotion.matches ? landing : position;
    const corners = colors.map((_, i) => point(cx, cy, r, third * (i + display)));
    ctx.textAlign = "center"; ctx.textBaseline = "middle";
    ctx.strokeStyle = "#496166"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, tau); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx, cy, r * .76, 0, tau); ctx.strokeStyle = "#7691922d"; ctx.stroke();
    const stops = [0, 4, 8].map(n => point(cx, cy, r, n));
    ctx.beginPath(); stops.forEach(([x,y], i) => i ? ctx.lineTo(x,y) : ctx.moveTo(x,y)); ctx.closePath();
    ctx.setLineDash([3, 5]); ctx.strokeStyle = "#a2b7b565"; ctx.stroke(); ctx.setLineDash([]);
    for (let n = 0; n < 12; n++) {
      const anchor = n % 4 === 0;
      const [x,y] = point(cx, cy, r, n), [tx,ty] = point(cx, cy, r + 16, n);
      ctx.beginPath(); ctx.arc(x, y, anchor ? 4 : 2.5, 0, tau); ctx.fillStyle = "#91a8a9"; ctx.fill();
      ctx.font = (anchor ? "600 " : "400 ") + (r < 80 ? 10 : 12) + "px Atlas, system-ui, sans-serif";
      ctx.fillStyle = anchor ? "#f1f4ef" : "#abbaBD"; ctx.fillText(pitchNames[n], tx, ty);
    }
    ctx.beginPath(); corners.forEach(([x,y], i) => i ? ctx.lineTo(x,y) : ctx.moveTo(x,y)); ctx.closePath();
    const gradient = ctx.createLinearGradient(cx-r, cy-r, cx+r, cy+r);
    gradient.addColorStop(0, "#76d5ca17"); gradient.addColorStop(1, "#bbabff0c");
    ctx.fillStyle = gradient; ctx.fill(); ctx.strokeStyle = "#b7c8c68a"; ctx.lineWidth = 1.5; ctx.stroke();
    // Show the direction the first voice takes on its next turn.
    if (display < turns) {
      const a = display * tau / 3 - Math.PI / 2, b = a + .43;
      const guideR = r - 7;
      ctx.beginPath(); ctx.arc(cx, cy, guideR, a + .09, b); ctx.lineWidth = 2; ctx.strokeStyle = colors[0]; ctx.stroke();
      const x = cx + guideR*Math.cos(b), y = cy + guideR*Math.sin(b);
      const tx = -Math.sin(b), ty = Math.cos(b);
      ctx.beginPath(); ctx.moveTo(x-5*tx-3*ty, y-5*ty+3*tx); ctx.lineTo(x,y);
      ctx.lineTo(x-5*tx+3*ty, y-5*ty-3*tx); ctx.stroke();
    }
    corners.forEach(([x,y], i) => {
      ctx.save(); ctx.globalAlpha = solo.checked && i > 0 ? .44 : 1;
      marker(ctx, x, y, i === 0 ? 8.5 : 9.5, i);
      ctx.fillStyle = colors[i]; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = "#152028"; ctx.stroke();
      if (i === 0) {
        ctx.beginPath(); ctx.arc(x, y, 13, 0, tau); ctx.lineWidth = 1; ctx.strokeStyle = colors[0]; ctx.stroke();
      }
      ctx.restore();
    });
    const moving = display > landing + .001 && landing < turns;
    const label = moving ? note(landing * third) + " → " + note((landing+1) * third) : note(landing * third);
    ctx.font = "500 " + (r < 90 ? 10 : 12) + "px Atlas, system-ui, sans-serif";
    ctx.fillStyle = "#c3cfce"; ctx.fillText("First voice", cx, cy - (r < 90 ? 9 : 13));
    ctx.font = "500 " + Math.min(moving ? 24 : 38, r * (moving ? .24 : .39)) + "px Atlas, system-ui, sans-serif";
    ctx.fillStyle = colors[0]; ctx.fillText(label, cx, cy + (r < 90 ? 8 : 12));
    ctx.font = "500 " + (r < 90 ? 9 : 11) + "px Atlas, system-ui, sans-serif";
    ctx.fillStyle = "#b0c5c2"; ctx.fillText("Gaps 4 · 4 · 4", cx, cy + (r < 90 ? 26 : 35));
  }

  const variants = {augmented:"Augmented", major:"Major", minor:"Minor", diminished:"Diminished", doubled:"Doubled note", unison:"Unison", other:"Other triad"};
  const points = [];
  for (let a = 0; a <= 12; a++) {
    for (let b = 0; b <= 12 - a; b++) {
      const c = 12 - a - b;
      points.push({a, b, c, kind:kindOf(a,b,c), key:[a,b,c].join(",")});
    }
  }
  const centre = points.find(q => q.kind === "augmented");
  let selected = centre;
  for (const [kind, label] of Object.entries(variants)) {
    const group = document.createElement("optgroup");
    group.label = label;
    for (const q of points.filter(p => p.kind === kind)) {
      group.append(new Option(label + " · " + [q.a,q.b,q.c].join(" · "), q.key));
    }
    choice.append(group);
  }
  function mapPitches(q) { return [0, q.a % 12, (q.a + q.b) % 12]; }
  function drawTriangle() {
    if (!triangle.offsetWidth) return;
    const {x:ctx, w, h} = fit(triangle);
    ctx.clearRect(0, 0, w, h);
    const side = Math.min(w - 25, (h - 32) * 2 / Math.sqrt(3));
    if (side <= 0) return;
    const height = side * Math.sqrt(3) / 2, top = (h - height) / 2 + 4;
    function at(a,b,c) { return [w/2 + (c-b)*side/24, top + (12-a)*height/12]; }
    const [cx,cy] = at(4,4,4);
    function polygon(vertices, fill) {
      ctx.beginPath(); vertices.forEach(([x,y], i) => i ? ctx.lineTo(x,y) : ctx.moveTo(x,y)); ctx.closePath();
      ctx.fillStyle = fill; ctx.fill();
    }
    polygon([at(12,0,0),at(0,12,0),at(0,0,12)], "#151f2a");
    polygon([[cx,cy],at(12,0,0),at(6,6,0)], "#2b2b3d");
    for (let n = 0; n < 12; n++) {
      const ends = [[n,0,12-n],[n,12-n,0]];
      ctx.beginPath();
      for (let i = 0; i < 3; i++) {
        ctx.moveTo(...at(...ends[0])); ctx.lineTo(...at(...ends[1]));
        for (const coordinates of ends) coordinates.push(coordinates.shift());
      }
      ctx.strokeStyle = n === 0 ? "#81908f" : "#45585e68";
      ctx.lineWidth = n === 0 ? 1.15 : .8; ctx.stroke();
    }
    ctx.beginPath(); ctx.arc(cx, cy, side/12, 0, tau);
    ctx.strokeStyle = "#dfb69e80"; ctx.setLineDash([2,4]); ctx.stroke(); ctx.setLineDash([]);
    for (const q of points) {
      [q.x, q.y] = at(q.a,q.b,q.c);
      const major = q.kind === "major", minor = q.kind === "minor";
      const radius = q === centre ? 6 : major || minor ? 4.2 : q.kind === "diminished" ? 3.1 : 2.1;
      marker(ctx, q.x, q.y, radius, major ? 1 : minor ? 2 : 0);
      ctx.fillStyle = q === centre ? colors[0] : major ? "#f4aba6" : minor ? "#caafff" : q.kind === "diminished" ? "#7bcfc2" : "#859399";
      ctx.fill();
    }
    ctx.beginPath(); ctx.arc(selected.x, selected.y, Math.max(7, Math.min(12, side/23)), 0, tau);
    ctx.lineWidth = 1.7; ctx.strokeStyle = "#fff1cf"; ctx.stroke();
    ctx.font = "500 11px Atlas, system-ui, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "bottom";
    ctx.fillStyle = "#bfd0d0"; ctx.fillText("Unison", w/2, top - 3);
  }
  function choose(q) {
    selected = q; choice.value = q.key;
    const names = q.kind === "augmented" ? pitchNames : ["C","D♭","D","E♭","E","F","F♯","G","A♭","A","B♭","B"];
    byId("picked").textContent = mapPitches(q).map(n=>names[n]).join(" · ") + "    /    Gaps " + [q.a,q.b,q.c].join(" · ");
    drawTriangle();
  }

  function phase(from, elapsed) {
    const whole = Math.floor(elapsed / beat);
    const ramp = Math.max(0, Math.min(1, (elapsed - whole*beat - hold) / slide));
    return Math.min(turns, from + whole + ramp);
  }
  function readTransport() {
    voiceLabels.forEach((label,i)=>{label.textContent = note((i + landing) * third);});
    byId("orbit-count").textContent = "Turn " + landing + " / " + turns;
    const announcement = "Turn " + landing + " of 3. " + Array.from(voiceLabels, label=>label.textContent).join(", ") + ".";
    if (byId("orbit-landing").textContent !== announcement) byId("orbit-landing").textContent = announcement;
    transport.querySelector("span").textContent = run ? "Stop" : landing === turns ? "Replay loop" : landing ? "Play from here" : "Play loop";
    transport.toggleAttribute("data-playing", Boolean(run));
    byId("orbit-reset").disabled = !run && landing === 0;
    byId("orbit-step").disabled = landing === turns;
  }
  function clearSound(current) {
    const sound = current?.sound;
    if (!sound) return;
    current.sound = null;
    const now = sound.ctx.currentTime;
    sound.master.gain.cancelScheduledValues(now);
    sound.master.gain.setTargetAtTime(0, now, .008);
    for (const osc of sound.oscs) osc.stop(now + .04);
  }
  function stop() {
    if (!run) return;
    const current = run;
    run = null; cancelAnimationFrame(current.frame); clearSound(current);
    position = landing; readTransport(); drawOrbit();
  }
  function renderFrame(current, now) {
    if (run !== current) return;
    const elapsed = Math.max(0, (now - current.started) / 1000);
    position = phase(current.from, elapsed);
    const next = Math.floor(position);
    if (landing !== next) { landing = next; readTransport(); }
    drawOrbit();
    if (elapsed >= (turns - current.from) * beat) {
      stop();
    } else {
      current.frame = requestAnimationFrame(time=>renderFrame(current, time));
    }
  }
  function voiceLevel(i) { return solo.checked && i > 0 ? 0 : [.095,.067,.075][i]; }
  async function soundRun(current) {
    try {
      const ctx = audioContext();
      await ctx.resume();
      if (run !== current) return;
      const elapsed = (performance.now() - current.started) / 1000;
      const start = ctx.currentTime + .014;
      const origin = start - elapsed;
      const finish = origin + (turns - current.from)*beat;
      if (finish < start + .09) return;
      const master = ctx.createGain(), oscs = [], gains = [];
      current.sound = {ctx,master,oscs,gains};
      master.gain.setValueAtTime(0,start); master.gain.linearRampToValueAtTime(1,start+.025);
      master.gain.setValueAtTime(1,finish-.055); master.gain.linearRampToValueAtTime(0,finish);
      master.connect(ctx.destination);
      let remaining = 3;
      for (let i=0; i<3; i++) {
        const osc = ctx.createOscillator(), gain = ctx.createGain();
        oscs.push(osc); gains.push(gain);
        osc.type = ["triangle","sine","sine"][i];
        const freq = t => middleC * 2 ** ((i + t) * third / 12);
        osc.frequency.setValueAtTime(freq(phase(current.from,elapsed)), start);
        for (let lap=current.from; lap<turns; lap++) {
          const glide = origin + (lap-current.from)*beat + hold;
          if (glide >= start) osc.frequency.setValueAtTime(freq(lap),glide);
          if (glide + slide > start) osc.frequency.exponentialRampToValueAtTime(freq(lap+1),glide+slide);
        }
        gain.gain.value = voiceLevel(i);
        osc.connect(gain).connect(master); osc.start(start); osc.stop(finish+.018);
        osc.onended = ()=>{osc.disconnect();gain.disconnect();if(--remaining===0)master.disconnect();};
      }
    } catch {
      if (run === current) {
        clearSound(current);
        status.textContent = "Sound is unavailable. You can still watch or step through the loop.";
      }
    }
  }
  transport.onclick = ()=>{
    if (run) { stop(); return; }
    stopChord(); choose(centre); status.textContent = "";
    if (landing === turns) landing = 0;
    position = landing;
    const current = {from:landing, started:performance.now(), frame:0, sound:null};
    run = current; readTransport(); drawOrbit();
    soundRun(current); current.frame = requestAnimationFrame(time=>renderFrame(current,time));
  };
  byId("orbit-step").onclick = ()=>{
    stop(); stopChord(); choose(centre); status.textContent = "";
    landing = Math.min(turns,landing+1); position = landing; readTransport(); drawOrbit();
  };
  byId("orbit-reset").onclick = ()=>{
    stop(); stopChord(); choose(centre); status.textContent = "";
    landing = position = 0; readTransport(); drawOrbit();
  };
  solo.onchange = ()=>{
    const sound = run?.sound;
    if (sound) sound.gains.forEach((gain,i)=>gain.gain.setTargetAtTime(voiceLevel(i),sound.ctx.currentTime,.012));
    drawOrbit();
  };

  function pick(q, audition) {
    if (!q) return;
    stop(); stopChord(); choose(q);
    if (audition) play(mapPitches(q), 1);
  }
  choice.onchange = ()=>pick(points.find(q=>q.key === choice.value), false);
  byId("gap-play").onclick = ()=>pick(selected, true);
  triangle.addEventListener("click", event=>{
    const rect = triangle.getBoundingClientRect();
    const x = event.clientX - rect.left, y = event.clientY - rect.top;
    let nearest, distance = 18;
    for (const q of points) {
      const d = Math.hypot(x - q.x, y - q.y);
      if (d < distance) { nearest = q; distance = d; }
    }
    pick(nearest, true);
  });
  triangle.addEventListener("keydown", event=>{
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault(); pick(selected, true); return;
    }
    const {a,b,c} = selected;
    const adjacent = {ArrowRight:[a,b-1], ArrowLeft:[a,b+1],
      ArrowUp:[a+1,b-(b>=c ? 1:0)], ArrowDown:[a-1,b+(b<=c ? 1:0)]}[event.key];
    if (adjacent) {
      event.preventDefault(); pick(points.find(q=>q.a===adjacent[0] && q.b===adjacent[1]),false);
    }
  });
  const switches = Array.from(panes.parentElement.querySelectorAll(".diagram-switch button"));
  const compact = matchMedia("(max-width: 730px)");
  function showDiagram(id) {
    if (id !== panes.dataset.diagram && compact.matches) { stop(); stopChord(); }
    panes.dataset.diagram = id;
    switches.forEach(b=>b.setAttribute("aria-pressed",String(b.getAttribute("aria-controls") === id)));
    draw();
  }
  switches.forEach(b=>{b.onclick = ()=>showDiagram(b.getAttribute("aria-controls"));});
  function matchHash() {
    if (["#chord-map","#picked"].includes(location.hash)) showDiagram("chord-map");
    if (location.hash === "#voice-loop") showDiagram("voice-loop");
  }
  function draw() {
    drawOrbit(); drawTriangle();
  }
  window.addEventListener("hashchange",matchHash);
  compact.addEventListener("change",()=>{if(compact.matches && panes.dataset.diagram === "chord-map")stop();draw();});
  choose(centre); readTransport(); matchHash();
  return {draw, stop};
}
