const $ = id => document.getElementById(id)
const still = matchMedia("(prefers-reduced-motion: reduce)").matches

for (const button of document.querySelectorAll("[data-copy]")) {
  button.onclick = async () => {
    try { await navigator.clipboard.writeText(button.previousElementSibling.textContent); button.textContent = "Copied" }
    catch { getSelection().selectAllChildren(button.previousElementSibling); button.textContent = "Press Ctrl+C" }
    setTimeout(() => button.textContent = "Copy", 1600)
  }
}

// The race. Bars grow at the speed the programs really opened the file.
const lanes = [...document.querySelectorAll(".lane")], go = $("go")
const longest = Math.max(...lanes.map(lane => +lane.dataset.s))
let race = 0
function show(seconds) {
  for (const lane of lanes) {
    const t = Math.min(seconds, +lane.dataset.s)
    lane.style.setProperty("--w", t / longest)
    lane.querySelector("b").textContent = t.toFixed(2) + " s"
  }
}
show(longest)
go.onclick = () => {
  const mine = ++race
  if (go.dataset.on) { delete go.dataset.on; go.textContent = "Race them in real time"; return show(longest) }
  go.dataset.on = 1
  go.textContent = "Enough, show me the end"
  const start = performance.now()
  const step = () => {
    if (mine !== race) return
    const t = (performance.now() - start) / 1000
    if (t >= longest) return go.click()
    show(t)
    requestAnimationFrame(step)
  }
  step()
}

// Five themes: a strip of each, or all of one.
const skins = [...$("slices").children], picks = [...$("picks").children]
let picked = -1
function slice() {
  skins.forEach((img, i) => {
    const [l, r] = picked < 0 ? [i * 20, 80 - i * 20] : [i <= picked ? 0 : 100, i >= picked ? 0 : 100]
    img.style.setProperty("--l", l + "%")
    img.style.setProperty("--r", r + "%")
    picks[i].setAttribute("aria-pressed", i === picked)
  })
}
picks.forEach((button, i) => button.onclick = () => { picked = picked === i ? -1 : i; slice() })
slice()

// The sheet at the top: blood runs down the columns to the last of a million rows.
const canvas = $("sheet"), g = canvas.getContext("2d")
const HEAD = 30, SIDE = 84, LAST = 1000000
let W, H, cw, ch, cols, rows, drips, at = null, visible = true
const rand = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x) }
const letters = i => (i > 25 ? String.fromCharCode(64 + Math.floor(i / 26)) : "") + String.fromCharCode(65 + i % 26)

function size() {
  const scale = Math.min(devicePixelRatio || 1, 2)
  W = canvas.clientWidth; H = canvas.clientHeight
  canvas.width = W * scale; canvas.height = H * scale
  g.setTransform(scale, 0, 0, scale, 0, 0)
  cols = Math.max(4, Math.round((W - SIDE) / 92)); cw = (W - SIDE) / cols
  rows = Math.round((H - HEAD) / 34); ch = (H - HEAD) / rows
  const old = drips
  drips = Array.from({ length: cols }, (_, i) => ({
    to: (.16 + .8 * rand(i + 3) ** 1.25) * (H - HEAD), len: old?.[i]?.len ?? 0, delay: rand(i + 40) * .5, drop: null, next: 3 + rand(i + 9) * 9, push: 0
  }))
}

function blob(x, w, top, end) {
  const r = Math.min(w / 2, Math.max(0, end - top))
  g.beginPath(); g.moveTo(x, top); g.lineTo(x + w, top); g.lineTo(x + w, end - r)
  g.ellipse(x + w / 2, end - r, w / 2, r, 0, 0, Math.PI); g.closePath(); g.fill()
}

