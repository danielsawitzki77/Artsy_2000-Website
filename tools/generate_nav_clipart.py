import math
import os
from PIL import Image, ImageDraw, ImageFont


S = 160  # Supersampled drawing canvas size (downsampled cleanly to 40x40 RGBA)
OUT_SIZE = 40
OL = (0, 0, 0, 255)


def new_canvas():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def load_font(names, size):
    if isinstance(names, str):
        names = [names]
    fonts_dir = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    for name in names:
        p = os.path.join(fonts_dir, name)
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def draw_starburst(d, cx, cy, outer_r, inner_r, points, fill, outline=OL, width=5):
    pts = []
    for i in range(points * 2):
        ang = -math.pi / 2 + i * math.pi / points
        r = outer_r if (i % 2 == 0) else inner_r
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=outline, width=width, joint="curve")


def draw_home_icon():
    """Classic 90s GeoCities red-roofed house with chimney smoke & lawn."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # Cute chimney smoke puffs behind chimney
    d.ellipse([108, 12, 134, 34], fill=(235, 240, 245, 255), outline=OL, width=5)
    d.ellipse([118, 2, 146, 24], fill=(255, 255, 255, 255), outline=OL, width=5)

    # Brick chimney
    d.rectangle([104, 28, 126, 70], fill=(185, 55, 35, 255), outline=OL, width=6)
    d.rectangle([100, 24, 130, 36], fill=(210, 75, 50, 255), outline=OL, width=5)

    # House main body (warm sunny yellow) + right side shading
    d.rectangle([28, 72, 132, 140], fill=(255, 232, 105, 255), outline=OL, width=6)
    d.rectangle([110, 74, 129, 137], fill=(228, 190, 60, 255))

    # Window on right
    d.rectangle([82, 86, 118, 118], fill=(95, 210, 255, 255), outline=OL, width=5)
    d.line([(100, 86), (100, 118)], fill=OL, width=4)
    d.line([(82, 102), (118, 102)], fill=OL, width=4)
    d.line([(88, 92), (96, 98)], fill=(255, 255, 255, 255), width=4)

    # Brown front door on left
    d.rectangle([44, 92, 72, 140], fill=(150, 75, 30, 255), outline=OL, width=5)
    d.ellipse([60, 114, 68, 122], fill=(255, 220, 0, 255), outline=OL, width=2)

    # Vivid cherry-red pitched roof
    roof = [(12, 78), (80, 22), (148, 78), (134, 82), (80, 38), (26, 82)]
    d.polygon([(14, 78), (80, 22), (146, 78)], fill=(230, 30, 35, 255), outline=OL, width=6)
    # Roof highlight
    d.line([(28, 72), (80, 30)], fill=(255, 115, 110, 255), width=6)
    d.line(roof[:3], fill=OL, width=7, joint="curve")

    # Bright 90s grass strip along base
    d.rectangle([14, 134, 146, 150], fill=(30, 195, 55, 255), outline=OL, width=6)
    return img


def draw_vance_icon():
    """Classic 90s bust of Dr. Brad Vance: comb-over, oversized gold aviators, lab coat & red tie."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # White lab coat shoulders
    coat = [(16, 150), (24, 114), (56, 104), (104, 104), (136, 114), (144, 150)]
    d.polygon(coat, fill=(245, 248, 255, 255), outline=OL, width=6)
    # Coat shadow + V shirt collar + bold red necktie
    d.polygon([(62, 106), (98, 106), (80, 148)], fill=(175, 225, 255, 255), outline=OL, width=5)
    d.polygon([(74, 110), (86, 110), (92, 148), (68, 148)], fill=(225, 20, 35, 255), outline=OL, width=5)

    # Neck
    d.rectangle([66, 90, 94, 112], fill=(245, 190, 150, 255), outline=OL, width=5)

    # Ears
    d.ellipse([28, 56, 48, 82], fill=(250, 195, 155, 255), outline=OL, width=5)
    d.ellipse([112, 56, 132, 82], fill=(250, 195, 155, 255), outline=OL, width=5)

    # Face oval
    d.ellipse([36, 20, 124, 102], fill=(255, 212, 175, 255), outline=OL, width=6)

    # 1990s comb-over hair wave
    hair = [(36, 50), (34, 28), (54, 12), (102, 10), (126, 24), (124, 46), (106, 34), (62, 32), (44, 44)]
    d.polygon(hair, fill=(118, 66, 28, 255), outline=OL, width=6)
    d.arc([50, 16, 116, 36], start=190, end=350, fill=(165, 105, 50, 255), width=5)

    # Cheerful Dr. Vance toothy grin (clean chin space underneath)
    d.chord([58, 70, 102, 89], start=0, end=180, fill=(255, 255, 255, 255), outline=OL, width=4)

    # Oversized gold aviator sunglasses
    # Nose bridge
    d.line([(72, 48), (88, 48)], fill=(255, 210, 0, 255), width=8)
    d.rectangle([40, 42, 76, 72], fill=(255, 215, 0, 255), outline=OL, width=5)
    d.rectangle([84, 42, 120, 72], fill=(255, 215, 0, 255), outline=OL, width=5)
    # Dark teal/navy lenses inside gold frames
    d.polygon([(44, 46), (72, 46), (71, 66), (47, 66)], fill=(18, 52, 105, 255), outline=OL, width=3)
    d.polygon([(88, 46), (116, 46), (113, 66), (89, 66)], fill=(18, 52, 105, 255), outline=OL, width=3)
    # Crisp lens glare streaks
    d.line([(48, 50), (58, 62)], fill=(140, 240, 255, 255), width=5)
    d.line([(92, 50), (102, 62)], fill=(140, 240, 255, 255), width=5)
    return img


