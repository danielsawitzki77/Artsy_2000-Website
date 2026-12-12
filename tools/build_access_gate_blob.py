#!/usr/bin/env python3
"""
Builds and verifies the self-hashed SplitMix32-masked obfuscated gate script in
Artsy_2000-Website/access.html supporting all THREE 3-minute temporal vault codes:
  - Mode 1 (What the Buck?!?):   assets/vault/b50_reel_00..03.bin
  - Mode 2 (Truth Be Told):      assets/vault/b50_tx_00..03.bin
  - Mode 3 (3MP1RE / Libr-O-Tron 3000): assets/vault/b50_lib_00..03.bin

Matches Artsy_2000 TemporalAccessCode.h bit-for-bit across all 3 archives.
Run with `--write` to update access.html in place after verifying full Node.js parity.
"""

import argparse
import base64
import hashlib
import os
import re
import struct
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from pack_vault_video import load_vault_key_words, transform_chunk  # noqa: E402

WINDOW_SECONDS = 180
ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

SHA256_K = [
    0x428A2F98, 0x71374491, 0xB5C0FBCF, 0xE9B5DBA5, 0x3956C25B, 0x59F111F1, 0x923F82A4, 0xAB1C5ED5,
    0xD807AA98, 0x12835B01, 0x243185BE, 0x550C7DC3, 0x72BE5D74, 0x80DEB1FE, 0x9BDC06A7, 0xC19BF174,
    0xE49B69C1, 0xEFBE4786, 0x0FC19DC6, 0x240CA1CC, 0x2DE92C6F, 0x4A7484AA, 0x5CB0A9DC, 0x76F988DA,
    0x983E5152, 0xA831C66D, 0xB00327C8, 0xBF597FC7, 0xC6E00BF3, 0xD5A79147, 0x06CA6351, 0x14292967,
    0x27B70A85, 0x2E1B2138, 0x4D2C6DFC, 0x53380D13, 0x650A7354, 0x766A0ABB, 0x81C2C92E, 0x92722C85,
    0xA2BFE8A1, 0xA81A664B, 0xC24B8B70, 0xC76C51A3, 0xD192E819, 0xD6990624, 0xF40E3585, 0x106AA070,
    0x19A4C116, 0x1E376C08, 0x2748774C, 0x34B0BCB5, 0x391C0CB3, 0x4ED8AA4A, 0x5B9CCA4F, 0x682E6FF3,
    0x748F82EE, 0x78A5636F, 0x84C87814, 0x8CC70208, 0x90BEFFFA, 0xA4506CEB, 0xBEF9A3F7, 0xC67178F2,
]

SHA256_H0 = [
    0x6A09E667, 0xBB67AE85, 0x3C6EF372, 0xA54FF53A,
    0x510E527F, 0x9B05688C, 0x1F83D9AB, 0x5BE0CD19,
]

# 6 peppers (3 archive slots x 2 peppers) matching TemporalAccessCode.h exactly
ARCHIVE_PEPPERS = [
    b"B50-OMEGA-TRUTH-1996#VANCE-S13",
    b"SALT-LAKE-CRANIAL-VAULT-0x0666",
    b"B50-TRANSACTION-DOSSIER-1996-S13",
    b"CONFIDENTIAL-FILES-1234-0x1337",
    b"B50-LIBROTRON-3MP1RE-1996-S13",
    b"DEWEY-DECIMAL-VAULT-3000-0x3MP1",
]

