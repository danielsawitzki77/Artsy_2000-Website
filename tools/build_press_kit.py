#!/usr/bin/env python3
"""
Builds curated press kit media assets, plain-text/Markdown fact sheets,
and downloadable ZIP packs under Artsy_2000-Website/press/.

Run from anywhere:
    python tools/build_press_kit.py
"""

import argparse
import io
import json
import os
import shutil
import zipfile
from pathlib import Path
from PIL import Image


WEB_ROOT = Path(__file__).resolve().parent.parent
GITHUB_ROOT = (
    Path(os.path.expandvars(os.path.expanduser(os.environ["ARTSY_GITHUB_ROOT"]))).resolve()
    if os.environ.get("ARTSY_GITHUB_ROOT", "").strip()
    else WEB_ROOT.parent
)
GAME_ROOT = (
    Path(os.path.expandvars(os.path.expanduser(os.environ["ARTSY_2000_ROOT"]))).resolve()
    if os.environ.get("ARTSY_2000_ROOT", "").strip()
    else GITHUB_ROOT / "Artsy_2000"
)
GDRIVE_ROOT = (
    Path(os.path.expandvars(os.path.expanduser(os.environ["ARTSY_GDRIVE_ROOT"]))).resolve()
    if os.environ.get("ARTSY_GDRIVE_ROOT", "").strip()
    else Path(r"G:\My Drive\Artsy_2000")
)
SCREENSHOT_SOURCE_ROOT = GDRIVE_ROOT / "Screenshots"
BIGBOX_SOURCE_ROOT = GDRIVE_ROOT / "BigBox"
WALLPAPERS_SOURCE_ROOT = GDRIVE_ROOT / "Wallpapers"
PRESS_ROOT = WEB_ROOT / "press"
MEDIA_SCREENSHOTS_DIR = PRESS_ROOT / "media" / "screenshots"
MEDIA_BRANDING_DIR = PRESS_ROOT / "media" / "branding"
MEDIA_THUMBS_DIR = PRESS_ROOT / "media" / "thumbs"
DOWNLOADS_DIR = PRESS_ROOT / "downloads"


