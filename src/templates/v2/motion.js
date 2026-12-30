/* ============================================================================
   GRE-Vocab-Shorts (Universal Vocab) — Global v2 Motion Runtime (Deterministic GSAP)
   Zero Math.random() / Date.now() — safe for Puppeteer frame-by-frame seek.
   Provides:
     - 100% SVG-only full-canvas hero stage (no external PNGs / card boxes)
     - Seeded drifting starfield/particles + breathing halo + orbital rings
     - Continuous looping live animations (never freeze after 1-2s entrance!)
     - Subtle camera drift/scale across full scene duration
     - Accurate element-anchored dashed connector lines (no hardcoded coords)
     - Live Whisper word-by-word captions from vocab/<LETTER>/sound/<word>.sync.json
     - Automatic text-overflow guard (window.fitText)
   ============================================================================ */

(function () {
  "use strict";

  // Seeded Mulberry32 PRNG for deterministic star/particle placement
  function createRng(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function hashString(str) {
    let h = 2166136261;
    const s = String(str || "hf-v2");
    for (let i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  // --------------------------------------------------------------------------
  // 1. Ambient Layer (Drifting Stars/Dust, Breathing Halo, Orbital Rings)
  // --------------------------------------------------------------------------
  function buildAmbientLayer(stage, tl, duration, seedStr, opts) {
    const options = opts || {};
    const count = options.starCount || 64;
    const rng = createRng(hashString(seedStr));

    let starfield = stage.querySelector(".starfield");
    if (!starfield) {
      starfield = document.createElement("div");
      starfield.className = "starfield";
      stage.insertBefore(starfield, stage.firstChild ? stage.firstChild.nextSibling : null);
    }

    if (!starfield.dataset.seeded) {
      starfield.dataset.seeded = "1";
      for (let i = 0; i < count; i++) {
        const x = rng() * 1080;
        const y = rng() * 1920;
        const isPlus = i % 10 === 0;
        const driftX = (rng() - 0.5) * 90;
        const driftY = -48 - rng() * 110;
        const baseAlpha = 0.25 + rng() * 0.55;
        const period = Math.max(1.6, Math.min(duration, 2.0 + rng() * 2.6));
        const repeats = Math.max(1, Math.ceil(duration / period));

        const el = document.createElement("span");
        if (isPlus) {
          const size = 12 + Math.round(rng() * 10);
          el.className = "star-plus";
          el.style.left = x.toFixed(1) + "px";
          el.style.top = y.toFixed(1) + "px";
          el.style.width = size + "px";
          el.style.height = size + "px";
          el.style.opacity = baseAlpha.toFixed(2);
          el.innerHTML =
            '<svg viewBox="0 0 24 24" width="' + size + '" height="' + size + '" fill="none">' +
            '<path d="M12 1v22M1 12h22" stroke="#E2F4F8" stroke-width="2.4" stroke-linecap="round"/></svg>';
        } else {
          const size = 2.5 + rng() * 5.0;
          el.className = "star-dot";
          el.style.left = x.toFixed(1) + "px";
          el.style.top = y.toFixed(1) + "px";
          el.style.width = size.toFixed(1) + "px";
          el.style.height = size.toFixed(1) + "px";
          el.style.opacity = baseAlpha.toFixed(2);
          if (i % 7 === 0) el.style.background = "var(--gold, #FACC15)";
          else if (i % 5 === 0) el.style.background = "var(--cyan, #7DD3FC)";
          else if (i % 11 === 0) el.style.background = "var(--coral, #FF6B57)";
        }
        starfield.appendChild(el);

        // Continuous drift across the FULL scene duration
        tl.to(el, { x: driftX, y: driftY, duration: duration, ease: "none" }, 0);
        // Continuous twinkle
        tl.fromTo(
          el,
          { opacity: baseAlpha * 0.35 },
          {
            opacity: Math.min(1, baseAlpha * 1.25),
            duration: period / 2,
            yoyo: true,
            repeat: repeats * 2,
            ease: "sine.inOut",
          },
          rng() * 0.5
        );
      }
    }

    // Breathing radial halo centered behind the hero stage (y: 50%)
    const halo = stage.querySelector(".ambient-halo");
    if (halo) {
      const pulseDur = 3.2;
      const reps = Math.max(1, Math.ceil(duration / pulseDur));
      tl.fromTo(
        halo,
        { scale: 0.92, opacity: 0.68 },
        {
          scale: 1.12,
          opacity: 1,
          duration: pulseDur / 2,
          yoyo: true,
          repeat: reps * 2,
          ease: "sine.inOut",
        },
        0
      );
    }

    // Continuously rotating concentric orbital rings (scaled to duration so motion never stalls)
    const ringGroup = stage.querySelector(".concentric-rings .rings-spin");
    if (ringGroup) {
      const degPerSec = options.ringDegPerSec != null ? options.ringDegPerSec : 4.5;
      const totalRot = options.ringRotation != null ? options.ringRotation : degPerSec * duration;
      tl.to(
        ringGroup,
        {
          rotation: totalRot,
          duration: duration,
          ease: "none",
          transformOrigin: "540px 960px",
        },
        0
      );
    }

    // Subtle continuous camera drift / breathing scale on hero stage so nothing freezes
    const cam = stage.querySelector(".hero-camera") || stage.querySelector(".hero-stage");
    if (cam && options.cameraDrift !== false) {
      const driftDur = Math.min(duration, 6.0);
      const driftReps = Math.max(1, Math.ceil(duration / driftDur));
      tl.fromTo(
        cam,
        { scale: 0.985, y: 6 },
        {
          scale: 1.028,
          y: -8,
          duration: driftDur / 2,
          yoyo: true,
          repeat: driftReps * 2,
          ease: "sine.inOut",
        },
        0
      );
    }
  }

  // --------------------------------------------------------------------------
  // 2. Continuous Live Animation Helpers (Loop Across Full Scene Duration)
  // --------------------------------------------------------------------------
  function repeatCount(duration, period) {
    return Math.max(1, Math.ceil(duration / Math.max(0.25, period))) * 2;
  }

  window.hfAmbient = {
    float: function (tl, target, duration, amp, period, startAt) {
      const p = period || 3.0;
      tl.to(target, {
        y: amp != null ? amp : -14,
        duration: p / 2,
        yoyo: true,
        repeat: repeatCount(duration, p),
        ease: "sine.inOut",
      }, startAt || 0);
    },
    sway: function (tl, target, duration, deg, period, origin) {
      const p = period || 2.8;
      tl.fromTo(
        target,
        { rotation: -(deg != null ? deg : 6) },
        {
          rotation: deg != null ? deg : 6,
          duration: p / 2,
          yoyo: true,
          repeat: repeatCount(duration, p),
          ease: "sine.inOut",
          transformOrigin: origin || "bottom center",
        },
        0
      );
    },
    slide: function (tl, target, duration, dx, dy, period) {
      const p = period || 2.4;
      tl.to(target, {
        x: dx != null ? dx : 22,
        y: dy != null ? dy : 0,
        duration: p / 2,
        yoyo: true,
        repeat: repeatCount(duration, p),
        ease: "sine.inOut",
      }, 0);
    },
    rotate: function (tl, target, duration, deg, origin) {
      tl.to(target, {
        rotation: deg != null ? deg : 12 * duration,
        duration: duration,
        ease: "none",
        transformOrigin: origin || "center center",
      }, 0);
    },
    pulse: function (tl, target, duration, scaleMax, period, origin) {
      const p = period || 2.4;
      tl.to(target, {
        scale: scaleMax || 1.07,
        duration: p / 2,
        yoyo: true,
        repeat: repeatCount(duration, p),
        ease: "sine.inOut",
        transformOrigin: origin || "center center",
      }, 0);
    },
    strokeDash: function (tl, pathEl, duration, dashShift) {
      if (!pathEl) return;
      tl.fromTo(
        pathEl,
        { strokeDashoffset: 0 },
        {
          strokeDashoffset: dashShift != null ? dashShift : -duration * 36,
          duration: duration,
          ease: "none",
        },
        0
      );
    },
    meterFill: function (tl, target, targetRatio, startAt, dur) {
      tl.fromTo(
        target,
        { scaleX: 0 },
        { scaleX: targetRatio != null ? targetRatio : 1, duration: dur || 1.4, ease: "power2.out" },
        startAt != null ? startAt : 0.4
      );
    },
    drawLine: function (tl, pathEl, startAt, dur) {
      if (!pathEl) return;
      const len = typeof pathEl.getTotalLength === "function" ? pathEl.getTotalLength() : 260;
      pathEl.style.strokeDasharray = pathEl.getAttribute("data-dash") || "10 10";
      tl.fromTo(
        pathEl,
        { opacity: 0, strokeDashoffset: len * 0.4 },
        { opacity: 1, strokeDashoffset: 0, duration: dur || 0.55, ease: "power2.out" },
        startAt != null ? startAt : 0.4
      );
    },
  };

  // --------------------------------------------------------------------------
  // 3. Accurate Element-Anchored Connector Lines (No Hardcoded Coordinates)
  // --------------------------------------------------------------------------
  function rectInStage(el, stage) {
    const s = stage.getBoundingClientRect();
    const r = el.getBoundingClientRect();
    return {
      left: r.left - s.left,
      right: r.right - s.left,
      top: r.top - s.top,
      bottom: r.bottom - s.top,
      cx: r.left - s.left + r.width / 2,
      cy: r.top - s.top + r.height / 2,
      width: r.width,
      height: r.height,
    };
  }

  window.anchorConnector = function (svgEl, fromEl, toEl, tl, opts) {
    if (!svgEl || !fromEl || !toEl) return null;
    const stage = svgEl.closest(".stage") || document.body;
    const o = opts || {};
    const a = rectInStage(fromEl, stage);
    const b = rectInStage(toEl, stage);

    const pickPoint = (box, other, side) => {
      if (side === "top") return { x: box.cx, y: box.top };
      if (side === "bottom") return { x: box.cx, y: box.bottom };
      if (side === "left") return { x: box.left, y: box.cy };
      if (side === "right") return { x: box.right, y: box.cy };
      if (side === "center") return { x: box.cx, y: box.cy };
      const dx = other.cx - box.cx;
      const dy = other.cy - box.cy;
      if (Math.abs(dx) > Math.abs(dy)) {
        return dx >= 0 ? { x: box.right, y: box.cy } : { x: box.left, y: box.cy };
      }
      return dy >= 0 ? { x: box.cx, y: box.bottom } : { x: box.cx, y: box.top };
    };

    const p1 = pickPoint(a, b, o.fromSide);
    const p2 = pickPoint(b, a, o.toSide);
    const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
    line.setAttribute("x1", p1.x.toFixed(1));
    line.setAttribute("y1", p1.y.toFixed(1));
    line.setAttribute("x2", p2.x.toFixed(1));
    line.setAttribute("y2", p2.y.toFixed(1));
    line.setAttribute("stroke", o.color || "#FACC15");
    line.setAttribute("stroke-width", String(o.strokeWidth || 3.5));
    line.setAttribute("stroke-dasharray", o.dash || "10 10");
    line.setAttribute("stroke-linecap", "round");
    svgEl.appendChild(line);

    if (o.dot !== false) {
      const dot = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      dot.setAttribute("cx", p2.x.toFixed(1));
      dot.setAttribute("cy", p2.y.toFixed(1));
      dot.setAttribute("r", String(o.dotRadius || 6));
      dot.setAttribute("fill", o.color || "#FACC15");
      svgEl.appendChild(dot);
      if (tl) tl.fromTo(dot, { opacity: 0, scale: 0 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(1.8)" }, (o.startAt || 0.6) + 0.25);
    }

    if (tl) {
      tl.fromTo(line, { opacity: 0 }, { opacity: 0.95, duration: 0.45, ease: "power2.out" }, o.startAt || 0.6);
    }
    return line;
  };

  window.renderLoupeConnector = function (svgEl, x1, y1, x2, y2, tl, startAt) {
    if (!svgEl) return;
    // Also support element references: renderLoupeConnector(svgEl, fromEl, toEl, tl, startAt)
    if (x1 && typeof x1 === "object" && x1.getBoundingClientRect && y1 && typeof y1 === "object" && y1.getBoundingClientRect) {
      return window.anchorConnector(svgEl, x1, y1, x2, { color: "#FACC15", strokeWidth: 4, dash: "12 10", startAt: y2 });
    }
    const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
    line.setAttribute("x1", x1);
    line.setAttribute("y1", y1);
    line.setAttribute("x2", x2);
    line.setAttribute("y2", y2);
    line.setAttribute("stroke", "#FACC15");
    line.setAttribute("stroke-width", "4");
    line.setAttribute("stroke-dasharray", "12 10");
    line.setAttribute("stroke-linecap", "round");
    svgEl.appendChild(line);
    if (tl) {
      tl.fromTo(line, { opacity: 0 }, { opacity: 0.95, duration: 0.45, ease: "power2.out" }, startAt || 0.9);
    }
    return line;
  };

  // --------------------------------------------------------------------------
  // 4. Text Overflow Guard (Auto-Shrink Font Size If Content Overflows Box)
  // --------------------------------------------------------------------------
  window.fitText = function (el, opts) {
    if (!el) return;
    const o = opts || {};
    const minPx = o.minSize || 24;
    let size = parseFloat(window.getComputedStyle(el).fontSize) || 40;
    const maxHeight = o.maxHeight || el.clientHeight || 0;
    let guard = 0;
    while (guard++ < 30 && size > minPx) {
      const overflowX = el.scrollWidth > el.clientWidth + 2;
      const overflowY = maxHeight > 0 && el.scrollHeight > maxHeight + 2;
      if (!overflowX && !overflowY) break;
      size -= 2;
      el.style.fontSize = size + "px";
    }
  };

  // --------------------------------------------------------------------------
  // 5. Live Whisper Word-Highlight Captions (Max 2 Short Lines, Gold Active)
  //    Reads real timestamps from mergedCfg.wordTimings OR window.__HF_SCENE_SYNC__.words.
  //    Maps gracefully even when Whisper word count differs from Roman Hinglish caption count.
  // --------------------------------------------------------------------------
  function chunkCaptionWords(words, maxCharsPerChunk, maxWordsPerChunk) {
    const chunks = [];
    let current = [];
    let charLen = 0;

    for (let i = 0; i < words.length; i++) {
      const w = words[i];
      const nextLen = charLen + (current.length ? 1 : 0) + w.length;
      if (
        current.length > 0 &&
        (current.length >= maxWordsPerChunk || nextLen > maxCharsPerChunk)
      ) {
        chunks.push(current);
        current = [w];
        charLen = w.length;
      } else {
        current.push(w);
        charLen = nextLen;
      }
    }
    if (current.length) chunks.push(current);
    return chunks;
  }

  function mapTimingsToCaptionWords(words, rawTimings, safeDur) {
    if (!Array.isArray(rawTimings) || !rawTimings.length) {
      return words.map((_, i) => ({
        start: (i / words.length) * safeDur,
        end: ((i + 1) / words.length) * safeDur,
      }));
    }
    if (rawTimings.length === words.length) {
      return rawTimings.map((t) => ({
        start: Math.max(0, Number(t.start || 0)),
        end: Math.min(safeDur, Math.max(Number(t.start || 0) + 0.05, Number(t.end || 0))),
      }));
    }
    // Proportional index mapping across real Whisper word timestamps
    const n = rawTimings.length;
    return words.map((_, i) => {
      const startIdx = Math.min(n - 1, Math.floor((i / words.length) * n));
      const endIdx = Math.min(n - 1, Math.max(startIdx, Math.floor(((i + 1) / words.length) * n) - 1));
      const s = Math.max(0, Number(rawTimings[startIdx].start || 0));
      const e = Math.min(safeDur, Math.max(s + 0.05, Number(rawTimings[endIdx].end || s + 0.25)));
      return { start: s, end: e };
    });
  }

  window.renderTimedCaptions = function (el, text, duration, tl, wordTimings, opts) {
    if (!el || !text) return;
    const words = String(text).trim().split(/\s+/).filter(Boolean);
    if (!words.length) return;

    const options = opts || {};
    const zone = el.closest(".caption-zone");
    const hasLoupe = zone && zone.classList.contains("with-loupe");
    const maxCharsPerChunk = options.maxCharsPerChunk || (hasLoupe ? 24 : 34);
    const maxWordsPerChunk = options.maxWordsPerChunk || (hasLoupe ? 4 : 6);

    const injected =
      window.__HF_SCENE_SYNC__ && Array.isArray(window.__HF_SCENE_SYNC__.words)
        ? window.__HF_SCENE_SYNC__.words
        : null;
    const effectiveTimings = Array.isArray(wordTimings) && wordTimings.length ? wordTimings : injected;

    const safeDur = Math.max(0.5, duration - 0.1);
    const mapped = mapTimingsToCaptionWords(words, effectiveTimings, safeDur);
    const chunks = chunkCaptionWords(words, maxCharsPerChunk, maxWordsPerChunk);

    el.innerHTML = "";
    let globalIdx = 0;

    const chunkEls = chunks.map((chunkWords) => {
      const wrapper = document.createElement("span");
      wrapper.className = "caption-chunk";
      wrapper.style.display = "none";

      const spans = chunkWords.map((w) => {
        const s = document.createElement("span");
        s.className = "word";
        s.textContent = w;
        wrapper.appendChild(s);

        const idx = globalIdx++;
        return { el: s, start: mapped[idx].start, end: mapped[idx].end };
      });

      el.appendChild(wrapper);
      return {
        wrapper,
        spans,
        start: spans[0].start,
        end: spans[spans.length - 1].end,
      };
    });

    // Show one compact 2-line chunk at a time & highlight active word in gold
    chunkEls.forEach((chunk, cIdx) => {
      tl.set(chunk.wrapper, { display: "inline" }, cIdx === 0 ? 0 : chunk.start);
      if (cIdx < chunkEls.length - 1) {
        tl.set(chunk.wrapper, { display: "none" }, chunkEls[cIdx + 1].start);
      }

      chunk.spans.forEach((item, wIdx) => {
        tl.set(item.el, { className: "word active" }, item.start);
        if (wIdx < chunk.spans.length - 1) {
          tl.set(item.el, { className: "word done" }, item.end);
        }
      });
    });

    // Ensure no chunk exceeds container height
    const baseSize = parseFloat(window.getComputedStyle(el).fontSize) || 64;
    if (words.some((w) => w.length > 16)) {
      el.style.setProperty("--caption-size", Math.max(44, baseSize - 10) + "px");
    }
  };

  // --------------------------------------------------------------------------
  // 6. Primary Scene Registration (compatible with scripts/render.mjs)
  // --------------------------------------------------------------------------
  window.registerScene = function (id, duration, build, opts) {
    const stage = document.querySelector(".stage") || document.body;
    const tl = gsap.timeline({ paused: true });
    const config = opts || {};

    const rawCfg = stage.getAttribute("data-scene-config");
    let mergedCfg = config;
    if (rawCfg) {
      try {
        mergedCfg = Object.assign({}, config, JSON.parse(rawCfg));
      } catch {
        /* ignore malformed inline json */
      }
    }

    // Use real Whisper duration when injected by render.mjs
    const effectiveDuration =
      window.__HF_SCENE_SYNC__ &&
      window.__HF_SCENE_SYNC__.scene &&
      Number.isFinite(window.__HF_SCENE_SYNC__.scene.duration)
        ? window.__HF_SCENE_SYNC__.scene.duration
        : duration;

    // 1) Continuous ambient layer (stars, halo, rings, subtle camera drift)
    buildAmbientLayer(stage, tl, effectiveDuration, id, mergedCfg);

    // 2) Live Whisper word-by-word captions
    const capEl = document.querySelector(".caption-v2");
    if (capEl && capEl.getAttribute("data-caption")) {
      window.renderTimedCaptions(
        capEl,
        capEl.getAttribute("data-caption"),
        effectiveDuration,
        tl,
        mergedCfg.wordTimings,
        mergedCfg.captionOptions
      );
    }

    // 3) Auto-fit hero word badge so long words never clip
    const heroWordEl = document.querySelector(".hero-word");
    if (heroWordEl) window.fitText(heroWordEl, { minSize: 54 });

    // 4) Scene-specific choreography
    if (typeof build === "function") {
      build(tl, {
        stage,
        duration: effectiveDuration,
        config: mergedCfg,
        ambient: window.hfAmbient,
        anchorConnector: window.anchorConnector,
      });
    }

    // 5) Register paused root timeline for Puppeteer / HyperFrames seeking
    window.__timelines = window.__timelines || {};
    window.__timelines[id] = tl;
    tl.seek(0);
  };
})();
