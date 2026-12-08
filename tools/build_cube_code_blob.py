#!/usr/bin/env python3
"""
Builds the self-hashed SplitMix32-masked obfuscated JS generator snippet for
Buck-Fifty Hypercube Centrifuge 2000 (cube.html) 5-minute temporal achievement codes.

Uses the exact same cryptographic construction as access.html <-> TemporalAccessCode.h:
  - 5-minute UTC window (300 seconds, 288 slots/day)
  - Canonical input: "{pepperA}|{windowIndex}|{YYYY}-{MM}-{DD}|T{slotOfDay:03d}|{pepperB}"
  - SHA-256 pass 1 -> 29-round keyed ARX state hardening -> SHA-256 pass 2
  - Folded 32-byte digest -> 4 non-zero hex byte pairs formatted "XX-XX-XX-XX"
  - Zero plaintext peppers or SHA-256 constants in the emitted JS; binary table is
    masked against FNV1a self-hash of the runtime function body + SplitMix32.
"""

import base64
import hashlib
import os
import struct
import subprocess
import sys

CUBE_WINDOW_SECONDS = 300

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

# 6 peppers (3 tiers x 2 peppers: [tier0A, tier0B, tier1A, tier1B, tier2A, tier2B])
CUBE_PEPPERS = [
    b"B50-CUBE-CENTRIFUGE-1K-KILO-1996",
    b"SUBLEVEL4-TORQUE-VAULT-0x1000-S13",
    b"B50-CUBE-CENTRIFUGE-100K-OMEGA-96",
    b"IRIS-VORTEX-TELEMETRY-0x186A0-S13",
    b"B50-CUBE-CENTRIFUGE-10M-GIGA-1996",
    b"PER-DIEM-SINGULARITY-0x989680-S13",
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


def ref_generate_cube_code(epoch_seconds: int, tier: int) -> str:
    assert tier in (0, 1, 2)
    pepper_a = CUBE_PEPPERS[tier * 2].decode("ascii")
    pepper_b = CUBE_PEPPERS[tier * 2 + 1].decode("ascii")
    w = epoch_seconds // CUBE_WINDOW_SECONDS
    slot_start = w * CUBE_WINDOW_SECONDS
    total_days = slot_start // 86400
    slot_of_day = (slot_start % 86400) // CUBE_WINDOW_SECONDS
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

    buf32 = struct.pack(">8I", *st)
    digest = hashlib.sha256(buf32).digest()

    out_bytes = []
    for i in range(4):
        extra = (digest[(i * 7 + 5) & 31] >> (i & 3)) & 0xFF
        v = (
            digest[i] ^ digest[i + 4] ^ digest[i + 8] ^ digest[i + 12] ^
            digest[i + 16] ^ digest[i + 20] ^ digest[i + 24] ^ digest[i + 28] ^ extra
        ) & 0xFF
        if v == 0:
            v = (0xA5 ^ (i * 0x17)) & 0xFF
        out_bytes.append(v)

    return "-".join(f"{b:02X}" for b in out_bytes)


# Exact runtime function body (self-hashed via _0xCubeSelf.toString() ignoring ASCII <= 32)
JS_FUNC_SRC = (
    "function _0xCubeSelf(_0xb){"
    "const _0xid=_0xCubeSelf.toString();"
    "let _0xfh=0x811c9dc5>>>0;"
    "for(let _0xi=0;_0xi<_0xid.length;++_0xi){const _0xc=_0xid.charCodeAt(_0xi);if(_0xc>32)_0xfh=Math.imul(_0xfh^_0xc,0x01000193)>>>0;}"
    "const _0xsm=(_0xs,_0xi)=>{let _0xm=(_0xs+Math.imul(_0xi+1,0x9e3779b9))>>>0;_0xm=Math.imul(_0xm^(_0xm>>>16),0x7feb352d)>>>0;_0xm=Math.imul(_0xm^(_0xm>>>15),0x846ca68b)>>>0;return(_0xm^(_0xm>>>16))>>>0;},"
    "_0xrd=(_0xidx)=>{const _0xo=_0xidx*4;return(_0xb[_0xo]|(_0xb[_0xo+1]<<8)|(_0xb[_0xo+2]<<16)|(_0xb[_0xo+3]<<24))>>>0;},"
    "_0xrr=(_0xx,_0xn)=>((_0xx>>>_0xn)|(_0xx<<(32-_0xn)))>>>0,"
    "_0xkt=new Uint32Array(64),_0xh0=new Uint32Array(8);"
    "for(let _0xi=0;_0xi<64;++_0xi)_0xkt[_0xi]=(_0xrd(_0xi)^_0xsm((_0xfh^0x3c6ef35f)>>>0,_0xi))>>>0;"
    "for(let _0xi=0;_0xi<8;++_0xi)_0xh0[_0xi]=(_0xrd(64+_0xi)^_0xsm((_0xfh^0xa54ff539)>>>0,_0xi))>>>0;"
    "const _0xwp=(_0xpid,_0xdst,_0xdpos)=>{const _0xo=((_0xrd(72+_0xpid*2)^_0xsm((_0xfh^0x9b05688c)>>>0,_0xpid*2))>>>0)&8191,_0xl=((_0xrd(73+_0xpid*2)^_0xsm((_0xfh^0x9b05688c)>>>0,_0xpid*2+1))>>>0)&63,_0xks=_0xsm((_0xfh^0x12345678)>>>0,_0xpid);for(let _0xj=0;_0xj<_0xl;++_0xj){const _0xm=_0xsm(_0xks,_0xo+_0xj);_0xdst[_0xdpos+_0xj]=(_0xb[(_0xo+_0xj)%_0xb.length]^((_0xm^Math.imul(_0xj,0x85ebca6b))&255))&255;}return _0xdpos+_0xl;},"
    "_0xsh=(_0xm,_0xl)=>{const _0xbh=Math.floor((_0xl*8)/4294967296)>>>0,_0xbl=(_0xl*8)>>>0,_0xrm=(_0xl+9)%64,_0xpz=_0xrm===0?0:64-_0xrm,_0xtl=_0xl+1+_0xpz+8,_0xp=new Uint8Array(_0xtl);for(let _0xi=0;_0xi<_0xl;++_0xi)_0xp[_0xi]=_0xm[_0xi];_0xp[_0xl]=128;_0xp[_0xtl-8]=(_0xbh>>>24)&255;_0xp[_0xtl-7]=(_0xbh>>>16)&255;_0xp[_0xtl-6]=(_0xbh>>>8)&255;_0xp[_0xtl-5]=_0xbh&255;_0xp[_0xtl-4]=(_0xbl>>>24)&255;_0xp[_0xtl-3]=(_0xbl>>>16)&255;_0xp[_0xtl-2]=(_0xbl>>>8)&255;_0xp[_0xtl-1]=_0xbl&255;const _0xh=new Uint32Array(_0xh0),_0xw=new Uint32Array(64);for(let _0xo=0;_0xo<_0xtl;_0xo+=64){for(let _0xi=0;_0xi<16;++_0xi){const _0xj=_0xo+_0xi*4;_0xw[_0xi]=((_0xp[_0xj]<<24)|(_0xp[_0xj+1]<<16)|(_0xp[_0xj+2]<<8)|_0xp[_0xj+3])>>>0;}for(let _0xi=16;_0xi<64;++_0xi){const _0xs0=(_0xrr(_0xw[_0xi-15],7)^_0xrr(_0xw[_0xi-15],18)^(_0xw[_0xi-15]>>>3))>>>0,_0xs1=(_0xrr(_0xw[_0xi-2],17)^_0xrr(_0xw[_0xi-2],19)^(_0xw[_0xi-2]>>>10))>>>0;_0xw[_0xi]=(_0xw[_0xi-16]+_0xs0+_0xw[_0xi-7]+_0xs1)>>>0;}let _0x0=_0xh[0],_0x1=_0xh[1],_0x2=_0xh[2],_0x3=_0xh[3],_0x4=_0xh[4],_0x5=_0xh[5],_0x6=_0xh[6],_0x7=_0xh[7];for(let _0xi=0;_0xi<64;++_0xi){const _0xu=(_0xrr(_0x4,6)^_0xrr(_0x4,11)^_0xrr(_0x4,25))>>>0,_0xch=((_0x4&_0x5)^((~_0x4)&_0x6))>>>0,_0xt1=(_0x7+_0xu+_0xch+_0xkt[_0xi]+_0xw[_0xi])>>>0,_0xv=(_0xrr(_0x0,2)^_0xrr(_0x0,13)^_0xrr(_0x0,22))>>>0,_0xmj=((_0x0&_0x1)^(_0x0&_0x2)^(_0x1&_0x2))>>>0,_0xt2=(_0xv+_0xmj)>>>0;_0x7=_0x6;_0x6=_0x5;_0x5=_0x4;_0x4=(_0x3+_0xt1)>>>0;_0x3=_0x2;_0x2=_0x1;_0x1=_0x0;_0x0=(_0xt1+_0xt2)>>>0;}for(let _0xi=0;_0xi<8;++_0xi)_0xh[_0xi]=(_0xh[_0xi]+[_0x0,_0x1,_0x2,_0x3,_0x4,_0x5,_0x6,_0x7][_0xi])>>>0;}_0xp.fill(0);_0xw.fill(0);return _0xh;},"
    "_0xwn=(_0xbuf,_0xpos,_0xval,_0xpad)=>{const _0xs=String(_0xval);for(let _0xi=_0xs.length;_0xi<_0xpad;++_0xi)_0xbuf[_0xpos++]=48;for(let _0xi=0;_0xi<_0xs.length;++_0xi)_0xbuf[_0xpos++]=_0xs.charCodeAt(_0xi);return _0xpos;},"
    "_0xgn=(_0xtr,_0xt)=>{const _0xti=(_0xtr|0);if(_0xti<0||_0xti>2)return'00-00-00-00';const _0xw=Math.floor(_0xt/300),_0xss=_0xw*300,_0xtd2=Math.floor(_0xss/86400),_0xsd=Math.floor((_0xss%86400)/300),_0xz=_0xtd2+719468,_0xe=Math.floor((_0xz>=0?_0xz:_0xz-146096)/146097),_0xo=_0xz-_0xe*146097,_0xy=Math.floor((_0xo-Math.floor(_0xo/1460)+Math.floor(_0xo/36524)-Math.floor(_0xo/146096))/365);let _0xyr=_0xy+_0xe*400;const _0xdy=_0xo-(365*_0xy+Math.floor(_0xy/4)-Math.floor(_0xy/100)),_0xmp=Math.floor((5*_0xdy+2)/153),_0xda=_0xdy-Math.floor((153*_0xmp+2)/5)+1,_0xmo=_0xmp<10?_0xmp+3:_0xmp-9;if(_0xmo<=2)_0xyr+=1;const _0xcb=new Uint8Array(128);let _0xp=0;_0xp=_0xwp(_0xti*2,_0xcb,_0xp);_0xcb[_0xp++]=124;_0xp=_0xwn(_0xcb,_0xp,_0xw,0);_0xcb[_0xp++]=124;_0xp=_0xwn(_0xcb,_0xp,_0xyr,4);_0xcb[_0xp++]=45;_0xp=_0xwn(_0xcb,_0xp,_0xmo,2);_0xcb[_0xp++]=45;_0xp=_0xwn(_0xcb,_0xp,_0xda,2);_0xcb[_0xp++]=124;_0xcb[_0xp++]=84;_0xp=_0xwn(_0xcb,_0xp,_0xsd,3);_0xcb[_0xp++]=124;_0xp=_0xwp(_0xti*2+1,_0xcb,_0xp);const _0xh1=_0xsh(_0xcb,_0xp);_0xcb.fill(0);const _0xtw=(Math.imul(_0xw>>>0,0x9e3779b9)^Math.imul(_0xsd>>>0,0x85ebca6b)^0xb501996d)>>>0;for(let _0xr=0;_0xr<29;++_0xr){let _0xrk=(_0xtw+Math.imul(_0xr+1,0x7feb352d))>>>0;_0xrk=(_0xrk^(_0xrk>>>16))>>>0;_0xrk=Math.imul(_0xrk,0x846ca68b)>>>0;_0xrk=(_0xrk^(_0xrk>>>15))>>>0;for(let _0xj=0;_0xj<8;++_0xj){const _0xa=_0xh1[_0xj],_0xb2=_0xh1[(_0xj+3)&7],_0xc=_0xh1[(_0xj+7)&7];let _0xmx=((_0xa+_0xrk+Math.imul(_0xj,0x045d9f3b))>>>0)^_0xrr(_0xb2,25)^_0xrr(_0xc,11);_0xmx=(_0xmx^(_0xmx>>>16))>>>0;_0xmx=Math.imul(_0xmx,0xc2b2ae35)>>>0;_0xmx=(_0xmx^(_0xmx>>>13))>>>0;_0xh1[_0xj]=(_0xmx+_0xb2)>>>0;}}const _0xsb=new Uint8Array(32);for(let _0xi=0;_0xi<8;++_0xi){_0xsb[_0xi*4]=(_0xh1[_0xi]>>>24)&255;_0xsb[_0xi*4+1]=(_0xh1[_0xi]>>>16)&255;_0xsb[_0xi*4+2]=(_0xh1[_0xi]>>>8)&255;_0xsb[_0xi*4+3]=_0xh1[_0xi]&255;}const _0xh2=_0xsh(_0xsb,32);_0xsb.fill(0);_0xh1.fill(0);const _0xd2=new Uint8Array(32);for(let _0xi=0;_0xi<8;++_0xi){_0xd2[_0xi*4]=(_0xh2[_0xi]>>>24)&255;_0xd2[_0xi*4+1]=(_0xh2[_0xi]>>>16)&255;_0xd2[_0xi*4+2]=(_0xh2[_0xi]>>>8)&255;_0xd2[_0xi*4+3]=_0xh2[_0xi]&255;}_0xh2.fill(0);const _0xhx='0123456789ABCDEF';let _0xout='';for(let _0xi=0;_0xi<4;++_0xi){const _0xex=(_0xd2[(_0xi*7+5)&31]>>>(_0xi&3))&255;let _0xv=(_0xd2[_0xi]^_0xd2[_0xi+4]^_0xd2[_0xi+8]^_0xd2[_0xi+12]^_0xd2[_0xi+16]^_0xd2[_0xi+20]^_0xd2[_0xi+24]^_0xd2[_0xi+28]^_0xex)&255;if(_0xv===0)_0xv=(0xa5^(_0xi*0x17))&255;if(_0xi>0)_0xout+='-';_0xout+=_0xhx[(_0xv>>>4)&15]+_0xhx[_0xv&15];}_0xd2.fill(0);return _0xout;};"
    "return{gen:_0xgn,rem:(_0xt)=>300-(((Math.floor(_0xt)%300)+300)%300)};}"
)


def build_blob() -> str:
    fh = fnv1a_nonws(JS_FUNC_SRC)
    # Header words:
    #   0..63  : SHA256_K[0..63] masked with splitmix32(fh ^ 0x3C6EF35F, i)
    #   64..71 : SHA256_H0[0..7] masked with splitmix32(fh ^ 0xA54FF539, i)
    #   72..83 : 6 peppers x 2 words (offset, length) masked with splitmix32(fh ^ 0x9B05688C, ...)
    # Payload bytes start at 84 * 4 = 336 (padded with deterministic noise between segments)
    header_words = [0] * 84
    for i in range(64):
        header_words[i] = u32(SHA256_K[i] ^ splitmix32(u32(fh ^ 0x3C6EF35F), i))
    for i in range(8):
        header_words[64 + i] = u32(SHA256_H0[i] ^ splitmix32(u32(fh ^ 0xA54FF539), i))

    payload = bytearray()
    base_offset = len(header_words) * 4

    # Deterministic chaff generator for padding between peppers
    chaff_idx = 0

    def add_chaff(n: int):
        nonlocal chaff_idx
        for _ in range(n):
            payload.append(splitmix32(u32(fh ^ 0xDEADBEEF), chaff_idx) & 0xFF)
            chaff_idx += 1

    add_chaff(17)
    for pid, pep in enumerate(CUBE_PEPPERS):
        off = base_offset + len(payload)
        ln = len(pep)
        # Mask offset & length with high decoy bits outside &8191 / &63
        decoy_off = (splitmix32(u32(fh ^ 0xCAFEBABE), pid * 2) & ~8191) | off
        decoy_ln = (splitmix32(u32(fh ^ 0xCAFEBABE), pid * 2 + 1) & ~63) | ln
        header_words[72 + pid * 2] = u32(decoy_off ^ splitmix32(u32(fh ^ 0x9B05688C), pid * 2))
        header_words[72 + pid * 2 + 1] = u32(decoy_ln ^ splitmix32(u32(fh ^ 0x9B05688C), pid * 2 + 1))

        ks = splitmix32(u32(fh ^ 0x12345678), pid)
        for j, byte in enumerate(pep):
            m = splitmix32(ks, off + j)
            enc = (byte ^ ((m ^ imul32(j, 0x85EBCA6B)) & 0xFF)) & 0xFF
            payload.append(enc)
        add_chaff(11 + (pid * 5) % 13)

    buf = bytearray()
    for w in header_words:
        buf.extend(struct.pack("<I", w))
    buf.extend(payload)
    return base64.b64encode(bytes(buf)).decode("ascii")


def emit_js_snippet() -> str:
    b64 = build_blob()
    return (
        f"const _0xCubeVault=(function(){{"
        f"const _0x1c='{b64}',"
        f"_0x1d=Uint8Array.from(atob(_0x1c),_0xc=>_0xc.charCodeAt(0));"
        f"return({JS_FUNC_SRC})(_0x1d);"
        f"}})();"
    )


def main():
    snippet = emit_js_snippet()
    test_epochs = [0, 299, 300, 1762737480, 1762737599, 1762737600, 1762737658, 1893456000]
    print("=== REFERENCE TEST VECTORS ===")
    vectors = []
    for ep in test_epochs:
        row = [ref_generate_cube_code(ep, t) for t in range(3)]
        vectors.append((ep, row))
        print(f"  epoch={ep:12d} | T0={row[0]} | T1={row[1]} | T2={row[2]}")

    # Cross-verify in Node.js if available!
    node_script = snippet + "\n"
    for ep, row in vectors:
        for t in range(3):
            node_script += (
                f"if(_0xCubeVault.gen({t},{ep})!=='{row[t]}')"
                f"{{console.error('MISMATCH',{t},{ep},_0xCubeVault.gen({t},{ep}),'{row[t]}');process.exit(1);}}\n"
            )
    node_script += "console.log('NODE_PARITY_OK');\n"
    try:
        res = subprocess.run(["node", "-e", node_script], capture_output=True, text=True, check=True)
        print("Node.js parity verification:", res.stdout.strip())
    except FileNotFoundError:
        print("WARNING: node not found in PATH; skipped Node parity check.")
    except subprocess.CalledProcessError as exc:
        print("NODE PARITY FAILED:", exc.stdout, exc.stderr)
        sys.exit(1)

    print("\n=== EMITTED OBFUSCATED JS SNIPPET ===")
    print(snippet)


if __name__ == "__main__":
    main()