# Interleaved ordering mixing 3D gameplay/editor, CRT/arcade, and archival FMV/cutscene stills.
# Strictly uses the primary 1920x1200 screenshots and ignores *_1920x1080 duplicates.
SCREENSHOT_SPECS = [
    (
        SCREENSHOT_SOURCE_ROOT / "Chase3D_2.png",
        "artsy_2000_01_chase_daemon_host.png",
        "Chase Mode — Daemon Host Boss (MK_NEXUS)",
        "3d",
        "Crimson Fibonacci Spike Sphere boss ('Attack Pattern Beta') rendered natively on CPU threads over a neon wireframe horizon — and exportable directly to POV-Ray 3.7.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Lobby.png",
        "artsy_2000_02_fmv_vance_lobby.png",
        "Archival FMV — Dr. Brad Vance & Lobby Brain Mural",
        "fmv",
        "1993 VHS reception-cam footage of Clinical Director Dr. Brad Vance strolling past Buck-Fifty Innovation Labs' pastel rainbow brain mural.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "MainMenu.png",
        "artsy_2000_03_main_menu_crt.png",
        "Main Menu — CRT Title Screen & TV Break Countdown",
        "crt",
        "Buck-Fifty Sub-Level 4 terminal main menu featuring the sunset-chrome Artsy_2000 logo, animated reel-to-reel tape decks, live TV Break countdown, and Meritocracy Archives access.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Editor_1.png",
        "artsy_2000_04_editor_sphereflake_ascend.png",
        "Ascend Mode 3D Editor — Sphereflake & POV-Ray Export",
        "3d",
        "Free-flight pure-CPU 3D raytracer sculptor rendering Eric Haines' reflective Sphereflake fractal over neon wireframe peaks with one-key X export to POV-Ray 3.7.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Ascend_1.png",
        "artsy_2000_05_fmv_ascend_runway.png",
        "Archival Cutscene — Ascend Mode Checkerboard Runway",
        "fmv",
        "Subject 13 striding down a glossy raytraced checkerboard runway flanked by floating 3D geometric primitives, green wireframe ridges, and a synthwave sun.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Rolodex.png",
        "artsy_2000_06_sec09_hacker_rolodex.png",
        "Sec-09 Hacker Rolodex — Underground Dossier #04 (ASH_VORTEX)",
        "crt",
        "ROLO-DEX // SEC-09 Digital Index profiling 30 underground Salt Lake BBS hackers with exploit payloads, mail spools, and vintage rigs (Nadine 'Soot' Delgado's 1989 Sun SPARCstation), framed by scrolling C++ source code.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "HackerTerminal_1.png",
        "artsy_2000_07_irix_terminal_soundtrack_crt.png",
        "Chase Mode — Live IRIX 6.5 Hacker Terminal & Holon Soundtrack CRT",
        "3d",
        "Buck-Fifty CRT monitor mid-Chase Mode: an active green-phosphor IRIX 6.5 Unix exploit terminal ('BeefSupreme') overlays the wireframe skyline and red Spike Sphere above the live Holon soundtrack equalizer.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "B-50.png",
        "artsy_2000_08_fmv_b50_pickup_compound.png",
        "Archival TV Break — Model B-50 Outside Site Alpha-4",
        "fmv",
        "16mm commercial footage of a Model B-50 pickup ripping donuts outside Buck-Fifty Innovation Labs' brutalist rooftop concrete hypercube.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Gps_1.png",
        "artsy_2000_09_gps_utah_triangulation.png",
        "GPS Mode — Utah Orbital Satellite Triangulation",
        "crt",
        "'Grid-Locked & Pepperoni-Shocked': zooming across public-domain USGS/USDA Utah aerial imagery to triangulate Site Alpha-4 before the pass expires.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Rise_2.png",
        "artsy_2000_10_the_rise_cpu_raytracer.png",
        "The Rise — Real-Time CPU Raytracer & Reflections",
        "3d",
        "Multi-threaded CPU raytracing with reflective crystal monoliths, mirrored checkerboard ocean, floating horizon sphere, and live ECG vitals.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Surgeon.png",
        "artsy_2000_11_fmv_dr_sterling_surgeon.png",
        "Archival FMV — Dr. Sterling (Cranial Bay 04)",
        "fmv",
        "Live-action TV Break transmission introducing Chief Neurocompliance Officer Dr. Sterling outside Theatre 04's operating bay.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Conversation.png",
        "artsy_2000_12_conversation_prep_ward.png",
        "Terminal Interrogation — Surgical Prep Ward (Stall 03)",
        "crt",
        "High-pressure CRT dialogue bluffing the Prep Orderly while pre-sedative interference scrambles reply options under a ticking suspicion meter.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Isolate_2.png",
        "artsy_2000_13_isolate_containment_grid.png",
        "Iso-Lation Ward — 14x14 Stepped Isometric Grid",
        "3d",
        "Tactical 3D raytraced containment board with five elevation tiers, glowing patrol trails, and R/G/B sentinel drones hunting Subject 13.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Archives.png",
        "artsy_2000_14_meritocracy_archives.png",
        "Meritocracy Archives — Achievement Ledger & Challenge Badges",
        "crt",
        "In-game Meritocracy Archives tracking playthrough highscores, challenge-mode clears (Perma-Death, Speed Run, and visual CRT distortion tiers), and the full Steam achievement ledger.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Skullthor.png",
        "artsy_2000_15_fmv_skullthor_cartoon.png",
        "Archival TV Break — Skullthor Animated Broadcast",
        "fmv",
        "1990s Saturday-morning animated TV Break hijack showing armored nemesis Skullthor breaching the Sub-Level 4 green-CRT server room.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Chase3D_7.png",
        "artsy_2000_16_chase_crt_shatter.png",
        "Chase Mode — CRT Distortion & Spike Sphere Shatter",
        "3d",
        "Full Buck-Fifty CRT bezel presentation of Chase Mode mid-chaos: chromatic scanline distortion rippling across a detonating pink Fibonacci Spike Sphere and debris storm over a reflective checkerboard floor.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Surgery_1.png",
        "artsy_2000_17_surgery_just_let_go.png",
        "Brain Surgery ('Just Let Go') — Operating Theater",
        "crt",
        "1990s point-and-click operating theater with surgical tool inventory, verb actions, and flashing crimson alert cues.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Vouchers.png",
        "artsy_2000_18_fmv_vance_vouchers.png",
        "Archival FMV — 1990s Value Pack & Pizza Vouchers",
        "fmv",
        "Dr. Brad Vance pitching the 1990s Value Pack of complimentary personal pan pizza vouchers during a mandatory Sub-Level 4 TV Break.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Edge_1.png",
        "artsy_2000_19_edge_pipe_hypercube.png",
        "Edge Computing — 3D Aluminum Pipe Hypercube",
        "3d",
        "High-speed banking traversal along metallic conduit pipes wrapping a massive 3D hypercube, complete with manifold key radar HUD.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Loading.png",
        "artsy_2000_20_loading_raytracing_irl.png",
        "CRT Intermission — 'Raytracing IRL' Animated Bumper",
        "crt",
        "Green phosphor retro rubber-hose cartoon playing on the Buck-Fifty CRT monitor between cognitive evaluation protocols.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Editor_2.png",
        "artsy_2000_21_editor_sculpt_chain.png",
        "Ascend Mode 3D Editor — Sculpted Reflective Sphere Chain",
        "3d",
        "User-sculpted curving chain of checkered emerald, cyan, and violet reflective spheres built in Ascend Mode and ready for instant POV-Ray 3.7 turntable export.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Labyrinth_1.png",
        "artsy_2000_22_labyrinth_emerald_crt.png",
        "The Labyrinth — Emerald Phosphor Maze & ECG HUD",
        "crt",
        "Dual-panel phosphor CRT maze and first-person wireframe corridor with live electrocardiogram readout and scanline sprite-catching.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "Chase3D_4.png",
        "artsy_2000_23_chase_checkerboard_horizon.png",
        "Chase Mode — Reflective Checkerboard Pursuit",
        "3d",
        "High-velocity software-rendered 3D pursuit across a rippling blue checkerboard plane with reflective geometric projectiles and skyline peaks.",
    ),
    (
        SCREENSHOT_SOURCE_ROOT / "PizzaRace_1.png",
        "artsy_2000_24_pizza_delivery_race.png",
        "Pizza Delivery Race — 16-Bit Desert Highway Run",
        "crt",
        "OutRun-inspired 5-lane desert highway escape featuring roadside brick barriers, oncoming traffic, and a cosmic rotating pizza skybox.",
    ),
]


