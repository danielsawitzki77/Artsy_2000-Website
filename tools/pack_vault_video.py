import argparse
import hashlib
import json
import os
import struct
import subprocess
import sys

NUM_SHARDS = 4

SLOT_PREFIXES = {
    1: "b50_reel",
    2: "b50_tx",
    3: "b50_lib",
}


def load_vault_key_words(repo_root: str) -> list[int]:
    """Load the 8 x uint32 vault stream key words from B50_VAULT_KEY or untracked .vault_key.json."""
    env_val = os.environ.get("B50_VAULT_KEY", "").strip()
    if env_val:
        parts = [p.strip() for p in env_val.split(",") if p.strip()]
        if len(parts) != 8:
            raise ValueError("B50_VAULT_KEY must contain 8 comma-separated 32-bit integers.")
        return [int(p, 0) & 0xFFFFFFFF for p in parts]

    key_file = os.path.join(repo_root, ".vault_key.json")
    if not os.path.exists(key_file):
        raise FileNotFoundError(
            f"Missing local key file '{key_file}' and B50_VAULT_KEY env var is not set."
        )
    with open(key_file, "r", encoding="utf-8") as kf:
        data = json.load(kf)
    words = data.get("vault_key_words", [])
    if len(words) != 8:
        raise ValueError(".vault_key.json 'vault_key_words' must contain 8 32-bit integers.")
    return [(int(w, 0) if isinstance(w, str) else int(w)) & 0xFFFFFFFF for w in words]


def keystream_word(word_index: int, vault_key_words: list[int]) -> int:
    z = (word_index + 0x9E3779B9) & 0xFFFFFFFF
    z = ((z ^ (z >> 16)) * 0x85EBCA6B) & 0xFFFFFFFF
    z = ((z ^ (z >> 13)) * 0xC2B2AE35) & 0xFFFFFFFF
    z = (z ^ (z >> 16) ^ vault_key_words[word_index & 7]) & 0xFFFFFFFF
    return z


def transform_chunk(raw_bytes: bytes, global_byte_offset: int, vault_key_words: list[int]) -> bytes:
    assert global_byte_offset % 4 == 0
    start_word = global_byte_offset // 4
    n_words = len(raw_bytes) // 4
    rem = len(raw_bytes) % 4

    out = bytearray(len(raw_bytes))
    words = struct.unpack_from(f"<{n_words}I", raw_bytes, 0)
    enc_words = [w ^ keystream_word(start_word + i, vault_key_words) for i, w in enumerate(words)]
    struct.pack_into(f"<{n_words}I", out, 0, *enc_words)

    if rem > 0:
        kw = keystream_word(start_word + n_words, vault_key_words)
        base = n_words * 4
        for b in range(rem):
            out[base + b] = raw_bytes[base + b] ^ ((kw >> (b * 8)) & 0xFF)

    return bytes(out)


def pack_video_to_shards(src_path: str, prefix: str, vault_dir: str, vault_key_words: list[int]) -> int:
    with open(src_path, "rb") as f:
        src_data = f.read()

    total_len = len(src_data)
    src_sha256 = hashlib.sha256(src_data).hexdigest()
    print(f"Source MP4 ({prefix}): {total_len} bytes, SHA256={src_sha256}")

    # Align shard boundaries to 4-byte multiples
    raw_shard_size = ((total_len // NUM_SHARDS) + 3) & ~3

    reassembled = bytearray()
    offset = 0
    for idx in range(NUM_SHARDS):
        end = total_len if idx == NUM_SHARDS - 1 else min(total_len, offset + raw_shard_size)
        chunk = src_data[offset:end]
        enc = transform_chunk(chunk, offset, vault_key_words)
        shard_path = os.path.join(vault_dir, f"{prefix}_{idx:02d}.bin")
        with open(shard_path, "wb") as sf:
            sf.write(enc)
        print(f"  Wrote {shard_path} ({len(enc)} bytes, offset={offset})")

        # Round-trip verify
        dec = transform_chunk(enc, offset, vault_key_words)
        reassembled.extend(dec)
        offset = end

    dec_sha256 = hashlib.sha256(reassembled).hexdigest()
    assert dec_sha256 == src_sha256, "Decryption roundtrip mismatch!"
    print(f"Verified round-trip SHA256 match ({len(reassembled)} bytes).")
    return total_len


def main():
    parser = argparse.ArgumentParser(
        description="Encrypt and shard Buck-Fifty Level-Omega vault MP4 videos into assets/vault/*.bin."
    )
    parser.add_argument(
        "--slot",
        type=int,
        choices=[1, 2, 3],
        help="Vault video slot to pack: 1=b50_reel (What the Buck?!?), 2=b50_tx (Transaction), 3=b50_lib (3MP1RE / Libr-O-Tron 3000).",
    )
    parser.add_argument(
        "--input",
        type=str,
        help="Input MP4 file path (required when --slot is specified).",
    )
    parser.add_argument(
        "--no-rebuild-gate",
        action="store_true",
        help="Skip automatically regenerating access.html progress byte counts via build_access_gate_blob.py.",
    )
    args = parser.parse_args()

    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    vault_key_words = load_vault_key_words(repo_root)
    vault_dir = os.path.join(repo_root, "assets", "vault")
    os.makedirs(vault_dir, exist_ok=True)

    packed_any = False
    if args.slot is not None:
        if not args.input:
            parser.error("--input <mp4_path> is required when using --slot.")
        if not os.path.exists(args.input):
            raise FileNotFoundError(f"Input MP4 not found: {args.input}")
        pack_video_to_shards(args.input, SLOT_PREFIXES[args.slot], vault_dir, vault_key_words)
        packed_any = True
    else:
        default_desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        src_path = os.environ.get("B50_VAULT_SRC_MP4", os.path.join(default_desktop, "BF_History.mp4"))
        tx_src_path = os.environ.get("B50_TX_SRC_MP4", os.path.join(default_desktop, "Transaction.mp4"))
        lib_src_path = os.environ.get("B50_LIB_SRC_MP4", os.path.join(default_desktop, "LibrOTron.mp4"))

        if os.path.exists(src_path):
            pack_video_to_shards(src_path, "b50_reel", vault_dir, vault_key_words)
            packed_any = True
        if os.path.exists(tx_src_path):
            pack_video_to_shards(tx_src_path, "b50_tx", vault_dir, vault_key_words)
            packed_any = True
        if os.path.exists(lib_src_path):
            pack_video_to_shards(lib_src_path, "b50_lib", vault_dir, vault_key_words)
            packed_any = True

    if packed_any and not args.no_rebuild_gate:
        gate_builder = os.path.join(os.path.dirname(__file__), "build_access_gate_blob.py")
        if os.path.exists(gate_builder):
            print("Updating access.html encrypted gate script with refreshed shard sizes...")
            subprocess.run([sys.executable, gate_builder, "--write"], check=True)


if __name__ == "__main__":
    main()