def draw_founder_icon():
    """Classic 90s shadowy Fedora Architect icon with glowing red eyes."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # High-collared trenchcoat shoulders (lighter charcoal so it pops cleanly on both grey and dark navy)
    coat = [(16, 150), (26, 106), (62, 96), (98, 96), (134, 106), (144, 150)]
    d.polygon(coat, fill=(66, 72, 94, 255), outline=OL, width=6)
    # Popped lapels framing shadowed face
    d.polygon([(38, 104), (56, 86), (78, 146), (56, 146)], fill=(96, 104, 132, 255), outline=OL, width=5)
    d.polygon([(122, 104), (104, 86), (82, 146), (104, 146)], fill=(96, 104, 132, 255), outline=OL, width=5)
    # Crimson inner collar shadow
    d.polygon([(66, 98), (94, 98), (80, 142)], fill=(145, 0, 55, 255), outline=OL, width=4)

    # Shadowed head oval
    d.ellipse([44, 46, 116, 108], fill=(22, 18, 32, 255), outline=OL, width=6)

    # Glowing crimson / yellow-core cybernetic eyes peeking from under fedora brim
    d.polygon([(52, 74), (72, 78), (68, 86), (54, 84)], fill=(255, 35, 55, 255))
    d.polygon([(108, 74), (88, 78), (92, 86), (106, 84)], fill=(255, 35, 55, 255))
    d.ellipse([58, 76, 66, 83], fill=(255, 240, 100, 255))
    d.ellipse([94, 76, 102, 83], fill=(255, 240, 100, 255))

    # Detective Fedora crown + bright magenta band + wide tilted brim
    crown = [(44, 54), (52, 14), (78, 22), (106, 14), (116, 54)]
    d.polygon(crown, fill=(78, 46, 115, 255), outline=OL, width=6)
    d.polygon([(45, 42), (115, 42), (116, 54), (44, 54)], fill=(220, 0, 140, 255), outline=OL, width=4)
    # Brim
    brim = [(16, 58), (80, 48), (144, 58), (134, 72), (80, 64), (26, 72)]
    d.polygon(brim, fill=(94, 58, 138, 255), outline=OL, width=6)
    return img


def draw_dossiers_icon():
    """Classic 90s Manila File Folder with papers, mugshot ID card & red CONFIDENTIAL band."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # Folder back & tab
    d.polygon([(18, 24), (74, 24), (86, 40), (138, 40), (138, 140), (18, 140)],
              fill=(228, 165, 50, 255), outline=OL, width=6)

    # White documents peeking out top
    d.polygon([(30, 32), (124, 26), (128, 112), (34, 112)],
              fill=(255, 255, 255, 255), outline=OL, width=5)
    # Blue report lines on document
    for ly in (42, 52):
        d.line([(42, ly), (114, ly - 2)], fill=(0, 80, 200, 255), width=4)

    # Manila folder front flap (tilted forward slightly)
    d.polygon([(18, 60), (146, 60), (138, 142), (18, 142)],
              fill=(255, 215, 85, 255), outline=OL, width=6)

    # ID Polaroid mugshot pinned on lower left of flap
    d.rectangle([30, 72, 68, 116], fill=(255, 255, 255, 255), outline=OL, width=4)
    d.rectangle([34, 76, 64, 104], fill=(0, 210, 240, 255), outline=OL, width=2)
    d.ellipse([42, 80, 56, 94], fill=(40, 45, 70, 255))
    d.chord([37, 94, 61, 112], start=180, end=360, fill=(40, 45, 70, 255))

    # Vivid red SECRET stripe on right of folder
    d.polygon([(74, 84), (132, 74), (134, 96), (76, 106)],
              fill=(225, 20, 25, 255), outline=OL, width=4)
    d.line([(84, 94), (124, 86)], fill=(255, 255, 255, 255), width=5)
    return img


