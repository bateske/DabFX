// The public shell owns all input. Ardens only receives the six console keys.
(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const start = byId('start');
  const credit = byId('credit');
  const body = document.body;
  const player = () => byId('player').contentWindow.game;
  let playing = false, muted = false, failed = false;
  start.firstElementChild.textContent = 'Loading 0%';

  // Mirror the lower 6 kHz of the game's 12 kHz sample across the deck.
  function lightMeter() {
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const meter = byId('meter');
    const ctx = meter.getContext('2d');
    const analyser = player().analyser();
    if (!ctx || !analyser) return;
    const bins = new Uint8Array(analyser.frequencyBinCount);
    const colors = ['#7751e2', '#956aff', '#a987ff', '#c2a7ff', '#d1ff36', '#faff84'];
    function draw() {
      if (failed) return;
      requestAnimationFrame(draw);
      if (!meter.offsetWidth) return;
      analyser.getByteFrequencyData(bins);
      ctx.clearRect(0, 0, meter.width, meter.height);
      for (let i = 0; i < 32; i++) {
        const level = Math.max(...bins.subarray(i*4+1, i*4+5));
        for (let j = 0; j <= Math.floor(level / 46); j++) {
          ctx.fillStyle = colors[j];
          ctx.fillRect(124-i*4, 15-j*3, 3, 2);
          ctx.fillRect(128+i*4, 15-j*3, 3, 2);
        }
      }
    }
    draw();
  }

  window.cabinet = {
    progress(fraction) {
      if (failed) return;
      const percent = Math.round(fraction * 100) + '%';
      start.style.setProperty('--loaded', percent);
      start.firstElementChild.textContent = 'Loading ' + percent;
    },
    ready(hasAudio) {
      if (failed) return;
      if (!hasAudio) {
        const sound = byId('sound');
        sound.disabled = true;
        sound.classList.add('active');
        sound.title = 'Sound unavailable in this browser';
        sound.setAttribute('aria-label', sound.title);
      }
      body.classList.add('ready');
      start.firstElementChild.textContent = 'Press start';
      credit.textContent = 'Free play';
      start.disabled = false;
    },
    error(message) {
      failed = true;
      playing = false;
      body.classList.remove('ready', 'playing');
      body.classList.add('failed');
      byId('splash').inert = false;
      byId('machine').inert = true;
      byId('help').querySelector('span').textContent = 'How to play';
      byId('help').setAttribute('aria-label', 'How to play');
      byId('help').title = 'How to play (H)';
      credit.textContent = message;
      start.firstElementChild.textContent = 'Retry';
      start.disabled = false;
    }
  };

  document.addEventListener('DOMContentLoaded', () => {
    const guide = byId('guide');
    const sound = byId('sound');
    const full = byId('full');
    const actions = {
      KeyZ: byId('buttonA'), KeyX: byId('buttonB'), ArrowUp: byId('up'),
      ArrowDown: byId('down'), ArrowLeft: byId('left'), ArrowRight: byId('right')
    };
    const bindings = {
      ArrowLeft: 'ArrowLeft', ArrowRight: 'ArrowRight', ArrowUp: 'ArrowUp', ArrowDown: 'ArrowDown',
      KeyA: 'KeyZ', KeyZ: 'KeyZ', KeyB: 'KeyX', KeyX: 'KeyX'
    };
    const active = () => playing && !guide.open && !document.hidden;
    const press = new Map();
    const timers = new Map();

    // Let a finger and keyboard hold the same key independently.
    function update(source, code) {
      if (!active()) return;
      if (code) {
        const held = [...press.values()].includes(code);
        press.set(source, code);
        if (held) return;
        clearTimeout(timers.get(code)?.timer);
        player().key(code, true);
        timers.set(code, { time: performance.now() });
        actions[code].classList.add('held');
        return;
      }
      code = press.get(source);
      press.delete(source);
      if (!code || [...press.values()].includes(code)) return;
      // Keep even a very short tap visible for at least one game tick.
      const pending = timers.get(code);
      const delay = 43 - (performance.now() - pending.time);
      pending.timer = setTimeout(() => {
        player().key(code, false);
        actions[code].classList.remove('held');
        timers.delete(code);
      }, Math.max(0, delay));
    }

    function resetInputs() {
      for (const [code, pending] of timers) {
        clearTimeout(pending.timer);
        player().key(code, false);
        actions[code]?.classList.remove('held');
      }
      timers.clear();
      press.clear();
    }

    function syncPause() {
      if (!playing) return;
      if (!active()) resetInputs();
      player().pause(!active());
    }

    function showGuide() {
      byId('guideTitle').textContent = playing ? 'Paused' : 'How to play';
      byId('back').textContent = playing ? 'Resume' : 'Back';
      guide.showModal();
      guide.scrollTop = 0;
      syncPause();
    }

    function label(button, enabled, text, key) {
      button.classList.toggle('active', enabled);
      button.title = text + ' (' + key + ')';
      button.setAttribute('aria-label', text);
    }

    function setExpanded(value) {
      if (value === body.classList.contains('expanded')) return;
      body.classList.toggle('expanded', value);
      label(full, value, value ? 'Exit fullscreen' : 'Fullscreen', 'F');
    }

    full.addEventListener('click', async () => {
      const expand = !body.classList.contains('expanded');
      setExpanded(expand);
      try {
        if (expand) await document.documentElement.requestFullscreen?.();
        else if (document.fullscreenElement) await document.exitFullscreen();
      } catch {
        // Browsers without native fullscreen still get the larger display.
      }
    });
    document.addEventListener('fullscreenchange', () => setExpanded(!!document.fullscreenElement));

    start.addEventListener('click', () => {
      if (failed) return location.reload();
      if (playing) return;
      player().mute(muted);
      player().start();
      if (failed) return;
      playing = true;
      byId('splash').inert = true;
      byId('machine').inert = false;
      body.classList.add('playing');
      const help = byId('help');
      help.querySelector('span').textContent = 'Pause';
      label(help, false, 'Pause and how to play', 'P');
      lightMeter();
    });
    sound.addEventListener('click', () => {
      muted = !muted;
      if (playing) player().mute(muted);
      label(sound, muted, muted ? 'Enable sound' : 'Mute sound', 'M');
    });
    byId('help').addEventListener('click', showGuide);
    byId('back').addEventListener('click', () => guide.close());
    guide.addEventListener('close', syncPause);

    byId('machine').addEventListener('contextmenu', e => e.preventDefault());
    for (const [code, button] of Object.entries(actions)) {
      button.addEventListener('pointerdown', event => {
        if (event.button !== 0 || !active()) return;
        event.preventDefault();
        button.setPointerCapture(event.pointerId);
        update(event.pointerId, code);
      });
      button.addEventListener('lostpointercapture', event => update(event.pointerId));
      button.addEventListener('click', event => {
        if (event.detail !== 0 || !active()) return;
        update('keyboard-' + code, code);
        update('keyboard-' + code);
      });
    }

    window.addEventListener('keydown', e => {
      if (e.ctrlKey || e.altKey || e.metaKey) return;
      if (guide.open) {
        if ((e.code === 'KeyP' || e.code === 'KeyH') && !e.repeat) guide.close();
        return;
      }
      const code = bindings[e.code];
      if (playing && code) {
        e.preventDefault();
        if (!e.repeat) update(e.code, code);
      } else if (!e.repeat) {
        if (e.code === 'KeyM') sound.click();
        if (e.code === 'KeyF') full.click();
        if (e.code === 'KeyH' || (playing && e.code === 'KeyP')) showGuide();
        if (e.code === 'Escape' && !document.fullscreenElement) setExpanded(false);
        if (!playing && (e.code === 'Enter' || e.code === 'Space' || e.code === 'KeyZ') &&
            !e.target.closest('button, a')) {
          e.preventDefault();
          start.click();
        }
      }
    });
    window.addEventListener('keyup', e => {
      if (press.has(e.code)) update(e.code);
    });
    window.addEventListener('blur', resetInputs);
    document.addEventListener('visibilitychange', syncPause);
  });
})();
