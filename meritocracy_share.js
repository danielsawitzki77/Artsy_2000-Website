/* Buck-Fifty Innovation Labs — Meritocracy Archives Encrypted Share Relay & Certification Card Engine */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.BuckFiftyMeritocracyShare = factory();
  }
}(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  const FORMAT_VERSION_V1 = 1;
  const FORMAT_VERSION_V2 = 2;
  const FORMAT_VERSION = 3;
  const LEGACY_V1_HEADER_BYTES = 31;
  const LEGACY_V2_HEADER_BYTES = 33;
  const FIXED_HEADER_BYTES = 35;
  const MAX_NAME_LEN = 24;
  const PLATFORMS = ['email', 'facebook', 'instagram', 'tiktok'];
  const SHARE_URL = 'https://buckfiftylabs.com/';

  const BADGE_NAMES = [
    'Perma Death',
    'Speed Run',
    'Dog Video Wave',
    'Green CRT',
    'Rotating Cube',
    'Hexagonal Tiles'
  ];

  const TIER_DATA = [
    {
      tier: 0,
      metal: 'Corrugated Tin',
      rankTag: 'CORRUGATED TIN',
      label: 'Too mentally stable to be eligible for surgery',
      badgeFile: 'assets/badges/tier_0.png',
      badgeSubject: 'Beige 2-Drawer Filing Cabinet & Flatline EEG',
      accent: '#b4a58a',
      accentGlow: '#d2c7b2',
      clinicalQuote: 'Dr. Mercer (Research Log): "EEG reads like a beige filing cabinet. Zero actionable trauma logged; recommend immediate demotion back to the typing pool."',
      shortVerdict: 'EEG reads like a beige filing cabinet.'
    },
    {
      tier: 1,
      metal: 'Oxidized Cast Iron',
      rankTag: 'CAST IRON',
      label: 'Dangerously well-adjusted; unfit for lab use',
      badgeFile: 'assets/badges/tier_1.png',
      badgeSubject: 'Rejected Medical Clipboard & Safety Hard Hat',
      accent: '#8a95a5',
      accentGlow: '#b8c4d4',
      clinicalQuote: 'Dr. Brad Vance (Margin Note): "Subject dipped one cautious toe into the apparatus and politely declined brain surgery. Embarrassingly self-preserving."',
      shortVerdict: 'Politely declined voluntary brain surgery.'
    },
    {
      tier: 2,
      metal: 'Bench Pewter',
      rankTag: 'BENCH PEWTER',
      label: 'Still uses common sense; cancel lobotomy prep',
      badgeFile: 'assets/badges/tier_2.png',
      badgeSubject: 'Pneumatic Mail Canister & Green-Bar Printout',
      accent: '#91b4c9',
      accentGlow: '#c0dced',
      clinicalQuote: 'Dr. Mercer (Status Update): "Graduated from \'useless civilian\' to \'mild lab nuisance.\' The EEG finally flickers during mandatory commercials."',
      shortVerdict: 'Mild lab nuisance; EEG flickers during TV ads.'
    },
    {
      tier: 3,
      metal: 'Penny Copper',
      rankTag: 'PENNY COPPER',
      label: 'Mild CRT compliance; issue stale pizza coupon',
      badgeFile: 'assets/badges/tier_3.png',
      badgeSubject: 'Greasy Personal Pan Pepperoni Pizza Coin',
      accent: '#e08952',
      accentGlow: '#ffb380',
      clinicalQuote: 'Buck-Fifty Finance: "Acceptable scanline exposure achieved. Authorize one lukewarm personal pan pizza coupon and $1.50 per diem voucher (non-transferable)."',
      shortVerdict: 'Authorized for one stale personal pan pizza coupon.'
    },
    {
      tier: 4,
      metal: 'Burnished Bronze',
      rankTag: 'BURNISHED BRONZE',
      label: 'Acceptably gullible; book pre-op orientation',
      badgeFile: 'assets/badges/tier_4.png',
      badgeSubject: 'Hypnotic Green Phosphor 1996 CRT Monitor',
      accent: '#d89b48',
      accentGlow: '#ffd185',
      clinicalQuote: 'Dr. Sterling (Pre-Op Intake): "Subject signed the 412-page voluntary liability waiver without squinting once. Book them for Tuesday orientation."',
      shortVerdict: 'Signed the 412-page waiver without blinking.'
    },
    {
      tier: 5,
      metal: 'Surgical Steel',
      rankTag: 'SURGICAL STEEL',
      label: 'Promisingly suggestible; reserve surgical tray',
      badgeFile: 'assets/badges/tier_5.png',
      badgeSubject: 'Stainless Kidney Tray, EEG Electrodes & Scalpel',
      accent: '#8ee4f5',
      accentGlow: '#d6f8ff',
      clinicalQuote: 'Dr. Sterling (Clinical Addendum): "Delightful compliance under 1996 phosphor duress. Boil the chrome electrodes and reserve Surgical Tray #13."',
      shortVerdict: 'Surgical Tray #13 boiled and reserved.'
    },
    {
      tier: 6,
      metal: 'Sterling Silver',
      rankTag: 'STERLING SILVER',
      label: 'Peak obedience reached; pre-chill specimen jar',
      badgeFile: 'assets/badges/tier_6.png',
      badgeSubject: 'Icy Pre-Chilled Laboratory Specimen Jar',
      accent: '#d2e6f5',
      accentGlow: '#ffffff',
      clinicalQuote: 'Triage Officer (Shift Handover): "Obedience telemetry just pinned the needle! Pre-chill the glass specimen jar to 34 degrees Fahrenheit immediately."',
      shortVerdict: 'Specimen jar pre-chilled to lab perfection.'
    },
    {
      tier: 7,
      metal: '18K Rose-Gold Electrum',
      rankTag: 'ROSE-GOLD ELECTRUM',
      label: 'Prime cortex extraction candidate; alert Vance',
      badgeFile: 'assets/badges/tier_7.png',
      badgeSubject: 'Dr. Vance Crimson Hotline Phone & Neon VHS',
      accent: '#f09ba8',
      accentGlow: '#ffd0d8',
      clinicalQuote: 'Emergency Dispatch (Red Hotline): "Wake Dr. Brad Vance from his executive nap — Subject #13 is firing on all retro synapses and ready for VIP intake!"',
      shortVerdict: 'Red hotline ringing — Dr. Brad Vance alerted.'
    },
    {
      tier: 8,
      metal: '24K Bullion Gold',
      rankTag: '24K BULLION GOLD',
      label: 'Cortex extraction worthy; prep gold-plated jar',
      badgeFile: 'assets/badges/tier_8.png',
      badgeSubject: '24K Gold-Plated Crowned Specimen Jar on Velvet',
      accent: '#ffd84a',
      accentGlow: '#fff4a8',
      clinicalQuote: 'Dr. Brad Vance (Executive Directive): "Break out the royal purple velvet cushion and polish the 24K gold-plated specimen jar! This cortex is pure shareholder value."',
      shortVerdict: '24K gold-plated specimen jar polished and waiting.'
    },
    {
      tier: 9,
      metal: 'Prismatic Platinum-Diamond',
      rankTag: 'PLATINUM-DIAMOND',
      label: 'Apex Buck-Fifty neural asset; do not unplug',
      badgeFile: 'assets/badges/tier_9.png',
      badgeSubject: 'Crowned Crystal Brain in Wireframe Mainframe Cube',
      accent: '#66f2ff',
      accentGlow: '#ff70e8',
      clinicalQuote: 'Board Advisory (All Hands): "CRITICAL ASSET ALERT: Subject #13 has achieved total 1996 mainframe symbiosis. Do NOT unplug under penalty of corporate incineration."',
      shortVerdict: 'Total mainframe symbiosis — DO NOT UNPLUG!'
    }
  ];

  // Key unmasking identical to Artsy_2000/app/MeritocracyShareLink.cpp
  const ENC_MASK_SEED = 0x5B01996A;
  const MAC_MASK_SEED = 0x6D455249;
  const ENC_KEY_MASKED = [0x072C4AA7, 0x0EAC0028, 0x53B59288, 0x83CC17EE];
  const MAC_KEY_MASKED = [0x75DBAFD9, 0x8C82765F, 0x1F71AAEA, 0x8F8D07AE];

  function splitMix32Mask(seed, idx) {
    let m = (seed + Math.imul((idx + 1) >>> 0, 0x9E3779B9)) >>> 0;
    m = Math.imul((m ^ (m >>> 16)) >>> 0, 0x7FEB352D) >>> 0;
    m = Math.imul((m ^ (m >>> 15)) >>> 0, 0x846CA68B) >>> 0;
    return (m ^ (m >>> 16)) >>> 0;
  }

  function unmaskKeyBytes(masked, seed) {
    const out = new Uint8Array(16);
    for (let i = 0; i < 4; i++) {
      const word = (masked[i] ^ splitMix32Mask(seed, i)) >>> 0;
      out[i * 4 + 0] = (word >>> 24) & 0xFF;
      out[i * 4 + 1] = (word >>> 16) & 0xFF;
      out[i * 4 + 2] = (word >>> 8) & 0xFF;
      out[i * 4 + 3] = word & 0xFF;
    }
    return out;
  }

  // Synchronous pure-JS SHA-256 (works identically on https://, http://, file://, and Node.js)
  const SHA256_K = new Uint32Array([
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
  ]);

  function rotr(x, n) {
    return ((x >>> n) | (x << (32 - n))) >>> 0;
  }

  function sha256Bytes(data) {
    const len = data.length;
    const rem = (len + 9) % 64;
    const padZeros = rem === 0 ? 0 : 64 - rem;
    const totalLen = len + 1 + padZeros + 8;
    const padded = new Uint8Array(totalLen);
    padded.set(data, 0);
    padded[len] = 0x80;

    const bitLenHi = Math.floor((len * 8) / 0x100000000);
    const bitLenLo = (len * 8) >>> 0;
    padded[totalLen - 8] = (bitLenHi >>> 24) & 0xFF;
    padded[totalLen - 7] = (bitLenHi >>> 16) & 0xFF;
    padded[totalLen - 6] = (bitLenHi >>> 8) & 0xFF;
    padded[totalLen - 5] = bitLenHi & 0xFF;
    padded[totalLen - 4] = (bitLenLo >>> 24) & 0xFF;
    padded[totalLen - 3] = (bitLenLo >>> 16) & 0xFF;
    padded[totalLen - 2] = (bitLenLo >>> 8) & 0xFF;
    padded[totalLen - 1] = bitLenLo & 0xFF;

    let h0 = 0x6a09e667;
    let h1 = 0xbb67ae85;
    let h2 = 0x3c6ef372;
    let h3 = 0xa54ff53a;
    let h4 = 0x510e527f;
    let h5 = 0x9b05688c;
    let h6 = 0x1f83d9ab;
    let h7 = 0x5be0cd19;

    const w = new Uint32Array(64);
    for (let offset = 0; offset < totalLen; offset += 64) {
      for (let i = 0; i < 16; i++) {
        w[i] = (
          (padded[offset + i * 4] << 24) |
          (padded[offset + i * 4 + 1] << 16) |
          (padded[offset + i * 4 + 2] << 8) |
          padded[offset + i * 4 + 3]
        ) >>> 0;
      }
      for (let i = 16; i < 64; i++) {
        const s0 = (rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >>> 3)) >>> 0;
        const s1 = (rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >>> 10)) >>> 0;
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
      }

      let a = h0, b = h1, c = h2, d = h3, e = h4, f = h5, g = h6, hh = h7;
      for (let i = 0; i < 64; i++) {
        const S1 = (rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)) >>> 0;
        const ch = ((e & f) ^ ((~e) & g)) >>> 0;
        const temp1 = (hh + S1 + ch + SHA256_K[i] + w[i]) >>> 0;
        const S0 = (rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)) >>> 0;
        const maj = ((a & b) ^ (a & c) ^ (b & c)) >>> 0;
        const temp2 = (S0 + maj) >>> 0;

        hh = g; g = f; f = e; e = (d + temp1) >>> 0;
        d = c; c = b; b = a; a = (temp1 + temp2) >>> 0;
      }

      h0 = (h0 + a) >>> 0; h1 = (h1 + b) >>> 0; h2 = (h2 + c) >>> 0; h3 = (h3 + d) >>> 0;
      h4 = (h4 + e) >>> 0; h5 = (h5 + f) >>> 0; h6 = (h6 + g) >>> 0; h7 = (h7 + hh) >>> 0;
    }

    const digest = new Uint8Array(32);
    const words = [h0, h1, h2, h3, h4, h5, h6, h7];
    for (let i = 0; i < 8; i++) {
      digest[i * 4 + 0] = (words[i] >>> 24) & 0xFF;
      digest[i * 4 + 1] = (words[i] >>> 16) & 0xFF;
      digest[i * 4 + 2] = (words[i] >>> 8) & 0xFF;
      digest[i * 4 + 3] = words[i] & 0xFF;
    }
    return digest;
  }

  function b64UrlVal(code) {
    if (code >= 65 && code <= 90) return code - 65;
    if (code >= 97 && code <= 122) return 26 + (code - 97);
    if (code >= 48 && code <= 57) return 52 + (code - 48);
    if (code === 45) return 62; // '-'
    if (code === 95) return 63; // '_'
    return -1;
  }

  function base64UrlDecode(token) {
    if (typeof token !== 'string' || token.length === 0 || (token.length % 4) === 1) {
      return null;
    }
    const out = [];
    let i = 0;
    while (i + 4 <= token.length) {
      const a = b64UrlVal(token.charCodeAt(i));
      const b = b64UrlVal(token.charCodeAt(i + 1));
      const c = b64UrlVal(token.charCodeAt(i + 2));
      const d = b64UrlVal(token.charCodeAt(i + 3));
      if (a < 0 || b < 0 || c < 0 || d < 0) return null;
      const v = (a << 18) | (b << 12) | (c << 6) | d;
      out.push((v >>> 16) & 0xFF, (v >>> 8) & 0xFF, v & 0xFF);
      i += 4;
    }
    const rem = token.length - i;
    if (rem === 2) {
      const a = b64UrlVal(token.charCodeAt(i));
      const b = b64UrlVal(token.charCodeAt(i + 1));
      if (a < 0 || b < 0 || (b & 0x0F) !== 0) return null;
      const v = (a << 18) | (b << 12);
      out.push((v >>> 16) & 0xFF);
    } else if (rem === 3) {
      const a = b64UrlVal(token.charCodeAt(i));
      const b = b64UrlVal(token.charCodeAt(i + 1));
      const c = b64UrlVal(token.charCodeAt(i + 2));
      if (a < 0 || b < 0 || c < 0 || (c & 0x03) !== 0) return null;
      const v = (a << 18) | (b << 12) | (c << 6);
      out.push((v >>> 16) & 0xFF, (v >>> 8) & 0xFF);
    }
    return new Uint8Array(out);
  }

  function applySha256Ctr(encKey, nonce, input) {
    const out = new Uint8Array(input.length);
    const ctrInput = new Uint8Array(21);
    ctrInput.set(encKey, 0);
    ctrInput.set(nonce, 16);
    let offset = 0;
    let blk = 0;
    while (offset < input.length) {
      ctrInput[20] = blk & 0xFF;
      blk++;
      const ks = sha256Bytes(ctrInput);
      const chunk = Math.min(32, input.length - offset);
      for (let j = 0; j < chunk; j++) {
        out[offset + j] = input[offset + j] ^ ks[j];
      }
      offset += chunk;
    }
    return out;
  }

  function computeAuthTag(macKey, nonce, cipher) {
    const macBuf = new Uint8Array(20 + cipher.length);
    macBuf.set(macKey, 0);
    macBuf.set(nonce, 16);
    macBuf.set(cipher, 20);
    return sha256Bytes(macBuf).subarray(0, 4);
  }

  function readU16LE(buf, off) {
    return (buf[off] | (buf[off + 1] << 8)) >>> 0;
  }

  function readU32LE(buf, off) {
    return (buf[off] | (buf[off + 1] << 8) | (buf[off + 2] << 16) | (buf[off + 3] << 24)) >>> 0;
  }

  function decodeShareToken(token) {
    const wire = base64UrlDecode(token);
    if (!wire) return null;
    if (wire.length < 4 + LEGACY_V1_HEADER_BYTES + 4 ||
        wire.length > 4 + FIXED_HEADER_BYTES + MAX_NAME_LEN + 4) {
      return null;
    }

    const nonce = wire.subarray(0, 4);
    const cipherLen = wire.length - 8;
    const cipher = wire.subarray(4, 4 + cipherLen);
    const wireTag = wire.subarray(4 + cipherLen, wire.length);

    const encKey = unmaskKeyBytes(ENC_KEY_MASKED, ENC_MASK_SEED);
    const macKey = unmaskKeyBytes(MAC_KEY_MASKED, MAC_MASK_SEED);

    const expectedTag = computeAuthTag(macKey, nonce, cipher);
    let diff = 0;
    for (let i = 0; i < 4; i++) {
      diff |= (wireTag[i] ^ expectedTag[i]);
    }
    if (diff !== 0) return null;

    const plain = applySha256Ctr(encKey, nonce, cipher);
    if (plain.length < LEGACY_V1_HEADER_BYTES) {
      return null;
    }
    const version = plain[0];
    if (version !== FORMAT_VERSION_V1 && version !== FORMAT_VERSION_V2 && version !== FORMAT_VERSION) {
      return null;
    }
    const headerBytes = (version === FORMAT_VERSION)
      ? FIXED_HEADER_BYTES
      : ((version === FORMAT_VERSION_V2) ? LEGACY_V2_HEADER_BYTES : LEGACY_V1_HEADER_BYTES);
    if (plain.length < headerBytes) {
      return null;
    }

    const meta = plain[1];
    const platIdx = meta & 0x03;
    const tier = (meta >>> 2) & 0x0F;
    if (platIdx >= PLATFORMS.length || tier >= TIER_DATA.length) {
      return null;
    }

    const nameLenOffset = headerBytes - 1;
    const nameLen = plain[nameLenOffset];
    if (nameLen > MAX_NAME_LEN || plain.length !== headerBytes + nameLen) {
      return null;
    }

    let playerName = '';
    for (let i = 0; i < nameLen; i++) {
      const ch = plain[headerBytes + i];
      if (ch < 0x20 || ch > 0x7E) return null;
      playerName += String.fromCharCode(ch);
    }
    playerName = playerName.trim() || 'SUBJECT #13';

    const badges = [];
    for (let i = 0; i < 6; i++) {
      badges.push(readU16LE(plain, 12 + i * 2));
    }

    return {
      platform: PLATFORMS[platIdx],
      subjectTier: tier,
      tierInfo: TIER_DATA[tier],
      unlockedAchievements: readU16LE(plain, 2),
      totalAchievements: Math.max(1, readU16LE(plain, 4)),
      highscore: readU32LE(plain, 6),
      playthroughs: readU16LE(plain, 10),
      badges: badges,
      tvAdsEndured: readU16LE(plain, 24),
      tapesListened: readU16LE(plain, 26),
      leakedDossiers: readU16LE(plain, 28),
      bibleQuizzes: (version >= FORMAT_VERSION_V2) ? readU16LE(plain, 30) : 0,
      hackersNailed: (version >= FORMAT_VERSION) ? readU16LE(plain, 32) : 0,
      playerName: playerName
    };
  }

  function extractTokenFromLocation(hashStr, searchStr) {
    const rawHash = (typeof hashStr === 'string' ? hashStr : '').replace(/^#/, '');
    if (rawHash.indexOf('share=') === 0) {
      const token = rawHash.slice(6).split('&')[0].trim();
      if (token) return token;
    }
    const rawSearch = (typeof searchStr === 'string' ? searchStr : '').replace(/^\?/, '');
    if (rawSearch) {
      const parts = rawSearch.split('&');
      for (let i = 0; i < parts.length; i++) {
        const kv = parts[i].split('=');
        if (kv[0] === 'share' && kv[1]) {
          return decodeURIComponent(kv[1]).trim();
        }
      }
    }
    return null;
  }

  function extractCardTokenFromLocation(hashStr, searchStr) {
    const rawHash = (typeof hashStr === 'string' ? hashStr : '').replace(/^#/, '');
    if (rawHash.indexOf('card=') === 0) {
      const token = rawHash.slice(5).split('&')[0].trim();
      if (token) return token;
    }
    const rawSearch = (typeof searchStr === 'string' ? searchStr : '').replace(/^\?/, '');
    if (rawSearch) {
      const parts = rawSearch.split('&');
      for (let i = 0; i < parts.length; i++) {
        const kv = parts[i].split('=');
        if (kv[0] === 'card' && kv[1]) {
          return decodeURIComponent(kv[1]).trim();
        }
      }
    }
    return null;
  }

  function buildPersonalCardUrl(rawToken) {
    const clean = typeof rawToken === 'string' ? rawToken.trim() : '';
    return clean ? (SHARE_URL + '?card=' + encodeURIComponent(clean)) : SHARE_URL;
  }

  function formatNumber(n) {
    return (Number(n) || 0).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  }

  function buildEarnedBadgesList(badges) {
    const earned = [];
    for (let i = 0; i < BADGE_NAMES.length && i < badges.length; i++) {
      const count = badges[i] || 0;
      if (count > 0) {
        earned.push(BADGE_NAMES[i] + (count > 1 ? ' (x' + count + ')' : ''));
      }
    }
    return earned;
  }

  function composeTailoredShare(payload, rawToken) {
    const tierInfo = TIER_DATA[payload.subjectTier] || TIER_DATA[0];
    const name = payload.playerName || 'SUBJECT #13';
    const pct = Math.min(100, Math.round((payload.unlockedAchievements * 100) / Math.max(1, payload.totalAchievements)));
    const scoreStr = formatNumber(payload.highscore);
    const earnedBadges = buildEarnedBadgesList(payload.badges || []);
    const earnedBadgesTotal = (payload.badges || []).reduce((acc, v) => acc + (v > 0 ? 1 : 0), 0);
    const cardUrl = buildPersonalCardUrl(rawToken);

    const telemetryParts = [];
    if (payload.tvAdsEndured > 0) telemetryParts.push(formatNumber(payload.tvAdsEndured) + ' Mandatory TV Ads Endured');
    if (payload.tapesListened > 0) telemetryParts.push(formatNumber(payload.tapesListened) + ' Declassified Tapes Listened');
    if (payload.leakedDossiers > 0) telemetryParts.push(formatNumber(payload.leakedDossiers) + '/4 Leaked Dossiers Snapped');
    if ((payload.bibleQuizzes || 0) > 0) telemetryParts.push(formatNumber(payload.bibleQuizzes) + ' Unlisted Reference Checks');
    if ((payload.hackersNailed || 0) > 0) telemetryParts.push(formatNumber(payload.hackersNailed) + '/30 Hackers Nailed');

    const badgeSummary = earnedBadges.length > 0
      ? earnedBadges.join(', ')
      : 'None yet (still clinging to basic safety)';

    const emailSubject =
      'OFFICIAL BUCK-FIFTY LABS DOSSIER: ' + name +
      ' Certified "' + tierInfo.metal + '" (' + payload.unlockedAchievements + '/' + payload.totalAchievements + ' Achievements!)';

    const emailLines = [
      'BUCK-FIFTY INNOVATION LABS — MERITOCRACY ARCHIVES DISPATCH (EST. 1993)',
      '========================================================================',
      'TEST SUBJECT: ' + name,
      'CERTIFICATION MEDAL: ' + tierInfo.metal.toUpperCase() + ' (TIER ' + tierInfo.tier + '/9 — ' + tierInfo.badgeSubject + ')',
      'OFFICIAL BUCK-FIFTY JUDGEMENT: "' + tierInfo.label + '"',
      '',
      'SUBJECT TELEMETRY LEDGER:',
      '  * Achievements Unlocked: ' + payload.unlockedAchievements + ' / ' + payload.totalAchievements + ' (' + pct + '%)',
      '  * Session Highscore: ' + scoreStr + ' PTS',
      '  * Full Playthroughs Completed: ' + formatNumber(payload.playthroughs),
      '  * Specialty Mode Badges (' + earnedBadgesTotal + '/6): ' + badgeSummary
    ];
    if (telemetryParts.length > 0) {
      emailLines.push('  * Lab Exposure Counters: ' + telemetryParts.join(' | '));
    }
    emailLines.push(
      '',
      'CLINICAL HARDCOPY EXCERPT:',
      '  ' + tierInfo.clinicalQuote,
      ''
    );
    if (rawToken) {
      emailLines.push(
        'VIEW ' + name.toUpperCase() + '\'S PERSONALIZED CERTIFICATION CARD:',
        cardUrl,
        ''
      );
    }
    emailLines.push(
      'Think your frontal lobe can beat ' + name + '\'s Buck-Fifty evaluation? Download Artsy_2000 100% FREE (0% GPU required, 11 retro 1996 genres, 74 FMV clips, plus a $1.50 per diem & personal pan pizza voucher*):',
      SHARE_URL,
      '',
      '*Buck-Fifty Innovation Labs accepts zero liability for spontaneous enucleation or involuntary pizza obsession. Remain calm while fixated!'
    );

    const facebookPost =
      'Buck-Fifty Innovation Labs officially graded me (' + name + ') as "' + tierInfo.label +
      '" and awarded the ' + tierInfo.metal + ' Certification Medal in Artsy_2000!\n\n' +
      'My Subject #13 Ledger: ' + payload.unlockedAchievements + '/' + payload.totalAchievements +
      ' Achievements (' + pct + '%) | ' + scoreStr + ' Highscore | ' +
      formatNumber(payload.playthroughs) + ' Playthrough' + (payload.playthroughs === 1 ? '' : 's') +
      (earnedBadges.length > 0 ? ' | Badges: ' + earnedBadges.join(', ') : '') +
      (telemetryParts.length > 0 ? ' | ' + telemetryParts.join(' | ') : '') +
      '\n\n' + tierInfo.clinicalQuote +
      '\n\nView my Certification Card & try surviving Artsy_2000 100% FREE (1996 pure-CPU arcade escape, 11 genres + 74 FMV clips): ' + cardUrl;

    const instagramCaption =
      'OFFICIAL BUCK-FIFTY CERTIFICATION [' + tierInfo.metal.toUpperCase() + ' MEDAL] — ' +
      name + ' was just graded: "' + tierInfo.label + '" in Artsy_2000!\n\n' +
      'Stats: ' + payload.unlockedAchievements + '/' + payload.totalAchievements + ' Achievements (' + pct + '%) • ' +
      scoreStr + ' Highscore • ' + formatNumber(payload.playthroughs) + ' Playthrough' + (payload.playthroughs === 1 ? '' : 's') +
      (earnedBadges.length > 0 ? ' • Badges: ' + earnedBadges.join(', ') : '') +
      (telemetryParts.length > 0 ? ' • ' + telemetryParts.join(' • ') : '') + '\n' +
      tierInfo.clinicalQuote + '\n\n' +
      'Grab Artsy_2000 100% FREE at ' + SHARE_URL + ' #Artsy2000 #BuckFiftyLabs #RetroGaming #1996 #IndieGame';

    const tiktokCaption =
      'Buck-Fifty Labs certified ' + name + ' [' + tierInfo.metal + ' Medal]: "' + tierInfo.label + '"! ' +
      payload.unlockedAchievements + '/' + payload.totalAchievements + ' Achievements • ' +
      scoreStr + ' Highscore • ' + formatNumber(payload.playthroughs) + ' Clear' + (payload.playthroughs === 1 ? '' : 's') +
      (earnedBadges.length > 0 ? ' (' + earnedBadges.join(', ') + ')' : '') + '. ' +
      tierInfo.shortVerdict + ' Play Artsy_2000 100% FREE at ' + SHARE_URL +
      ' #Artsy2000 #BuckFiftyLabs #IndieGame #RetroGaming #1996';

    return {
      tierInfo: tierInfo,
      pct: pct,
      scoreStr: scoreStr,
      earnedBadges: earnedBadges,
      earnedBadgesTotal: earnedBadgesTotal,
      telemetryParts: telemetryParts,
      cardUrl: cardUrl,
      emailSubject: emailSubject,
      emailBody: emailLines.join('\n'),
      facebookPost: facebookPost,
      instagramCaption: instagramCaption,
      tiktokCaption: tiktokCaption
    };
  }

  function wrapCanvasText(ctx, text, maxWidth, maxLines) {
    const words = String(text || '').split(/\s+/).filter(Boolean);
    const lines = [];
    let current = '';
    for (let i = 0; i < words.length; i++) {
      const candidate = current ? (current + ' ' + words[i]) : words[i];
      if (ctx.measureText(candidate).width <= maxWidth || !current) {
        current = candidate;
      } else {
        lines.push(current);
        current = words[i];
        if (lines.length >= maxLines - 1) {
          const rest = words.slice(i + 1).join(' ');
          if (rest) current += ' ' + rest;
          break;
        }
      }
    }
    if (current) lines.push(current);
    while (lines.length > maxLines) lines.pop();
    if (lines.length > 0 && ctx.measureText(lines[lines.length - 1]).width > maxWidth) {
      let last = lines[lines.length - 1];
      while (last.length > 4 && ctx.measureText(last + '...').width > maxWidth) {
        last = last.slice(0, -1);
      }
      lines[lines.length - 1] = last.replace(/\s+$/, '') + '...';
    }
    return lines;
  }

  function drawRoundedRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
  }

  // Renders a crisp 1200x630 Personalized Buck-Fifty Certification Card onto a canvas.
  // Calls onReady(canvas, dataUrlOrNull) once the tier badge image has finished loading.
  function renderCertificationCard(canvas, payload, onReady) {
    if (!canvas || !canvas.getContext || !payload) {
      if (onReady) onReady(null, null);
      return;
    }

    const W = 1200;
    const H = 630;
    canvas.width = W;
    canvas.height = H;
    const ctx = canvas.getContext('2d');
    const composed = composeTailoredShare(payload);
    const tierInfo = composed.tierInfo;

    function paint(badgeImg) {
      // 1. Deep retro navy/vaporwave background gradient
      const bgGrad = ctx.createLinearGradient(0, 0, W, H);
      bgGrad.addColorStop(0, '#070b1f');
      bgGrad.addColorStop(0.55, '#0b1230');
      bgGrad.addColorStop(1, '#140928');
      ctx.fillStyle = bgGrad;
      ctx.fillRect(0, 0, W, H);

      // Subtle CRT phosphor horizontal scanlines
      ctx.fillStyle = 'rgba(0, 0, 0, 0.22)';
      for (let y = 0; y < H; y += 4) {
        ctx.fillRect(0, y, W, 2);
      }

      // Subtle 1996 cybernetic perspective grid accent in lower right
      ctx.strokeStyle = 'rgba(56, 232, 255, 0.08)';
      ctx.lineWidth = 1;
      for (let gx = 40; gx < W; gx += 48) {
        ctx.beginPath();
        ctx.moveTo(gx, 86);
        ctx.lineTo(gx, H - 56);
        ctx.stroke();
      }
      for (let gy = 96; gy < H - 56; gy += 48) {
        ctx.beginPath();
        ctx.moveTo(22, gy);
        ctx.lineTo(W - 22, gy);
        ctx.stroke();
      }

      // 2. Outer neon/metallic double bezel
      ctx.strokeStyle = tierInfo.accent;
      ctx.lineWidth = 5;
      ctx.strokeRect(12, 12, W - 24, H - 24);
      ctx.strokeStyle = '#38e8ff';
      ctx.lineWidth = 2;
      ctx.strokeRect(20, 20, W - 40, H - 40);

      // 3. Top Official Buck-Fifty Header Strip
      const hdrGrad = ctx.createLinearGradient(22, 22, W - 22, 22);
      hdrGrad.addColorStop(0, '#000080');
      hdrGrad.addColorStop(0.58, '#4e1576');
      hdrGrad.addColorStop(1, '#9b2434');
      ctx.fillStyle = hdrGrad;
      ctx.fillRect(22, 22, W - 44, 58);
      ctx.fillStyle = '#38e8ff';
      ctx.fillRect(22, 80, W - 44, 2);

      ctx.font = 'bold 25px "Courier New", monospace';
      ctx.fillStyle = '#ffff66';
      ctx.textAlign = 'left';
      ctx.textBaseline = 'middle';
      ctx.fillText('BUCK-FIFTY INNOVATION LABS  //  OFFICIAL SUBJECT CERTIFICATION', 40, 52);

      ctx.font = 'bold 20px "Courier New", monospace';
      ctx.fillStyle = '#80f4ff';
      ctx.textAlign = 'right';
      ctx.fillText('ARTSY_2000 (EST. 1996)', W - 40, 52);

      // 4. Left Medal Showcase Panel (x: 38..410, y: 102..546)
      drawRoundedRect(ctx, 38, 100, 368, 448, 10);
      ctx.fillStyle = 'rgba(6, 12, 32, 0.90)';
      ctx.fill();
      ctx.strokeStyle = tierInfo.accent;
      ctx.lineWidth = 3;
      ctx.stroke();

      // Radial metallic halo behind badge
      const cx = 222;
      const cy = 278;
      const halo = ctx.createRadialGradient(cx, cy, 20, cx, cy, 168);
      halo.addColorStop(0, tierInfo.accentGlow + '55');
      halo.addColorStop(0.65, tierInfo.accent + '22');
      halo.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = halo;
      ctx.beginPath();
      ctx.arc(cx, cy, 168, 0, Math.PI * 2);
      ctx.fill();

      if (badgeImg) {
        const bSize = 304;
        ctx.drawImage(badgeImg, cx - bSize / 2, cy - bSize / 2, bSize, bSize);
      } else {
        ctx.strokeStyle = tierInfo.accent;
        ctx.lineWidth = 8;
        ctx.beginPath();
        ctx.arc(cx, cy, 118, 0, Math.PI * 2);
        ctx.stroke();
      }

      // Metal Tier Ribbon below badge
      drawRoundedRect(ctx, 56, 448, 332, 42, 6);
      ctx.fillStyle = '#0e1b3d';
      ctx.fill();
      ctx.strokeStyle = tierInfo.accent;
      ctx.lineWidth = 2;
      ctx.stroke();
      ctx.font = 'bold 20px "Courier New", monospace';
      ctx.fillStyle = tierInfo.accentGlow;
      ctx.textAlign = 'center';
      ctx.fillText(tierInfo.rankTag + ' MEDAL', cx, 470);

      ctx.font = 'bold 15px "Courier New", monospace';
      ctx.fillStyle = '#8ef0b8';
      ctx.fillText('MERITOCRACY GRADE TIER ' + tierInfo.tier + ' / 9', cx, 514);

      // 5. Right Subject Dossier Area (x: 430..1160)
      const rx = 432;
      const rw = 730;

      // Subject Steam Name Banner
      ctx.textAlign = 'left';
      ctx.font = 'bold 17px "Courier New", monospace';
      ctx.fillStyle = '#56ff98';
      ctx.fillText('CERTIFIED TEST SUBJECT:', rx, 118);

      ctx.font = 'bold 42px "Courier New", monospace';
      ctx.fillStyle = '#ffffff';
      let displayName = payload.playerName || 'SUBJECT #13';
      while (displayName.length > 6 && ctx.measureText(displayName).width > rw - 16) {
        displayName = displayName.slice(0, -1);
      }
      ctx.fillText(displayName, rx, 156);

      // Official One-Line Buck-Fifty Judgement Box
      drawRoundedRect(ctx, rx, 186, rw, 82, 8);
      ctx.fillStyle = 'rgba(10, 42, 24, 0.90)';
      ctx.fill();
      ctx.strokeStyle = '#48ff94';
      ctx.lineWidth = 2.5;
      ctx.stroke();

      ctx.font = 'bold 14px "Courier New", monospace';
      ctx.fillStyle = '#7dffb2';
      ctx.fillText('OFFICIAL BUCK-FIFTY CLINICAL JUDGEMENT:', rx + 16, 206);

      ctx.font = 'bold 23px "Courier New", monospace';
      ctx.fillStyle = '#ffeb70';
      const judgeLines = wrapCanvasText(ctx, '"' + tierInfo.label + '"', rw - 32, 2);
      for (let i = 0; i < judgeLines.length; i++) {
        ctx.fillText(judgeLines[i], rx + 16, 234 + i * 24);
      }

      // 3 Primary Stat Boxes (Achievements, Highscore, Playthroughs)
      const boxY = 284;
      const boxH = 82;
      const boxGap = 14;
      const boxW = Math.floor((rw - boxGap * 2) / 3);
      const primaryStats = [
        { k: 'ACHIEVEMENTS', v: payload.unlockedAchievements + '/' + payload.totalAchievements, sub: composed.pct + '% LOGGED', col: '#66ffaa' },
        { k: 'HIGHSCORE', v: composed.scoreStr, sub: 'MERIT POINTS', col: '#ffeb70' },
        { k: 'PLAYTHROUGHS', v: '#' + String(Math.min(999, payload.playthroughs)).padStart(3, '0'), sub: composed.earnedBadgesTotal + '/6 MODE BADGES', col: '#80f4ff' }
      ];
      for (let i = 0; i < primaryStats.length; i++) {
        const bx = rx + i * (boxW + boxGap);
        drawRoundedRect(ctx, bx, boxY, boxW, boxH, 7);
        ctx.fillStyle = 'rgba(10, 20, 50, 0.92)';
        ctx.fill();
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 1.8;
        ctx.stroke();

        ctx.textAlign = 'center';
        ctx.font = 'bold 14px "Courier New", monospace';
        ctx.fillStyle = '#9ac6e8';
        ctx.fillText(primaryStats[i].k, bx + boxW / 2, boxY + 20);

        ctx.font = 'bold 28px "Courier New", monospace';
        ctx.fillStyle = primaryStats[i].col;
        ctx.fillText(primaryStats[i].v, bx + boxW / 2, boxY + 48);

        ctx.font = 'bold 12px "Courier New", monospace';
        ctx.fillStyle = '#c8def2';
        ctx.fillText(primaryStats[i].sub, bx + boxW / 2, boxY + 69);
      }

      // Telemetry & Mode Badges Strip
      ctx.textAlign = 'left';
      drawRoundedRect(ctx, rx, 380, rw, 74, 7);
      ctx.fillStyle = 'rgba(12, 16, 38, 0.90)';
      ctx.fill();
      ctx.strokeStyle = '#5a78b4';
      ctx.lineWidth = 1.5;
      ctx.stroke();

      ctx.font = 'bold 15px "Courier New", monospace';
      ctx.fillStyle = '#ffd84a';
      const badgesLine = 'MODE BADGES: ' + (composed.earnedBadges.length > 0 ? composed.earnedBadges.join(' • ') : 'NONE EARNED YET');
      const badgesWrapped = wrapCanvasText(ctx, badgesLine, rw - 28, 1);
      ctx.fillText(badgesWrapped[0], rx + 14, 404);

      const teleLine =
        'TV ADS: #' + String(Math.min(999, payload.tvAdsEndured)).padStart(3, '0') +
        ' | TAPES: #' + String(Math.min(999, payload.tapesListened)).padStart(3, '0') +
        ' | DOSSIERS: #' + String(Math.min(999, payload.leakedDossiers)).padStart(3, '0') +
        ' | REF CHECKS: #' + String(Math.min(999, payload.bibleQuizzes || 0)).padStart(3, '0') +
        ' | HACKERS: #' + String(Math.min(999, payload.hackersNailed || 0)).padStart(3, '0');
      let teleFontSize = 13.5;
      ctx.font = 'bold ' + teleFontSize + 'px "Courier New", monospace';
      while (teleFontSize > 10.0 && ctx.measureText(teleLine).width > rw - 28) {
        teleFontSize -= 0.5;
        ctx.font = 'bold ' + teleFontSize + 'px "Courier New", monospace';
      }
      ctx.fillStyle = '#9cf0ff';
      ctx.fillText(teleLine, rx + 14, 434);

      // Clinical Hardcopy Excerpt Box
      drawRoundedRect(ctx, rx, 466, rw, 82, 7);
      ctx.fillStyle = 'rgba(20, 12, 34, 0.88)';
      ctx.fill();
      ctx.strokeStyle = '#ff66aa';
      ctx.lineWidth = 1.5;
      ctx.stroke();

      ctx.font = 'italic 15.5px "Courier New", monospace';
      ctx.fillStyle = '#ffe8f4';
      const quoteLines = wrapCanvasText(ctx, tierInfo.clinicalQuote, rw - 28, 3);
      for (let i = 0; i < quoteLines.length; i++) {
        ctx.fillText(quoteLines[i], rx + 14, 488 + i * 21);
      }

      // 6. Bottom Footer Strip matching social_share_card.jpg
      ctx.fillStyle = '#060c22';
      ctx.fillRect(22, H - 62, W - 44, 40);
      ctx.fillStyle = '#38e8ff';
      ctx.fillRect(22, H - 64, W - 44, 2);

      ctx.font = 'bold 21px "Courier New", monospace';
      ctx.fillStyle = '#ffff00';
      ctx.textAlign = 'left';
      ctx.fillText('BUCKFIFTYLABS.COM', 40, H - 41);

      ctx.font = 'bold 17px "Courier New", monospace';
      ctx.fillStyle = '#cfeaff';
      ctx.textAlign = 'right';
      ctx.fillText('100% FREE 1996 RETRO ARCADE ESCAPE  •  0% GPU REQUIRED  •  11 GENRES + 74 FMV CLIPS', W - 40, H - 41);

      let dataUrl = null;
      try {
        dataUrl = canvas.toDataURL('image/png');
      } catch (err) {
        // file:// origin canvas taint fallback — visual preview still renders cleanly
        dataUrl = null;
      }
      if (onReady) onReady(canvas, dataUrl);
    }

    if (typeof Image !== 'undefined') {
      const img = new Image();
      img.onload = function () { paint(img); };
      img.onerror = function () { paint(null); };
      img.src = tierInfo.badgeFile;
    } else {
      paint(null);
    }
  }

  return {
    PLATFORMS: PLATFORMS,
    BADGE_NAMES: BADGE_NAMES,
    TIER_DATA: TIER_DATA,
    decodeShareToken: decodeShareToken,
    extractTokenFromLocation: extractTokenFromLocation,
    extractCardTokenFromLocation: extractCardTokenFromLocation,
    buildPersonalCardUrl: buildPersonalCardUrl,
    composeTailoredShare: composeTailoredShare,
    renderCertificationCard: renderCertificationCard,
    formatNumber: formatNumber
  };
}));