def draw_tour_icon():
    """Classic 90s 35mm Camera with yellow starburst flash."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # Top viewfinder hump & shutter button
    d.polygon([(48, 48), (62, 28), (102, 28), (114, 48)], fill=(65, 70, 82, 255), outline=OL, width=6)
    d.rectangle([24, 38, 44, 52], fill=(225, 30, 35, 255), outline=OL, width=5)  # Red shutter button

    # Main camera body (charcoal bottom, metallic silver upper band)
    d.rectangle([16, 48, 144, 134], fill=(55, 60, 72, 255), outline=OL, width=6)
    d.rectangle([16, 48, 144, 72], fill=(205, 212, 222, 255), outline=OL, width=6)

    # Large central camera lens
    d.ellipse([44, 58, 116, 130], fill=(175, 185, 200, 255), outline=OL, width=6)
    d.ellipse([54, 68, 106, 120], fill=(15, 25, 45, 255), outline=OL, width=5)
    d.ellipse([62, 76, 98, 112], fill=(35, 130, 235, 255), outline=(120, 235, 255, 255), width=4)
    # Lens glare dot
    d.ellipse([68, 82, 82, 96], fill=(255, 255, 255, 255))

    # Bright 90s golden flash starburst at top-right flash unit
    d.rectangle([110, 52, 134, 66], fill=(255, 240, 120, 255), outline=OL, width=4)
    draw_starburst(d, 128, 40, outer_r=30, inner_r=11, points=8,
                   fill=(255, 230, 0, 255), outline=OL, width=5)
    d.ellipse([120, 32, 136, 48], fill=(255, 255, 255, 255))
    return img


def draw_protocols_icon():
    """Classic 90s Atari/PC Arcade Joystick with red ball top & fire buttons."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # Perspective black/grey joystick base
    top_plate = [(18, 92), (56, 70), (142, 92), (104, 118)]
    front_face = [(18, 92), (104, 118), (104, 146), (18, 118)]
    right_face = [(104, 118), (142, 92), (142, 118), (104, 146)]
    d.polygon(front_face, fill=(45, 48, 58, 255), outline=OL, width=6)
    d.polygon(right_face, fill=(32, 34, 42, 255), outline=OL, width=6)
    d.polygon(top_plate, fill=(75, 82, 96, 255), outline=OL, width=6)

    # Two chunky arcade fire buttons (red & yellow)
    d.ellipse([34, 86, 56, 102], fill=(255, 220, 0, 255), outline=OL, width=4)
    d.ellipse([104, 90, 126, 106], fill=(235, 30, 35, 255), outline=OL, width=4)

    # Rubber stick boot
    d.ellipse([66, 80, 96, 98], fill=(25, 25, 30, 255), outline=OL, width=4)

    # Chrome joystick shaft
    d.polygon([(74, 42), (88, 42), (86, 88), (76, 88)], fill=(185, 195, 210, 255), outline=OL, width=5)

    # Big glossy red arcade ball-top
    d.ellipse([54, 12, 108, 66], fill=(235, 20, 30, 255), outline=OL, width=6)
    d.arc([60, 18, 100, 58], start=15, end=110, fill=(140, 0, 10, 255), width=6)
    d.ellipse([66, 20, 82, 34], fill=(255, 180, 180, 255))
    d.ellipse([69, 22, 77, 29], fill=(255, 255, 255, 255))
    return img


def draw_povray_icon():
    """Classic 90s POV-Ray glossy chrome-cyan sphere floating over checkered floor."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # Perspective checkerboard floor at bottom
    rows = 3
    cols = 4
    y_top, y_bot = 104, 148
    x_top_l, x_top_r = 34, 126
    x_bot_l, x_bot_r = 10, 150
    for r in range(rows):
        t0, t1 = r / rows, (r + 1) / rows
        y0 = y_top + (y_bot - y_top) * t0
        y1 = y_top + (y_bot - y_top) * t1
        xl0 = x_top_l + (x_bot_l - x_top_l) * t0
        xr0 = x_top_r + (x_bot_r - x_top_r) * t0
        xl1 = x_top_l + (x_bot_l - x_top_l) * t1
        xr1 = x_top_r + (x_bot_r - x_top_r) * t1
        for c in range(cols):
            u0, u1 = c / cols, (c + 1) / cols
            quad = [
                (xl0 + (xr0 - xl0) * u0, y0),
                (xl0 + (xr0 - xl0) * u1, y0),
                (xl1 + (xr1 - xl1) * u1, y1),
                (xl1 + (xr1 - xl1) * u0, y1),
            ]
            col = (245, 245, 255, 255) if ((r + c) % 2 == 0) else (75, 0, 140, 255)
            d.polygon(quad, fill=col)
    # Bold black frame around checkerboard plane
    d.polygon([(x_top_l, y_top), (x_top_r, y_top), (x_bot_r, y_bot), (x_bot_l, y_bot)],
              fill=None, outline=OL, width=6)

    # Dark cast shadow under floating sphere
    d.ellipse([48, 114, 114, 134], fill=(15, 0, 35, 195))

    # Raytraced chrome sphere (sky + horizon + purple/cyan reflection)
    cx, cy, R = 80, 62, 46
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(35, 75, 200, 255), outline=OL, width=6)
    # Lower horizon chrome bounce
    d.chord([cx - R + 5, cy - R + 5, cx + R - 5, cy + R - 5], start=10, end=170, fill=(25, 20, 75, 255))
    # Bright cyan horizon band across middle of sphere
    d.chord([cx - R + 5, cy - 18, cx + R - 5, cy + 28], start=180, end=360, fill=(0, 225, 255, 255))
    # Magenta retro reflection rim
    d.arc([cx - R + 9, cy - R + 9, cx + R - 9, cy + R - 9], start=25, end=155, fill=(255, 0, 200, 255), width=7)
    # Specular star highlight upper-left
    d.ellipse([50, 28, 72, 48], fill=(220, 250, 255, 255))
    draw_starburst(d, 58, 36, outer_r=15, inner_r=5, points=4, fill=(255, 255, 255, 255), outline=(255, 255, 255, 255), width=2)
    # Crisp outer rim
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=None, outline=OL, width=6)
    return img


def draw_perks_icon():
    """Classic 90s Dollar Cash Voucher + Cheesy Pepperoni Pizza Slice."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # Bright green $ banknote / voucher angled behind
    bill = [(14, 46), (104, 16), (124, 72), (34, 102)]
    d.polygon(bill, fill=(45, 185, 75, 255), outline=OL, width=6)
    inner_bill = [(24, 50), (98, 25), (112, 67), (38, 92)]
    d.polygon(inner_bill, fill=(115, 230, 125, 255), outline=(15, 95, 30, 255), width=4)
    # Bold "$" sign on left of banknote
    f_dollar = load_font(["arialbd.ttf", "tahomabd.ttf"], 36)
    d.text((34, 40), "$", font=f_dollar, fill=(0, 85, 20, 255))

    # Big iconic 90s pepperoni pizza slice in foreground
    # Melted yellow cheese wedge
    slice_pts = [(54, 144), (72, 48), (146, 104)]
    d.polygon(slice_pts, fill=(255, 215, 25, 255), outline=OL, width=6)
    # Molten cheese drip edge
    d.ellipse([70, 96, 86, 114], fill=(255, 215, 25, 255))
    # Golden baked crust strip along top-right back edge
    crust = [(68, 44), (150, 104), (138, 120), (58, 60)]
    d.polygon(crust, fill=(215, 130, 40, 255), outline=OL, width=6)
    # 3 vivid red pepperoni circles
    for px, py, pr in [(86, 78, 12), (110, 98, 12), (76, 110, 11)]:
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(220, 25, 30, 255), outline=OL, width=4)
    # Re-stroke cheese triangle outline cleanly
    d.line([(72, 56), (54, 144), (138, 114)], fill=OL, width=6, joint="curve")

    # Shiny gold coin at lower-left ($1.50 vibe!)
    d.ellipse([14, 100, 56, 142], fill=(255, 210, 0, 255), outline=OL, width=5)
    d.ellipse([21, 107, 49, 135], fill=(255, 235, 90, 255), outline=(185, 125, 0, 255), width=3)
    return img


