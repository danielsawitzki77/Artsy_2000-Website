// ============================================================================
// BUCK FIFTY HEADER HYPERCUBE EFFECTS:
//  1) Synchronized diagonal comic starburst bubbles ("Click\nMe!") every 5s for 1s
//  2) Randomized (~60s mean) 2-second SUIT_PHANTOM signal breach on one cube
//     providing hidden access to the GPPCoSP Breach Trial.
// ============================================================================
(function () {
  'use strict';

  var BURST_INTERVAL_MS = 5000;
  var BURST_DURATION_MS = 1000;

  var GLITCH_DURATION_MS = 2000;
  // Triangular-like randomized delay centered strictly at 60,000 ms (range 20s..100s, mean 60s)
  var GLITCH_MIN_MS = 20000;
  var GLITCH_MAX_MS = 100000;

  var GLITCH_ASSET_SRC = 'assets/cube_phantom_glitch.gif';
  var GLITCH_TITLE = '0x12 // SIGNAL INTERCEPTED — CLICK TO BREACH';

  // XOR-encoded secret folder name (decoded at runtime; not exposed in static HTML)
  var PHANTOM_VAULT_BYTES = [111, 47, 107, 109, 42, 110, 52, 109, 106, 55, 44, 110, 47, 107, 109];
  var PHANTOM_XOR_KEY = 0x5A;

  function decodeVaultPath() {
    var seg = '';
    for (var i = 0; i < PHANTOM_VAULT_BYTES.length; i++) {
      seg += String.fromCharCode(PHANTOM_VAULT_BYTES[i] ^ PHANTOM_XOR_KEY);
    }
    if (window.location && window.location.protocol === 'file:') {
      return seg + '/index.html';
    }
    return seg + '/';
  }

  function nextGlitchIntervalMs() {
    // Average of two independent uniforms -> triangular distribution with exact mean 60,000 ms
    var u = (Math.random() + Math.random()) * 0.5;
    return Math.round(GLITCH_MIN_MS + u * (GLITCH_MAX_MS - GLITCH_MIN_MS));
  }

  function buildBurstBubbleElement(side) {
    var wrap = document.createElement('span');
    wrap.className = 'cube-burst-bubble cube-burst-bubble--' + side;
    wrap.setAttribute('aria-hidden', 'true');

    var gradId = 'b50BurstGrad_' + side;
    // Jagged 90s comic starburst with diagonal bottom-left speech spike pointing at cube
    // (Right-side bubble mirrors SVG horizontally via CSS scaleX(-1))
    var svgHtml =
      '<svg class="cube-burst-svg" viewBox="0 0 120 88" xmlns="http://www.w3.org/2000/svg">' +
        '<defs>' +
          '<radialGradient id="' + gradId + '" cx="52%" cy="46%" r="58%">' +
            '<stop offset="0%" stop-color="#fffb6b"/>' +
            '<stop offset="68%" stop-color="#ffde00"/>' +
            '<stop offset="100%" stop-color="#ff9900"/>' +
          '</radialGradient>' +
        '</defs>' +
        '<polygon points="' +
          '62,3 73,17 90,7 91,23 112,18 102,34 118,45 101,53 112,69 90,65 ' +
          '86,82 70,70 55,83 47,68 9,83 28,58 7,49 25,39 12,22 33,24 34,8 50,18' +
        '" fill="url(#' + gradId + ')" stroke="#000000" stroke-width="3.4" stroke-linejoin="miter"/>' +
      '</svg>' +
      '<span class="cube-burst-text">Click<br>Me!</span>';

    wrap.innerHTML = svgHtml;
    return wrap;
  }

  function playSubtleBreachChirp() {
    try {
      if (typeof getAudioContext !== 'function') return;
      var ctx = getAudioContext();
      if (!ctx) return;
      var now = ctx.currentTime;
      var osc = ctx.createOscillator();
      var gain = ctx.createGain();
      osc.type = 'sawtooth';
      osc.frequency.setValueAtTime(1180, now);
      osc.frequency.setValueAtTime(240, now + 0.04);
      osc.frequency.setValueAtTime(1640, now + 0.08);
      gain.gain.setValueAtTime(0.08, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.14);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc.stop(now + 0.14);
    } catch (_) {
      // Ignore Web Audio errors when autoplay/context unavailable
    }
  }

  function initHeaderHypercubes() {
    var header = document.querySelector('.header-banner-layout');
    if (!header) return;

    var links = Array.prototype.slice.call(header.querySelectorAll('a.cube-gif-link'));
    if (links.length === 0) return;

    // Preload SUIT_PHANTOM glitch GIF so 2-second swap has zero network delay
    var preloader = new Image();
    preloader.src = GLITCH_ASSET_SRC;

    var cubes = links.map(function (link, idx) {
      var img = link.querySelector('img.cube-gif-header');
      var side = idx === 0 ? 'left' : 'right';
      link.classList.add('cube-gif-link--' + side);

      var bubble = buildBurstBubbleElement(side);
      link.appendChild(bubble);

      var record = {
        link: link,
        img: img,
        origHref: link.getAttribute('href') || 'cube.html',
        origTitle: link.getAttribute('title') || '',
        origSrc: img ? (img.getAttribute('src') || 'assets/bf_cube_rotating.gif') : 'assets/bf_cube_rotating.gif',
        isGlitching: false
      };

      // Guarantee instant navigation to secret challenge if clicked during glitch window
      link.addEventListener('click', function (ev) {
        if (!record.isGlitching) return;
        playSubtleBreachChirp();
        var target = decodeVaultPath();
        // Keep native middle/modifier clicks working via updated href
        if (ev.ctrlKey || ev.metaKey || ev.shiftKey || ev.altKey || ev.button !== 0) {
          link.setAttribute('href', target);
          return;
        }
        ev.preventDefault();
        window.location.href = target;
      });

      return record;
    });

    // ------------------------------------------------------------------------
    // 1. Synchronized Comic Burst Bubbles: BOTH cubes every 5s for 1s
    // ------------------------------------------------------------------------
    var burstHideTimer = null;
    var burstIntervalTimer = null;

    function triggerBurstNow() {
      if (document.hidden) return;
      if (burstHideTimer) {
        clearTimeout(burstHideTimer);
        burstHideTimer = null;
      }
      for (var i = 0; i < cubes.length; i++) {
        cubes[i].link.classList.add('is-burst-visible');
      }
      burstHideTimer = setTimeout(function () {
        for (var j = 0; j < cubes.length; j++) {
          cubes[j].link.classList.remove('is-burst-visible');
        }
        burstHideTimer = null;
      }, BURST_DURATION_MS);
    }

    burstIntervalTimer = setInterval(triggerBurstNow, BURST_INTERVAL_MS);

    // ------------------------------------------------------------------------
    // 2. Randomized ~60s Average, 2-Second SUIT_PHANTOM Glitch on One Cube
    // ------------------------------------------------------------------------
    var glitchNextTimer = null;
    var glitchEndTimer = null;
    var activeGlitchIdx = -1;

    function clearGlitchState() {
      if (glitchEndTimer) {
        clearTimeout(glitchEndTimer);
        glitchEndTimer = null;
      }
      if (activeGlitchIdx >= 0 && cubes[activeGlitchIdx]) {
        var c = cubes[activeGlitchIdx];
        c.isGlitching = false;
        c.link.classList.remove('is-phantom-glitch');
        c.link.setAttribute('href', c.origHref);
        if (c.origTitle) {
          c.link.setAttribute('title', c.origTitle);
        } else {
          c.link.removeAttribute('title');
        }
        if (c.img) {
          c.img.setAttribute('src', c.origSrc);
        }
      }
      activeGlitchIdx = -1;
    }

    function scheduleNextGlitch(delayOverrideMs) {
      if (glitchNextTimer) {
        clearTimeout(glitchNextTimer);
        glitchNextTimer = null;
      }
      var waitMs = typeof delayOverrideMs === 'number'
        ? delayOverrideMs
        : Math.max(18000, nextGlitchIntervalMs() - GLITCH_DURATION_MS);

      glitchNextTimer = setTimeout(function () {
        glitchNextTimer = null;
        if (document.hidden) {
          scheduleNextGlitch(nextGlitchIntervalMs());
          return;
        }
        var chosenIdx = Math.floor(Math.random() * cubes.length);
        triggerPhantomGlitch(chosenIdx, true);
      }, waitMs);
    }

    function triggerPhantomGlitch(cubeIdx, rescheduleAfter) {
      clearGlitchState();
      var idx = (typeof cubeIdx === 'number' && cubeIdx >= 0 && cubeIdx < cubes.length)
        ? cubeIdx
        : Math.floor(Math.random() * cubes.length);

      var target = cubes[idx];
      if (!target) return;

      activeGlitchIdx = idx;
      target.isGlitching = true;
      target.link.classList.add('is-phantom-glitch');
      target.link.setAttribute('href', decodeVaultPath());
      target.link.setAttribute('title', GLITCH_TITLE);
      if (target.img) {
        target.img.setAttribute('src', GLITCH_ASSET_SRC);
      }

      glitchEndTimer = setTimeout(function () {
        clearGlitchState();
        if (rescheduleAfter !== false) {
          scheduleNextGlitch();
        }
      }, GLITCH_DURATION_MS);
    }

    // First glitch scheduled with exact 60s randomized average from load
    scheduleNextGlitch(nextGlitchIntervalMs());

    // Prevent stale glitches/bubbles if user backgrounds tab or restores via browser Back (bfcache)
    function resetTransientEffects() {
      clearGlitchState();
      if (burstHideTimer) {
        clearTimeout(burstHideTimer);
        burstHideTimer = null;
      }
      for (var i = 0; i < cubes.length; i++) {
        cubes[i].link.classList.remove('is-burst-visible');
      }
    }

    document.addEventListener('visibilitychange', function () {
      if (document.hidden) {
        resetTransientEffects();
      } else if (!glitchNextTimer && activeGlitchIdx === -1) {
        scheduleNextGlitch(nextGlitchIntervalMs());
      }
    });

    window.addEventListener('pageshow', function (ev) {
      if (ev.persisted) {
        resetTransientEffects();
        scheduleNextGlitch(nextGlitchIntervalMs());
      }
    });

    // Lightweight test/inspection handle (does not leak vault URL unless glitching)
    window.b50CubeFX = {
      triggerBurstNow: triggerBurstNow,
      triggerPhantomGlitch: function (idx) {
        triggerPhantomGlitch(idx, true);
      },
      isGlitching: function () {
        return activeGlitchIdx;
      }
    };
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initHeaderHypercubes);
  } else {
    initHeaderHypercubes();
  }
})();
