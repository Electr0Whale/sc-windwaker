"""Extract and repack Wii U BFLIM textures inside Title_00.szs."""

import argparse
import math
import os
import struct
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bc4
import gx2_addr
import sarc

DIFF_TEXTURES = [
    "timg/TitleLogoZelda_00^l.bflim",
    "timg/TitleLogoZeldaRuby_00^l.bflim",
    "timg/TitleLogoWindwaker_00^l.bflim",
    "timg/TitleLogoWindwakerMask_00^s.bflim",
    "timg/TitleLogoWindwakerJ_00^l.bflim",
    "timg/TitleLogoWindwakerJMask_00^s.bflim",
]


def parse_bflim(data: bytes):
    flim_off = len(data) - 40
    magic, bom, hdr_len, ver, file_size, num_blk = struct.unpack(
        ">4sHHIIH", data[flim_off : flim_off + 18]
    )
    if magic != b"FLIM":
        raise ValueError(f"Not a BFLIM file (magic={magic!r})")
    imag_off = flim_off + hdr_len
    imagic, isize, w, h, align, fmt, swiz_rot, data_size = struct.unpack(
        ">4sIHHHBBI", data[imag_off : imag_off + 20]
    )
    if imagic != b"imag":
        raise ValueError(f"Missing imag chunk (imagic={imagic!r})")
    tile_mode = swiz_rot & 0x1F
    swizzle = swiz_rot >> 5
    return {
        "width": w,
        "height": h,
        "align": align,
        "fmt": fmt,
        "tile_mode": tile_mode,
        "swizzle": swizzle,
        "data_size": data_size,
        "header": data[flim_off:],
        "pixels": data[:data_size],
    }


def decode_bc4_block(block: bytes):
    a0, a1 = block[0], block[1]
    palette = [a0, a1, 0, 0, 0, 0, 0, 0]
    if a0 > a1:
        for i in range(1, 7):
            palette[i + 1] = ((7 - i) * a0 + i * a1 + 3) // 7
    else:
        for i in range(1, 5):
            palette[i + 1] = ((5 - i) * a0 + i * a1 + 2) // 5
        palette[6] = 0
        palette[7] = 255
    bits = int.from_bytes(block[2:8], "little")
    return [palette[(bits >> (3 * i)) & 7] for i in range(16)]


def bflim_to_image(data: bytes) -> Image.Image:
    info = parse_bflim(data)
    w, h = info["width"], info["height"]
    fmt = info["fmt"]
    tile_mode = info["tile_mode"]
    swizzle = info["swizzle"]
    raw = info["pixels"]

    if fmt == 0x14:  # RGBA8_SRGB / RGBA8_UNORM
        pw = math.ceil(w / 32) * 32
        ph = math.ceil(h / 16) * 16
        untiled = gx2_addr.untile(raw, pw, ph, 32, tile_mode, swizzle)
        img = Image.frombytes("RGBA", (pw, ph), untiled)
        return img.crop((0, 0, w, h))
    elif fmt == 0x10:  # BC4_UNORM
        bw = math.ceil(w / 4)
        bh = math.ceil(h / 4)
        pw = math.ceil(bw / 32) * 32
        ph = math.ceil(bh / 16) * 16
        untiled = gx2_addr.untile(raw, pw, ph, 64, tile_mode, swizzle)
        out = bytearray(pw * 4 * ph * 4)
        stride = pw * 4
        for by in range(bh):
            for bx in range(bw):
                off = (by * pw + bx) * 8
                vals = decode_bc4_block(untiled[off : off + 8])
                for py in range(4):
                    row_off = (by * 4 + py) * stride + bx * 4
                    out[row_off : row_off + 4] = bytes(vals[py * 4 : py * 4 + 4])
        img = Image.frombytes("L", (pw * 4, ph * 4), bytes(out))
        return img.crop((0, 0, w, h))
    else:
        raise ValueError(f"Unsupported BFLIM format: 0x{fmt:02x}")


def image_to_bflim(img: Image.Image, template_bflim: bytes) -> bytes:
    info = parse_bflim(template_bflim)
    w, h = info["width"], info["height"]
    fmt = info["fmt"]
    tile_mode = info["tile_mode"]
    swizzle = info["swizzle"]

    if img.size != (w, h):
        raise ValueError(
            f"Image size {img.size} does not match BFLIM dimensions {(w, h)}"
        )

    if fmt == 0x14:
        rgba = img.convert("RGBA")
        pw = math.ceil(w / 32) * 32
        ph = math.ceil(h / 16) * 16
        canvas = Image.new("RGBA", (pw, ph), (0, 0, 0, 0))
        canvas.paste(rgba, (0, 0))
        tiled = gx2_addr.tile(canvas.tobytes(), pw, ph, 32, tile_mode, swizzle)
    elif fmt == 0x10:
        gray = img.convert("L")
        bw = math.ceil(w / 4)
        bh = math.ceil(h / 4)
        pw = math.ceil(bw / 32) * 32
        ph = math.ceil(bh / 16) * 16
        canvas = Image.new("L", (pw * 4, ph * 4), 0)
        canvas.paste(gray, (0, 0))
        import numpy as np

        arr = np.frombuffer(canvas.tobytes(), dtype=np.uint8).reshape(ph * 4, pw * 4)
        encoded = bc4.encode(arr)
        tiled = gx2_addr.tile(encoded, pw, ph, 64, tile_mode, swizzle)
    else:
        raise ValueError(f"Unsupported BFLIM format: 0x{fmt:02x}")

    if len(tiled) != info["data_size"]:
        raise ValueError(
            f"Tiled size {len(tiled)} != expected {info['data_size']}"
        )
    return tiled + info["header"]