def draw_volunteer_icon():
    """Classic 90s Subject Application Clipboard with bright checkmark & pencil."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # Brown masonite clipboard board
    d.rounded_rectangle([24, 24, 126, 148], radius=10, fill=(185, 110, 42, 255), outline=OL, width=6)

    # Crisp white registration form sheet
    d.rectangle([36, 40, 114, 136], fill=(255, 255, 255, 255), outline=OL, width=5)

    # Silver clipboard clip at top
    d.rounded_rectangle([54, 12, 96, 36], radius=6, fill=(195, 205, 218, 255), outline=OL, width=5)
    d.ellipse([69, 15, 81, 27], fill=(120, 130, 145, 255), outline=OL, width=3)

    # Blue form lines + bold red checkbox square
    d.rectangle([45, 52, 61, 68], fill=(255, 255, 255, 255), outline=OL, width=4)
    d.line([(68, 60), (105, 60)], fill=(0, 75, 195, 255), width=5)
    d.rectangle([45, 78, 61, 94], fill=(255, 255, 255, 255), outline=OL, width=4)
    d.line([(68, 86), (105, 86)], fill=(0, 75, 195, 255), width=5)
    d.line([(45, 112), (95, 112)], fill=(0, 75, 195, 255), width=5)

    # Big vibrant green checkmark stamped across the boxes
    chk = [(42, 66), (56, 84), (92, 46)]
    d.line(chk, fill=(0, 0, 0, 255), width=16, joint="curve")
    d.line(chk, fill=(25, 220, 55, 255), width=9, joint="curve")

    # Classic yellow #2 pencil angled on bottom-right
    d.polygon([(94, 114), (138, 70), (150, 82), (106, 126)], fill=(255, 205, 0, 255), outline=OL, width=5)
    # Pink eraser
    d.polygon([(134, 74), (144, 64), (156, 76), (146, 86)], fill=(255, 115, 155, 255), outline=OL, width=5)
    # Sharpened tip
    d.polygon([(86, 134), (94, 114), (106, 126)], fill=(245, 210, 160, 255), outline=OL, width=5)
    return img


def draw_terminal_icon():
    """Classic 90s Beige CRT Computer Workstation with bright green terminal screen."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # Monitor outer beige housing
    d.rounded_rectangle([22, 16, 138, 102], radius=8, fill=(228, 220, 194, 255), outline=OL, width=6)
    # Right/bottom beige shadow strip
    d.line([(132, 22), (132, 96)], fill=(175, 165, 140, 255), width=6)

    # Dark CRT monitor bezel
    d.rectangle([32, 26, 128, 90], fill=(45, 50, 56, 255), outline=OL, width=4)
    # Phosphor dark-green screen
    d.rectangle([36, 30, 124, 86], fill=(4, 34, 14, 255), outline=(12, 70, 30, 255), width=3)

    # Bright terminal prompt lines + block cursor
    d.line([(44, 42), (62, 42)], fill=(50, 255, 95, 255), width=6)
    d.line([(68, 42), (104, 42)], fill=(255, 240, 50, 255), width=6)
    d.line([(44, 56), (92, 56)], fill=(50, 255, 95, 255), width=6)
    d.line([(44, 70), (70, 70)], fill=(50, 255, 95, 255), width=6)
    d.rectangle([76, 65, 88, 76], fill=(255, 255, 60, 255))

    # Monitor pedestal neck
    d.rectangle([58, 100, 102, 114], fill=(175, 165, 140, 255), outline=OL, width=5)

    # Desktop SGI/PC chassis base underneath
    d.rectangle([14, 112, 146, 146], fill=(228, 220, 194, 255), outline=OL, width=6)
    # Floppy disk drive slot + glowing green LED
    d.rectangle([78, 124, 128, 134], fill=(45, 45, 52, 255), outline=OL, width=3)
    d.rectangle([28, 125, 40, 135], fill=(0, 245, 70, 255), outline=OL, width=3)
    return img


