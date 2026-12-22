// A user click or tap starts playback. Keep the audio folder beside Web.
const buttons = document.querySelectorAll('[data-scene]');
const statusLine = document.querySelector('#status');
const fxLine = document.querySelector('#fx');
const position = document.querySelector('#position');
const sounds = new Set();
const effects = new Map();
let active = null;

function show(scene, message) {
  statusLine.textContent = message;
  buttons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.scene === scene)));
}

function release(audio) {
  audio.onended = audio.ontimeupdate = audio.onerror = null;
  audio.pause();
  sounds.delete(audio);
}

function stopAll() {
  active = null;
  effects.clear();
  sounds.forEach(release);
  fxLine.textContent = '';
  position.value = 0;
  show('', 'Stopped.');
}

function fadeOut(audio) {
  const start = performance.now(), original = audio.volume;
  function fade(now) {
    if (!sounds.has(audio)) return;
    const left = 1 - Math.min(1, Math.max(0, (now-start)/140));
    if (left === 0) return release(audio);
    audio.volume = original * left;
    requestAnimationFrame(fade);
  }
  requestAnimationFrame(fade);
}

async function setMusic(scene) {
  if (!['explore','battle','boss','victory'].includes(scene)) throw Error('Unknown scene');
  if (active && active.scene === scene && active.audio.loop) return;
  if (active) fadeOut(active.audio);
  const audio = new Audio('../audio/' + scene + '.wav');
  const next = { scene, audio };
  sounds.add(audio);
  active = next;
  audio.loop = scene !== 'victory';
  audio.volume = .62;
  position.value = 0;
  show(scene, 'Starting ' + scene + '…');
  function finish(message) {
    release(audio);
    if (active !== next) return;
    active = null;
    position.value = 0;
    show('', message);
  }
  audio.ontimeupdate = () => {
    if (active === next && audio.duration) position.value = audio.currentTime / audio.duration;
  };
  audio.onended = () => finish('Victory finished.');
  audio.onerror = () => finish('Could not load ' + scene + '.wav');
  try {
    await audio.play();
    if (active === next) show(scene, scene.toUpperCase() + (audio.loop ? ' · repeating' : ' · once'));
  } catch {
    finish('Check the WAV and tap again.');
  }
}

function playEffect(id) {
  if (!['pickup','dash'].includes(id)) throw Error('Unknown effect');
  if (effects.has(id)) release(effects.get(id));
  const sound = new Audio('../audio/' + id + '.wav');
  effects.set(id,sound);
  sounds.add(sound);
  sound.volume = .32;
  fxLine.textContent = 'Playing ' + id + '…';
  function done(failed) {
    if (effects.get(id) !== sound) return;
    effects.delete(id);
    release(sound);
    if (failed) fxLine.textContent = 'Check ' + id + '.wav and try again.';
    else if (!effects.size) fxLine.textContent = 'Effect finished.';
  }
  sound.onended = () => done(false);
  sound.onerror = () => done(true);
  sound.play().catch(() => done(true));
}

buttons.forEach(b => b.onclick = () => setMusic(b.dataset.scene));
document.querySelectorAll('[data-fx]').forEach(b => b.onclick = () => playEffect(b.dataset.fx));
document.querySelector('#stop').onclick = stopAll;
window.addEventListener('pagehide', stopAll);
