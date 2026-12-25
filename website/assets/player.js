const menu = document.querySelector('.menu');
menu.hidden = false;
menu.addEventListener('click', () => {
  menu.setAttribute('aria-expanded', menu.getAttribute('aria-expanded') !== 'true');
});
document.querySelector('nav').addEventListener('click', () => menu.setAttribute('aria-expanded', 'false'));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    menu.setAttribute('aria-expanded', 'false');
    menu.focus();
  }
});

const tracks = [...document.querySelectorAll('.track')];
if (tracks.length) setupPlayer();

function setupPlayer() {
  const sequence = document.querySelector('#sequence');
  const notice = document.querySelector('#notice');
  const songs = tracks.map(track => track.querySelector('audio'));
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)');
  let together = false;

  function queue(enabled) {
    together = enabled;
    sequence.firstElementChild.textContent = enabled ? 'Stop both' : 'Play both';
  }

  function play(audio) {
    notice.textContent = '';
    for (const other of songs) {
      if (other !== audio) other.pause();
    }
    audio.play().catch(error => {
      if (error.name === 'AbortError') return;
      queue(false);
      notice.textContent = 'Playback unavailable. Try the original file under Audio credits.';
    });
  }

  sequence.hidden = false;
  sequence.addEventListener('click', () => {
    queue(!together);
    for (const audio of songs) {
      audio.pause();
      audio.currentTime = 0;
    }
    if (together) play(songs[0]);
  });

  tracks.forEach((track, i) => {
    const audio = songs[i];
    const button = track.querySelector('.play');
    const seek = track.querySelector('input');
    const time = track.querySelector('.time');
    const name = button.querySelector('span').textContent.toLowerCase();
    let frame;

    // Always use the media clock, including after a seek or a suspended tab.
    function draw() {
      const length = audio.duration || Number(seek.max);
      const now = audio.currentTime;
      const percent = Math.min(100, 100 * now / length);
      track.style.setProperty('--t', percent + '%');
      track.classList.toggle('engaged', now > 0 && !audio.ended);
      seek.value = now;
      seek.setAttribute('aria-valuetext', now.toFixed(2) + ' seconds');
      const label = now.toFixed(2) + ' / ' + length.toFixed(2) + ' s';
      if (time.textContent !== label) time.textContent = label;
    }

    function tick() {
      draw();
      if (!audio.paused && !reduced.matches) frame = requestAnimationFrame(tick);
    }

    function state() {
      track.classList.toggle('playing', !audio.paused);
      button.setAttribute('aria-label', (audio.paused ? 'Play ' : 'Pause ') + name);
      cancelAnimationFrame(frame);
      tick();
    }

    // Pause the pair when seeking a different track, so the two never overlap.
    function interrupt() {
      if (audio.paused && together) {
        queue(false);
        for (const other of songs) other.pause();
      }
    }

    // A pointer press stops the pair at once. A keyboard seek only fires input.
    seek.addEventListener('pointerdown', interrupt);
    button.addEventListener('click', () => {
      queue(false);
      if (audio.paused) play(audio);
      else audio.pause();
    });
    seek.addEventListener('input', () => {
      interrupt();
      audio.currentTime = Number(seek.value);
      draw();
    });
    for (const event of ['timeupdate', 'seeked', 'loadedmetadata']) audio.addEventListener(event, draw);
    audio.addEventListener('play', state);
    audio.addEventListener('pause', state);
    audio.addEventListener('ended', () => {
      state();
      if (!together) return;
      if (songs[i + 1]) play(songs[i + 1]);
      else queue(false);
    });
    audio.addEventListener('error', () => {
      queue(false);
      notice.textContent = 'Recording unavailable. See Audio credits for the original.';
    });
    audio.hidden = true;
    button.hidden = false;
    seek.hidden = false;
    draw();
  });
}