# 39 runtime strings (0..33 preserved verbatim; 34..38 added for 3rd video)
VAULT_STRINGS = [
    "assets/vault/b50_reel_00.bin",
    "assets/vault/b50_reel_01.bin",
    "assets/vault/b50_reel_02.bin",
    "assets/vault/b50_reel_03.bin",
    "temporalCodeInput",
    "unlockBtn",
    "gateStatusMsg",
    "omegaGateBox",
    "unsealedVaultMount",
    "vaultProgressFill",
    "vaultProgressLabel",
    "bfHistoryPlayer",
    "keydown",
    "Enter",
    "click",
    "unload",
    "force-cache",
    "Content-Length",
    "Archive reel fetch failed (",
    "gate-status-box gate-status-error",
    "[ACCESS DENIED] INVALID OR EXPIRED TEMPORAL CLEARANCE CODE. VERIFY ACTIVE 3-MINUTE TERMINAL WINDOW.",
    "gate-status-box gate-status-ok",
    "<div>[CLEARANCE ACCEPTED] LEVEL-OMEGA VERIFIED. DECRYPTING CLASSIFIED MAGNETIC TAPE REELS...</div><div class='progress-outer'><div id='vaultProgressFill' class='progress-inner'></div></div><div id='vaultProgressLabel' style='font-size: 12px; color: #ffff40;'>0%</div>",
    "STREAMING & UNSEALING REELS: ",
    "video/mp4",
    "none",
    '<div class="win95-box" style="border: 3px outset #00ffff; box-shadow: 6px 6px 0 #000000;"><div class="win95-titlebar" style="background: linear-gradient(90deg, #000080 0%, #800080 55%, #ff0080 100%);"><span>&#128250; C:\\B50\\VAULT\\BF_HISTORY.MPG &mdash; WHAT THE BUCK?!? (LEVEL-OMEGA ARCHIVE)</span><span>[_] [&square;] [X]</span></div><div class="win95-body" style="background: #000022; color: #ffffff; border: 3px ridge #ff00ff; padding: 14px; text-align: center;"><div style="background: #ffff00; color: #990000; font-family: \'Courier New\', monospace; font-weight: bold; font-size: 14px; padding: 5px 8px; border: 2px solid #ff0000; margin-bottom: 12px;"><span class="blink-fast">&#9733; EYES ONLY: SUBJECT 13 &#9733;</span> THE TRUE UNREDACTED HISTORY OF BUCK-FIFTY INNOVATION LABS</div><div style="max-width: 720px; margin: 0 auto; border: 4px inset #c0c0c0; background: #000000; box-shadow: 4px 4px 0 #000000;"><video id="bfHistoryPlayer" controls autoplay playsinline controlsList="nodownload" style="display: block; width: 100%; height: auto; background: #000000;"></video></div><div style="margin-top: 10px; font-family: \'Courier New\', monospace; font-size: 11px; color: #7ae89a;">EPHEMERAL SESSION STREAM ACTIVE &bull; CLOSING THIS WINDOW AUTOMATICALLY PURGES DECRYPTED TAPE MEMORY</div></div></div>',
    "[TAPE READ FAULT] ",
    "Unable to load archive reels.",
    "assets/vault/b50_tx_00.bin",
    "assets/vault/b50_tx_01.bin",
    "assets/vault/b50_tx_02.bin",
    "assets/vault/b50_tx_03.bin",
    '<div class="win95-box" style="border: 3px outset #00ffff; box-shadow: 6px 6px 0 #000000;"><div class="win95-titlebar" style="background: linear-gradient(90deg, #000080 0%, #800080 55%, #ff0080 100%);"><span>&#128250; C:\\B50\\VAULT\\TRANSACTION.MPG &mdash; TRUTH BE TOLD (LEVEL-OMEGA ARCHIVE)</span><span>[_] [&square;] [X]</span></div><div class="win95-body" style="background: #000022; color: #ffffff; border: 3px ridge #ff00ff; padding: 14px; text-align: center;"><div style="background: #ffff00; color: #990000; font-family: \'Courier New\', monospace; font-weight: bold; font-size: 14px; padding: 5px 8px; border: 2px solid #ff0000; margin-bottom: 12px;"><span class="blink-fast">&#9733; EYES ONLY: SUBJECT 13 &#9733;</span> CONFIDENTIAL DOSSIER RECORDING // INCIDENT FILES #1-#4: THE TRANSACTION</div><div style="max-width: 720px; margin: 0 auto; border: 4px inset #c0c0c0; background: #000000; box-shadow: 4px 4px 0 #000000;"><video id="bfHistoryPlayer" controls autoplay playsinline controlsList="nodownload" style="display: block; width: 100%; height: auto; background: #000000;"></video></div><div style="margin-top: 10px; font-family: \'Courier New\', monospace; font-size: 11px; color: #7ae89a;">EPHEMERAL SESSION STREAM ACTIVE &bull; CLOSING THIS WINDOW AUTOMATICALLY PURGES DECRYPTED TAPE MEMORY</div></div></div>',
    "assets/vault/b50_lib_00.bin",
    "assets/vault/b50_lib_01.bin",
    "assets/vault/b50_lib_02.bin",
    "assets/vault/b50_lib_03.bin",
    '<div class="win95-box" style="border: 3px outset #00ffff; box-shadow: 6px 6px 0 #000000;"><div class="win95-titlebar" style="background: linear-gradient(90deg, #000080 0%, #800080 55%, #ff0080 100%);"><span>&#128250; C:\\B50\\VAULT\\3MP1RE_REPORT.MPG &mdash; 3MP1RE REPORT (LEVEL-OMEGA ARCHIVE)</span><span>[_] [&square;] [X]</span></div><div class="win95-body" style="background: #000022; color: #ffffff; border: 3px ridge #ff00ff; padding: 14px; text-align: center;"><div style="background: #ffff00; color: #990000; font-family: \'Courier New\', monospace; font-weight: bold; font-size: 14px; padding: 5px 8px; border: 2px solid #ff0000; margin-bottom: 12px;"><span class="blink-fast">&#9733; EYES ONLY: SUBJECT 13 &#9733;</span> 3MP1RE REPORT // CLASSIFIED CYBERSPACE BRIEFING</div><div style="max-width: 720px; margin: 0 auto; border: 4px inset #c0c0c0; background: #000000; box-shadow: 4px 4px 0 #000000;"><video id="bfHistoryPlayer" controls autoplay playsinline controlsList="nodownload" style="display: block; width: 100%; height: auto; background: #000000;"></video></div><div style="margin-top: 10px; font-family: \'Courier New\', monospace; font-size: 11px; color: #7ae89a;">EPHEMERAL SESSION STREAM ACTIVE &bull; CLOSING THIS WINDOW AUTOMATICALLY PURGES DECRYPTED TAPE MEMORY</div></div></div>',
]


def u32(x: int) -> int:
    return x & 0xFFFFFFFF


def imul32(a: int, b: int) -> int:
    return (a * b) & 0xFFFFFFFF


def rotr32(x: int, n: int) -> int:
    x &= 0xFFFFFFFF
    return ((x >> n) | (x << (32 - n))) & 0xFFFFFFFF


def splitmix32(seed: int, idx: int) -> int:
    m = u32(seed + imul32(idx + 1, 0x9E3779B9))
    m = imul32(m ^ (m >> 16), 0x7FEB352D)
    m = imul32(m ^ (m >> 15), 0x846CA68B)
    return u32(m ^ (m >> 16))


def fnv1a_nonws(text: str) -> int:
    h = 0x811C9DC5
    for ch in text:
        c = ord(ch)
        if c > 32:
            h = imul32(h ^ c, 0x01000193)
    return h


def civil_from_days(z_in: int):
    z = z_in + 719468
    era = (z if z >= 0 else z - 146096) // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + 3 if mp < 10 else mp - 9
    if m <= 2:
        y += 1
    return y, m, d


def ref_generate_access_code(epoch_seconds: int, mode: int) -> str:
    assert mode in (1, 2, 3)
    pepper_a = ARCHIVE_PEPPERS[(mode - 1) * 2].decode("ascii")
    pepper_b = ARCHIVE_PEPPERS[(mode - 1) * 2 + 1].decode("ascii")
    w = epoch_seconds // WINDOW_SECONDS
    slot_start = w * WINDOW_SECONDS
    total_days = slot_start // 86400
    slot_of_day = (slot_start % 86400) // WINDOW_SECONDS
    yr, mo, da = civil_from_days(total_days)
    canonical = f"{pepper_a}|{w}|{yr:04d}-{mo:02d}-{da:02d}|T{slot_of_day:03d}|{pepper_b}".encode("ascii")

    d0 = hashlib.sha256(canonical).digest()
    st = list(struct.unpack(">8I", d0))
    tw = u32(imul32(u32(w), 0x9E3779B9) ^ imul32(u32(slot_of_day), 0x85EBCA6B) ^ 0xB501996D)
    for r in range(29):
        rk = u32(tw + imul32(r + 1, 0x7FEB352D))
        rk = u32(rk ^ (rk >> 16))
        rk = imul32(rk, 0x846CA68B)
        rk = u32(rk ^ (rk >> 15))
        for j in range(8):
            a = st[j]
            b = st[(j + 3) & 7]
            c = st[(j + 7) & 7]
            mix = u32(u32(a + rk + imul32(j, 0x045D9F3B)) ^ rotr32(b, 25) ^ rotr32(c, 11))
            mix = u32(mix ^ (mix >> 16))
            mix = imul32(mix, 0xC2B2AE35)
            mix = u32(mix ^ (mix >> 13))
            st[j] = u32(mix + b)

    digest = hashlib.sha256(struct.pack(">8I", *st)).digest()
    chars = []
    for i in range(8):
        extra = (digest[(i * 3) & 31] >> (i & 3)) & 0xFF
        mixed = (digest[i] ^ digest[i + 8] ^ digest[i + 16] ^ digest[i + 24] ^ extra) & 31
        chars.append(ALPHABET[mixed])
    return "".join(chars[:4]) + "-" + "".join(chars[4:])