def cmd_extract(args):
    entries, _ = sarc.load_archive(args.szs)
    entry_map = dict(entries)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    targets = (
        [k for k in entry_map if k.endswith(".bflim")]
        if args.all
        else [k for k in DIFF_TEXTURES if k in entry_map]
    )
    for name in targets:
        img = bflim_to_image(entry_map[name])
        stem = Path(name).stem  # e.g. TitleLogoZelda_00^l
        out_path = out_dir / f"{stem}.png"
        img.save(out_path)
        print(f"Extracted {name} -> {out_path} ({img.size[0]}x{img.size[1]}, {img.mode})")


def swap_bflyt_jp_layout(bflyt: bytes) -> bytes:
    """Swap pan1 names 'N_TitleLogo_00' <-> 'N_TitleLogo_00_JpJa' in Title_00.bflyt."""
    magic, bom, hdr_len, ver, file_size, num_sec = struct.unpack(">4sHHIIH", bflyt[:18])
    if magic != b"FLYT":
        raise ValueError(f"Not a BFLYT file (magic={magic!r})")

    buf = bytearray(bflyt)
    off = hdr_len
    swapped_us = 0
    swapped_jp = 0
    name_us = b"N_TitleLogo_00".ljust(24, b"\x00")
    name_jp = b"N_TitleLogo_00_JpJa".ljust(24, b"\x00")

    for _ in range(num_sec):
        smagic, ssize = struct.unpack(">4sI", buf[off : off + 8])
        if smagic == b"pan1":
            cur = bytes(buf[off + 12 : off + 36])
            if cur == name_us:
                buf[off + 12 : off + 36] = name_jp
                swapped_us += 1
            elif cur == name_jp:
                buf[off + 12 : off + 36] = name_us
                swapped_jp += 1
        off += ssize

    if swapped_us != 1 or swapped_jp != 1:
        raise RuntimeError(
            f"Expected 1 N_TitleLogo_00 and 1 N_TitleLogo_00_JpJa pan1, got {swapped_us}/{swapped_jp}"
        )
    return bytes(buf)


def cmd_repack(args):
    raw_base = Path(args.base_szs).read_bytes()
    is_yaz0 = raw_base[:4] == b"Yaz0"
    orig_sarc = sarc.yaz0_decompress(raw_base) if is_yaz0 else raw_base
    orig_align = sarc.sarc_alignment(orig_sarc)
    entries = sarc.sarc_read(orig_sarc)
    in_dir = Path(args.in_dir)
    new_entries = []
    replaced = 0
    swapped_layout = False
    for name, data in entries:
        if name.endswith(".bflim"):
            stem = Path(name).stem
            png_path = in_dir / f"{stem}.png"
            if png_path.exists():
                img = Image.open(png_path)
                data = image_to_bflim(img, data)
                replaced += 1
                print(f"Repacked {png_path} -> {name}")
        elif args.swap_jp_layout and name == "blyt/Title_00.bflyt":
            data = swap_bflyt_jp_layout(data)
            swapped_layout = True
            print(f"Swapped N_TitleLogo_00 <-> N_TitleLogo_00_JpJa in {name}")
        new_entries.append((name, data))

    if replaced == 0 and not swapped_layout:
        raise RuntimeError(f"No matching PNG files found in {in_dir}")
    if args.swap_jp_layout and not swapped_layout:
        raise RuntimeError("blyt/Title_00.bflyt not found in archive")

    sarc_bytes = sarc.sarc_write(new_entries, padding=orig_align)
    out_bytes = sarc.yaz0_compress(sarc_bytes) if is_yaz0 else sarc_bytes
    Path(args.out_szs).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out_szs).write_bytes(out_bytes)
    print(
        f"Wrote {args.out_szs} ({len(out_bytes)} bytes, align={orig_align}, "
        f"{replaced} textures replaced, jp_layout={swapped_layout})"
    )


def main():
    p = argparse.ArgumentParser(description="Extract/repack Title_00.szs BFLIM textures")
    sub = p.add_subparsers(dest="cmd", required=True)

    pe = sub.add_parser("extract")
    pe.add_argument("szs", help="Path to Title_00.szs")
    pe.add_argument("out_dir", help="Output directory for PNG files")
    pe.add_argument("--all", action="store_true", help="Extract all .bflim textures")
    pe.set_defaults(func=cmd_extract)

    pr = sub.add_parser("repack")
    pr.add_argument("base_szs", help="Base Title_00.szs")
    pr.add_argument("in_dir", help="Directory containing edited PNG files")
    pr.add_argument("out_szs", help="Output Title_00.szs")
    pr.add_argument(
        "--swap-jp-layout",
        action="store_true",
        help="Swap N_TitleLogo_00 and N_TitleLogo_00_JpJa pan1 names in Title_00.bflyt",
    )
    pr.set_defaults(func=cmd_repack)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
