const $ = (id) => document.getElementById(id)
const root = document.documentElement
const copy = JSON.parse($('copy').textContent)
const still = matchMedia('(prefers-reduced-motion: reduce)')
const save = (key, value) => { try { localStorage[key] = value } catch {} }
const saved = (key) => { try { return localStorage[key] } catch {} }

// --- Sound: small synthesised effects, made only after a tap, so there are no files to load
let audio
let loud = saved('sound') !== 'off'
const out = () => {
  if (!loud) return null
  audio ??= new (window.AudioContext || window.webkitAudioContext)()
  if (audio.state !== 'running') audio.resume()
  return audio
}
// One note: glides from `from` to `to` Hz, fades out over `len` seconds
const note = ({ from, to = from, at = 0, len = 0.12, type = 'sine', vol = 0.12, pan = 0 }) => {
  const a = out()
  if (!a) return
  const t = a.currentTime + at
  const osc = a.createOscillator()
  const gain = a.createGain()
  const side = a.createStereoPanner()
  osc.type = type
  osc.frequency.setValueAtTime(from, t)
  osc.frequency.exponentialRampToValueAtTime(to, t + len)
  gain.gain.setValueAtTime(0.0001, t)
  gain.gain.exponentialRampToValueAtTime(vol, t + 0.012)
  gain.gain.exponentialRampToValueAtTime(0.0001, t + len)
  side.pan.value = pan
  osc.connect(gain).connect(side).connect(a.destination)
  osc.start(t)
  osc.stop(t + len + 0.02)
}
// A two-stroke scooter: a buzzy wave, chopped by a fast wobble, moved through [seconds, Hz, volume, pan]
const engine = (points) => {
  const a = out()
  if (!a) return
  const t = a.currentTime
  const osc = a.createOscillator()
  const chop = a.createOscillator()
  const depth = a.createGain()
  const filter = a.createBiquadFilter()
  const gain = a.createGain()
  const side = a.createStereoPanner()
  osc.type = 'sawtooth'
  chop.type = 'square'
  depth.gain.value = 14
  filter.type = 'lowpass'
  filter.frequency.value = 900
  chop.connect(depth).connect(osc.frequency)
  osc.connect(filter).connect(gain).connect(side).connect(a.destination)
  const [, hz, , pan] = points[0]
  osc.frequency.setValueAtTime(hz, t)
  chop.frequency.setValueAtTime(hz / 4, t)
  gain.gain.setValueAtTime(0, t)
  side.pan.setValueAtTime(pan, t)
  for (const [s, f, v, p] of points) {
    osc.frequency.linearRampToValueAtTime(f, t + s)
    chop.frequency.linearRampToValueAtTime(f / 4, t + s)
    gain.gain.linearRampToValueAtTime(v, t + s)
    side.pan.linearRampToValueAtTime(p, t + s)
  }
  const end = t + points.at(-1)[0]
  osc.start(t); chop.start(t)
  osc.stop(end + 0.05); chop.stop(end + 0.05)
}
const sfx = {
  tick: () => note({ from: 880, to: 1175, len: 0.07, vol: 0.06 }),
  day: () => { note({ from: 523, len: 0.14 }); note({ from: 784, at: 0.09, len: 0.22 }) },
  night: () => { note({ from: 659, len: 0.14 }); note({ from: 392, at: 0.09, len: 0.26 }) },
  honk: () => { for (const at of [0, 0.19]) for (const f of [440, 554]) note({ from: f, at, len: 0.14, type: 'square', vol: 0.045 }) },
  busy: () => note({ from: 240, to: 170, len: 0.14, type: 'triangle', vol: 0.16 }),
  ride: () => engine([[0, 60, 0, 0.3], [0.2, 85, 0.09, 0.3], [1.0, 210, 0.11, 1], [1.12, 215, 0, 1], [1.16, 200, 0, -1], [1.3, 185, 0.1, -0.8], [2.1, 80, 0.07, 0.3], [2.35, 58, 0, 0.3]]),
  wheelie: () => { engine([[0, 70, 0, 0.3], [0.12, 120, 0.09, 0.3], [0.5, 250, 0.1, 0.3], [1.0, 215, 0.08, 0.3], [1.5, 70, 0, 0.3]]); note({ from: 420, to: 1150, at: 0.12, len: 0.6, vol: 0.07 }) },
  hop: () => { sfx.honk(); note({ from: 190, to: 560, at: 0.36, len: 0.2, vol: 0.12 }); [784, 988, 1175, 1568, 1976].forEach((f, i) => note({ from: f, at: 0.6 + i * 0.09, len: 0.35, vol: 0.045 })) },
}
const soundButtons = document.querySelectorAll('.sound')
const paintSound = () => { for (const b of soundButtons) b.setAttribute('aria-pressed', loud) }
paintSound()
for (const b of soundButtons) {
  b.addEventListener('click', () => {
    loud = !loud
    paintSound()
    save('sound', loud ? 'on' : 'off')
    sfx.day()
  })
}