def compute_zero_diff_signatures(fh: int):
    """Compute exact (s0, s1, s2) when user input matches expected code (all 8 diff nibbles == 0)."""
    s0 = u32(0x31415926 ^ fh)
    s1 = u32(0x27182818 ^ imul32(fh, 0x9E3779B9))
    s2 = u32(0x16180339 ^ imul32(fh, 0x85EBCA6B))
    for i in range(8):
        df = 0
        s0 = u32(imul32(s0 ^ df ^ imul32(i, 0x9E3779B9), 0x85EBCA6B) + 0x6D2B79F5)
        s0 = u32(s0 ^ (s0 >> 15))
        s1 = u32(imul32(s1 ^ imul32(df, 0x045D9F3B) ^ imul32(i + 9, 0x7FEB352D), 0xC2B2AE35) + 0x3C6EF372)
        s1 = u32(s1 ^ (s1 >> 13))
        s2 = u32(imul32(s2 ^ ((df << 7) | df) ^ imul32(i + 17, 0x846CA68B), 0x27D4EB2D) + 0xA54FF53A)
        s2 = u32(s2 ^ (s2 >> 16))
    return s0, s1, s2


# Exact runtime verifier function (header layout: 0..63 K, 64..71 H0, 72..79 VK, 80..91 6 peppers, 92.. 39 strings)
JS_FUNC_SRC = (
    "function _0xSelf(_0xb, _0xg0) { "
    "const _0xid = _0xSelf.toString(); "
    "let _0xfh = 0x811c9dc5 >>> 0; "
    "for (let _0xi = 0; _0xi < _0xid.length; ++_0xi) { const _0xc = _0xid.charCodeAt(_0xi); if (_0xc > 32) _0xfh = Math.imul(_0xfh ^ _0xc, 0x01000193) >>> 0; } "
    "const _0xsm = (_0xs, _0xi) => { let _0xm = (_0xs + Math.imul(_0xi + 1, 0x9e3779b9)) >>> 0; _0xm = Math.imul(_0xm ^ (_0xm >>> 16), 0x7feb352d) >>> 0; _0xm = Math.imul(_0xm ^ (_0xm >>> 15), 0x846ca68b) >>> 0; return (_0xm ^ (_0xm >>> 16)) >>> 0; }, "
    "_0xrd = (_0xidx) => { const _0xo = _0xidx * 4; return (_0xb[_0xo] | (_0xb[_0xo + 1] << 8) | (_0xb[_0xo + 2] << 16) | (_0xb[_0xo + 3] << 24)) >>> 0; }, "
    "_0xrr = (_0xx, _0xn) => ((_0xx >>> _0xn) | (_0xx << (32 - _0xn))) >>> 0, "
    "_0xkt = new Uint32Array(64), _0xh0 = new Uint32Array(8), _0xvk = new Uint32Array(8); "
    "for (let _0xi = 0; _0xi < 64; ++_0xi)_0xkt[_0xi] = (_0xrd(_0xi) ^ _0xsm((_0xfh ^ 0x3c6ef35f) >>> 0, _0xi)) >>> 0; "
    "for (let _0xi = 0; _0xi < 8; ++_0xi) { _0xh0[_0xi] = (_0xrd(64 + _0xi) ^ _0xsm((_0xfh ^ 0xa54ff539) >>> 0, _0xi)) >>> 0; _0xvk[_0xi] = (_0xrd(72 + _0xi) ^ _0xsm((_0xfh ^ 0x510e527d) >>> 0, _0xi)) >>> 0; } "
    "const _0xdc = new Map, _0xtd = new TextDecoder, "
    "_0xgs = (_0xi) => { if (_0xdc.has(_0xi)) return _0xdc.get(_0xi); const _0xo = ((_0xrd(92 + _0xi * 2) ^ _0xsm((_0xfh ^ 0x1f83d9ab) >>> 0, _0xi * 2)) >>> 0) & 16383, _0xl = ((_0xrd(93 + _0xi * 2) ^ _0xsm((_0xfh ^ 0x1f83d9ab) >>> 0, _0xi * 2 + 1)) >>> 0) & 2047, _0xout = new Uint8Array(_0xl), _0xks = _0xsm((_0xfh ^ 0x5be0cd19) >>> 0, _0xi); for (let _0xj = 0; _0xj < _0xl; ++_0xj) { const _0xm = _0xsm(_0xks, _0xo + _0xj); _0xout[_0xj] = (_0xb[(_0xo + _0xj) % _0xb.length] ^ ((_0xm ^ Math.imul(_0xj, 0x045d9f3b)) & 255)) & 255; } const _0xs = _0xtd.decode(_0xout); _0xdc.set(_0xi, _0xs); return _0xs; }, "
    "_0xwp = (_0xpid, _0xdst, _0xdpos) => { const _0xo = ((_0xrd(80 + _0xpid * 2) ^ _0xsm((_0xfh ^ 0x9b05688c) >>> 0, _0xpid * 2)) >>> 0) & 16383, _0xl = ((_0xrd(81 + _0xpid * 2) ^ _0xsm((_0xfh ^ 0x9b05688c) >>> 0, _0xpid * 2 + 1)) >>> 0) & 63, _0xks = _0xsm((_0xfh ^ 0x12345678) >>> 0, _0xpid); for (let _0xj = 0; _0xj < _0xl; ++_0xj) { const _0xm = _0xsm(_0xks, _0xo + _0xj); _0xdst[_0xdpos + _0xj] = (_0xb[(_0xo + _0xj) % _0xb.length] ^ ((_0xm ^ Math.imul(_0xj, 0x85ebca6b)) & 255)) & 255; } return _0xdpos + _0xl; }, "
    "_0xsh = (_0xm, _0xl) => { const _0xbh = Math.floor((_0xl * 8) / 4294967296) >>> 0, _0xbl = (_0xl * 8) >>> 0, _0xrm = (_0xl + 9) % 64, _0xpz = _0xrm === 0 ? 0 : 64 - _0xrm, _0xtl = _0xl + 1 + _0xpz + 8, _0xp = new Uint8Array(_0xtl); for (let _0xi = 0; _0xi < _0xl; ++_0xi)_0xp[_0xi] = _0xm[_0xi]; _0xp[_0xl] = 128; _0xp[_0xtl - 8] = (_0xbh >>> 24) & 255; _0xp[_0xtl - 7] = (_0xbh >>> 16) & 255; _0xp[_0xtl - 6] = (_0xbh >>> 8) & 255; _0xp[_0xtl - 5] = _0xbh & 255; _0xp[_0xtl - 4] = (_0xbl >>> 24) & 255; _0xp[_0xtl - 3] = (_0xbl >>> 16) & 255; _0xp[_0xtl - 2] = (_0xbl >>> 8) & 255; _0xp[_0xtl - 1] = _0xbl & 255; const _0xh = new Uint32Array(_0xh0), _0xw = new Uint32Array(64); for (let _0xo = 0; _0xo < _0xtl; _0xo += 64) { for (let _0xi = 0; _0xi < 16; ++_0xi) { const _0xj = _0xo + _0xi * 4; _0xw[_0xi] = ((_0xp[_0xj] << 24) | (_0xp[_0xj + 1] << 16) | (_0xp[_0xj + 2] << 8) | _0xp[_0xj + 3]) >>> 0; } for (let _0xi = 16; _0xi < 64; ++_0xi) { const _0xs0 = (_0xrr(_0xw[_0xi - 15], 7) ^ _0xrr(_0xw[_0xi - 15], 18) ^ (_0xw[_0xi - 15] >>> 3)) >>> 0, _0xs1 = (_0xrr(_0xw[_0xi - 2], 17) ^ _0xrr(_0xw[_0xi - 2], 19) ^ (_0xw[_0xi - 2] >>> 10)) >>> 0; _0xw[_0xi] = (_0xw[_0xi - 16] + _0xs0 + _0xw[_0xi - 7] + _0xs1) >>> 0; } let _0x0 = _0xh[0], _0x1 = _0xh[1], _0x2 = _0xh[2], _0x3 = _0xh[3], _0x4 = _0xh[4], _0x5 = _0xh[5], _0x6 = _0xh[6], _0x7 = _0xh[7]; for (let _0xi = 0; _0xi < 64; ++_0xi) { const _0xu = (_0xrr(_0x4, 6) ^ _0xrr(_0x4, 11) ^ _0xrr(_0x4, 25)) >>> 0, _0xch = ((_0x4 & _0x5) ^ ((~_0x4) & _0x6)) >>> 0, _0xt1 = (_0x7 + _0xu + _0xch + _0xkt[_0xi] + _0xw[_0xi]) >>> 0, _0xv = (_0xrr(_0x0, 2) ^ _0xrr(_0x0, 13) ^ _0xrr(_0x0, 22)) >>> 0, _0xmj = ((_0x0 & _0x1) ^ (_0x0 & _0x2) ^ (_0x1 & _0x2)) >>> 0, _0xt2 = (_0xv + _0xmj) >>> 0; _0x7 = _0x6; _0x6 = _0x5; _0x5 = _0x4; _0x4 = (_0x3 + _0xt1) >>> 0; _0x3 = _0x2; _0x2 = _0x1; _0x1 = _0x0; _0x0 = (_0xt1 + _0xt2) >>> 0; } for (let _0xi = 0; _0xi < 8; ++_0xi)_0xh[_0xi] = (_0xh[_0xi] + [_0x0, _0x1, _0x2, _0x3, _0x4, _0x5, _0x6, _0x7][_0xi]) >>> 0; } _0xp.fill(0); _0xw.fill(0); return _0xh; }, "
    "_0xwn = (_0xbuf, _0xpos, _0xval, _0xpad) => { const _0xs = String(_0xval); for (let _0xi = _0xs.length; _0xi < _0xpad; ++_0xi)_0xbuf[_0xpos++] = 48; for (let _0xi = 0; _0xi < _0xs.length; ++_0xi)_0xbuf[_0xpos++] = _0xs.charCodeAt(_0xi); return _0xpos; }, "
    "_0xev = (_0xt, _0xpa, _0xpb, _0xui) => { let _0xq = 17, _0xw = 0, _0xss = 0, _0xtd2 = 0, _0xsd = 0, _0xyr = 0, _0xmo = 0, _0xda = 0, _0xh1 = null, _0xd2 = null, _0xs0 = (0x31415926 ^ _0xfh) >>> 0, _0xs1 = (0x27182818 ^ Math.imul(_0xfh, 0x9e3779b9)) >>> 0, _0xs2 = (0x16180339 ^ Math.imul(_0xfh, 0x85ebca6b)) >>> 0; for (; _0xq !== 0;) { switch (_0xq) { case 17: { _0xw = Math.floor(_0xt / 180); _0xss = _0xw * 180; _0xtd2 = Math.floor(_0xss / 86400); _0xsd = Math.floor((_0xss % 86400) / 180); const _0xz = _0xtd2 + 719468, _0xe = Math.floor((_0xz >= 0 ? _0xz : _0xz - 146096) / 146097), _0xo = _0xz - _0xe * 146097, _0xy = Math.floor((_0xo - Math.floor(_0xo / 1460) + Math.floor(_0xo / 36524) - Math.floor(_0xo / 146096)) / 365); _0xyr = _0xy + _0xe * 400; const _0xdy = _0xo - (365 * _0xy + Math.floor(_0xy / 4) - Math.floor(_0xy / 100)), _0xmp = Math.floor((5 * _0xdy + 2) / 153); _0xda = _0xdy - Math.floor((153 * _0xmp + 2) / 5) + 1; _0xmo = _0xmp < 10 ? _0xmp + 3 : _0xmp - 9; if (_0xmo <= 2) _0xyr += 1; _0xq = 43; break; } case 43: { const _0xcb = new Uint8Array(128); let _0xp = 0; _0xp = _0xwp(_0xpa, _0xcb, _0xp); _0xcb[_0xp++] = 124; _0xp = _0xwn(_0xcb, _0xp, _0xw, 0); _0xcb[_0xp++] = 124; _0xp = _0xwn(_0xcb, _0xp, _0xyr, 4); _0xcb[_0xp++] = 45; _0xp = _0xwn(_0xcb, _0xp, _0xmo, 2); _0xcb[_0xp++] = 45; _0xp = _0xwn(_0xcb, _0xp, _0xda, 2); _0xcb[_0xp++] = 124; _0xcb[_0xp++] = 84; _0xp = _0xwn(_0xcb, _0xp, _0xsd, 3); _0xcb[_0xp++] = 124; _0xp = _0xwp(_0xpb, _0xcb, _0xp); _0xh1 = _0xsh(_0xcb, _0xp); _0xcb.fill(0); _0xq = 29; break; } case 29: { const _0xtw = (Math.imul(_0xw >>> 0, 0x9e3779b9) ^ Math.imul(_0xsd >>> 0, 0x85ebca6b) ^ 0xb501996d) >>> 0; for (let _0xr = 0; _0xr < 29; ++_0xr) { let _0xrk = (_0xtw + Math.imul(_0xr + 1, 0x7feb352d)) >>> 0; _0xrk = (_0xrk ^ (_0xrk >>> 16)) >>> 0; _0xrk = Math.imul(_0xrk, 0x846ca68b) >>> 0; _0xrk = (_0xrk ^ (_0xrk >>> 15)) >>> 0; for (let _0xj = 0; _0xj < 8; ++_0xj) { const _0xa = _0xh1[_0xj], _0xb2 = _0xh1[(_0xj + 3) & 7], _0xc = _0xh1[(_0xj + 7) & 7]; let _0xmx = ((_0xa + _0xrk + Math.imul(_0xj, 0x045d9f3b)) >>> 0) ^ _0xrr(_0xb2, 25) ^ _0xrr(_0xc, 11); _0xmx = (_0xmx ^ (_0xmx >>> 16)) >>> 0; _0xmx = Math.imul(_0xmx, 0xc2b2ae35) >>> 0; _0xmx = (_0xmx ^ (_0xmx >>> 13)) >>> 0; _0xh1[_0xj] = (_0xmx + _0xb2) >>> 0; } } const _0xsb = new Uint8Array(32); for (let _0xi = 0; _0xi < 8; ++_0xi) { _0xsb[_0xi * 4] = (_0xh1[_0xi] >>> 24) & 255; _0xsb[_0xi * 4 + 1] = (_0xh1[_0xi] >>> 16) & 255; _0xsb[_0xi * 4 + 2] = (_0xh1[_0xi] >>> 8) & 255; _0xsb[_0xi * 4 + 3] = _0xh1[_0xi] & 255; } const _0xh2 = _0xsh(_0xsb, 32); _0xsb.fill(0); _0xh1.fill(0); _0xd2 = new Uint8Array(32); for (let _0xi = 0; _0xi < 8; ++_0xi) { _0xd2[_0xi * 4] = (_0xh2[_0xi] >>> 24) & 255; _0xd2[_0xi * 4 + 1] = (_0xh2[_0xi] >>> 16) & 255; _0xd2[_0xi * 4 + 2] = (_0xh2[_0xi] >>> 8) & 255; _0xd2[_0xi * 4 + 3] = _0xh2[_0xi] & 255; } _0xh2.fill(0); _0xq = 61; break; } case 61: { for (let _0xi = 0; _0xi < 8; ++_0xi) { const _0xnb = (_0xd2[_0xi] ^ _0xd2[_0xi + 8] ^ _0xd2[_0xi + 16] ^ _0xd2[_0xi + 24] ^ ((_0xd2[(_0xi * 3) & 31] >>> (_0xi & 3)) & 255)) & 31, _0xdf = (_0xui[_0xi] ^ _0xnb) >>> 0; _0xs0 = (Math.imul(_0xs0 ^ _0xdf ^ Math.imul(_0xi, 0x9e3779b9), 0x85ebca6b) + 0x6d2b79f5) >>> 0; _0xs0 = (_0xs0 ^ (_0xs0 >>> 15)) >>> 0; _0xs1 = (Math.imul(_0xs1 ^ Math.imul(_0xdf, 0x045d9f3b) ^ Math.imul(_0xi + 9, 0x7feb352d), 0xc2b2ae35) + 0x3c6ef372) >>> 0; _0xs1 = (_0xs1 ^ (_0xs1 >>> 13)) >>> 0; _0xs2 = (Math.imul(_0xs2 ^ ((_0xdf << 7) | _0xdf) ^ Math.imul(_0xi + 17, 0x846ca68b), 0x27d4eb2d) + 0xa54ff53a) >>> 0; _0xs2 = (_0xs2 ^ (_0xs2 >>> 16)) >>> 0; } _0xd2.fill(0); _0xq = 0; break; } } } return [_0xs0, _0xs1, _0xs2]; }, "
    "_0xpu = (_0xs) => { const _0xc = String(_0xs || '').toUpperCase().replace(/[^A-Z0-9]/g, ''), _0xu = new Uint8Array(8); for (let _0xi = 0; _0xi < 8; ++_0xi) { if (_0xc.length !== 8) { _0xu[_0xi] = 255; continue; } const _0xk = _0xc.charCodeAt(_0xi); _0xu[_0xi] = (_0xk >= 65 && _0xk <= 72) ? (_0xk - 65) : (_0xk >= 74 && _0xk <= 78) ? (_0xk - 66) : (_0xk >= 80 && _0xk <= 90) ? (_0xk - 67) : (_0xk >= 50 && _0xk <= 57) ? (_0xk - 26) : 255; } return _0xu; }, "
    "_0xvf = (_0xraw, _0xnow) => { const _0xui = _0xpu(_0xraw), _0xr1 = _0xev(_0xnow, 0, 1, _0xui), _0xr2 = _0xev(_0xnow, 2, 3, _0xui), _0xr3 = _0xev(_0xnow, 4, 5, _0xui); _0xui.fill(0); const _0xm1 = _0xr1[0] === _0xg0, _0xm2 = !_0xm1 && _0xr2[0] === _0xg0, _0xm3 = !_0xm1 && !_0xm2 && _0xr3[0] === _0xg0; if (!_0xm1 && !_0xm2 && !_0xm3) return { m: 0, dc: null }; const _0xrs = _0xm3 ? _0xr3 : (_0xm2 ? _0xr2 : _0xr1), _0xs1 = _0xrs[1], _0xs2 = _0xrs[2], _0xak = new Uint32Array(8); for (let _0xi = 0; _0xi < 8; ++_0xi)_0xak[_0xi] = (_0xvk[_0xi] ^ (_0xi & 1 ? _0xs2 : _0xs1)) >>> 0; const _0xkw = (_0xwi) => { let _0xz = (_0xwi + 0x9e3779b9) >>> 0; _0xz = Math.imul(_0xz ^ (_0xz >>> 16), 0x85ebca6b) >>> 0; _0xz = Math.imul(_0xz ^ (_0xz >>> 13), 0xc2b2ae35) >>> 0; return ((_0xz ^ (_0xz >>> 16)) ^ _0xak[_0xwi & 7]) >>> 0; }; return { m: _0xm3 ? 3 : (_0xm2 ? 2 : 1), dc: (_0xsh) => { let _0xgo = 0; for (let _0xs = 0; _0xs < _0xsh.length; ++_0xs) { const _0xbf = _0xsh[_0xs], _0xsw = Math.floor(_0xgo / 4), _0xnw = Math.floor(_0xbf.byteLength / 4), _0xrm = _0xbf.byteLength % 4, _0xu = new Uint32Array(_0xbf.buffer, _0xbf.byteOffset, _0xnw); for (let _0xi = 0; _0xi < _0xnw; ++_0xi)_0xu[_0xi] = (_0xu[_0xi] ^ _0xkw(_0xsw + _0xi)) >>> 0; if (_0xrm > 0) { const _0xk = _0xkw(_0xsw + _0xnw), _0xbs = _0xnw * 4; for (let _0xb2 = 0; _0xb2 < _0xrm; ++_0xb2)_0xbf[_0xbs + _0xb2] ^= (_0xk >>> (_0xb2 * 8)) & 255; } _0xgo += _0xbf.byteLength; } _0xak.fill(0); } }; }; "
    "return { gs: _0xgs, vf: _0xvf }; }"
)