BRANDING_SPECS = [
    (
        WEB_ROOT / "assets" / "artsy_2000_logo.png",
        "artsy_2000_logo_transparent.png",
        "Artsy_2000 Official Wordmark (Transparent PNG)",
        "logo",
        True,
    ),
    (
        GAME_ROOT / "assets" / "images" / "ui" / "app_icon.png",
        "buck_fifty_cube_icon.png",
        "Buck-Fifty Neon Hypercube Icon (Square PNG)",
        "logo",
        False,
    ),
    (
        GAME_ROOT / "assets" / "images" / "ui" / "buck_fifty_splash.png",
        "buck_fifty_labs_crt_splash.png",
        "Buck-Fifty Innovation Labs CRT Workstation Splash",
        "keyart",
        False,
    ),
    (
        WEB_ROOT / "assets" / "buck_fifty_supersized_logo.jpg",
        "buck_fifty_labs_manual_emblem.jpg",
        "Buck-Fifty Innovation Labs Print Manual Emblem",
        "logo",
        False,
    ),
    (
        GAME_ROOT / "steam" / "community_pages" / "b50_event_header_1920x622.png",
        "artsy_2000_keyart_banner_1920x622.png",
        "Artsy_2000 Widescreen Key Art Header (1920x622)",
        "keyart",
        False,
    ),
    (
        GAME_ROOT / "steam" / "community_pages" / "b50_event_cover_800x450.png",
        "artsy_2000_keyart_cover_800x450.png",
        "Artsy_2000 16:9 Key Art Cover (800x450)",
        "keyart",
        False,
    ),
    (
        GAME_ROOT / "steam" / "community_pages" / "b50_creator_header_1500x220.png",
        "buck_fifty_studio_banner_1500x220.png",
        "Buck-Fifty Innovation Labs Studio Header (1500x220)",
        "keyart",
        False,
    ),
    (
        GAME_ROOT / "steam" / "store_page" / "b50_showcase_protocols.png",
        "artsy_2000_showcase_protocols.png",
        "Feature Collage — Pure CPU Protocols Showcase",
        "showcase",
        False,
    ),
    (
        GAME_ROOT / "steam" / "store_page" / "b50_showcase_facility.png",
        "artsy_2000_showcase_facility.png",
        "Feature Collage — Suite G & Dr. Brad Vance",
        "showcase",
        False,
    ),
    (
        GAME_ROOT / "steam" / "store_page" / "b50_showcase_cpu_farm.gif",
        "artsy_2000_showcase_cpu_farm.gif",
        "Animated Showcase GIF — Sub-Level 4 Pure CPU Raytracing",
        "showcase",
        False,
    ),
    (
        WEB_ROOT / "tools" / "generated" / "artsy_2000_povray_pipeline_win95_1920x1080.png",
        "artsy_2000_povray_pipeline_win95_1920x1080.png",
        "POV-Ray 3.7 Export & Turntable Pipeline (Retro Win95 Desktop Mockup, 1920x1080)",
        "povray",
        False,
    ),
    (
        WEB_ROOT / "assets" / "povray_chase_spin.gif",
        "artsy_2000_povray_chase_spin.gif",
        "POV-Ray 3.7 Animated GIF Example — Chase Mode 360-Degree Turntable",
        "povray",
        False,
    ),
    (
        WEB_ROOT / "assets" / "povray_turntable.jpg",
        "artsy_2000_povray_turntable_studio.jpg",
        "POV-Ray 3.7 Turntable Render — Ascend Mode Studio",
        "povray",
        False,
    ),
    (
        WEB_ROOT / "assets" / "povray_facility.jpg",
        "artsy_2000_povray_facility_compound.jpg",
        "POV-Ray 3.7 Render — Buck-Fifty Brutalist Compound",
        "povray",
        False,
    ),
    (
        WEB_ROOT / "assets" / "povray_chase.jpg",
        "artsy_2000_povray_chase_diorama.jpg",
        "POV-Ray 3.7 Render — Chase Mode Retrosynth Diorama",
        "povray",
        False,
    ),
    (
        BIGBOX_SOURCE_ROOT / "3D_Renders" / "Artsy_2000_BigBox_3D_Studio.png",
        "artsy_2000_bigbox_3d_studio.jpg",
        "Collector's Big-Box 3D Render (Dark Studio Backdrop)",
        "collector",
        False,
    ),
    (
        BIGBOX_SOURCE_ROOT / "3D_Renders" / "Artsy_2000_BigBox_3D_Transparent.png",
        "artsy_2000_bigbox_3d_transparent.png",
        "Collector's Big-Box 3D Cutout (Transparent PNG for Thumbnails)",
        "collector",
        True,
    ),
    (
        BIGBOX_SOURCE_ROOT / "3D_Renders" / "Artsy_2000_1996_Promo_Poster.jpg",
        "artsy_2000_bigbox_1996_promo_poster.jpg",
        "Collector's Edition 18x24 1996 Battlestation Promo Poster",
        "collector",
        False,
    ),
    (
        BIGBOX_SOURCE_ROOT / "Collectors_Certificate" / "Proof_Certificate_01_of_10_300DPI.png",
        "artsy_2000_collectors_certificate_01_of_10.jpg",
        "Collector's Edition Certificate of Authenticity (#01 / 10 Sample)",
        "collector",
        False,
    ),
]