function draw(now) {
  g.fillStyle = "#0f0c0c"; g.fillRect(0, 0, W, H)
  const flow = g.createLinearGradient(0, HEAD, 0, H)
  flow.addColorStop(0, "#7d0d20"); flow.addColorStop(.5, "#c4142f"); flow.addColorStop(1, "#ff3850")
  g.fillStyle = flow
  drips.forEach((d, i) => {
    const x = SIDE + i * cw
    blob(x, cw, HEAD, HEAD + d.len)
    if (d.drop) { const s = cw * .15; g.beginPath(); g.ellipse(x + cw / 2, d.drop.y, s, s * 1.35, 0, 0, 7); g.fill() }
  })
  g.lineWidth = 1
  g.strokeStyle = "rgb(237 236 231 / .13)"
  g.beginPath()
  for (let i = 0; i <= cols; i++) { const x = Math.round(SIDE + i * cw) + .5; g.moveTo(x, 0); g.lineTo(x, H) }
  for (let j = 0; j <= rows; j++) { const y = Math.round(HEAD + j * ch) + .5; g.moveTo(0, y); g.lineTo(W, y) }
  g.stroke()
  g.font = "500 15px 'Instrument Sans', sans-serif"; g.textBaseline = "middle"; g.textAlign = "right"
  for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) {
    const wet = drips[i].len > (j + .75) * ch
    g.fillStyle = wet ? "#fff" : "#6b625e"
    g.fillText(Math.floor(10 + rand(i * 97 + j * 13) * 9989).toLocaleString("en-US"), SIDE + (i + 1) * cw - 10, HEAD + (j + .5) * ch + 1)
  }
  g.fillStyle = "#1b1515"; g.fillRect(0, 0, W, HEAD); g.fillRect(0, 0, SIDE, H)
  g.textAlign = "center"
  for (let i = 0; i < cols; i++) { g.fillStyle = at?.i === i ? "#ff4057" : "#a39b93"; g.fillText(letters(i), SIDE + (i + .5) * cw, HEAD / 2 + 1) }
  g.textAlign = "right"
  for (let j = 0; j < rows; j++) { g.fillStyle = at?.j === j ? "#ff4057" : j === rows - 1 ? "#edece7" : "#a39b93"; g.fillText((LAST - rows + 1 + j).toLocaleString("en-US"), SIDE - 9, HEAD + (j + .5) * ch + 1) }
  if (at) {
    const x = SIDE + at.i * cw, y = HEAD + at.j * ch
    g.strokeStyle = "#edece7"; g.lineWidth = 3; g.strokeRect(x, y, cw, ch)
    g.fillStyle = "#edece7"; g.fillRect(x + cw - 5, y + ch - 5, 9, 9)
  }
}

let before = 0, age = 0
function frame(now) {
  const dt = Math.min((now - before) / 1000, .05); before = now
  if (visible) {
    age += dt
    drips.forEach((d, i) => {
      if (age < d.delay) return
      const goal = Math.max(d.to, d.push) + Math.sin(now / 1900 + i * 2.1) * 7
      d.len += (goal - d.len) * (1 - Math.exp(-dt * 2.4))
      d.push = Math.max(0, d.push - dt * 60)
      if (d.drop) { d.drop.v += 900 * dt; d.drop.y += d.drop.v * dt; if (d.drop.y > H + 40) d.drop = null }
      else if ((d.next -= dt) < 0) { d.drop = { y: HEAD + d.len - cw * .2, v: 20 }; d.next = 5 + Math.random() * 10 }
    })
    draw()
  }
  requestAnimationFrame(frame)
}
canvas.onpointermove = e => {
  const x = e.offsetX - SIDE, y = e.offsetY - HEAD
  if (x < 0 || y < 0) at = null
  else {
    at = { i: Math.min(cols - 1, Math.floor(x / cw)), j: Math.min(rows - 1, Math.floor(y / ch)) }
    drips[at.i].push = Math.max(drips[at.i].push, (at.j + 1) * ch)
  }
  if (still) draw()
}
canvas.onpointerleave = () => { at = null; if (still) draw() }
new IntersectionObserver(([e]) => visible = e.isIntersecting).observe(canvas)
function settle() { size(); if (still) { drips.forEach(d => d.len = d.to); draw() } }
new ResizeObserver(settle).observe(canvas)
settle()
document.fonts.ready.then(() => still ? draw() : requestAnimationFrame(t => { before = t; frame(t) }))