def measure_shard_total(vault_dir: str, prefix: str, fallback: int) -> int:
    total = 0
    for i in range(4):
        p = os.path.join(vault_dir, f"{prefix}_{i:02d}.bin")
        if os.path.exists(p):
            total += os.path.getsize(p)
    return total if total > 0 else fallback


def build_blob_and_g0(vault_key_words: list[int]):
    fh = fnv1a_nonws(JS_FUNC_SRC)
    g0, s1, s2 = compute_zero_diff_signatures(fh)

    num_peppers = len(ARCHIVE_PEPPERS)
    num_strings = len(VAULT_STRINGS)
    # Header words:
    #   0..63   : SHA256_K
    #   64..71  : SHA256_H0
    #   72..79  : masked vault_key_words (pre-XORed with s1/s2 so valid code recovers exact vault_key_words!)
    #   80..91  : 6 peppers x 2 words (offset, len)
    #   92..169 : 39 strings x 2 words (offset, len)
    header_word_count = 92 + num_strings * 2
    header_words = [0] * header_word_count

    for i in range(64):
        header_words[i] = u32(SHA256_K[i] ^ splitmix32(u32(fh ^ 0x3C6EF35F), i))
    for i in range(8):
        header_words[64 + i] = u32(SHA256_H0[i] ^ splitmix32(u32(fh ^ 0xA54FF539), i))
        vk_pre = u32(vault_key_words[i] ^ (s2 if (i & 1) else s1))
        header_words[72 + i] = u32(vk_pre ^ splitmix32(u32(fh ^ 0x510E527D), i))

    payload = bytearray()
    base_offset = header_word_count * 4
    chaff_idx = 0

    def add_chaff(n: int):
        nonlocal chaff_idx
        for _ in range(n):
            payload.append(splitmix32(u32(fh ^ 0xDEADBEEF), chaff_idx) & 0xFF)
            chaff_idx += 1

    add_chaff(19)
    for pid, pep in enumerate(ARCHIVE_PEPPERS):
        off = base_offset + len(payload)
        ln = len(pep)
        assert off < 16384 and ln < 64
        decoy_off = (splitmix32(u32(fh ^ 0xCAFEBABE), pid * 2) & ~16383) | off
        decoy_ln = (splitmix32(u32(fh ^ 0xCAFEBABE), pid * 2 + 1) & ~63) | ln
        header_words[80 + pid * 2] = u32(decoy_off ^ splitmix32(u32(fh ^ 0x9B05688C), pid * 2))
        header_words[80 + pid * 2 + 1] = u32(decoy_ln ^ splitmix32(u32(fh ^ 0x9B05688C), pid * 2 + 1))

        ks = splitmix32(u32(fh ^ 0x12345678), pid)
        for j, byte in enumerate(pep):
            mv = splitmix32(ks, off + j)
            payload.append((byte ^ ((mv ^ imul32(j, 0x85EBCA6B)) & 0xFF)) & 0xFF)
        add_chaff(9 + (pid * 5) % 11)

    for sid, txt in enumerate(VAULT_STRINGS):
        raw = txt.encode("utf-8")
        off = base_offset + len(payload)
        ln = len(raw)
        assert off < 16384 and ln < 2048, f"string {sid} out of bounds: off={off}, ln={ln}"
        decoy_off = (splitmix32(u32(fh ^ 0xFACEB00C), sid * 2) & ~16383) | off
        decoy_ln = (splitmix32(u32(fh ^ 0xFACEB00C), sid * 2 + 1) & ~2047) | ln
        header_words[92 + sid * 2] = u32(decoy_off ^ splitmix32(u32(fh ^ 0x1F83D9AB), sid * 2))
        header_words[92 + sid * 2 + 1] = u32(decoy_ln ^ splitmix32(u32(fh ^ 0x1F83D9AB), sid * 2 + 1))

        ks = splitmix32(u32(fh ^ 0x5BE0CD19), sid)
        for j, byte in enumerate(raw):
            mv = splitmix32(ks, off + j)
            payload.append((byte ^ ((mv ^ imul32(j, 0x045D9F3B)) & 0xFF)) & 0xFF)
        add_chaff(7 + (sid * 3) % 9)

    buf = bytearray()
    for w in header_words:
        buf.extend(struct.pack("<I", w))
    buf.extend(payload)
    return base64.b64encode(bytes(buf)).decode("ascii"), g0