FACT_SHEET_TXT = """================================================================================
ARTSY_2000 — OFFICIAL PRESS FACT SHEET
================================================================================

GAME TITLE:        Artsy_2000
DEVELOPER:         Andrea Schmitz
PUBLISHER / LABEL: Buck-Fifty Innovation Labs
LOCATION:          Santa Rosa, CA, USA
RELEASE DATE:      February 2027
PRICE:             Free (100% Free — No Microtransactions, Ads, or In-Game Monetization)
PLATFORM:          Windows 10 / 11 (64-bit) — Steam
STEAM STORE:       https://store.steampowered.com/app/5641470/
GENRE:             Multi-Genre Retro Arcade / 1990s Sci-Fi Satire /
                   Software-Raytraced Anthology & Mystery
PLAYERS:           Single-Player + Local 2-Player PvP ("Them Apples")
INPUT SUPPORT:     Full Keyboard, Mouse & Gamepad Support
ACHIEVEMENTS:      153 Steam Achievements + Steam Cloud Saves
ENGINE / RENDER:   Custom C++17 & Win32/GDI Multi-Threaded CPU Software Renderer
                   & Raytracer (Zero GPU / Zero DirectX, OpenGL, or Vulkan)
SOUNDTRACK:        6 Original Synthwave Tracks by Holon
                   (https://holon-subatomic-audio.bandcamp.com/)
WEBSITE:           https://buckfiftylabs.com/
PRESS KIT:         https://buckfiftylabs.com/press/
PRESS CONTACT:     info@buckfiftylabs.com
OFFICIAL TRAILER:  https://youtu.be/hl4ftXtNqVU

--------------------------------------------------------------------------------
ONE-LINE PITCH
--------------------------------------------------------------------------------
A truly free (zero monetization) multi-genre 1990s retro-futuristic arcade escape
— and a deep rabbit hole of cross-media Buck-Fifty Labs secrets — built entirely
in pure C++17 CPU software rendering (zero GPU), spanning 11 playable genres, 74
FMV broadcasts, and one-click POV-Ray 3.7 export of both user-built and live 3D
scenes into multi-themed MP4 and animated GIF turntables.

--------------------------------------------------------------------------------
SHORT DESCRIPTION
--------------------------------------------------------------------------------
Artsy_2000 casts you as Subject 13 inside Buck-Fifty Innovation Labs' Sub-Level 4
— a satirical 1996 Salt Lake City cognitive research bunker promising a $1.50 per
diem and one personal pan pizza voucher. Built from scratch in pure C++17 and
Win32/GDI with zero GPU dependencies, the game shifts seamlessly across 11
narratively connected retro genres, 5 high-pressure CRT interrogations, and 74
archival FMV clips. Beneath its atmospheric arcade gauntlet lies an unusually
deep well of discoverable secrets reaching far into the Buck-Fifty Labs universe
— from unlockable archival TV spots to clues concealed across the companion
1996 website, Volunteer Manual, and graphic novels, including mysteries that can
only be cracked by pairing the game and website together. Players can also
export both their own 3D sculptures and live 3D gameplay scenes directly into
POV-Ray 3.7 scripts and double-click a bundled script to render 360-degree MP4
videos or animated GIFs across 10 color and lighting schemes.

--------------------------------------------------------------------------------
KEY FEATURES
--------------------------------------------------------------------------------
* 11 Narratively Connected Genres + 5 CRT Interrogations:
  1. Chase Mode ("Spike the Ball") — CPU-raytraced 3D pursuit & boss fight
  2. Them Apples (Revenge + Local 2P PvP) — Dual-snake CRT duel vs Daemon 0x0666
  3. Iso-Lation Ward — 14x14 stepped raytraced isometric sentinel containment
  4. Brain Surgery ("Just Let Go") — 90s 8-verb point-and-click theater escape
  5. The Rise ("Fancy a Lift?") — Real-time CPU raytracer & rigid-body physics
  6. The Labyrinth ("Straight Forward") — Emerald wireframe maze & live ECG HUD
  7. Edge Computing — High-speed 3D aluminum pipe hypercube key hunt
  8. Grid-Locked & Pepperoni-Shocked (GPS) — Real Utah USGS aerial triangulation
  9. Blueprint Mode — Split-screen CAD schematic maze & 3D lobby tour
  10. Parking Lot Stealth ("Parxing Jordan") — 23s stealth + Dark Ages shift
  11. Pizza Delivery Race ("Healthful Delivery") — 16-bit 5-lane desert racer
  + 5 timed CRT dialogue interrogations with facility staff.

* A Deep Well of Secrets & Cross-Media Buck-Fifty Lore:
  Some discoveries sit just off the main corridor; others require genuine
  persistence. Players who dig past the primary escape uncover unlockable
  archival TV spots, anomalous broadcast fragments, and mysteries woven across
  the game's accompanying artifacts — the 1996 corporate website
  (buckfiftylabs.com), the 46-page Volunteer Manual, and the graphic novels —
  including hidden content that can only be accessed by using the game and the
  website in tandem. How deep Buck-Fifty Labs really goes depends on how far
  you are willing to look.

* Export User-Created & Live 3D Gameplay Scenes to POV-Ray 3.7 (MP4 & GIF):
  Pressing X exports both player-sculpted 3D creations in Ascend Mode (complete
  with Eric Haines' Standard Procedural Database generator) and live 3D gameplay
  scenes (Chase, The Rise, Edge Computing, Blueprint) straight into genuine
  POV-Ray 3.7 scripts (scene.pov) paired with a zero-setup render.bat launcher.
  Double-clicking render.bat opens an interactive picker for output format
  (MP4, animated GIF, or both) and 10 embedded color/lighting schemes (Original
  Studio, Creme Brulee, Lavender Haze, Matcha Pistachio, Cherry Blossom,
  Blueberry Cyanotype, Blood Orange Valenciana, Espresso Sepia, Peppermint Neon,
  and Midnight Licorice), then runs POV-Ray headless and outputs shareable 360-
  degree raytraced animations.

* 100% Pure CPU Software Rendering (Zero GPU Required):
  Every 3D raytraced reflection, Mode-7 ground plane, CRT curvature shader, and
  scanline filter runs natively on multi-threaded CPU silicon via Win32/GDI —
  no DirectX, OpenGL, or Vulkan required.

* 74 Archival FMV Clips & 50 In-World TV Breaks:
  Full-motion video broadcasts starring Clinical Director Dr. Brad Vance,
  satirical 1990s commercials (Slab-O-Bull, Fissi-Efficient, Omni-Smile, Model
  B-50), unlockable TV spots, and hidden VHS anomalies.

* Deep Replayability & 153 Steam Achievements:
  Includes Relive Trauma mode select, Local 2-Player PvP, Perma-Death, 15-minute
  Speed Run, and 4 full-campaign visual distortion difficulties (Dog Video Wave,
  Green CRT, Rotating Cube, Hexagonal Tiles).

* Truly Free — Zero In-Game Monetization:
  100% free on Steam with no ads, no microtransactions, and no paid DLC
  (all 11 genres, 74 FMVs, and 153 achievements included).

* Original Soundtrack by Holon:
  6 original synthwave compositions ("Everything Has Its Cost", "From These
  Ruins", "Point Of Origin", "Coherence Drift", "Initial State", and "Afterlight")
  streaming seamlessly via XAudio2 with automatic FMV audio ducking.

--------------------------------------------------------------------------------
LIMITED PHYSICAL COLLECTOR'S BIG-BOX EDITION (10 NUMBERED COPIES WORLDWIDE)
--------------------------------------------------------------------------------
Alongside the free Steam release, Andrea Schmitz hand-assembled an
ultra-limited run of TEN (10) numbered 1996-style rigid PC Big-Box Collector's
Editions ("Phase-I 'Prime Subject' First-Harvest Collector's Edition", #01/10
through #10/10). Selected press outlets, reviewers, and retro-PC / unboxing
YouTubers may inquire about receiving a physical box for coverage or unboxing
features (subject to remaining allocation; Steam keys available to all press).

Each 12.4" x 8.8" x 3" rigid Collector's Big-Box includes:
* 1.44 MB 3.5" High-Density Floppy Disk (working retro 1996 Setup Wizard v1.0)
  + Printed Steam Product Key Authorization Slip
* Printed 46-Page "Artsy 2000: Volunteer Survival Manual" Paperback
* Printed Full-Color "Artsy 2000: The $1.50 Breakout!" Graphic Novel (#1)
* Full-Size 18" x 24" 1996 Battlestation Wall Poster
* Official Artsy_2000 & Buck-Fifty Chrome Vinyl Sticker Duo
* Limited "Spikey" Virtual Daemon Action Figure (zero points of articulation;
  legally an action figure, definitely not a massage ball)
* "Subject #13" Cranial Rubber Brain Eraser (with authentic #13 base sticker)
* Hand-Signed, Numbered 7" x 5" Certificate of Cognitive Authenticity (#01-#10)

Physical press box inquiries: info@buckfiftylabs.com (include outlet/channel,
link, coverage format, and shipping country). Physical shipments are primarily
limited to the Continental US (select international outlets considered
case-by-case); digital Steam review keys are available worldwide.

--------------------------------------------------------------------------------
SYSTEM REQUIREMENTS (WINDOWS)
--------------------------------------------------------------------------------
* OS:         Windows 10 or Windows 11 (64-bit)
* Processor:  64-bit multi-core CPU with AVX2 support
              (Intel 4th Gen Core / AMD Ryzen or newer)
* Graphics:   No dedicated 3D GPU required (pure multi-threaded CPU software
              renderer; standard desktop display output only)
* Input:      Keyboard & Mouse, or XInput / standard gamepad
* Notice:     Contains bright flashing patterns, scanlines, CRT flicker, and
              rapid screen distortions (photosensitivity advisory).

--------------------------------------------------------------------------------
STREAMING & MONETIZATION POLICY
--------------------------------------------------------------------------------
Andrea Schmitz / Buck-Fifty Innovation Labs explicitly grants press, reviewers,
YouTubers, Twitch streamers, and content creators permission to record, stream,
publish, and monetize (via ad revenue, sponsorships, tips, and memberships)
gameplay footage, reviews, critiques, and videos featuring Artsy_2000 and the
assets provided in this press kit.

Note on Music: The original soundtrack by Holon is licensed for in-game
distribution; creators are welcome to include game audio in gameplay coverage
and streams with credit to Holon (https://holon-subatomic-audio.bandcamp.com/).

--------------------------------------------------------------------------------
COMPANION MEDIA & LINKS
--------------------------------------------------------------------------------
* Steam Store Page:        https://store.steampowered.com/app/5641470/
* Official 1996 Portal:    https://buckfiftylabs.com/
* Press Kit:               https://buckfiftylabs.com/press/
* Official Trailer:        https://youtu.be/hl4ftXtNqVU
* Book Series (Amazon):    https://www.amazon.com/dp/B0HSFRJ2HQ?binding=paperback&ref=dbs_dp_rwt_sb_pc_tpbk
* Official Merch Shop:     https://buckfiftyverse.myspreadshop.com/
* Soundtrack (Holon):      https://holon-subatomic-audio.bandcamp.com/
* Press & Review Keys:     info@buckfiftylabs.com

Copyright (c) 2026-2027 Andrea Schmitz / Buck-Fifty Innovation Labs.
"""