def draw_guestbook_icon():
    """Classic 90s GeoCities Open Guestbook with feather quill pen."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # Open burgundy-leather hardcover backing (distinct on both #c0c0c0 grey and #000080 navy)
    d.polygon([(12, 60), (80, 72), (146, 60), (142, 138), (80, 148), (16, 138)],
              fill=(170, 32, 52, 255), outline=OL, width=6)

    # Left crisp white curved page
    d.polygon([(22, 48), (78, 60), (78, 134), (20, 124)],
              fill=(255, 252, 232, 255), outline=OL, width=5)
    # Right crisp white curved page
    d.polygon([(78, 60), (136, 48), (138, 124), (78, 134)],
              fill=(255, 255, 255, 255), outline=OL, width=5)
    # Blue ink handwriting squiggles on left & right pages
    for ly in (72, 88, 104):
        d.line([(32, ly - 4), (68, ly + 2)], fill=(30, 85, 210, 255), width=4)
        d.line([(88, ly + 2), (124, ly - 4)], fill=(30, 85, 210, 255), width=4)

    # Center gold bookmark ribbon hanging out bottom
    d.polygon([(74, 132), (86, 132), (86, 152), (80, 144), (74, 152)],
              fill=(255, 200, 0, 255), outline=OL, width=4)

    # Classic diagonal gold & cyan feather quill signing the right page
    quill = [(88, 102), (102, 56), (136, 14), (150, 26), (134, 72), (102, 98)]
    d.polygon(quill, fill=(255, 210, 35, 255), outline=OL, width=6)
    # Cyan feather highlight stripe & dark pen nib
    d.line([(98, 92), (140, 22)], fill=(255, 135, 0, 255), width=5)
    d.polygon([(82, 110), (90, 92), (102, 100)], fill=(35, 45, 70, 255), outline=OL, width=4)
    return img


def draw_funfacts_icon():
    """Classic 90s glowing lightbulb + radiating trivia starburst rays for Facts & Fun."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # Vivid radiating energy rays around top/sides
    ray_specs = [
        ((80, 26), (80, 6), (255, 195, 0, 255)),
        ((46, 36), (30, 18), (255, 55, 175, 255)),
        ((114, 36), (130, 18), (0, 225, 255, 255)),
        ((28, 66), (8, 56), (255, 210, 0, 255)),
        ((132, 66), (152, 56), (255, 210, 0, 255)),
    ]
    for p0, p1, col in ray_specs:
        d.line([p0, p1], fill=OL, width=14)
        d.line([p0, p1], fill=col, width=7)

    # Glass bulb silhouette (circle upper + tapered neck)
    d.polygon([(52, 92), (108, 92), (98, 118), (62, 118)], fill=(255, 210, 0, 255), outline=OL, width=6)
    d.ellipse([40, 32, 120, 108], fill=(255, 228, 25, 255), outline=OL, width=6)
    # Remove horizontal seam inside bulb neck
    d.polygon([(47, 74), (113, 74), (103, 112), (57, 112)], fill=(255, 228, 25, 255))
    d.arc([40, 32, 120, 108], start=150, end=390, fill=OL, width=6)
    d.line([(46, 86), (62, 116)], fill=OL, width=6)
    d.line([(114, 86), (98, 116)], fill=OL, width=6)

    # Glowing filament coils inside bulb
    d.line([(66, 98), (70, 66), (80, 78), (90, 66), (94, 98)], fill=(235, 95, 0, 255), width=5)

    # White glass highlight crescent on upper left of bulb
    d.arc([49, 41, 88, 82], start=185, end=275, fill=(255, 255, 240, 255), width=8)

    # Ribbed metallic silver screw base + bottom black contact tip (bright enough on dark navy hover)
    d.rectangle([62, 116, 98, 126], fill=(225, 232, 245, 255), outline=OL, width=5)
    d.rectangle([64, 124, 96, 134], fill=(185, 196, 212, 255), outline=OL, width=5)
    d.rectangle([66, 132, 94, 142], fill=(225, 232, 245, 255), outline=OL, width=5)
    d.polygon([(70, 142), (90, 142), (84, 152), (76, 152)], fill=(70, 76, 88, 255), outline=OL, width=4)

    # Tiny 4-point cyan trivia sparkle on top-right
    draw_starburst(d, 132, 34, outer_r=18, inner_r=6, points=4, fill=(0, 235, 255, 255), outline=OL, width=4)
    return img


