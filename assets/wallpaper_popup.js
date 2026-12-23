/* Buck-Fifty Artsy_2000 Download Popup — Expandable 3x3 Public Wallpaper Browser
   + Enlarged Format Download Modal + Rec Room Art Wall Direct ?wallpaper=<id> Viewer */
(function () {
  "use strict";

  const PAGE_SIZE = 9; // 3 columns x 3 rows per page

  function clickSfx() {
    if (typeof window.playClickSound === "function") {
      try { window.playClickSound(); } catch (_) {}
    }
  }

  function injectStyles() {
    if (document.getElementById("b50WpPopupStyles")) return;
    const style = document.createElement("style");
    style.id = "b50WpPopupStyles";
    style.textContent = `
      /* Allow download popup modal to scroll smoothly when wallpaper rows expand */
      .b50-dl-modal {
        max-height: 92vh;
        display: flex;
        flex-direction: column;
      }
      .b50-dl-modal .b50-share-modal-body {
        overflow-y: auto;
        max-height: calc(92vh - 38px);
      }

      /* Public Wallpaper thumbnail browser inside download gate */
      .b50-wp-browser {
        margin-top: 12px;
        padding-top: 10px;
        border-top: 2px groove #808080;
      }
      .b50-wp-browser-hdr {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        background: #000080;
        color: #ffff00;
        padding: 5px 9px;
        margin-bottom: 8px;
        font-family: 'Courier New', monospace;
        font-size: 11.5px;
        font-weight: bold;
        letter-spacing: 0.4px;
        border: 2px inset #dfdfdf;
      }
      .b50-wp-browser-count {
        color: #80ffff;
        white-space: nowrap;
      }
      .b50-wp-grid {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 8px;
      }
      .b50-wp-thumb-btn {
        display: flex;
        flex-direction: column;
        padding: 3px;
        background: #c0c0c0;
        border-top: 2px solid #ffffff;
        border-left: 2px solid #ffffff;
        border-right: 2px solid #404040;
        border-bottom: 2px solid #404040;
        cursor: pointer;
        text-align: left;
        transition: filter 0.12s ease, transform 0.08s ease;
      }
      .b50-wp-thumb-btn:hover {
        filter: brightness(1.08);
        border-color: #00ffff #005577 #005577 #00ffff;
      }
      .b50-wp-thumb-btn:active {
        border-top-color: #404040;
        border-left-color: #404040;
        border-right-color: #ffffff;
        border-bottom-color: #ffffff;
        transform: translate(1px, 1px);
      }
      .b50-wp-thumb-img-wrap {
        position: relative;
        width: 100%;
        aspect-ratio: 16 / 10;
        background: #080d18;
        overflow: hidden;
        border: 1px solid #182230;
      }
      .b50-wp-thumb-img {
        width: 100%;
        height: 100%;
        object-fit: cover;
        display: block;
      }
      .b50-wp-thumb-num {
        position: absolute;
        top: 3px;
        left: 3px;
        background: rgba(0, 0, 0, 0.78);
        color: #ffff66;
        font-family: 'Courier New', monospace;
        font-size: 10px;
        font-weight: bold;
        padding: 1px 4px;
        border: 1px solid #38d890;
        line-height: 1.2;
      }
      .b50-wp-thumb-caption {
        margin-top: 4px;
        font-family: 'MS Sans Serif', Tahoma, Arial, sans-serif;
        font-size: 10.5px;
        font-weight: bold;
        color: #111111;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        line-height: 1.25;
      }
      .b50-wp-more-btn {
        display: block;
        width: 100%;
        margin-top: 9px;
        padding: 9px 12px;
        background: linear-gradient(180deg, #e6e6e6 0%, #c0c0c0 60%, #a8a8a8 100%);
        color: #000050;
        border-top: 3px solid #ffffff;
        border-left: 3px solid #ffffff;
        border-right: 3px solid #404040;
        border-bottom: 3px solid #404040;
        box-shadow: 2px 2px 0 #000000;
        font-family: 'Courier New', monospace;
        font-size: 13px;
        font-weight: bold;
        letter-spacing: 0.4px;
        cursor: pointer;
        text-align: center;
      }
      .b50-wp-more-btn:hover {
        background: linear-gradient(180deg, #fff6a8 0%, #f0d038 100%);
        color: #1a1100;
      }
      .b50-wp-more-btn:active {
        border-top-color: #404040;
        border-left-color: #404040;
        border-right-color: #ffffff;
        border-bottom-color: #ffffff;
        transform: translate(1px, 1px);
      }
      .b50-wp-more-btn[hidden] {
        display: none;
      }

      /* Top-level Enlarged Wallpaper Preview + Format Download Modal */
      .b50-wp-lightbox-backdrop {
        position: fixed;
        inset: 0;
        background: rgba(0, 4, 12, 0.86);
        z-index: 20050;
        display: none;
        align-items: center;
        justify-content: center;
        padding: 16px;
      }
      .b50-wp-lightbox-backdrop.is-open {
        display: flex;
      }
      .b50-wp-lightbox {
        width: min(960px, 96vw);
        max-height: 94vh;
        background: #c0c0c0;
        border-top: 3px solid #ffffff;
        border-left: 3px solid #ffffff;
        border-right: 3px solid #333333;
        border-bottom: 3px solid #333333;
        box-shadow: 6px 6px 0 rgba(0, 0, 0, 0.85);
        display: flex;
        flex-direction: column;
        color: #000000;
      }
      .b50-wp-lightbox-titlebar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        background: linear-gradient(90deg, #000080 0%, #1084d0 100%);
        color: #ffffff;
        padding: 5px 8px;
        font-family: 'MS Sans Serif', Tahoma, Arial, sans-serif;
        font-size: 13px;
        font-weight: bold;
      }
      .b50-wp-lightbox-close {
        width: 22px;
        height: 22px;
        background: #c0c0c0;
        color: #000000;
        border-top: 2px solid #ffffff;
        border-left: 2px solid #ffffff;
        border-right: 2px solid #404040;
        border-bottom: 2px solid #404040;
        font-weight: bold;
        font-size: 12px;
        line-height: 1;
        cursor: pointer;
        flex-shrink: 0;
      }
      .b50-wp-lightbox-body {
        padding: 10px;
        display: flex;
        flex-direction: column;
        gap: 10px;
        overflow-y: auto;
      }
      .b50-wp-lightbox-stage {
        position: relative;
        background: #050810;
        border: 3px inset #808080;
        display: flex;
        align-items: center;
        justify-content: center;
        min-height: 220px;
        max-height: 66vh;
        overflow: hidden;
      }
      .b50-wp-lightbox-img {
        max-width: 100%;
        max-height: 65vh;
        width: auto;
        height: auto;
        display: block;
      }
      .b50-wp-nav-btn {
        position: absolute;
        top: 50%;
        transform: translateY(-50%);
        width: 34px;
        height: 46px;
        background: rgba(192, 192, 192, 0.90);
        color: #000000;
        border-top: 2px solid #ffffff;
        border-left: 2px solid #ffffff;
        border-right: 2px solid #404040;
        border-bottom: 2px solid #404040;
        font-size: 22px;
        font-weight: bold;
        line-height: 1;
        cursor: pointer;
      }
      .b50-wp-nav-btn:hover { background: #fff05a; }
      .b50-wp-nav-prev { left: 8px; }
      .b50-wp-nav-next { right: 8px; }
      .b50-wp-nav-btn[hidden] { display: none; }

      .b50-wp-dl-bar-label {
        font-family: 'Courier New', monospace;
        font-size: 11.5px;
        font-weight: bold;
        color: #000060;
        text-transform: uppercase;
        margin-bottom: -4px;
      }
      .b50-wp-dl-bar {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 8px;
      }
      .b50-wp-fmt-btn,
      .b50-wp-fmt-btn:visited {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 8px 6px;
        text-decoration: none;
        background: linear-gradient(180deg, #fff05a 0%, #f2be00 60%, #c78d00 100%);
        color: #1a1100 !important;
        border-top: 3px solid #fffbd1;
        border-left: 3px solid #fffbd1;
        border-right: 3px solid #5c3e00;
        border-bottom: 3px solid #5c3e00;
        box-shadow: 2px 2px 0 #000000;
        font-family: 'Courier New', monospace;
        text-align: center;
      }
      .b50-wp-fmt-btn:hover {
        filter: brightness(1.1);
      }
      .b50-wp-fmt-btn:active {
        border-top-color: #5c3e00;
        border-left-color: #5c3e00;
        border-right-color: #fffbd1;
        border-bottom-color: #fffbd1;
        transform: translate(1px, 1px);
      }
      .b50-wp-fmt-res {
        font-size: 12.5px;
        font-weight: bold;
        line-height: 1.25;
      }
      .b50-wp-fmt-size {
        font-size: 10.5px;
        opacity: 0.85;
        margin-top: 2px;
      }

      @media (max-width: 640px) {
        .b50-wp-grid { gap: 6px; }
        .b50-wp-dl-bar { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      }
    `;
    document.head.appendChild(style);
  }

  function initWallpaperPopupBrowser() {
    const manifest = window.B50_WALLPAPERS_MANIFEST;
    if (!manifest) return;

    const publicItems = Array.isArray(manifest.items) ? manifest.items : [];
    const recRoomItems = Array.isArray(manifest.recRoomItems) ? manifest.recRoomItems : [];
    if (!publicItems.length && !recRoomItems.length) return;

    injectStyles();

    // 1. Build Top-Level Enlarged Preview + Per-Format Download Modal (shared by public gallery & Rec Room deep-links)
    let lbBackdrop = document.getElementById("b50WpLightboxBackdrop");
    if (!lbBackdrop) {
      lbBackdrop = document.createElement("div");
      lbBackdrop.id = "b50WpLightboxBackdrop";
      lbBackdrop.className = "b50-wp-lightbox-backdrop";
      lbBackdrop.setAttribute("aria-hidden", "true");
      lbBackdrop.innerHTML = `
        <div class="b50-wp-lightbox" role="dialog" aria-modal="true" aria-labelledby="b50WpLbTitle">
          <div class="b50-wp-lightbox-titlebar">
            <span id="b50WpLbTitle">WALLPAPER PREVIEW</span>
            <button type="button" id="b50WpLbClose" class="b50-wp-lightbox-close" aria-label="Close wallpaper preview" title="Close">X</button>
          </div>
          <div class="b50-wp-lightbox-body">
            <div class="b50-wp-lightbox-stage">
              <button type="button" id="b50WpLbPrev" class="b50-wp-nav-btn b50-wp-nav-prev" aria-label="Previous wallpaper" title="Previous">&lsaquo;</button>
              <img id="b50WpLbImg" class="b50-wp-lightbox-img" src="" alt="">
              <button type="button" id="b50WpLbNext" class="b50-wp-nav-btn b50-wp-nav-next" aria-label="Next wallpaper" title="Next">&rsaquo;</button>
            </div>
            <div id="b50WpLbDlLabel" class="b50-wp-dl-bar-label">&#8595; Download this wallpaper in your display resolution:</div>
            <div id="b50WpLbDlBar" class="b50-wp-dl-bar"></div>
          </div>
        </div>
      `;
      document.body.appendChild(lbBackdrop);
    }

    const lbTitle = document.getElementById("b50WpLbTitle");
    const lbClose = document.getElementById("b50WpLbClose");
    const lbPrev = document.getElementById("b50WpLbPrev");
    const lbNext = document.getElementById("b50WpLbNext");
    const lbImg = document.getElementById("b50WpLbImg");
    const lbDlLabel = document.getElementById("b50WpLbDlLabel");
    const lbDlBar = document.getElementById("b50WpLbDlBar");

    let activeIndex = -1;
    let isRecRoomDirect = false;

    function populateLightbox(item, recRoomMode) {
      isRecRoomDirect = !!recRoomMode;
      lbPrev.hidden = isRecRoomDirect;
      lbNext.hidden = isRecRoomDirect;

      if (isRecRoomDirect) {
        lbTitle.textContent = "C:\\B50\\REC_ROOM\\ART_WALL\\" + item.title.toUpperCase();
        lbDlLabel.innerHTML =
          "&#8595; Rec Room Art Wall Unlock &mdash; Download Full-Resolution JPG:";
      } else {
        lbTitle.textContent =
          "C:\\B50\\WALLPAPERS\\" + item.code + " — " + item.title.toUpperCase();
        lbDlLabel.innerHTML =
          "&#8595; Download this wallpaper in your display resolution:";
      }

      lbImg.src = item.preview;
      lbImg.alt = item.title + " — Artsy_2000 Desktop Wallpaper";
      lbDlBar.innerHTML = "";
      (item.formats || []).forEach((fmt) => {
        const a = document.createElement("a");
        a.className = "b50-wp-fmt-btn";
        a.href = fmt.url;
        a.setAttribute("download", fmt.filename);
        a.innerHTML =
          '<span class="b50-wp-fmt-res">&#8595; ' +
          fmt.label +
          '</span><span class="b50-wp-fmt-size">JPG &middot; ' +
          fmt.sizeLabel +
          "</span>";
        a.addEventListener("click", clickSfx);
        lbDlBar.appendChild(a);
      });
      lbBackdrop.classList.add("is-open");
      lbBackdrop.setAttribute("aria-hidden", "false");
    }

    function openPublicLightbox(idx) {
      if (!publicItems.length) return;
      activeIndex = ((idx % publicItems.length) + publicItems.length) % publicItems.length;
      populateLightbox(publicItems[activeIndex], false);
    }

    function openRecRoomLightbox(item) {
      if (!item) return;
      activeIndex = -1;
      populateLightbox(item, true);
    }

    function closeLightbox(silent) {
      if (!silent) clickSfx();
      lbBackdrop.classList.remove("is-open");
      lbBackdrop.setAttribute("aria-hidden", "true");
    }

    lbClose.addEventListener("click", () => closeLightbox(false));
    lbBackdrop.addEventListener("click", (e) => {
      if (e.target === lbBackdrop) closeLightbox(false);
    });
    lbPrev.addEventListener("click", () => {
      if (isRecRoomDirect) return;
      clickSfx();
      openPublicLightbox(activeIndex - 1);
    });
    lbNext.addEventListener("click", () => {
      if (isRecRoomDirect) return;
      clickSfx();
      openPublicLightbox(activeIndex + 1);
    });

    // Capture-phase keydown so Escape closes ONLY the enlarged wallpaper modal, keeping the download popup open!
    window.addEventListener(
      "keydown",
      (e) => {
        if (!lbBackdrop.classList.contains("is-open")) return;
        if (e.key === "Escape") {
          e.preventDefault();
          e.stopImmediatePropagation();
          closeLightbox(false);
        } else if (!isRecRoomDirect && e.key === "ArrowLeft") {
          e.preventDefault();
          e.stopImmediatePropagation();
          openPublicLightbox(activeIndex - 1);
        } else if (!isRecRoomDirect && e.key === "ArrowRight") {
          e.preventDefault();
          e.stopImmediatePropagation();
          openPublicLightbox(activeIndex + 1);
        }
      },
      true
    );

    // 2. Mount the expandable 3x3 PUBLIC wallpaper browser inside the download popup (excludes gated Rec Room pieces!)
    const zipBtn = document.getElementById("b50WallpapersZipBtn");
    if (zipBtn && publicItems.length && !document.getElementById("b50WpBrowserSection")) {
      const zipLabelEl = zipBtn.querySelector(".b50-dl-wallpapers-label");
      if (zipLabelEl) {
        zipLabelEl.innerHTML =
          "&#9658; FREE DESKTOP WALLPAPERS! (" +
          manifest.themeCount +
          " THEMES &middot; " +
          manifest.zipSizeLabel +
          ") &#9668;";
      }

      const modalBody = zipBtn.parentElement;
      if (modalBody) {
        const section = document.createElement("div");
        section.id = "b50WpBrowserSection";
        section.className = "b50-wp-browser";

        const hdr = document.createElement("div");
        hdr.className = "b50-wp-browser-hdr";
        const hdrTitle = document.createElement("span");
        hdrTitle.textContent = "WALLPAPER GALLERY (CLICK TO ENLARGE & PICK FORMAT)";
        const hdrCount = document.createElement("span");
        hdrCount.className = "b50-wp-browser-count";
        hdr.appendChild(hdrTitle);
        hdr.appendChild(hdrCount);

        const grid = document.createElement("div");
        grid.id = "b50WpThumbGrid";
        grid.className = "b50-wp-grid";

        const moreBtn = document.createElement("button");
        moreBtn.type = "button";
        moreBtn.id = "b50MoreWallpapersBtn";
        moreBtn.className = "b50-wp-more-btn";

        section.appendChild(hdr);
        section.appendChild(grid);
        section.appendChild(moreBtn);
        modalBody.appendChild(section);

        let visibleCount = 0;

        function renderNextPage() {
          const start = visibleCount;
          const end = Math.min(publicItems.length, visibleCount + PAGE_SIZE);
          for (let i = start; i < end; i++) {
            const item = publicItems[i];
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "b50-wp-thumb-btn";
            btn.title = "Inspect & download: " + item.title;
            btn.innerHTML =
              '<div class="b50-wp-thumb-img-wrap">' +
              '<img class="b50-wp-thumb-img" src="' +
              item.thumb +
              '" alt="' +
              item.title.replace(/"/g, "&quot;") +
              '" loading="lazy">' +
              '<span class="b50-wp-thumb-num">' +
              item.code +
              "</span>" +
              "</div>" +
              '<div class="b50-wp-thumb-caption">' +
              item.title +
              "</div>";
            btn.addEventListener("click", () => {
              clickSfx();
              openPublicLightbox(i);
            });
            grid.appendChild(btn);
          }
          visibleCount = end;
          hdrCount.textContent = visibleCount + " / " + publicItems.length;
          const remaining = publicItems.length - visibleCount;
          if (remaining > 0) {
            const nextBatch = Math.min(PAGE_SIZE, remaining);
            moreBtn.hidden = false;
            moreBtn.innerHTML =
              "&#9660; More Wallpapers (+" +
              nextBatch +
              " more &middot; " +
              remaining +
              " left) &#9660;";
          } else {
            moreBtn.hidden = true;
          }
        }

        function resetToFirstPage() {
          closeLightbox(true);
          grid.innerHTML = "";
          visibleCount = 0;
          renderNextPage();
          modalBody.scrollTop = 0;
        }

        moreBtn.addEventListener("click", () => {
          clickSfx();
          renderNextPage();
        });

        // Reset back to the upper 9 wallpapers whenever the download popup closes or reopens
        const dlBackdrop =
          zipBtn.closest("#b50DownloadGateBackdrop") ||
          document.getElementById("b50DownloadGateBackdrop");
        if (dlBackdrop && typeof MutationObserver === "function") {
          let wasOpen =
            dlBackdrop.classList.contains("is-open") &&
            dlBackdrop.getAttribute("aria-hidden") !== "true";
          const obs = new MutationObserver(() => {
            const isOpenNow =
              dlBackdrop.classList.contains("is-open") &&
              dlBackdrop.getAttribute("aria-hidden") !== "true";
            if (isOpenNow !== wasOpen) {
              wasOpen = isOpenNow;
              resetToFirstPage();
            }
          });
          obs.observe(dlBackdrop, {
            attributes: true,
            attributeFilter: ["class", "aria-hidden"],
          });
        }

        // Show initial 3 rows x 3 columns = 9 public wallpaper thumbnails
        renderNextPage();
      }
    }

    // 3. Direct deep-link support: ?wallpaper=<id> (or ?wp=<id> or #wallpaper=<id>)
    // Checks gated Rec Room Art Wall items FIRST so all 12 in-game Art Wall links always resolve
    // directly to the exact unlocked Subject 13 painting with no prev/next navigation leakage!
    try {
      const params = new URLSearchParams(window.location.search || "");
      let wpParam = (params.get("wallpaper") || params.get("wp") || "").trim();
      if (!wpParam && window.location.hash) {
        const hm = window.location.hash.match(/wallpaper=([^&]+)/i);
        if (hm) wpParam = decodeURIComponent(hm[1]).trim();
      }
      if (wpParam) {
        const cleaned = wpParam.replace(/^#/, "");
        const lower = cleaned.toLowerCase();
        const targetId = parseInt(cleaned, 10);

        const recMatch = recRoomItems.find((item) => {
          const itemCode = String(item.code || "").replace(/^#/, "").toLowerCase();
          return (
            (!isNaN(targetId) && item.id === targetId) ||
            itemCode === lower ||
            String(item.slug || "").toLowerCase() === lower ||
            String(item.title || "").toLowerCase() === lower
          );
        });
        if (recMatch) {
          openRecRoomLightbox(recMatch);
        } else {
          const pubIdx = publicItems.findIndex((item) => {
            const itemCode = String(item.code || "").replace(/^#/, "").toLowerCase();
            return (
              (!isNaN(targetId) && item.id === targetId) ||
              itemCode === lower ||
              String(item.slug || "").toLowerCase() === lower ||
              String(item.title || "").toLowerCase() === lower
            );
          });
          if (pubIdx >= 0) {
            openPublicLightbox(pubIdx);
          }
        }
      }
    } catch (_) {}
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initWallpaperPopupBrowser);
  } else {
    initWallpaperPopupBrowser();
  }
})();