// --- Language menu: hangs from whichever button opened it, below in the top bar and above in the footer
const menu = $('languages')
let openedAt = 0
for (const button of document.querySelectorAll('.lang')) {
  button.addEventListener('click', () => {
    sfx.tick()
    openedAt = scrollY
    const b = button.getBoundingClientRect()
    const up = button.dataset.from === 'foot'
    const width = 190
    const left = Math.min(Math.max(12, b.right - width), root.clientWidth - width - 12)
    menu.style.inset = up ? `auto auto ${root.clientHeight - b.top + 8}px ${left}px` : `${b.bottom + 8}px auto auto ${left}px`
    menu.style.transformOrigin = up ? '100% 100%' : '100% 0'
  })
}
// A real scroll closes it; the small nudge a tap can cause does not
addEventListener('scroll', () => { if (menu.matches(':popover-open') && Math.abs(scrollY - openedAt) > 24) menu.hidePopover() }, { passive: true })

// --- Theme: each press moves to the next of system, light and dark
const LOOKS = ['system', 'light', 'dark']
const system = matchMedia('(prefers-color-scheme: dark)')
const themeButtons = document.querySelectorAll('.theme')
const choice = () => root.dataset.theme ?? 'system'
const darkFor = (look) => (look === 'system' ? system.matches : look === 'dark')
const paintTheme = () => {
  document.querySelector('meta[name="theme-color"]').content = darkFor(choice()) ? '#0b1024' : '#ffffff'
  for (const b of themeButtons) {
    const name = JSON.parse(b.dataset.names)[choice()]
    b.setAttribute('aria-label', `${b.dataset.label}: ${name}`)
    b.querySelector('.tip').textContent = name
  }
}
system.addEventListener('change', paintTheme)
paintTheme()
let tipTimer
for (const button of themeButtons) {
  button.addEventListener('click', () => {
    const before = darkFor(choice())
    const next = LOOKS[(LOOKS.indexOf(choice()) + 1) % LOOKS.length]
    const apply = () => {
      if (next === 'system') delete root.dataset.theme
      else root.dataset.theme = next
      save('theme', next)
      paintTheme()
    }
    darkFor(next) ? sfx.night() : sfx.day()
    const tip = button.querySelector('.tip')
    clearTimeout(tipTimer)
    tip.classList.add('on')
    tipTimer = setTimeout(() => tip.classList.remove('on'), 1400)
    if (before === darkFor(next) || !document.startViewTransition || still.matches) return apply()
    // The new look opens out from the button
    const b = button.getBoundingClientRect()
    const x = b.left + b.width / 2
    const y = b.top + b.height / 2
    const r = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y))
    document.startViewTransition(apply).ready.then(() => {
      root.animate({ clipPath: [`circle(0 at ${x}px ${y}px)`, `circle(${r}px at ${x}px ${y}px)`] },
        { duration: 520, easing: 'cubic-bezier(.22, 1, .36, 1)', pseudoElement: '::view-transition-new(root)' })
    }).catch(() => {})
  })
}

// --- Language: remember the choice (the page itself offers the visitor's language, inline, before it is drawn)
for (const a of $('languages').children) a.addEventListener('click', () => save('lang', a.hreflang))

for (const el of document.querySelectorAll('.btn, .tabs a, .stage > button')) el.addEventListener('click', () => sfx.tick())