def draw_skullthor_icon():
    """90s cartoon Skullthor: grinning metal-bone skull on spiked pauldrons with laser spark."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    def poly(pts, fill, outline=OL, width=6):
        d.polygon(pts, fill=fill)
        if outline:
            d.line(pts + [pts[0]], fill=outline, width=width, joint="curve")

    # Green Z-buffer laser spark at top-left
    draw_starburst(d, 26, 30, outer_r=20, inner_r=7, points=4, fill=(0, 255, 102, 255), outline=OL, width=4)

    # Dark spiked armor pauldrons
    poly([(13, 148), (23, 101), (60, 96), (66, 148)], fill=(66, 74, 98, 255), width=7)
    poly([(147, 148), (137, 101), (100, 96), (94, 148)], fill=(66, 74, 98, 255), width=7)
    d.line([(27, 109), (55, 103)], fill=(140, 165, 210, 255), width=6)
    d.line([(133, 109), (105, 103)], fill=(140, 165, 210, 255), width=6)

    # Metallic spikes sprouting outward from pauldrons
    poly([(23, 107), (6, 86), (36, 98)], fill=(190, 205, 225, 255), width=6)
    poly([(137, 107), (154, 86), (124, 98)], fill=(190, 205, 225, 255), width=6)

    # Skull jaw + cranium
    d.rounded_rectangle([52, 87, 108, 133], radius=11, fill=(232, 236, 244, 255), outline=OL, width=7)
    d.ellipse([34, 14, 126, 104], fill=(245, 247, 252, 255), outline=OL, width=7)
    d.chord([40, 21, 120, 98], start=15, end=140, fill=(205, 212, 228, 255))
    d.ellipse([48, 23, 76, 46], fill=(255, 255, 255, 255))

    # Seamless jaw-cheek blend
    d.rectangle([56, 81, 104, 125], fill=(238, 242, 248, 255))
    d.line([(52, 98), (52, 121), (64, 132), (96, 132), (108, 121), (108, 98)], fill=OL, width=7, joint="curve")

    # Deep eye sockets with fiery glowing eyes
    poly([(44, 62), (73, 71), (69, 87), (46, 83)], fill=(15, 10, 24, 255), width=5)
    poly([(116, 62), (87, 71), (91, 87), (114, 83)], fill=(15, 10, 24, 255), width=5)
    d.ellipse([52, 70, 67, 83], fill=(255, 70, 0, 255))
    d.ellipse([56, 73, 64, 80], fill=(255, 240, 60, 255))
    d.ellipse([93, 70, 108, 83], fill=(255, 70, 0, 255))
    d.ellipse([96, 73, 104, 80], fill=(255, 240, 60, 255))

    # Nose cavity & grinning teeth
    d.polygon([(80, 85), (74, 97), (86, 97)], fill=(20, 14, 28, 255))
    d.rectangle([60, 106, 100, 122], fill=(255, 255, 255, 255), outline=OL, width=5)
    for x in (73, 87):
        d.line([(x, 107), (x, 121)], fill=OL, width=4)

    return img


def draw_audio_icon():
    """Funny 90s chunky stereo Boombox blasting neon musical notes & glowing EQ bars."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # Tilted collapsible chrome radio antenna on left
    d.line([(28, 60), (14, 14)], fill=OL, width=10)
    d.line([(28, 60), (14, 14)], fill=(215, 225, 240, 255), width=4)
    d.ellipse([8, 8, 22, 22], fill=(255, 50, 130, 255), outline=OL, width=4)

    # Chunky carry handle arching across top of boombox
    d.rounded_rectangle([36, 30, 114, 68], radius=10, fill=None, outline=OL, width=14)
    d.rounded_rectangle([36, 30, 114, 68], radius=10, fill=None, outline=(195, 205, 220, 255), width=6)

    # Main 90s boombox body (metallic teal-slate + bright cyan accent trim)
    d.rounded_rectangle([12, 54, 142, 144], radius=12, fill=(58, 72, 98, 255), outline=OL, width=6)
    # Upper control deck silver strip
    d.rectangle([16, 58, 138, 78], fill=(195, 208, 224, 255), outline=OL, width=4)

    # Mini rainbow LED equalizer bars on top strip
    eq_colors = [
        (0, 255, 95, 255),
        (255, 230, 0, 255),
        (255, 0, 160, 255),
        (0, 230, 255, 255),
        (255, 110, 0, 255),
    ]
    for i, col in enumerate(eq_colors):
        bx = 44 + i * 14
        bh = [10, 14, 12, 14, 9][i]
        d.rectangle([bx, 76 - bh, bx + 9, 76], fill=col, outline=OL, width=2)

    # Left & Right oversized thumping speaker cones
    for sx in (38, 116):
        sy = 110
        d.ellipse([sx - 22, sy - 22, sx + 22, sy + 22], fill=(22, 26, 36, 255), outline=OL, width=5)
        d.ellipse([sx - 16, sy - 16, sx + 16, sy + 16], fill=(45, 54, 74, 255), outline=(0, 230, 255, 255), width=3)
        d.ellipse([sx - 7, sy - 7, sx + 7, sy + 7], fill=(255, 220, 0, 255), outline=OL, width=3)

    # Center cassette tape deck door (hot 90s magenta frame + spool window)
    d.rectangle([62, 86, 92, 132], fill=(235, 30, 140, 255), outline=OL, width=4)
    d.rectangle([66, 93, 88, 111], fill=(20, 12, 32, 255), outline=OL, width=3)
    # Cassette twin white tape reels
    d.ellipse([69, 97, 77, 105], fill=(255, 255, 255, 255))
    d.ellipse([78, 97, 86, 105], fill=(255, 255, 255, 255))
    # Play / FF / Rew piano keys under cassette door
    d.rectangle([66, 117, 88, 126], fill=(255, 235, 0, 255), outline=OL, width=2)

    # Big bouncy neon-yellow beamed eighth note bursting out top-right!
    # Outline shadow pass first
    d.line([(122, 46), (122, 14), (150, 8), (150, 38)], fill=OL, width=13, joint="curve")
    d.ellipse([104, 34, 129, 55], fill=OL)
    d.ellipse([132, 28, 157, 49], fill=OL)
    # Bright neon yellow fill pass
    d.line([(122, 44), (122, 15), (150, 9), (150, 36)], fill=(255, 235, 0, 255), width=6, joint="curve")
    d.ellipse([108, 38, 126, 52], fill=(255, 235, 0, 255))
    d.ellipse([136, 32, 154, 46], fill=(255, 235, 0, 255))
    return img


