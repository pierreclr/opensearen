"use strict";
// Schéma animé de la flotte : des flotteurs dérivent, envoient leurs données près des côtes, puis sont repêchés et relancés.
// C'est une illustration du principe : les courants, les vitesses et les durées sont inventés.
(() => {
  const canvas = document.getElementById("fleet"); if (!canvas) return;
  const EN = document.documentElement.lang === "en";
  const g = canvas.getContext("2d"), W = 880, H = 440, NET = 105, LIFE = 100, COUNT = 36;      // bande couverte par le réseau ; durée des piles en secondes d'animation
  g.scale(canvas.width / W, canvas.height / H);
  const coast = y => 150 + 30 * Math.sin(y / 70) + 16 * Math.sin(y / 23 + 1);                // la terre est à gauche
  const ports = [80, 225, 365].map(y => ({ x: coast(y), y }));
  const eddy = { x: 540, y: 220 };
  function current(x, y) {                                                                   // un grand tourbillon au large
    const dx = x - eddy.x, dy = y - eddy.y, r = Math.hypot(dx, dy) || 1, s = Math.min(1, r / 150) * Math.exp(-r / 400) * 30;
    return [dy / r * s, -dx / r * s];
  }
  const stats = { received: 0, recovered: 0, lost: 0 }, floats = [], boats = [];
  function launch(f, port) { Object.assign(f, { x: port.x + 26, y: port.y + (Math.random() - 0.5) * 30, battery: 1, state: "mission", pending: 0, trail: [], flash: 0, clock: Math.random() * 2, gone: 0, pull: 20.5 + Math.random() * 7 }); return f; }
  for (let i = 0; i < COUNT; i++) { const f = launch({}, ports[i % 3]); f.battery = 0.35 + 0.65 * Math.random(); f.x += Math.random() * 520; f.y = 30 + Math.random() * (H - 60); floats.push(f); }
  const near = f => ports.reduce((a, b) => Math.hypot(a.x - f.x, a.y - f.y) < Math.hypot(b.x - f.x, b.y - f.y) ? a : b);

  function step(dt) {
    for (const f of floats) {
      if (f.state === "lost") { f.gone += dt; if (f.gone > 7) launch(f, ports[Math.floor(Math.random() * 3)]); continue; }
      if (f.state === "wait" || f.state === "towed") continue;
      let [u, v] = current(f.x, f.y);
      if (f.state === "return") u -= f.pull;                                                     // il choisit la profondeur où le courant porte vers la terre
      f.x = Math.min(W - 14, Math.max(coast(f.y) + 14, f.x + (u + (Math.random() - 0.5) * 16) * dt));
      f.y = Math.min(H - 14, Math.max(14, f.y + (v + (Math.random() - 0.5) * 16) * dt));
      f.battery -= dt / LIFE; f.clock += dt; f.flash = Math.max(0, f.flash - dt);
      if (f.clock > 2) { f.clock = 0; f.pending++; f.trail.push([f.x, f.y]); if (f.trail.length > 22) f.trail.shift(); }   // une plongée, un profil
      const covered = f.x - coast(f.y) < NET;
      if (covered && f.pending) { stats.received += f.pending; f.pending = 0; f.flash = 0.8; }
      if (f.state === "mission" && f.battery < 0.5) f.state = "return";
      if (f.state === "return" && covered) { f.state = "wait"; const p = near(f); boats.push({ x: p.x, y: p.y, port: p, float: f, back: false }); }
      else if (f.battery <= 0) { f.state = "lost"; stats.lost++; }
    }
    for (const b of boats) {
      const t = b.back ? b.port : b.float, d = Math.hypot(t.x - b.x, t.y - b.y), s = 70 * dt;
      if (d > s) { b.x += (t.x - b.x) / d * s; b.y += (t.y - b.y) / d * s; if (b.back) { b.float.x = b.x; b.float.y = b.y; } }
      else if (!b.back) { b.back = true; b.float.state = "towed"; stats.received += b.float.pending; b.float.pending = 0; }
      else { b.done = true; stats.recovered++; launch(b.float, b.port); }
    }
    for (let i = boats.length - 1; i >= 0; i--) if (boats[i].done) boats.splice(i, 1);
  }

  const COLORS = { mission: "#ffffff", return: "#ffb347", wait: "#ff5a4d", towed: "#ff5a4d", lost: "#6f7f8f" };
  function draw() {
    const sea = g.createLinearGradient(0, 0, W, 0); sea.addColorStop(0, "#2f86c6"); sea.addColorStop(1, "#0c3558"); g.fillStyle = sea; g.fillRect(0, 0, W, H);
    g.fillStyle = "rgba(255,255,255,.13)"; g.beginPath(); g.moveTo(0, 0); for (let y = 0; y <= H; y += 8) g.lineTo(coast(y) + NET, y); g.lineTo(0, H); g.fill();   // zone couverte par le réseau
    g.strokeStyle = "rgba(255,255,255,.16)"; g.lineWidth = 1;                                 // flèches de courant
    for (let x = 300; x < W; x += 56) for (let y = 30; y < H; y += 52) { const [u, v] = current(x, y), n = Math.hypot(u, v); if (n < 3) continue; g.beginPath(); g.moveTo(x, y); g.lineTo(x + u / n * 16, y + v / n * 16); g.stroke(); g.beginPath(); g.arc(x + u / n * 16, y + v / n * 16, 1.6, 0, 7); g.stroke(); }
    g.fillStyle = "#d9c7a0"; g.beginPath(); g.moveTo(0, 0); for (let y = 0; y <= H; y += 8) g.lineTo(coast(y), y); g.lineTo(0, H); g.fill();
    g.font = "600 12px -apple-system, system-ui, sans-serif"; g.textAlign = "left";
    for (const p of ports) { g.fillStyle = "#5a4a2a"; g.fillRect(p.x - 12, p.y - 6, 12, 12); g.fillText("port", p.x - 46, p.y + 4); }
    g.fillStyle = "rgba(255,255,255,.75)"; g.fillText(EN ? "mobile network" : "réseau mobile", coast(408) + 8, 428); g.fillText(EN ? "offshore: the float records and waits" : "au large : le flotteur enregistre et attend", 470, 428);
    for (const f of floats) {
      if (f.state !== "lost" && f.trail.length > 1) { g.strokeStyle = "rgba(255,255,255,.22)"; g.beginPath(); f.trail.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke(); }
      if (f.flash > 0) { g.strokeStyle = `rgba(140,255,170,${f.flash})`; g.lineWidth = 2; g.beginPath(); g.arc(f.x, f.y, 6 + (0.8 - f.flash) * 22, 0, 7); g.stroke(); g.lineWidth = 1; }
      g.fillStyle = COLORS[f.state]; g.beginPath(); g.arc(f.x, f.y, f.state === "lost" ? 3 : 4.5, 0, 7); g.fill();
    }
    for (const b of boats) { g.fillStyle = "#ffe36e"; g.beginPath(); g.moveTo(b.x + 9, b.y); g.lineTo(b.x - 6, b.y - 5); g.lineTo(b.x - 6, b.y + 5); g.fill(); }
    const count = s => floats.filter(f => f.state === s).length, covered = floats.filter(f => f.state !== "lost" && f.x - coast(f.y) < NET).length;
    const rows = EN ? [["#ffffff", `${count("mission")} on mission`], ["#ffb347", `${count("return")} heading home: low batteries`], ["#ff5a4d", `${count("wait") + count("towed")} to pick up`], ["#ffe36e", `${stats.recovered} picked up and relaunched`], ["#6f7f8f", `${stats.lost} lost offshore`], ["#8cffaa", `${stats.received} profiles received`]]
      : [["#ffffff", `${count("mission")} en mission`], ["#ffb347", `${count("return")} rentrent : piles basses`], ["#ff5a4d", `${count("wait") + count("towed")} à repêcher`], ["#ffe36e", `${stats.recovered} repêchés et relancés`], ["#6f7f8f", `${stats.lost} perdus au large`], ["#8cffaa", `${stats.received} profils reçus`]];
    g.fillStyle = "rgba(8,24,40,.72)"; g.fillRect(W - 232, 12, 220, 18 * rows.length + 30);
    g.fillStyle = "#fff"; g.fillText(EN ? `${covered} of ${COUNT} floats reachable` : `${covered} flotteurs sur ${COUNT} joignables`, W - 220, 30);
    rows.forEach(([c, t], i) => { g.fillStyle = c; g.beginPath(); g.arc(W - 214, 46 + 18 * i, 4, 0, 7); g.fill(); g.fillStyle = "#e8eef3"; g.fillText(t, W - 202, 50 + 18 * i); });
  }
  let last = 0;
  function tick(now) { const dt = Math.min(0.05, (now - last) / 1000 || 0); last = now; step(dt); draw(); requestAnimationFrame(tick); }
  if (typeof module !== "undefined") module.exports = { step, stats, floats }; else requestAnimationFrame(tick);
})();
