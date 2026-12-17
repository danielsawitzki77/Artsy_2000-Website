/* ==========================================================================
   ARTSY_2000 — REC ROOM CONCEPT ART DIRECT POPUP VIEWER
   Opens an enlarged download lightbox ONLY when linked directly from the
   in-game Rec Room Art Wall via ?wallpaper=<id> (or #wallpaper=<id>).
   The public wallpaper ZIP and 3x3 expandable browser grid have been removed.
   ========================================================================== */
(function () {
  "use strict";

  const WALLPAPERS = Array.isArray(window.ARTSY_WALLPAPERS)
    ? window.ARTSY_WALLPAPERS
    : [];
  const SIZES = Array.isArray(window.ARTSY_WALLPAPER_SIZES)
    ? window.ARTSY_WALLPAPER_SIZES
    : [
        { key: "1920x1200", label: "1920×1200", tag: "16:10 Desktop" },
        { key: "2560x1440", label: "2560×1440", tag: "QHD 1440p" },
        { key: "3840x2160", label: "3840×2160", tag: "4K UHD" },
        { key: "3440x1440", label: "3440×1440", tag: "21:9 Ultrawide" },
      ];

  const BASE_PATH = "press/media/wallpapers/";
  let activeIndex = -1;

  function playUiClick() {
    if (typeof window.playClickSound === "function") {
      try {
        window.playClickSound();
      } catch (_) {}
    }
  }

  function injectStyles() {
    if (document.getElementById("b50WpPopupStyles")) return;
    const style = document.createElement("style");
    style.id = "b50WpPopupStyles";
    style.textContent = `
      /* Enlarged Direct Concept Art Lightbox */
      .b50-wp-lightbox-backdrop {
        position: fixed;
        inset: 0;
        z-index: 99999;
        background: rgba(4, 9, 18, 0.88);
        display: none;
        align-items: center;
        justify-content: center;
        padding: 18px;
      }
      .b50-wp-lightbox-backdrop.open {
        display: flex;
      }
      .b50-wp-lightbox {
        width: min(920px, 96vw);
        max-height: 94vh;
        overflow-y: auto;
        background: #c0c0c0;
        border: 3px outset #ffffff;
        box-shadow: 0 22px 60px rgba(0, 0, 0, 0.85);
        font-family: "MS Sans Serif", Tahoma, Arial, sans-serif;
        color: #111;
      }
      .b50-wp-lb-titlebar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        background: linear-gradient(90deg, #000080, #1084d0);
        color: #fff;
        padding: 5px 8px;
        font-size: 12px;
        font-weight: 700;
      }
      .b50-wp-lb-close {
        background: #c0c0c0;
        border: 2px outset #ffffff;
        color: #000;
        font-weight: 900;
        font-size: 12px;
        width: 24px;
        height: 22px;
        cursor: pointer;
        line-height: 1;
      }
      .b50-wp-lb-close:active {
        border-style: inset;
      }
      .b50-wp-lb-body {
        padding: 12px;
        display: flex;
        flex-direction: column;
        gap: 10px;
      }
      .b50-wp-lb-stage {
        position: relative;
        background: #050a14;
        border: 2px inset #808080;
        padding: 6px;
        display: flex;
        align-items: center;
        justify-content: center;
        min-height: 220px;
      }
      .b50-wp-lb-stage img {
        max-width: 100%;
        max-height: 58vh;
        width: auto;
        height: auto;
        display: block;
        object-fit: contain;
      }
      .b50-wp-lb-meta {
        display: flex;
        flex-wrap: wrap;
        align-items: baseline;
        justify-content: space-between;
        gap: 6px 12px;
        background: #e8ecf4;
        border: 1px inset #808080;
        padding: 8px 10px;
      }
      .b50-wp-lb-name {
        font-size: 15px;
        font-weight: 900;
        color: #0b2458;
      }
      .b50-wp-lb-cat {
        font-size: 11px;
        font-weight: 700;
        color: #7c4a00;
        text-transform: uppercase;
      }
      .b50-wp-lb-desc {
        width: 100%;
        font-size: 12px;
        color: #243248;
        margin: 2px 0 0 0;
        line-height: 1.4;
      }
      .b50-wp-lb-dl-title {
        font-size: 11px;
        font-weight: 900;
        letter-spacing: 0.05em;
        color: #1c2d4d;
        text-transform: uppercase;
      }
      .b50-wp-lb-dl-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 8px;
      }
      @media (max-width: 680px) {
        .b50-wp-lb-dl-grid {
          grid-template-columns: repeat(2, minmax(0, 1fr));
        }
      }
      .b50-wp-dl-btn {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 2px;
        padding: 8px 6px;
        text-decoration: none;
        background: linear-gradient(180deg, #ffe36e 0%, #f5b400 100%);
        color: #161000;
        border: 2px outset #fff7c2;
        font-weight: 900;
        text-align: center;
        box-shadow: 0 2px 0 rgba(0, 0, 0, 0.25);
        transition: filter 0.12s ease, transform 0.12s ease;
      }
      .b50-wp-dl-btn:hover {
        filter: brightness(1.07);
        transform: translateY(-1px);
      }
      .b50-wp-dl-btn:active {
        border-style: inset;
        transform: translateY(0);
      }
      .b50-wp-dl-res {
        font-size: 13px;
        line-height: 1.1;
      }
      .b50-wp-dl-tag {
        font-size: 10px;
        font-weight: 700;
        color: #4d3200;
      }
      .b50-wp-lb-footer {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        flex-wrap: wrap;
        font-size: 11px;
        color: #333;
      }
    `;
    document.head.appendChild(style);
  }

  function ensureLightbox() {
    let backdrop = document.getElementById("b50WpLightboxBackdrop");
    if (backdrop) return backdrop;

    backdrop = document.createElement("div");
    backdrop.id = "b50WpLightboxBackdrop";
    backdrop.className = "b50-wp-lightbox-backdrop";
    backdrop.setAttribute("aria-hidden", "true");
    backdrop.innerHTML = `
      <div class="b50-wp-lightbox" role="dialog" aria-modal="true" aria-labelledby="b50WpLbTitlebarText">
        <div class="b50-wp-lb-titlebar">
          <span id="b50WpLbTitlebarText">&#128444; C:\\B50\\REC_ROOM\\CONCEPT_ART_VIEWER.EXE</span>
          <button type="button" class="b50-wp-lb-close" id="b50WpLbCloseBtn" aria-label="Close concept art viewer" title="Close (Esc)">X</button>
        </div>
        <div class="b50-wp-lb-body">
          <div class="b50-wp-lb-stage">
            <img id="b50WpLbImg" src="" alt="">
          </div>
          <div class="b50-wp-lb-meta">
            <div class="b50-wp-lb-name" id="b50WpLbName"></div>
            <div class="b50-wp-lb-cat" id="b50WpLbCat"></div>
            <p class="b50-wp-lb-desc" id="b50WpLbDesc"></p>
          </div>
          <div class="b50-wp-lb-dl-title">&#8595; Download Full-Resolution JPG (Zero Watermarks &middot; Subject 13 Archive):</div>
          <div class="b50-wp-lb-dl-grid" id="b50WpLbDlGrid"></div>
          <div class="b50-wp-lb-footer">
            <span id="b50WpLbCounter"></span>
            <span>ESC to close</span>
          </div>
        </div>
      </div>
    `;
    document.body.appendChild(backdrop);

    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) closeLightbox();
    });
    document.getElementById("b50WpLbCloseBtn").addEventListener("click", () => {
      playUiClick();
      closeLightbox();
    });

    document.addEventListener("keydown", (e) => {
      if (!backdrop.classList.contains("open")) return;
      if (e.key === "Escape") {
        e.preventDefault();
        closeLightbox();
      }
    });

    return backdrop;
  }

  function renderLightboxItem(index) {
    if (!WALLPAPERS.length) return;
    activeIndex = ((index % WALLPAPERS.length) + WALLPAPERS.length) % WALLPAPERS.length;
    const wp = WALLPAPERS[activeIndex];

    const img = document.getElementById("b50WpLbImg");
    const nameEl = document.getElementById("b50WpLbName");
    const catEl = document.getElementById("b50WpLbCat");
    const descEl = document.getElementById("b50WpLbDesc");
    const counterEl = document.getElementById("b50WpLbCounter");
    const titleEl = document.getElementById("b50WpLbTitlebarText");
    const dlGrid = document.getElementById("b50WpLbDlGrid");

    const previewSrc = BASE_PATH + "1920x1200/" + wp.slug + "_1920x1200.jpg";
    if (img) {
      img.src = previewSrc;
      img.alt = wp.title + " — Subject 13 Concept Art";
    }
    if (titleEl) {
      titleEl.innerHTML = `&#128444; C:\\B50\\REC_ROOM\\${wp.slug.toUpperCase()}.JPG`;
    }
    if (nameEl) nameEl.textContent = wp.title + " (Subject 13)";
    if (catEl) catEl.textContent = wp.category;
    if (descEl) descEl.textContent = wp.desc;
    if (counterEl) {
      counterEl.textContent = `Rec Room Gallery Archive // Piece #${String(wp.id).padStart(2, "0")}`;
    }

    if (dlGrid) {
      dlGrid.innerHTML = "";
      SIZES.forEach((sz) => {
        const filePath = `${BASE_PATH}${sz.key}/${wp.slug}_${sz.key}.jpg`;
        const dlName = `Artsy_2000_${wp.slug}_${sz.key}.jpg`;
        const a = document.createElement("a");
        a.className = "b50-wp-dl-btn";
        a.href = filePath;
        a.download = dlName;
        a.innerHTML = `
          <span class="b50-wp-dl-res">&#8595; ${sz.label}</span>
          <span class="b50-wp-dl-tag">${sz.tag}</span>
        `;
        a.addEventListener("click", () => playUiClick());
        dlGrid.appendChild(a);
      });
    }
  }

  function openLightbox(index) {
    const backdrop = ensureLightbox();
    renderLightboxItem(index);
    backdrop.classList.add("open");
    backdrop.setAttribute("aria-hidden", "false");
  }

  function closeLightbox() {
    const backdrop = document.getElementById("b50WpLightboxBackdrop");
    if (!backdrop) return;
    backdrop.classList.remove("open");
    backdrop.setAttribute("aria-hidden", "true");
  }

  function tryOpenDeepLinkedWallpaper() {
    if (!WALLPAPERS.length) return;
    let queryVal = "";
    try {
      const params = new URLSearchParams(window.location.search || "");
      queryVal = (params.get("wallpaper") || "").trim();
    } catch (_) {}
    if (!queryVal && window.location.hash) {
      const hm = window.location.hash.match(/wallpaper=([^&]+)/i);
      if (hm) queryVal = decodeURIComponent(hm[1]).trim();
    }
    if (!queryVal) return;

    const lower = queryVal.toLowerCase();
    const numeric = parseInt(queryVal, 10);
    let idx = WALLPAPERS.findIndex(
      (wp) =>
        (!isNaN(numeric) && wp.id === numeric) ||
        (wp.slug && wp.slug.toLowerCase() === lower)
    );
    if (idx < 0 && lower === "latest") idx = WALLPAPERS.length - 1;
    if (idx >= 0) {
      openLightbox(idx);
    }
  }

  function init() {
    if (!WALLPAPERS.length) return;
    injectStyles();
    tryOpenDeepLinkedWallpaper();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