def emit_gate_script(b64: str, g0: int, reel_bytes: int, tx_bytes: int, lib_bytes: int) -> str:
    return (
        f"!function () {{ "
        f"const _0x1a = '{b64}', "
        f"_0x1b = Uint8Array.from(atob(_0x1a), _0xc => _0xc.charCodeAt(0)), "
        f"_0xV = {JS_FUNC_SRC}, "
        f"_0xE = _0xV(_0x1b, 0x{g0:08x}), _0x1f = _0xE.gs, "
        f"_0x4c = async (_0xu, _0xcb) => {{ const _0xrp = await fetch(_0xu, {{ cache: _0x1f(16) }}); if (!_0xrp.ok) throw new Error(_0x1f(18) + _0xrp.status + ')'); if (!_0xrp.body || !_0xrp.body.getReader) {{ const _0xab = await _0xrp.arrayBuffer(), _0xar = new Uint8Array(_0xab); _0xcb(_0xar.byteLength); return _0xar; }} const _0xcl = parseInt(_0xrp.headers.get(_0x1f(17)) || '0', 10), _0xrd = _0xrp.body.getReader(), _0xck = []; let _0xtt = 0; for (; ;) {{ const {{ done: _0xdn, value: _0xvl }} = await _0xrd.read(); if (_0xdn) break; _0xck.push(_0xvl); _0xtt += _0xvl.byteLength; _0xcb(_0xvl.byteLength); }} const _0xmg = new Uint8Array(_0xcl > _0xtt ? _0xcl : _0xtt); let _0xps = 0; for (const _0xc of _0xck) {{ _0xmg.set(_0xc, _0xps); _0xps += _0xc.byteLength; }} return _0xmg.subarray(0, _0xtt); }}; "
        f"let _0x5a = null, _0x5b = !1; "
        f"const _0x5c = async () => {{ if (_0x5b) return; const _0xie = document.getElementById(_0x1f(4)), _0xse = document.getElementById(_0x1f(6)), _0xnow = Math.floor(Date.now() / 1e3), _0xrs = _0xE.vf(_0xie ? _0xie.value : '', _0xnow); if (!_0xrs.m || !_0xrs.dc) {{ if (typeof playGutsSound === 'function') playGutsSound(); _0xse.className = _0x1f(19); _0xse.textContent = _0x1f(20); return; }} _0x5b = !0; if (typeof playModemSound === 'function') playModemSound(); _0xse.className = _0x1f(21); _0xse.innerHTML = _0x1f(22); try {{ "
        f"const _0xm2 = _0xrs.m === 2, _0xm3 = _0xrs.m === 3, "
        f"_0xet = _0xm3 ? {lib_bytes} : (_0xm2 ? {tx_bytes} : {reel_bytes}), "
        f"_0xsids = _0xm3 ? [34, 35, 36, 37] : (_0xm2 ? [29, 30, 31, 32] : [0, 1, 2, 3]), "
        f"_0xhid = _0xm3 ? 38 : (_0xm2 ? 33 : 26); "
        f"let _0xlb = 0; const _0xup = (_0xdl) => {{ _0xlb += _0xdl; const _0xpc = Math.min(99, Math.round((_0xlb / _0xet) * 100)), _0xfl = document.getElementById(_0x1f(9)), _0xlb2 = document.getElementById(_0x1f(10)); if (_0xfl) _0xfl.style.width = _0xpc + '%'; if (_0xlb2) _0xlb2.textContent = _0x1f(23) + _0xpc + '%'; }}; "
        f"const _0xsh = await Promise.all(_0xsids.map(_0xk => _0x4c(_0x1f(_0xk), _0xup))); _0xrs.dc(_0xsh); if (_0x5a) URL.revokeObjectURL(_0x5a); _0x5a = URL.createObjectURL(new Blob(_0xsh, {{ type: _0x1f(24) }})); "
        f"const _0xgb = document.getElementById(_0x1f(7)); if (_0xgb) _0xgb.style.display = _0x1f(25); const _0xmt = document.getElementById(_0x1f(8)); _0xmt.innerHTML = _0x1f(_0xhid); const _0xpl = document.getElementById(_0x1f(11)); "
        f"const _0xdu = (_0xs, _0xk) => {{ const _0xb2 = Uint8Array.from(atob(_0xs), _0xc => _0xc.charCodeAt(0)), _0xo2 = new Uint8Array(_0xb2.length); for (let _0xi = 0; _0xi < _0xb2.length; ++_0xi) _0xo2[_0xi] = _0xb2[_0xi] ^ ((_0xk + _0xi * 37) & 255); return new TextDecoder().decode(_0xo2); }}; "
        f"const _0xyt = _0xm2 ? _0xdu('z7iFZkhaqoW2m2xKFqbPt9hPIAz75IqRXnMzy4yrlB8vIMb66zBxJ1j8jJJEaSZE', 0xA7) : _0xdu('MgvQuZ0pF3L7yLmFYxUC4IWrp15VNurcpsNscVn42eiQLx0a5tCgomsCNtubr3dA', 0x5A); "
        f"const _0xfp = ['Follow the breadcrumbs, cherished citizen', 'Step deeper down the conduit, Subject 13', 'The tape ends here... the trail does not', 'Pull the loose thread behind the curtain', 'Another frequency is waiting beyond the static', 'Keep digging \\u2014 Compliance is not watching this channel', 'Trace the next signal before it dissolves', 'Do not turn off the monitor \\u2014 proceed to the next clue', 'Unseal the next transmission, valued volunteer', 'There is more beyond the green phosphor']; "
        f"const _0xph = _0xfp[Math.floor(Math.random() * _0xfp.length)]; "
        f"if (_0xpl) {{ _0xpl.src = _0x5a; _0xpl.oncontextmenu = (_0xev) => {{ _0xev.preventDefault(); return !1; }}; const _0xlbl = '\\uD83D\\uDCFA \\u25BA [ ' + _0xph + ' ]'; const _0xonBtn = () => {{ if (typeof playClickSound === 'function') playClickSound(); }}; const _0xfw = document.createElement('div'); _0xfw.className = 'vault-followup-wrap'; if (_0xm3) {{ const _0xca1 = document.createElement('a'); _0xca1.className = 'btn-comic-followup'; _0xca1.href = 'assets/3MP1RE_Comic.pdf'; _0xca1.target = '_blank'; _0xca1.rel = 'noopener noreferrer'; _0xca1.textContent = '3MP1RE Comic'; _0xca1.addEventListener('click', _0xonBtn); _0xfw.appendChild(_0xca1); const _0xec1 = document.createElement('a'); _0xec1.className = 'btn-economy-followup'; _0xec1.href = 'assets/3MP1RE_Economy.png'; _0xec1.target = '_blank'; _0xec1.rel = 'noopener noreferrer'; _0xec1.textContent = '3MP1RE Economy'; _0xec1.addEventListener('click', _0xonBtn); _0xfw.appendChild(_0xec1); }} else {{ const _0xfa = document.createElement('a'); _0xfa.className = 'btn-yt-followup'; _0xfa.href = _0xyt; _0xfa.target = '_blank'; _0xfa.rel = 'noopener noreferrer'; _0xfa.textContent = _0xlbl; _0xfa.addEventListener('click', _0xonBtn); _0xfw.appendChild(_0xfa); if (_0xm2) {{ const _0xwa = document.createElement('a'); _0xwa.className = 'btn-word-followup'; _0xwa.href = 'https://www.kingjamesbibleonline.org/'; _0xwa.target = '_blank'; _0xwa.rel = 'noopener noreferrer'; _0xwa.textContent = 'The Word'; _0xwa.addEventListener('click', _0xonBtn); _0xfw.appendChild(_0xwa); }} }} let _0xeo = null; if (_0xpl.parentElement) {{ _0xpl.parentElement.style.position = 'relative'; _0xeo = document.createElement('div'); _0xeo.className = 'vault-end-overlay'; if (_0xm3) {{ const _0xst = document.createElement('div'); _0xst.className = 'vault-end-btn-stack'; const _0xca2 = document.createElement('a'); _0xca2.className = 'btn-comic-followup btn-yt-center'; _0xca2.href = 'assets/3MP1RE_Comic.pdf'; _0xca2.target = '_blank'; _0xca2.rel = 'noopener noreferrer'; _0xca2.textContent = '3MP1RE Comic'; _0xca2.addEventListener('click', _0xonBtn); _0xst.appendChild(_0xca2); const _0xec2 = document.createElement('a'); _0xec2.className = 'btn-economy-followup btn-yt-center'; _0xec2.style.marginTop = '0'; _0xec2.href = 'assets/3MP1RE_Economy.png'; _0xec2.target = '_blank'; _0xec2.rel = 'noopener noreferrer'; _0xec2.textContent = '3MP1RE Economy'; _0xec2.addEventListener('click', _0xonBtn); _0xst.appendChild(_0xec2); _0xeo.appendChild(_0xst); }} else {{ const _0xca = document.createElement('a'); _0xca.className = 'btn-yt-followup btn-yt-center'; _0xca.href = _0xyt; _0xca.target = '_blank'; _0xca.rel = 'noopener noreferrer'; _0xca.textContent = _0xlbl; _0xca.addEventListener('click', _0xonBtn); _0xeo.appendChild(_0xca); }} _0xpl.parentElement.appendChild(_0xeo); _0xpl.parentElement.insertAdjacentElement('afterend', _0xfw); }} _0xpl.addEventListener('play', () => {{ if (_0xeo) _0xeo.style.display = 'none'; }}); _0xpl.addEventListener('seeked', () => {{ if (_0xeo && !_0xpl.ended) _0xeo.style.display = 'none'; }}); _0xpl.addEventListener('ended', () => {{ if (document.fullscreenElement && document.exitFullscreen) {{ document.exitFullscreen().catch(() => {{}}); }} if (_0xeo) _0xeo.style.display = 'flex'; }}); }} "
        f"}} catch (_0xer) {{ _0x5b = !1; _0xse.className = _0x1f(19); _0xse.textContent = _0x1f(27) + (_0xer && _0xer.message ? _0xer.message : _0x1f(28)); }} }}; "
        f"const _0xi0 = document.getElementById(_0x1f(4)), _0xb0 = document.getElementById(_0x1f(5)); if (_0xi0) _0xi0.addEventListener(_0x1f(12), (_0xe) => {{ if (_0xe.key === _0x1f(13)) _0x5c(); }}); if (_0xb0) _0xb0.addEventListener(_0x1f(14), _0x5c); window.addEventListener(_0x1f(15), () => {{ if (_0x5a) {{ URL.revokeObjectURL(_0x5a); _0x5a = null; }} }}); "
        f"}}();"
    )


