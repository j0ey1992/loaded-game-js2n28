// Firefly Night Shift. Wake the lamps that doze off, fetch nectar at the moonflower, last until dawn.
const NAMES = { rose: "Rose", iris: "Iris", lily: "Lily", marigold: "Marigold", violet: "Violet", poppy: "Poppy", fern: "Fern", bluebell: "Bluebell" };
const FULL = 3;         // drops of nectar you can carry
const TOO_DARK = 4;     // this many asleep at once and the night is lost
const WARNING = 8;      // seconds of flicker before a lamp goes out

const lamps = Loaded.objects().filter(o => o.kind === "light")
  .map(o => ({ id: o.id, x: o.x, y: o.y, state: "awake", since: 0, rested: 0, shown: true }));
const flower = Loaded.objects().find(o => o.id === "moonflower");
const fw = flower.width || 2, fd = flower.depth || 1;

let nectar = FULL, now = 0, next = 2.5, last = "", running = true;
let quietUntil = 0, sayAgain = 0, message = "", chapter = 0, gust = false;
const dew = {};

const asleep = () => lamps.filter(l => l.state === "asleep").length;
const drops = () => "◆".repeat(nectar) + "◇".repeat(FULL - nectar);
const nextTo = (x, y, w, d, p) => {
  const dx = Math.max(x - p.x, 0, p.x - (x + w - 1)), dy = Math.max(y - p.y, 0, p.y - (y + d - 1));
  return dx + dy === 1;
};

function tell(text, hold = 2) { message = text; quietUntil = now + hold; sayAgain = 0; }
function show(l, on) { if (l.shown !== on) { l.shown = on; Loaded.light(l.id, on); } }

// The line at the bottom: news for a moment, otherwise nectar and how dark it is.
function line() {
  if (now < sayAgain) return;
  const dark = asleep();
  const calm = nectar ? "Nectar " + drops() + "   Asleep " + dark + " of " + TOO_DARK
    : "No nectar! Run to the moonflower   Asleep " + dark + " of " + TOO_DARK;
  Loaded.say(now < quietUntil ? message : calm);
  sayAgain = Math.min(now + 1, now < quietUntil ? quietUntil : now + 1);
}

function wake(l) {
  const early = l.state === "drowsy";
  nectar--;
  l.state = "awake"; l.rested = now;
  show(l, true);
  Loaded.addScore(early ? 20 : 10);
  tell((early ? "Just in time! +20" : NAMES[l.id] + " is awake +10") + "   Nectar " + drops(), 1.6);
}

// Everything beside you happens by itself: the moonflower fills you up, sleepy lamps get a drop.
function lookAround(p) {
  if (nextTo(flower.x, flower.y, fw, fd, p) && nectar < FULL) {
    nectar = FULL;
    tell("Nectar full " + drops(), 1.2);
  }
  for (const l of lamps) {
    if (l.state === "awake" || !nextTo(l.x, l.y, 1, 1, p)) continue;
    if (nectar) wake(l);
    else tell("No nectar left. The moonflower has more!", 1.8);
  }
}

// Tap a lamp or the flower and you walk there.
function goTo(x, y, w, d) {
  const p = Loaded.state().player, spots = [];
  for (let i = x - 1; i <= x + w; i++) for (let j = y - 1; j <= y + d; j++) if (nextTo(x, y, w, d, { x: i, y: j })) spots.push({ x: i, y: j });
  spots.sort((a, b) => Math.abs(a.x - p.x) + Math.abs(a.y - p.y) - Math.abs(b.x - p.x) - Math.abs(b.y - p.y));
  if (nextTo(x, y, w, d, p)) return lookAround(p);
  for (const s of spots) if (Loaded.walk(s.x, s.y)) return;
}

function fellAsleep(l) {
  const dark = asleep();
  if (dark === TOO_DARK - 1 && Object.keys(dew).length < 2) tell("Three asleep! Grab blue moon dew, it wakes them all", 2.6);
  else tell(NAMES[l.id] + " fell asleep!   Asleep " + dark + " of " + TOO_DARK, 1.6);
}

function pace() {           // seconds until the next lamp gets drowsy
  if (now < 25) return 5.6;
  if (now < 50) return 4.8;
  if (now < 75) return 4.4;
  return 3.6;
}
function doze() {
  // Never one that was woken a moment ago, and never the same one twice in a row.
  let from = lamps.filter(l => l.state === "awake" && l.id !== last && now - l.rested > 7);
  if (now < 4) { const close = from.filter(l => l.id === "fern"); if (close.length) from = close; } // the first one is close by
  if (!from.length) return;
  const l = from[Math.floor(Math.random() * from.length)];
  l.state = "drowsy"; l.since = now; last = l.id;
}

Loaded.on("start", () => tell("A lamp flickers? Tap it to wake its fireflies!", 5));
Loaded.on("enter", p => {
  if (!running) return;
  if (p.object && p.object.kind === "crystal" && !dew[p.object.id]) {
    dew[p.object.id] = true;
    for (const l of lamps) { l.state = "awake"; l.rested = now; show(l, true); }
    tell("Moon dew! Every lamp is awake", 2.5);
  }
  lookAround(p);
});
Loaded.on("interact", ({ object }) => {
  if (!running) return;
  if (object.id === "moonflower") goTo(flower.x, flower.y, fw, fd);
  const l = lamps.find(l => l.id === object.id);
  if (l) { Loaded.light(l.id, l.shown); goTo(l.x, l.y, 1, 1); }
  sayAgain = 0;
});

Loaded.on("tick", ({ elapsed }) => {
  if (!running) return;
  now = elapsed;
  for (const l of lamps) if (l.state === "drowsy") {
    const t = now - l.since;
    if (t >= WARNING) { l.state = "asleep"; show(l, false); fellAsleep(l); }
    else show(l, (t * (t > 5 ? 5 : 2.5)) % 1 > .45);
  }
  const { player, seconds } = Loaded.state();
  const beside = lamps.find(l => l.state !== "awake" && nextTo(l.x, l.y, 1, 1, player));
  if (beside && nectar) lookAround(player);
  if (now >= next) { doze(); next = now + pace(); }

  const part = now < 25 ? 0 : now < 50 ? 1 : now < 75 ? 2 : 3;
  if (part > chapter) {
    chapter = part;
    tell(["", "The wind picks up. Fireflies get sleepier", "A gust! Two at a time now", "Almost dawn. Hold on!"][part], 2.4);
    if (part === 2) doze();
  }
  if (part === 2 && !gust && now > 62) { gust = true; doze(); doze(); }

  if (asleep() >= TOO_DARK) {
    running = false;
    Loaded.finish("Too dark! The garden fell asleep");
  } else if (seconds <= 1) {
    running = false;
    const lit = lamps.length - asleep();
    Loaded.addScore(100 + lit * 10);
    Loaded.finish(lit === lamps.length ? "Dawn! Every lamp is lit" : "Dawn! You kept the garden awake");
  } else line();
});