def draw_testimonials_icon():
    """Classic 90s 3.5-inch Floppy Disk + Bright Yellow 5-Star Speech Bubble for Customer Testimonials."""
    img = new_canvas()
    d = ImageDraw.Draw(img)

    # Back-Left: Classic 90s royal-blue 3.5" floppy disk (tilted/offset behind bubble)
    disk_pts = [(12, 34), (96, 34), (112, 50), (112, 146), (12, 146)]
    d.polygon(disk_pts, fill=(32, 88, 215, 255), outline=OL, width=6)
    # Silver metal sliding shutter on top of floppy
    d.rectangle([34, 34, 86, 74], fill=(215, 224, 236, 255), outline=OL, width=5)
    d.rectangle([62, 42, 76, 66], fill=(32, 88, 215, 255), outline=OL, width=3)
    # Crisp white paper label on lower floppy with red stripe
    d.rectangle([24, 90, 98, 142], fill=(255, 255, 255, 255), outline=OL, width=5)
    d.rectangle([24, 90, 98, 106], fill=(230, 35, 50, 255), outline=OL, width=4)
    d.line([(34, 118), (86, 118)], fill=(40, 80, 180, 255), width=4)
    d.line([(34, 130), (74, 130)], fill=(40, 80, 180, 255), width=4)

    # Front-Right Hero: Bright 90s sunny-yellow comic speech bubble with tail
    d.ellipse([48, 12, 152, 108], fill=(255, 236, 55, 255), outline=OL, width=6)
    # Speech bubble tail pointing down-left
    tail = [(64, 92), (52, 128), (94, 102)]
    d.polygon(tail, fill=(255, 236, 55, 255), outline=OL, width=6)
    # Seamless merge between bubble body and tail
    d.ellipse([54, 18, 146, 102], fill=(255, 236, 55, 255))
    d.polygon([(66, 88), (58, 119), (90, 98)], fill=(255, 236, 55, 255))

    # Vivid magenta-outlined bright gold/orange 5-point customer rating star inside bubble!
    draw_starburst(d, 100, 59, outer_r=36, inner_r=15, points=5,
                   fill=(255, 110, 0, 255), outline=OL, width=6)
    draw_starburst(d, 100, 59, outer_r=22, inner_r=9, points=5,
                   fill=(255, 250, 130, 255), outline=(255, 250, 130, 255), width=2)

    # Tiny cyan sparkle on top-left of floppy for retro shine
    draw_starburst(d, 22, 24, outer_r=14, inner_r=5, points=4,
                   fill=(0, 240, 255, 255), outline=OL, width=4)
    return img