def verify_with_node(b64: str, g0: int, vault_key_words: list[int]):
    sample_plain = b"BUCK_FIFTY_LIBROTRON_3000_MP4_HEADER_VERIFICATION_BYTES!!"
    sample_enc = transform_chunk(sample_plain, 0, vault_key_words)
    enc_b64 = base64.b64encode(sample_enc).decode("ascii")
    plain_b64 = base64.b64encode(sample_plain).decode("ascii")

    test_epochs = [0, 179, 180, 1762737480, 1762737658, 1893456000]
    checks = []
    for ep in test_epochs:
        c1 = ref_generate_access_code(ep, 1)
        c2 = ref_generate_access_code(ep, 2)
        c3 = ref_generate_access_code(ep, 3)
        print(f"  epoch={ep:12d} | M1={c1} | M2={c2} | M3={c3}")
        checks.append((ep, 1, c1))
        checks.append((ep, 2, c2))
        checks.append((ep, 3, c3))

    node_lines = [
        f"const _0x1b = Uint8Array.from(Buffer.from('{b64}', 'base64'));",
        f"const _0xV = {JS_FUNC_SRC};",
        f"const _0xE = _0xV(_0x1b, 0x{g0:08x});",
        f"const expectPlain = Buffer.from('{plain_b64}', 'base64').toString('hex');",
        f"const encBytes = Uint8Array.from(Buffer.from('{enc_b64}', 'base64'));",
        "if (_0xE.gs(34) !== 'assets/vault/b50_lib_00.bin') { console.error('STR34_FAIL', _0xE.gs(34)); process.exit(1); }",
        "if (_0xE.gs(0) !== 'assets/vault/b50_reel_00.bin') { console.error('STR0_FAIL', _0xE.gs(0)); process.exit(1); }",
        "if (_0xE.gs(29) !== 'assets/vault/b50_tx_00.bin') { console.error('STR29_FAIL', _0xE.gs(29)); process.exit(1); }",
        "const bad = _0xE.vf('AAAA-BBBB', 1762737658); if (bad.m !== 0 || bad.dc !== null) { console.error('BAD_ACCEPTED'); process.exit(1); }",
    ]
    for ep, mode, code in checks:
        node_lines.append(
            f"{{ const r = _0xE.vf('{code}', {ep}); if (r.m !== {mode} || !r.dc) {{ console.error('AUTH_FAIL', {mode}, {ep}, '{code}', r); process.exit(1); }}"
            f" const cp = new Uint8Array(encBytes); r.dc([cp]); if (Buffer.from(cp).toString('hex') !== expectPlain) {{ console.error('DECRYPT_FAIL', {mode}, {ep}); process.exit(1); }} }}"
        )
    node_lines.append("console.log('ALL_3_VAULT_MODES_NODE_VERIFIED');")

    res = subprocess.run(["node", "-e", "\n".join(node_lines)], capture_output=True, text=True, check=True)
    print("Node.js parity & decrypt verification:", res.stdout.strip())