FACT_SHEET_MD = """# Artsy_2000 — Official Press Fact Sheet

| Field | Details |
| :--- | :--- |
| **Title** | Artsy_2000 |
| **Developer** | Andrea Schmitz |
| **Publisher / Label** | Buck-Fifty Innovation Labs |
| **Location** | Santa Rosa, CA, USA |
| **Release Date** | February 2027 |
| **Price** | Free (100% Free — Zero Microtransactions, Ads, or In-Game Monetization) |
| **Platform** | Windows 10 / 11 (64-bit) via Steam |
| **Steam Store** | https://store.steampowered.com/app/5641470/ |
| **Genre** | Multi-Genre Retro Arcade / 1990s Sci-Fi Satire / Software-Raytraced Anthology & Mystery |
| **Players** | Single-Player + Local 2-Player PvP (*Them Apples*) |
| **Input** | Full Keyboard, Mouse & Gamepad Support |
| **Steam Features** | 153 Steam Achievements, Steam Cloud |
| **Tech Stack** | Custom C++17 & Win32/GDI Multi-Threaded CPU Software Renderer (0% GPU) |
| **Original Soundtrack** | 6 Synthwave Tracks by [Holon](https://holon-subatomic-audio.bandcamp.com/) |
| **Official Website** | https://buckfiftylabs.com/ |
| **Press Kit** | https://buckfiftylabs.com/press/ |
| **Press Contact / Keys** | info@buckfiftylabs.com |

## One-Line Pitch
A truly free (zero monetization) multi-genre 1990s retro-futuristic arcade escape — and a deep well of cross-media Buck-Fifty Labs secrets — built entirely in pure C++17 CPU software rendering (zero GPU), spanning 11 playable genres, 74 FMV broadcasts, and one-click POV-Ray 3.7 export of both user-created and live 3D gameplay scenes into multi-themed MP4/GIF turntables.

## Short Description
*Artsy_2000* casts you as Subject 13 inside Buck-Fifty Innovation Labs' Sub-Level 4 — a satirical 1996 Salt Lake City cognitive research bunker promising a $1.50 per diem and one personal pan pizza voucher. Built from scratch in pure C++17 and Win32/GDI with zero GPU dependencies, the game shifts seamlessly across 11 narratively connected retro genres, 5 timed CRT interrogations, and 74 archival FMV clips. Beneath its atmospheric arcade anthology lies an unexpectedly deep well of secrets reaching into the hidden corners of the Buck-Fifty Labs universe — from unlockable archival TV spots to clues embedded across the companion 1996 website, Volunteer Manual, and graphic novels, including mysteries that only unlock when game and website are investigated together. Players can also export both their own 3D sculptures and live 3D gameplay scenes into genuine POV-Ray 3.7 scripts and double-click a bundled script to render 360° MP4 videos or animated GIFs across 10 color and lighting schemes.

## Key Features
- **11 Narratively Connected Campaign Modes + 5 Staff Interrogations:** Chase Mode, Them Apples (CRT Snake + Local 2P PvP), Iso-Lation Ward (14×14 isometric raytraced arena), Brain Surgery (*Just Let Go* 90s point-and-click), The Rise (CPU raytracer + physics), The Labyrinth (wireframe maze + ECG vitals), Edge Computing (3D aluminum pipe hypercube), Grid-Locked & Pepperoni-Shocked (Utah USGS satellite triangulation), Blueprint Mode (CAD schematic + 3D lobby tour), Parking Lot Stealth (with Dark Ages oxygen hallucination), and Pizza Delivery Race (OutRun-style desert highway).
- **Deep Well of Secrets & Cross-Media Buck-Fifty Lore:** From readily spotted curiosities to buried facility lore, *Artsy_2000* rewards curious investigators with unlockable archival TV spots, secrets tucked into the companion 1996 website (`buckfiftylabs.com`), the 46-page Volunteer Manual, and the graphic novels — plus hidden revelations that can only be discovered by combining the game and website together.
- **POV-Ray 3.7 Export & One-Click Multi-Lighting MP4/GIF Pipeline:** Export both player-built 3D sculptures (*Ascend Mode* + Eric Haines' SPD generator) and live 3D gameplay scenes (*Chase*, *The Rise*, *Edge Computing*, *Blueprint*) into authentic `scene.pov` raytracing scripts. Double-clicking the generated `render.bat` lets players pick MP4, animated GIF, or both — plus **10 lighting & color schemes** (*Original Studio*, *Crème Brûlée*, *Lavender Haze*, *Matcha Pistachio*, *Cherry Blossom*, *Blueberry Cyanotype*, *Blood Orange Valenciana*, *Espresso Sepia*, *Peppermint Neon*, and *Midnight Licorice*) — and runs POV-Ray headless to output smooth 360° animations.
- **Zero GPU Dependencies:** Multi-threaded CPU software rasterization, Phong raytracing, and CRT post-processing written in pure C++17 & Win32/GDI.
- **74 Archival FMV Clips (50 TV Breaks):** Hosted by Clinical Director Dr. Brad Vance with satirical 1996 commercials, unlockable TV spots, and hidden VHS anomalies.
- **153 Steam Achievements & 7 Campaign Modes:** Normal (*Joe Six-Pack*), *Perma-Death*, *Speed Run*, and 4 visual distortion campaigns (*Dog Video Wave*, *Green CRT*, *Rotating Cube*, *Hexagonal Tiles*).
- **Original Soundtrack by Holon:** *Everything Has Its Cost*, *From These Ruins*, *Point Of Origin*, *Coherence Drift*, *Initial State*, and *Afterlight*.
- **Truly Free (Zero Monetization):** 100% free on Steam with no ads, no microtransactions, and no in-game purchases.

## Limited Physical Collector's Big-Box Edition (10 Numbered Copies Worldwide)
Alongside the free Steam release, an ultra-limited run of **10 numbered 1996-style rigid PC Big-Box Collector's Editions** (*Phase-I "Prime Subject" First-Harvest Collector's Edition*, `#01/10`–`#10/10`) has been hand-assembled. Selected press outlets, reviewers, and unboxing/retro-PC creators are welcome to inquire about receiving one of the remaining physical boxes for coverage (`info@buckfiftylabs.com`). Physical shipments are primarily limited to the Continental US (select international outlets considered case-by-case); digital Steam review keys remain immediately available worldwide to all press.

Each **12.4" × 8.8" × 3"** rigid collector's box contains:
- **1.44 MB 3.5" Floppy Disk** (working retro 1996 Setup Wizard v1.0) + printed **Steam Key Authorization Slip**
- **Printed 46-Page Volunteer Survival Manual** paperback + **Printed Full-Color Graphic Novel** (*The $1.50 Breakout!*, Issue #1)
- **18" × 24" 1996 Battlestation Wall Poster** + **Artsy_2000 & Buck-Fifty Vinyl Sticker Duo**
- **"Spikey" Virtual Daemon Action Figure** (spiky orb w/ zero points of articulation) + **"Subject #13" Rubber Brain Eraser** (with `#13` base seal)
- **Hand-Signed, Numbered 7" × 5" Certificate of Cognitive Authenticity** (`#01/10`–`#10/10`)

## Videos & Links
- **Official Broadcast Trailer:** https://youtu.be/hl4ftXtNqVU
- **Raytracing & POV-Ray Archive Reel:** https://www.youtube.com/watch?v=lHGAPG5uiAc
- **From Utah to Pixar (3D Graphics Heritage):** https://youtu.be/dSGkUbqt4p0
- **Steam Store:** https://store.steampowered.com/app/5641470/
- **1996 Corporate Site & Companion PDFs:** https://buckfiftylabs.com/
- **Official Print Book Series (Amazon):** https://www.amazon.com/dp/B0HSFRJ2HQ?binding=paperback&ref=dbs_dp_rwt_sb_pc_tpbk
- **Merchandise Shop:** https://buckfiftyverse.myspreadshop.com/
- **Press & Review Keys:** info@buckfiftylabs.com

## Streaming & Monetization Policy
Press, reviewers, YouTubers, and streamers are explicitly permitted to capture, broadcast, publish, and monetize gameplay, reviews, and coverage of *Artsy_2000* using any assets included in this press kit.
"""