// --- Contact: picking a problem plays a short exchange, and the email starts with that problem
const chips = document.querySelectorAll('.chips button')
const mail = document.querySelector('[data-greet]')
const address = mail.href
const aim = (chip) => { mail.href = `${address}?subject=${encodeURIComponent(chip.textContent)}&body=${encodeURIComponent(`${mail.dataset.greet}\n\n${chip.dataset.you}\n`)}` }
let reply
aim(chips[0])
for (const chip of chips) {
  chip.addEventListener('click', () => {
    sfx.tick()
    for (const c of chips) c.setAttribute('aria-pressed', c === chip)
    aim(chip)
    const n = [...chips].indexOf(chip)
    const show = (stack) => {
      for (const p of stack.children) p.classList.remove('show', 'pop')
      stack.children[n].classList.add('show', 'pop')
    }
    const me = $('me')
    clearTimeout(reply)
    show($('you'))
    const answer = () => { me.parentElement.classList.remove('typing'); show(me) }
    if (still.matches) return answer()
    for (const p of me.children) p.classList.remove('show')
    me.parentElement.classList.add('typing')
    reply = setTimeout(() => { answer(); sfx.tick() }, 750)
  })
}

// --- Project drawings: they play while on screen and stop when they leave it.
// Each opens on its finished picture and rests there longest, because most people only glance.
if (!still.matches) {
  const REST = 4200
  const STEP = 1400
  const timers = new Map()
  const play = (art) => {
    const last = art.dataset.steps - 1
    const now = Number(art.dataset.step)
    timers.set(art, setTimeout(() => {
      art.dataset.step = now === last ? 0 : now + 1
      play(art)
    }, now === last ? REST : STEP))
  }
  const watch = new IntersectionObserver((seen) => {
    for (const { target: art, isIntersecting } of seen) {
      clearTimeout(timers.get(art))
      if (isIntersecting) play(art)
      else art.dataset.step = art.dataset.steps - 1
    }
  }, { threshold: 0.4 })
  for (const art of document.querySelectorAll('.art')) watch.observe(art)
}

// --- Project row
const slider = $('slider')
const prev = $('prev')
const next = $('next')
const smooth = still.matches ? 'auto' : 'smooth'
const stage = $('stage')
const stops = () => {
  const max = slider.scrollWidth - slider.clientWidth
  return [...slider.children].map((c) => Math.min(max, c.offsetLeft - slider.children[0].offsetLeft))
}
// Aim from where the row is heading, not where it is, so quick taps each count
let goal = null
let arrived
const go = (dir) => {
  const from = goal ?? slider.scrollLeft
  const to = dir > 0 ? stops().find((s) => s > from + 8) : stops().findLast((s) => s < from - 8)
  if (to === undefined) return
  goal = to
  slider.scrollTo({ left: to, behavior: smooth })
  clearTimeout(arrived)
  arrived = setTimeout(() => { goal = null }, 700)
}

const update = () => {
  stage.classList.toggle('fits', slider.scrollWidth <= slider.clientWidth + 1)
  prev.disabled = slider.scrollLeft < 8
  next.disabled = slider.scrollLeft > slider.scrollWidth - slider.clientWidth - 8
}
prev.onclick = () => go(-1)
next.onclick = () => go(1)
slider.addEventListener('scroll', update, { passive: true })
addEventListener('resize', update)
update()

// Phone tab bar: hide on the way down, return on the way up, like a native app.
const tabs = $('tabs')
const links = [...tabs.querySelectorAll('a')]
const sections = links.map((a) => document.querySelector(a.hash))
const THRESHOLD = 10 // px in one direction, so a resting thumb does not toggle it
let last = scrollY
let jumping = false // a tap on a tab scrolls the page too; the bar stays for that