def main():
    parser = argparse.ArgumentParser(description="Build & update access.html 3-archive obfuscated gate.")
    parser.add_argument("--write", action="store_true", help="Write the regenerated script directly into access.html.")
    args = parser.parse_args()

    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    vault_dir = os.path.join(repo_root, "assets", "vault")
    vault_key_words = load_vault_key_words(repo_root)

    b64, g0 = build_blob_and_g0(vault_key_words)
    verify_with_node(b64, g0, vault_key_words)

    reel_bytes = measure_shard_total(vault_dir, "b50_reel", 81269765)
    tx_bytes = measure_shard_total(vault_dir, "b50_tx", 18784392)
    lib_bytes = measure_shard_total(vault_dir, "b50_lib", 65536)
    print(f"Shard sizes: b50_reel={reel_bytes}, b50_tx={tx_bytes}, b50_lib={lib_bytes}")

    script_body = emit_gate_script(b64, g0, reel_bytes, tx_bytes, lib_bytes)

    if args.write:
        access_path = os.path.join(repo_root, "access.html")
        with open(access_path, "r", encoding="utf-8") as f:
            html = f.read()
        pattern = r"(<script>\s*\r?\n\s*)!function \(\) \{.*?\}\(\);(\s*\r?\n\s*</script>)"
        m = re.search(pattern, html, re.S)
        if not m:
            raise RuntimeError("Could not locate existing obfuscated <script> block in access.html")
        new_html = html[:m.start()] + m.group(1) + script_body + m.group(2) + html[m.end():]
        with open(access_path, "w", encoding="utf-8", newline="") as f:
            f.write(new_html)
        print(f"Updated {access_path} cleanly.")


if __name__ == "__main__":
    main()