README_PRESS_TXT = """ARTSY_2000 — PRESS KIT ASSET USAGE GUIDE
========================================

All screenshots, logos, key art, POV-Ray renders, pipeline mockups, and text
contained in this archive are cleared for editorial, review, news, streaming,
YouTube thumbnail, and event/festival coverage of Artsy_2000 (Andrea Schmitz / Buck-Fifty
Innovation Labs).

- Steam Store:    https://store.steampowered.com/app/5641470/
- Official Site:  https://buckfiftylabs.com/
- Press Kit:      https://buckfiftylabs.com/press/
- Press Contact:  info@buckfiftylabs.com

Thank you for covering Artsy_2000!
"""


README_WALLPAPERS_TXT = """ARTSY_2000 & 3MP1RE — OFFICIAL DESKTOP WALLPAPER PACK (45 THEMES)
=================================================================

Includes 45 distinct desktop wallpapers spanning the Artsy_2000 website,
press kit, Steam store & library themes, Collector's Big-Box art, POV-Ray 3.7
renders, Sub-Level 4 CRT terminals, Buck-Fifty-Verse lore, and the full 3MP1RE
Cyberspace Edition (all rival hacker alliances, MegaCorps, S13 Syndicate HQ,
SLC Public Library / Libr-O-Tron 3000, cutscene key art, hacker crew trios,
economy schematic & systems handbook, Libr-O-Tron 3000 V.S. ARTSY_2000
showdown, and 3MP1RE logo).

Every design is natively composed for 4 standard desktop resolutions (180 files):
  - 1920x1200_16x10_WUXGA/      (16:10 WUXGA)
  - 2560x1440_16x9_QHD/         (16:9 QHD / 1440p — scales cleanly to 1080p)
  - 3840x2160_16x9_4K/          (16:9 4K UHD)
  - 3440x1440_21x9_Ultrawide/   (21:9 UWQHD Ultrawide)

Also includes Preview_Sheet_01_to_10.jpg, Preview_Sheet_11_to_20.jpg,
Preview_Sheet_21_to_30.jpg, and Preview_Sheet_31_to_45.jpg for quick browsing.
Cleared for personal desktop use and editorial/stream coverage.

- Steam Store:    https://store.steampowered.com/app/5641470/
- Official Site:  https://buckfiftylabs.com/
- Press Kit:      https://buckfiftylabs.com/press/
- Press Contact:  info@buckfiftylabs.com
"""