const setCurrent = (i) => {
  tabs.style.setProperty('--at', i)
  links.forEach((a, n) => (n === i ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')))
}

const onScroll = () => {
  const end = document.documentElement.scrollHeight - innerHeight
  const y = Math.max(0, Math.min(scrollY, end)) // ignore the rubber-band at both ends
  const atBottom = y > end - 4
  if (!jumping) {
    const line = y + innerHeight * 0.4
    const passed = sections.filter((s) => s.getBoundingClientRect().top + scrollY <= line).length
    setCurrent(atBottom ? links.length - 1 : Math.max(0, passed - 1))
  }
  if (jumping || y < 40 || atBottom) tabs.classList.remove('away')
  else if (Math.abs(y - last) < THRESHOLD) return
  else tabs.classList.toggle('away', y > last)
  last = y
}

let settle
const release = () => { jumping = false; last = scrollY }
links.forEach((a, i) => a.addEventListener('click', () => {
  jumping = true
  setCurrent(i)
  clearTimeout(settle)
  settle = setTimeout(release, 1200) // Safari before 26.2 has no scrollend
}))
addEventListener('scrollend', () => { if (jumping) { clearTimeout(settle); release() } })
addEventListener('scroll', onScroll, { passive: true })
onScroll()

// Project cards lean toward the pointer
if (matchMedia('(hover: hover)').matches && !still.matches) {
  for (const card of slider.children) {
    card.addEventListener('pointermove', (e) => {
      const r = card.getBoundingClientRect()
      card.style.setProperty('--ry', `${((e.clientX - r.left) / r.width - 0.5) * 9}deg`)
      card.style.setProperty('--rx', `${(0.5 - (e.clientY - r.top) / r.height) * 7}deg`)
    })
    card.addEventListener('pointerleave', () => {
      card.style.removeProperty('--rx')
      card.style.removeProperty('--ry')
    })
  }
}

// The goat: each tap plays the next trick
const goat = $('goat')
const rider = $('rider')
const bubble = $('bubble')
const EASE = 'cubic-bezier(.23, 1, .32, 1)'

let quiet
const say = (text, ms = 1800) => {
  bubble.textContent = text
  bubble.classList.add('on')
  clearTimeout(quiet)
  quiet = setTimeout(() => bubble.classList.remove('on'), ms)
}
const spin = (turns, duration, easing = 'ease-in-out') => {
  for (const wheel of rider.querySelectorAll('.spokes')) {
    wheel.animate({ transform: ['rotate(0)', `rotate(${turns * 360}deg)`] }, { duration, easing })
  }
}
const petals = () => {
  for (let i = 0; i < 16; i++) {
    const p = document.createElement('span')
    p.className = 'petal'
    goat.append(p)
    const x = (Math.random() - 0.4) * 320
    const up = -60 - Math.random() * 90
    p.animate([
      { transform: 'scale(.4)', opacity: 1, easing: 'ease-out' },
      { transform: `translate(${x * 0.6}px, ${up}px) rotate(160deg)`, opacity: 1, offset: 0.35, easing: 'ease-in' },
      { transform: `translate(${x}px, 220px) rotate(${400 + Math.random() * 300}deg)`, opacity: 0 },
    ], { duration: 1500 + Math.random() * 700 }).finished.finally(() => p.remove())
  }
}

const tricks = [
  // Off the right edge, back in from the left
  () => {
    say(copy.ride)
    sfx.ride()
    const r = goat.getBoundingClientRect()
    const away = document.documentElement.clientWidth - r.left + 40
    const back = -(r.right + 40)
    spin(9, 2300)
    return rider.animate([
      { transform: 'none', easing: 'ease-in' },
      { transform: 'translateX(-14px) rotate(-5deg)', offset: 0.1, easing: 'cubic-bezier(.5, 0, .9, .6)' },
      { transform: `translateX(${away}px)`, offset: 0.48, easing: 'steps(1, end)' },
      { transform: `translateX(${back}px)`, offset: 0.5, easing: EASE },
      { transform: 'none' },
    ], { duration: 2300 })
  },
  // Up on the back wheel
  () => {
    say(copy.wheelie)
    sfx.wheelie()
    spin(5, 1500)
    return rider.animate([
      { transform: 'none', easing: EASE },
      { transform: 'rotate(-26deg)', offset: 0.3, easing: 'ease-in-out' },
      { transform: 'rotate(-20deg)', offset: 0.45, easing: 'ease-in-out' },
      { transform: 'rotate(-27deg)', offset: 0.62, easing: 'ease-in' },
      { transform: 'rotate(3deg)', offset: 0.85, easing: 'ease-out' },
      { transform: 'none' },
    ], { duration: 1500 })
  },
  // A hop that shakes the blossom loose
  () => {
    say(copy.hop)
    sfx.hop()
    petals()
    return rider.animate([
      { transform: 'none', easing: 'ease-out' },
      { transform: 'scale(1.05, .92)', offset: 0.15, easing: 'cubic-bezier(.2, .7, .4, 1)' },
      { transform: 'translateY(-56px) rotate(-6deg)', offset: 0.45, easing: 'cubic-bezier(.6, 0, .8, .4)' },
      { transform: 'scale(1.05, .93)', offset: 0.75, easing: 'ease-out' },
      { transform: 'none' },
    ], { duration: 900 })
  },
]
let turn = 0
let playing = null
let played = false
goat.addEventListener('click', () => {
  played = true
  if (still.matches) { sfx.honk(); return say(copy.still[turn++ % 2]) }
  if (playing?.playState === 'running') { sfx.busy(); return say(copy.busy) }
  playing = tricks[turn++ % tricks.length]()
})
setTimeout(() => { if (!played) say(copy.tap, 2600) }, 2200)