def draw_merch_shop_icon():
    """Chunky 90s clipart Merch Shop icon: Graphic B50 T-Shirt + Hot-Pink Shopping Bag + Gold $ Tag."""
    sz = 256
    img = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # Subtle bright cyan-magenta radial halo glow behind items so icon pops on dark & light bgs
    d.ellipse([16, 20, 240, 242], fill=(0, 215, 255, 42))

    # --- 1. Back-Right: Vibrant 1990s Shopping Bag (magenta front, gold side gusset, arched handles) ---
    # Back handle loop
    d.arc([148, 18, 202, 82], start=180, end=360, fill=OL, width=14)
    d.arc([148, 18, 202, 82], start=180, end=360, fill=(255, 220, 40, 255), width=6)

    # Bag main body (hot 90s magenta-pink)
    bag_front = [(126, 62), (218, 56), (226, 198), (122, 204)]
    bag_side = [(218, 56), (240, 68), (244, 190), (226, 198)]
    d.polygon(bag_side, fill=(175, 10, 95, 255), outline=OL, width=8)
    d.polygon(bag_front, fill=(242, 24, 132, 255), outline=OL, width=8)
    # Bright neon yellow horizontal stripe across bag
    d.polygon([(125, 104), (220, 98), (222, 124), (124, 130)], fill=(255, 230, 30, 255), outline=OL, width=5)
    # Highlight gleam on bag edge
    d.line([(208, 66), (214, 188)], fill=(255, 145, 205, 255), width=6)

    # Front handle loop + metal rivets
    d.arc([140, 28, 196, 94], start=180, end=360, fill=OL, width=15)
    d.arc([140, 28, 196, 94], start=180, end=360, fill=(255, 240, 80, 255), width=7)
    d.ellipse([138, 72, 152, 86], fill=(255, 240, 80, 255), outline=OL, width=4)
    d.ellipse([186, 69, 200, 83], fill=(255, 240, 80, 255), outline=OL, width=4)

    # --- 2. Front-Left Hero: Crisp 90s Graphic T-Shirt with Buck-Fifty Isometric Cube Print ---
    shirt_pts = [
        (68, 42),   # Left neck edge
        (114, 42),  # Right neck edge
        (146, 54),  # Right shoulder
        (178, 96),  # Right sleeve outer top
        (152, 128), # Right sleeve cuff bottom
        (134, 114), # Right armpit
        (138, 224), # Right bottom hem
        (44, 224),  # Left bottom hem
        (48, 114),  # Left armpit
        (30, 128),  # Left sleeve cuff bottom
        (6, 96),    # Left sleeve outer top
        (38, 54),   # Left shoulder
    ]
    # Shirt base fill (bright ice-white / electric cyan tint so it pops off dark purple & gray)
    d.polygon(shirt_pts, fill=(238, 252, 255, 255), outline=OL, width=9)
    # Cool cyan comic-style right/bottom shadow inside shirt
    d.polygon([(120, 108), (134, 114), (138, 220), (114, 220)], fill=(150, 228, 248, 255))
    d.polygon([(46, 204), (136, 204), (136, 222), (46, 222)], fill=(150, 228, 248, 255))
    # Sleeve cuffs accent trim (retro ringer-tee cyan bands)
    d.line([(12, 97), (32, 122)], fill=(0, 195, 245, 255), width=11)
    d.line([(170, 97), (150, 122)], fill=(0, 195, 245, 255), width=11)
    # Crew neck collar scoop (dark interior + cyan ringer rim)
    d.chord([64, 26, 118, 66], start=0, end=180, fill=(24, 34, 68, 255), outline=OL, width=8)
    d.arc([61, 24, 121, 70], start=8, end=172, fill=(0, 200, 255, 255), width=7)
    # Re-stroke outer shirt silhouette cleanly on top of shading
    d.polygon(shirt_pts, fill=None, outline=OL, width=9)

    # Buck-Fifty Isometric Cube graphic printed on shirt chest!
    cx, cy, cr = 91, 134, 34
    p_top = (cx, cy - cr)
    p_tr = (cx + int(cr * 0.88), cy - cr // 2)
    p_br = (cx + int(cr * 0.88), cy + cr // 2)
    p_bot = (cx, cy + cr)
    p_bl = (cx - int(cr * 0.88), cy + cr // 2)
    p_tl = (cx - int(cr * 0.88), cy - cr // 2)
    p_mid = (cx, cy)
    # Top face (bright cyan)
    d.polygon([p_top, p_tr, p_mid, p_tl], fill=(0, 238, 255, 255), outline=OL, width=5)
    # Left face (hot magenta)
    d.polygon([p_tl, p_mid, p_bot, p_bl], fill=(255, 0, 155, 255), outline=OL, width=5)
    # Right face (electric royal blue)
    d.polygon([p_mid, p_tr, p_br, p_bot], fill=(35, 95, 255, 255), outline=OL, width=5)
    # Inner bright cube core shine
    d.polygon([(cx, cy - 17), (cx + 15, cy - 8), (cx, cy + 1), (cx - 15, cy - 8)], fill=(210, 252, 255, 255))

    # --- 3. Front-Bottom-Right: Bold Golden-Yellow $ Price Tag + Starburst Pop ---
    tag_pts = [(134, 174), (164, 146), (236, 186), (206, 236), (138, 198)]
    d.polygon(tag_pts, fill=(255, 222, 15, 255), outline=OL, width=8)
    # Red corner header band & string hole on price tag
    d.polygon([(136, 174), (164, 148), (178, 156), (150, 198), (138, 196)], fill=(235, 25, 45, 255), outline=OL, width=5)
    d.ellipse([148, 168, 164, 184], fill=(255, 255, 255, 255), outline=OL, width=4)
    # Bold black "$" symbol centered on price tag
    f_tag = load_font(["impact.ttf", "arialbd.ttf", "tahomabd.ttf"], 48)
    d.text((178, 166), "$", font=f_tag, fill=(10, 10, 30, 255))

    # Little sparkle starburst at top-left shoulder for classic 90s "NEW/SHINY!" pop
    draw_starburst(d, 30, 36, outer_r=22, inner_r=8, points=6,
                   fill=(255, 240, 40, 255), outline=OL, width=5)
    return img


ICON_BUILDERS = [
    ("nav_home.png", "HOME & DISPATCH", draw_home_icon),
    ("nav_vance.png", "MEET DR. VANCE", draw_vance_icon),
    ("nav_founder.png", "THE FOUNDER", draw_founder_icon),
    ("nav_dossiers.png", "TERMINAL DOSSIERS", draw_dossiers_icon),
    ("nav_tour.png", "FACILITY TOUR", draw_tour_icon),
    ("nav_testimonials.png", "CUSTOMER TESTIMONIALS", draw_testimonials_icon),
    ("nav_protocols.png", "TESTING PROTOCOLS", draw_protocols_icon),
    ("nav_funfacts.png", "FACTS & FUN", draw_funfacts_icon),
    ("nav_povray.png", "POV-RAY Studio", draw_povray_icon),
    ("nav_skullthor.png", "SKULLTHOR!", draw_skullthor_icon),
    ("nav_perks.png", "PERKS & VOUCHERS", draw_perks_icon),
    ("nav_audio.png", "AUDIO STIMULATION", draw_audio_icon),
    ("nav_volunteer.png", "BECOME A SUBJECT", draw_volunteer_icon),
    ("nav_terminal.png", "B50 TERMINAL", draw_terminal_icon),
    ("nav_guestbook.png", "SIGN GUESTBOOK", draw_guestbook_icon),
]


def create_nav_clipart_icons(assets_dir=None):
    if assets_dir is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        assets_dir = os.path.join(os.path.dirname(base_dir), "assets")
    os.makedirs(assets_dir, exist_ok=True)

    for filename, _label, builder in ICON_BUILDERS:
        hi_img = builder()
        out_img = hi_img.resize((OUT_SIZE, OUT_SIZE), Image.Resampling.LANCZOS)
        out_path = os.path.join(assets_dir, filename)
        out_img.save(out_path, "PNG")
        print(f"Created {filename} ({OUT_SIZE}x{OUT_SIZE})")

    # Larger crisp icon for the prominent Merch Shop sidebar card & inline Merch CTA buttons
    merch_hi = draw_merch_shop_icon()
    merch_out = merch_hi.resize((96, 96), Image.Resampling.LANCZOS)
    merch_path = os.path.join(assets_dir, "merch_shop_icon.png")
    merch_out.save(merch_path, "PNG")
    print("Created merch_shop_icon.png (96x96)")


if __name__ == "__main__":
    create_nav_clipart_icons()