def build_wallpapers_zip() -> Path:
    """Packages all 45 wallpapers x 4 resolutions as crisp progressive JPGs safely under GitHub's 100 MB limit."""
    if not WALLPAPERS_SOURCE_ROOT.exists():
        raise FileNotFoundError(f"Missing wallpapers source folder: {WALLPAPERS_SOURCE_ROOT}")
    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    zip_wallpapers = DOWNLOADS_DIR / "Artsy_2000_Wallpapers.zip"
    res_folders = [
        "1920x1200_16x10_WUXGA",
        "2560x1440_16x9_QHD",
        "3840x2160_16x9_4K",
        "3440x1440_21x9_Ultrawide",
    ]
    sheet_names = (
        "Preview_Sheet_01_to_10.jpg",
        "Preview_Sheet_11_to_20.jpg",
        "Preview_Sheet_21_to_30.jpg",
        "Preview_Sheet_31_to_45.jpg",
    )

    # Try high JPEG quality first and step down only if needed to remain strictly < 95 MB for GitHub.
    chosen_q = 82
    count = 0
    for q in (84, 80, 76, 72):
        count = 0
        with zipfile.ZipFile(zip_wallpapers, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
            zf.writestr("Artsy_2000_Wallpapers/README_WALLPAPERS.txt", README_WALLPAPERS_TXT)
            for sheet_name in sheet_names:
                sp = WALLPAPERS_SOURCE_ROOT / sheet_name
                if sp.exists():
                    zf.write(sp, arcname=f"Artsy_2000_Wallpapers/{sheet_name}")
            for fld in res_folders:
                sub = WALLPAPERS_SOURCE_ROOT / fld
                if not sub.exists():
                    raise FileNotFoundError(f"Missing wallpaper resolution folder: {sub}")
                for png in sorted(sub.glob("*.png")):
                    buf = io.BytesIO()
                    with Image.open(png) as im:
                        im.convert("RGB").save(
                            buf, format="JPEG", quality=q, subsampling=2, optimize=True, progressive=True
                        )
                    arc = f"Artsy_2000_Wallpapers/{fld}/{png.stem}.jpg"
                    zf.writestr(arc, buf.getvalue())
                    count += 1
        sz = zip_wallpapers.stat().st_size
        chosen_q = q
        if sz < 95 * 1024 * 1024:
            break
    sz = zip_wallpapers.stat().st_size
    assert sz < 98 * 1024 * 1024, f"Wallpapers ZIP too close to GitHub 100MB limit: {sz:,} B"
    print(f"Wallpapers ZIP: {zip_wallpapers.name} -> {count} wallpapers (Q{chosen_q}), {sz:,} B ({fmt_size(sz)})")
    return zip_wallpapers


def fmt_size(num_bytes: int) -> str:
    if num_bytes >= 1024 * 1024:
        return f"{num_bytes / (1024 * 1024):.1f} MB"
    return f"{max(1, round(num_bytes / 1024))} KB"


def validate_screenshot_sources():
    """Verify every curated screenshot exists, is native 1920x1200 (never _1920x1080), and has unique names."""
    seen_src = set()
    seen_dst = set()
    for src, dst_name, *_ in SCREENSHOT_SPECS:
        if "_1920x1080" in src.name.lower():
            raise ValueError(f"Disallowed _1920x1080 variant in SCREENSHOT_SPECS: {src.name}")
        if not src.exists():
            raise FileNotFoundError(f"Missing curated screenshot source: {src}")
        with Image.open(src) as im:
            if im.size != (1920, 1200):
                raise ValueError(
                    f"Unexpected resolution for {src.name}: {im.size} (expected 1920x1200)"
                )
        if src.name in seen_src:
            raise ValueError(f"Duplicate source screenshot in SCREENSHOT_SPECS: {src.name}")
        if dst_name in seen_dst:
            raise ValueError(f"Duplicate destination filename in SCREENSHOT_SPECS: {dst_name}")
        seen_src.add(src.name)
        seen_dst.add(dst_name)


def build():
    validate_screenshot_sources()

    MEDIA_SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
    MEDIA_BRANDING_DIR.mkdir(parents=True, exist_ok=True)
    MEDIA_THUMBS_DIR.mkdir(parents=True, exist_ok=True)
    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)

    # Pre-validate branding sources BEFORE clearing directories; if an intermediate generated
    # asset under tools/generated/ is absent, preserve the already-built copy in media/branding/.
    preserved_branding: dict[str, bytes] = {}
    for src, dst_name, *_ in BRANDING_SPECS:
        if not src.exists():
            existing = MEDIA_BRANDING_DIR / dst_name
            if existing.exists():
                preserved_branding[dst_name] = existing.read_bytes()
            else:
                raise FileNotFoundError(f"Missing branding source: {src}")

    # Clear old generated files in target folders so re-runs stay clean
    for d in (MEDIA_SCREENSHOTS_DIR, MEDIA_BRANDING_DIR, MEDIA_THUMBS_DIR, DOWNLOADS_DIR):
        for child in d.iterdir():
            if child.is_file():
                child.unlink()

    manifest = {"screenshots": [], "branding": [], "downloads": {}}

    # 1. Export lossless 1920x1200 RGB PNGs (stripping unused opaque alpha channels
    #    with zlib level 9 so Artsy_2000_Press_Kit.zip stays well under GitHub's 100 MB limit)
    #    + generate lightweight web thumbnails (640x400 JPG).
    for src, dst_name, title, category, caption in SCREENSHOT_SPECS:
        if not src.exists():
            raise FileNotFoundError(f"Missing screenshot source: {src}")
        dst = MEDIA_SCREENSHOTS_DIR / dst_name
        thumb_name = Path(dst_name).stem + ".jpg"
        thumb_dst = MEDIA_THUMBS_DIR / thumb_name
        with Image.open(src) as im:
            w, h = im.size
            rgb = im.convert("RGB")
            rgb.save(dst, format="PNG", optimize=True, compress_level=9)
            thumb = rgb.resize((640, 400), Image.Resampling.LANCZOS)
            thumb.save(thumb_dst, format="JPEG", quality=84, optimize=True, progressive=True)
        size = dst.stat().st_size
        manifest["screenshots"].append({
            "file": f"media/screenshots/{dst_name}",
            "thumb": f"media/thumbs/{thumb_name}",
            "filename": dst_name,
            "source": src.name,
            "title": title,
            "category": category,
            "caption": caption,
            "width": w,
            "height": h,
            "bytes": size,
            "sizeLabel": fmt_size(size),
        })

    # 2. Copy curated branding / logos / key art / renders / collector box art (+ preview thumb for heavy assets)
    for src, dst_name, title, kind, transparent in BRANDING_SPECS:
        dst = MEDIA_BRANDING_DIR / dst_name

        # Smart format conversion & optimization for large 300-DPI Collector's Edition source PNGs
        # so Artsy_2000_Press_Kit.zip stays well under GitHub's 100 MB file limit while staying print/editorial crisp!
        if not src.exists():
            if dst_name in preserved_branding:
                dst.write_bytes(preserved_branding[dst_name])
            else:
                raise FileNotFoundError(f"Missing branding source: {src}")
        elif dst_name == "artsy_2000_bigbox_3d_transparent.png":
            with Image.open(src) as im_rgba:
                tw = 1500
                th = max(1, round(im_rgba.height * (tw / im_rgba.width)))
                im_rgba.convert("RGBA").resize((tw, th), Image.Resampling.LANCZOS).save(
                    dst, format="PNG", optimize=True, compress_level=9
                )
        elif dst.suffix.lower() == ".jpg" and src.suffix.lower() != ".jpg":
            with Image.open(src) as im_rgb:
                im_rgb.convert("RGB").save(dst, format="JPEG", quality=93, subsampling=0, optimize=True, progressive=True)
        else:
            shutil.copy2(src, dst)

        with Image.open(dst) as im:
            w, h = im.size
            # Generate crisp web preview JPEG for heavy banners, Win95 pipeline mockup, and tall collector's renders
            if dst_name in (
                "artsy_2000_povray_pipeline_win95_1920x1080.png",
                "artsy_2000_keyart_banner_1920x622.png",
                "artsy_2000_bigbox_3d_studio.jpg",
                "artsy_2000_bigbox_1996_promo_poster.jpg",
                "artsy_2000_collectors_certificate_01_of_10.jpg",
            ):
                tw = 1200 if w >= h else 960
                th = max(1, round(h * (tw / w)))
                prev = im.convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
                prev.save(
                    MEDIA_THUMBS_DIR / (Path(dst_name).stem + ".jpg"),
                    format="JPEG",
                    quality=88,
                    optimize=True,
                    progressive=True,
                )
        size = dst.stat().st_size
        manifest["branding"].append({
            "file": f"media/branding/{dst_name}",
            "filename": dst_name,
            "title": title,
            "kind": kind,
            "transparent": transparent,
            "width": w,
            "height": h,
            "bytes": size,
            "sizeLabel": fmt_size(size),
        })

    # 3. Write standalone Fact Sheet files
    fs_txt_path = DOWNLOADS_DIR / "Artsy_2000_Fact_Sheet.txt"
    fs_md_path = DOWNLOADS_DIR / "Artsy_2000_Fact_Sheet.md"
    fs_txt_path.write_text(FACT_SHEET_TXT.strip() + "\n", encoding="utf-8")
    fs_md_path.write_text(FACT_SHEET_MD.strip() + "\n", encoding="utf-8")

    # 4. Build ZIP archives (deflate compression level 9)
    zip_screenshots = DOWNLOADS_DIR / "Artsy_2000_Screenshots.zip"
    with zipfile.ZipFile(zip_screenshots, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("README_PRESS.txt", README_PRESS_TXT)
        for item in manifest["screenshots"]:
            src_file = PRESS_ROOT / item["file"]
            zf.write(src_file, arcname=f"Artsy_2000_Screenshots/{item['filename']}")

    zip_branding = DOWNLOADS_DIR / "Artsy_2000_Logos_KeyArt.zip"
    with zipfile.ZipFile(zip_branding, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("README_PRESS.txt", README_PRESS_TXT)
        for item in manifest["branding"]:
            src_file = PRESS_ROOT / item["file"]
            zf.write(src_file, arcname=f"Artsy_2000_Logos_KeyArt/{item['filename']}")

    zip_full = DOWNLOADS_DIR / "Artsy_2000_Press_Kit.zip"
    with zipfile.ZipFile(zip_full, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        zf.writestr("Artsy_2000_Press_Kit/README_PRESS.txt", README_PRESS_TXT)
        zf.write(fs_txt_path, arcname="Artsy_2000_Press_Kit/FACT_SHEET.txt")
        zf.write(fs_md_path, arcname="Artsy_2000_Press_Kit/FACT_SHEET.md")
        for item in manifest["screenshots"]:
            src_file = PRESS_ROOT / item["file"]
            zf.write(src_file, arcname=f"Artsy_2000_Press_Kit/screenshots/{item['filename']}")
        for item in manifest["branding"]:
            src_file = PRESS_ROOT / item["file"]
            zf.write(src_file, arcname=f"Artsy_2000_Press_Kit/branding/{item['filename']}")

    zip_wallpapers = build_wallpapers_zip()

    for key, p in [
        ("full", zip_full),
        ("screenshots", zip_screenshots),
        ("branding", zip_branding),
        ("wallpapers", zip_wallpapers),
        ("factsheet_txt", fs_txt_path),
        ("factsheet_md", fs_md_path),
    ]:
        sz = p.stat().st_size
        manifest["downloads"][key] = {
            "file": f"downloads/{p.name}",
            "filename": p.name,
            "bytes": sz,
            "sizeLabel": fmt_size(sz),
        }

    print(json.dumps(manifest["downloads"], indent=2))
    print(f"Screenshots: {len(manifest['screenshots'])}, Branding: {len(manifest['branding'])}")
    assert zip_full.stat().st_size < 98 * 1024 * 1024, f"Full press kit ZIP too close to GitHub 100MB limit: {zip_full.stat().st_size:,} B"
    for item in manifest["branding"]:
        if item["kind"] in ("povray", "collector"):
            print(f"  {item['kind'].upper()}: {item['filename']} -> {item['width']}x{item['height']} ({item['sizeLabel']})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--wallpapers-only", action="store_true", help="Only rebuild Artsy_2000_Wallpapers.zip")
    args = parser.parse_args()
    if args.wallpapers_only:
        build_wallpapers_zip()
    else:
        build()
