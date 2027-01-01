#!/usr/bin/env python3
"""Check every text/ground pair on the street against WCAG.

The zine table says in its own words that "clashing is not the same as illegible",
and Your Room makes 4.5:1 a condition of taking the keys. A claim like that has to
be checkable or it is decoration. This is the check.

Large text (>=24px, or >=18.66px bold) is held to 3:1 per WCAG 1.4.3; everything
else to 4.5:1. Each pair below names where it is used so a failure is findable.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def lum(hexstr):
    h = hexstr.lstrip("#")
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def ratio(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)

def declared():
    """Every hex value in love.css's :root, as lowercase strings.

    WHY THIS EXISTS. This file keeps its own copies of the site's colours, which
    is fine right up until one of them drifts -- and one did: --cedar was
    lightened in the stylesheet so a drawing's outline would pass, and the copy
    here stayed on the old value. The pair that caught it was measuring a colour
    no longer on the site, which is a checker reporting confidently about
    nothing. Rather than trust care, the run below refuses if a colour is
    declared in :root and appears nowhere in this file.

    It is a coverage check and not an equality check, on purpose: several
    grounds here are composites nobody declared (GLOW, SHAFT, LAMPLIT, the
    scanline tints) and several :root colours are deliberately measured through
    a composite instead. What it can say for certain is that a value declared
    over there is known over here."""
    src = (ROOT / "love.css").read_text()
    root = src[src.index(":root {"):src.index("\n}", src.index(":root {"))]
    # COMMENTS STRIPPED FIRST. That block explains itself at length, and the
    # explanations quote colours -- including #8a7462, the one value of Helen's
    # this repo changed, which is written down there precisely so it is not
    # forgotten. Reading it as a declaration made this tool demand a measurement
    # for a colour that is not on the site.
    root = re.sub(r"/\*.*?\*/", " ", root, flags=re.S)
    return {h.lower() for h in re.findall(r"#[0-9A-Fa-f]{6}", root)}


INK, INK2, INK3 = "#15121f", "#241d33", "#4a3f67"
CHALK, CREAM, PAPER = "#c8bfe0", "#FFF3E6", "#EDEAE2"
PINK, HOT, ORANGE, YELLOW = "#FF2D95", "#FF3D9A", "#FF8A00", "#FFE100"
GREEN, CYAN, VIOLET, RED = "#22E06A", "#00D4FF", "#AC5BFF", "#C4002B"
BLUE, VIOLET_DEEP = "#1770C2", "#7B28DD"
NAVE, NICHE, GLASS, LEAF = "#1A0A33", "#170A2B", "#0E0520", "#F0C453"
DUSK, SPRUCE, BARK = "#0E1A18", "#13241F", "#2A3A31"
BONE, LICHEN, MOSS, MOON = "#EFE9DC", "#C6D2C4", "#8FAE88", "#E7D9A8"
HEARTH, TENT, CANVAS, CANVAS_2 = "#150F0E", "#1B1310", "#241A16", "#2C1F19"
CARPET, CAB, CRT = "#160A26", "#241038", "#06171C"
COIN, MINT, ZAP = "#FFC21A", "#4BF0C6", "#FF6BE4"
TUBE, TUBE2 = "#B9C6D6", "#9AA7BA"
TALLOW, TALLOW2, TALLOW3 = "#F2E6D4", "#C2AC91", "#A4907B"
# The two colours that exist only inside the campground's pitch drawings, and
# nowhere in the stylesheet: they are a picture's inks rather than a room's
# palette, the same way the stream's and the crown's are. SUNFLOWER is the
# hermitage's flower heads; SCREEN is its one lit window, which is a laptop and
# not a flame -- the structural opposite of the yurt's candle next to it.
SUNFLOWER, SCREEN = "#E8C33A", "#A3D4DF"
LINGER = "#F08A5D"   # the last sun on the top of the Bough House's tree, on its sign
FAR = "#DCEBFF"      # the Mountain Cabin's one lit window, up among the stars, on its sign
THROUGH = "#F07AC0"  # the Aerial Arbour's canvas lit from inside, every other stripe, on its sign
BREATH = "#F7C08E"   # Luis's Burrow's warm breath rising lit out of its mouth, on its sign
# The Solarpunk Hermitage (love.css §19), and THE FIRST ROOM ON THIS STREET
# WHOSE TYPE IS DARK ON LIGHT ALL THE WAY DOWN. Which inverts the usual job of
# this file: everywhere else the risk is an ink too dim against a dark ground,
# and here it is an ink too PALE against a bright one -- so the accents are the
# dangerous colours rather than the greys, and --bloom was darkened twice before
# it passed on the noon ground.
NOON, NOON2 = "#F7F3E6", "#ECE6D2"
# The Community Center (love.css §51). Sage lime plaster in north light through
# one window onto a hillside, with a window seat (repainted 2026-10-23 for a
# softer, low-stimulation room). Every word is on the flat plaster, CTR_PLASTER,
# with nothing laid over it; the pale ash objects on it are carried by CTR_GRAIN.
CTR_PLASTER, CTR_HOLLOW, CTR_PLATE = "#CFD8C6", "#BAC5B0", "#F2F4EE"
CTR_INK, CTR_INK2, CTR_LINK = "#1D2820", "#3B4A40", "#8A3418"
CTR_ASH, CTR_GRAIN, CTR_SKY, CTR_FORM = "#ECE3D0", "#6F5A3C", "#E6ECEB", "#FBF8F1"
# The CB radio, which floats in every room once somebody has signed on. Read the
# note beside --cb-case in love.css §2.
CB_CASE, CB_BAR, CB_STEEL, CB_STEEL2 = "#121315", "#24272B", "#D8DCE1", "#A3AAB3"
CB_LCD, CB_AMBER, CB_AMBER2 = "#1B1305", "#FFB83F", "#D9A042"
# ITS OTHER COLOUR SCHEMES (2026-10-17), the same seven parts in other clothes,
# each chosen by somebody for their own radio. Every one makes every pair the
# amber set makes, below, so a scheme cannot be added with a part unmeasured;
# both High contrasts are held to 7:1 as well as to the bar every pair is held to.
# SPRING AND SUMMER'S CHEERS (2027-01-01): a season of the chat page's cheer with no
# radio theme. Each is its name, the ground its drawing stands on, its sign's four
# inks, which every word is in, and its drawing's, which are aria-hidden and carry
# none: those are ornament, their measurement worked out here and not typed.
CHEERS = {
    "St. Patrick's Day": ("sky", {"bar": "#0B2A1A", "steel": "#EDF9EE", "amber": "#B9F08A", "amber-2": "#F7D774", "dusk": "#8EC9E8", "sky": "#DDF2F0", "far": "#9CCF9A", "hill": "#3F9350", "leaf": "#2F8046", "bright": "#55B95C", "soil": "#14502E", "white": "#FBFEFD", "red": "#E4574F", "orange": "#F0934A", "yellow": "#F7D65A", "green": "#57B868", "blue": "#5596DD", "violet": "#9271CF"}),
    "Eid": ("sky", {"bar": "#07242B", "steel": "#E9F7F5", "amber": "#FFD88A", "amber-2": "#8FE0D2", "lcd": "#061B26", "sky": "#0E3B47", "dusk": "#1B5A62", "shade": "#0C4A4E", "gold": "#F0BE56", "brass": "#C9953A", "glow": "#FFE6A6", "rose": "#F07F93", "teal": "#3FB8A8", "violet": "#A98BE6", "line": "#08262C", "biscuit": "#DDA763", "white": "#FFF6E6", "date": "#7C4526"}),
    "Passover": ("sky", {"bar": "#1B1B3E", "steel": "#F2F1FF", "amber": "#F9E0A0", "amber-2": "#A9CCFF", "lcd": "#1A1C42", "sky": "#3A3D78", "dusk": "#8D7FB4", "cloth": "#F4F1E8", "gold": "#E8C25A", "blue": "#4E79C4", "matzo": "#EBCB93", "toast": "#B07A3E", "leaf": "#5A9E62", "white": "#FFFDF8", "pink": "#F6B4CA", "orange": "#EE9A3C", "branch": "#5B4238", "glow": "#DCEBFA", "red": "#8E1F45"}),
    "Holi": ("sky", {"bar": "#3A0C40", "steel": "#FFF0FA", "amber": "#FFE066", "amber-2": "#7FE7DC", "dusk": "#CFE9FA", "sky": "#FDF6E9", "soil": "#5B3A52", "pink": "#EE3E8E", "yellow": "#FFC721", "teal": "#14B4AC", "violet": "#8A4FD0", "orange": "#FF7E2E", "green": "#55B93D", "blue": "#3283E2", "gold": "#DDA83C", "rim": "#96691D"}),
    "Easter": ("sky", {"bar": "#2B2350", "steel": "#F6F2FF", "amber": "#FFE48A", "amber-2": "#F9B7D2", "dusk": "#A9D8F5", "sky": "#EAF7F0", "far": "#B5DDA0", "grass": "#7CBF5E", "leaf": "#43904A", "soil": "#3C7A42", "pink": "#F59ABF", "blue": "#6FB5E8", "yellow": "#FFD85C", "violet": "#A98ADD", "white": "#FFFEFA", "orange": "#F9A03F", "red": "#E9546B", "fur": "#B99476", "line": "#3A2A2C"}),
    "Pride": ("dusk", {"bar": "#1A1030", "steel": "#F2ECFF", "amber": "#FFE25C", "amber-2": "#8FE3FF", "lcd": "#150E2E", "dusk": "#47307A", "wall": "#241845", "red": "#E8343F", "orange": "#FA8A2A", "yellow": "#FFD93B", "green": "#22A152", "blue": "#2F62DA", "violet": "#8A3DB6", "sky": "#67CCF5", "pink": "#F6A6BC", "white": "#FFFFFF", "magenta": "#D62B82", "purple": "#8B46B0", "black": "#1F1B26", "grey": "#A4A4AA"}),
    "Juneteenth": ("sky", {"bar": "#0F1740", "steel": "#F2F4FF", "amber": "#FFDE82", "amber-2": "#FFA79A", "lcd": "#0B1236", "sky": "#24397F", "violet": "#8A4A86", "orange": "#F08A4E", "glow": "#FFD590", "red": "#B3202F", "bloom": "#F0525A", "leaf": "#2F6B3C", "white": "#FFFDF6", "gold": "#F5C24E", "blue": "#3F66C8"}),
    "Independence Day": ("sky", {"bar": "#0A1236", "steel": "#EEF3FF", "steel-2": "#B9C6E6", "amber": "#FFFFFF", "amber-2": "#FFA3A3", "lcd": "#060C26", "sky": "#14205A", "dusk": "#3A3F86", "red": "#F2545E", "white": "#F8FAFF", "blue": "#7FA9FF", "line": "#050A1E"}),
    "Disability Pride": ("sky", {"bar": "#1E1F24", "steel": "#EDEDF0", "amber": "#EEDE77", "amber-2": "#9AD3EA", "lcd": "#222328", "sky": "#43444B", "soil": "#2C2D33", "red": "#CF7280", "gold": "#EEDE77", "white": "#E9E9E9", "blue": "#7BC2E0", "green": "#3BB07D", "line": "#17181C"}),
}

CB_SCHEMES = {
    "Daylight":      dict(case="#F1EFEA", bar="#DCD8CF", steel="#1E2328", steel2="#505A64",
                          lcd="#FFF9EC", amber="#5C3B00", amber2="#7A5414"),
    "High contrast": dict(case="#000000", bar="#262626", steel="#FFFFFF", steel2="#E0E0E0",
                          lcd="#000000", amber="#FFE500", amber2="#FFF4A0"),
    "High contrast light": dict(case="#E8E3D8", bar="#BBB6AB", steel="#000000", steel2="#2E2E2E",
                          lcd="#E8E3D8", amber="#001C66", amber2="#2A2A2A"),
    "Green screen":  dict(case="#C6CBD0", bar="#A9B1B8", steel="#13171B", steel2="#343C44",
                          lcd="#B9D3A1", amber="#0D2A0D", amber2="#25451F"),
    "Red readout":   dict(case="#26292D", bar="#2E3136", steel="#E6E8EB", steel2="#B3BAC2",
                          lcd="#160404", amber="#FF7468", amber2="#E8877D"),
    "Teal glow":     dict(case="#0E1A24", bar="#1C2A36", steel="#DCE6EE", steel2="#A2B3C2",
                          lcd="#03100F", amber="#4FF0D2", amber2="#3FC7AE"),
    "Solarized dark": dict(case="#002B36", bar="#001F27", steel="#EEE8D5", steel2="#93A1A1",
                          lcd="#00212B", amber="#B58900", amber2="#2AA198"),
    "Solarized light":dict(case="#FDF6E3", bar="#EEE8D5", steel="#073642", steel2="#586E75",
                          lcd="#FFFBEF", amber="#8A5A00", amber2="#1F6E66"),
    "Biophilic":      dict(case="#F5EFE2", bar="#ECE1CD", steel="#241F1A", steel2="#37502F",
                          lcd="#FBF7ED", amber="#8A3520", amber2="#3C5A33"),
    "Star Stuff":     dict(case="#0F0F1C", bar="#17172B", steel="#F4F2FB", steel2="#B8AED0",
                          lcd="#0A0A14", amber="#A78BFA", amber2="#C4B5D4"),
    "LCARS":          dict(case="#000000", bar="#000000", steel="#FFCC99", steel2="#CC99CC",
                          lcd="#000000", amber="#FF9900", amber2="#9999FF"),
    "Max Glitter":    dict(case="#15121F", bar="#241D33", steel="#FFF3E6", steel2="#C8BFE0",
                          lcd="#0E0520", amber="#FF5CB0", amber2="#3DE0FF"),
    "Solarpunk":      dict(case="#F7F1DA", bar="#E8DEB5", steel="#1F2E1A", steel2="#46582B",
                          lcd="#FFFBEA", amber="#7A4E00", amber2="#2F5D2A"),
    "Biomechanical":  dict(case="#0E100F", bar="#1A1E1C", steel="#CDD5CC", steel2="#909C92",
                          lcd="#070908", amber="#B7CDBE", amber2="#8FA394"),
    "Greeble":        dict(case="#A3A9AE", bar="#959CA2", steel="#0E1012", steel2="#24292D",
                          lcd="#C9CDD1", amber="#5A0E0E", amber2="#2E3439"),
    "Crip Cyborg":    dict(case="#0F232A", bar="#18333C", steel="#E8F3F2", steel2="#A9C5C4",
                          lcd="#06151A", amber="#7CF0C8", amber2="#F2C14E"),
    "Unicorn Poop":   dict(case="#FFF5FB", bar="#FBE2F1", steel="#3A1747", steel2="#6A3D7A",
                          lcd="#FFFFFF", amber="#8E1B6E", amber2="#5B3D8F"),
    "Wabi-sabi":      dict(case="#E9E2D3", bar="#D9CEB7", steel="#2B2622", steel2="#5A5047",
                          lcd="#F3EEE3", amber="#7A3A1A", amber2="#5A5047"),
    "Zelda Amp":      dict(case="#1F3A24", bar="#2B4D2F", steel="#F4EFD6", steel2="#B9D2A8",
                          lcd="#17153D", amber="#F2C94C", amber2="#B9B4F0"),
    "Microchip":      dict(case="#123F1E", bar="#0D2E16", steel="#F0F2E6", steel2="#A9C9A4",
                          lcd="#0A140D", amber="#E8C35A", amber2="#7EE07E"),
    "ASCII-Amp":      dict(case="#000000", bar="#111111", steel="#FFFFFF", steel2="#45D6D6",
                          lcd="#000000", amber="#F4E04D", amber2="#6FE36F"),
    "Super Mario Land Amp": dict(case="#F4E4A6", bar="#E7CF7E", steel="#3A1E08", steel2="#6B4A1E",
                          lcd="#E4ECFF", amber="#1F2F8F", amber2="#7A2E12"),
    "Dig Dug Amp":    dict(case="#3A140A", bar="#4E1C0E", steel="#FFE9C2", steel2="#F2B266",
                          lcd="#000000", amber="#FFD23F", amber2="#FF9A3C"),
    "deviantAMP":     dict(case="#C9D1C5", bar="#BCC5B8", steel="#1E241E", steel2="#46524A",
                          lcd="#E2E8DE", amber="#174A28", amber2="#46524A"),
    "HP 49G":         dict(case="#A4AECA", bar="#919CBC", steel="#0E1220", steel2="#1F2840",
                          lcd="#B4BA9F", amber="#10140C", amber2="#2C3A24"),
    "Winamp Mario":   dict(case="#5C94FC", bar="#78A6FC", steel="#000000", steel2="#0C1E52",
                          lcd="#FCFCFC", amber="#3A0A00", amber2="#102A6A"),
    "The Cube":       dict(case="#2E3133", bar="#3B3F42", steel="#E9EDE6", steel2="#A9B3A2",
                          lcd="#1A1C1D", amber="#9BD84A", amber2="#C2D9A8"),
    "Pip-Boy 3000":   dict(case="#0B1A0E", bar="#102614", steel="#8CFF8C", steel2="#4FC75A",
                          lcd="#050F07", amber="#A6FF9E", amber2="#63D86A"),
    "Game Boy":       dict(case="#C9C7C1", bar="#B5B3AD", steel="#1E1E30", steel2="#3E3C62",
                          lcd="#9BBC0F", amber="#0F380F", amber2="#1F4A1F"),
    "TI-82":          dict(case="#B9BE9F", bar="#A9AE8E", steel="#14160E", steel2="#2E3224",
                          lcd="#C9CDB0", amber="#1A1C12", amber2="#3A3F2C"),
    "Divine Louise Brooks": dict(case="#7E160E", bar="#5E0F09", steel="#FFF1D6", steel2="#F6C88A",
                          lcd="#2A0906", amber="#FF9BD0", amber2="#F5C04A"),
    "Paula's Page":   dict(case="#000000", bar="#0E1A06", steel="#FFFFFF", steel2="#9EE05A",
                          lcd="#000000", amber="#66CC00", amber2="#C9A0FF"),
    "Shop Til U Drop!": dict(case="#0A0A0A", bar="#1A1A1A", steel="#FFFFFF", steel2="#FF66CC",
                          lcd="#000000", amber="#FF0099", amber2="#00CE00"),
    "mansnhomepage":  dict(case="#FFF6E0", bar="#FBE7F0", steel="#2B2340", steel2="#6A4FA0",
                          lcd="#FFFFFF", amber="#4A2AA8", amber2="#6A4FA0"),
    "Double U for W": dict(case="#142141", bar="#0E1830", steel="#E6E8EE", steel2="#B8BCC8",
                          lcd="#0B1530", amber="#FFFFFF", amber2="#C0C0C0"),
    "Beatnik Termites": dict(case="#FFDE42", bar="#F5D02E", steel="#2A1A12", steel2="#8E1E16",
                          lcd="#FFF3B8", amber="#9E1E16", amber2="#5A4A3A"),
    "The Green Room": dict(case="#003300", bar="#002200", steel="#FFFFFF", steel2="#99CC00",
                          lcd="#001A00", amber="#99CC33", amber2="#C0C0C0"),
    "Sarah's Room":   dict(case="#1414B8", bar="#0E0E8A", steel="#FFFFA8", steel2="#9EF0FF",
                          lcd="#08085A", amber="#FFFF00", amber2="#7FFFFF"),
    "Castle Crashers": dict(case="#FFF4D6", bar="#F7E3B0", steel="#1A1410", steel2="#4A3A28",
                          lcd="#FFFFFF", amber="#B0201C", amber2="#1F4FB0"),
    "Dragon Age: Inquisition": dict(case="#15191A", bar="#0E1213", steel="#EDE6D6", steel2="#B8A984",
                          lcd="#0A0D0E", amber="#D8B25A", amber2="#5CE6B0"),
    "Metroid":        dict(case="#050512", bar="#0D0D24", steel="#FCFCFC", steel2="#9CB0FF",
                          lcd="#000000", amber="#FCB850", amber2="#3CBCFC"),
    "Mega Man":       dict(case="#0B1E4A", bar="#08163A", steel="#FCFCFC", steel2="#A4E4FC",
                          lcd="#02081C", amber="#3CBCFC", amber2="#F8D878"),
    "Fable III":      dict(case="#1C140C", bar="#140E08", steel="#F2E6CC", steel2="#C9B48A",
                          lcd="#0F0A05", amber="#F5C84A", amber2="#D9A15A"),
    "Skyrim":         dict(case="#1B1D20", bar="#121416", steel="#EAEAE4", steel2="#A9A69C",
                          lcd="#0D0F11", amber="#C9DCE8", amber2="#B8B2A2"),
    "Doom":           dict(case="#1A0905", bar="#120503", steel="#F2E2C8", steel2="#C8A07A",
                          lcd="#0D0402", amber="#FF7A2A", amber2="#9BDC4A"),
    "Portal":         dict(case="#EEF1F3", bar="#DDE2E6", steel="#16191C", steel2="#4C5560",
                          lcd="#FFFFFF", amber="#0A55C0", amber2="#A04600"),
    "The Witcher 3":  dict(case="#16181A", bar="#0F1012", steel="#E6E2DA", steel2="#A8A49C",
                          lcd="#0B0C0D", amber="#D2D6DC", amber2="#E87060"),
    "Grand Theft Auto V": dict(case="#1A1030", bar="#120A24", steel="#FFF2E8", steel2="#F2A8C8",
                          lcd="#0C0618", amber="#FFB04A", amber2="#7FE0C8"),
    "The Legend of Zelda": dict(case="#FCD8A8", bar="#F0C890", steel="#2A1408", steel2="#6A3A10",
                          lcd="#FFF4E0", amber="#8A2800", amber2="#005800"),
    "Shadow of Mordor": dict(case="#121011", bar="#0B0A0A", steel="#E8E2DC", steel2="#A8A09A",
                          lcd="#080707", amber="#FF8A3A", amber2="#9FD0F0"),
    "Black Leather Lagoon": dict(case="#07090A", bar="#12161A", steel="#E6E2D2", steel2="#A7AFA0",
                          lcd="#0B0E10", amber="#8CC63F", amber2="#E4564A"),
    "Kelp Forest":    dict(case="#0A2730", bar="#071D25", steel="#EAF6F1", steel2="#93C3C0",
                          lcd="#051820", amber="#F4C25A", amber2="#8EE3CF"),
    "Fairy Lights":   dict(case="#1D1029", bar="#140A1E", steel="#F8EEE4", steel2="#CDB6DF",
                          lcd="#0E0716", amber="#F7C96A", amber2="#F4A3C8"),
    "Cloud City":     dict(case="#1C2452", bar="#141A3E", steel="#FFF6EA", steel2="#B9BEDA",
                          lcd="#0E1330", amber="#FFD166", amber2="#FF8A5B"),
    "Pumpkin Patch":  dict(case="#1E1226", bar="#150B1B", steel="#FFF1DE", steel2="#C9B3D6",
                          lcd="#0F0814", amber="#FF9A2E", amber2="#A7D86B"),
    "Friendly Ghosts": dict(case="#10202A", bar="#0A161D", steel="#F2FAFB", steel2="#A9C6CF",
                          lcd="#071117", amber="#B8F2E6", amber2="#F5B8D4"),
    "Maple Grove":    dict(case="#2B1610", bar="#1F0F0A", steel="#FFF3E2", steel2="#E3BFA0",
                          lcd="#170A06", amber="#FFC04A", amber2="#FF8A5C"),
    "Sweater Weather": dict(case="#F3E9DA", bar="#E5D6C0", steel="#3A2418", steel2="#6B4A36",
                          lcd="#FFF8EE", amber="#8A2A1A", amber2="#2F5A3A"),
    "Día de Muertos": dict(case="#1A0F24", bar="#110A18", steel="#FFF4E6", steel2="#F2B5D4",
                          lcd="#0C0712", amber="#FFB020", amber2="#6FE3D0"),
    "Diwali": dict(case="#1B0F2E", bar="#120A20", steel="#FFF3DC", steel2="#E7B6D9",
                          lcd="#0E0718", amber="#FFB13B", amber2="#FF7AB8"),
    "Thanksgiving": dict(case="#F6EBDC", bar="#EAD7BE", steel="#3A2414", steel2="#6E4A2E",
                          lcd="#FFF9F0", amber="#8E3A12", amber2="#3E5E26"),
    "Hanukkah": dict(case="#0D1E46", bar="#08153A", steel="#F5F8FF", steel2="#B9C8EC",
                          lcd="#061030", amber="#FFD36B", amber2="#9CC9FF"),
    "Christmas": dict(case="#0F2A1E", bar="#0A1F16", steel="#FFF6EC", steel2="#BFD9C9",
                          lcd="#071710", amber="#FFD15A", amber2="#FF9C8F"),
    "Kwanzaa": dict(case="#14100C", bar="#0D0A07", steel="#FFF6E8", steel2="#8FD9A0",
                          lcd="#090705", amber="#FFC44D", amber2="#FF7A6E"),
    "New Year’s": dict(case="#0E1030", bar="#090A22", steel="#F6F4FF", steel2="#C3C2E8",
                          lcd="#06071A", amber="#FFD86B", amber2="#8FE3FF"),
    "Valentine's Day": dict(case="#421028", bar="#2C0A1E", steel="#FFEAF1", steel2="#EDBACB",
                          lcd="#240818", amber="#FFB3C7", amber2="#F7C873"),
    "Lunar New Year": dict(case="#3A0E1A", bar="#2B0710", steel="#FFF3E0", steel2="#E8BCAA",
                          lcd="#18060E", amber="#FFD25E", amber2="#FFAE9C"),
}
CB_HIGH = ("High contrast", "High contrast light")
# High contrast light's other three steps of brightness (html[data-cb-dim] in love.css):
# what each changes of the seven above, held to the same 7:1, and to the stylesheet.
CB_DIM = {
    "white":  dict(case="#FFFFFF", lcd="#FFFFFF", bar="#CCCCCC"),
    "soft":   dict(case="#F5F2EB", lcd="#F5F2EB", bar="#C9C5BC"),
    "dimmer": dict(case="#D6D0C3", lcd="#D6D0C3", bar="#ADA89C", steel2="#222222", amber="#00123F", amber2="#1C1C1C"),
}
# What each part carries, as the amber set's pairs below say it.
CB_ROLES = [
    ("steel",  "case",  "every word on the case and every button's words"),
    ("steel",  "bar",   "the name on the bar and its buttons' words"),
    ("amber",  "lcd",   "every message, handle and link on the readout, BASE and a pressed button the other way round"),
    ("amber2", "lcd",   "the time on each message and the quiet lines on the readout"),
    ("amber",  "case",  "the links and the focus ring on the case"),
    ("amber",  "bar",   "the focus ring on the bar's buttons"),
    ("steel2", "case",  "every button's border, the case's rim and each part's heading"),
    ("amber2", "case",  "the quiet lines on the case"),
]
# The fractal window, furniture again: its own frame in every room it is switched
# on in. Read the note beside --fx-case in love.css §2. The picture inside it
# carries no words and is the room's own colours, limited so it cannot flash.
FX_CASE, FX_BAR, FX_TEXT, FX_DIM = "#121216", "#1F1F26", "#ECEAF2", "#ADA8BA"
FX_LIT, FX_ON = "#C6F36B", "#16180F"
# The bodymind break (bodymind-break.css), furniture again: a calm screen over any
# page, dusk on a dark device and mist on a light one. Read the note beside
# --bbr-dusk in love.css §2. Every word is on the flat ground or the forest's
# plate; the treeline at the foot of the screen is ornament, below, and the
# words are held against it too, because on a short screen they scroll over it.
# The low-stimulation modes (love.css §3): Warm Light, Cool Dark, Plant Green and
# Red Light, each laid over every room and the CB when a visitor asks. Read the
# note beside --lsm-warm-ground in love.css §2. In a mode every word is the ink,
# the quiet ink or the link on the ground or the plate, and every edge the line,
# held to the 3:1 a control's edge needs; the CB's seven are the same six.
LSM = {
    "warm":  dict(g="#F1E8D8", plate="#E6DAC5", ink="#3D3027", quiet="#5B4A3D", link="#7A3B16", line="#8A7764"),
    "cool":  dict(g="#1A2028", plate="#232A33", ink="#C3CCD6", quiet="#9BA7B4", link="#9EC2E6", line="#6E7B8B"),
    "green": dict(g="#DCE5D5", plate="#CEDAC6", ink="#1F311F", quiet="#3A5038", link="#2F5C27", line="#5F7659"),
    "red":   dict(g="#120000", plate="#1E0302", ink="#FF3B2E", quiet="#FF3B2E", link="#FF3B2E", line="#D2281C"),
}
# AND THE SAME FOUR AS THE RADIO'S THEMES (2026-10-24, by request), the radio
# exactly as it is in each mode, so measured here as a theme out of the mode's
# own six, as love.css §2 names them, rather than as a second copy.
for _low, _name in (("warm", "Warm Light"), ("cool", "Cool Dark"), ("green", "Plant Green"), ("red", "Red Light")):
    _m = LSM[_low]
    CB_SCHEMES[_name] = dict(case=_m["g"], bar=_m["plate"], steel=_m["ink"], steel2=_m["quiet"],
                             lcd=_m["plate"], amber=_m["ink"], amber2=_m["quiet"])
BBR = {
    "dusk": dict(g="#16211C", plate="#1F2D27", ink="#DCE6DD", quiet="#A9BCAE", leaf="#9BCFAE",
                 far="#1A2722", near="#1F2E28"),
    "mist": dict(g="#E3EBE5", plate="#D3DFD7", ink="#1B2922", quiet="#3D5146", leaf="#2B5D44",
                 far="#D6E1D9", near="#C9D7CD"),
}
# Bring Your Muchness (muchness.js, muchness.css), furniture again: the
# fanfare for turning up to MAX GLITTER, laid over whichever room it happens
# in. Read the note beside --much-night in love.css §2.
MUCH = {"night": "#1D0B33", "gold": "#FFD447", "gold-2": "#FFF3C4", "lilac": "#E9D5FF",
        "pink": "#FF6FCF", "sky": "#7FD4FF", "mint": "#7CF2C0", "violet": "#B48CFF",
        "white": "#FFFFFF", "aura": "#C08CFF"}
SKY_H, SKY_2 = "#BCDDEA", "#E4F0F1"   # --daysky, --daysky-2
FURROW, FURROW2 = "#16291C", "#34483A"
SPROUT, SPROUT2, BLOOM = "#2C6B45", "#1D4D30", "#B5760A"   # --sprout, --sprout-2
# The cabin drawing's own inks, which are a picture's and not the room's --
# hardcoded in the page the way the campground's stream and the yurt's crown
# are. They are NOT the UI green: that one has to carry pale type on a button,
# and these have to carry a dark outline and a darker detail line, and one
# colour cannot be asked to do both. The band and the timber were each lightened
# once after this file refused them.
MEADOW, MEADOW_LINE, TIMBER_H = "#3E8A5A", "#0E2A19", "#9A6A3C"
CEDAR, CELL = "#9A6A3C", "#12323C"
VELVET, VELVET2, VELVET3 = "#4A1220", "#5E1A2B", "#380C18"
# The campfire's furniture. THE BRIGHT CHAIRS CANNOT CARRY THEMSELVES: every one
# of them measured under 2.3 against the rug, which is a chair you cannot pick
# out of the carpet -- the canopy problem, arriving as upholstery. So every
# object in that scene is carried by its OUTLINE in FURROW, measured against the
# rug on one side and its own fill on the other, which is the pebbling cabinet's
# reading of WCAG 1.4.11 in a room with furniture in it. The television is the
# one exception: it is dark enough to separate from the rug by itself.
TURF = "#3F8E4C"
# READ OUT OF data/hermitage.json, WHICH IS WHERE THE PAGE GETS THEM: each bag
# carries its own hex inline, and these three had been written here from a
# palette the room does not use — lighter by a long way, and passing. Found by
# check-contrast-live.py, which measures the page instead of the intention.
BAG1, BAG2, BAG3 = "#E2701B", "#E064AB", "#1DA197"
BAKELITE, TELLY_OFF, TELLY_LIT, TELLY_DIM = "#2A2621", "#0C1110", "#F1EFE4", "#A9B4AB"
BAKELITE_2 = "#7E7466"   # the set's brand strip; see the note on it below
IVY, IVY_2, TIMBER = "#6D8A56", "#38491F", "#3A2A20"
PEB_PRESS = "#1F6B55"
# Club Chronic (love.css §20). A BLACK WALL WITH PAPER STUCK TO IT, which makes
# it the other room here whose type runs both ways -- light on the wall, dark on
# the flyers -- and the flyers are a hundred small grounds rather than one big
# lit one. STAGE_LIT is nobody's choice: --marker at .07 over --brick, the wash
# the one working bulb puts on the wall near the stage, and what the type up
# there actually sits on.
BRICK, BRICK_2, GRIME = "#131113", "#1E1B1E", "#2A262A"
PASTE, PASTE_2, NEWSPRINT = "#E9E4D6", "#CFC8B6", "#A8A296"
MARKER, SIREN, BOOTBLACK = "#D8FF3A", "#FF5A5A", "#0B0A0B"
# The staples. --newsprint measured 2.00 on flyer stock, which is a fixing you
# cannot see holding up a thing you can, so they are their own darker grey.
STAPLE = "#6E6A60"
STAGE_LIT = "#212216"
WICK, WICK2, GILT = "#F6E8D0", "#DCC49C", "#E9C270"
# And the cave's composite, which nobody chose: --wick at .05 over the velvet is
# the brightest the EVEN light makes that ground, and it is what the type down
# there actually sits on. Same rule as the Chappell's rose window and the
# burrow's lamp pool -- the flat colour is never the whole story.
VELVET_LIT = "#521C29"
EMBER, EMBER2, CANDLE = "#E0904A", "#F2B673", "#E9C874"
# What the yurt's canvas weave and its ember crown actually make, composited:
# #150F0E, then cream at .016 and .022 for the two hatches, then the ember
# glow at .10. Nobody wrote this colour; it is the one the type sits on.
GLOW = "#31231A"
# The Arcade's two composites, neither of which anybody chose either. CRT_LIT is
# --crt under the scanline stripe (white at .035), and it is the LIGHTER of the
# two grounds the playfield makes, so it is the one that decides. SPILL is the
# carpet under the cabinet's own glow (--coin at .10), which is where the
# headline and the eyebrow sit.
CRT_LIT = "#0F1F24"
SPILL   = "#2D1C25"
# The otter cabinet's screen is water, which has two grounds of its own -- the
# shoal above and the deep below -- and therefore two more scanline composites.
# SHOAL_LIT is the lighter of the four and is what decides every ink in the bay.
BAY, SHOAL = "#06202A", "#0A3240"
BAY_LIT, SHOAL_LIT = "#0F2831", "#133947"
PELT, WHISKERS = "#D29A6B", "#F0D6B4"
# The pebbling cabinet's screen is PALE, which is a different contrast problem.
# Everything on a shingle beach is a mid-tone including the shingle, so the
# objects there are carried by their OUTLINE and not by their fill: PEN_DARK
# draws every pebble, penguin and nest. That is the honest reading of WCAG
# 1.4.11, which asks about the contrast with ADJACENT colours rather than about
# a fill against a distant background -- so the outline is measured against the
# three grounds, and each fill against the outline that surrounds it. The
# scanline on this screen is dark rather than light, which makes the un-striped
# base the lightest ground and therefore the only one worth checking.
#
# HOLDING THE FILLS TO 4.5 AGAINST THE OUTLINE SQUEEZES THEM ALL LIGHT, which
# is why the six things you can carry are six different SHAPES and not six
# ellipses in six colours: a narrow band of light tones is a narrow band of
# things nobody can tell apart at sprite size. Shape carries it, and the name
# said out loud on every pick-up carries it again.
LOAM, BURROW, RECESS = "#241B12", "#2E2317", "#17120C"
PLASTER, PLASTER_2 = "#E8D8BC", "#D8C5A3"
UMBER, UMBER_2 = "#3A2A1C", "#5A4230"
OAT, OAT_2 = "#EFE4D2", "#C9B99F"
LAMP, DOOR_G, RUST, BEAM, BRASS = "#F0C36B", "#2F5A3C", "#8A3A1E", "#7A5330", "#E3BB6A"
# The three woods a case is made of, lightest first -- the lightest is the one
# that decides for anything brass screwed to it.
WOOD_1, WOOD_3 = "#8A5F38", "#5E3F23"
SCALE = "#F6EBD2"   # the tuning strip, and the lighter end of its own gradient
# The Latibulum's composite, and nobody chose it either: --lamp at .16 over the
# loam, which is the brightest the lamp pool gets. Every ink on the earth ground
# is held against THIS as well as against the flat colour.
LAMPLIT = "#453620"
# And the two the shelf tiles make -- white at .34 over each end of the plaster
# gradient. The DARKER of them is the one that decides, which is the opposite of
# the rule everywhere else on this street, because this is the only room whose
# type is dark on a light ground.
TILE, TILE_2 = "#F0E5D3", "#E5D9C2"
SKY, SEA, SHINGLE = "#D6DFE4", "#8FA9B8", "#B4AEA5"
PEN_DARK, PEN_LIGHT, BEAK = "#1E2833", "#F7FAFB", "#E07B1F"
PEB_GREY, PEB_WHITE, PEB_GLASS = "#A8B0B8", "#EDE9E2", "#6FBFA4"
PEB_SPECK, PEB_FEATHER, PEB_SHELL, NEST = "#B09A7E", "#8494A8", "#E8A874", "#A69C90"
KELP, KELP2 = "#6FB050", "#7ABF5A"
# THE JUNGLE ROOM (love.css §17). Wet green under a closed roof, and the room
# where the composite matters more than anywhere else on the street, because the
# light is the whole conceit: three shafts and a wide opening at the top of the
# page, all of them --sun over the ground. SHAFT is the brightest of them over
# the canopy (--sun at .12) and SHAFT_2 is the same light landing on an
# understorey panel; between them they are what nearly every word here is
# actually read against, and the flat colours below are the easy case.
CANOPY, UNDERSTORY, BUTTRESS, LITTER = "#06180F", "#0B2415", "#143A24", "#1C2A14"
SHAFT, SHAFT_2 = "#232E1A", "#27391F"
APERTURE = "#041209"        # what a screen is before it is a picture
DAYLIGHT, SAP = "#EDF6E2", "#BFD6AC"
PALM, HELICONIA, SUN, ORCHID = "#57A05C", "#FF8557", "#F5D06B", "#E98AD2"
# The lightest of the three greens the canopy band is drawn in. It is ambient
# decoration and WCAG does not reach it, and it is measured anyway at the
# graphics bar: a canopy nobody can make out is not a canopy, it is a dark strip
# across the top of the page pretending to be one. THE FIRST THREE GREENS FAILED
# THAT, at 2.18 -- the band read as a smudge and the leaves in it could not be
# told from each other, which is exactly what measuring a decoration is for.
CANOPY_LEAF = "#31754A"
# THE DEN (love.css §18), the subroom behind the Jungle Room, and the one pair
# of rooms on this street that share a name AND a colour. What keeps them apart
# is in these numbers: upstairs the green is the DARK GROUND and the type is
# cream on it; down here the green is the BRIGHT GROUND, it is the carpet, and
# the track list is set dark on it. Same hue, opposite job, and therefore two
# entirely different sets of pairs. LAMPLIT_DEN is nobody's choice: --tiki at
# .14 over the panelling, the brightest a low lamp gets in a room with no
# daylight in it at all.
PANEL, TEAK, STONE = "#241508", "#3C2412", "#A06A4E"

# The Pebble Board (love.css §21). The fixture first, then Norah's paper.
PBNIGHT, PBFRAME, PBFRAME_LIT = "#14120F", "#2E4640", "#486A61"
PBCORK, PBLAMP, PBCHALK = "#6B4F35", "#F6E3B8", "#C9C2B4"
PBPLATE, PBPLATE_INK = "#B99B55", "#1B1509"
PBPAPER, PBPAPER_DEEP, PBCARD = "#EDE3CC", "#E3D6B8", "#FBF8F1"
PBINK, PBSOFT = "#2B2621", "#574F46"
PBGOLD, PBGOLD_BG = "#866A2E", "#FFF3D0"
PBMEM, PBMEM_CARD, PBMEM_INK = "#322D27", "#3D3730", "#DED6C6"
PBMEM_HEAD, PBMEM_CREDIT = "#F3EDDF", "#C7BEB0"
PBMEM_GOLD, PBMEM_LINK = "#C9A227", "#D4AF37"
LAMPLIT_DEN = "#412B10"
SHAG, SHAG_2 = "#63B441", "#57A438"
COCONUT, RATTAN = "#F6ECD9", "#CBB392"
COCOA, COCOA_2 = "#1E1107", "#35210F"
# AND THE GROUND UNDER A TRACK CARD IS NOT THE CARPET. A cut is a pane of
# --coconut at .78 LAID ON the shag, so the type on it sits on what those two
# make and not on the green — which is the composite lesson this file keeps
# learning, room after room, arriving here in the place it is easiest to miss,
# because the carpet is the thing you actually see. The shag itself carries the session
# heading and its date, and those ARE measured against it below.
CUT, CUT_2 = "#D6E0B8", "#D3DCB6"
TIKI, JADE, RUM = "#F0B040", "#37C9A4", "#F2705A"
FISHY, COBBLE, SHELLY, URCHIN = "#CFE2F2", "#A9BAC6", "#E8D6B6", "#B79AE0"

# (fg, bg, large?, where)
# The Mopery (§22). A COLD GROUND WITH WARM POINTS ON IT: the candles light a
# foot of the room and the walls stay stone, which is the entire separation from
# the four warm enclosed rooms on this street. Nine spines, nine measured pairs
# -- a shelf with one unreadable title on it is a shelf whose reader cannot tell
# which book is broken.
MOP_NIGHT, MOP_STONE, MOP_SHELF, MOP_DEEP = "#10141A", "#1A2027", "#232B34", "#080B0E"
MOP_BONE, MOP_DIM, MOP_GILT, MOP_FLAME = "#EAE4D6", "#A7AFB9", "#D3AB58", "#F3B95F"
MOP_OXBLOOD, MOP_SUGAR, MOP_INKSPINE = "#6B2028", "#D8BCC6", "#232A42"
MOP_GRAPHITE, MOP_TAR, MOP_WINE = "#474D55", "#15181C", "#5C2033"
MOP_VELLUM, MOP_DUST, MOP_MOSS = "#D8CBA6", "#8C8271", "#44523D"

# The Oracle Deck (§23). Ash and vermilion, no blue anywhere, because the
# library it hangs off is blue-black all over.
ORC_SLATE, ORC_DEEP, ORC_CUT = "#23201E", "#131110", "#F2EDE4"
ORC_DIM, ORC_RED, ORC_BRASS = "#B0A69B", "#E8724A", "#B99154"

# The Doomscroll (§24). Foxed newsprint on a dark desk -- the only pale ground
# on this side of the street, and the thing that keeps it off the zine table is
# that this paper is warm and grey where a photocopy is stark white.
DSC_DESK, DSC_PAPER, DSC_PAPER2 = "#211D18", "#DCD7CC", "#CFC8BA"
DSC_INK, DSC_INK2, DSC_RED, DSC_BONE = "#1A1714", "#4A423A", "#8C1D18", "#EAE4D6"

# Swaying Sweetgrass (§25), pitch 02 in the campgrounds. A meadow lit from
# BEHIND — the sun low and a hundred feet off, the light coming through the
# blades rather than falling on them, which is why the greens go yellow and the
# ground stays dark. SUNWASH is the composite nobody chose: --seed at .10 over
# --soil, the wash the last of the light lays over the top of the page, and what
# the type up there is really on.
# PREFIXED, because GLOW was already the Faery Yurt's ember composite two
# hundred lines up and an unprefixed one here silently repainted six of Helen's
# pairs — six FAILs in a room nobody had touched. That is the --leaf collision
# in love.css arriving in this file's own Python, which is where it was caught
# the first time and fixed only there. The rule is the same in both: rename the
# newcomer, and when a name collides, look for the same collision everywhere
# else that holds names.
SWG_SOIL, SWG_SHADE, SWG_STRAW = "#141A0C", "#1D2612", "#EFE6C6"
SWG_AWN, SWG_GLOW, SWG_SEED = "#C4C08E", "#D7E06A", "#E3C85C"
SWG_BAND, SWG_SEDGE, SWG_STEM = "#D9C6E8", "#8FA05A", "#4E6B2E"
SWG_WASH = "#26280F"

# The Adventurer's Guild (§26). Manila and printer's ink -- the SECOND pale
# ground on a dark street, and the one that could have fallen through to the
# base stylesheet's `a` the way the Doomscroll's links did. The room declares
# its own link colour at the room, which is what gives this file a pair to hold
# in the first place: an inherited colour was never DECIDED, so nothing here
# would have had anything to measure and the run would have passed while a
# paragraph of links sat at about 2.4 on paper.
# GU_ prefixed on purpose. PAPER is already the zine's, INK is already the
# street's, and STAMP is already a :root name for the Doomscroll's typewriter
# grey -- the --leaf collision, pre-empted this time rather than discovered.
GU_PAPER, GU_PAPER2, GU_INK = "#E8E1CF", "#D8CFB6", "#1E241F"
GU_INK2, GU_RULE, GU_STAMP, GU_FILE = "#4C5349", "#A2977E", "#9E2B1B", "#1C3B6E"

# The Feed (§27). A dark concourse with lit machines standing in it. FD_POOL is
# the composite nobody declared: --fd-lamp at 4% over the hall, the wash the
# boards throw on the floor, and what the room's prose actually sits on -- the
# Chappell's rose window and the burrow's lamp pool, in a station.
# FD_ PREFIXED, and not optionally: LAMP is already the Faery Yurt's candle
# colour two hundred lines up, HALL and FLAP and SPLIT are the kind of plain
# word this file fills up with, and an unprefixed LAMP here would have silently
# repainted the yurt's pairs -- which is exactly what an unprefixed GLOW did to
# six of Helen's when Swaying Sweetgrass was added. Pre-empted this time.
FD_HALL, FD_ENAMEL, FD_FLAP, FD_POOL = "#1D2124", "#0B0E10", "#141A1D", "#25292C"
FD_GIRDER, FD_SPLIT, FD_FOLD = "#6B7479", "#04070A", "#313A3F"
FD_FLAP_LO = "#0F1417"
FD_LAMP, FD_DIM, FD_AMBER, FD_SIGNAL = "#EFEAE0", "#9AA4A9", "#F0B542", "#63CBA2"

# The Garden (§28). MIDDAY, AND THE LIGHT HAS COME THROUGH A LEAF, which is what
# separates it from the two other rooms on this street that can be read by
# daylight: the Hermitage's sun lands on a warm plaster WALL, the Guild has no
# light source in it at all, and this pale is green.
# THERE IS NO COMPOSITE IN THIS ROOM, and that is the one thing about it worth
# saying here. Everywhere else on the street the ground a word sits on is a
# thing nobody declared -- the Chappell's rose window, the burrow's lamp pool,
# the arcade's scanline, the meadow's sun wash -- and this file has to
# reconstruct it. GD_DAPPLE is an opaque declared colour painted as the leaf
# shadow, so the second ground is measured as itself.
# GD_ PREFIXED, because DAY, BOARD, LEAF, SHADE and BLOOM are all either taken
# already or the kind of plain word this file fills up with: LEAF is The
# Chappell's gold, and an unprefixed one here would silently repaint it. That is
# the --leaf collision, pre-empted for the third time rather than discovered.
GD_DAY, GD_DAPPLE, GD_BOARD = "#F2F7E9", "#EBF2DF", "#FCFDF6"
GD_EDGE = "#9DB183"
GD_LOAM, GD_LOAM2 = "#2B2013", "#5A462C"
GD_LEAF, GD_LEAF2, GD_BLOOM = "#2F6B1E", "#55893A", "#A8390B"


# The Zibaldone (§29). A BOOK LYING ON A DESK, LIT FROM ONE SIDE, which is the
# whole of its separation from the other paper rooms on this street -- all of
# them printed, none of them lit from anywhere you could point at. Two papers,
# because a leaf is a slip laid on a page and half the type in the room sits on
# the slip rather than on the page: every ink is measured against BOTH, and the
# slip is the darker of the two, so it is the harder test.
# THE RAKING LIGHT IS A GRADIENT AND IS NOT MEASURED HERE, on purpose. Every
# sheet carries a flat background-color underneath it and the gradient only
# lightens the left-hand end, so ZB_LAID is the DARK end of the real range --
# the honest ground rather than the flattering one. That also keeps the room
# readable to check-contrast-live.py, which declines to guess at a gradient
# with no colour under it rather than falling through to the body.
# ZB_PENCIL STARTED AT #6B6253 AND MEASURED 4.43 ON A LEAF, under the bar, and
# it carries every citation, every margin note and every provenance line in the
# room. It was darkened before the room shipped. That is this file doing the
# job it exists for: a colour it has never seen is a colour nothing is checking.
ZB_DESK, ZB_DESK2 = "#2A211A", "#3A2E24"
ZB_LAID, ZB_LAID2, ZB_GUTTER = "#F2E8D5", "#E9DCC3", "#C9B693"
ZB_OAK, ZB_IRON, ZB_ANILINE = "#3A2A18", "#2B3348", "#5B2E6E"
ZB_RUBRIC, ZB_PENCIL, ZB_TAPE = "#8C2B18", "#635A4B", "#DFCDA8"


# The Rabbit Hole (§30). A SHAFT, AND THE GROUND DARKENS DOWN THE DOCUMENT --
# which is a shape of ground this file has not had before and needed a decision
# about. The body carries a flat background-color with the gradient painted over
# it in background-image, the Zibaldone's arrangement, but the flat colour here
# is the LIGHTEST end rather than the darkest. That is not an inconsistency: in
# both rooms the flat colour is the WORSE case for the type standing on it, and
# this room sets pale type on a dark wall where that room sets dark type on pale
# paper. RH_SLATE is therefore the honest ground rather than the flattering one,
# and it is what check-contrast-live.py will read.
# AND EVERY BLOCK THAT CARRIES TEXT SITS ON A FLAT PANEL OF ITS OWN, because the
# gradient runs the height of the DOCUMENT rather than the height of a sheet --
# so the colour under a word depends on how far somebody has scrolled, and no
# single flat value could honestly stand in for it. The only type left on the
# gradient is in the header, where the flat colour and the gradient's first stop
# are the same value. Both panels are measured anyway.
# THE PAPER MATS ARE THE ROOM'S SECOND GROUND AND GET THEIR OWN LINK COLOUR.
# RH_BRASS is 6.74 and up on all three dark grounds and 1.83 on the mats, so a
# room-level link colour alone would have shipped an illegible provenance line
# under every engraving -- the hole The Doomscroll left and the Playhouse had
# been carrying since it opened, caught here before the room shipped rather than
# by somebody looking at the page. RH_BRASS_DARK is the decision.
# RH_GRAPHITE AND RH_ROOT CARRY NO TEXT and are in ORNAMENT with what they came
# out at. They are the ribs of the shaft and the roots at its rim.
RH_SLATE, RH_SLATE2, RH_DEEP = "#262C35", "#171C23", "#0B0E13"
RH_CHALK, RH_DIM, RH_DAYLIGHT = "#DEDCD4", "#A2ABB6", "#BFC6CC"
RH_BRASS, RH_BRASS_DARK = "#D9AE3A", "#6B4A0E"
RH_PAPER, RH_INK = "#F3F0E7", "#15181C"


# The Healing Checkpoint (§31), room 429. A SAVE ROOM LIT FROM THE FLOOR, which
# gives this file a shape it has met once before and inverted: the light is a
# FIXED layer rather than a scrolling one, so what is under a word depends on
# where that word is in the VIEWPORT rather than on how far down the document it
# was written. No single flat value can honestly stand in for that, which is why
# every block in that room that carries text sits on a flat panel of its own and
# only the header is left standing on the room itself.
# HC_CHAMBER IS THE FLAT BODY GROUND AND IT IS THE LIGHTEST OF THE THREE DARKS,
# The Rabbit Hole's arrangement and its reason: pale type on a dark wall takes
# the lightest ground as its honest flat colour, because that is the worse case
# for the type standing on it.
# HC_LIT IS NOBODY'S CHOICE. It is HC_GLIM at .10 over HC_CHAMBER -- the peak
# stop of the pool in the floor, computed rather than picked -- and it is what
# the header's type sits on once anything has been scrolled. The Chappell's rose
# window, the burrow's lamp pool, the arcade's scanline and the meadow's sun
# wash are all measured this way, because a flat background is never what the
# text is on.
# HC_CLAY IS THE ONLY WARM VALUE IN THE ROOM AND IT IS NEVER A GROUND. Five warm
# enclosed rooms on this street are warm underfoot; the moment a surface in room
# 429 goes warm it is the Faery Yurt with a spring in it. It is held against all
# five grounds anyway, because the plaque, the tagline, the quotations and the
# copy readout put it on four of them.
HC_CHAMBER, HC_ALCOVE, HC_VAULT = "#131E20", "#0E1719", "#0A1112"
HC_LIT, HC_SPRING = "#1D3131", "#0C3B40"
HC_STEAM, HC_DIM = "#EAF2F0", "#A6BAB8"
HC_GLIM, HC_CLAY = "#79DCCE", "#DDB49B"

# The Foundry (§32). A GREY IRON WORKSHOP, and the first MID-GREY ground this
# file has had to hold. Every other room here is a dark ground or a sheet of
# paper; this one sits between them, which means its inks have less room than a
# night room's and more than a paper room's, and every one of them was moved at
# least once to fit.
# FO_LIT IS NOBODY'S CHOICE AND IT IS THE PAIR THAT DECIDED THE ROOM. It is the
# north light's own wash at its top stop -- FO_ROOF at .46, then the sawtooth
# stripe at .16 over that -- composited onto the floor. Held against it, the
# room's link brass came out at 3.14 and its fine print at 3.34, so the LIGHT
# moved rather than the palette: it is 340px tall and absolute instead of fixed
# and full height, which stops it arriving under an arbitrary paragraph
# depending on how far somebody has scrolled. The only words standing in it now
# are the topline's, and they are bone at 5.19 for that reason.
# FO_LEAD IS ORNAMENT AND CARRIES NO TEXT: 3.66 on the floor. It rules, borders
# and edges and never says anything.
# THE FOUR PROOF PAIRS ARE THE ONES THE VISITOR CHOOSES BETWEEN, which makes
# this the one room on the street where somebody other than us picks the colour
# of the text. They live in data/foundry.json with their measured ratios printed
# on their own controls, make-foundry.py refuses one under 4.5, and they are
# held here as well because a number in a data file is a claim and this is where
# claims get checked.
FO_FLOOR, FO_BENCH, FO_LIT = "#3F4548", "#2E3335", "#596267"
FO_BONE, FO_OIL, FO_BRASS = "#EDEAE3", "#B9BFBD", "#DCB262"
FO_PAPER, FO_INK = "#E8EAE9", "#16181A"
FO_RED, FO_BLUE = "#8A1A12", "#10395C"

# Danny the Street (§33). ONE HUE, WHICH IS THE ROOM'S WHOLE ARGUMENT AND ALSO
# what makes this the shortest block in the file: low-pressure sodium is
# effectively one wavelength, so nothing under a street lamp has a colour of its
# own and there is no second family of inks to hold. Two grounds -- the bare tar
# and DN_LIT, what the lamp's own pool makes of it at its strongest, which is
# the lighter of the two and therefore the one that decides.
# DN_KERB IS ORNAMENT AND CARRIES NO TEXT: 3.08 and 2.62. It is in ORNAMENT with
# those numbers beside it.
DN_TAR, DN_LIT = "#1A1917", "#2D261B"

# The Outskirts (§34). TWO GROUNDS: the road itself, and the face of a sign
# standing in the beam. The board is DARKER than the night around it, because
# a painted board lit from one low angle is a dull surface rather than a lamp --
# so it is the harder ground and every ink is measured against both.
# OSK_WEED IS ORNAMENT AND CARRIES NO TEXT: 4.04 and 3.51. It shipped on the
# topline note and on the line under each turning for exactly as long as it took
# to measure it, which is the argument for measuring before believing a palette.
# It is in ORNAMENT with those numbers beside it.
OSK_NIGHT, OSK_BOARD = "#08090B", "#1A1B17"
OSK_BEAM, OSK_DIM, OSK_RUST = "#EDE7D6", "#A9A491", "#D96A3C"

# Arlesglad Caverns (§62). THREE GROUNDS, all stone: the cave with nothing on
# it, the rock face in the band the handrail lights, and the steel of the lift's
# panel. The panel is the LIGHTEST of the three, so it is the harder ground for
# the pale inks and every one is held against all three. THE ONLY WARM VALUE IS
# THE RAIL, and it carries the name, every room's name and every link.
# CAV_SEAM IS ORNAMENT AND CARRIES NO TEXT: 2.10 on the rock, 1.84 on the wall
# and 1.60 on the steel. It draws strata, stanchions and the rules between the
# plates, and it is in ORNAMENT with those numbers beside it.
CAV_ROCK, CAV_WALL, CAV_STEEL = "#0D0D0C", "#1D1C1A", "#26282A"
CAV_RAIL, CAV_LIME, CAV_DIM = "#FFE2AE", "#D9D3C9", "#A69F94"

# Stay Frosty (§63). TWO GROUNDS, the wet rock and a shelf of flowstone, and the
# only warm value is CAV_RAIL: the room's glints and links are the rail's light
# reflected, so they are the area's colour on purpose. FRO_BEAD IS ORNAMENT AND
# CARRIES NO TEXT: 3.44 on the rock and 3.05 on a ledge, a bead of damp holding
# no light. It is in ORNAMENT with those numbers beside it.
FRO_ROCK, FRO_LEDGE = "#0E1316", "#172024"
FRO_FROST, FRO_MIST = "#E3EBEE", "#A3B2B8"

# Stay Breezy (§64). THREE GROUNDS, all pale: the hall's painted wall, a fan's
# enamel card, and the same card with its fan running. The running card is the
# darkest of the three, so it decides. BZ_AIR, BZ_LAMP AND BZ_CAGE ARE ORNAMENT
# AND CARRY NO TEXT: the air lines at 1.36 on the wall, the lamps at 1.17, the
# cage wire at 3.52. In ORNAMENT with those numbers beside them.
BZ_WALL, BZ_CARD, BZ_ON = "#F1ECDF", "#FBF8F1", "#DCE9E6"
BZ_INK, BZ_INK2, BZ_BLADE, BZ_RIBBON = "#1E2B33", "#4A5860", "#1F5F63", "#A8321F"

# Mycelium Munchies (§65). THREE GROUNDS: the kitchen in the dark, a steel card,
# and the pass with the heat lamps' red on it, which is the lightest and so
# decides. The mushrooms' own colours paint caps beside names, held as
# graphics. MYC_SHELF IS ORNAMENT: 1.73 on the dark, the shelves in it.
MYC_DARK, MYC_STEEL, MYC_PASS = "#141618", "#262A2D", "#3A2724"
MYC_LAMP, MYC_CREAM, MYC_GREY = "#FF6E57", "#F2EBDF", "#AEB0AE"
MYC_PINK, MYC_GOLD, MYC_BLUE, MYC_TAN = "#EFA3B6", "#EBC455", "#9DB3C6", "#C9A57E"

# Big Steep Fermentables (§66). TWO GROUNDS: the bare rock and a niche cut in
# it, the lighter, which decides. The drinks' colours only ever fill a vessel;
# amber and haze are held as graphics, and garnet, stout, hibiscus and the rack
# are ORNAMENT with their numbers beside them.
BS_ROCK, BS_NICHE = "#1C1D1F", "#2B2C2F"
BS_CREAM, BS_DIM, BS_STRAW = "#F1EADB", "#ABA79E", "#E9D27F"
BS_AMBER, BS_HAZE = "#E3A03A", "#E4DDB0"

# Glow Go Gee Gaws (§67). TWO GROUNDS, the dark shop and a shelf, the lighter.
# THE NINE GLOWS are every colour glow comes in, Ryan's call; each is held at
# the body threshold on both grounds as a graphic, because a lit toy is the
# answer to a press and has to be seen. GG_UNLIT and GG_SHELF_LINE ARE ORNAMENT.
GG_DARK, GG_SHELF = "#0B0B10", "#17171F"
GG_TEXT, GG_DIM, GG_LINK = "#ECE9F2", "#A8A4B6", "#9CF08C"
GG_GLOWS = {"green": "#6DFF7A", "aqua": "#4FF5D6", "blue": "#5AA9FF", "white": "#EEF4FF",
            "violet": "#B98BFF", "yellow": "#F7EE5A", "pink": "#FF7FC8", "orange": "#FF9E3D", "red": "#FF5A52"}

# Rebellion Rave Room (§68). TWO GROUNDS, the dark under the hangar roof and a
# scaffold deck, and every word stands on one of them flat. The beams, the
# strobe and the scaffolding are drawn in the hangar picture and carry no word;
# the strobe is white and is ornament, because nothing is ever written on a
# flash. The hazard yellow carries the warning, the h1 and every link; the
# laser green every control on the rig.
RR_HANGAR, RR_DECK = "#07080C", "#151821"
RR_TEXT, RR_DIM, RR_HAZARD = "#EFF1F7", "#A7ADBD", "#FFD23F"
RR_LASER, RR_MAGENTA, RR_CYAN = "#4DFF88", "#FF5AD9", "#3FE0FF"

# The Cooldown Room (§69). THREE GROUNDS: the room, the upholstery every panel
# is, and the machine's lit glass, which is the one pale card here and carries
# dark ink. The dark round the readout and tray is the fourth and carries the
# machine's own words.
COOL_ROOM, COOL_COUCH, COOL_GLASS = "#15232A", "#203238", "#EEF6F8"
COOL_TEXT, COOL_DIM, COOL_MINT, COOL_CORAL = "#EAF2F0", "#A9BFBC", "#8EE6CC", "#FFA38F"
COOL_INK, COOL_INK2, COOL_CABINET, COOL_SHADE = "#16252B", "#45585E", "#2C3F46", "#0E181C"
MUD_GROUND, MUD_BANK, MUD_DEEP = "#262B27", "#343B35", "#181C19"
MUD_TEXT, MUD_SKY, MUD_DIM = "#CDD5CF", "#EEF2EE", "#A6B0A8"
MUD_GLASS, MUD_WELLY = "#8FD6C4", "#F4C542"

# The Events Room (§71). THREE GROUNDS: the wall in the dark, where most words
# are; the lamp's column on the chart table, which is the one pale ground and
# carries the light list in dark ink with a chart's magenta for its links; and
# the whitewash where some of the light reaches it, which is the call's panel.
WR_STONE, WR_LIME, WR_LIT = "#1B232C", "#28323C", "#F5E9C4"
WR_INK, WR_FLARE, WR_TEXT = "#1C2530", "#8E1F5E", "#DCE3E8"
WR_DIM, WR_BRASS = "#A3AFB9", "#D9B266"

# The Operations Room (§72). THREE GROUNDS: the concrete, where most words
# are; the log sheet on its clipboard, the one pale ground, dark ink with the
# fire main's red for its links; and the painted band at the foot of the wall,
# which is the call's panel.
OP_CONCRETE, OP_WALL, OP_SHEET = "#1E2124", "#2B3034", "#ECE6D4"
OP_INK, OP_RED, OP_TEXT = "#1F2225", "#A3322A", "#E6E2D8"
OP_DIM, OP_YELLOW, OP_BRASS = "#ABA89F", "#E3B53A", "#C29A4E"

# The Editorial Room (§73). THREE GROUNDS: the dark studio, where most words
# are; the light table, lit from beneath, the one pale ground, dark ink with
# the proof's magenta for its links; and the desk round it, the call's panel.
ED_STUDIO, ED_DESK, ED_GLOW = "#15171C", "#23262D", "#F3F7F8"
ED_INK, ED_MAG, ED_TEXT = "#15171C", "#B0125A", "#E3E6EA"
ED_DIM, ED_CYAN = "#A1A7B0", "#5CC9E6"

# The Watering Hole (§74). A PALE ROOM, AND FOUR GROUNDS: the bleached sand,
# where most words are; the boards on the rack, paler still; the call's panel,
# sand in a wind-shadow; and the dark of every screen and play plate, which
# carries the pale board's colour.
WH_SAND, WH_BOARD, WH_PANEL = "#F1E6CB", "#FBF7EE", "#E4D3AC"
WH_INK, WH_DIM, WH_WATER, WH_RUST, WH_DUNE = "#2A2016", "#5E4E39", "#17565F", "#8C3517", "#D8BD86"

# The Campfire (§75). TWO GROUNDS: the night past the ring, where most words
# are, and the shadow side of a log, which is every card and the call's panel.
CF_NIGHT, CF_LOG, CF_TEXT, CF_DIM = "#121110", "#231D19", "#F2E6D8", "#B5A797"
CF_FIRE, CF_EMBER, CF_FLAME, CF_LIT = "#F4A45C", "#E26A36", "#FFD88E", "#4A3222"

# The Cave (§76). TWO GROUNDS: the ice where it is thick, where most words are,
# and a ledge in it, which is every card and the call's panel. The glow where
# the ice thins is behind the drawing only, and no word stands on it.
CV_DEEP, CV_SHELF, CV_TEXT, CV_DIM = "#0C3B4E", "#082F40", "#EAF7FA", "#A6D0DD"
CV_LINK, CV_CRACK, CV_SEAM = "#8FE3F2", "#D2F1F9", "#134E66"
TH_SHADE, TH_WALL, TH_TEXT, TH_DIM = "#312E2B", "#3E3A36", "#F3EEE4", "#D6CEC1"
TH_LINK, TH_SUN = "#F3C98B", "#F7E8C2"
FB_WATER, FB_SHALLOW, FB_INK, FB_INK2, FB_LINK = "#D6EEEA", "#BFE3DD", "#0D3432", "#2A5754", "#9B330C"
DR_DARK, DR_PANEL, DR_TEXT, DR_DIM, DR_LINK, DR_PANE = "#1C212B", "#262D3A", "#E8EDF2", "#AFBBC8", "#A6CFF0", "#DCE6EE"
BD_ROOM, BD_TABLE, BD_TEXT, BD_DIM, BD_LINK, BD_POOL = "#17161B", "#2A2530", "#F2EEE8", "#C3BCB2", "#E9A77F", "#F6E3B4"
MD_DARK, MD_PANEL, MD_TEXT, MD_DIM, MD_LINK = "#16141C", "#221F2B", "#F1EEF6", "#BDB6CC", "#9FE3C6"
ES_DARK, ES_PANEL, ES_TEXT, ES_DIM, ES_LINK = "#111513", "#1B211E", "#EDF3EE", "#AEBCB3", "#8FE3AA"

# Black Leather Lagoon (§35). TWO GROUNDS: the water, and a lobby card out in
# it. THERE IS NO THIRD GROUND FOR THE SCREEN, and that is worth saying: the
# screen is the light source in this room, not a surface anything is set on --
# nothing is ever written on it, because what is on it is somebody else's video.
LAG_WATER, LAG_CARD = "#07090A", "#12161A"
LAG_SCREEN, LAG_DIM = "#E6E2D2", "#A7AFA0"
LAG_ACID, LAG_POSTER = "#8CC63F", "#E4564A"

# Sithen (§36). TWO GROUNDS, and NO GREEN IN EITHER, which is the section's own
# rule and the thing that holds this off the campgrounds: grass under a full
# moon has a brightness rather than a colour, so every value sits on one
# grey-violet line. The bank is the earth of the ring and of every panel.
# STH_THORN IS ORNAMENT AND CARRIES NO TEXT: 3.69 on the field and 3.30 on the
# bank. It draws thorns, branches and rules, and the room's marker is drawn in
# the MOON instead precisely because a marker is held to the body threshold.
STH_NIGHT, STH_BANK = "#0C0B12", "#1A1822"
STH_BONE, STH_DIM, STH_MOON = "#EDEAF2", "#A7A2B8", "#BDB0DE"

# Covenstead (§37). TWO GROUNDS AND THREE GLAZES, and every glaze carries text,
# which is why this room has no ORNAMENT entry at all -- still the only one.
# The room moved off The Outskirts onto the street and changed worlds doing it:
# it was a dark kitchen lit by several mismatched lamps and it is now a daylit
# one with several mismatched cups. The two grounds are the patch of afternoon
# sun where the window light lands and the limewash around it, 1.12 apart --
# which is what an ordinary room looks like, and why both are safe grounds for
# text rather than one being an effect laid over the other.
COV_WASH, COV_SUN = "#F3E9E1", "#FCF7EF"
COV_INK, COV_INK_2 = "#2A211C", "#5E5048"
COV_DELFT, COV_SAGE, COV_ROSE = "#2F5E86", "#41643A", "#A1384A"

# Looming Rocks Amphitheatre (§38). TWO GROUNDS: unlit stone, and a rock face
# with a flood on it. The floods point UP, which nothing else on this street
# does, so a panel is lighter at its FOOT and the flat colour under the gradient
# is the lighter end -- the worse case for the pale type standing on it.
# THE LICHEN IS A CYAN-GREEN AND THE LAGOON'S ACID IS A YELLOW-GREEN, one
# turning along the same road: 200 blue against 63. That is the pair to watch on
# this street, because two music rooms on one road sharing a green would be the
# harmonising instinct arriving through a palette.
LR_ROCK, LR_FACE = "#15120F", "#241E18"
LR_BONE, LR_DIM = "#EDE7DC", "#ABA196"
LR_UV, LR_LICHEN = "#A579F0", "#4FD8C8"
DN_PAINT, DN_CHALK, DN_SODIUM = "#F1EADA", "#C0B8A6", "#F0A73F"

# The address that is not on the street (§39), which is 404.html. ONE GROUND,
# because fog lights everything from every side and there is no pool of light
# to measure a second one in: every word stands on FG_FOG, and the rooftops are
# kept out from under the words rather than measured as a ground they never
# carry. The plate is the one near thing and carries its own. FG_FAR, FG_MID,
# FG_HALO AND FG_POST ARE ORNAMENT and are in ORNAMENT with their numbers.
FG_FOG, FG_INK, FG_DIM, FG_LINK = "#D3D9DA", "#1C2428", "#3D4A50", "#16465C"
FG_PLATE, FG_ENAMEL = "#1D3557", "#F3F4EF"

# Dead Tired Society (§40). ONE GROUND, AND THAT IS THE ROOM'S ONE RULE ABOUT
# COLOUR: every word stands on the plum, in the shade, and nothing is ever set in
# the corridor's light. DTS_HALL is that light and is in ORNAMENT despite
# measuring 14.8, because the reason it carries no text is not that it would
# fail -- it is that masking is performing under a light and this is the room
# where nothing has to. DTS_DEEP and DTS_EDGE only draw, and are in ORNAMENT
# with their numbers. There are no panels, so there is no second ground to hold.
DTS_ROOM, DTS_PALE, DTS_TEXT = "#22151F", "#EFE7EE", "#DCD1DA"
DTS_DIM, DTS_EXIT = "#B7A8B5", "#A6D6B3"

# Laughingstock (§41). THE HOUSE, AND THE LIGHT. Everything of ours is on the
# house, the dark the audience sits in. The only other ground that carries a
# word is LS_SPOT, the follow spot's pool, and THE ONLY WORDS EVER SET IN IT ARE
# THE COMICS' OWN LINES and their names -- Dead Tired Society's rule turned
# inside out one door along. LS_DEEP is the press-to-play plate's ground and the
# stage front, and carries the plate's label. The brick, the joints and the
# hairline only draw, and are in ORNAMENT with their numbers.
LS_HOUSE, LS_DEEP, LS_SPOT = "#140F10", "#0B0808", "#FBF0DC"
LS_CREAM, LS_TEXT, LS_DIM, LS_NEON = "#F4E8D8", "#D8C9BB", "#B09F92", "#86DCFF"
LS_INK, LS_INK_2 = "#1F1513", "#5B3B2F"

# The Lightbulb Picture House (§42). THREE GROUNDS, AND NONE OF THEM BLUE. The
# lit velvet carries every word of ours; LPH_DEEP is the rack's cards; LPH_SCREEN
# is the one pale thing, and every press-to-play plate is a small screen in it,
# dark ink on the light. The brass, the bulbs and the curtain's folds only draw,
# and are in ORNAMENT with their numbers. make-picture-house.py refuses a blue.
LPH_VELVET, LPH_DEEP, LPH_SCREEN = "#7A1C2B", "#551220", "#FFF6E8"
LPH_CREAM, LPH_TEXT, LPH_DIM, LPH_GOLD = "#FFF4E2", "#F7E3D0", "#EDC9B0", "#F6C95A"
LPH_INK, LPH_INK_2 = "#2A0A10", "#6B2230"

# Dance, Punks (§43). A SILENT DISCO LIT BY THE HEADSETS, and the channel inks
# are measured three ways: on the tarmac (the glass while the headset is off),
# on DP_DEEP (the headset and each channel's card), and as the ground under the
# tarmac-coloured words on the buttons. make-dance-punks.py also holds the three
# apart from EACH OTHER by brightness; this file holds each against its grounds.
DP_TARMAC, DP_DEEP = "#0B0A0D", "#17151C"
DP_PALE, DP_TEXT, DP_DIM = "#F7F4FA", "#E6E2EC", "#ADA7B6"
DP_BLUE, DP_ORANGE, DP_WHITE = "#4F7FF5", "#FF9A3C", "#F4EFE6"

# The Small Hours (§44). TWO GROUNDS ON OPPOSITE SIDES OF A PANE OF GLASS. The
# lot is where you stand and carries our own voice about the diner; the glass is
# the lit interior, and everything the diner itself says is written on it.
SH_LOT, SH_GLASS = "#0F1116", "#F2F4F7"
SH_PALE, SH_TEXT, SH_DIM, SH_NEON = "#EEF0F3", "#D5D9E0", "#A7ADB8", "#FF6B6F"
SH_INK, SH_INK_2, SH_TEAL = "#1A1D26", "#4A4F5E", "#0F6E68"
SH_PAPER = "#FFFFFF"  # the placemat on every table, printed in --sh-teal

# The Repeater (§45). EVERYTHING IS A SILHOUETTE, and every word stands on the
# cloud overhead, on the panel the open line sits on, or on a card in the log.
RP_CLOUD, RP_DEEP, RP_CARD = "#1A1517", "#241D20", "#EFE8D8"
RP_PALE, RP_TEXT, RP_DIM, RP_AMBER = "#F1ECE8", "#D9D1CD", "#AEA39F", "#F2B880"
RP_INK, RP_INK_2, RP_CALL = "#1B1A22", "#4E4A58", "#9C1F18"

# Nothing For Sale (§46). THE GRAVEL AND THE TABLES carry every word; the three
# headlight colours each light a table's edge and its sign, and one of them is
# every link.
NFS_GRAVEL, NFS_TABLE = "#12110E", "#221F1A"
NFS_PALE, NFS_TEXT, NFS_DIM = "#F3EFE6", "#DAD4C6", "#AFA897"
NFS_HALOGEN, NFS_LED, NFS_FOG = "#FFE1A1", "#E4ECFF", "#FFD23F"

# Samefood Cafe (§47). THREE GROUNDS, ALL PALE, and every ink is held against
# all three: the lilac table every word stands on, the plate (one colour, the
# same for every plate on the page, which is the room), and the well of each
# compartment on it, where the quotations and the regulars' foods sit. SF_RIM and
# SF_SHADE only draw -- the plate's rim and the soft ring of shade the overhead
# light puts round every object -- and the food colours are ornament carried by
# an SF_INK2 outline; all of them are in ORNAMENT with their numbers.
SF_TABLE, SF_PLATE, SF_WELL = "#E6E0EB", "#FCFAF6", "#F3EEE7"
SF_INK, SF_INK2, SF_SAUCE, SF_CRESS = "#2A1F30", "#5A4B60", "#9C2F1E", "#3E5C22"

# The Collection Collection (§48). TWO GROUNDS AND NO THIRD, ON PURPOSE: the bare
# dark of an unlit gallery, which the headings, the paragraphs off the labels
# and the quotations stand on, and THE LABEL, which every cabinet's words and
# every photograph's tag stand on. The cabinets themselves (CC_BODY) carry no
# word, and nor do the lamps' glows, which is why no pair here is held against a
# glow: the room is built so that no word's contrast depends on how far a light
# reaches. CC_BODY, CC_LINE and both lamps are in ORNAMENT with their numbers.
CC_DARK, CC_CARD = "#131211", "#F1ECE2"
CC_BONE, CC_DUST, CC_BRASS = "#EDE7DB", "#ABA396", "#E4B868"
CC_INK, CC_INK2, CC_RUST = "#1D1A17", "#5C5449", "#8E3A14"

# The Map (§49). THREE GROUNDS: the cutting mat, which every word off the model
# stands on; the foamboard the street stands on, with the road pencilled across
# it; and the white card every building, tent, sign and tag is cut from. The
# card's top and side faces carry no word, nor does the grid printed on the mat,
# nor the red of a pin's head; they are in ORNAMENT with their numbers. White
# card on the board is 1.17, which is why every building is carried by a pencil
# edge, held here against the board like a marker is held against a floor.
MM_MAT, MM_BOARD, MM_ROAD, MM_FACE = "#245B4A", "#E6E2D8", "#D8D3C7", "#F6F3EC"
MM_PRINT, MM_DIM, MM_LINK = "#EEF4EE", "#C9DED2", "#F4E3A0"
MM_INK, MM_PENCIL, MM_HERE = "#22302B", "#4B5A54", "#F2C230"
VPL_WALL, VPL_PANEL, VPL_CHIP = "#EDB32A", "#FFF6DC", "#FBE6A6"
VPL_INK, VPL_INK2, VPL_BEET, VPL_LEAF = "#2A1030", "#5B2F52", "#7E1449", "#1A5226"

# The Dopamine Dress-Up Den (love.css §52). A lavender wall in a shop with the
# sun coming in the front and a crystal in the window. Every word is on the
# wall or on a pale panel -- the rails, the looks -- and the buttons invert.
DD_WALL, DD_PANEL, DD_INK = "#D2C6EC", "#F7F3FD", "#1E1030"
DD_INK2, DD_LINK = "#47306A", "#7C0F50"
BMB_CURTAIN, BMB_PLEAT, BMB_CHROME, BMB_LAMP = "#E98A45", "#CF6E2E", "#F5F2EC", "#FFF4D6"
BMB_INK, BMB_INK2, BMB_LINK, BMB_LINK_ON = "#22160E", "#5B4032", "#8A2A00", "#3D1500"
# Chimera Obscura (love.css §120). A camera obscura, matte black inside: every
# word on the black or the bench's dark boxes, and only the starting chimeras'
# buttons and the frames on the wall set in the table's white.
CHM_ROOM, CHM_PANEL, CHM_TEXT, CHM_DIM = "#0E0D10", "#1A181D", "#ECE7DE", "#ABA59C"
CHM_LINK, CHM_PICK, CHM_TABLE, CHM_INK = "#EBC883", "#2E2819", "#F8F5EF", "#221E24"
# Community Care (love.css §122). A street roofed with everybody's umbrellas, in
# the rain: every word on the dry paving under the roof or on a slab of it, and
# nothing set on the sky or the umbrellas.
CMC_UNDER, CMC_SLAB, CMC_TEXT, CMC_DIM = "#211E27", "#2C2833", "#F3EEE6", "#C2BAC8"
CMC_LINK, CMC_RIB, CMC_TIE, CMC_TEAL = "#F5C451", "#16141B", "#E9E2D6", "#2BA89C"
# The Source (love.css §123). White terraces under a warm spring at noon: every
# word on the sunlit stone, or in a pool's milky water; nothing set on the sky,
# a rim, a shadow or the stone faces between the pools.
SRC_STONE, SRC_POOL, SRC_INK, SRC_DIM = "#F4EFE4", "#B4E1DA", "#25302E", "#4F5B58"
SRC_LINK, SRC_RUST = "#155E62", "#8A4519"
# Show Your Work (love.css §124). A garage with the door rolled up: every word in
# the garage's shade, on a sheet of hardboard, or on the card stock the work is
# pinned up on; nothing set on the day, the concrete or the door.
SYW_SHADE, SYW_BOARD, SYW_TEXT, SYW_DIM = "#1D2024", "#282C31", "#F2EFE7", "#BFC3C7"
SYW_LINK, SYW_CARD, SYW_INK, SYW_INK2 = "#93C8F0", "#F6F2E8", "#1C1F23", "#4B5157"
SYW_PEN, SYW_TAPE = "#1B5C97", "#E2D29E"
# Breaker Breaker (love.css §125). The interstate at night from the cab: every
# word on the dark, or on the glass of the screen in the cab before anything is
# on it; the lamps carry no word, and the one button with words on amber is the
# rack's Put it on in the cab.
BKB_NIGHT, BKB_TEXT, BKB_DIM, BKB_AMBER = "#0E0E10", "#ECE6DA", "#A9A296", "#FFB224"
BKB_GLASS = "#050506"
# Coping (love.css §126). The eye of the storm: every word on the dry floor of
# the eye in the sun, or on a white slip lying on it; nothing set on the sky,
# the cloud, the storm or the sun.
COP_FLOOR, COP_INK, COP_INK2, COP_LINK = "#EEF2F4", "#1C2530", "#44505D", "#0E5891"
COP_CLOUD = "#FFFFFF"
# Pets (love.css §127). Down on the floor at the end of the day, the lamp not
# on: every word on the room's dusk, or on a slip lying in it; nothing set on
# the window, the wall or the rug.
PTS_DUSK, PTS_CARD, PTS_INK, PTS_INK2, PTS_LINK = "#2A2C45", "#343655", "#EFE7D7", "#C3BFD5", "#F4CD8E"
# Volunteers (love.css §130). A cloth on the loom, half woven: every word on the
# undyed linen or on a slip lying on it; nothing set on the window, the loom or
# a band of weft.
VOL_LINEN, VOL_CARD, VOL_INK, VOL_INK2, VOL_LINK = "#EEE6D3", "#F8F4EA", "#261E33", "#574A5E", "#7B2340"
QST_FELT, QST_WOOL, QST_TEXT, QST_DIM, QST_COVE, QST_LINK = "#4A4250", "#E2D8CB", "#F3EDE4", "#D5CCC1", "#EADFCD", "#F4D49E"
QST_INK, QST_INK2, QST_PLUM = "#2A2430", "#4D4454", "#6B2F62"
# Champuru (love.css §136). A table in the shade of a lane, lit by the sunlit
# wall across from it: every word on the shade or on the cloth lying in it;
# no word on the lit wall, the lane or the light down a card's side.
# Excursions (§141): a lobby after closing, lit by a backlit map; and the
# brochures in the rack beside it.
EXC_LOBBY, EXC_INK, EXC_INK2, EXC_SIGN = "#1C2128", "#ECE8DF", "#B6BAC1", "#F2C14E"
EXC_ROUTE, EXC_HOT = "#F3A05C", "#FFD08A"
EXC_PAPER, EXC_PRINT, EXC_PRINT2 = "#F3EFE4", "#22262C", "#4C515A"
EXC_PLINK, EXC_PHOT = "#9E400C", "#6E2A05"
# Retail Therapy (§142): Norah Hobbs's colours, with the lights low and with
# the lights off, exactly as her page declared them.
RTH_FLOOR, RTH_SHELF, RTH_INK, RTH_QUIET = "#E6E9E1", "#EEF0E9", "#1E2A2B", "#55625F"
RTH_REG, RTH_TAG, RTH_TAGINK, RTH_BRICK, RTH_WHITE = "#1F6F66", "#E2C866", "#2A2408", "#B24A4F", "#FFFFFF"
RTH_OFLOOR, RTH_OSHELF, RTH_OINK, RTH_OQUIET = "#11151F", "#191E2B", "#DDE0E6", "#9097A8"
RTH_OREG, RTH_OTAG, RTH_OTAGINK, RTH_OBRICK = "#4BD08A", "#C9AE3A", "#1A1606", "#3A2A33"
RTH_BOOKS = (("#2E5E8C", RTH_WHITE, "blue"), ("#8E3A3F", RTH_WHITE, "wine"), ("#3F7D5C", RTH_WHITE, "green"),
             ("#C9B8E6", "#221A33", "lilac"), ("#D9824B", "#24130A", "amber"), (RTH_REG, RTH_WHITE, "teal"),
             (RTH_TAG, RTH_TAGINK, "tag"))
CHP_SHADE, CHP_CLOTH, CHP_INK, CHP_INK2 = "#E6E1E8", "#F4F0EE", "#2B2236", "#51475C"
CHP_SEA, CHP_BOUGAIN, CHP_HOT = "#0C5A63", "#9A1A57", "#6E0F3D"
# Loo With a View (love.css §137): a public restroom lit from behind by the
# midnight sun through its glass wall. Every word stands in the cool shadow on
# everything's face toward you, LWV_SHADE, or on a larch panel in it, LWV_CARD;
# the gold the sun lays along every far edge is every link, the name and the ring.
LWV_SHADE, LWV_CARD, LWV_INK, LWV_INK2, LWV_RIM = "#29323D", "#333D4A", "#EDF0F2", "#B8C2CC", "#F2C46D"
# The Comfort Station (love.css §138). A public restroom down the steps under
# the park, lit through glass prisms in the path overhead: every word on the
# white tile or a tiled panel; the plates over the doors and the lift say
# their words in the daylight's own white on green or red.
CST_TILE, CST_PANEL, CST_INK, CST_INK2 = "#F2F1EC", "#E7E4EE", "#1D2130", "#4A4D5E"
CST_TRIM, CST_LINK, CST_HOT, CST_INUSE, CST_GLOW = "#28564F", "#5A2A82", "#3B1757", "#8A2D2D", "#FBF8FF"
# The Seaside Convenience (love.css §139). A convenience on the promenade in the
# glare off the sea: every word on the haze or on a card of cream enamel, and
# the words on an enamel sign, cream on the iron green. Nothing set on the sea,
# the tiles or the glass.
SEA_HAZE, SEA_CREAM, SEA_INK, SEA_INK2 = "#EDF3F2", "#FBF6E6", "#15332E", "#3E5953"
SEA_IRON, SEA_BUOY, SEA_HOT = "#1F5A4E", "#A3301F", "#76221A"
# Widdershins (love.css §135). A crooked city with the morning halfway across
# it: every word on the night, on a card lying in it, or on one of Star
# Stuff's figures on its slab; the two compass labels on the night sky; no word
# on the lit side of the city.
WDS_NIGHT, WDS_SLAB, WDS_INK, WDS_INK2, WDS_INK3 = "#17161F", "#221F2C", "#EFE6D6", "#C7BDAC", "#A79FB4"
WDS_DAWN, WDS_EDGE, WDS_SKY = "#F2B95C", "#FFE3A6", "#3A3C57"
WDS_HEATHER, WDS_RIVER, WDS_MOSS = "#BBA6F0", "#8FD3C5", "#A8D27E"
# The Clacks Tower (love.css §143). The shutter cabin at the top of a clacks tower
# at noon: every word in a square of sun on the boards, or in the cool shade
# between the squares; no word in the drawing.
CLK_SHADE, CLK_DAY, CLK_TAR, CLK_TIMBER, CLK_TIMBER2 = "#191D24", "#EDF1F2", "#14171C", "#DCD8CF", "#AEB3B9"
CLK_SKY, CLK_WIRE, CLK_WIRE2 = "#A8CDE8", "#1C4A6E", "#3F4A55"
# The Sunshine Sanctuary for Sick Dragons (love.css §145). A walled yard at noon
# under a sun the smoke has turned down: every word on the smoky sky or on a
# card of sand lying in the yard; no word in the drawing of the yard.
SSD_SMOG, SSD_SAND, SSD_SOOT, SSD_SOOT2, SSD_SCALE = "#CDAE74", "#EBDDB7", "#2B2019", "#4E3C2C", "#173C2F"
# The Golem Trust (love.css §144). A hall lit only through windows of clay:
# every word slate on the lit clay, or on a quotation's slightly thicker clay;
# the two lines held up on a slate are chalk on slate. No word is set in the
# hall's drawing.
GTR_PANE, GTR_PANE2, GTR_INK, GTR_INK2 = "#F3DDC2", "#E9CBA6", "#2B2530", "#5C4F5E"
GTR_LINK, GTR_HOT, GTR_SLATE, GTR_CHALK, GTR_CHALK2 = "#8A3A1F", "#5E2410", "#3A3240", "#EFEBE4", "#C9C0CC"
# The Haunted House (love.css §132). A set of plywood flats in a dark warehouse:
# every word on the painted dark or on a painted board lying on it; nothing set
# in the light, which is only ever a seam.
HH_GROUND, HH_SLIP, HH_INK, HH_INK2, HH_LINK = "#17131C", "#241D2B", "#EEE7D8", "#BDB3C6", "#F2C063"
# Paper Street (love.css §133). The street cut out of card in a toy theatre:
# every word on the printed night or on the cream card of the theatre's front
# and its playbill; nothing set on the floor the canvas paints. The doors are
# §5's own, measured where §5 stands them.
PS_SKY, PS_CREAM, PS_DIM, PS_LINK, PS_RING = "#13213B", "#F1E6CC", "#C9BFA6", "#FFCF5C", "#FFE27A"
PS_BILL, PS_PRINT, PS_LINK_BILL = "#F1E6CC", "#24202E", "#8A2B14"
# Cel Street (love.css §134). The first stretch of the street in WebGL, drawn
# like a cel: every word on the page's own pale ground or on a button's white
# card; nothing set on the canvas, which is a picture.
CEL_PAGE, CEL_PRINT, CEL_DIM, CEL_LINK, CEL_CARD = "#EEF6FD", "#14213D", "#3D4C69", "#0B57A4", "#FBFDFF"
CEL_INK, CEL_PANEL = "#1B1F33", "#24365E"
FFD_GROUND, FFD_PANEL, FFD_INK, FFD_INK2, FFD_LINK = "#17132B", "#241D3F", "#FBF2F8", "#D9CDEB", "#FFC6E0"
FFD_GOLD, FFD_ROSE, FFD_EDGE = "#F2CF72", "#F29CC4", "#9384D2"
# The Bough House (§117): Jess's tree house at pitch 05, dark words on the
# autumn sky and on silvered planks.
BGH_SKY, BGH_PLANK, BGH_BARK, BGH_BARK2 = "#F3E4CC", "#E2DCD0", "#33241B", "#5B4535"
BGH_RUST, BGH_CRIMSON, BGH_GOLD, BGH_TRUNK = "#9C3A16", "#8A1F33", "#D9952B", "#4A3527"
# The Aerial Arbour (love.css §147), Rowena's circus tent at pitch 06: every
# word on the night inside the tent or on a plum card hung from a rope.
AAR_NIGHT, AAR_PANEL, AAR_SILVER, AAR_SILVER2 = "#170B24", "#2A1440", "#E6E3F0", "#C3BCD6"
AAR_PINK, AAR_GLOW = "#F48CCB", "#7FDAD3"
# Luis's Burrow (love.css §149), pitch 07: a cave under the roots of an old
# tree, every word on the moss-dim between the cushions or dark on a cushion.
LBW_DIM, LBW_MOSS, LBW_MOSS2, LBW_LINK, LBW_GLOW = "#1B2416", "#D5E6B8", "#A9C089", "#FFB46A", "#FFE8B5"
LBW_CUSH, LBW_CUSH2, LBW_INK, LBW_INK2, LBW_CLINK = "#F4A259", "#F7C38A", "#16260F", "#3B4419", "#0D3B1F"
LBW_TV = "#0E140C"
# Cavendish Primary Classroom (love.css §152): every word on the putty wall,
# on a sheet pinned to it, on a setting's button, or on the cave's dark sheet.
CPC_WALL, CPC_CARD, CPC_INK, CPC_INK2 = "#EDE6DA", "#FAF6EF", "#22302E", "#4A5350"
CPC_TEAL, CPC_LINK, CPC_LINK2 = "#1E5A56", "#9A3E1E", "#2E4F7A"
CPC_CAVE, CPC_CAVE_INK, CPC_CAVE_LINK = "#2F2A44", "#F3EDE2", "#F2C77E"
# New Partington Power's House (love.css §151), on Nature's Contribution by
# the farm: every word on the porch's shade or on a card under a course of brick.
BKH_SHADE, BKH_BOARD, BKH_TEXT, BKH_DIM = "#2F3430", "#3C423C", "#F4EDE0", "#CFD3C6"
BKH_PEACH, BKH_LILAC, BKH_SKY, BKH_MINT = "#F5C6A5", "#D9C9EE", "#BCD6F2", "#B8E2CC"
# Scalable Feast Ballroom (love.css §150): a big room lit from very high up,
# every word on the ivory of the hall, on a plaque hung in it, or under a
# canopy on the pale of its own cloth.
SFB_HALL, SFB_PLAQUE, SFB_INK, SFB_INK2, SFB_GILT = "#F5ECD9", "#FBF5E8", "#2B1B2E", "#5B4757", "#6E4F12"
SFB_LINK, SFB_HOT = "#8A1C3B", "#5E0F27"
SFB_PALES = {"rose": "#F7DEE1", "teal": "#D6EDEA", "plum": "#EADDF0", "saffron": "#F8E6C2", "sage": "#E1EBD6", "blue": "#DCE5F5"}
# The Emergent Future Worlds Meets Mountain Man (§118): David's cabin at the
# summit, inside at night, warm words on a blue-charcoal dark.
EFW_NIGHT, EFW_PANEL, EFW_TEXT, EFW_DIM = "#1A1F2B", "#242B3A", "#F1EDE4", "#BFC6D4"
EFW_LINK, EFW_LINK2, EFW_IRON, EFW_IRON2, EFW_SCREEN = "#FFC27A", "#FFE2B8", "#2F3440", "#4A5160", "#0A0D14"

# Now Playing (love.css §53). One sheet screenprinted in two inks and pasted
# round a column on the pavement. Every word on the sheet is --np-both, which is
# the multiply of the two inks rather than a colour anybody mixed; the inks
# alone carry no word. The night around the column carries the backlink, the
# trail, the marker and the sign-off.
NP_NIGHT, NP_STOCK, NP_BOTH, NP_COBALT = "#17141E", "#F2ECDF", "#241721", "#2B5BB5"

# Cavendish Coworking (love.css §58). Henry Cavendish's house in Bedford Square,
# green throughout, with a shut mahogany door onto each call. Every word of ours
# is on the painted hall; every word on a door is on its brass plate or on the
# note pinned to it; the handle is brass on the mahogany.
CW_WALL, CW_CREAM, CW_DIM, CW_BRASS = "#34503F", "#F1EBDA", "#D3D4C2", "#E3C57A"
CW_MAHOG, CW_PLATE, CW_PLATE_INK = "#5A2417", "#D9B866", "#2A1A10"
CW_CARD, CW_INK, CW_INK2, CW_LINK = "#F7F1E1", "#2A2119", "#5B4D3E", "#2F5A36"

# The Live Room (love.css §59). A control room kept dim so you can see through
# the glass. Every word of ours is on the room; each session is a channel strip
# whose faceplate is 1.29 against the room, so the strip's outline in the knob
# caps' grey is held as an object against both; the name on each strip is
# marker on masking tape. A press-to-play plate is the room's own colour and
# goes to the window frame's dark under the pointer.
LVR_ROOM, LVR_FACE, LVR_TEXT, LVR_DIM = "#1A2330", "#2A3647", "#ECE7DA", "#B4BEC9"
LVR_LINK, LVR_CAP, LVR_TAPE, LVR_MARKER = "#FF9C8F", "#7E8C9B", "#EEE2C0", "#1C1B22"
LVR_WELL, LVR_GLASS = "#10161F", "#D6E4EC"

# The Doom Scoop (love.css §61). An ice cream parlour after closing, lit only by
# the dipping cabinet. Every word of ours is on the dark shop; the cabinet's own
# heading is on its steel well. Every morning's tub is a flavour, the flavour is
# the day of the week, and each is a flat ground for the dark ink, the quieter
# ink and the link ink -- the headlines, the times, the channels' names, the
# press-to-play plates. A plate is the ink with frost on it and a lemon PRESS
# PLAY, and goes to the well's dark under the pointer.
DS_SHOP, DS_FROST, DS_RIME, DS_MINTLINK = "#182A2F", "#EAF3F4", "#A9C6CB", "#8FE3C8"
DS_WELL, DS_STEEL, DS_INK, DS_INK2, DS_INKLINK = "#0E191C", "#8FA6AC", "#1D2427", "#434C50", "#0D5A6A"
DS_FLAVOURS = {"pistachio": "#CFE3AE", "lemon": "#F3E78F", "mint": "#BCEBD6", "vanilla": "#F4EBD2",
               "mango": "#F8C792", "blueberry": "#C3CDF2", "taro": "#DCCBEA"}

# The Broadsheet Broadside (love.css §60). The side of a ship, and one white
# sheet. Every word of ours is on the tarred hull; the sheet is ink on white,
# the Stimpunks broadside method. THE SPOT INKS ARE READ OUT OF
# data/broadside.json, WHICH IS WHERE THE PAGE GETS THEM: each sheet carries its
# own pair inline, and the Hermitage's chairs are the reason a colour that lives
# in a data file is never typed here instead. make-broadside.py holds them at AA
# on white as well; this is the second opinion, and it is not optional.
BB_HULL, BB_BONE, BB_DIM, BB_OCHRE = "#16171B", "#EEE8DA", "#BFB8A8", "#DDAA45"
BB_PAPER, BB_INK, BB_INK2, BB_INK3 = "#FFFFFF", "#002B36", "#073642", "#586E75"
BB_SPOTS = [(sheet["id"], ink) for sheet in json.loads(
    (Path(__file__).resolve().parent.parent / "data/broadside.json").read_text())["sheets"]
    for ink in sheet["spots"]]

# Plural Mural (love.css §54). An end wall seen from across the road at golden
# hour. Every word is on the road, never on the wall: the markings' white for
# the words, the double yellow lines for every link and button. The murals'
# own paint is measured in make-mural.py, painted word by painted word.
PM_ROAD, PM_LINE, PM_YELLOW = "#3A3431", "#F4EEE2", "#F3C640"

# Community Library (love.css §55). A public reading room at eleven in the
# morning. Every word stands on the plaster, on a white card, or cut into the
# stone lintel; the sky in the windows and the oak of the shelves carry nothing.
CL_WALL, CL_INK, CL_INK2, CL_STAMP = "#F2F0E8", "#1F2630", "#4B5463", "#5B2C83"
CL_CARD, CL_STONE = "#FFFDF8", "#D8CFBD"

# L-Space (§56). Every word on the violet, and nothing else under one.
LSP_VOID, LSP_BONE, LSP_DIM, LSP_STRING = "#1C0640", "#EFE8F8", "#C3B6DD", "#F4D9A4"

# Oook (§57). Every word on the Librarian's rust.
OOK_COAT, OOK_CREAM, OOK_DIM, OOK_BANANA = "#4B1B07", "#FCEBD3", "#F1CBA6", "#F7D54C"

# THE READING ROOM (love.css §114), Helen's, behind the yurt: claret walls lit
# from the floor by a fire, which lives in the scene drawing and never under a
# word, so every ink is measured on the flat wall and on the panel.
RDR_WALL, RDR_PANEL, RDR_INK, RDR_INK2 = "#22101A", "#30171F", "#F3E5D8", "#CDB4AC"
RDR_FLAME, RDR_FLAME2, RDR_BRASS = "#F2994F", "#FFC76E", "#D6B06A"
MYTH_AMBER = "#D98A2B"
# Glow Wild Hollow (love.css §129): every word on the night or on the deep water
# of a panel, in two inks, and links in the sea's blue. The living lights carry
# no word; they are in ORNAMENT, and the glow-worm marker has its own pair.
GWH_NIGHT, GWH_DEEP, GWH_INK, GWH_INK2, GWH_SEA, GWH_WORM = "#060E16", "#0C1A26", "#E2F2EE", "#A9C8C3", "#5CD6FF", "#D8F25E"
PPD_NIGHT, PPD_TRAY, PPD_INK, PPD_INK2, PPD_YELLOW, PPD_PINK = "#110726", "#1D1236", "#F5F0FF", "#CFC2EE", "#EEFF5C", "#FF5CC8"
# LOOKING-GLASS HOUSE (§148): every word dark on the silver, on a panel of it, or
# on a card pinned to the cork; links in a deep rose, and the red pawn marker.
LGH_GLASS, LGH_PANE, LGH_CARD, LGH_INK, LGH_INK2, LGH_LINK, LGH_RED = "#E4EAE6", "#D3DDD8", "#FCF9EF", "#16211E", "#3C4A45", "#7B1F4B", "#A3233A"
# THE ROAD TO RIVENDELL (§153): every word pale on the dusk or on a panel of
# slate; the falls' white on the headings; the lit windows' gold on every link
# and the road; and the one pale thing, the vellum (the leaf and the map), with
# its sepia ink and the red ink the map's great names are written in.
RVD_DUSK, RVD_SLATE, RVD_INK, RVD_INK2, RVD_FALL, RVD_STAR, RVD_PAGE, RVD_PEN = "#10262E", "#183640", "#DFE9E2", "#A9C1BD", "#E6F4F3", "#F2DC9B", "#EADFC2", "#33241A"
RVD_RED = "#8A2A1E"

# THE SECRET GARDEN (§154), A MIDSUMMER NIGHT'S DREAM (§155) and AVALON (§156): three rooms through new
# ways out of the Faery Yurt, Helen's asks of 2026-12-11. The garden is a wall and a door: cream and old
# brass on the brick (and on the brick's darker course, which the buttons stand on), dark ink and rust on
# the door's faded green planks. The dream is pale words, moon and glow-worm green on the night and on a
# bower's panel. Avalon is dark ink and apple red on the mist and on a card as pale as the isle.
SGD_BRICK = "#5C3127"
SGD_BRICK_2 = "#43221B"
SGD_INK = "#F6EBDD"
SGD_INK_2 = "#E2CDBD"
SGD_DOOR = "#C9D4BD"
SGD_DOOR_INK = "#1F2B1D"
SGD_DOOR_INK_2 = "#39472F"
SGD_KEY = "#EFC467"
SGD_RUST = "#7A2B1B"
MND_NIGHT = "#1B1838"
MND_BOWER = "#2A2556"
MND_INK = "#EDE9F7"
MND_INK_2 = "#C3BCDF"
MND_MOON = "#F5F0D6"
MND_GLOW = "#C9F27C"
AVL_MIST = "#E9E5DC"
AVL_ISLE = "#FBF8F1"
AVL_INK = "#232E36"
AVL_INK_2 = "#46545D"
AVL_APPLE = "#8E2835"

# MIDWINTER IN THE YURT (§157), THE STAR WINDOW (§158) and THE KALEIDOSCOPE (§159): three rooms off the
# Faery Yurt, Helen's asks of 2026-12-11, moved off her first page on 2026-12-12. Each is pale words and
# one warm metal on a dark ground and on a card a little lighter.
MDW_NIGHT = "#0F1A30"
MDW_DRIFT = "#1A2947"
MDW_SNOW = "#F2F5FA"
MDW_INK2 = "#BCC8DC"
MDW_LANTERN = "#F4C873"
SPT_DEEP = "#1B0A10"
SPT_PANEL = "#2A1119"
SPT_INK = "#F7ECE6"
SPT_INK2 = "#D9BFC0"
SPT_NEAR = "#9FD8FF"
SPT_MID = "#F2CF7A"
SPT_FAR = "#FF9A78"
CLA_SKY = "#14254A"
CLA_SKY2 = "#0C1730"
CLA_CLOUD = "#F3F6FB"
CLA_INK = "#18223E"
CLA_INK2 = "#3A486B"
CLA_LINK = "#1B4BA6"
CLA_PALE = "#EAF0FC"
CLA_PALE2 = "#B9C7E8"
CLA_SUN = "#FFD78A"
LHD_NIGHT = "#12131C"
LHD_NIGHT2 = "#1D1F2E"
LHD_SNOW = "#EEF2F4"
LHD_FROST = "#B5C0CC"
LHD_STOVE = "#F3A75C"
LHD_ICE = "#E9EFF2"
LHD_DRIFT = "#FFFFFF"
LHD_INK = "#14202B"
LHD_INK2 = "#43535F"
LHD_DEEP = "#0F4C6E"
STW_SKY = "#080B14"
STW_PANEL = "#121A2C"
STW_INK = "#E9EEFB"
STW_INK2 = "#AAB6D3"
STW_GOLD = "#EFD58B"
KLD_VELVET = "#1D1226"
KLD_PANEL = "#2A1B36"
KLD_INK = "#F6EEF8"
KLD_INK2 = "#CDBAD5"
KLD_BRASS = "#EFC56B"

# Horizons Cafe (§163), the annexe off David's cabin: a bright room at the summit in the morning.
HZC_SNOW = "#F3F6F4"
HZC_PAPER = "#FFFDF8"
HZC_INK = "#1D2A26"
HZC_INK2 = "#4B5A54"
HZC_PINE = "#1C5A43"
HZC_BOARD = "#2C4A3E"
HZC_CREMA = "#F3C969"
HZC_COFFEE = "#5A3825"
# The Community Showground (§164), a mown field past the Campgrounds on show day.
CSG_CANVAS = "#F6EFDC"
CSG_PAPER = "#FFFCF1"
CSG_INK = "#24211C"
CSG_INK2 = "#575043"
CSG_GRASS = "#25592F"
CSG_POLE = "#5F4023"
CSG_GOLD = "#F4D06A"
CSG_SHADE = "#E4D8B8"
CSG_STANDS = {"fir": "#1F5C46", "rose": "#BE4478", "moss": "#3D5A1E", "flag": "#9E1F36", "sea": "#1D4F7A", "tea": "#7A4110", "heather": "#4A3F8C", "dawn": "#B4472E", "jade": "#16775F", "chameleon": "#5E6E12", "bex": "#4A5866", "melanie": "#8E2A6E", "laura": "#1D6B92", "aurora": "#6E3FAE", "tigger": "#9A5700", "sensory": "#0E6F7A", "viv": "#7B3592", "randimals": "#2A4FB8", "spectrum": "#A23E8C"}
PAIRS = [
    # TASKS' TAG COLOURS (2026-10-20): a timeline bar is filled with its tag's
    # colour and its name is set on it in the ink picked for that fill, light
    # theme steps and dark, so every fill is held to body text with its ink.
    # The light blue clears 4.5 only with pure black (#0b0b0b gave 4.46).
    ("#000000", "#2a78d6", False, "tasks: a task's name on a blue bar (light themes)"),
    ("#000000", "#eb6834", False, "tasks: on an orange bar (light)"),
    ("#000000", "#1baf7a", False, "tasks: on an aqua bar (light)"),
    ("#000000", "#eda100", False, "tasks: on a yellow bar (light)"),
    ("#000000", "#e87ba4", False, "tasks: on a magenta bar (light)"),
    ("#ffffff", "#008300", False, "tasks: on a green bar (light and dark: one step serves both)"),
    ("#ffffff", "#6250d6", False, "tasks: on a violet bar (light)"),
    ("#000000", "#3987e5", False, "tasks: on a blue bar (dark themes)"),
    ("#000000", "#d95926", False, "tasks: on an orange bar (dark)"),
    ("#000000", "#199e70", False, "tasks: on an aqua bar (dark)"),
    ("#000000", "#c98500", False, "tasks: on a yellow bar (dark)"),
    ("#000000", "#d55181", False, "tasks: on a magenta bar (dark)"),
    ("#000000", "#9085e9", False, "tasks: on a violet bar (dark)"),
    # TASKS' STATUSES (2026-10-21): each a pill of Notion's pale fill with its
    # dark ink, the same in every theme; Started is the light blue.
    ("#32302C", "#E3E2E0", False, "tasks: Not Started on its gray pill"),
    ("#183347", "#D3E5EF", False, "tasks: Started on its light blue pill (Notion's In progress)"),
    ("#1C3829", "#DBEDDB", False, "tasks: Completed on its green pill"),
    ("#442A1E", "#EEE0DA", False, "tasks: Canceled on its brown pill"),
    ("#402C1B", "#FDECC8", False, "tasks: Deferred on its yellow pill"),
    # THE CB'S CHAT STATUS (2026-10-24): each interaction badge its words and
    # its shape in its ink on its own ground, the same in every theme.
    ("#FFFFFF", "#1E7B3B", False, "cb: come say hi, and its circle, on the green badge"),
    ("#1A1A1A", "#EAB308", False, "cb: people i know, and its triangle, on the yellow badge"),
    ("#FFFFFF", "#C33A33", False, "cb: not right now, and its square, on the red badge"),
    (PINK,    INK,  True,  "street: tagline 'Queer without fear' 25px Archivo Black"),
    (ORANGE,  INK,  True,  "street: tagline 'Interdependent and here' 25px"),
    (GREEN,   INK,  True,  "street: tagline 'Divergent and proud' 21px bold display"),
    (CYAN,    INK,  True,  "street: tagline 'Living out loud' 27px"),
    (YELLOW,  INK,  False, "street: tagline 'Plucky pluralism' 16px Rock Salt"),
    (VIOLET,  INK,  True,  "street: tagline 'ribald songing' 30px VT323"),
    ("#ffffff", INK, True, "street: wordmark"),
    (CHALK,   INK2, False, "street: pavement + dial fine print"),
    (CHALK,   INK,  False, "street: the paragraph under the dial saying who Danny is, "
                          "which is the credit the scrolling marquee cannot give a "
                          "screen reader"),
    ("#ffffff", INK, False, "street: the bold run in that paragraph"),
    (YELLOW,  INK,  False, "street: its two links to the page about the name"),
    (YELLOW,  INK2, False, "street: pavement links, dial label"),
    (CHALK,   INK,  False, "plain rooms: lede"),
    (YELLOW,  INK,  False, "plain rooms: links"),
    ("#ffffff", INK, False, "plain rooms: body copy"),
    (INK,     YELLOW, False, "marquee text; zine 'keeps' panel"),
    ("#2b0a1c", HOT, False, "pony: lede + door blurb on hot pink"),
    (CREAM,   HOT,  True,  "pony: h1 and h2 on hot pink"),
    (YELLOW,  "#2b0a1c", True, "pony: consent banner heading"),
    ("#ffd9ec", "#2b0a1c", False, "pony: consent banner body"),
    ("#2b0a1c", "#ffffff", False, "pony: track titles on the jukebox card"),
    ("#6b3a55", "#ffffff", False, "pony: track notes"),
    (INK,     PAPER, False, "zine: body copy on paper"),
    ("#2e2a22", PAPER, False, "zine: secondary copy on paper"),
    (RED,     PAPER, False, "zine: shout line + scrawl"),
    (PAPER,   INK,  False, "zine: pullquote body"),
    ("#b9b2a3", INK, False, "zine: pullquote citation"),
    (PAPER,   RED,  True,  "zine: ransom 'PHASE'"),
    (INK,     CYAN, True,  "zine: ransom 'A' (#1) and 'RAINBOWS' (#2)"),
    (CYAN,    "#05060f", True,  "quantum: h1"),
    ("#d8d4ff", "#05060f", False, "quantum: lede and body"),
    ("#a6a1d4", "#05060f", False, "quantum: citations"),
    ("#8c87bd", "#05060f", False, "quantum: footnote"),
    (GREEN,   "#05060f", False, "quantum: backlink + helen link"),
    (CYAN,    "#05060f", False, "quantum: reading titles in the audio room"),
    ("#05060f", GREEN, False, "quantum: sequence control while playing"),
    ("#8c87bd", "#05060f", False, "quantum: sequence control when nothing is recorded"),
    (PINK,    "#05060f", False, "quantum: terminal lines 22px"),
    (GREEN,   "#101014", True,  "enid: h1"),
    ("#ece8f5", "#101014", False, "enid: body"),
    ("#b9b5c9", "#16161d", False, "enid: panel secondary copy"),
    (PINK,    "#16161d", False, "enid: panel heading"),
    ("#101014", GREEN, False, "enid: sticker DISABLED"),
    ("#101014", YELLOW, False, "enid: sticker monotropic"),
    ("#101014", CYAN, False, "enid: sticker QUEER"),
    ("#101014", PINK, False, "enid: sticker AUTISTIC"),
    ("#ffffff", RED, False, "enid: sticker 'not a phase'"),
    (YELLOW,   BLUE, True,  "playhouse: h1 (has a black shadow too)"),
    ("#ffffff", BLUE, False, "playhouse: lede, backlink, door--play blurb"),
    ("#101014", YELLOW, False, "playhouse: stim box toy"),
    ("#3a3200", YELLOW, False, "playhouse: stim box body copy"),
    ("#0a3a1c", GREEN, False, "playhouse: chairy body copy"),
    ("#efe2ff", VIOLET_DEEP, False, "playhouse: word clock body copy"),
    ("#ffffff", VIOLET_DEEP, False, "playhouse: word clock title"),
    ("#3d2100", ORANGE, False, "playhouse: yell button body copy"),
    ("#101014", "#ffffff", False, "playhouse: house rules"),
    (YELLOW,  "#101014", False, "playhouse: the says-box and the floor tag"),
    (YELLOW,   RED, False, "playhouse: secret-word label 13px"),
    ("#ffffff", RED, True,  "playhouse: the secret word itself"),
    ("#ffe0e2", RED, False, "playhouse: secret-word small print"),
    # The sign grew a rota, a credit, a button and a readout on 2026-09-25.
    # White on the red carries the rota's links and summary at 13px, so it is
    # held at the body threshold here rather than riding on the display pair.
    ("#ffffff", RED, False, "playhouse: secret-word rota and its links"),
    ("#ffe0e2", RED, False, "playhouse: secret-word credit line, 12px"),
    (YELLOW, "#101014", False, "playhouse: SAY IT OUT LOUD button"),
    # THE LINKS, WHICH NOBODY HAD DECIDED UNTIL 2026-09-21. The room's `a` was
    # yellow and every link on the page sits either on the blue ground or
    # inside a white card: 3.88 and 1.31, both live, neither visible to this
    # file because an inherited colour was never a decision. The Doomscroll's
    # hole, in an older room. Both grounds are decided now and both are here.
    (BLUE,     "#ffffff", False, "playhouse: links inside the house-rules cards"),

    # THE SKIP LINK, which is shared furniture and had never been in this file
    # at all. It carries its own yellow ground and its own ink, and every room
    # set `.room-x a` at a specificity that reached through: 1.00 to 2.21 across
    # twenty-one rooms, on the first control a keyboard user meets. Found by
    # check-contrast-live.py on its first run, because this file can only hold a
    # pair for what somebody decided and the rooms were overriding the decision.
    (INK,      YELLOW,    False, "every room: the skip link, guarded in \u00a72"),

    # THE TEN TOYS ARE TEN FILLS AND NONE OF THEM NEEDED A NEW PAIR, which is
    # worth writing down rather than leaving as an absence: the six added in
    # 2026-09-21 reach for colours this file already holds against the room's
    # near-black — cyan, pink and light violet from the sound board's keys and
    # Enid's stickers, white from the house-rules card, red from the secret-word
    # box, and yellow-and-cream on near-black from the says-box and the mood
    # keys. The one that had to be measured rather than assumed is the red
    # tile's 13.5px blurb, #ffe0e2 at 5.03, because a near-white on a saturated
    # red is exactly where a fill passes at display size and fails underneath.

    # THE SOUND BOARD, which is seven grounds rather than one. Six bright keys
    # carrying the room's own near-black, and a black mood key underneath them
    # carrying three lit inks -- and the mood ink is on the WORD as well as on
    # the drawn line, so these are body-text pairs and not graphics ones. The
    # three were picked because they are the brightest this site has that clear
    # the body threshold on near-black: yellow at 14.5, cyan at 10.7 and orange
    # at 8.0. Red was the obvious colour for angry and it is 3.06 there, which
    # is why angry is orange -- the mood the room wanted least to make illegible
    # is the one whose obvious colour fails.
    ("#101014", CYAN,   False, "playhouse: the sound board's RAIN key"),
    ("#101014", ORANGE, False, "playhouse: the sound board's CHIME key"),
    ("#101014", PINK,   False, "playhouse: the sound board's PURR key"),
    ("#101014", VIOLET, False, "playhouse: the sound board's SQUEAK key"),
    (CREAM,    "#101014", False, "playhouse: the mood keys' names and blurbs"),
    (CYAN,     "#101014", False, "playhouse: a mood key set to sad"),
    (ORANGE,   "#101014", False, "playhouse: a mood key set to angry"),
    ("#9d8cc8", INK2, False, "street: the empty storefront's 'to let'"),
    (INK,      GREEN, False, "dial: Gentle when pressed"),
    (INK,      CYAN,  False, "dial: Regular when pressed"),
    (INK,      PINK,  False, "dial: MAX GLITTER when pressed"),
    (CREAM,    INK2, False, "pony: facade button label"),
    ("#3a3644", "#ece8f5", False, "enid: polaroid caption"),
    (GREEN,    "#16161d", False, "enid: boombox PLAY + panel links"),
    ("#7d7a8c", "#101014", False, "enid: the room-05 line"),
    ("#7f7aad", "#05060f", False, "quantum: the room-04 line"),
    ("#4a4437", PAPER, False, "zine: the issue line"),
    (VIOLET,   "#05060f", False, "quantum: superposition heading"),
    (VIOLET,   INK,  False, "street: violet tagline + any violet ink on the night ground"),

    # THE CHAPPELL (love.css §12). A subroom with its own ground, its own gold
    # and its own ambient layer, so it gets its own pairs rather than leaning on
    # the dancefloor's -- which is the whole point of it being a separate world.
    #
    # #4E2E60 IS NOT A COLOUR ANYBODY WROTE. It is what the rose window actually
    # makes: violet at .22 composited over the #1A0A33 nave, then the gold rays
    # at .10 over that. Enid's card and the pony's headline both taught this file
    # that a room's flat background is not the ground its text sits on, and the
    # only way that lesson stays learned is if the composite is in the list.
    (LEAF,      NAVE,  True,  "chappell: h1 in Monoton, 30-58px gold on the nave"),
    (LEAF,      "#4E2E60", True, "chappell: h1 where the rose window peaks"),
    ("#EFE4FF", NAVE,  True,  "chappell: the serif lede, 20-27px"),
    ("#EFE4FF", "#4E2E60", True, "chappell: the lede under the rose window"),
    ("#EFE4FF", NICHE, False, "chappell: votive banner body, 15px"),
    ("#C3B2DE", NAVE,  False, "chappell: small print on the bare nave"),
    ("#C3B2DE", "#4E2E60", False, "chappell: small print under the rose window"),
    ("#C3B2DE", NICHE, False, "chappell: the niche note and its credit line"),
    (CREAM,     NICHE, False, "chappell: track titles in the arches"),
    (LEAF,      NICHE, True,  "chappell: the votive banner's heading"),
    (LEAF,      GLASS, False, "chappell: PRESS PLAY on the facade, and the room rule heading"),
    (CREAM,     GLASS, False, "chappell: the facade's own label and runtime"),
    (NAVE,      LEAF,  False, "chappell: the THE CHAPPELL nameplate, dark on gold leaf"),

    # THE SHARE CARDS (tools/make-og.py). Each card is its room's own markup on
    # its room's own ground, so most of what they draw is already above. These
    # are the pairs the cards ADDED -- and the two that the rooms had all along
    # and this file had never named, because a pair only gets checked once
    # somebody writes down where the text sits.
    (CYAN,      INK,  False, "plain rooms: h2 — and the plain share card's kicker"),
    ("#ffffff", "#047A9C", True, "quantum: the fringe caption, over the cyan "
     "interference stripe — the darkest of the three grounds those stripes make"),
    ("#b9b5c9", "#35224C", False, "enid: share-card footer over the violet half of the glow"),
    ("#b9b5c9", "#133523", False, "enid: share-card footer over the green half of the glow"),
    ("#2b0a1c", "#FF5AA6", False, "pony: dark copy over the brightest ray of the mirrorball glow"),

    # THE CAMPGROUNDS (love.css §13). Cold dusk, bone signs, one moon. Note that
    # Alfa Slab One is a 400-weight face however heavy it looks, so WCAG holds
    # its 19px headings to 4.5 and not to 3 -- the rule goes by the declared
    # weight, not by how black the design reads.
    (BONE,   DUSK,   True,  "campgrounds: h1 in Alfa Slab One, 38-72px"),
    (BONE,   DUSK,   False, "campgrounds: pitch names, 26px — checked at the body threshold too"),
    (LICHEN, DUSK,   False, "campgrounds: the lede, pitch copy, the open-pitch names"),
    (MOSS,   DUSK,   False, "campgrounds: h2, the pitch numbers, the trailmark, the who-line"),
    (MOON,   DUSK,   False, "campgrounds: links and the backlink"),
    (LICHEN, SPRUCE, False, "campgrounds: the board's notices"),
    (MOSS,   SPRUCE, False, "campgrounds: the board's list markers"),
    (MOON,   SPRUCE, False, "campgrounds: a link inside the board"),
    (BONE,   SPRUCE, False, "campgrounds: the stream's upper bank, if type ever lands on it"),

    # THE TWO PITCH DRAWINGS on the board. WCAG 1.4.3 does not reach a picture,
    # and the canopy in the Jungle Room is why these are here anyway: that
    # drawing measured 2.18 against the ground behind it, which is a smudge with
    # no telling one leaf from another, and nothing was looking. A sign nobody
    # can read is not a sign.
    #
    # EVERY LINE IN BOTH DRAWINGS IS MOSS, and the hierarchy is carried by
    # STROKE WEIGHT rather than by tint, precisely so there is one ink to check
    # instead of a ladder of dimmer greens that each need arguing about. The
    # masses under them are spruce and bark, which contrast with nothing on
    # purpose: these objects are carried by their OUTLINE and not by their fill,
    # which is the pebbling cabinet's reading of 1.4.11 arriving on a field.
    (MOSS,   DUSK,   False, "campgrounds: every line in both pitch drawings, on open ground"),
    (MOSS,   SPRUCE, False, "campgrounds: the same lines where they cross the ground band"),
    # And the one lit colour each, which is the only thing telling the two signs
    # apart. Held at the body threshold rather than the 3:1 graphics one for the
    # same reason the otter you steer is: the light is the subject of the
    # drawing, not decoration on it.
    (CANDLE, DUSK,   False, "campgrounds: the yurt sign's crown, doorway and fairy lights"),
    (CANDLE, SPRUCE, False, "campgrounds: the same, against the tent's own mass"),
    (EMBER2, DUSK,   False, "campgrounds: the warmer bulbs on the yurt sign's swag"),
    (MOON,   SPRUCE, False, "campgrounds: the moon on the hermitage sign's solar panels"),
    (SUNFLOWER, DUSK, False, "campgrounds: the hermitage sign's three sunflower heads"),
    (SPRUCE, SUNFLOWER, False, "campgrounds: the dark disc inside each sunflower"),
    (SCREEN, DUSK,  False, "campgrounds: the hermitage's one lit window, which is a screen"),
    (SPRUCE, SCREEN, False, "campgrounds: the window's glazing bars, dark on that screen"),
    (LINGER, DUSK,   False, "campgrounds: the last sun on the top of the tree and the ridge of the roof, on the Bough House's sign"),
    (LINGER, SPRUCE, False, "campgrounds: the same, against the crown's own mass"),
    (LINGER, BARK,   False, "campgrounds: the same where it runs along the roof"),
    (FAR,    DUSK,   False, "campgrounds: the Mountain Cabin's one lit window on its sign, the size of a star, against the sky"),
    (FAR,    SPRUCE, False, "campgrounds: the same against the mountain's mass"),
    (FAR,    BARK,   False, "campgrounds: the same against the cabin's own walls and the snow drawn in bark"),
    (THROUGH, DUSK,   False, "campgrounds: the circus tent's lit stripes on the Aerial Arbour's sign, against the sky"),
    (THROUGH, SPRUCE, False, "campgrounds: the same against the dark stripes beside them and the tree"),
    (THROUGH, BARK,   False, "campgrounds: the same against the pennant"),
    (BREATH,  DUSK,   False, "campgrounds: the burrow's lit breath rising out of its mouth on Luis's Burrow's sign, against the sky"),
    (BREATH,  SPRUCE, False, "campgrounds: the same against the bank and the tree"),
    (BREATH,  BARK,   False, "campgrounds: the same against the blanket over the mouth"),

    # THE SOLARPUNK HERMITAGE (love.css §19). Outside first: daylight, where the
    # failure mode is a pale ink rather than a dim one.
    (FURROW,  NOON,   True,  "hermitage: h1 in Fraunces 700, 40-78px"),
    (FURROW,  NOON,   False, "hermitage: h2 and h3, checked at the body threshold too"),
    (FURROW2, NOON,   False, "hermitage: the lede and all body copy"),
    (SPROUT2, NOON,   False, "hermitage: links, the backlink, the trailmark"),
    (FURROW,  NOON2,  False, "hermitage: the space cards' and the bean bags' headings"),
    (FURROW2, NOON2,  False, "hermitage: the copy inside a space card or a bean bag"),
    (SPROUT2, NOON2,  False, "hermitage: the channel line on a documentary"),
    (FURROW,  SKY_H,  False, "hermitage: anything landing on the darkest end of the sky band"),
    (FURROW,  SKY_2,  False, "hermitage: the same, at the pale end where it meets the ground"),
    (SPROUT2, SKY_H,  False, "hermitage: the backlink and trailmark, which sit ON the sky"),
    (NOON,    CELL,   False, "hermitage: the play label on the screen plate"),
    (NOON,    "#17414E", False, "hermitage: the same, on the plate under the pointer"),
    (FURROW,  NOON,   False, "hermitage: the door-out's label on its pale ground"),
    (SPROUT,  NOON,   True,  "hermitage: the dashed ring around a door out, and every card border"),
    # The drawing. WCAG does not reach it and the canopy is why it is measured:
    # a cabin nobody can pick out of the sky is not a cabin. Held at the 3:1
    # graphics bar against every ground it is drawn on.
    (FURROW,  TIMBER_H, True, "hermitage: the outline around every part of the cabin, on its timber"),
    (TIMBER_H, NOON,  True,  "hermitage: the cabin's timber against the page"),
    (MEADOW,  NOON,   True,  "hermitage: the ground band the cabin stands on"),
    (MEADOW_LINE, MEADOW, True, "hermitage: the leaves, stems and grass drawn on that band"),
    (CELL,    SKY_H,  True,  "hermitage: the solar panels against the sky behind them"),
    (BLOOM,   NOON,   True,  "hermitage: the sunflower heads on the page ground"),
    (FURROW,  SKY_H,  True,  "hermitage: the window glass and the panels, outlined"),
    # Then the cave, which is dark-on-light inverted again -- back to cream on a
    # deep ground, and held against the composite the even light makes as well as
    # against the flat velvet, because the flat colour is not what anything is on.
    (WICK,    VELVET, False, "cave: the body copy and every heading"),
    (WICK,    VELVET_LIT, False, "cave: the same, on what the even light makes of that ground"),
    (WICK2,   VELVET, False, "cave: the author line, the cited-on line, the laptop note"),
    (WICK2,   VELVET_LIT, False, "cave: the same, on the lit ground"),
    (GILT,    VELVET, False, "cave: every link, and the open/close on a spine"),
    (GILT,    VELVET_LIT, False, "cave: the same, on the lit ground"),
    (WICK,    VELVET2, False, "cave: a book's title where it sits on the shelf panel"),
    (WICK2,   VELVET2, False, "cave: a book's author on the same panel"),
    (GILT,    VELVET2, False, "cave: a book's links, opened"),
    (WICK,    VELVET3, False, "cave: anything on the inner rule and the laptop's bezel"),
    (GILT,    VELVET3, False, "cave: the laptop's frame against the velvet behind it"),
    (WICK,    "#0B1418", False, "cave: the laptop's own label on the sleeping screen"),
    (GILT,    "#0B1418", False, "cave: the wake-the-laptop heading on it"),
    (WICK2,   "#0B1418", False, "cave: the sentence under it"),

    # The watering hole's three benches. Dark on light again, and the new ground
    # is NOON on NOON2 -- a sheet or a Star Stuff card laid on a worktop, which
    # is the lighter thing on the darker one, the opposite way round from every
    # card on this street.
    (FURROW,  NOON2,  True,  "workshop: the table headings, 24px"),
    (FURROW2, NOON2,  False, "workshop: what each table is, and the lay-out copy"),
    (SPROUT2, NOON2,  False, "workshop: links in a table's own description"),
    (CEDAR,   NOON2,  True,  "workshop: the worktop's front lip and the rules between items"),
    (FURROW,  NOON,   False, "workshop: a specimen name and a Star Stuff title on the sheet itself"),
    (FURROW2, NOON,   False, "workshop: what a sheet is pressed as, and the note inside it"),
    (SPROUT2, NOON,   False, "workshop: a Star Stuff link, and a borrow link on the bench"),
    (SPROUT,  NOON,   True,  "workshop: the green edge down a Star Stuff card"),

    # THE CAMPFIRE'S SCENE. The outline first, because it is what carries every
    # object in it and therefore the only thing that has to pass twice.
    (FURROW,  TURF,   True,  "campfire: the outline round every object, against the rug"),
    (FURROW,  BAG1,   True,  "campfire: the same outline, against the tangerine chair"),
    (FURROW,  BAG2,   True,  "campfire: against the magenta chair"),
    (FURROW,  BAG3,   True,  "campfire: against the teal chair"),
    (FURROW,  CEDAR,  True,  "campfire: against the coffee table and its legs"),
    (TURF,    NOON,   True,  "campfire: the rug itself, against the page ground"),
    (BAKELITE, TURF,  True,  "campfire: the television, which carries itself and takes no outline"),
    # Then the words. The chairs are the only bright grounds on this street that
    # carry body copy, and they are read DARK, like the rest of this room.
    (FURROW,  BAG1,   False, "campfire: everything written on the tangerine chair"),
    (FURROW,  BAG2,   False, "campfire: everything written on the magenta chair"),
    (FURROW,  BAG3,   False, "campfire: everything written on the teal chair"),
    (FURROW,  NOON,   False, "campfire: the remote's buttons and the slip of paper beside them"),
    (FURROW2, NOON,   False, "campfire: the note under the rug"),
    # And the screen, which is the only genuinely black thing in a daylit cabin.
    (TELLY_LIT, TELLY_OFF, True,  "campfire: the channel name on the dark screen, 17-23px"),
    (TELLY_LIT, TELLY_OFF, False, "campfire: the same, checked at the body threshold too"),
    (TELLY_DIM, TELLY_OFF, False, "campfire: THE SET IS OFF, and the runtime under the name"),
    (TELLY_LIT, BAKELITE, True,  "campfire: the play button's ring where it meets the casing"),
    (TELLY_OFF, TELLY_LIT, False, "campfire: the play button inverted, under the pointer"),
    (BAKELITE_2, BAKELITE, True, "campfire: the brand strip on the set's casing"),
    # The sound system, on the wall behind the chairs. The casings carry
    # themselves, like the set; the wood takes the scene's --furrow outline.
    (BAKELITE, CEDAR,  True,  "sound system: a casing standing on the console, 3.22"),
    (BAKELITE, NOON,   True,  "sound system: the speakers and the stack against the wall"),
    (TELLY_OFF, BAKELITE_2, True, "sound system: a speaker cone inside its surround, and the record on the platter"),
    (TELLY_DIM, BAKELITE, True, "sound system: the meter faces, the display and the tonearm on a casing"),
    (FURROW,  TELLY_DIM, True, "sound system: a meter's needle on its face"),
    (BLOOM,   BAKELITE, True, "sound system: the power lamp, and a lit spine in the cupboard"),
    (BLOOM,   TELLY_OFF, True, "sound system: the label in the middle of the record"),
    (FURROW,  NOON,   True,  "sound system: the console's outline where it stands against the wall"),
    (TELLY_LIT, BAKELITE, False, "sound system: the words on a record's play button"),
    (TELLY_DIM, BAKELITE, False, "sound system: PRESS PLAY on the same button"),
    (TELLY_LIT, TELLY_OFF, False, "sound system: the play button's words, hovered"),
    (TELLY_DIM, TELLY_OFF, False, "sound system: PRESS PLAY, hovered"),
    (SPROUT2, NOON2,  False, "sound system: a record's year, on its card"),

    # THE THIRTEEN COLOURS THIS FILE HAD NEVER SEEN, resolved. Five were a dead
    # palette and are deleted; these are the ones that turned out to be real.
    #
    # The Faery Yurt's ivy is the clearest case for measuring decoration at all:
    # Helen's own copy says the ivy came in through the window frame and was
    # never asked to leave, so it is a thing the room asks you to look at. The
    # page draws it with these hexes inline, the way her crown is drawn, which
    # is why nothing here had ever named them.
    (IVY, HEARTH, True, "yurt: the vines, against the tent ground"),
    (IVY, TENT,   True, "yurt: the vines, against the canvas"),
    (IVY, CANVAS, True, "yurt: the vines, against a canvas panel"),
    (IVY, GLOW,   True, "yurt: the vines, under the ember crown's glow"),
    # The START button's hover ground on the pebbling shore, which is the one of
    # the thirteen that turned out to carry TEXT -- the button says START and
    # (no coin slot here either) -- and was the one nobody would have guessed,
    # because its name said sea glass.
    (SKY, PEB_PRESS, False, "shore: START on the coin, on its pressed ground"),

    # CLUB CHRONIC (love.css §20). The wall first.
    (PASTE,     BRICK,     True,  "club: h1 in Anton, 46-122px, and every heading"),
    (PASTE,     BRICK,     False, "club: the same, checked at the body threshold too"),
    (PASTE_2,   BRICK,     False, "club: the lede, the rack intros, the deck copy"),
    (NEWSPRINT, BRICK,     False, "club: the awning's sub-line and every artist line"),
    (MARKER,    BRICK,     False, "club: links, the trailmark, and the sharpie on the wall"),
    (SIREN,     BRICK,     False, "club: FREAKS TO THE FRONT, and the rack numbers"),
    (PASTE,     BRICK_2,   False, "club: a sleeve's title and a deck's, on the darker panel"),
    (PASTE_2,   BRICK_2,   False, "club: a sleeve's note"),
    (NEWSPRINT, BRICK_2,   False, "club: a sleeve's artist line"),
    (MARKER,    BRICK_2,   False, "club: the role scrawled on a sleeve, and the policy's rule"),
    (PASTE,     STAGE_LIT, False, "club: anything sitting in the bulb's wash near the stage"),
    (MARKER,    STAGE_LIT, False, "club: the same, in marker"),
    (SIREN,     STAGE_LIT, False, "club: the same, in red"),
    (PASTE,     BOOTBLACK, False, "club: the awning's name, and a facade's label"),
    (MARKER,    BOOTBLACK, True,  "club: the ring round every facade in this room"),
    # THEN THE PAPER, which is the half that behaves oppositely -- and where the
    # one colour that must never go is the red: --siren measures 2.91 on flyer
    # stock and 2.22 on the darker stock, so it stays on the wall. It is the
    # brightest thing in the room and it is the one thing the paper cannot hold.
    (BOOTBLACK, PASTE,     True,  "club: a flyer's heading, 19px"),
    (BOOTBLACK, PASTE,     False, "club: the same at the body threshold"),
    (BRICK,     PASTE,     False, "club: a flyer's description and its GO link"),
    (GRIME,     PASTE,     False, "club: the service a flyer points at"),
    (BOOTBLACK, PASTE_2,   False, "club: the same, on the darker flyer stock"),
    (BRICK,     PASTE_2,   False, "club: a description on that stock"),
    (GRIME,     PASTE_2,   False, "club: the service line on that stock"),
    (STAPLE,    PASTE,     True,  "club: the staples holding a flyer to the wall"),
    (STAPLE,    PASTE_2,   True,  "club: the same, on the darker stock"),
    (PASTE,     GRIME,     True,  "club: the awning's drop shadow against the wall behind it"),
    # The press-to-play plate's HOVER ground, which is shared furniture used in
    # every room that has a facade and had never been measured in any of them.
    (CREAM, INK3, False, "street: a facade's own text, on its hover ground"),
    (CHALK, INK3, False, "street: the dimmer text on the same"),
    # And the yurt's ember, which draws the animals' faces and the mug on
    # Helen's page. Hardcoded there like her ivy, so nothing here had named it.
    (EMBER, HEARTH, True, "yurt: the animals' faces and the mug, on the tent ground"),
    (EMBER, TENT,   True, "yurt: the same, on the canvas"),
    (EMBER, CANVAS, True, "yurt: the same, on a canvas panel"),
    (EMBER, GLOW,   True, "yurt: the same, under the ember crown's glow"),
    (CEDAR,   NOON,   True,  "workshop: the hairline around a pressed sheet"),
    (INK,    GREEN,  False, "street: the signpost arm, dark on painted green"),
    (INK,    CYAN,   False, "street: the signpost arm on hover"),
    # The lift head down to the caverns, the fifth thing on the street that is
    # not a door: a steel plate on --ink-3 that goes to --ink-2 under the
    # pointer, and the call button's lit ring beside it.
    (YELLOW, INK3,   False, "street: the lift head's DOWN line, on its plate"),
    (CREAM,  INK3,   False, "street: the lift head's line about the caverns"),
    (YELLOW, INK2,   False, "street: the lift head's DOWN line, under the pointer"),
    (CREAM,  INK2,   False, "street: the lift head's line, under the pointer"),
    (YELLOW, INK,    True,  "street: the lift head's call button, lit, on the pavement"),

    # THE FAERY YURT (love.css §14). Helen's palette, checked against all four
    # of her grounds AND against GLOW, which is what her canvas weave and ember
    # crown composite to. That last column is the one that matters: it is how
    # #8a7462 was caught, which she had on the eyebrow, the shelf note, the
    # window hint, the pet cards and the footer -- 4.30 on the flat hearth,
    # 3.43 over the crown, 3.61 on a card. It is #A4907B here and clears all of
    # them. It is the only value of hers this site changed.
    (TALLOW,  HEARTH,  True,  "yurt: h1, 42-67px Cormorant Garamond italic"),
    (TALLOW,  HEARTH,  False, "yurt: body copy in Crimson Pro"),
    (TALLOW,  GLOW,    False, "yurt: body copy under the ember crown"),
    (TALLOW2, HEARTH,  False, "yurt: the tagline, section intros, the photo caption"),
    (TALLOW2, GLOW,    False, "yurt: the tagline under the crown"),
    (TALLOW2, CANVAS,  False, "yurt: the record's copy and the nook's labels"),
    (TALLOW2, CANVAS_2, False, "yurt: copy on the darker half of a card gradient"),
    (TALLOW3, HEARTH,  False, "yurt: eyebrow, shelf note, window hint, colophon"),
    (TALLOW3, GLOW,    False, "yurt: the eyebrow under the crown — the tightest pair in the room"),
    (TALLOW3, CANVAS,  False, "yurt: the resident cards' copy"),
    (TALLOW3, CANVAS_2, False, "yurt: the resident cards' copy at the foot of the gradient"),
    (EMBER2,  HEARTH,  False, "yurt: links"),
    (EMBER2,  GLOW,    False, "yurt: links under the crown"),
    (EMBER2,  CANVAS,  False, "yurt: a pebble's name in the wicker basket"),
    (TALLOW,  TENT,    False, "yurt: the soundtrack deck's label"),
    (CANDLE,  TENT,    False, "yurt: the deck's PRESS PLAY"),
    (TALLOW,  CANVAS,  False, "yurt: the deck's label on hover"),
    (CANDLE,  CANVAS,  False, "yurt: the deck's PRESS PLAY on hover"),
    (CANDLE,  HEARTH,  False, "yurt: a link on hover"),
    (TALLOW,  TENT,    False, "yurt: copy on the dark end of a card gradient"),
    (TALLOW2, CANVAS,  False, "yurt: the cupcake tile's label, which is a button"),
    (TALLOW3, CANVAS_2, False, "yurt: the sound marker on that button, hover"),
    (TALLOW3, CANVAS,  False, "yurt: the sound marker at Gentle, where it is always shown"),
    (EMBER2,  CANVAS_2, False, "yurt: the sound marker while it is playing"),
    # The yarn's rack, 2026-10-13: soft cards on the canvas, and buttons that
    # are the deck's button in miniature, on the tent ground. No new colour.
    (TALLOW,  CANVAS,  False, "yurt: words on a canvas card (the nook's; the rack's too, until the records moved to the Music Room on 2026-10-18)"),
    (TALLOW2, CANVAS,  False, "yurt: dimmer words on a canvas card, and the line beside the phonograph"),
    (TALLOW3, CANVAS,  False, "yurt: the smallest words on a canvas card"),
    (TALLOW,  TENT,    False, "yurt: a button on the tent ground (the stove's, the garden's; the rack's, until 2026-10-18)"),
    (CANDLE,  TENT,    False, "yurt: those buttons on hover"),
    (TALLOW,  HEARTH,  False, "yurt: a summary line on the hearth"),
    (TALLOW2, HEARTH,  False, "yurt: the line beside the phonograph, and the book's note under it"),
    (TALLOW3, HEARTH,  False, "yurt: the day the yarn was read, under the songbook"),
    (TIMBER,  TALLOW,  False, "yurt: Nature Notes' handwritten notes and page numbers on the field book's pages, and every line of the songbook (2026-10-18), its links in timber too"),
    (CANDLE,  "#4A2E1F", True, "yurt: Nature Notes in gold on the field book's leather cover"),
    (TALLOW,  "#4A2E1F", False, "yurt: Open the book, on the cover"),
    (CANDLE,  "#4A2E1F", False, "yurt: Open the book under the pointer or the keyboard"),

    # The twelve book spines are six 90deg gradients, so each one is TWO grounds
    # and the lighter end is the one that decides. Helen's fourth spine ran to
    # #9a6c2f, where her cream measured 3.74 at 16px; it stops at #8A5F26 now.
    (TALLOW, "#6E2F2B", False, "yurt: spine c1, dark end"),
    (TALLOW, "#8A3D34", False, "yurt: spine c1, light end"),
    (TALLOW, "#38491F", False, "yurt: spine c2, dark end"),
    (TALLOW, "#4A5F2A", False, "yurt: spine c2, light end"),
    (TALLOW, "#5A3D63", False, "yurt: spine c3, dark end"),
    (TALLOW, "#75507F", False, "yurt: spine c3, light end"),
    (TALLOW, "#7A5324", False, "yurt: spine c4, dark end"),
    (TALLOW, "#8A5F26", False, "yurt: spine c4, light end — was #9a6c2f and failed at 3.74"),
    (TALLOW, "#29414A", False, "yurt: spine c5, dark end"),
    (TALLOW, "#375968", False, "yurt: spine c5, light end"),
    (TALLOW, "#4A2F4F", False, "yurt: spine c6, dark end"),
    (TALLOW, "#653D6B", False, "yurt: spine c6, light end"),
    # THE READING ROOM (love.css §114). The spines above moved in here with
    # their pairs; these are the room's own.
    (RDR_INK,    RDR_WALL,  False, "reading room: body copy, headings and the spine note on the claret wall"),
    (RDR_INK,    RDR_PANEL, False, "reading room: the two switches' lettering on their panel"),
    (RDR_INK2,   RDR_WALL,  False, "reading room: the eyebrow, tagline, intro and shelf note on the wall"),
    (RDR_INK2,   RDR_PANEL, False, "reading room: dimmer copy on the panel"),
    (RDR_FLAME,  RDR_WALL,  False, "reading room: every link on the wall"),
    (RDR_FLAME,  RDR_PANEL, False, "reading room: a link on the panel"),
    (RDR_FLAME2, RDR_WALL,  False, "reading room: a link on hover, and a pressed switch's lettering"),
    (RDR_FLAME2, RDR_PANEL, False, "reading room: a pressed switch's lettering on its panel"),
    (RDR_BRASS,  RDR_WALL,  True,  "reading room: the sconces and the rug's border, drawn on the wall"),
    # THE MUSIC ROOM (love.css §115), Helen's, one door along from the Reading
    # Room and dressed in its colours at her ask (2026-10-16), so every pair above
    # is this room's too: ink and dimmer ink on the wall and the panel, the links,
    # the pressed switch, and the brass drawings. The record sleeves are the
    # yurt's cream on the six spine colours, held with the bookcases above. The
    # moth on the guild's board is RDR_BRASS on the wall, 7.53.
    (RDR_BRASS,  RDR_WALL,  False, "music room: the moth on the guild's board, lying on the claret"),
    # THE CINEMA (love.css §121), Helen's, two doors along and dressed in the
    # Reading Room's colours at her ask (2026-10-21, "similar idea to my library
    # and music room"), so every pair above is this room's too: the reels' labels
    # and the dark screen are the panel with the house's ink and dimmer ink on
    # it. The velvet, the stone and the brass in the drawings carry no word. The
    # ticket stub on the guild's board is RDR_BRASS on the wall, 7.53.
    (RDR_BRASS,  RDR_WALL,  False, "cinema: the ticket stub on the guild's board, lying on the claret"),
    # Myths & Legends' job marker is a piece of amber with a beetle in it, MYTH_AMBER
    # on the wall, 6.59.
    (MYTH_AMBER, RDR_WALL,  False, "myths and legends: the piece of amber on the guild's board, lying on the claret"),
    (GWH_INK,   GWH_NIGHT, False, "glow wild hollow: body text on the night"),
    (GWH_INK,   GWH_DEEP,  False, "glow wild hollow: body text and the buttons' words on a panel's deep water"),
    (GWH_INK2,  GWH_NIGHT, False, "glow wild hollow: the intros, sources, eyebrow and back link on the night"),
    (GWH_INK2,  GWH_DEEP,  False, "glow wild hollow: what the sea and the jellyfish say, on a panel"),
    (GWH_SEA,   GWH_NIGHT, False, "glow wild hollow: links, in the sea's blue, on the night"),
    (GWH_SEA,   GWH_DEEP,  False, "glow wild hollow: a link on a panel, and the buttons' rims"),
    (GWH_WORM,  GWH_NIGHT, False, "glow wild hollow: the glow-worm on the guild's board, lying on the night"),
    (PPD_INK,   PPD_NIGHT, False, "play pod: body text on the night"),
    (PPD_INK,   PPD_TRAY,  False, "play pod: each idea, the people and the buttons' words on a tray's panel"),
    (PPD_INK2,  PPD_NIGHT, False, "play pod: the intros, the credits, the eyebrow and the back link on the night"),
    (PPD_INK2,  PPD_TRAY,  False, "play pod: who shared an idea, and a film's line, on a tray's panel"),
    (PPD_YELLOW, PPD_NIGHT, False, "play pod: links, in the fluorescent yellow, on the night"),
    (PPD_YELLOW, PPD_TRAY, False, "play pod: a link on a panel, and a person's name"),
    (PPD_PINK,  PPD_NIGHT, False, "play pod: the glowing straw on the guild's board, lying on the night"),
    (LGH_INK,   LGH_GLASS, False, "looking-glass house: body text and headings on the silver"),
    (LGH_INK,   LGH_PANE,  False, "looking-glass house: the toys, the buttons and the square Alice is on, on a panel"),
    (LGH_INK,   LGH_CARD,  False, "looking-glass house: a pin's words, the book's verse and the writing glass's box, on a card"),
    (LGH_INK2,  LGH_GLASS, False, "looking-glass house: intros, the mirror writing under the name, the eyebrow, the credit and the cuts' provenance"),
    (LGH_INK2,  LGH_PANE,  False, "looking-glass house: the fine print under each toy, and a square's chapter"),
    (LGH_INK2,  LGH_CARD,  False, "looking-glass house: who said a pin, and where"),
    (LGH_LINK,  LGH_GLASS, False, "looking-glass house: links and the tagline on the silver"),
    (LGH_LINK,  LGH_PANE,  False, "looking-glass house: a link on a panel"),
    (LGH_RED,   LGH_GLASS, False, "looking-glass house: the red pawn on the guild's board, lying on the silver"),
    (RVD_INK,   RVD_DUSK,  False, "the road to rivendell: body text on the dusk"),
    (RVD_INK,   RVD_SLATE, False, "the road to rivendell: a place's words, the desk, a record and every name on the map, on a panel"),
    (RVD_INK2,  RVD_DUSK,  False, "the road to rivendell: the eyebrow, the fine print, the credits and the sign-off on the dusk"),
    (RVD_INK2,  RVD_SLATE, False, "the road to rivendell: the desk's labels and help, a land's name on the map and a record's fine print, on a panel"),
    (RVD_FALL,  RVD_DUSK,  False, "the road to rivendell: the name of the room and every heading, lit by the falls"),
    (RVD_FALL,  RVD_SLATE, False, "the road to rivendell: a place's name, a record's name and what the desk says back, on a panel"),
    (RVD_STAR,  RVD_DUSK,  False, "the road to rivendell: links and the desk's buttons on the dusk, and the pen nib on the guild's board"),
    (RVD_STAR,  RVD_SLATE, False, "the road to rivendell: a link on a panel, and Rivendell's own name on the map"),
    (RVD_PEN,   RVD_PAGE,  False, "the road to rivendell: the Tengwar on the leaf, each letter and what it says on the chart, and every place's name on the vellum map"),
    (RVD_RED,   RVD_PAGE,  False, "the road to rivendell: the lands' names, Rivendell's own and the compass's N, in red ink on the vellum map"),
    (MDW_SNOW,    MDW_NIGHT, False, "midwinter in the yurt: body text and the room's name on the night"),
    (MDW_INK2,    MDW_NIGHT, False, "midwinter in the yurt: the eyebrow, the season's line, what the buttons say back and the sign-off on the night"),
    (MDW_LANTERN, MDW_NIGHT, False, "midwinter in the yurt: links on the night, and the holly on the guild's board"),
    (MDW_SNOW,    MDW_DRIFT, False, "midwinter in the yurt: headings, paragraphs, quotations and a button's words on a drift"),
    (MDW_INK2,    MDW_DRIFT, False, "midwinter in the yurt: a quotation's source and a picture's credit on a drift"),
    (MDW_LANTERN, MDW_DRIFT, False, "midwinter in the yurt: a link and a pressed button on a drift"),
    (SPT_INK,     SPT_DEEP,  False, "space time: body text, the room's name, a quotation and a play button's words on the ground"),
    (SPT_INK2,    SPT_DEEP,  False, "space time: the eyebrow, a quotation's source, a playlist's fine print and the sign-off"),
    (SPT_NEAR,    SPT_DEEP,  False, "space time: links on the ground and in a sound bar, and the old photon on the guild's board"),
    (SPT_INK,     SPT_PANEL, False, "space time: paragraphs, headings and a bar's button on a card"),
    (SPT_INK2,    SPT_PANEL, False, "space time: a picture's credit, who found a line of research, and fine print on a card"),
    (SPT_NEAR,    SPT_PANEL, False, "space time: a link on a card"),
    (SPT_MID,     SPT_PANEL, False, "space time: the small headings on a card"),
    (CLA_PALE,    CLA_SKY,   False, "cloud atlas: the room's name, the lede, a quotation and a story's words on the bare sky and on a layer"),
    (CLA_PALE2,   CLA_SKY,   False, "cloud atlas: the eyebrow, a quotation's source, when a story is set, and a runtime in words on a play button"),
    (CLA_SUN,     CLA_SKY,   False, "cloud atlas: links on the sky, the sign-off's and the job marker's among them, and the line saying whose favourite novel it is"),
    (CLA_PALE,    CLA_SKY2,  False, "cloud atlas: a play button's words when it is hovered"),
    (CLA_PALE2,   CLA_SKY2,  False, "cloud atlas: a hovered play button's runtime in words"),
    (CLA_INK,     CLA_CLOUD, False, "cloud atlas: paragraphs and headings on a cloud"),
    (CLA_INK2,    CLA_CLOUD, False, "cloud atlas: a picture's credit, who a film is from, and fine print on a cloud"),
    (CLA_LINK,    CLA_CLOUD, False, "cloud atlas: a link on a cloud, and the focus ring there"),
    (CLA_CLOUD,   CLA_SKY,   False, "cloud atlas: the small cloud on the guild's board and on the room's floor, held as text is"),
    (LHD_INK,     LHD_ICE,   False, "the left hand of darkness: the room's name, the lede and a quotation on the ice, and every word on the light spot in the dark half"),
    (LHD_INK2,    LHD_ICE,   False, "the left hand of darkness: the eyebrow, a quotation's source and fine print on the ice and on the light spot"),
    (LHD_DEEP,    LHD_ICE,   False, "the left hand of darkness: a link on the ice and on the light spot, and the focus ring there"),
    (LHD_INK,     LHD_DRIFT, False, "the left hand of darkness: paragraphs and headings on a card in the light half"),
    (LHD_INK2,    LHD_DRIFT, False, "the left hand of darkness: fine print on a card in the light half"),
    (LHD_DEEP,    LHD_DRIFT, False, "the left hand of darkness: a link on a card in the light half"),
    (LHD_SNOW,    LHD_NIGHT, False, "the left hand of darkness: every word on the night, on the dark spot in the light half and on a play button, and the sledge on the guild's board and the room's floor"),
    (LHD_FROST,   LHD_NIGHT, False, "the left hand of darkness: a quotation's source and fine print on the night and the dark spot, and a runtime in words on a play button"),
    (LHD_STOVE,   LHD_NIGHT, False, "the left hand of darkness: links on the night and the dark spot, the sign-off's and the job marker's among them, and the lamp over the sledge"),
    (LHD_SNOW,    LHD_NIGHT2, False, "the left hand of darkness: paragraphs and headings on a card in the dark half"),
    (LHD_FROST,   LHD_NIGHT2, False, "the left hand of darkness: who a film is from, and fine print on a card in the dark half"),
    (LHD_STOVE,   LHD_NIGHT2, False, "the left hand of darkness: a link on a card in the dark half"),
    (CSG_INK,     CSG_CANVAS, False, "community showground: body text on the canvas, a board's lines and a pitch's name"),
    (CSG_INK2,    CSG_CANVAS, False, "community showground: the eyebrow, the note at the top and a pitch's second line"),
    (CSG_GRASS,   CSG_CANVAS, False, "community showground: links on the canvas, a board's among them, and the focus ring"),
    (CSG_POLE,    CSG_CANVAS, False, "community showground: the field's name on the canvas, a board's name, and the pennant on the guild's board"),
    (CSG_INK,     CSG_PAPER, False, "community showground: paragraphs on a card, in a stand and on a leaflet"),
    (CSG_INK2,    CSG_PAPER, False, "community showground: a leaflet's second line, a way out's second line and who has seen a stand"),
    (CSG_GRASS,   CSG_PAPER, False, "community showground: a link on a card, in a stand and on a leaflet"),
    (CSG_POLE,    CSG_PAPER, False, "community showground: headings on a card and the name of a part of a stand"),
    (CSG_CANVAS,  CSG_POLE,  False, "community showground: a table's name on its front rail"),
    (CSG_INK,     CSG_SHADE, False, "community showground: what a table says of itself, on the table's top"),
] + [
    pair for ink, hexv in CSG_STANDS.items() for pair in (
        (CSG_PAPER, hexv, False, f"community showground: a stand's name on its awning and a poster's words, printed in {ink}"),
        # Helen's rose pink (her ask, 2026-12-17) and six of the stands that came after it: gold measures under 4.5 on them, so their small print is the paper.
        (CSG_PAPER if ink in ("rose", "dawn", "jade", "chameleon", "laura", "tigger", "sensory", "spectrum") else CSG_GOLD, hexv, False, f"community showground: whose a stand is on its awning and the kind of thing a poster is for, on {ink}"),
    )
] + [
    (HZC_INK,     HZC_SNOW,  False, "horizons cafe: body text on the snow, a table's words and the sign-off"),
    (HZC_INK2,    HZC_SNOW,  False, "horizons cafe: the eyebrow, the note at the top, and a picture's credit on a table"),
    (HZC_PINE,    HZC_SNOW,  False, "horizons cafe: links on the snow, the sign-off's and the job marker's among them, and the focus ring"),
    (HZC_COFFEE,  HZC_SNOW,  False, "horizons cafe: the room's name on the snow, and the cup on the guild's board"),
    (HZC_INK,     HZC_PAPER, False, "horizons cafe: paragraphs on a card and a leaflet"),
    (HZC_INK2,    HZC_PAPER, False, "horizons cafe: a picture's credit, a leaflet's second line and a way out's second line on a card"),
    (HZC_PINE,    HZC_PAPER, False, "horizons cafe: a link on a card and a leaflet"),
    (HZC_COFFEE,  HZC_PAPER, False, "horizons cafe: headings and a window's name on a card"),
    (HZC_PAPER,   HZC_PINE,  False, "horizons cafe: a poster printed in pine, its name and its words"),
    (HZC_CREMA,   HZC_PINE,  False, "horizons cafe: the kind of thing a pine poster is for"),
    (HZC_PAPER,   HZC_COFFEE, False, "horizons cafe: a poster printed in coffee"),
    (HZC_CREMA,   HZC_COFFEE, False, "horizons cafe: the kind of thing a coffee poster is for"),
    (HZC_SNOW,    HZC_COFFEE, False, "horizons cafe: a table's name on its cloth"),
    (HZC_PAPER,   HZC_BOARD, False, "horizons cafe: a poster printed in felt green"),
    (HZC_SNOW,    HZC_BOARD, False, "horizons cafe: a display board's name and its lines on the felt"),
    (HZC_CREMA,   HZC_BOARD, False, "horizons cafe: a link on a display board, and the kind of thing a felt poster is for"),
    (STW_INK,     STW_SKY,   False, "the star window: body text, the room's name and the stars on the sky"),
    (STW_INK2,    STW_SKY,   False, "the star window: the eyebrow, the time, the hints, a star's name on the chart and the sign-off"),
    (STW_GOLD,    STW_SKY,   False, "the star window: links, a picked constellation's name on the chart, and the fallen star on the guild's board"),
    (STW_INK,     STW_PANEL, False, "the star window: paragraphs, the tales and a button's words on a panel"),
    (STW_INK2,    STW_PANEL, False, "the star window: a picture's credit and the fine print on a panel"),
    (STW_GOLD,    STW_PANEL, False, "the star window: a link, the tales' summary and a pressed button on a panel"),
    (KLD_INK,     KLD_VELVET, False, "the kaleidoscope: body text and the room's name on the velvet"),
    (KLD_INK2,    KLD_VELVET, False, "the kaleidoscope: the eyebrow, the labels, the hints, a picture's credit and the sign-off"),
    (KLD_BRASS,   KLD_VELVET, False, "the kaleidoscope: links on the velvet, and the glass bead on the guild's board"),
    (KLD_INK,     KLD_PANEL, False, "the kaleidoscope: a button's and a paint's words, and the credits card"),
    (KLD_INK2,    KLD_PANEL, False, "the kaleidoscope: small words on the credits card"),
    (KLD_BRASS,   KLD_PANEL, False, "the kaleidoscope: a pressed button and a link on the credits card"),
    (SGD_INK,   SGD_BRICK,   False, "the secret garden: body text and the room's name on the brick"),
    (SGD_INK_2, SGD_BRICK,   False, "the secret garden: the eyebrow, the labels, what the buttons say back and the sign-off on the brick"),
    (SGD_KEY,   SGD_BRICK,   False, "the secret garden: links on the brick, and the old key on the guild's board"),
    (SGD_INK,   SGD_BRICK_2, False, "the secret garden: a button's words, on the brick's darker course"),
    (SGD_KEY,   SGD_BRICK_2, False, "the secret garden: a pressed season's name on its button"),
    (SGD_DOOR_INK,   SGD_DOOR, False, "the secret garden: every heading, paragraph and quotation on the door's planks"),
    (SGD_DOOR_INK_2, SGD_DOOR, False, "the secret garden: a quotation's source and a picture's credit on the door's planks"),
    (SGD_RUST,  SGD_DOOR,    False, "the secret garden: a link on the door's planks"),
    (MND_INK,   MND_NIGHT,   False, "a midsummer night's dream: body text on the night"),
    (MND_INK_2, MND_NIGHT,   False, "a midsummer night's dream: the eyebrow, what the buttons say back and the sign-off on the night"),
    (MND_MOON,  MND_NIGHT,   False, "a midsummer night's dream: the room's name on the night"),
    (MND_GLOW,  MND_NIGHT,   False, "a midsummer night's dream: links on the night, and the acorn cup on the guild's board"),
    (MND_INK,   MND_BOWER,   False, "a midsummer night's dream: paragraphs and a button's words on a bower's panel"),
    (MND_INK_2, MND_BOWER,   False, "a midsummer night's dream: a quotation's source and a picture's credit on a panel"),
    (MND_MOON,  MND_BOWER,   False, "a midsummer night's dream: headings and Shakespeare's lines on a panel"),
    (MND_GLOW,  MND_BOWER,   False, "a midsummer night's dream: a link and a pressed button on a panel"),
    (AVL_INK,   AVL_MIST,    False, "avalon: body text and the room's name on the mist"),
    (AVL_INK_2, AVL_MIST,    False, "avalon: the eyebrow, what the buttons say back and the sign-off on the mist"),
    (AVL_APPLE, AVL_MIST,    False, "avalon: links on the mist, and the apple on the guild's board"),
    (AVL_INK,   AVL_ISLE,    False, "avalon: headings, paragraphs, quotations and a button's words on a card"),
    (AVL_INK_2, AVL_ISLE,    False, "avalon: a quotation's source and a picture's credit on a card"),
    (AVL_APPLE, AVL_ISLE,    False, "avalon: a link and a pressed button on a card"),
    # THE ARCADE (love.css §15). The first room lit by a screen.
    # Three grounds the room declares and two it composites, and every ink is
    # held against the composite as well as the flat colour, because the flat
    # colour is never what the type is on.
    (COIN,  CARPET, True,  "arcade: h1 in Press Start 2P, 21-52px"),
    (COIN,  SPILL,  True,  "arcade: h1 under the cabinet's own glow"),
    (TUBE,  CARPET, False, "arcade: the lede and every paragraph on the carpet"),
    (TUBE,  SPILL,  False, "arcade: the lede under the glow"),
    (MINT,  CARPET, False, "arcade: links, and the h3s in the plates"),
    (MINT,  SPILL,  False, "arcade: a link under the glow"),
    (TUBE2, CARPET, False, "arcade: the eyebrow and the cabinet's sub-line"),
    (TUBE2, SPILL,  False, "arcade: the eyebrow under the glow — the tightest pair in the room"),
    (ZAP,   CARPET, False, "arcade: h2 in the plates, 14px"),
    (TUBE,  CAB,    False, "arcade: plate body copy and the knob labels"),
    (TUBE2, CAB,    False, "arcade: the speed legend, 10px"),
    (ZAP,   CAB,    False, "arcade: the plates' headings"),
    (MINT,  CAB,    False, "arcade: links inside a plate, and the pad's arrows"),
    (COIN,  CAB,    False, "arcade: the mane count"),
    (MINT,  CRT,    False, "arcade: the screen's live region, 11px"),
    (MINT,  CRT_LIT, False, "arcade: the live region where a scanline lands under it"),
    (TUBE,  CRT_LIT, False, "arcade: the attract screen's copy on the lit stripe"),
    (COIN,  CRT_LIT, True,  "arcade: anything gold drawn on the playfield"),
    (CARPET, COIN,  True,  "arcade: INSERT COIN, dark on gold; and the cabinet marquee"),
    (CRT,   MINT,   False, "arcade: a pad arrow or a speed knob while it is pressed"),
    (CARPET, MINT,  False, "arcade: the take-your-Esmx plate's border and its dark type"),
    (CARPET, ZAP,   False, "arcade: SHAKE OUT THE MANE, dark on magenta"),

    # The eight quills, on both grounds the scanlines make. These are GRAPHICS
    # and WCAG 1.4.3 does not reach them -- 1.4.11 does, at 3:1, because a quill
    # you cannot pick out of the background is a control you cannot use. They are
    # held to 4.5 here anyway: every one of them clears it, so there is no reason
    # to write down a lower bar and later forget which one applied. Each also has
    # a NAME, said out loud on contact, so colour is never the only channel.
    ("#FF5A4E", CRT_LIT, False, "arcade: the coral quill"),
    ("#FF9B2F", CRT_LIT, False, "arcade: the tangerine quill"),
    ("#FFD93D", CRT_LIT, False, "arcade: the gold quill"),
    ("#5CE86B", CRT_LIT, False, "arcade: the lime quill"),
    ("#4BF0C6", CRT_LIT, False, "arcade: the mint quill"),
    ("#49D8FF", CRT_LIT, False, "arcade: the sky quill"),
    ("#B98BFF", CRT_LIT, False, "arcade: the violet quill"),
    ("#FF7AC8", CRT_LIT, False, "arcade: the rose quill"),
    ("#F26FA8", CRT_LIT, False, "arcade: Esmx's own pink, against the screen"),
    ("#6BD98F", CRT_LIT, False, "arcade: Esmx's snout and belly green"),
    # THE BAY (love.css §15, cabinet two). Everything is held against SHOAL_LIT,
    # the lightest of the four grounds this screen makes, as well as against the
    # flat colours. --pelt is the otter you steer, and it is held to the BODY
    # threshold rather than the 3:1 one that graphics get: a thing the player
    # drives is not decoration, and the first draft's #BE7F52 measured 2.72 on
    # the lit shoal, which is under even the graphics bar.
    (MINT,     BAY,       False, "bay: the live region under the screen"),
    (MINT,     SHOAL_LIT, False, "bay: anything mint drawn on the lit shoal"),
    (TUBE,     SHOAL_LIT, False, "bay: the attract screen's copy"),
    (TUBE2,    SHOAL_LIT, False, "bay: the attract screen's small print"),
    (COIN,     SHOAL_LIT, True,  "bay: anything gold on the water"),
    (PELT,     BAY_LIT,   False, "bay: the otter you steer, on the deep"),
    (PELT,     SHOAL_LIT, False, "bay: the otter you steer, on the lit shoal"),
    (WHISKERS, BAY_LIT,   False, "bay: the otter's muzzle, belly and paws"),
    (WHISKERS, SHOAL_LIT, False, "bay: the otter's muzzle on the lit shoal"),
    (KELP,     BAY_LIT,   False, "bay: the kelp stipes, which are also where you stay put"),
    (KELP,     SHOAL_LIT, False, "bay: kelp at the surface"),
    (KELP2,    BAY_LIT,   False, "bay: the kelp blades and the waterline"),
    (KELP2,    SHOAL_LIT, False, "bay: the waterline against the shoal"),
    (FISHY,    BAY_LIT,   False, "bay: a fish at feeding time"),
    (FISHY,    SHOAL_LIT, False, "bay: a fish near the surface"),
    (COBBLE,   BAY_LIT,   False, "bay: a stone on the bed, and the one on the otter's chest"),
    (SHELLY,   BAY_LIT,   False, "bay: the clam"),
    (URCHIN,   BAY_LIT,   False, "bay: the urchin"),
    (COBBLE,   BAY,       False, "bay: the seabed's edge against the water — the bed's own\n     fill measured 1.10 there, so the boundary is carried by this line instead"),
    (COBBLE,   "#04161D", False, "bay: the seabed's edge against the bed below it"),
    # THE SHORE (love.css §15, the pebbling cabinet). The outline against each
    # ground, then each fill against the outline. Nothing here is checked fill
    # against ground, and the reason is written above: on a pale beach that
    # measurement answers the wrong question.
    (PEN_DARK, SKY,     False, "shore: every outline against the sky, and the attract copy"),
    (PEN_DARK, SEA,     False, "shore: every outline against the band of sea"),
    (PEN_DARK, SHINGLE, False, "shore: every outline against the shingle — where the pebbles are"),
    (PEN_LIGHT, PEN_DARK, False, "shore: the penguin's front, inside its outline"),
    (BEAK,      PEN_DARK, False, "shore: beak and feet, inside the outline"),
    (PEB_GREY,  PEN_DARK, False, "shore: the smooth grey pebble"),
    (PEB_WHITE, PEN_DARK, False, "shore: the pale round pebble"),
    (PEB_GLASS, PEN_DARK, False, "shore: the piece of sea glass"),
    (PEB_SPECK, PEN_DARK, False, "shore: the speckled stone"),
    (PEB_FEATHER, PEN_DARK, False, "shore: the feather — the tightest fill in this cabinet"),
    (PEB_SHELL, PEN_DARK, False, "shore: the broken shell"),
    (NEST,      PEN_DARK, False, "shore: a nest"),
    (SKY,       PEN_DARK, False, "shore: START, pale on the dark plate — this screen inverts the coin"),

    # THE LATIBULUM (love.css §16). THE ONLY ROOM ON THE STREET THAT READS DARK
    # ON LIGHT FOR MOST OF ITS WORDS, which is the structural thing keeping a
    # warm brown burrow from being a second Faery Yurt -- so it has two sets of
    # pairs rather than one. On the earth: oat and lamp against the loam and
    # against the lamp pool it composites to. On the wall: umber against both
    # ends of the plaster gradient and both ends of a shelf tile on top of it.
    #
    # THE LINK COLOUR WAS DECIDED HERE RATHER THAN BY EYE. The door's own green,
    # #3C6B4C, measured 4.41 on the plaster and 3.66 where the lamp does not
    # reach -- a room whose links were the colour of its front door, failing on
    # the ground it spends the most words on. It is #2F5A3C now, which clears
    # both, and the door stays the lighter green because a door is a graphic.
    (OAT,     LOAM,      False, "latibulum: body copy on the earth"),
    (OAT,     LAMPLIT,   False, "latibulum: body copy inside the lamp pool"),
    (OAT,     BURROW,    False, "latibulum: copy on the hollow behind the round door"),
    (OAT_2,   LOAM,      False, "latibulum: the eyebrow, the lede, the scrawl, the trail line"),
    (OAT_2,   LAMPLIT,   False, "latibulum: the lede under the lamp — the tightest pair on the earth"),
    (LAMP,    LOAM,      False, "latibulum: every link on the earth, and the tagline"),
    (LAMP,    LAMPLIT,   False, "latibulum: a link under the lamp"),
    (LAMP,    BURROW,    False, "latibulum: the rule markers down the left of the house rules"),
    (UMBER,   PLASTER,   False, "latibulum: body copy on the lit wall"),
    (UMBER,   PLASTER_2, False, "latibulum: body copy where the wall falls into shadow"),
    (UMBER,   TILE,      False, "latibulum: a shelf tile's name, on the lit end of the wall"),
    (UMBER,   TILE_2,    False, "latibulum: a shelf tile's name, on the shaded end"),
    (UMBER_2, PLASTER,   False, "latibulum: the small print on the wall, and the RUNS line"),
    (UMBER_2, PLASTER_2, False, "latibulum: the same, in the shadow"),
    (UMBER_2, TILE,      False, "latibulum: a shelf tile's line of copy"),
    (UMBER_2, TILE_2,    False, "latibulum: a shelf tile's copy on the shaded end — and its icon,\n     which is a graphic held to the body threshold because a suggestion you\n     cannot make out is a suggestion that is not being offered"),
    (DOOR_G,  PLASTER,   False, "latibulum: a link on the wall"),
    (DOOR_G,  PLASTER_2, False, "latibulum: a link on the shaded wall"),
    (DOOR_G,  TILE,      False, "latibulum: a link inside a shelf tile"),
    (DOOR_G,  TILE_2,    False, "latibulum: a link inside a shelf tile, shaded"),
    (RUST,    PLASTER,   False, "latibulum: a link on the wall while you are on it"),
    (RUST,    PLASTER_2, False, "latibulum: the same, shaded"),
    (OAT,     RECESS,    False, "latibulum: the label inside the wireless and the television"),
    (LAMP,    RECESS,    False, "latibulum: TURN IT ON, SWITCH IT ON"),
    (OAT,     BEAM,      False, "latibulum: anything set on the bare wood of a case"),
    (PLASTER, DOOR_G,    False, "latibulum: the round door's planking against its own green"),
    #
    # THE BRASS IS HELD TO 3:1 AND THE REST OF THE CABINET IS NOT, on purpose.
    # A knob, a doorknob and an aerial are the parts somebody has to pick out of
    # a drawing, so they get the graphics bar -- and the first brass, #C28F3C,
    # measured 1.93 against the lightest of the three woods behind it. It is
    # #E3BB6A now and clears all three. The case, the grille cloth and the
    # recess around the screen are NOT listed: they are decoration around a
    # control that identifies itself, because the thing you press is a <button>
    # with its own border and its own label, and that label is measured above.
    (BRASS,   WOOD_1,    True,  "latibulum: a knob on the lightest of the case's three woods"),
    (BRASS,   BEAM,      True,  "latibulum: a knob on the middle of the case"),
    (BRASS,   WOOD_3,    True,  "latibulum: a knob at the dark foot of the case"),
    (BRASS,   DOOR_G,    True,  "latibulum: the doorknob, in the middle of the round door"),
    (BRASS,   LOAM,      True,  "latibulum: the television's aerial, against the earth"),
    (SCALE,   WOOD_1,    True,  "latibulum: the tuning strip against the wood it is set into"),
    (RUST,    PLASTER_2, True,  "latibulum: the needle on the tuning strip"),
    #
    # THE JUNGLE ROOM (love.css §17). EVERY INK IS HELD AGAINST THE LIGHT AS
    # WELL AS AGAINST THE DARK, which in this room is not a formality: the
    # shafts are the reason the place looks like a rainforest, they land
    # wherever they land, and a word that only clears on the unlit ground is a
    # word somebody reads in the one spot where it fails.
    (DAYLIGHT,  CANOPY,     False, "jungle: body copy on the forest floor"),
    (DAYLIGHT,  SHAFT,      False, "jungle: body copy inside a shaft of light"),
    (DAYLIGHT,  UNDERSTORY, False, "jungle: a cam's note, and every word on a buttress panel"),
    (DAYLIGHT,  SHAFT_2,    False, "jungle: the same, with the light on it"),
    (DAYLIGHT,  APERTURE,   False, "jungle: the label inside an unopened screen"),
    (SAP,       CANOPY,     False, "jungle: the lede, the trail line, the credits"),
    (SAP,       SHAFT,      False, "jungle: the lede under the light — the tightest pair on the floor"),
    (SAP,       UNDERSTORY, False, "jungle: whose camera it is, under each cam's note"),
    (SAP,       SHAFT_2,    False, "jungle: the same, lit"),
    (SUN,       CANOPY,     False, "jungle: LIVE, and the gallery headings"),
    (SUN,       SHAFT,      False, "jungle: LIVE with the light on it"),
    (SUN,       UNDERSTORY, False, "jungle: LIVE on a cam, and OPEN THE LEAVES on a screen"),
    (SUN,       SHAFT_2,    False, "jungle: the same, lit"),
    (SUN,       APERTURE,   False, "jungle: OPEN THE LEAVES, inside the dark of the screen"),
    (SAP,       APERTURE,   False, "jungle: why a cam opens off site, inside its own dark"),
    (SUN,       LITTER,     False, "jungle: anything set on the leaf litter at the foot"),
    (HELICONIA, CANOPY,     False, "jungle: every link on the forest floor, and the tagline"),
    (HELICONIA, SHAFT,      False, "jungle: a link under the light"),
    (HELICONIA, UNDERSTORY, False, "jungle: a link inside a buttress panel or a cam"),
    (HELICONIA, SHAFT_2,    False, "jungle: the same, lit"),
    (ORCHID,    CANOPY,     False, "jungle: the eyebrow over the room's name"),
    (ORCHID,    SHAFT,      False, "jungle: the eyebrow, which sits directly under the canopy's own opening"),
    #
    # THE FOUR GRAPHICS, at the 3:1 bar. The dot beside LIVE and the leaf on a
    # gallery heading are the two things here that are drawn rather than
    # written, and both are carrying meaning -- the dot says the thing does not
    # end and the leaf says a new group has started -- so neither is allowed to
    # be a smudge. Neither is the ONLY channel for what it says: the word LIVE
    # is beside the dot and the group's name is beside the leaf, because colour
    # and shape are never the only channel on this street.
    (HELICONIA, UNDERSTORY, True,  "jungle: the dot beside the word LIVE"),
    (PALM,      CANOPY,     True,  "jungle: the leaf on a gallery heading, and a house-rule marker"),
    (PALM,      SHAFT,      True,  "jungle: the same leaf with the light on it"),
    (PALM,      UNDERSTORY, True,  "jungle: a house-rule marker, inside a buttress panel"),
    (PALM,      SHAFT_2,    True,  "jungle: the same marker with the light on it"),
    (PALM,      APERTURE,   True,  "jungle: the dashed border round a cam that opens off site"),
    (CANOPY_LEAF, CANOPY,   True,  "jungle: the lightest leaf in the canopy band, against the sky behind it"),
    #
    # THE DEN (love.css §18). Two grounds that have nothing to do with each
    # other: the panelled wall, which is where the room talks, and the carpet,
    # which is where the records are. Every ink on the wall is held against the
    # lamp pool as well as against the flat panelling, the same rule the burrow
    # and the chapel are held to.
    (COCONUT, PANEL,       False, "den: body copy on the panelling"),
    (COCONUT, LAMPLIT_DEN, False, "den: body copy inside the lamp pool"),
    (COCONUT, TEAK,        False, "den: anything set on the bare wood of a frame"),
    (RATTAN,  PANEL,       False, "den: the lede, the trail line, the credits"),
    (RATTAN,  LAMPLIT_DEN, False, "den: the lede under the lamp — the tightest pair on the wall"),
    (TIKI,    PANEL,       False, "den: every link on the panelling, and the session headings"),
    (TIKI,    LAMPLIT_DEN, False, "den: a link under the lamp"),
    (TIKI,    TEAK,        False, "den: DROP THE NEEDLE, on the console top"),
    (JADE,    PANEL,       False, "den: the eyebrow over the room's name"),
    (JADE,    LAMPLIT_DEN, False, "den: the same, lit"),
    (RUM,     PANEL,       False, "den: the tagline"),
    (RUM,     LAMPLIT_DEN, False, "den: the tagline where the lamp reaches it"),
    #
    # AND THE CARPET, which is the inversion. Nothing else on this street sets
    # dark type on a saturated green, and the gradient means there are two of
    # it — the DARKER end decides, the same way the burrow's plaster works and
    # the opposite of everywhere else here.
    (COCOA,   SHAG,        False, "den: a session heading, set straight onto the carpet"),
    (COCOA,   SHAG_2,      False, "den: the same at the shaded end of the carpet"),
    (COCOA_2, SHAG,        False, "den: the session dates and the line under them, on the carpet"),
    (COCOA_2, SHAG_2,      False, "den: the same, shaded — the tightest pair on the green"),
    (COCOA,   CUT,         False, "den: a song title, on the pane laid over the carpet"),
    (COCOA,   CUT_2,       False, "den: the same, on the shaded end"),
    (COCOA_2, CUT,         False, "den: who wrote it, what night it was cut, how long it runs"),
    (COCOA_2, CUT_2,       False, "den: the same, shaded"),
    (TEAK,    CUT,         False, "den: the track number on a cut"),
    (TEAK,    CUT_2,       False, "den: the same, shaded"),
    (TEAK,    SHAG,        True,  "den: the frame around a cut, against the carpet behind it"),
    #
    # THE FOUR GRAPHICS, at the 3:1 bar. The carpet has to be tellable from the
    # panelling or the room has no floor; the fieldstone and the water are the
    # two halves of the drawing on the north wall; and the notch beside a house
    # rule is this room's bullet, carrying "a new one starts here" the way the
    # Jungle Room's leaf does.
    (SHAG,    PANEL,       True,  "den: the carpet against the panelling it is laid on"),
    (STONE,   PANEL,       True,  "den: the cut fieldstone of the waterfall wall"),
    (JADE,    "#2B1709",   True,  "den: the water falling down it"),
    (JADE,    PANEL,       True,  "den: the notch beside a house rule"),

    # THE PEBBLE BOARD (love.css §21). TWO PALETTES, AND THE SEAM IS THE OBJECT:
    # the street's night outside the glass and NORAH HOBBS'S PAPER inside it. Her
    # values arrived unmeasured by us and every one of them clears the body
    # threshold, which is worth writing down rather than quietly relying on --
    # the last design that came in from outside this repo had five labels on one
    # failing grey. Nothing reads directly on the cork; the cards are opaque, so
    # the cork is in ORNAMENT with its measurement.
    (PBINK,      PBCARD,       False, "board: every card's title, and the cover"),
    (PBINK,      PBPAPER,      False, "board: ink on the paper ground"),
    (PBINK,      PBPAPER_DEEP, False, "board: ink on the deeper paper"),
    (PBSOFT,     PBCARD,       False, "board: credits, notes and the read-more summaries"),
    (PBSOFT,     PBPAPER,      False, "board: the same on paper"),
    (PBSOFT,     PBPAPER_DEEP, False, "board: the same on the deeper paper"),
    # 4.41, AND LEFT AS NORAH SET IT. The cover slug is 18px Gloria Hallelujah,
    # which is large text by WCAG and wants 3:1; it clears that by half again.
    # Nudging it darker to win the body threshold would be tidying a
    # contributor's design for a bar it was never held to -- the opposite of the
    # one colour of Helen's this repo did change, which failed outright at 4.30
    # and below on three grounds with body copy on them.
    (PBGOLD,     PBGOLD_BG,    True,  "board: the cover slug, 18px — 4.41, large-text bar"),
    (PBPLATE_INK, PBPLATE,     False, "board: the engraved plate on the frame"),
    (PBCHALK,    PBNIGHT,      False, "board: the backlink and the rack, on the street ground"),
    (PBCHALK,    PBFRAME,      False, "board: the same where the rack overlaps the frame"),
    (PBLAMP,     PBNIGHT,      False, "board: the rack's heading and its links"),
    (PBINK,      "#C9A6A0",    False, "board: the Songs tab on its tape"),
    (PBINK,      "#A9B18C",    False, "board: the Things We Read tab"),
    (PBINK,      "#D7B67E",    False, "board: the Art tab"),
    (PBINK,      "#E0C15A",    False, "board: the Just for Laughs tab"),
    (PBINK,      "#9FA8C0",    False, "board: the Moments tab"),
    (PBINK,      "#C68B5C",    False, "board: the Notes About Each Other tab"),
    (PBINK,      "#D4AF37",    False, "board: the Seen & Celebrated tab"),
    (PBPAPER,    PBCORK,       False, "board: the contents list, which is the one run of\n     type that sits straight on the cork rather than on a card"),
    # The memorial is the one dark thing on the paper and Norah set it that way.
    (PBMEM_INK,    PBMEM_CARD, False, "board: the Om Malik tribute's text"),
    (PBMEM_HEAD,   PBMEM_CARD, False, "board: his name"),
    (PBMEM_CREDIT, PBMEM_CARD, False, "board: who shared it and why"),
    (PBMEM_GOLD,   PBMEM_CARD, False, "board: the 'in memory' kicker"),
    (PBMEM_LINK,   PBMEM_CARD, False, "board: the link to the full tribute"),
    # The memorial's ground was in ORNAMENT as carrying no type of its own, and
    # then the lightbox put a Close button on it. Moved rather than left with a
    # note that had stopped being true -- that list is the record of what was
    # looked at, so a stale entry in it is worse than no entry.
    (PBMEM_INK,    PBMEM,      False, "board: the lightbox's Close button"),
    (PBMEM_CREDIT, PBMEM,      False, "board: its outline, at the body threshold because a\n     control you cannot find is a control that is not offered"),
    (PBMEM_INK,    PBMEM_CARD, False, "board: the lightbox's description, on the same ground"),
    # ── The Mopery (§22) ──────────────────────────────────────────────────
    (MOP_BONE, MOP_NIGHT, False, "mopery: body copy on the room"),
    (MOP_BONE, MOP_STONE, False, "mopery: body copy on a case panel, a poem box, a record"),
    (MOP_BONE, MOP_SHELF, False, "mopery: a note on the shelf board"),
    (MOP_BONE, MOP_DEEP,  False, "mopery: the screen surround and the manuscript door"),
    (MOP_DIM,  MOP_NIGHT, False, "mopery: the shop's eyebrow and the quiet lines"),
    (MOP_DIM,  MOP_STONE, False, "mopery: a shelf card's subtitle, a record's byline"),
    (MOP_DIM,  MOP_SHELF, False, "mopery: a runtime beside a cut"),
    (MOP_DIM,  MOP_DEEP,  False, "mopery: the parlour's small print"),
    (MOP_GILT, MOP_NIGHT, False, "mopery: links, the shop sign, every h2"),
    (MOP_GILT, MOP_STONE, False, "mopery: a shelf card, a record's title, the way-in headings"),
    (MOP_GILT, MOP_SHELF, False, "mopery: the selected cut's rule and label"),
    (MOP_GILT, MOP_DEEP,  False, "mopery: the play button and the door out"),
    (MOP_FLAME, MOP_NIGHT, False, "mopery: the shelf-talker where it sits on the room"),
    (MOP_FLAME, MOP_STONE, False, "mopery: the shelf-talker inside a record"),
    # NINE SPINES, EACH WITH THE INK IT ACTUALLY CARRIES. A spine is a coloured
    # block with a title set down it; there is no shared rule, so every one is
    # its own pair and make-mopery.py refuses a spine colour love.css has no
    # rule for -- an unstyled spine is invisible rather than wrong.
    (MOP_BONE, MOP_OXBLOOD,  False, "mopery: The Secret History's spine"),
    (MOP_DEEP, MOP_SUGAR,    False, "mopery: Bunny's spine"),
    (MOP_BONE, MOP_INKSPINE, False, "mopery: The Atlas Six's spine"),
    (MOP_BONE, MOP_GRAPHITE, False, "mopery: A Deadly Education's spine"),
    (MOP_BONE, MOP_TAR,      False, "mopery: Nocticadia's spine"),
    (MOP_BONE, MOP_WINE,     False, "mopery: Gothikana's spine"),
    (MOP_DEEP, MOP_VELLUM,   False, "mopery: A Discovery of Witches' spine"),
    (MOP_DEEP, MOP_DUST,     False, "mopery: The Historian's spine"),
    (MOP_BONE, MOP_MOSS,     False, "mopery: Dionysus in Wisconsin's spine"),

    # ── The Oracle Deck (§23) ─────────────────────────────────────────────
    (ORC_CUT,   ORC_SLATE, False, "oracle: a card's note and the page's body copy"),
    (ORC_CUT,   ORC_DEEP,  False, "oracle: the draw table's heading and its lede"),
    (ORC_DIM,   ORC_SLATE, False, "oracle: the plate's credit line under every card"),
    (ORC_DIM,   ORC_DEEP,  False, "oracle: the empty-slot line and the live region"),
    (ORC_RED,   ORC_SLATE, False, "oracle: the question on every card"),
    (ORC_RED,   ORC_DEEP,  False, "oracle: the question on a drawn card"),
    (ORC_BRASS, ORC_SLATE, False, "oracle: links in a plate's credit"),
    (ORC_BRASS, ORC_DEEP,  False, "oracle: the draw button and the put-it-back button"),

    # ── The Doomscroll (§24) ──────────────────────────────────────────────
    (DSC_INK,   DSC_PAPER,  False, "doomscroll: the masthead, every headline, every poem"),
    (DSC_INK,   DSC_PAPER2, False, "doomscroll: a headline over the shaded edge of the roll"),
    (DSC_INK2,  DSC_PAPER,  False, "doomscroll: the standfirst, the notes, the provenance"),
    (DSC_INK2,  DSC_PAPER2, False, "doomscroll: the same, at the curled edges"),
    (DSC_RED,   DSC_PAPER,  False, "doomscroll: the dateline over every item"),
    (DSC_RED,   DSC_PAPER2, False, "doomscroll: a dateline at the edge of the roll"),
    (DSC_PAPER, DSC_DESK,   False, "doomscroll: the backlinks and the footer, on the desk"),
    (DSC_BONE,  DSC_DESK,   False, "doomscroll: the dial's own copy, off the paper"),

    # ── Swaying Sweetgrass (§25) ──────────────────────────────────────────
    # THE LIGHT IS BEHIND THE GRASS, so this room's risk is the opposite of the
    # Hermitage's next door: everything is pale on a dark ground again, and the
    # thing to watch is the two GREENS, because a green that reads as a plant
    # from across the room is a green that stops reading as a word up close.
    # --sedge carries the small print and is measured as type; --stem carries
    # nothing and is in ORNAMENT with what it came out at, which is the Jungle
    # Room's canopy rule -- WCAG does not reach a drawn blade, and a meadow you
    # cannot pick one blade out of is not a meadow.
    #
    # SUNWASH IS NOBODY'S CHOICE. The room lays a 10% gold wash over the ground
    # from the top right, which is the last of the light coming over the
    # horizon, and that -- not the flat soil -- is what the type at the top of
    # the page actually sits on. Same rule as the Chappell's rose window, the
    # burrow's lamp pool and the cave's even light: the flat colour is never the
    # whole story, so every ink is held against both.
    (SWG_STRAW,  SWG_SOIL,    False, "sweetgrass: body copy, the lede, the spec list"),
    (SWG_STRAW,  SWG_WASH, False, "sweetgrass: the same, up where the light is"),
    (SWG_STRAW,  SWG_SHADE,   False, "sweetgrass: body copy inside a sheltered plot"),
    (SWG_GLOW,   SWG_SOIL,    True,  "sweetgrass: h1, every h2, and the passages from the book"),
    (SWG_GLOW,   SWG_WASH, True,  "sweetgrass: the h1, which is at the top where the wash is"),
    (SWG_GLOW,   SWG_SHADE,   True,  "sweetgrass: a plot's own heading"),
    (SWG_SEED,   SWG_SOIL,    False, "sweetgrass: every link, and every press-to-play label"),
    (SWG_SEED,   SWG_WASH, False, "sweetgrass: the same, near the top of the page"),
    (SWG_SEED,   SWG_SHADE,   False, "sweetgrass: links inside a plot"),
    (SWG_AWN,    SWG_SOIL,    False, "sweetgrass: the trailmark, the notes under each recording"),
    (SWG_AWN,    SWG_WASH, False, "sweetgrass: the trailmark, which sits under the wash"),
    (SWG_AWN,    SWG_SHADE,   False, "sweetgrass: a plot's body copy"),
    (SWG_SEDGE,  SWG_SOIL,    False, "sweetgrass: who published a recording, the runtimes, the "
                             "strand numbers, the caption under Ryan's video"),
    (SWG_SEDGE,  SWG_WASH, False, "sweetgrass: the same near the top"),
    (SWG_SEDGE,  SWG_SHADE,   False, "sweetgrass: the fire's channel line and the caption under "
                             "its plate, inside its plot (5.49)"),
    (SWG_BAND,   SWG_SOIL,    False, "sweetgrass: the roots line at the foot of the braid"),
    (SWG_BAND,   SWG_WASH, False, "sweetgrass: the same, if the page is short"),

    # ── The Adventurer's Guild (§26) ──────────────────────────────────────
    # Alternating rows mean either ink can land on either paper, so both are
    # held against both rather than against whichever one they were designed on.
    # --gu-rule is the hairline and carries no text; it is in ORNAMENT with what
    # it measures, because a printed rule that cleared 4.5 would be a bar.
    (GU_INK,    GU_PAPER,  False, "guild: body copy, the lede, every job's posting"),
    (GU_INK,    GU_PAPER2, False, "guild: the same, in an alternating row and on the counter"),
    (GU_INK2,   GU_PAPER,  False, "guild: the docket line, how long a job takes, the inn note"),
    (GU_INK2,   GU_PAPER2, False, "guild: the class's 'on the street' line in a shaded row"),
    (GU_FILE,   GU_PAPER,  False, "guild: every link, the hint summaries, the class numeral"),
    (GU_FILE,   GU_PAPER2, False, "guild: the same, in an alternating row"),
    (GU_STAMP,  GU_PAPER,  False, "guild: the DONE stamp, and the storage warning"),
    (GU_STAMP,  GU_PAPER2, False, "guild: the DONE stamp on an alternating row"),
    (GU_PAPER,  GU_INK,    False, "guild: the hand-it-in button, reversed out of the ink"),
    (GU_INK,    GU_PAPER,  True,  "guild: h1 and the job titles, in Rye"),
    (GU_INK2,   GU_PAPER,  False, "street: the guild's door blurb"),
    (GU_FILE,   GU_PAPER,  False, "street: the guild's door knock"),

    # ── The Feed (§27) ────────────────────────────────────────────────────
    # FOUR GROUNDS, because this room has four and type lands on all of them:
    # the hall, the wash the boards throw on its floor, a board's carcass and
    # a flap's own face. Every ink is held against every ground it is actually
    # on rather than against the one it was designed on.
    (FD_LAMP,   FD_HALL,   False, "feed: the lede and the body of every bay"),
    (FD_LAMP,   FD_POOL,   False, "feed: the same, under the pool of board light"),
    (FD_DIM,    FD_HALL,   False, "feed: the eyebrow, the where line, both generated lines"),
    (FD_DIM,    FD_POOL,   False, "feed: the same, under the pool"),
    (FD_AMBER,  FD_HALL,   False, "feed: the tagline and every h2"),
    (FD_AMBER,  FD_POOL,   False, "feed: the same, under the pool"),
    (FD_SIGNAL, FD_HALL,   False, "feed: every link in the room's prose, and the backlink"),
    (FD_SIGNAL, FD_POOL,   False, "feed: the same, under the pool"),
    (FD_LAMP,   FD_HALL,   True,  "feed: h1 'The Feed' in Michroma"),
    (FD_LAMP,   FD_ENAMEL, False, "feed: each board's nameboard, and the quest panel's copy"),
    (FD_DIM,    FD_ENAMEL, False, "feed: a wire's note, its second-feed line, both halves of the plate"),
    (FD_AMBER,  FD_ENAMEL, False, "feed: the minute a wire was read, on the plate"),
    (FD_SIGNAL, FD_ENAMEL, False, "feed: the feed link on every plate"),
    (FD_LAMP,   FD_FLAP,   False, "feed: every destination on every row"),
    (FD_AMBER,  FD_FLAP,   False, "feed: every date column"),
    # THE GIRDER IS AN OBJECT'S OUTLINE, the Hermitage's chairs rule: a board
    # you cannot pick out of the hall is not a board, so the edge is measured
    # against every ground it runs against and held to the graphics bar. It was
    # #2A3034 first and measured 1.02 on the pool -- the board's own edge gone
    # exactly where the light was brightest, which is the one place nobody
    # would have thought to look.
    (FD_GIRDER, FD_HALL,   True,  "feed: a board's frame and legs, against the hall"),
    (FD_GIRDER, FD_POOL,   True,  "feed: the same, standing in the pool of its own light"),
    (FD_GIRDER, FD_ENAMEL, True,  "feed: the rules inside a board, on the carcass"),
    (FD_GIRDER, FD_FLAP,   True,  "feed: a row's underline against the flap it is on"),
    (FD_LAMP,   FD_ENAMEL, False, "street: the feed's door name in Michroma"),
    (FD_DIM,    FD_ENAMEL, False, "street: the feed's door blurb"),
    (FD_SIGNAL, FD_ENAMEL, False, "street: the feed's door knock"),

    # ── THE JOB MARKERS, ONE PER ROOM (§4 + every room) ───────────────────
    # WCAG 1.4.3 does not reach a drawing, and these are held to the body
    # threshold anyway -- the Jungle Room's quills rule: a marker you cannot
    # pick out of the floor is a CONTROL you cannot use, and nobody should have
    # to remember afterwards which bar applied. Each one is its own object in
    # its own room's colours, so there is one line here per room and no shared
    # value to check once and assume.
    #
    # THE PLAYHOUSE IS THE ONE THAT LOST AN ARGUMENT TO ITS OWN FLOOR. That
    # room reaches for yellow for everything, and yellow on its blue measures
    # 3.88. The block is white, which is 5.08 and is also what that room already
    # sets its body copy in; the near-black outline round it is the room's own
    # 5px edge and is ornament on top of a fill that already passes.
    (CHALK,     INK,       False, "marker: the chalk mark on the street's kerb"),
    ("#2b0a1c", HOT,       False, "marker: the sequin on the pony's dancefloor"),
    (LEAF,      NAVE,      False, "marker: the rhinestone on the chapel floor"),
    (PASTE,     BRICK,     False, "marker: the safety pin on the club's wall"),
    (INK,       PAPER,     False, "marker: the staple on the zine table, and the clip on issue two"),
    (CYAN,      INK,       False, "marker: the detector in the quantum room's fringes"),
    (GREEN,     INK,       False, "marker: the peeling sticker in Enid's room"),
    ("#ffffff", BLUE,      False, "marker: the wooden block on the Playhouse floor"),
    (COIN,      CARPET,    False, "marker: the token on the arcade carpet, and the quill by the cabinet"),
    (SHELLY,    CARPET,    False, "marker: the clam shell at the otter cabinet"),
    (COBBLE,    CARPET,    False, "marker: the pebble at the pebbling cabinet"),
    (UMBER,     PLASTER,   False, "marker: the key on its hook in the burrow"),
    (SAP,       CANOPY,    False, "marker: the fallen leaf in the Jungle Room"),
    (RATTAN,    PANEL,     False, "marker: the spindle adapter on the den floor"),
    (MOP_BONE,  MOP_STONE, False, "marker: the library card in the Mopery"),
    (ORC_BRASS, ORC_SLATE, False, "marker: the lozenge cut from the oracle's rule"),
    (DSC_INK2,  DSC_PAPER, False, "marker: the foxing on the doomscroll's roll"),
    (YELLOW,    INK,       False, "marker: the keys in Your Room's door, and the colophon in the liner notes"),
    ("#2B2621", "#EDE3CC", False, "marker: the bulldog clip on the Pebble Board"),
    (BONE,      DUSK,      False, "marker: the tent peg in the campground"),
    (TALLOW2,   CANVAS,    False, "marker: the candle stub on the Faery Yurt's windowsill"),
    (SWG_GLOW,  SWG_SOIL,  False, "marker: the firefly in the meadow grass"),
    (FURROW,    NOON,      False, "marker: the sunflower head at the hermitage"),
    (FD_AMBER,  FD_HALL,   False, "marker: the flap on the floor of The Feed's concourse"),
    (FD_AMBER,  FD_POOL,   False, "marker: the same, where the board light reaches the floor"),

    # ── The Zibaldone (§29) ─────────────────────────────────────────────────
    # TWO PAPERS AND EVERY INK AGAINST BOTH. The page is the lighter one and a
    # leaf pasted onto it is the darker, so the leaf is the test that matters
    # and every ink is held to it. The desk is the room's second ground and it
    # carries exactly two things -- the way back to the street and the line
    # under it -- which is a decision made HERE rather than inherited, because
    # this is a pale room on a near-black street and the base stylesheet's link
    # pink would arrive at about 2.4. That is the hole The Doomscroll left and
    # the Playhouse had been carrying since it opened.
    (ZB_OAK,     ZB_LAID,   True,  "zibaldone: h1 in EB Garamond, 44-78px, and every h2"),
    # THE SIGN-OFF STANDS ON THE DESK, NOT ON A SHEET: it is in <body> after
    # <main>, and the room's ink and rubric were chosen for paper -- 1.07 and
    # 1.74 on the desk, the only room where the shared line failed. The paper's
    # own colours carry it there instead, measured against the desk's lighter end.
    (ZB_LAID2,   ZB_DESK2,  False, "zibaldone: the sign-off line on the desk"),
    (ZB_LAID,    ZB_DESK2,  False, "zibaldone: the sign-off's links on the desk, underlined"),
    (ZB_OAK,     ZB_LAID,   False, "zibaldone: body copy, the rules list, every slip label"),
    (ZB_OAK,     ZB_LAID2,  False, "zibaldone: a quotation written in oak, a bold run in a citation"),
    (ZB_IRON,    ZB_LAID,   False, "zibaldone: body copy on a page where iron is the ink"),
    (ZB_IRON,    ZB_LAID2,  False, "zibaldone: a quotation written in iron gall"),
    (ZB_ANILINE, ZB_LAID,   False, "zibaldone: a link being hovered, and the slip's extra-field rule"),
    (ZB_ANILINE, ZB_LAID2,  False, "zibaldone: a quotation written in aniline violet"),
    (ZB_RUBRIC,  ZB_LAID,   False, "zibaldone: every link on the paper, the tagline, the rule under an h2"),
    (ZB_RUBRIC,  ZB_LAID2,  False, "zibaldone: the 'Copied out' tag and the provenance tab's own link"),
    (ZB_PENCIL,  ZB_LAID,   False, "zibaldone: the eyebrow, every help line under a slip field"),
    (ZB_PENCIL,  ZB_LAID2,  False, "zibaldone: the citation, the margin hand, the provenance note. THE "
                                   "HARDEST PAIR IN THE ROOM and the one that moved: #6B6253 measured "
                                   "4.43 here and was darkened before this room shipped"),
    (ZB_LAID,    ZB_PENCIL, False, "zibaldone: the basis badge on a provenance tab, paper on pencil"),
    (ZB_LAID,    ZB_OAK,    False, "zibaldone: the one solid button in the room, 'Copy the slip'"),
    (ZB_LAID,    ZB_RUBRIC, False, "zibaldone: the same button while it is hovered"),
    # The desk. Two things stand on it and both are decided here.
    (ZB_TAPE,    ZB_DESK,   False, "zibaldone: the way back to the street and the line beside it, "
                                   "which sit on the desk rather than on the paper -- a second "
                                   "ground is a second decision"),
    (ZB_LAID,    ZB_DESK,   False, "zibaldone: anything the room sets in paper-colour on the desk"),

    # ── The Rabbit Hole (§30) ───────────────────────────────────────────────
    # THREE DARK GROUNDS AND ONE PALE ONE, and every ink against all of them it
    # can land on. The header's type sits on RH_SLATE, the ledges are RH_SLATE2
    # and RH_DEEP, and the engravings' mats are RH_PAPER. The slate is the
    # lightest of the three and therefore the hardest of the three for pale
    # type, so it is the pair that decides.
    ("#ffffff",     RH_SLATE,      True,  "rabbit hole: the h1 in Playfair Display, 42-76px, on the shaft wall"),
    ("#ffffff",     RH_SLATE2,     True,  "rabbit hole: every h2 and h3 on a ledge"),
    ("#ffffff",     RH_DEEP,       True,  "rabbit hole: every h2 and h3 on a deep ledge, and a hovered link"),
    (RH_BRASS,      RH_SLATE,      True,  "rabbit hole: the tagline 'You meant to look up one thing'"),
    (RH_BRASS,      RH_SLATE2,     False, "rabbit hole: every link on a ledge, and the performer's name on a press"),
    (RH_BRASS,      RH_DEEP,       False, "rabbit hole: every link on a deep ledge"),
    (RH_CHALK,      RH_SLATE,      False, "rabbit hole: the lede under the h1, and the section ledes"),
    (RH_CHALK,      RH_SLATE2,     False, "rabbit hole: body copy on a ledge, and every press note"),
    (RH_CHALK,      RH_DEEP,       False, "rabbit hole: body copy on a deep ledge"),
    (RH_DIM,        RH_SLATE,      False, "rabbit hole: the topline note, the way back to the street, "
                                          "the caveat lines under a section heading"),
    (RH_DIM,        RH_SLATE2,     False, "rabbit hole: a citation under a quotation, a press's runtime "
                                          "line, every line of the trail"),
    (RH_DIM,        RH_DEEP,       False, "rabbit hole: the same on a deep ledge"),
    (RH_DAYLIGHT,   RH_SLATE,      False, "rabbit hole: the eyebrow over the h1, which is the one thing "
                                          "in the room set in the colour of the sky"),
    (RH_DAYLIGHT,   RH_SLATE2,     False, "rabbit hole: a quotation set in daylight on a ledge"),
    (RH_DAYLIGHT,   RH_DEEP,       False, "rabbit hole: a quotation set in daylight on a deep ledge"),
    # The paper mats. A SECOND GROUND IS A SECOND DECISION, and brass fails here.
    (RH_INK,        RH_PAPER,      False, "rabbit hole: the sentence of ours beside every engraving, and "
                                          "the provenance line under it"),
    (RH_BRASS_DARK, RH_PAPER,      False, "rabbit hole: the small caps over each engraving, and EVERY LINK "
                                          "ON A MAT. RH_BRASS measures 1.83 here, so the mats have a "
                                          "colour of their own rather than inheriting the room's"),

    # ── The Foundry (§32) ───────────────────────────────────────────────────
    # THREE GROUNDS IN THE ROOM AND TWO PAPERS ON THE BENCH. The floor is the
    # room, the bench is everything standing on it, and FO_LIT is what the north
    # light makes of the floor in the top 340px -- which only the topline is in.
    (FO_BONE,  FO_LIT,   False, "foundry: the topline note and the way back to the street, "
                                "which are the only words standing in the light"),
    (FO_BONE,  FO_FLOOR, False, "foundry: the lede, every paragraph of the notes, and the "
                                "cases' own heading"),
    (FO_BONE,  FO_BENCH, True,  "foundry: the h1 in Stardos Stencil, and every family name "
                                "on the shelves set in itself"),
    (FO_BONE,  FO_BENCH, False, "foundry: the designer's name under each specimen, and every "
                                "control's own text on the bench"),
    (FO_OIL,   FO_FLOOR, False, "foundry: the line under the h1, the cases' fine print, and "
                                "every note in the room that is not on a panel"),
    (FO_OIL,   FO_BENCH, False, "foundry: the fine print under every control, each ink's "
                                "measured ratio, the colophon under the proof, and the "
                                "licence line under each specimen"),
    (FO_BRASS, FO_FLOOR, False, "foundry: every link in the lede and the notes, and every "
                                "shelf heading in the cases"),
    (FO_BRASS, FO_BENCH, False, "foundry: every control's label, the bench and desk "
                                "headings, and the eyebrow over the h1"),
    ("#22160A", FO_BRASS, False, "foundry: the print button, which is the one solid brass "
                                 "object in the room"),
    # The four the visitor chooses between. Each one is printed on its own
    # control with this number beside it.
    (FO_INK,   FO_PAPER, False, "foundry: printer's black on proof paper, the pair the "
                                "bench opens at"),
    (FO_RED,   FO_PAPER, False, "foundry: vermilion on proof paper"),
    (FO_BLUE,  FO_PAPER, False, "foundry: prussian blue on proof paper"),
    (FO_BONE,  FO_BENCH, False, "foundry: the proof reversed out, bone on iron"),

    # ── The Healing Checkpoint (§31) ────────────────────────────────────────
    # FIVE GROUNDS AND EVERY INK AGAINST THE ONES IT CAN LAND ON. The room is
    # HC_CHAMBER, the alcoves are HC_ALCOVE, the slips and the desk are
    # HC_VAULT, the water is HC_SPRING, and HC_LIT is what the pool in the floor
    # makes of the room. HC_LIT is the lightest of them and is therefore the
    # pair that decides for every pale ink.
    ("#ffffff",  HC_CHAMBER, True,  "checkpoint: the h1 in Quicksand, 38-66px, standing on the room"),
    ("#ffffff",  HC_LIT,     True,  "checkpoint: the same h1 where the pool in the floor reaches it"),
    ("#ffffff",  HC_ALCOVE,  True,  "checkpoint: every h2 in an alcove"),
    ("#ffffff",  HC_VAULT,   True,  "checkpoint: the desk's heading, and a slip's h2"),
    ("#ffffff",  HC_ALCOVE,  False, "checkpoint: every bold run in an alcove, and a held item's title"),
    ("#ffffff",  HC_VAULT,   False, "checkpoint: every bold run on the desk or inside a slip"),
    (HC_STEAM,   HC_CHAMBER, False, "checkpoint: the lede under the h1"),
    (HC_STEAM,   HC_LIT,     False, "checkpoint: the same lede under the pool's light"),
    (HC_STEAM,   HC_ALCOVE,  False, "checkpoint: body copy and every list item in an alcove"),
    (HC_STEAM,   HC_VAULT,   False, "checkpoint: a held item's reason, and a slip's label"),
    (HC_STEAM,   HC_SPRING,  False, "checkpoint: the sentence the room is built to protect, which is "
                                    "the one paragraph set on the water -- and the text of every "
                                    "Retry-After slip, which is set on it too"),
    (HC_DIM,     HC_CHAMBER, False, "checkpoint: the topline note over the door"),
    (HC_DIM,     HC_LIT,     False, "checkpoint: the eyebrow over the h1, and the topline under light"),
    (HC_DIM,     HC_ALCOVE,  False, "checkpoint: the source note under a heading, a citation under a "
                                    "quotation, and every line of the way out"),
    (HC_DIM,     HC_VAULT,   False, "checkpoint: a slip's note, a held item's credit, the desk's copy"),
    (HC_GLIM,    HC_CHAMBER, False, "checkpoint: every link standing on the room, and the backlink"),
    (HC_GLIM,    HC_LIT,     False, "checkpoint: the same, under the pool's light"),
    (HC_GLIM,    HC_ALCOVE,  False, "checkpoint: every link in an alcove, every h3, and the copy "
                                    "button's label"),
    (HC_GLIM,    HC_VAULT,   False, "checkpoint: a link on the desk, and a slip's open/close mark"),
    # THE ONE WARM INK, AND IT IS NEVER A GROUND. See the note above.
    (HC_CLAY,    HC_CHAMBER, True,  "checkpoint: the tagline, 20-26px bold"),
    (HC_CLAY,    HC_LIT,     True,  "checkpoint: the same tagline under the pool's light"),
    (HC_CLAY,    HC_ALCOVE,  True,  "checkpoint: the 429 on the plaque, 40px, and every quotation "
                                    "in Quicksand at 19-23px bold"),
    (HC_CLAY,    HC_ALCOVE,  False, "checkpoint: a hovered link in an alcove"),
    (HC_CLAY,    HC_CHAMBER, False, "checkpoint: a hovered link standing on the room"),
    (HC_CLAY,    HC_VAULT,   False, "checkpoint: what a slip says after you press copy, which is the "
                                    "readout ON the slip rather than at the top of the page"),
    # THE MARKER IS HELD TO THE BODY THRESHOLD, the Jungle Room's quills rule:
    # WCAG 1.4.3 does not reach a graphic, and a pillow you cannot pick out of
    # the floor is a control you cannot use. It is drawn in HC_STEAM and lies on
    # the room itself, so the pairs above already decide it -- 14.95 flat and
    # 12.02 lit -- and it is named here so nobody has to work that out later.
    (HC_STEAM,   HC_CHAMBER, False, "checkpoint: the job marker, a pillow lying on the floor"),

    # ── The Garden (§28) ────────────────────────────────────────────────────
    # THREE GROUNDS AND EVERY INK AGAINST ALL THREE: the path, the leaf shadow
    # on the path, and a limewashed board laid on it. The board is the pale one
    # and it is BRIGHTER than the room, which inverts this file's usual worry --
    # the danger here is an ink too light rather than too dim, the way it is in
    # the Hermitage.
    (GD_LOAM,   GD_DAY,    True,  "garden: h1 in Faustina, 40-76px"),
    (GD_LOAM,   GD_DAY,    False, "garden: a bed's habit line, bold runs in a note, the label's own name"),
    (GD_LOAM,   GD_DAPPLE, False, "garden: the same, where the leaf shadow falls on the path"),
    (GD_LOAM,   GD_BOARD,  False, "garden: a bed's label, and every bold run on a limewashed board"),
    (GD_LOAM2,  GD_DAY,    False, "garden: the lede, the trailmark, every note and the who-line"),
    (GD_LOAM2,  GD_DAPPLE, False, "garden: the same, under the leaf shadow"),
    (GD_LOAM2,  GD_BOARD,  False, "garden: the notices on a board, and a label's host line"),
    (GD_LEAF,   GD_DAY,    False, "garden: links, h2, the backlink, and the gate's name on the street"),
    (GD_LEAF,   GD_DAPPLE, False, "garden: the same, under the leaf shadow"),
    (GD_LEAF,   GD_BOARD,  False, "garden: a link inside a board or a spider panel"),
    (GD_BLOOM,  GD_DAY,    False, "garden: a link being hovered, and the one flower colour"),
    (GD_BLOOM,  GD_DAPPLE, False, "garden: the same, under the leaf shadow"),
    (GD_BLOOM,  GD_BOARD,  False, "garden: a hovered link on a board. It started at #C2470E, which "
                                  "measured 4.12 here -- the garden's brightest colour failing on "
                                  "its brightest surface, caught before it shipped"),
    (GD_BOARD,  GD_LEAF,   False, "garden: 'Ask the garden' -- the one solid button in the room"),
    (GD_BOARD,  GD_LOAM,   False, "garden: the same button while it is hovered"),
    # THE DRAWN LEAF IS HELD TO THE 3:1 GRAPHICS BAR, the Jungle Room's canopy
    # rule: a leaf nobody can pick out of the ground is not a leaf. It also
    # draws the rule down the side of each sown drill and the underline under a
    # label's name, neither of which carries a word.
    (GD_LEAF2,  GD_DAY,    True,  "garden: the lit face of every drawn leaf, and a drill's rule"),
    (GD_LEAF2,  GD_DAPPLE, True,  "garden: the same, under the leaf shadow"),
    (GD_LEAF2,  GD_BOARD,  True,  "garden: a drawn leaf over a board, and a label's underline"),
    # WHITE ON WHITE, CARRIED BY THE OUTLINE. A limewashed board is 1.07 against
    # the path and the ghost pipe in Queering.Earth's bed is the same white with
    # no green in it at all, which is the pebbling shore's reading of WCAG
    # 1.4.11 arriving in a plant: what has to separate is the EDGE, not the
    # fill. Every one of those shapes is drawn in GD_LOAM, and this is that
    # line against what it encloses.
    (GD_LOAM,   GD_BOARD,  True,  "garden: the outline round the ghost pipe, the cold frame's glass, "
                                  "every label and the quest marker -- the line that makes a white "
                                  "object visible on a white ground"),
    # A drawing's own soil. The rhizome, the mycelial threads and the seeds are
    # GD_LOAM lines on GD_LOAM2 earth at 1.78, which is interior shading inside
    # one object -- the Faery Yurt's two tones of ivy, in a bed. What carries the
    # soil itself is its edge against the path, which is the pair above it here.
    (GD_LOAM2,  GD_DAY,    True,  "garden: the turned earth in every bed's drawing, against the path"),
    # NOTHING GREEN IS EVER DRAWN ON THAT EARTH, and this file is why. The two
    # greens measured 1.38 and 2.14 against the soil, and NO BROWN CAN CLEAR 3:1
    # AGAINST BOTH AT ONCE, because they are only 1.55 apart from each other --
    # so there was no palette fix available and the drawings changed instead.
    # Above the soil line is green, below it is pale: a root, a rhizome, a
    # mycelial thread, a spilled seed and the underground half of a shoot, all in
    # the path's own colour, which is also what a blanched shoot actually looks
    # like before it reaches the light. make-garden.py walks every coordinate of
    # every green element and refuses one that crosses the line, because the next
    # drawing will be added by somebody who has not read this note.
    (GD_DAY,    GD_LOAM2,  True,  "garden: every root, rhizome, thread, seed and blanched shoot -- "
                                  "the palette splits at the soil line the way a plant does"),
    (GD_LOAM,   GD_DAPPLE, True,  "marker: the plant label's outline on the garden path"),

    # ── Danny the Street (§33) ──────────────────────────────────────────────
    # EVERY INK AGAINST BOTH GROUNDS, because the lamp lands where it lands and
    # the nameplate, the lede and the first bay are all standing in it. The
    # Jungle Room's rule about shafts of light, on a road.
    (DN_PAINT,  DN_TAR,  True,  "danny: the h1 on the nameplate in Overpass, 32-58px, and "
                                "every road legend over a bay"),
    (DN_PAINT,  DN_LIT,  True,  "danny: the same, where the lamp's pool reaches them"),
    (DN_PAINT,  DN_TAR,  False, "danny: the lede, every paragraph on the road, and every "
                                "bold run in one"),
    (DN_PAINT,  DN_LIT,  False, "danny: the same, under the lamp"),
    (DN_CHALK,  DN_TAR,  False, "danny: the topline note, every chalked aside, each source "
                                "line and the rights note"),
    (DN_CHALK,  DN_LIT,  False, "danny: the topline note under the lamp, which is the one "
                                "piece of fine print standing in it"),
    (DN_SODIUM, DN_TAR,  False, "danny: every link, the backlink, the line under the h1 "
                                "and each date in the running order"),
    (DN_SODIUM, DN_LIT,  False, "danny: the same, under the lamp"),
    # THE MARKER IS HELD TO THE BODY THRESHOLD, the Jungle Room's quills rule:
    # WCAG 1.4.3 does not reach a graphic, and a drain you cannot pick out of
    # the road is a control you cannot use. It is drawn in the chalk and lies on
    # the road, so the pair above decides it at 8.91.
    (DN_CHALK,  DN_TAR,  False, "danny: the job marker, a drain in the gutter"),

    # ── The Outskirts (§34) and Black Leather Lagoon (§35) ───────────────────
    # TWO GROUNDS EACH, and in both cases the second is a lit panel standing on
    # the first: out on the road it is the face of a board, and in the lagoon it
    # is a lobby card. Both are DARKER than the room, which is unusual here --
    # most panels on this street are lighter than what they sit on -- so the
    # panel is the harder ground and every ink is held against both.
    (OSK_BEAM,   OSK_NIGHT, False, "outskirts: the h1, every turning's name, the lede and "
                                   "every bold run on the road"),
    (OSK_BEAM,   OSK_BOARD, False, "outskirts: the same where they fall on a sign's face"),
    (OSK_DIM,    OSK_NIGHT, False, "outskirts: every paragraph, the topline note and the "
                                   "line under each turning"),
    (OSK_DIM,    OSK_BOARD, False, "outskirts: the verge notice and the foot of the road"),
    (OSK_RUST,   OSK_NIGHT, False, "outskirts: every link, the backlink, each section "
                                   "heading and each turning's number"),
    (OSK_RUST,   OSK_BOARD, False, "outskirts: the same on a sign's face, and the line "
                                   "under a turning that is named and not built"),
    # THE MARKER IS HELD TO THE BODY THRESHOLD, the Jungle Room's quills rule:
    # WCAG 1.4.3 does not reach a graphic, and a reflector you cannot pick out
    # of the verge is a control you cannot use. It is drawn in the beam and lies
    # on the road, so the first pair decides it at 16.13.
    (OSK_BEAM,   OSK_NIGHT, False, "outskirts: the job marker, a reflector in the verge"),

    (LAG_SCREEN, LAG_WATER, False, "lagoon: every heading on the water, the lede, the bill "
                                   "line under the h1 and the label on every press"),
    (LAG_SCREEN, LAG_CARD,  False, "lagoon: the same on a lobby card and on the screen's "
                                   "own panel"),
    (LAG_DIM,    LAG_WATER, False, "lagoon: the topline note, the line over the bill and "
                                   "every paragraph the room does not emphasise"),
    (LAG_DIM,    LAG_CARD,  False, "lagoon: each record's release, year and runtime, and "
                                   "the fine print inside the boxed sections"),
    (LAG_ACID,   LAG_WATER, False, "lagoon: the h1, every link, the backlink and each "
                                   "record's role line"),
    (LAG_ACID,   LAG_CARD,  False, "lagoon: the same on a card, and the bullet markers in "
                                   "the door policy"),
    (LAG_POSTER, LAG_WATER, False, "lagoon: the tagline under the bill and every section "
                                   "heading"),
    (LAG_POSTER, LAG_CARD,  False, "lagoon: the same inside the Napa panel, and the line "
                                   "naming whose song a cover is"),
    # THE RED THAT CARRIES TEXT AND THE RED THAT DOES NOT ARE TWO COLOURS ON
    # PURPOSE. LAG_BLOOD is the poster red this room actually wants -- it frames
    # the screen, posts the cards and rules the presses -- and it measures 3.35
    # and 3.05, under the bar both ways. LAG_POSTER exists so that the room is
    # never tempted to let the darker one say something, which is exactly the
    # shape of mistake the Playhouse made when a fill rule grew a second child.
    # LAG_BLOOD is in ORNAMENT with those numbers beside it.
    (LAG_ACID,   LAG_WATER, False, "lagoon: the job marker, a window speaker on a post"),

    # ── Sithen (§36) ─────────────────────────────────────────────────────────
    # TWO GROUNDS: the field under the moon, and the banked earth of every panel
    # and every rule. The bank is LIGHTER than the field by a little and darker
    # than anything else on the page, and it is the harder of the two, so every
    # ink is held against both.
    (STH_BONE,  STH_NIGHT, False, "sithen: the h1, every heading, the lede, each rule's "
                                  "own line and every bold run in the room"),
    (STH_BONE,  STH_BANK,  False, "sithen: the same on a panel of banked earth, and the "
                                  "first line of every documented fact"),
    (STH_DIM,   STH_NIGHT, False, "sithen: the topline note, the line over the h1 and "
                                  "every paragraph the room does not emphasise"),
    (STH_DIM,   STH_BANK,  False, "sithen: where each rule says which tradition it comes "
                                  "from, and the sources at the foot of the room"),
    (STH_MOON,  STH_NIGHT, False, "sithen: every link, the backlink and the line "
                                  "translating the room's own name"),
    (STH_MOON,  STH_BANK,  False, "sithen: the number beside each rule, and the label on "
                                  "the half of it that is ours"),
    # THE MARKER IS HELD TO THE BODY THRESHOLD, the Jungle Room's quills rule, and
    # it is drawn in the moon rather than in this room's thorn colour FOR that
    # rule: STH_THORN is 3.69 here and a sprig nobody can pick out of the dark is
    # a control nobody can use. The pair above decides it at 9.73.
    (STH_MOON,  STH_NIGHT, False, "sithen: the job marker, a sprig of thorn on the bank"),

    # ── Covenstead (§37) ─────────────────────────────────────────────────────
    # TEN PAIRS AND NO ORNAMENT ENTRY, still the only room here without one.
    # Every other room has at least one colour allowed to be faint because it
    # only draws something. All three glazes carry text -- the greeting sets its
    # three clauses in them, the contested flag is set in the blue, the rose
    # rules every quotation and is the knock on the street door -- so all three
    # are held to the body bar on both grounds.
    (COV_INK,   COV_WASH, False, "covenstead: the h1, every heading, the lede, each tenet's "
                                 "own line, every quotation, and the name on the street door"),
    (COV_INK,   COV_SUN,  False, "covenstead: the same where the window light falls, which "
                                 "is most of the room"),
    (COV_INK_2, COV_WASH, False, "covenstead: every paragraph, the topline note, the blurb "
                                 "on the street door and the line under the h1"),
    (COV_INK_2, COV_SUN,  False, "covenstead: where each tenet says whose it is, every "
                                 "quotation's cite, and the sources at the foot"),
    (COV_DELFT, COV_WASH, False, "covenstead: every link, the backlink and the first clause "
                                 "of the greeting"),
    (COV_DELFT, COV_SUN,  False, "covenstead: the same on a lit panel, and the label on a "
                                 "tenet the tradition argues about"),
    (COV_SAGE,  COV_WASH, False, "covenstead: the second clause of the greeting, set in a "
                                 "different glaze from the first"),
    (COV_SAGE,  COV_SUN,  False, "covenstead: the same on a lit panel, and the rule down the "
                                 "side of the door policy"),
    (COV_ROSE,  COV_WASH, False, "covenstead: the third clause of the greeting, the knock on "
                                 "the street door and the bullet markers"),
    (COV_ROSE,  COV_SUN,  False, "covenstead: the rule beside every quotation. THE THREE "
                                 "GLAZES ARE MEASURED SEPARATELY ON PURPOSE -- if the "
                                 "crockery is ever made to match, this room has lost its "
                                 "subject and kept its wallpaper"),
    # The job marker is drawn in the blue glaze and lies on the room's own wall,
    # so the pair above decides it at 5.72 -- over the body threshold a marker
    # is held to, which is the Jungle Room's quills rule.
    (COV_DELFT, COV_WASH, False, "covenstead: the job marker, a kettle on the hob"),

    # ── Looming Rocks Amphitheatre (§38) ─────────────────────────────────────
    # TWO GROUNDS: unlit stone, and a rock face with a flood on it. The floods
    # point UP, so a panel is a gradient that is lighter at the FOOT -- and the
    # flat colour under it is LR_FACE, the lighter end, because that is the
    # worse case for pale type standing on it. The Rabbit Hole's rule, and the
    # reason both ends are measured rather than the average.
    # BOTH ACCENTS CARRY TEXT, so this room has no ornament entry either.
    (LR_BONE,   LR_ROCK, False, "looming rocks: the h1, every heading, the lede, each act's "
                                "name and every bold run in the room"),
    (LR_BONE,   LR_FACE, False, "looming rocks: the same on a lit rock face, on the lighting "
                                "desk and inside every act on the bill"),
    (LR_DIM,    LR_ROCK, False, "looming rocks: the topline note, the line over the h1 and "
                                "every paragraph the room does not emphasise"),
    (LR_DIM,    LR_FACE, False, "looming rocks: each act's artist, channel and runtime, the "
                                "label on the desk, and the runtime beside the play control"),
    (LR_UV,     LR_ROCK, False, "looming rocks: every link, the backlink and the line that "
                                "says the stage is dark"),
    (LR_UV,     LR_FACE, False, "looming rocks: the same on a panel, and the act number on "
                                "every entry in the running order"),
    (LR_LICHEN, LR_ROCK, False, "looming rocks: the line under the h1, the bullet markers "
                                "and every hover state"),
    (LR_LICHEN, LR_FACE, False, "looming rocks: every control that puts something on the "
                                "stage, the open edge of the running order, and the rule "
                                "beside whichever act is on the desk"),
    # THE MARKER IS DRAWN IN THE LICHEN RATHER THAN THE LAMP'S OWN VIOLET. Both
    # clear the body threshold a marker is held to -- the Jungle Room's quills
    # rule -- and the brighter one is the thing you can actually pick out of a
    # dark room, which is the point of a marker.
    (LR_LICHEN, LR_ROCK, False, "looming rocks: the job marker, a flood lamp at the foot of "
                                "the rock"),

    # ── The address that is not on the street (§39) ─────────────────────────
    (FG_INK,    FG_FOG,  False, "404: the h1, the lede, both lists and every bold run in "
                                "them, in Work Sans"),
    (FG_DIM,    FG_FOG,  False, "404: the note about the fog at the foot of the page"),
    (FG_LINK,   FG_FOG,  False, "404: every link and the backlink. Underlined, because it is "
                                "1.55 from the ink and colour is never the only channel"),
    (FG_INK,    FG_FOG,  False, "404: the link on hover and focus, and the focus ring round "
                                "anything on the fog -- the base's yellow ring is 1.09 there"),
    (FG_ENAMEL, FG_PLATE, True, "404: the house number on its enamel plate, 40-64px"),
    (FG_ENAMEL, FG_PLATE, False, "404: the small No. on the same plate"),



    # ── Nothing For Sale (§46) ───────────────────────────────────────────────
    (NFS_PALE,    NFS_GRAVEL, False, "nothing for sale: the h1, every heading, the lede, the "
                                     "quotations and every bold run"),
    (NFS_TEXT,    NFS_GRAVEL, False, "nothing for sale: every paragraph, the subtitle and the rules"),
    (NFS_DIM,     NFS_GRAVEL, False, "nothing for sale: the trail, the line over the h1 and each "
                                     "quotation's cite"),
    (NFS_FOG,     NFS_GRAVEL, False, "nothing for sale: every link and the backlink, and the job "
                                     "marker's lens"),
    (NFS_PALE,    NFS_GRAVEL, False, "nothing for sale: the job marker, a torch on a tailgate"),
    (NFS_PALE,    NFS_TABLE,  False, "nothing for sale: each table's title"),
    (NFS_TEXT,    NFS_TABLE,  False, "nothing for sale: each table's line"),
    (NFS_HALOGEN, NFS_TABLE,  False, "nothing for sale: the sign on a table lit by the halogen car"),
    (NFS_LED,     NFS_TABLE,  False, "nothing for sale: the sign on a table lit by the LED van"),
    (NFS_FOG,     NFS_TABLE,  False, "nothing for sale: the sign on a table lit by the fog lamp"),

    # ── The Repeater (§45) ───────────────────────────────────────────────────
    (RP_PALE,  RP_CLOUD, False, "repeater: the h1, every heading, the lede, the quotations and "
                                "every bold run"),
    (RP_TEXT,  RP_CLOUD, False, "repeater: every paragraph, the subtitle and the rules"),
    (RP_DIM,   RP_CLOUD, False, "repeater: the trail, the line over the h1, each quotation's "
                                "cite and the no-script note"),
    (RP_AMBER, RP_CLOUD, False, "repeater: every link and the backlink"),
    (RP_PALE,  RP_DEEP,  False, "repeater: the open line's state and the slider's label"),
    (RP_DIM,   RP_DEEP,  False, "repeater: the note under the slider"),
    (RP_AMBER, RP_DEEP,  False, "repeater: the close-the-line button's label"),
    (RP_CLOUD, RP_AMBER, False, "repeater: the open-the-line button's label"),
    (RP_INK,   RP_CARD,  False, "repeater: each card's line in the log"),
    (RP_INK_2, RP_CARD,  False, "repeater: 'Contact confirmed' on each card, 12px capitals"),
    (RP_CALL,  RP_CARD,  False, "repeater: the call across the top of each card"),
    (RP_CARD,  RP_CLOUD, False, "repeater: the job marker, a confirmation card at the foot of "
                                "the mast"),

    # ── The Small Hours (§44) ────────────────────────────────────────────────
    (SH_PALE,  SH_LOT,   False, "small hours: the h1, the lede, headings and bold runs out on "
                                "the lot"),
    (SH_TEXT,  SH_LOT,   False, "small hours: the subtitle, the house rules and whose this is"),
    (SH_DIM,   SH_LOT,   False, "small hours: the trail, the line over the h1 and the sign line"),
    (SH_NEON,  SH_LOT,   False, "small hours: the OPEN sign, every link and the backlink out on "
                                "the lot, and the job marker, a crayon by the door"),
    (SH_INK,   SH_GLASS, False, "small hours: every paragraph in a window, the quotations and "
                                "the dishes on the menu board"),
    (SH_INK_2, SH_GLASS, False, "small hours: each quotation's cite, each dish's note and the "
                                "menu's own note"),
    (SH_TEAL,  SH_GLASS, False, "small hours: each window's heading and every link inside"),
    (SH_GLASS, SH_INK,   False, "small hours: the label on every press-to-play button in the "
                                "jukebox and on the record"),
    (SH_GLASS, SH_TEAL,  False, "small hours: the whole-album buttons, and a track button under "
                                "the pointer"),
    (SH_TEAL,  SH_PAPER, False, "small hours: the placemat's printed name and line, teal ink on "
                                "white paper; also every printed line on it, which must be seen to "
                                "be coloured in"),

    # ── Dance, Punks (§43) ───────────────────────────────────────────────────
    (DP_PALE,   DP_TARMAC, False, "dance, punks: the h1, every heading, the lede, every bold "
                                  "run, every link and the backlink"),
    (DP_TEXT,   DP_TARMAC, False, "dance, punks: every paragraph, the subtitle and the rules"),
    (DP_DIM,    DP_TARMAC, False, "dance, punks: the trail, the line over the h1, the headset's "
                                  "state line and the no-script note"),
    (DP_TEXT,   DP_TARMAC, False, "dance, punks: what the headset says it opens on, on the dark "
                                  "glass while it is off"),
    (DP_PALE,   DP_DEEP,   False, "dance, punks: each channel's opening title, and the take-it-"
                                  "off button"),
    (DP_TEXT,   DP_DEEP,   False, "dance, punks: each channel's opening line"),
    (DP_DIM,    DP_DEEP,   False, "dance, punks: each channel's number and its line about the "
                                  "room"),
    (DP_BLUE,   DP_DEEP,   False, "dance, punks: channel 1's name, band and tune button"),
    (DP_ORANGE, DP_DEEP,   False, "dance, punks: channel 2's name, band and tune button"),
    (DP_WHITE,  DP_DEEP,   False, "dance, punks: channel 3's name, band and tune button"),
    (DP_BLUE,   DP_TARMAC, False, "dance, punks: channel 1's name on the glass"),
    (DP_ORANGE, DP_TARMAC, False, "dance, punks: channel 2's name on the glass, and the job "
                                  "marker, a glow stick on the runway"),
    (DP_WHITE,  DP_TARMAC, False, "dance, punks: channel 3's name on the glass"),
    (DP_TARMAC, DP_BLUE,   False, "dance, punks: the put-it-on button, and a pressed tune "
                                  "button, on channel 1"),
    (DP_TARMAC, DP_ORANGE, False, "dance, punks: the same on channel 2"),
    (DP_TARMAC, DP_WHITE,  False, "dance, punks: the same on channel 3"),

    # ── The Lightbulb Picture House (§42) ────────────────────────────────────
    (LPH_CREAM, LPH_VELVET, False, "picture house: the h1, every heading, the lede, every bold "
                                   "run, Screen Two's titles, the quotation, and the name on "
                                   "the street door"),
    (LPH_TEXT,  LPH_VELVET, False, "picture house: every paragraph, the house rules, Screen "
                                   "Two's list, and the blurb on the street door"),
    (LPH_DIM,   LPH_VELVET, False, "picture house: the trail line, the line over the h1, the "
                                   "quotation's cite, each screen's credit and the further reading"),
    (LPH_GOLD,  LPH_VELVET, False, "picture house: every link, the backlink, the tagline, the "
                                   "screen numbers, the knock on the street door, the list "
                                   "markers and the rule beside the quotation"),
    (LPH_CREAM, LPH_DEEP,   False, "picture house: each card's title, and what is in the film"),
    (LPH_TEXT,  LPH_DEEP,   False, "picture house: each card's line about the film"),
    (LPH_DIM,   LPH_DEEP,   False, "picture house: each card's makers and its credit"),
    (LPH_GOLD,  LPH_DEEP,   False, "picture house: each card's running number, the 'Before you "
                                   "press' label, and the link to our page"),
    (LPH_INK,   LPH_SCREEN, False, "picture house: the label on every press-to-play plate, "
                                   "which is a small screen"),
    (LPH_INK_2, LPH_SCREEN, False, "picture house: PRESS PLAY on every plate, 12px capitals, "
                                   "and the bulb drawn on the screen"),
    # The job marker is a pair of ear defenders on a seat, drawn in the cream on
    # the velvet, over the body threshold a marker is held to.
    (LPH_CREAM, LPH_VELVET, False, "picture house: the job marker, ear defenders on a seat"),

    # ── Laughingstock (§41) ──────────────────────────────────────────────────
    # THE HOUSE. Every word of ours is out here in the dark with the audience.
    (LS_CREAM, LS_HOUSE, False, "laughingstock: every heading, the lede, every bold run, the "
                                "'tonight' line, each set's title, the questions, and the "
                                "glass on the stool in the drawing"),
    (LS_TEXT,  LS_HOUSE, False, "laughingstock: every paragraph, the house rules, the "
                                "takeaways, each set's note, and the blurb on the street door"),
    (LS_DIM,   LS_HOUSE, False, "laughingstock: the trail line, the line over the h1, the "
                                "context under every line in the light, each set's credit, "
                                "the 'from' lines and the further reading"),
    (LS_NEON,  LS_HOUSE, True,  "laughingstock: the neon h1, the acts' names in lights, the "
                                "comics' names on the bill, and the name on the street door"),
    (LS_NEON,  LS_HOUSE, False, "laughingstock: every link, the backlink, the knock on the "
                                "street door and the questions' markers"),
    # THE LIGHT. Only the comics' own lines and their names, dark ink on the pool.
    (LS_INK,   LS_SPOT,  False, "laughingstock: every line in the spotlight -- the comics' "
                                "own words and nobody else's"),
    (LS_INK_2, LS_SPOT,  False, "laughingstock: the comic's name under each line in the "
                                "spotlight, 13px capitals"),
    # THE PLATE. The press-to-play button, on the stage front's own dark.
    (LS_CREAM, LS_DEEP,  False, "laughingstock: the label on every press-to-play plate"),
    (LS_NEON,  LS_DEEP,  False, "laughingstock: PRESS PLAY on every plate, 12px capitals"),
    # The job marker is a set list taped to the stage floor, a cream sheet with a
    # strip of neon tape, lying on the house -- both over the body threshold a
    # marker is held to, the Jungle Room's quills rule.
    (LS_CREAM, LS_HOUSE, False, "laughingstock: the job marker, a set list taped to the floor"),
    (LS_NEON,  LS_HOUSE, False, "laughingstock: the tape across the set list"),

    # ── Dead Tired Society (§40) ─────────────────────────────────────────────
    # ONE GROUND. Every ink below is on the room's own plum and nowhere else,
    # because the only lit surface in the room is the one nothing is set on.
    (DTS_PALE, DTS_ROOM, False, "dead tired: the h1, every heading, the lede, every bold run, "
                                "every quotation, the talking piece's buttons and its answer, "
                                "and the name on the street door"),
    (DTS_TEXT, DTS_ROOM, False, "dead tired: every paragraph, the standing orders, each peg's "
                                "own line, and the blurb on the street door"),
    (DTS_DIM,  DTS_ROOM, False, "dead tired: the trail line, the line over the h1, the est. "
                                "line under it, every quotation's cite, the label on each peg "
                                "and the further reading"),
    (DTS_EXIT, DTS_ROOM, False, "dead tired: every link, the backlink, the rule beside every "
                                "quotation on a peg, the knock on the street door, and the "
                                "bullet markers. It is the corridor's own green, because a "
                                "link in that room is a way out through the door"),
    # The job marker is a doorstop drawn in the corridor's green and lies on the
    # room's own floor, so the pair above decides it at 10.74 -- over the body
    # threshold a marker is held to, the Jungle Room's quills rule.
    (DTS_EXIT, DTS_ROOM, False, "dead tired: the job marker, a rubber doorstop"),
    # ── Samefood Cafe (§47) ──────────────────────────────────────────────────
    # EVERY INK AGAINST EVERY GROUND IT MEETS. The table is the darkest of the
    # three, so it is the worst case for every ink; the plate and the well are
    # held as well, because a pair that passes on the table and was never tried
    # on the plate is a pair nobody decided.
    (SF_INK,   SF_TABLE, False, "samefood: the h1, every heading, every paragraph and house rule on "
                                "the table, the specials line, and the name on the street door"),
    (SF_INK,   SF_PLATE, False, "samefood: every word on a plate -- the dishes, the book, the "
                                "regulars' names"),
    (SF_INK,   SF_WELL,  False, "samefood: every quotation, and every food on a regular's tray, "
                                "which sit in the wells"),
    (SF_INK2,  SF_TABLE, False, "samefood: the trail, the line over the h1, the window line, the "
                                "further reading, the blurb on the street door"),
    (SF_INK2,  SF_PLATE, False, "samefood: the book's byline and each tray's given line"),
    (SF_INK2,  SF_WELL,  False, "samefood: every quotation's cite and its checked line"),
    (SF_SAUCE, SF_TABLE, False, "samefood: every link on the table, the backlink, the bold word in "
                                "the specials line, the knock on the street door, the markers on "
                                "what is not on the menu"),
    (SF_SAUCE, SF_PLATE, False, "samefood: every link on a plate"),
    (SF_SAUCE, SF_WELL,  False, "samefood: every link in a quotation's cite, and the book's three "
                                "links, which sit on well-coloured pills"),
    # The job marker is a plastic grass divider in --sf-cress lying on the
    # table, held to the body threshold a marker is held to.
    (SF_CRESS, SF_TABLE, False, "samefood: the job marker, a plastic grass divider"),
    # ── The Collection Collection (§48) ──────────────────────────────────────
    # EVERY INK AGAINST THE ONE GROUND IT MEETS. Nothing stands on a cabinet or
    # in a lamp's light, so each ink has exactly one ground and that is the pair.
    (CC_BONE,  CC_DARK, False, "collection: the h1, every heading, every paragraph and house rule, "
                               "every quotation, and the name on the street door"),
    (CC_DUST,  CC_DARK, False, "collection: the trail, the line over the h1, the window line, every "
                               "cite and checked line, the further reading, the blurb on the street "
                               "door, and the job marker's string"),
    (CC_BRASS, CC_DARK, False, "collection: every link off the labels, the backlink, the bold line "
                               "under the h1, the markers on the house rules, the knock on the street door"),
    (CC_INK,   CC_CARD, False, "collection: every heading and every word on a cabinet's label, the "
                               "title and every word on a photograph's tag"),
    (CC_INK2,  CC_CARD, False, "collection: whose cabinet it is, the lamp line, the words line, the "
                               "given line, a tag's caption and who named it"),
    (CC_RUST,  CC_CARD, False, "collection: any link on a label or a tag"),
    # The job marker is a luggage tag in --cc-card lying on the dark floor with
    # its string in --cc-dust (held above), both to the body threshold a marker is held to.
    (CC_CARD,  CC_DARK, False, "collection: the job marker, a luggage tag off its string"),
    # ── Vital Plant Living (§50) ─────────────────────────────────────────────
    # EVERY INK AGAINST EVERY GROUND IT MEETS. The wall is the darkest of the
    # three, so it is the worst case for every ink; the panel and the chip are
    # held as well, because a pair that passes on the wall and was never tried
    # on a panel is a pair nobody decided. A TICKED CHIP INVERTS -- panel ink on
    # the room's own near-black -- and that is a pair too.
    (VPL_INK,   VPL_WALL,  False, "vital: the h1, every heading, every paragraph and house rule on "
                                  "the wall, the step names, the group names, and the name on the street door"),
    (VPL_INK,   VPL_PANEL, False, "vital: every word on a panel -- the name panel, the pass and its "
                                  "ticket, every combo, the counter -- and every chip nobody has ticked"),
    (VPL_INK,   VPL_CHIP,  False, "vital: the rules of thumb, the readout under the ticket and on a "
                                  "combo, and a chip under the pointer"),
    (VPL_INK2,  VPL_WALL,  False, "vital: the trail, the line over the h1, the window line, the line "
                                  "under the rules of thumb, the group notes, every track's uploader "
                                  "and runtime, the blurb on the street door"),
    (VPL_INK2,  VPL_PANEL, False, "vital: each combo's base line, the ticket's empty line, the "
                                  "flavour bases' small print on an unticked chip, the fallback's label"),
    (VPL_BEET,  VPL_WALL,  False, "vital: every link on the wall, the backlink, the bold word in the "
                                  "tagline, the knock on the street door"),
    (VPL_BEET,  VPL_PANEL, False, "vital: every link on a panel, including the one on a combo's readout"),
    (VPL_BEET,  VPL_CHIP,  False, "vital: the link in a combo's readout, which sits on chip-coloured ground"),
    (VPL_PANEL, VPL_INK,   False, "vital: a ticked chip, every button, and the stereo's facade"),
    (VPL_CHIP,  VPL_INK,   False, "vital: the flavour bases' small print on a ticked chip"),
    (VPL_WALL,  VPL_INK,   True,  "vital: PRESS PLAY on the stereo's facade, in the sign face at 16px, "
                                  "held to the large-text bar only because it is also -- see the pair above -- well over 4.5"),
    (VPL_PANEL, VPL_INK2,  False, "vital: a ticked chip under the pointer"),
    (VPL_PANEL, VPL_BEET,  False, "vital: a button under the pointer"),
    # The job marker is a sprig of cilantro in --vpl-leaf lying on the wall,
    # held to the body threshold a marker is held to. The leaves on the shelf
    # are the same ink on the same wall.
    (VPL_LEAF,  VPL_WALL,  False, "vital: the job marker, a sprig of cilantro, and every leaf on the shelf"),
    # ── The Map (§49) ────────────────────────────────────────────────────────
    (MM_PRINT, MM_MAT,   False, "map: the h1, every heading and paragraph off the model, and the "
                                "blurb on the street's mapboard"),
    (MM_DIM,   MM_MAT,   False, "map: the trail, the line over the h1, the line under each edge's "
                                "name, and the words of a pitch nobody has taken"),
    (MM_LINK,  MM_MAT,   False, "map: every link on the mat -- the backlink, the campgrounds and "
                                "the outskirts, the sign-off -- and the name on the street's mapboard"),
    (MM_INK,   MM_FACE,  False, "map: the name on every building, tent, sign and tag"),
    (MM_PENCIL, MM_FACE, False, "map: the note on a building, the number on a pitch or a turning"),
    (MM_INK,   MM_BOARD, False, "map: the garden's gate, the back stair, anything lettered straight on the board"),
    (MM_PENCIL, MM_BOARD, False, "map: the back stair's words, and THE CUT EDGE every building is "
                                 "carried by, held to the body threshold because white card on the "
                                 "board is 1.17 and a building you cannot pick out is a link you cannot find"),
    (MM_INK,   MM_ROAD,  False, "map: Danny the Street, lettered on the road"),
    (MM_PENCIL, MM_ROAD, False, "map: the line under the road's name"),
    (MM_INK,   MM_HERE,  False, "map: the yellow tape saying you are here, or you came from here"),
    # Tents, signs and tags stand on the bare mat, and so does the job marker, a
    # spare white-headed pin: white card on the mat, to the body threshold.
    (MM_FACE,  MM_MAT,   False, "map: every tent, sign and tag against the mat, and the job marker, a spare pin"),

    # ── Community Library (§55) ──────────────────────────────────────────────
    (CL_INK,    CL_WALL,  False, "community library: every word on the plaster -- the h1, the h2s, "
                                 "the lede, the praise, the library economy, the desk's paragraph -- "
                                 "and the street door's name"),
    (CL_INK2,   CL_WALL,  False, "community library: the trail, the line under the h1, and the "
                                 "street door's blurb"),
    (CL_STAMP,  CL_WALL,  False, "community library: every link on the plaster, the backlink, the "
                                 "focus ring, the street door's knock, and the job marker, a "
                                 "returned book"),
    (CL_INK,    CL_CARD,  False, "community library: every word on a notice, a quotation on one, "
                                 "and the gap in the stacks"),
    (CL_INK2,   CL_CARD,  False, "community library: who said it and how it was checked, under "
                                 "every quotation"),
    (CL_STAMP,  CL_CARD,  False, "community library: every link on a card -- the collections on "
                                 "the desk, the notices, the gap in the stacks -- and the focus "
                                 "ring round each"),
    (CL_INK,    CL_STONE, False, "community library: FREE TO ALL, cut into the lintel"),

    # ── L-Space (§56) ────────────────────────────────────────────────────────
    (LSP_BONE,   LSP_VOID, False, "l-space: every word -- the h1, the h2s, the lede, the "
                                  "quotations, the threads, the way on"),
    (LSP_DIM,    LSP_VOID, False, "l-space: the trail, the lines over and under the h1, who said "
                                  "it and how it was checked"),
    (LSP_STRING, LSP_VOID, False, "l-space: every link, the backlinks, the focus ring, the rule "
                                  "down the side of every quotation, and the job marker, the "
                                  "loose end of the string"),

    # ── Oook (§57) ───────────────────────────────────────────────────────────
    (OOK_CREAM,  OOK_COAT, False, "oook: every word -- the lede, the quotations, why we find him "
                                  "relatable, the rules, the Disc, what is not in here"),
    (OOK_DIM,    OOK_COAT, False, "oook: the trail, the lines over and under the h1, who said it "
                                  "and how it was checked"),
    (OOK_BANANA, OOK_COAT, False, "oook: the h1, every h2, every link, the backlinks, the focus "
                                  "ring, and the job marker, a banana skin"),

    # ── Cavendish Coworking (§58) ────────────────────────────────────────────
    (CW_CREAM, CW_WALL,  False, "cavendish: every word of ours on the hall wall -- the h1, the lede, "
                                "the lists, the history, the quotations -- and the name on the street door"),
    (CW_DIM,   CW_WALL,  False, "cavendish: the trail, the lines over and under the h1, how the "
                                "times work, the citations, the further reading, the street door's blurb"),
    (CW_BRASS, CW_WALL,  False, "cavendish: every link and h2 on the wall, the backlink, the focus "
                                "ring, the knock on the street door, and the job marker's seal"),
    (CW_PLATE_INK, CW_PLATE, False, "cavendish: the room's name on every door's brass plate, and the "
                                "words on the handle"),
    (CW_INK,   CW_CARD,  False, "cavendish: every note -- the room's own line, what it is for, "
                                "every time, and the focus ring inside a note"),
    (CW_INK2,  CW_CARD,  False, "cavendish: an event's line, the hour where you are, and where "
                                "the words came from"),
    (CW_LINK,  CW_CARD,  False, "cavendish: every link on a note, to our events page and each event"),
    (CW_DIM,   CW_MAHOG, False, "cavendish: off site, under the handle, on the mahogany"),
    (CW_BRASS, CW_MAHOG, False, "cavendish: the focus ring round the handle, on the mahogany"),
    (CW_PLATE_INK, CW_CARD, False, "cavendish: the handle under the pointer"),

    # ── The Live Room (§59) ──────────────────────────────────────────────────
    (LVR_TEXT,   LVR_ROOM, False, "live room: every word of ours in the room -- the lede, the rules, "
                                  "each studio's line, whose this all is -- and every play plate's words"),
    (LVR_TEXT,   LVR_FACE, False, "live room: each strip's title and note, on its faceplate"),
    (LVR_DIM,    LVR_ROOM, False, "live room: the trail, the lines over and under the h1, each studio's "
                                  "place, the type credit, and the street door's blurb"),
    (LVR_DIM,    LVR_FACE, False, "live room: where and when each session was taped, and whose channel "
                                  "it is on"),
    (LVR_LINK,   LVR_ROOM, False, "live room: every link, the backlink, the list markers, PRESS PLAY, "
                                  "and the knock on the street door"),
    (LVR_LINK,   LVR_WELL, False, "live room: PRESS PLAY with a plate under the pointer"),
    (LVR_TEXT,   LVR_WELL, False, "live room: a plate's words under the pointer"),
    (LVR_MARKER, LVR_TAPE, False, "live room: the room's name, and the name written on every strip's tape"),
    (LVR_TAPE,   LVR_ROOM, False, "live room: the focus ring, the name on the street door, and the job "
                                  "marker's roll of tape"),
    (LVR_TAPE,   LVR_FACE, False, "live room: the focus ring inside a strip"),
    (LVR_CAP,    LVR_FACE, True,  "live room: a strip's outline against its own faceplate"),
    (LVR_CAP,    LVR_ROOM, True,  "live room: a strip's outline and a play plate's edge against the room"),
    (LVR_MARKER, LVR_GLASS, False, "live room: the glass over the desk saying what it is while nothing is "
                                   "on it, the live room lit and empty"),
    (LVR_LINK,   LVR_FACE, False, "live room: the way out to YouTube on a strip in the month under the desk "
                                  "that cannot play in here"),
    (LVR_CAP,    LVR_WELL, True,  "live room: the glass's frame against the window's dark inside it"),

    # ── The Doom Scoop (§61) ─────────────────────────────────────────────────
    (DS_FROST,    DS_SHOP, False, "doom scoop: every word of ours in the shop -- the lede, the rules, the "
                                  "counter, whose this all is, the h1, and the street door's name"),
    (DS_RIME,     DS_SHOP, False, "doom scoop: the trail, the lines over and under the h1, when the "
                                  "cabinet was filled, the type credit, and the street door's blurb"),
    (DS_MINTLINK, DS_SHOP, False, "doom scoop: every link in the shop, the backlink, the doors on the "
                                  "counter, the list markers and the knock on the street door"),
    (DS_FROST,    DS_WELL, False, "doom scoop: the cabinet's own heading, on its steel well"),
    (DS_FROST,    DS_SHOP, True,  "doom scoop: the focus ring in the shop"),
    (DS_STEEL,    DS_SHOP, True,  "doom scoop: the street door's frame, and the job marker's scoop on the floor"),
    (DS_STEEL,    DS_WELL, True,  "doom scoop: the rim of every tub against the cabinet's well"),
    (DS_FLAVOURS["mint"], DS_SHOP, False, "doom scoop: the mint left in the job marker's scoop"),
    (DS_FROST,    DS_INK,  False, "doom scoop: a play plate's words"),
    (DS_FLAVOURS["lemon"], DS_INK, False, "doom scoop: PRESS PLAY on a plate"),
    (DS_FROST,    DS_WELL, False, "doom scoop: a plate's words under the pointer"),
    (DS_FLAVOURS["lemon"], DS_WELL, False, "doom scoop: PRESS PLAY with a plate under the pointer"),

    # ── Arlesglad Caverns (§62) ──────────────────────────────────────────────
    (CAV_RAIL, CAV_ROCK,  False, "caverns: the h1, every heading, the backlink and every link on the rock"),
    (CAV_RAIL, CAV_WALL,  False, "caverns: the headings, links and bold runs on a ledge"),
    (CAV_RAIL, CAV_STEEL, False, "caverns: every room's name and link on the lift panel"),
    (CAV_LIME, CAV_ROCK,  False, "caverns: the lede and every paragraph on the rock"),
    (CAV_LIME, CAV_WALL,  False, "caverns: every paragraph on a ledge"),
    (CAV_LIME, CAV_STEEL, False, "caverns: what each level holds, on the panel"),
    (CAV_DIM,  CAV_ROCK,  False, "caverns: the trail line under the backlink"),
    (CAV_DIM,  CAV_STEEL, False, "caverns: each level's number and the line saying it is not open yet"),
    # A BUTTON IS HELD TO THE BODY THRESHOLD, the Jungle Room's quills rule:
    # it is aria-hidden decoration, and still a round thing you would read the
    # level off. Lit, it is the rail; not open yet, it is the fine print,
    # dashed, and the words on it are not dimmed.
    (CAV_RAIL, CAV_STEEL, True,  "caverns: a lit button's ring and its level"),
    (CAV_DIM,  CAV_STEEL, True,  "caverns: an unlit button's dashed ring and its level"),
    (CAV_RAIL, CAV_ROCK,  True,  "caverns: the focus ring, the rail along a ledge and the job marker"),

    # ── Stay Frosty (§63) ────────────────────────────────────────────────────
    (FRO_FROST, FRO_ROCK,  False, "frosty: the h1, the lede, and every word on the rock"),
    (FRO_FROST, FRO_LEDGE, False, "frosty: every heading and paragraph on a ledge, and the reading on the dial"),
    (FRO_MIST,  FRO_ROCK,  False, "frosty: the over-line, the trail, the line beside the dial and the credit"),
    (FRO_MIST,  FRO_LEDGE, False, "frosty: the Celsius reading on the dial and the list markers"),
    (CAV_RAIL,  FRO_ROCK,  False, "frosty: the backlink and every link on the rock"),
    (CAV_RAIL,  FRO_LEDGE, False, "frosty: every link on a ledge"),
    (FRO_FROST, FRO_ROCK,  True,  "frosty: the dial's ring, on the rock"),
    (CAV_RAIL,  FRO_ROCK,  True,  "frosty: the focus ring, the glints, and the job marker on the floor"),

    # ── Stay Breezy (§64) ────────────────────────────────────────────────────
    (BZ_INK,   BZ_WALL,  False, "breezy: the h1, the lede, every heading and paragraph on the wall"),
    (BZ_INK,   BZ_CARD,  False, "breezy: every fan's name and words, Ryan's words, the rules"),
    (BZ_INK,   BZ_ON,    False, "breezy: the same on a running fan's card, and the line saying it is on"),
    (BZ_INK2,  BZ_WALL,  False, "breezy: the over-line, the trail and the credit"),
    (BZ_INK2,  BZ_CARD,  False, "breezy: the note under the hall's controls and who said Ryan's words"),
    (BZ_BLADE, BZ_WALL,  False, "breezy: the backlink and every link on the wall"),
    (BZ_BLADE, BZ_CARD,  False, "breezy: every link on a card"),
    (BZ_CARD,  BZ_INK,   False, "breezy: the words on a switch and on Switch every fan off"),
    (BZ_CARD,  BZ_BLADE, False, "breezy: the words on a switch under the pointer and on the chosen speed"),
    (BZ_INK,   BZ_CARD,  True,  "breezy: every fan's body, hub and outline, and the focus ring"),
    (BZ_BLADE, BZ_CARD,  True,  "breezy: the blades, on a card"),
    (BZ_BLADE, BZ_ON,    True,  "breezy: the blades and the running card's border"),
    (BZ_RIBBON, BZ_CARD, True,  "breezy: the ribbon on a cage, and the rule over Ryan's words"),
    (BZ_RIBBON, BZ_ON,   True,  "breezy: the ribbon lifted on a running fan"),

    # ── Mycelium Munchies (§65) ──────────────────────────────────────────────
    (MYC_CREAM, MYC_DARK,  False, "mycelium: the h1, the lede, every heading and word on the dark"),
    (MYC_CREAM, MYC_STEEL, False, "mycelium: every dish on a steel card and every ledge"),
    (MYC_CREAM, MYC_PASS,  False, "mycelium: the house specialities on the pass"),
    (MYC_GREY,  MYC_DARK,  False, "mycelium: the over-line, the trail, each intro, where each crop grows"),
    (MYC_GREY,  MYC_STEEL, False, "mycelium: how each dish is cooked, on a card, and who the quotation is from"),
    (MYC_GREY,  MYC_PASS,  False, "mycelium: how each house speciality is cooked, on the pass"),
    (MYC_LAMP,  MYC_DARK,  False, "mycelium: the backlink and every link on the dark"),
    (MYC_LAMP,  MYC_STEEL, False, "mycelium: every link on a card or ledge"),
    (MYC_LAMP,  MYC_PASS,  True,  "mycelium: the heat lamp's line along the top of each plate"),
    (MYC_CREAM, MYC_DARK,  True,  "mycelium: the focus ring"),
    (MYC_GREY,  MYC_DARK,  True,  "mycelium: a grey oyster's cap beside its name"),
    (MYC_PINK,  MYC_DARK,  True,  "mycelium: a pink oyster's cap"),
    (MYC_GOLD,  MYC_DARK,  True,  "mycelium: a golden oyster's cap"),
    (MYC_BLUE,  MYC_DARK,  True,  "mycelium: a blue oyster's cap"),
    (MYC_TAN,   MYC_DARK,  True,  "mycelium: a brown mushroom's cap"),

    # ── Big Steep Fermentables (§66) ─────────────────────────────────────────
    (BS_CREAM, BS_ROCK,  False, "big steep: the h1, the lede and every word on the rock"),
    (BS_CREAM, BS_NICHE, False, "big steep: every house style's words, and each pour's label"),
    (BS_DIM,   BS_ROCK,  False, "big steep: the over-line, the trail and the credit"),
    (BS_DIM,   BS_NICHE, False, "big steep: what kind of drink, and how each pour is made"),
    (BS_STRAW, BS_ROCK,  False, "big steep: the backlink and every link on the rock"),
    (BS_STRAW, BS_NICHE, False, "big steep: every strength, the number read before the pour, and links on a ledge"),
    (BS_DIM,   BS_NICHE, True,  "big steep: the outline of each pour's box, the same on both"),
    (BS_STRAW, BS_ROCK,  True,  "big steep: the focus ring"),
    (BS_AMBER, BS_NICHE, True,  "big steep: an amber vessel, lit from behind"),
    (BS_HAZE,  BS_NICHE, True,  "big steep: a pale wine's bottle, lit from behind"),

    # ── Glow Go Gee Gaws (§67) ───────────────────────────────────────────────
    (GG_TEXT, GG_DARK,  False, "glow: the h1, the lede and every word in the shop"),
    (GG_TEXT, GG_SHELF, False, "glow: every toy's name and words, and the line saying what state it is in"),
    (GG_DIM,  GG_DARK,  False, "glow: the over-line, the trail, the note by the rail and the credit"),
    (GG_DIM,  GG_SHELF, False, "glow: how long each toy glows, on its shelf"),
    (GG_LINK, GG_DARK,  False, "glow: the backlink and every link in the shop"),
    (GG_LINK, GG_SHELF, False, "glow: every link on a shelf or ledge"),
    (GG_DARK, GG_TEXT,  False, "glow: a button's words under the pointer"),
    (GG_DIM,  GG_SHELF, True,  "glow: a dark toy's outline, which is how a toy with no light in it is seen"),
    (GG_LINK, GG_DARK,  True,  "glow: the focus ring"),

    # ── Rebellion Rave Room (§68) ────────────────────────────────────────────
    (RR_TEXT,   RR_HANGAR, False, "rave: the lede, every heading, the warning's words and every bold run"),
    (RR_TEXT,   RR_DECK,   False, "rave: the same in the ante-chamber, on the rig and in every channel"),
    (RR_DIM,    RR_HANGAR, False, "rave: every paragraph the room does not emphasise, and the trail"),
    (RR_DIM,    RR_DECK,   False, "rave: each channel's by-line, the desk's label and the house rules"),
    (RR_HAZARD, RR_HANGAR, False, "rave: the h1, every link, the warning's heading and its bold runs"),
    (RR_HAZARD, RR_DECK,   False, "rave: every link on a deck and the channel numbers"),
    (RR_HANGAR, RR_HAZARD, False, "rave: the words on the Stop buttons and on yes, start the strobe"),
    (RR_LASER,  RR_HANGAR, False, "rave: the line under the h1 and every control on the rig and the screen"),
    (RR_LASER,  RR_DECK,   False, "rave: the rig's switches and every hover state on a deck"),
    (RR_HANGAR, RR_LASER,  False, "rave: a switch's words once it is on"),
    (RR_MAGENTA, RR_HANGAR, True, "rave: the magenta beams and the DJ booth's front, drawn in the haze"),
    (RR_CYAN,   RR_HANGAR, True,  "rave: the cyan beams and the moving heads' lenses"),
    (RR_LASER,  RR_HANGAR, True,  "rave: the green beams"),
    (RR_HAZARD, RR_HANGAR, True,  "rave: the job marker, a foam earplug on the hangar floor"),

    # ── The Cooldown Room (§69) ──────────────────────────────────────────────
    (COOL_TEXT,  COOL_ROOM,  False, "cooldown: the lede, every heading and every bold run"),
    (COOL_TEXT,  COOL_COUCH, False, "cooldown: the same on every panel"),
    (COOL_DIM,   COOL_ROOM,  False, "cooldown: the over-line, the trail and every plain paragraph"),
    (COOL_DIM,   COOL_COUCH, False, "cooldown: every plain paragraph on a panel"),
    (COOL_MINT,  COOL_ROOM,  False, "cooldown: every link and the backlink"),
    (COOL_MINT,  COOL_COUCH, False, "cooldown: every link on a panel and the list markers"),
    (COOL_CORAL, COOL_ROOM,  False, "cooldown: the h1 and every hover state"),
    (COOL_CORAL, COOL_COUCH, False, "cooldown: a hover state on a panel"),
    (COOL_INK,   COOL_GLASS, False, "cooldown: every snack's name, how it feels and what drops, on the lit glass"),
    (COOL_INK2,  COOL_GLASS, False, "cooldown: every slot's code, who made it and what is in it"),
    (COOL_INK,   COOL_GLASS, True,  "cooldown: the focus ring on a slot, which is a pale card in a dark room"),
    (COOL_INK2,  COOL_GLASS, True,  "cooldown: the edge of every slot"),
    (COOL_TEXT,  COOL_CABINET, False, "cooldown: the line across the top of the machine"),
    (COOL_MINT,  COOL_SHADE, False, "cooldown: the machine's readout"),
    (COOL_TEXT,  COOL_SHADE, False, "cooldown: what is in the tray"),
    (COOL_DIM,   COOL_SHADE, False, "cooldown: the tray's label"),
    (COOL_MINT,  COOL_ROOM,  True,  "cooldown: the job marker, a bottle cap under a couch"),
    # ── The Events Room (§71) ────────────────────────────────────────────────
    (WR_TEXT,  WR_STONE, False, "events room: every paragraph on the wall, the headings, the lede, what you type in the name box, and a card's play plate set into the stone"),
    (WR_DIM,   WR_STONE, False, "events room: the over-line, the trail and the credits"),
    (WR_BRASS, WR_STONE, False, "events room: every link on the wall, the backlink, and PRESS PLAY on a card's plate"),
    (WR_TEXT,  WR_LIME,  False, "events room: the call panel's words, its label and what it says back, and on the same whitewash the screen's plate and every card on the rack"),
    (WR_DIM,   WR_LIME,  False, "events room: the call's fine print, and the channel on each card"),
    (WR_BRASS, WR_LIME,  False, "events room: a link in the call panel, and PRESS PLAY on the screen"),
    (WR_DIM,   WR_LIME,  True,  "events room: the edge of the name box, and of the screen's plate, against the whitewash"),
    (WR_INK,   WR_LIT,   False, "events room: the light list, on the chart table in the lamp's column"),
    (WR_FLARE, WR_LIT,   False, "events room: every link on the light list and the dot before each light's character"),
    (WR_INK,   WR_LIT,   True,  "events room: the focus ring on the light list, a pale ground in a dark room"),
    (WR_INK,   WR_BRASS, False, "events room: Knock on the door, Join the call, and the rack's Put it on the screen and put-back buttons"),
    (WR_INK,   WR_TEXT,  False, "events room: a button's hover"),
    (WR_BRASS, WR_STONE, True,  "events room: the job marker, a spare lamp mantle by the chart table"),
    # ── The Operations Room (§72) ────────────────────────────────────────────
    (OP_TEXT,   OP_CONCRETE, False, "operations room: every paragraph on the concrete, the headings, the lede, and what you type in the name box"),
    (OP_DIM,    OP_CONCRETE, False, "operations room: the over-line, the trail and the credits"),
    (OP_YELLOW, OP_CONCRETE, False, "operations room: every link on the concrete, the backlink and the door's own line under the name"),
    (OP_TEXT,   OP_WALL,     False, "operations room: the call panel's words, its label and what it says back"),
    (OP_DIM,    OP_WALL,     False, "operations room: the call's fine print"),
    (OP_YELLOW, OP_WALL,     False, "operations room: a link in the call panel, and its edge"),
    (OP_DIM,    OP_WALL,     True,  "operations room: the edge of the name box, against the panel"),
    (OP_INK,    OP_SHEET,    False, "operations room: the log sheet"),
    (OP_RED,    OP_SHEET,    False, "operations room: every link on the log sheet"),
    (OP_INK,    OP_SHEET,    True,  "operations room: the focus ring on the log sheet, a pale ground in a dark room"),
    (OP_INK,    OP_YELLOW,   False, "operations room: Knock on the door and Join the call"),
    (OP_INK,    OP_TEXT,     False, "operations room: a button's hover"),
    (OP_BRASS,  OP_CONCRETE, True,  "operations room: the job marker, a brass valve tag on the floor"),
    # ── The Editorial Room (§73) ─────────────────────────────────────────────
    (ED_TEXT, ED_STUDIO, False, "editorial room: every paragraph in the studio, the headings, the lede, and what you type in the name box"),
    (ED_DIM,  ED_STUDIO, False, "editorial room: the over-line, the trail and the credits"),
    (ED_CYAN, ED_STUDIO, False, "editorial room: every link in the studio and the backlink"),
    (ED_TEXT, ED_DESK,   False, "editorial room: the call panel's words, its label and what it says back"),
    (ED_DIM,  ED_DESK,   False, "editorial room: the call's fine print"),
    (ED_CYAN, ED_DESK,   False, "editorial room: a link in the call panel"),
    (ED_DIM,  ED_DESK,   True,  "editorial room: the edge of the name box, against the panel"),
    (ED_INK,  ED_GLOW,   False, "editorial room: the proof on the light table, and its crop marks"),
    (ED_MAG,  ED_GLOW,   False, "editorial room: every link on the proof"),
    (ED_INK,  ED_GLOW,   True,  "editorial room: the focus ring on the proof, a pale ground in a dark room"),
    (ED_INK,  ED_CYAN,   False, "editorial room: Knock on the door and Join the call"),
    (ED_INK,  ED_TEXT,   False, "editorial room: a button's hover"),
    (ED_CYAN, ED_STUDIO, True,  "editorial room: the job marker, a loupe left on the proofs"),
    # ── The Watering Hole (§74) ──────────────────────────────────────────────
    (WH_INK,   WH_SAND,  False, "watering hole: every paragraph on the sand, the headings, the lede, the norms and the now-showing line"),
    (WH_DIM,   WH_SAND,  False, "watering hole: the over-line, the trail and the credits"),
    (WH_WATER, WH_SAND,  False, "watering hole: every link on the sand and the backlink"),
    (WH_RUST,  WH_SAND,  False, "watering hole: a link's hover"),
    (WH_INK,   WH_SAND,  True,  "watering hole: the focus ring, which is the room's ink on a pale room"),
    (WH_INK,   WH_BOARD, False, "watering hole: a cam's name and note on its board"),
    (WH_DIM,   WH_BOARD, False, "watering hole: a cam's channel on its board"),
    (WH_WATER, WH_BOARD, False, "watering hole: a link on a board"),
    (WH_INK,   WH_PANEL, False, "watering hole: the call panel's words and what it says back"),
    (WH_DIM,   WH_PANEL, False, "watering hole: the call's fine print"),
    (WH_WATER, WH_PANEL, False, "watering hole: a link in the call panel"),
    (WH_BOARD, WH_INK,   False, "watering hole: the words on every play plate and on the screen"),
    (WH_DUNE,  WH_INK,   False, "watering hole: PRESS PLAY on every plate"),
    (WH_BOARD, WH_WATER, False, "watering hole: every button, and a plate's hover"),
    (WH_BOARD, WH_RUST,  False, "watering hole: a button's hover"),
    (WH_WATER, WH_SAND,  True,  "watering hole: the job marker, an ostrich feather against a stone"),
    # ── The Campfire (§75) ───────────────────────────────────────────────────
    (CF_TEXT,  CF_NIGHT, False, "campfire: every paragraph in the night, the headings, the lede, the norms and the now-showing line"),
    (CF_DIM,   CF_NIGHT, False, "campfire: the over-line, the trail and the credits"),
    (CF_FIRE,  CF_NIGHT, False, "campfire: every link in the night and the backlink"),
    (CF_EMBER, CF_NIGHT, False, "campfire: a link's hover"),
    (CF_TEXT,  CF_LOG,   False, "campfire: a fire's name and note on its card, the call panel's words, and the words on every play plate"),
    (CF_DIM,   CF_LOG,   False, "campfire: a fire's channel on its card, and the call's fine print"),
    (CF_FIRE,  CF_LOG,   False, "campfire: a link on a card or in the call panel, and PRESS PLAY on every plate"),
    (CF_EMBER, CF_LOG,   False, "campfire: a link's hover on a card"),
    (CF_TEXT,  CF_LIT,   False, "campfire: a play plate's words while it is hovered"),
    (CF_FIRE,  CF_LIT,   False, "campfire: PRESS PLAY while its plate is hovered"),
    (CF_NIGHT, CF_FIRE,  False, "campfire: every button"),
    (CF_NIGHT, CF_FLAME, False, "campfire: a button's hover"),
    (CF_FIRE,  CF_NIGHT, True,  "campfire: the job marker, a toasting stick against a log"),
    # ── The Cave (§76) ───────────────────────────────────────────────────────
    (CV_TEXT, CV_DEEP,  False, "cave: every paragraph on the ice, the headings, the lede, the norms and the now-showing line"),
    (CV_DIM,  CV_DEEP,  False, "cave: the over-line, the trail and the credits"),
    (CV_LINK, CV_DEEP,  False, "cave: every link on the ice and the backlink"),
    (CV_TEXT, CV_SHELF, False, "cave: a cave's name and note on its card, the call panel's words, and the words on every play plate"),
    (CV_DIM,  CV_SHELF, False, "cave: a cave's channel on its card, and the call's fine print"),
    (CV_LINK, CV_SHELF, False, "cave: a link on a card or in the call panel, and PRESS PLAY on every plate"),
    (CV_TEXT, CV_SEAM,  False, "cave: a play plate's words while it is hovered"),
    (CV_LINK, CV_SEAM,  False, "cave: PRESS PLAY while its plate is hovered"),
    (CV_DEEP, CV_LINK,  False, "cave: every button"),
    (CV_DEEP, CV_CRACK, False, "cave: a button's hover"),
    (CV_LINK, CV_DEEP,  True,  "cave: the job marker, a mitten dropped on the ice"),
    (TH_TEXT, TH_SHADE, False, "town hall: every paragraph in the hall's shade, the h1, the headings, the lede, and the street door's name"),
    (TH_DIM,  TH_SHADE, False, "town hall: the over-line, the trail, the credits and the street door's blurb"),
    (TH_LINK, TH_SHADE, False, "town hall: every link and the backlink, and the street door's knock"),
    (TH_TEXT, TH_WALL,  False, "town hall: a door's name and its line on the drum wall"),
    (TH_DIM,  TH_WALL,  False, "town hall: who can talk behind a door, and NOT OPEN YET"),
    (TH_LINK, TH_WALL,  False, "town hall: GO IN on an open door"),
    (TH_SUN,  TH_SHADE, True,  "town hall: the focus ring, the colour of the disc of sun"),
    (TH_SUN,  TH_WALL,  True,  "town hall: the focus ring on a door, and an open door's frame while it is hovered"),
    (TH_LINK, TH_SHADE, True,  "town hall: the job marker, a gavel left on the floor"),
    (FB_INK,   FB_WATER,   False, "fishbowl: every paragraph, the h1, the headings and the lede"),
    (FB_INK2,  FB_WATER,   False, "fishbowl: the over-line, the trail and the credits"),
    (FB_LINK,  FB_WATER,   False, "fishbowl: every link and the backlink"),
    (FB_INK,   FB_SHALLOW, False, "fishbowl: the call panel's words"),
    (FB_INK2,  FB_SHALLOW, False, "fishbowl: the call's fine print"),
    (FB_LINK,  FB_SHALLOW, False, "fishbowl: a link in the call panel"),
    (FB_WATER, FB_INK,     False, "fishbowl: the join button"),
    (FB_WATER, FB_LINK,    False, "fishbowl: the join button while it is hovered"),
    (FB_INK,   FB_WATER,   True,  "fishbowl: the focus ring"),
    (FB_INK,   FB_SHALLOW, True,  "fishbowl: the focus ring on the call panel"),
    (FB_LINK,  FB_WATER,   True,  "fishbowl: the job marker, a flake of fish food on the sill"),
    (DR_TEXT, DR_DARK,  False, "directors: every paragraph, the h1, the headings and the lede"),
    (DR_DIM,  DR_DARK,  False, "directors: the over-line, the trail, where the list was read, and the credits"),
    (DR_LINK, DR_DARK,  False, "directors: every link and the backlink"),
    (DR_TEXT, DR_PANEL, False, "directors: a director's title, and the call panel's words"),
    (DR_LINK, DR_PANEL, False, "directors: a director's name, linked, and a link in the call panel"),
    (DR_DIM,  DR_PANEL, False, "directors: the call's fine print"),
    (DR_DARK, DR_PANE,  False, "directors: the join button, for the base"),
    (DR_DARK, DR_LINK,  False, "directors: the join button while it is hovered"),
    (DR_PANE, DR_DARK,  True,  "directors: the focus ring"),
    (DR_PANE, DR_PANEL, True,  "directors: the focus ring on a panel"),
    (DR_LINK, DR_DARK,  True,  "directors: the job marker, a key left inside the door"),
    (BD_TEXT, BD_ROOM,  False, "board: every paragraph, the h1, the headings and the lede"),
    (BD_DIM,  BD_ROOM,  False, "board: the over-line, the trail, where the list was read, and the credits"),
    (BD_LINK, BD_ROOM,  False, "board: every link and the backlink"),
    (BD_TEXT, BD_TABLE, False, "board: a board member's title, and the call panel's words"),
    (BD_LINK, BD_TABLE, False, "board: a board member's name, linked, and a link in the call panel"),
    (BD_DIM,  BD_TABLE, False, "board: the call's fine print"),
    (BD_ROOM, BD_POOL,  False, "board: the join button, for the base"),
    (BD_ROOM, BD_LINK,  False, "board: the join button while it is hovered"),
    (BD_POOL, BD_ROOM,  True,  "board: the focus ring"),
    (BD_POOL, BD_TABLE, True,  "board: the focus ring on a place at the table"),
    (BD_LINK, BD_ROOM,  True,  "board: the job marker, a pencil rolled off the table"),
    (MD_TEXT, MD_DARK,  False, "moderators: every paragraph, the h1, the headings and the lede"),
    (MD_DIM,  MD_DARK,  False, "moderators: the over-line, the trail and the credits"),
    (MD_LINK, MD_DARK,  False, "moderators: every link and the backlink"),
    (MD_TEXT, MD_PANEL, False, "moderators: the call panel's words"),
    (MD_DIM,  MD_PANEL, False, "moderators: the call's fine print"),
    (MD_LINK, MD_PANEL, False, "moderators: a link in the call panel"),
    (MD_DARK, MD_LINK,  False, "moderators: the join button, for the base"),
    (MD_DARK, MD_TEXT,  False, "moderators: the join button while it is hovered"),
    (MD_LINK, MD_DARK,  True,  "moderators: the focus ring"),
    (MD_LINK, MD_PANEL, True,  "moderators: the focus ring on the call panel"),
    (MD_LINK, MD_DARK,  True,  "moderators: the job marker, a spare fuse"),
    (ES_TEXT, ES_DARK,  False, "executive session: every paragraph, the h1, the headings and the lede"),
    (ES_DIM,  ES_DARK,  False, "executive session: the over-line, the trail, where the list was read, and the credits"),
    (ES_LINK, ES_DARK,  False, "executive session: every link and the backlink"),
    (ES_TEXT, ES_PANEL, False, "executive session: a board member's title, and the call panel's words"),
    (ES_LINK, ES_PANEL, False, "executive session: a board member's name, linked, and a link in the call panel"),
    (ES_DIM,  ES_PANEL, False, "executive session: the call's fine print"),
    (ES_DARK, ES_LINK,  False, "executive session: the join button, for the board"),
    (ES_DARK, ES_TEXT,  False, "executive session: the join button while it is hovered"),
    (ES_LINK, ES_DARK,  True,  "executive session: the focus ring"),
    (ES_LINK, ES_PANEL, True,  "executive session: the focus ring on a panel"),
    (ES_LINK, ES_DARK,  True,  "executive session: the job marker, a folded note"),
    (MUD_TEXT,  MUD_GROUND, False, "mud room: every paragraph, the lede, the house rules and the door's blurb on the street"),
    (MUD_SKY,   MUD_GROUND, False, "mud room: the h1, every heading, every bold run and the door's name"),
    (MUD_DIM,   MUD_GROUND, False, "mud room: the trail, the over-line, the fine print and every label in the guidebook"),
    (MUD_GLASS, MUD_GROUND, False, "mud room: every link and the backlink"),
    (MUD_WELLY, MUD_GROUND, False, "mud room: every hover, every word of code in How to play, and the door's knock"),
    (MUD_TEXT,  MUD_BANK,   False, "mud room: where you are, beside the map"),
    (MUD_SKY,   MUD_BANK,   False, "mud room: the name of the place you are in"),
    (MUD_DIM,   MUD_BANK,   False, "mud room: the tide line and every label on the panel"),
    (MUD_GLASS, MUD_BANK,   False, "mud room: a link in a place's words on the panel"),
    (MUD_TEXT,  MUD_DEEP,   False, "mud room: every button and every line in the log"),
    (MUD_SKY,   MUD_DEEP,   False, "mud room: what you type, a button under the pointer, and every name on the map on its halo"),
    (MUD_DIM,   MUD_DEEP,   False, "mud room: a way on that is closed just now, the placeholder, and the question mark on the map"),
    (MUD_GLASS, MUD_DEEP,   False, "mud room: a glossary link in the log, and the way out the front door"),
    (MUD_WELLY, MUD_DEEP,   False, "mud room: the prompt, and every command echoed into the log"),
    (MUD_WELLY, MUD_DEEP,   True,  "mud room: the footprint on the map, which is you, on its dark disc"),
    (MUD_DIM,   MUD_DEEP,   True,  "mud room: the edge of every button, and the dashed ring round a place you have not reached"),
    (MUD_WELLY, MUD_GROUND, True,  "mud room: the job marker, a yellow welly by the back door, held to the body threshold"),
] + [
    (hexv, ground, True, f"glow: a toy glowing {name}, just charged")
    for name, hexv in GG_GLOWS.items() for ground in (GG_DARK, GG_SHELF)
] + [
] + [
    pair for name, flav in DS_FLAVOURS.items() for pair in (
        (DS_INK,     flav, False, f"doom scoop: the {name} tub -- its day, its flavour, every headline, "
                                  "the group and source names"),
        (DS_INK2,    flav, False, f"doom scoop: the {name} tub -- its window, every time and runtime, why "
                                  "a door is a door, and the lines at its foot"),
        (DS_INKLINK, flav, False, f"doom scoop: the {name} tub -- the source links and the doors out to "
                                  "YouTube"),
        (DS_INK,     flav, True,  f"doom scoop: the focus ring inside the {name} tub, and a play plate's "
                                  "edge against it"),
        (flav,    DS_WELL, True,  f"doom scoop: the {name} tub against the cabinet's well"),
    )
] + [

    # ── The Broadsheet Broadside (§60) ───────────────────────────────────────
    (BB_BONE,  BB_HULL,  False, "broadside: every word of ours on the hull -- the lede, the articles, "
                                "whose this all is, the line under the name"),
    (BB_DIM,   BB_HULL,  False, "broadside: the trail, the line over the name, each sheet's moment, "
                                "the type credit, and the street door's blurb"),
    (BB_OCHRE, BB_HULL,  False, "broadside: the name, every heading and link, the print button, the "
                                "knock and name on the street door, and the focus ring on the hull"),
    (BB_HULL,  BB_OCHRE, False, "broadside: the print button's words under the pointer"),
    (BB_INK,   BB_PAPER, False, "broadside: the sheet's ink -- titles, claim lines, links, mottoes"),
    (BB_INK2,  BB_PAPER, False, "broadside: the sheet's secondary prose, panels, lists and sources"),
    (BB_INK3,  BB_PAPER, False, "broadside: the sheet's small print -- credits and the foot"),
    *[(ink, BB_PAPER, False, f"broadside: {sid}'s spot ink on the sheet, read out of "
                             "data/broadside.json -- headings, the side labels, the claim's "
                             "stress, and the focus ring on the paper") for sid, ink in BB_SPOTS],

    # ── Plural Mural (§54) ───────────────────────────────────────────────────
    (PM_LINE,   PM_ROAD,   False, "plural mural: every word -- the trail, the lines over and under "
                                  "the h1, what is on the wall now, the lede, the list, how to "
                                  "propose one, how the wall works -- and the blurb on the street door"),
    (PM_YELLOW, PM_ROAD,   False, "plural mural: the h1, every h2, every link, the backlink, the "
                                  "focus ring, the name and the knock on the street door, and the "
                                  "job marker, a paint tin lid"),
    (PM_ROAD,   PM_YELLOW, False, "plural mural: every button's words, and ON THE WALL NOW"),
    (PM_ROAD,   PM_LINE,   False, "plural mural: a button under the pointer, and the hold while it holds"),
    # The chalkboard (Helen Edgar's idea, 2026-09-25): a slate in a frame on the
    # pavement. The notes are chalk on the slate; who wrote each one is in the
    # yellow; the box you write in is road on the markings' white.
    ("#ECEAE2", "#26312D", False, "plural mural: every note on the chalkboard, and what the board "
                                  "says while it is reading, empty, or out of reach; the focus ring "
                                  "on a rub-out button"),
    (PM_YELLOW, "#26312D", False, "plural mural: who chalked each note, and when"),
    (PM_ROAD,   PM_LINE,   False, "plural mural: what you type in the chalkboard's box"),

    # ── Pando Calrissian (§84) ───────────────────────────────────────────────
    # A hillside of aspen after sunset. Every word is bark or alpenglow on the
    # valley's shade, and NONE IS GOLD, which is what keeps it off the Chappell.
    ("#ECE8DC", "#22304A", False, "pando: every word -- the trail's neighbours, the lede, the "
                                  "count, how the tree grows, the real one, the name -- and the "
                                  "blurb on the street door"),
    ("#B4BCC9", "#22304A", False, "pando: the trail, the lines over and under the h1, the words "
                                  "for what the grove shows, and the floor line under the marker"),
    ("#F4A98E", "#22304A", False, "pando: the h1, every h2, every link, the backlink, the focus "
                                  "ring, the number in the count, the name and the knock on the "
                                  "street door"),
    ("#22304A", "#F4A98E", False, "pando: every button's words"),
    ("#22304A", "#ECE8DC", False, "pando: a button under the pointer, and what you type on the fence"),
    ("#22304A", "#B4BCC9", False, "pando: the can while the ground is still soaking"),
    # The fence round the new growth: a board on wire, with the chalkboard's rules.
    ("#ECE8DC", "#2C3B57", False, "pando: every note on the fence, and what it says while it is "
                                  "reading, empty or out of reach"),
    ("#B4BCC9", "#2C3B57", False, "pando: who pinned each note, and when"),
    ("#F4A98E", "#2C3B57", False, "pando: the focus ring on a take-down button on the fence"),
    # The job marker, a fallen aspen leaf, held at the body threshold.
    ("#E2B04A", "#22304A", False, "pando: the job marker, a gold aspen leaf at the foot of the fence"),

    # ── The Fridge of Sighs (§85) ────────────────────────────────────────────
    # A turquoise fridge door with the window behind you lying down it. Every
    # word on the door is dark ink on the enamel; on the window's reflection it
    # only gets better. Every magnet is dark type on white.
    ("#0F2322", "#4FB3AA", False, "fridge: every word on the door -- the lede, the headings, the "
                                  "rules, the name and the credit -- the focus ring, and the street door"),
    ("#0F2322", "#86CEC6", False, "fridge: the same words where the window's reflection lies under them"),
    ("#16403C", "#4FB3AA", False, "fridge: the trail, and when each sentence was finished"),
    ("#4A0F2E", "#4FB3AA", False, "fridge: every link, the backlink and the knock on the street door"),
    ("#4A0F2E", "#86CEC6", False, "fridge: a link on the window's reflection"),
    ("#161616", "#FBF8EF", False, "fridge: the word on every magnet, the name's magnets, and what you "
                                  "type on the blank one"),
    ("#FBF8EF", "#0F2322", False, "fridge: every button's words"),
    ("#FBF8EF", "#4A0F2E", False, "fridge: a button under the pointer"),
    ("#0F2322", "#4FB3AA", False, "fridge: the job marker, a blank magnet at the foot of the door"),

    # ── Count Me In (§86) ────────────────────────────────────────────────────
    # A public building's stairwell: eau de nil over a dark gloss dado. Every
    # word stands on the pale wall; the step numbers, the headings and the lift
    # are the dado's paint, and so is every button, because the lift is the
    # stair's own.
    ("#18231B", "#C9E6C4", False, "stair: every word -- the lede, the rules, where the stair has got "
                                  "to, what you are told after a step -- and the blurb on the street door"),
    ("#3C4F41", "#C9E6C4", False, "stair: the trail"),
    ("#6B1D3C", "#C9E6C4", False, "stair: every link, the backlink and the knock on the street door"),
    ("#20483A", "#C9E6C4", False, "stair: the step number stencilled on the wall, the h1, every h2, "
                                  "the edges of the two ways up, the name on the street door, and the "
                                  "job marker, the lift's call button"),
    ("#F4F6EF", "#20483A", False, "stair: the words on both buttons, the step's and the lift's"),
    ("#F4F6EF", "#6B1D3C", False, "stair: a button under the pointer"),
    ("#F4F6EF", "#3C4F41", False, "stair: a button while the step is being taken"),
    ("#18231B", "#F4F6EF", False, "stair: the number you type in the box"),

    # ── Rescue A Cat (§87) ───────────────────────────────────────────────────
    # A street with the lights out. Every word is on the dark or on the shelter's
    # floor; the only colour is eyeshine, which is every link, heading and
    # button. No word is ever on the torch's pool.
    ("#EFE9DB", "#050818", False, "cats: every word -- the lede, where the cat is, the rules, what you "
                                  "are told after a rescue -- and the blurb on the street door"),
    ("#A9B0B9", "#050818", False, "cats: the trail, the lines over and under the h1, and the job "
                                  "marker, a torch left on the kerb"),
    ("#CFE35B", "#050818", False, "cats: the h1, every h2, every link, the backlink, the focus ring, "
                                  "the name and the knock on the street door"),
    ("#EFE9DB", "#121A34", False, "cats: what each cat is like and where it was found, on its card"),
    ("#A9B0B9", "#121A34", False, "cats: when each cat came in"),
    ("#CFE35B", "#121A34", False, "cats: each cat's name on its card, and the focus ring there"),
    ("#050818", "#CFE35B", False, "cats: every button's words"),
    ("#050818", "#EFE9DB", False, "cats: a button under the pointer, and the name you type"),
    ("#050818", "#A9B0B9", False, "cats: the button while a rescue is on its way"),

    # ── Rescue A Dog (§88) ───────────────────────────────────────────────────
    # The park the morning after snow. Every word is on the snow or on the
    # kennels' paper; the red is a collar, every link and every button.
    ("#1B2233", "#E4EEFA", False, "dogs: every word -- the lede, where the dog is, the rules, what you "
                                  "are told -- the h1, every h2, and the street door's name and blurb"),
    ("#3E4C62", "#E4EEFA", False, "dogs: the trail and the lines over and under the h1"),
    ("#A3261B", "#E4EEFA", False, "dogs: every link, the backlink, the knock on the street door, and the "
                                  "job marker, a red lead in the snow"),
    ("#1B2233", "#F7FAFE", False, "dogs: each dog's name and what they are like, on their card, and the "
                                  "name you type"),
    ("#3E4C62", "#F7FAFE", False, "dogs: when each dog came in or was adopted"),
    ("#A3261B", "#F7FAFE", False, "dogs: the focus ring on a card's button"),
    ("#E4EEFA", "#A3261B", False, "dogs: every button's words"),
    ("#E4EEFA", "#1B2233", False, "dogs: a button under the pointer, and a month's button while it is open"),
    ("#E4EEFA", "#3E4C62", False, "dogs: a button while it is on its way"),

    # ── The Brass Tacks Board (§90) ──────────────────────────────────────────
    # Pale words on the verdigris wall, engraved dark words on every brass plate.
    ("#E4EFE8", "#173733", False, "brass tacks: every word on the wall -- the lede, the rules, what you are "
                                  "told -- the h1, every h2, the form's labels, and the job marker's floor"),
    ("#A8C5BB", "#173733", False, "brass tacks: the trail, the lines over and under the h1, and the form's hints"),
    ("#F3C86E", "#173733", False, "brass tacks: every link on the wall, the backlink, the focus ring on the wall, "
                                  "and the job marker, a tack fallen on the pavement"),
    ("#21180A", "#F3C86E", False, "brass tacks: every button's words on the wall"),
    ("#21180A", "#E4EFE8", False, "brass tacks: a button under the pointer, and what is typed in the form"),
    ("#21180A", "#A8C5BB", False, "brass tacks: a button while it is on its way"),
    ("#21180A", "#D6B163", False, "brass tacks: every word engraved on a plate -- its title, its words, its "
                                  "headings, its tables -- and the focus ring on a plate"),
    ("#4C3913", "#D6B163", False, "brass tacks: who posted it and when, a link's address after it, and the "
                                  "preview's label"),
    ("#6A260B", "#D6B163", False, "brass tacks: every link on a plate"),
    ("#21180A", "#C8A253", False, "brass tacks: code on a plate"),
    ("#D6B163", "#21180A", False, "brass tacks: a plate's own buttons, brass on the engraving's dark"),
    ("#D6B163", "#4C3913", False, "brass tacks: a plate's button under the pointer"),
    # The plate on the street, in the street's orange, which no other furniture wears.
    ("#FF8A00", "#241d33", False, "street: THE BRASS TACKS BOARD on its plate on the pavement"),
    ("#FF8A00", "#15121f", False, "street: THE BRASS TACKS BOARD, under the pointer"),

    # ── Rescue Small Animals (§89) ───────────────────────────────────────────
    # Under the floorboards. Every word between the cards is pale on the dust;
    # every word on a card is dark ink on a strip of daylight.
    ("#E6E2D6", "#1C2024", False, "smalls: every word on the dust -- the lede, where the animal is, the "
                                  "rules, what you are told -- the h1, every h2, and the street door's "
                                  "name and blurb"),
    ("#AEAB9F", "#1C2024", False, "smalls: the trail, the lines over and under the h1, and the floor line "
                                  "under the job marker"),
    ("#F0B83C", "#1C2024", False, "smalls: every link, the backlink, the knock on the street door, and the "
                                  "focus ring on the dust"),
    ("#1A1D21", "#EDE6D3", False, "smalls: each animal's name and what they are like, on their card, the "
                                  "name you type, and the focus ring on a card"),
    ("#474B51", "#EDE6D3", False, "smalls: when each animal came in or was adopted"),
    ("#1A1D21", "#F0B83C", False, "smalls: every button's words"),
    ("#1A1D21", "#E6E2D6", False, "smalls: a button under the pointer, and a month's button while it is open"),
    ("#EDE6D3", "#1A1D21", False, "smalls: a card's button under the pointer"),
    ("#1A1D21", "#AEAB9F", False, "smalls: a button while it is on its way"),

    # ── The Open Notebook (§91) ──────────────────────────────────────────────
    # A dot-grid page that has lain open under a window all day. Every word is
    # fineliner on the paper or on an index card taped to it; links are a
    # fountain pen's blue; the laptop is the ground of every play button. The
    # dot grid is a layer behind the words (see ORNAMENT), so every word here is
    # measured against the flat paper by check-contrast-live.py as well.
    ("#1F2128", "#FBFAF5", False, "notebook: every word -- Ryan's piece, the lede, the questions, "
                                  "the h1 and every heading in Doto, the house rules -- and the "
                                  "name and blurb on the street door, and the job marker, a roll "
                                  "of washi tape, by its outline; the sticker drawer's face picker, "
                                  "its choices, its credit and what each sheet says is on it"),
    ("#1F2128", "#FEFEFC", False, "notebook: every word on an index card -- a video's title, the "
                                  "index, the three parts of L★S, both buttons that move a film, "
                                  "the sticker drawer's labels and its Save buttons"),
    ("#4E525C", "#FBFAF5", False, "notebook: the trail, the byline over the piece, when the log was "
                                  "filled, a channel's note that its feed fell short"),
    ("#4E525C", "#FEFEFC", False, "notebook: the line under a video's title, what the piece called "
                                  "a retitled one, why a door is a door, the index's note"),
    ("#2443A0", "#FBFAF5", False, "notebook: every link, the backlink, the knock on the street door, "
                                  "and the focus ring"),
    ("#2443A0", "#FEFEFC", False, "notebook: a link on a card -- Watch on YouTube on a door, the "
                                  "index's links"),
    ("#FBFAF5", "#23262E", False, "notebook: the words on every play button and on the laptop "
                                  "while nothing is on it"),
    ("#F2DE9B", "#23262E", False, "notebook: PRESS PLAY on every button, and The laptop. on the "
                                  "empty screen"),
    ("#FBFAF5", "#2443A0", False, "notebook: a play button's words under the pointer"),
    ("#F2DE9B", "#2443A0", False, "notebook: PRESS PLAY under the pointer"),
    ("#1F2128", "#BED5EB", False, "notebook: a button that moves a film, under the pointer, and "
                                  "every button in the sticker drawer under the pointer"),
    ("#1F2128", "#F2DE9B", False, "notebook: the line in the margin of Ryan's piece saying a list "
                                  "of videos was migrated to the collection, on its strip of tape, "
                                  "and the chosen size and sheet in the sticker drawer, which also "
                                  "wear the filled dot"),
    ("#2443A0", "#F2DE9B", False, "notebook: the link to a shelf on that same strip of tape"),
    # The stickers' own two colours, drawn on a canvas and so seen by neither
    # this list's reader nor the live one: the word on every label, in the
    # drawer's preview and on every sheet it saves, black on the white label.
    ("#000000", "#FFFFFF", False, "notebook: every word on a sticker, black on its white label"),
    ("#4E525C", "#D4CEBF", False, "notebook: the hours written under the drawing of the day, on the "
                                  "page in shade"),

    # ── Learning Large (§92) ─────────────────────────────────────────────────
    # A glasshouse at night under red and blue grow lamps. Every word stands on
    # a flat ground: the night, a seed tray, the bench screen, a lit play button
    # or a white plant label lit pink. The glow is in the drawing and under the
    # lamp bars, never behind a sentence, and nothing here is green (the room's
    # tool refuses one).
    ("#F8EAF6", "#1C0A1D", False, "learning large: every word on the night -- the lede, every h2 "
                                  "and h3 in Recursive, the house rules, the credits -- and the "
                                  "blurb on the street door"),
    ("#F8EAF6", "#2F1232", False, "learning large: every word in a tray -- a quotation, the index, "
                                  "a model's peaks and troughs, a stage of the propagation bench, a "
                                  "video's title, the button that moves a film, and the key on the "
                                  "drawing of the two spectra"),
    ("#D2B4D0", "#1C0A1D", False, "learning large: the trail, the over-line, when the rack was "
                                  "filled, a channel's note that its feed fell short, and the "
                                  "caption under the two spectra"),
    ("#D2B4D0", "#2F1232", False, "learning large: who said a quotation, the page behind a peak or "
                                  "a trough, the line under a video's title, why a door is a door, "
                                  "and blue, green and red under the two spectra"),
    ("#FFA8F0", "#1C0A1D", False, "learning large: every link on the night, the backlink, the knock "
                                  "on the street door, and the focus ring"),
    ("#FFA8F0", "#2F1232", False, "learning large: a link in a tray -- a quotation's credit, the "
                                  "index, Watch on YouTube on a door"),
    ("#F7A0FF", "#1C0A1D", False, "learning large: the h1, in Recursive, and the name on the street "
                                  "door, and the job marker, a dibber, by its outline"),
    ("#F8EAF6", "#0C050D", False, "learning large: the words on the bench screen while nothing is "
                                  "on it"),
    ("#F7A0FF", "#0C050D", False, "learning large: The bench screen. on the empty screen"),
    ("#1C0A1D", "#DE4FEA", False, "learning large: the words on every play button, PRESS PLAY "
                                  "included, and every word in the one stage of the propagation "
                                  "bench that happens under the lamp"),
    ("#1C0A1D", "#F7A0FF", False, "learning large: a play button and a button that moves a film, "
                                  "under the pointer, and the number on each practice"),
    ("#1C0A1D", "#F4D8F2", False, "learning large: every word on a plant label in the sowing log"),
    ("#7B1A72", "#F4D8F2", False, "learning large: the link on a plant label, The day it was "
                                  "written up"),
    ("#5A2A57", "#F4D8F2", False, "learning large: a plant label's date and the small capitals over "
                                  "each part of it"),

    # ── Hey, Good Cookin' (§93) ──────────────────────────────────────────────
    # A community kitchen on a cold day, the windows fogged by the line's steam.
    # Every word stands on a flat ground: the wall, card stock, the kettle's
    # enamel, a placard, or the dark of the empty teaching screen. The fog and
    # the day through the runs are only in the drawing and the door.
    ("#16223B", "#EEEBE6", False, "cookin: every word on the wall -- the lede, Ryan's welcome, every "
                                  "h2 and h3 in Corben, the rules, the shelf, the line from a chair, "
                                  "the house rules, the credits -- the blurb on the street door, and "
                                  "the job marker, a ladle, by its outline and its handle"),
    ("#16223B", "#FFFFFF", False, "cookin: every word on card stock -- a dish's name and what is in "
                                  "it, a class from its title to its last step, the temperatures, the "
                                  "index, a video's title, and an animal's mark on a dish"),
    ("#4A5266", "#EEEBE6", False, "cookin: the trail, the over-line, the line under Ryan's welcome, a "
                                  "station's note, when the rack was filled, and a channel's note that "
                                  "its feed fell short"),
    ("#4A5266", "#FFFFFF", False, "cookin: on card stock, which allergens a dish has, a dish's note, "
                                  "what a class makes, the small capitals over a class's facts and the "
                                  "temperatures, the line under a video's title, and why a door is a door"),
    ("#1C4AA6", "#EEEBE6", False, "cookin: every link on the wall, the backlink, the knock on the "
                                  "street door, and the focus ring"),
    ("#1C4AA6", "#FFFFFF", False, "cookin: a link on card stock -- the index, the temperatures' "
                                  "source, Watch on YouTube on a door"),
    ("#23489E", "#EEEBE6", False, "cookin: the h1, in Corben, the name on the street door, and the "
                                  "job marker, a ladle, by its bowl"),
    ("#23489E", "#FFFFFF", False, "cookin: Vegetarian, the word in an enamel outline on a dish card, "
                                  "and the outline of the button that moves a film"),
    ("#FFFFFF", "#23489E", False, "cookin: the words on every play button, PRESS PLAY included, "
                                  "Vegan on a dish card, the number on each rule and each step, and the "
                                  "button that moves a film under the pointer"),
    ("#FFFFFF", "#15306F", False, "cookin: a play button under the pointer"),
    ("#FFFFFF", "#0E1424", False, "cookin: the words on the teaching screen while nothing is on it"),
    ("#FFFFFF", "#1E7B3B", False, "cookin: every word on the green placard, and its white circle"),
    ("#16223B", "#E8B92A", False, "cookin: every word on the yellow placard, and its dark triangle"),
    ("#FFFFFF", "#C33A33", False, "cookin: every word on the red placard, and its white square"),

    # ── Pekoe and Purrs (§94) ─────────────────────────────────────────────
    # A cat café with a window at every height. Every word stands on a flat
    # ground: the coral wall, the café's paper, or the teal of a button. The
    # squares of day, the glass and every knitted, sisal or edible thing are
    # only in the drawings and on the door.
    ("#24182A", "#F2A891", False, "purrs: every word on the wall -- the lede, every h2 and h3 in "
                                  "Cherry Bomb One, the h1, the cats, the menu's own words, the house "
                                  "rules, what the café keeps, the credits, who is in today -- the name "
                                  "and the blurb on the street door, the focus ring, and the job "
                                  "marker, a felt mouse, by its outline and its tail"),
    ("#24182A", "#FFF7EE", False, "purrs: every word on the café's paper -- a menu item's name, what is "
                                  "in it, its allergens and its caffeine, a cat's card from its name to "
                                  "where it is now, what is on your table and your lap, every answer "
                                  "said where the hand is, the quiet buttons, and an animal's mark"),
    ("#24182A", "#FBD3C3", False, "purrs: a quiet button under the pointer, on the square of day"),
    ("#5A3B45", "#F2A891", False, "purrs: the trail, the over-line and the line for a phone saying the "
                                  "café is wider than the screen"),
    ("#5A3B45", "#FFF7EE", False, "purrs: on paper, what you can ask for instead, a note under an item, "
                                  "and when a cat came in to the shelter"),
    ("#5F1532", "#F2A891", False, "purrs: every link on the wall, the backlink, the knock on the street "
                                  "door, each cat's name in who is in today, and the job marker by its "
                                  "felt"),
    ("#5F1532", "#FFF7EE", False, "purrs: a link on paper -- Adopt them at Rescue A Cat, on a cat's card"),
    ("#FFF7EE", "#2C6A73", False, "purrs: every button's words, in the house glaze -- look down, the "
                                  "toys, bring it to my table, put them on your lap -- and Vegan and "
                                  "Vegetarian on a menu item"),
    ("#FFF7EE", "#1F4E55", False, "purrs: a button under the pointer"),

    # ── Brew and Stew (§95) ───────────────────────────────────────────────
    # A woodland tea room lit by its own wood. Every word stands on a flat
    # ground: the heather dark, a card on the board, or the foxfire of a button.
    ("#EFE8DA", "#361628", False, "brewstew: every word on the heather -- the lede, the board's own words, "
                                  "the house rules, what the tea room keeps, the credits, what is on your "
                                  "table, and a quiet button"),
    ("#EFE8DA", "#4A1F3D", False, "brewstew: every word on a card -- what is in a tea, a soup, a loaf or an "
                                  "arrangement, its allergens and its caffeine, a film's title, and a quiet "
                                  "button"),
    ("#BDF2DA", "#361628", False, "brewstew: the h1, every h2 and h3 in Macondo, every link, the backlink, "
                                  "the focus ring, and the job marker, a wooden spoon"),
    ("#BDF2DA", "#4A1F3D", False, "brewstew: a name on a card, and the rack's summary"),
    ("#BDF2DA", "#220E1B", False, "brewstew: The looking-glass, in the empty glass"),
    ("#EFE8DA", "#220E1B", False, "brewstew: the words in the empty looking-glass"),
    ("#CDBBC6", "#361628", False, "brewstew: the trail and the over-line"),
    ("#CDBBC6", "#4A1F3D", False, "brewstew: a note on a card, and the line under a film's title"),
    ("#361628", "#BDF2DA", False, "brewstew: every button's words, on the foxfire"),
    ("#361628", "#EFE8DA", False, "brewstew: a button under the pointer"),

    # ── Nature's Contribution (§104) ──────────────────────────────────────
    # An afternoon under broken cloud, and you standing in a cloud's shadow at
    # the stile: every word stands on the shade, on a card, or on the
    # fingerpost's white arms.
    ("#EEF0E2", "#22382B", False, "natures: every word in the shade -- the lede, the view in words, what is under every arm, why the land is here, the table of what goes where, and the rules"),
    ("#EEF0E2", "#2C4637", False, "natures: every word of a quotation from the paper, on its card"),
    ("#C3CCB4", "#22382B", False, "natures: the trail, the over-line, the view in words, what the land is doing under an arm, the note on an arm being raised, and the table's heads"),
    ("#C3CCB4", "#2C4637", False, "natures: the credit under a quotation"),
    ("#F3D77A", "#22382B", False, "natures: the h1, every h2 in Copse, every link, the backlink, the focus ring, the rule under the table's heads, and the job marker, an acorn"),
    ("#F3D77A", "#2C4637", False, "natures: a link in a quotation's credit, and the edge of every quotation"),
    ("#1B1B18", "#F7F6F0", False, "natures: the bearing and the name on every arm of the fingerpost, its link and its focus ring"),

    # ── All Needs Met (§105) ──────────────────────────────────────────────
    # The night round, seen by warmth, with no hue anywhere: every word on the
    # cold night, on a card, in the empty screen or on a white button.
    ("#E8E8E8", "#131313", False, "sanctuary: every word on the night -- the lede, the view in words, who lives here, the preserve, the house rules and the credits"),
    ("#E8E8E8", "#1F1F1F", False, "sanctuary: every word on a card -- a resident, what the sanctuary gives, a film on the rack"),
    ("#E8E8E8", "#060606", False, "sanctuary: the words in the empty screen in the keepers' hut"),
    ("#B4B4B4", "#131313", False, "sanctuary: the trail, the over-line, the viewer's key, the view in words, a note, when the rack was filled"),
    ("#B4B4B4", "#1F1F1F", False, "sanctuary: what kind of animal a resident is, and the line under a film's title"),
    ("#FFFFFF", "#131313", False, "sanctuary: the h1, every h2 in Martian Mono, every link (underlined), the backlink, the focus ring and the job marker"),
    ("#FFFFFF", "#1F1F1F", False, "sanctuary: a resident's name, a gift's name, a quiet button's words, and a door to YouTube"),
    ("#131313", "#FFFFFF", False, "sanctuary: every button's words, on the warmest white, and the press-play label"),
    ("#131313", "#E8E8E8", False, "sanctuary: a button under the pointer"),

    # ── Brighter Days (§106) ──────────────────────────────────────────────
    # Noon, shared between the panels and the plants: every word on the
    # panels' deep glass, on a card, in the empty screen or on a sun button.
    ("#F1F4F8", "#13284A", False, "solarfarm: every word on the glass -- the lede, the rows in words, why the peppers like it, who else is under the panels, the power, the rules and the credits"),
    ("#F1F4F8", "#1C3762", False, "solarfarm: every word on a card -- a crop, a quotation, a film on the rack"),
    ("#F1F4F8", "#1A3358", False, "solarfarm: the words in the empty screen in the battery shed"),
    ("#BCC9DA", "#13284A", False, "solarfarm: the trail, the over-line, the rows in words"),
    ("#BCC9DA", "#1C3762", False, "solarfarm: where a crop goes, its source line, a quotation's credit, and the line under a film's title"),
    ("#FFD54A", "#13284A", False, "solarfarm: the h1, every h2 in Anybody, every link, the backlink, the focus ring and the job marker"),
    ("#FFD54A", "#1C3762", False, "solarfarm: a crop's name, a link on a card, a quiet button's words, the edge of a quotation"),
    ("#13284A", "#FFD54A", False, "solarfarm: every button's words, on the noon sun, and the press-play label"),
    ("#13284A", "#F1F4F8", False, "solarfarm: a button under the pointer"),

    # ── Gentle Help (§107) ────────────────────────────────────────────────
    # The light comes through the hoop house's skin: every word deep green on
    # the milky glow, on a card, in the empty screen or on a green button.
    ("#1C3A20", "#F6F1E1", False, "gentlehelp: every word on the skin -- the lede, the house in words, the strains' paragraphs, the companions, why the farm is here, what it gives and the rules"),
    ("#1C3A20", "#FFFCF2", False, "gentlehelp: every word on a card -- the strains' table, a quotation, how to be careful, a film on the rack"),
    ("#4E5D49", "#F6F1E1", False, "gentlehelp: the trail, the over-line and the house in words"),
    ("#4E5D49", "#FFFCF2", False, "gentlehelp: the table's heads, CBG, a quotation's credit, where each piece of advice comes from, and the line under a film's title"),
    ("#2B5A2A", "#F6F1E1", False, "gentlehelp: the h1, every h2 in Lemonada and the rack's summary"),
    ("#2B5A2A", "#FFFCF2", False, "gentlehelp: a heading in how to be careful, and a quiet button's words"),
    ("#6A2C86", "#F6F1E1", False, "gentlehelp: every link, the backlink and the focus ring"),
    ("#6A2C86", "#FFFCF2", False, "gentlehelp: a link on a card, and a strain's name"),
    ("#FFFCF2", "#2B5A2A", False, "gentlehelp: every button's words, and the press-play label"),
    ("#FFFCF2", "#173118", False, "gentlehelp: a button under the pointer, and the words in the empty screen"),

    # ── All Together Now (§108) ───────────────────────────────────────────
    # Two lights at once: the sky runs from the sun's apricot to the moon's
    # periwinkle on the body's ::before, over the flat --atn-sky, so every ink
    # that stands on the sky is held against both ends as well.
    ("#2A1F33", "#D4BDC8", False, "mixedfarm: every word on the sky -- the lede, the h1 and every h2, the farm in words, the Three Sisters, the crops and the rules"),
    ("#2A1F33", "#F2C9A0", False, "mixedfarm: every word on the sky, at its west end, the sun's"),
    ("#2A1F33", "#B9C3E6", False, "mixedfarm: every word on the sky, at its east end, the moon's"),
    ("#2A1F33", "#FBF6F2", False, "mixedfarm: every word on a card -- a quotation, a practice, an animal, a film on a rack"),
    ("#4F3F55", "#D4BDC8", False, "mixedfarm: the trail, the over-line, the farm in words and the racks' fine print"),
    ("#4F3F55", "#F2C9A0", False, "mixedfarm: the fine print at the sky's west end"),
    ("#4F3F55", "#B9C3E6", False, "mixedfarm: the fine print at the sky's east end"),
    ("#4F3F55", "#FBF6F2", False, "mixedfarm: a quotation's credit, a practice's USDA line, what an animal gives, the line under a film's title"),
    ("#6B1F3A", "#D4BDC8", False, "mixedfarm: every link, the backlink and the focus ring"),
    ("#6B1F3A", "#F2C9A0", False, "mixedfarm: a link at the sky's west end"),
    ("#6B1F3A", "#B9C3E6", False, "mixedfarm: a link at the sky's east end"),
    ("#6B1F3A", "#FBF6F2", False, "mixedfarm: a link on a card, and a quiet button's words"),
    ("#FBF6F2", "#6B1F3A", False, "mixedfarm: every button's words, and the press-play label"),
    ("#FBF6F2", "#3B2340", False, "mixedfarm: a button under the pointer, and the words in the empty screen"),

    # ── The Dairy (§109) ──────────────────────────────────────────────────
    # Light bounced off white glaze: every word dark on the tile or on a card.
    ("#1E2A24", "#F7F8F4", False, "dairy: every word on the tile -- the lede, the room in words, the menu's introduction, where it comes from and the rules"),
    ("#1E2A24", "#FDFDFB", False, "dairy: every word on a dish's card -- its name, what is in it, its allergens and its caffeine"),
    ("#46534B", "#F7F8F4", False, "dairy: the trail, the over-line and the room in words"),
    ("#46534B", "#FDFDFB", False, "dairy: which places grew a dish"),
    ("#1F5E3F", "#F7F8F4", False, "dairy: every link, the backlink, the focus ring, the h1 and every h2"),
    ("#1F5E3F", "#FDFDFB", False, "dairy: a link on a card"),
    ("#2A6E4A", "#F7F8F4", False, "dairy: every h3 on the menu, and the band of green tile"),
    ("#2A6E4A", "#FDFDFB", False, "dairy: a dish's mark, vegan, vegetarian or its animal"),

    # ── The Honesty Box (§110) ────────────────────────────────────────────
    # The stand's own lamp in a dark street: every word off the board stands
    # on the night, and every word on the board is dark on its paint.
    ("#EEE9DA", "#171A12", False, "honestybox: every word on the street -- the lede, how the box works, what is not in it, and the door's blurb on the street"),
    ("#B9B4A3", "#171A12", False, "honestybox: the trail, the over-line and the stand in words"),
    ("#F2C14E", "#171A12", False, "honestybox: every link, the backlink, the focus ring and the door's knock"),
    ("#FFF6D8", "#171A12", False, "honestybox: the h1, every h2 and the door's name"),
    ("#1F1A14", "#F3EEDF", False, "honestybox: every item on the board"),
    ("#5A5246", "#F3EEDF", False, "honestybox: where an item comes from, and a shelf kept cold"),
    ("#A3261E", "#F3EEDF", False, "honestybox: a shelf's name, every price, and a link on the board"),

    # ── Wide-Spread Chaos (§111) ──────────────────────────────────────────
    # A clear, windy day: every word dark on the cloudless sky or on a white
    # plant label.
    ("#13243A", "#93BAEC", False, "chaosgarden: every word on the sky -- the lede, the h1 and every h2, the garden in words and the rules"),
    ("#13243A", "#FFFDF1", False, "chaosgarden: every word on a label -- a plant label, a quotation, what it gives, a film on the rack"),
    ("#24384F", "#93BAEC", False, "chaosgarden: the trail, the over-line and the garden in words"),
    ("#24384F", "#FFFDF1", False, "chaosgarden: a quotation's credit, and the line under a film's title"),
    ("#5B1530", "#93BAEC", False, "chaosgarden: every link, the backlink and the focus ring"),
    ("#5B1530", "#FFFDF1", False, "chaosgarden: a link on a label, a quiet button's words, and the never-in-the-mix label's edge"),
    ("#FFFDF1", "#5B1530", False, "chaosgarden: every button's words, and the press-play label"),
    ("#FFFDF1", "#0E1A2B", False, "chaosgarden: a button under the pointer, and the words in the empty screen"),
    ("#FFFDF1", "#2F4F7A", False, "chaosgarden: the screen's frame, where the words in the empty screen begin"),

    # ── The four lots where the buildings stop (§96 to §99) ─────────────────
    # The Run in a dog's colours, the Truck Stop's lot, the Green's wet lawn and
    # the Pile's sand. Every word on all four stands on a flat ground: the lot's
    # own, a card, or a button. The awnings' stripes, the Green's sheen and the
    # Pile's duct tape carry no word and are named below.
    ("#1C2640", "#CDBF83", False, "the run: every word on the grass -- the lede, every heading in Lilita One, the house rules, what the Run keeps, the credits, and the job marker's outline"),
    ("#1C2640", "#FBF7E8", False, "the run: every word on a card -- a dog's card, a bag in the treat tin, a film on the rack, an answer under the toys, and a quiet button"),
    ("#3D4762", "#CDBF83", False, "the run: the trail, the over-line, and the line for a phone saying the field scrolls"),
    ("#3D4762", "#FBF7E8", False, "the run: what a bag is like to handle, when a dog came in, and the line under a film's title"),
    ("#1F3E99", "#CDBF83", False, "the run: every link on the grass, the backlink, the names in who is out today, the job marker's ball, and the Run's gate on the street"),
    ("#1F3E99", "#FBF7E8", False, "the run: a link on a card -- Adopt them at Rescue A Dog"),
    ("#FBF7E8", "#1F3E99", False, "the run: every button's words, a dog tag in the Run's blue"),
    ("#FBF7E8", "#142B6E", False, "the run: a button under the pointer"),
    ("#142B6E", "#CDBF83", False, "the run: a link under the pointer"),
    ("#142B6E", "#F6F3E8", False, "the run: a quiet button under the pointer"),
    ("#FBF7E8", "#3E4A63", False, "the run: the words on the dog telly while nothing is on it"),
    ("#1C2640", "#DCC891", False, "the run: the words in the Run's gate on the street, under the pointer"),
    ("#1F3E99", "#DCC891", False, "the run: the Run's name in its gate on the street, under the pointer"),
    ("#1F1B17", "#EFE9DC", False, "truckstop: every word on the lot -- the lede, every heading in Sansita, the house rules, what the Truck Stop keeps, the credits, and the job marker's outline"),
    ("#1F1B17", "#FFFDF7", False, "truckstop: every word on a truck's board and on a card -- what is in it, its allergens and its caffeine, a film on the rack, what is on your table, a quiet button"),
    ("#4F4740", "#EFE9DC", False, "truckstop: the trail, the over-line, and the line for a phone saying the court scrolls"),
    ("#4F4740", "#FFFDF7", False, "truckstop: where a dish comes from, a note, what you can ask for, why a film is a door, the line under a film's title"),
    ("#8C2F12", "#EFE9DC", False, "truckstop: every link on the lot, the backlink, the job marker's paper boat, and the Truck Stop's name in its gate on the street"),
    ("#8C2F12", "#FFFDF7", False, "truckstop: a link on a board, and a door to YouTube"),
    ("#FFFDF7", "#8C2F12", False, "truckstop: every button's words, on the court's rust"),
    ("#FFFDF7", "#5E1D08", False, "truckstop: a button under the pointer"),
    ("#5E1D08", "#EFE9DC", False, "truckstop: a link, or a quiet button, under the pointer"),
    ("#FFFDF7", "#1F1B17", False, "truckstop: Vegan and Vegetarian on a card, reversed out of the ink"),
    ("#FFFDF7", "#3B3631", False, "truckstop: the words on the screen on the Cooler while nothing is on it"),
    ("#0C1A10", "#8FBF6A", False, "the green: every word on the wet lawn -- the lede, every heading in Della Respira, the house rules, what the Green keeps, the credits, and the job marker's leaf"),
    ("#0C1A10", "#F1F5EE", False, "the green: every word on a card -- a stop on the trail, the trailhead sign, a quotation, the walk's answer, a film on the rack, and a quiet button"),
    ("#1F3322", "#8FBF6A", False, "the green: the trail line and the over-line"),
    ("#1F3322", "#F1F5EE", False, "the green: what is planted, what you might notice, a quotation's credit, the line under a film's title"),
    ("#0B2C5A", "#8FBF6A", False, "the green: every link on the lawn, the backlink, and the Green's name in its gate on the street"),
    ("#0B2C5A", "#F1F5EE", False, "the green: a link on a card, and the ring on the plan of the trail"),
    ("#F1F5EE", "#0B2C5A", False, "the green: every button's words"),
    ("#F1F5EE", "#061A38", False, "the green: a button under the pointer"),
    ("#061A38", "#8FBF6A", False, "the green: a link under the pointer"),
    ("#061A38", "#DDE6E6", False, "the green: a quiet button under the pointer"),
    ("#F1F5EE", "#2F3A35", False, "the green: the words on the screen under the porch roof while nothing is on it"),
    ("#1D1A20", "#EEDDB5", False, "the pile: every word on the sand -- the lede, every heading in Shantell Sans, the history, the house rules, the credits, and the job marker's outline"),
    ("#1D1A20", "#FFFBF2", False, "the pile: every word on a card -- a part, a quotation, what you made, a film on the rack, a choice in the boxes, and a quiet button"),
    ("#4A4450", "#EEDDB5", False, "the pile: the trail, the over-line, and where a line of history was read"),
    ("#4A4450", "#FFFBF2", False, "the pile: what a part has been, a quotation's credit, the line under a film's title"),
    ("#3B2A8C", "#EEDDB5", False, "the pile: the h1 in Rubik Wet Paint, every link on the sand, the backlink, the job marker's roll of tape, and the Pile's name in its gate on the street"),
    ("#3B2A8C", "#FFFBF2", False, "the pile: a link on a card"),
    ("#FFFBF2", "#3B2A8C", False, "the pile: every button's words, on painted purple"),
    ("#FFFBF2", "#241763", False, "the pile: a button under the pointer"),
    ("#241763", "#EEDDB5", False, "the pile: a link, or a quiet button, under the pointer"),
    ("#1D1A20", "#EEDDB5", False, "the pile: what you said, in the box under the boxes"),
    ("#FFFBF2", "#2C3A44", False, "the pile: the words on the old telly while nothing is on it"),

    # ── A Quiet Pint (§100) ──────────────────────────────────────────────────
    # A pub under the street, lit only by the street's light passed round by
    # mirrors. Every word stands on a flat ground: the panelled wood, a card,
    # the dark panel an answer is said on, or a button.
    ("#E6E2D8", "#2B2621", False, "pint: every word on the wood -- the lede, the house rules, what the pub "
                                  "keeps, the credits, a quotation, the columns, and the street door's blurb"),
    ("#E6E2D8", "#3A332C", False, "pint: every word on a card -- a table in words, a thing on the board, what "
                                  "is in it, its allergens and caffeine, the boxes to tick, and a quiet button"),
    ("#E6E2D8", "#1F1B18", False, "pint: an answer said where the hand is, what is on your table, and a quiet "
                                  "button under the pointer"),
    ("#BDB6A8", "#2B2621", False, "pint: the trail, the over-line, a quotation's credit, and the floor line of "
                                  "the job marker"),
    ("#BDB6A8", "#3A332C", False, "pint: a note on a card, how a pour is made, and the line under the choice "
                                  "of fetching or having it brought"),
    ("#93CDBB", "#2B2621", False, "pint: the h1, every h2 and h3 in Amarante, every link, the backlink, a "
                                  "column's tale, the focus ring, the job marker's beer mat, and the pub's name "
                                  "and knock on the street door"),
    ("#93CDBB", "#3A332C", False, "pint: a table's name on its card, and a link on a card"),
    ("#1F1B18", "#93CDBB", False, "pint: every button's words, on the sea green"),
    ("#1F1B18", "#E6E2D8", False, "pint: a button under the pointer"),
    ("#E6E2D8", "#54493E", False, "pint: a table's number on the plan, on its top"),
    ("#E6E2D8", "#342D27", False, "pint: a table's number on the plan, as the page measures it, on the plan's "
                                  "floor"),
    ("#E6E2D8", "#23403B", False, "pint: the number of the table you are sitting at, on the plan, on the "
                                  "mirror-glass green it is filled with"),

    # ── The door marked E (§101) ────────────────────────────────────────────
    # Unlisted (tools/unlisted.py). The woods are grey on grey and every word
    # stands on the night, the box the word is said into, or a button.
    ("#E7E5E2", "#101115", False, "the door: every word on the night -- the name, the lede, what the E holds, "
                                  "the password's heading and line, what to know before going in, and the "
                                  "answer the door gives"),
    ("#ABA8A4", "#101115", False, "the door: the trail, the over-line, whose it is, and the edge of the box "
                                  "the word is said into"),
    ("#F6BC8E", "#101115", False, "the door: the E in the name, every link, the backlink and the focus ring"),
    ("#E7E5E2", "#1A1B21", False, "the door: the word as it is typed into the box"),
    ("#101115", "#F6BC8E", False, "the door: the button's words, on the light"),
    ("#101115", "#E7E5E2", False, "the door: the button under the pointer"),

    # ── Behind the door marked E (§102) ─────────────────────────────────────
    # Unlisted. Every word stands on the room, on a blanket, on the turntable's
    # empty glass, or on a button under the pointer; no word is ever on a light.
    ("#F8E6E4", "#1B1317", False, "the cabin: every word on the room -- the lede and the ritual"),
    ("#F8E6E4", "#2A1C22", False, "the cabin: every word on a blanket -- the room, the record player, the "
                                  "albums' names, the back of a sleeve, what the cabin is for, and while you "
                                  "are here"),
    ("#D2B8B4", "#1B1317", False, "the cabin: the trail, the over-line and whose it is"),
    ("#D2B8B4", "#2A1C22", False, "the cabin: a record's year, label and how long it runs, and each song's time"),
    ("#F4B466", "#1B1317", False, "the cabin: the E in the name, the ritual's initials, every link, the "
                                  "backlink and the focus ring"),
    ("#F4B466", "#2A1C22", False, "the cabin: every button's words and edge, the back of a sleeve, a link on "
                                  "a blanket, and the line saying what is on the turntable"),
    ("#F0A0AE", "#1B1317", True,  "the cabin: the name, the ritual's heading and sign, and whose it is, "
                                  "26px and up"),
    ("#F0A0AE", "#2A1C22", True,  "the cabin: every heading on a blanket, 26px"),
    ("#1B1317", "#F4B466", False, "the cabin: a button under the pointer"),
    ("#F8E6E4", "#0F0B0D", False, "the cabin: the turntable's empty glass"),
    ("#F4B466", "#0F0B0D", False, "the cabin: the bold on the turntable's empty glass"),

    # ── Now Playing (§53) ────────────────────────────────────────────────────
    (NP_BOTH,   NP_STOCK,  False, "now playing: every word on the sheet -- the h1, the over- and "
                                  "sub-lines, the lede, every room's name, where it is, our line "
                                  "about it, what is on first, how the poster is printed, and "
                                  "every link on the sheet"),
    (NP_STOCK,  NP_BOTH,   False, "now playing: ON FIRST, reversed out of the solid where both "
                                  "screens were printed"),
    (NP_STOCK,  NP_NIGHT,  False, "now playing: the backlink, the trail, the sign-off, the focus "
                                  "ring off the sheet, and the job marker, a paste brush on the "
                                  "pavement"),
    (NP_COBALT, NP_STOCK,  True,  "now playing: the focus ring on the sheet, a non-text 3:1"),
    # The column on the street, in the street's own pink. Its hover goes DARKER,
    # to --ink, because the noticeboard's --ink-3 puts that pink at 2.76.
    (PINK,      INK2,      False, "street: NOW PLAYING on the poster column"),
    (PINK,      INK,       False, "street: NOW PLAYING on the poster column, under the pointer"),
    (CHALK,     INK,       False, "street: the poster column's line, under the pointer"),

    # ── The Dopamine Dress-Up Den (§52) ──────────────────────────────────────
    # EVERY INK AGAINST EVERY GROUND IT MEETS. A picked hanger turns to the wall
    # colour inside its panel, which is why ink and ink-2 are held on both.
    (DD_INK,   DD_WALL,  False, "dress-up den: the h1, every heading, the tagline, the lede, the "
                                "readout under the stand, the house rules, a picked hanger's name, "
                                "the focus ring on the wall, and the name on the street door"),
    (DD_INK,   DD_PANEL, False, "dress-up den: every garment's name on the rails, the looks, what "
                                "the selects and the copy box say, and the focus ring on a panel"),
    (DD_INK2,  DD_WALL,  False, "dress-up den: the trail, the line over the h1, the window and "
                                "start lines under the stand, the fine print, a picked hanger's "
                                "feel and fastening lines, and the blurb on the street door"),
    (DD_INK2,  DD_PANEL, False, "dress-up den: every garment's feel and fastening lines, the print "
                                "and colours labels, whose a look is, and a look's note"),
    (DD_LINK,  DD_WALL,  False, "dress-up den: every link on the wall, the backlink, the knock on the "
                                "street door, and the job marker, a feather off the boa"),
    (DD_LINK,  DD_PANEL, False, "dress-up den: a link on a panel"),
    (DD_PANEL, DD_INK,   False, "dress-up den: every button's words -- copy, surprise me, put this on the stand"),
    (DD_PANEL, DD_INK2,  False, "dress-up den: a button under the pointer"),
    (DD_INK,   DD_PANEL, False, "dress-up den: the words on the quiet button, take it all off"),
    (DD_INK,   DD_PANEL, False, "dress-up den: who is wearing it, the boxes for an avatar's name and "
                                "words, and the bodyminds you kept to choose from"),

    # ── The Bodymind Booth (§113) ──────────────────────────────────────────
    # Every word stands on the curtain, in its deepest fold, or on a plate, and
    # is held on all three: the folds are a soft gradient the page's ::before
    # paints, so the fold is the worse case for anything set straight on the
    # curtain, and it is measured as well as the curtain.
    (BMB_INK,     BMB_CURTAIN, False, "bodymind booth: the tagline, the lede, the trail, every heading on "
                                      "the curtain, the readout on a phone, and the focus ring on the curtain"),
    (BMB_INK,     BMB_PLEAT,   False, "bodymind booth: the same words where they cross the deepest fold"),
    (BMB_LINK_ON, BMB_CURTAIN, False, "bodymind booth: every link on the curtain, the backlink, the house "
                                      "rules' links"),
    (BMB_LINK_ON, BMB_PLEAT,   False, "bodymind booth: a link on the curtain where it crosses the deepest fold"),
    (BMB_INK,     BMB_LAMP,    False, "bodymind booth: the name in the lamp box, the line over it, the boxes "
                                      "you type in, and a picked choice's words"),
    (BMB_INK2,    BMB_LAMP,    False, "bodymind booth: the line over the name in the lamp box"),
    (BMB_INK,     BMB_CHROME,  False, "bodymind booth: every choice's words, every plate's name, the readout, "
                                      "the strip's names, the quote, the quiet buttons, the name on the street "
                                      "door, and the focus ring on a plate"),
    (BMB_INK2,    BMB_CHROME,  False, "bodymind booth: every group's name, the notes beside a choice, the fine "
                                      "print, whose the quote is, and the blurb on the street door"),
    (BMB_LINK,    BMB_CHROME,  False, "bodymind booth: a link on a plate, the knock on the street door, and "
                                      "the job marker's strip, outlined in the ink"),
    (BMB_CHROME,  BMB_INK,     False, "bodymind booth: every dark button's words"),
    (BMB_CHROME,  BMB_INK2,    False, "bodymind booth: a dark button under the pointer"),

    # ── Chimera Obscura (§120) ───────────────────────────────────────────────
    # Every word stands on the black or on the bench's boxes; the table carries
    # the drawing and nothing else, and its fading edge carries no word.
    (CHM_TEXT,  CHM_ROOM,  False, "chimera obscura: the lede, every paragraph, the rules, the credits, the "
                                  "bench's words, the door's blurb, and the job marker on the floor"),
    (CHM_TEXT,  CHM_PANEL, False, "chimera obscura: a choice's words in its box, the name you type, the "
                                  "animal pickers"),
    (CHM_TEXT,  CHM_PICK,  False, "chimera obscura: a picked choice's words, and the quiet button under the pointer"),
    (CHM_DIM,   CHM_ROOM,  False, "chimera obscura: the trail, the line over the name, which animal gave which "
                                  "part, the notes, the quote's source, whose each drawing is"),
    (CHM_DIM,   CHM_PANEL, False, "chimera obscura: the note when no animal has a back"),
    (CHM_LINK,  CHM_ROOM,  False, "chimera obscura: every link, the backlink, the door's knock, and the focus ring"),
    (CHM_LINK,  CHM_PANEL, False, "chimera obscura: a picked choice's edge and the focus ring on the bench"),
    (CHM_TABLE, CHM_ROOM,  False, "chimera obscura: the name, every heading, a chimera's name under the table, "
                                  "the name on each drawing on the wall, and the name on the street door"),
    (CHM_INK,   CHM_TABLE, False, "chimera obscura: a starting chimera's name and whose it is, on its white button"),
    (CHM_ROOM,  CHM_LINK,  False, "chimera obscura: the words on the brass buttons, toss and copy a link"),
    (CHM_ROOM,  CHM_TABLE, False, "chimera obscura: a brass button's words under the pointer"),

    # ── Community Care (§122) ────────────────────────────────────────────────
    # Every word stands on the dry paving under the roof, or on a slab of it;
    # the sky, the rain and the umbrellas carry none.
    (CMC_TEXT,  CMC_UNDER, False, "community care: the name, every heading, the lede, every paragraph and "
                                  "quotation, the rules, and the name and blurb on the street door"),
    (CMC_TEXT,  CMC_SLAB,  False, "community care: the four things' cards, and the words on the talk's button"),
    (CMC_TEXT,  CMC_RIB,   False, "community care: the talk's button under the pointer"),
    (CMC_DIM,   CMC_UNDER, False, "community care: the trail, the line over the name, the caption under the roof, "
                                  "whose each quotation is, the talk's note and the credits"),
    (CMC_LINK,  CMC_UNDER, False, "community care: every link, the backlink, the door's knock, and the focus ring"),
    (CMC_LINK,  CMC_SLAB,  False, "community care: PRESS PLAY on the talk's button, and the focus ring on it"),
    (CMC_LINK,  CMC_RIB,   False, "community care: PRESS PLAY under the pointer"),
    (CMC_TEAL,  CMC_UNDER, False, "community care: the job marker's spare umbrella on the paving, held to the "
                                  "body threshold a marker is"),
    (CMC_TIE,   CMC_UNDER, False, "community care: the marker's strap and handle, the cord beside every "
                                  "quotation, the box round the crisis line and the door's frame"),
    # ── The Source (§123) ───────────────────────────────────────────────────
    # Every word on the stone or in a pool's water; the rims, the shadows under
    # them, the stone faces, the sky and the spring's deep water carry none.
    (SRC_INK,   SRC_STONE, False, "the source: the lede, the channel's line, every paragraph, and the name "
                                  "on The Feed's way up"),
    (SRC_INK,   SRC_POOL,  False, "the source: a pool's name"),
    (SRC_DIM,   SRC_STONE, False, "the source: the trail"),
    (SRC_DIM,   SRC_POOL,  False, "the source: what a repository is for, a deposit's day and hands, and the plate"),
    (SRC_LINK,  SRC_STONE, False, "the source: the name, every heading, every link, the backlink, the focus ring, "
                                  "and the marker's rim, held to the body threshold a marker is"),
    (SRC_LINK,  SRC_POOL,  False, "the source: every deposit's first line, the plate's links, and the focus ring "
                                  "in a pool"),
    (SRC_RUST,  SRC_STONE, False, "the source: the line over the name, and the marker's drips, held to the body "
                                  "threshold a marker is"),
    (SRC_RUST,  SRC_POOL,  False, "the source: every deposit's short id"),
    # ── Show Your Work (§124) ───────────────────────────────────────────────
    # Every word in the garage's shade, on a sheet of hardboard, or on a card
    # pinned over the bench; the day, the concrete, the door and the tools
    # carry none.
    (SYW_TEXT,  SYW_SHADE, False, "show your work: the name, every heading, the lede, every paragraph and "
                                  "quotation, the rules, the blank card, and the name and blurb on the street door"),
    (SYW_TEXT,  SYW_BOARD, False, "show your work: what each of the three places is for, on its hardboard"),
    (SYW_DIM,   SYW_SHADE, False, "show your work: the trail, the line over the name, the caption under the "
                                  "garage, whose each quotation is, and the credits"),
    (SYW_DIM,   SYW_BOARD, False, "show your work: each place's terms, on its hardboard"),
    (SYW_LINK,  SYW_SHADE, False, "show your work: every link, the backlink, the door's knock, the focus ring and "
                                  "the chalk line under every heading"),
    (SYW_LINK,  SYW_BOARD, False, "show your work: the links on the three places, and the focus ring there"),
    (SYW_INK,   SYW_CARD,  False, "show your work: a card's title, what the work is, and where it is"),
    (SYW_INK2,  SYW_CARD,  False, "show your work: whose the work is, whose words describe it, and where a link goes"),
    (SYW_PEN,   SYW_CARD,  False, "show your work: every link on a card, and the focus ring on a card"),
    (SYW_CARD,  SYW_SHADE, False, "show your work: the job marker's blank card on the garage floor, held to the "
                                  "body threshold a marker is, and the blank card's dashed edge on the bench"),
    (SYW_TAPE,  SYW_SHADE, False, "show your work: the marker's strip of tape, and the rule beside every quotation"),
    # ── Coping (§126) ───────────────────────────────────────────────────────
    # Every word on the dry floor of the eye in the sun, or on a white slip lying
    # on it: the quick things, the cope map, the seeds, the borrowed words, the
    # science's six, the crisis paragraph and the ladder.
    (COP_INK,   COP_FLOOR, False, "coping: the name, every heading, the lede, every paragraph and quotation, "
                                  "every door's line, the rules, the street door's name and blurb, and the job "
                                  "marker's seed packet outline, held to the body threshold a marker is"),
    (COP_INK2,  COP_FLOOR, False, "coping: the trail, the line over the name, the caption under the eye, whose "
                                  "each quotation is, the seeds under each group of doors, and the credits"),
    (COP_LINK,  COP_FLOOR, False, "coping: every link, the backlink, every door's name, the street door's knock "
                                  "and the focus ring"),
    (COP_INK,   COP_CLOUD, False, "coping: everything on a slip: the three things, the cope map, each seed, each "
                                  "of the science's six and its numeral, the borrowed words, the crisis paragraph "
                                  "and the ladder's steps"),
    (COP_INK2,  COP_CLOUD, False, "coping: whose a quotation is on a slip, the cope map's answers and arrows, and "
                                  "a borrowed line's dashed edge"),
    (COP_LINK,  COP_CLOUD, False, "coping: a link on a slip, and the focus ring there"),
    # ── Pets (§127) ─────────────────────────────────────────────────────────
    # Every word in the room's dusk, or on a slip lying in it: the flaps, your
    # own animals, what is not on the floor and who reads the channel.
    (PTS_INK,   PTS_DUSK, False, "pets: the name, every heading, the lede, every paragraph and quotation, the "
                                 "street door's name and blurb"),
    (PTS_INK2,  PTS_DUSK, False, "pets: the trail, the line over the name, the caption under the floor, whose "
                                 "each quotation is, the line under each group of flaps, and the credits"),
    (PTS_LINK,  PTS_DUSK, False, "pets: every link, the backlink, the street door's knock, the focus ring, and "
                                 "the job marker's collar tag, held to the body threshold a marker is"),
    (PTS_INK,   PTS_CARD, False, "pets: everything on a slip: each flap's line, your own animals, what is not "
                                 "on the floor and who reads the channel"),
    (PTS_LINK,  PTS_CARD, False, "pets: each flap's name and every link on a slip, and the focus ring there"),
    # ── Cel Street (§134) ───────────────────────────────────────────────────
    # Every word on the page's pale ground, or on a button's or a door's white
    # card. The canvas is a picture and carries no word a reader needs; the
    # shops' signs in it are the doors' own colours, and the doors are also a
    # list of links under it.
    (CEL_PRINT, CEL_PAGE, False, "cel street: the name, every heading, the lede, every paragraph, where you "
                                 "are standing, and the words when the street cannot be built"),
    (CEL_DIM,   CEL_PAGE, False, "cel street: the trail and the line over the name"),
    (CEL_LINK,  CEL_PAGE, False, "cel street: every link and the backlink, and the focus ring round a button"),
    (CEL_PRINT, CEL_CARD, False, "cel street: every button's word and every door in the list of doors, on the "
                                 "white card, and the focus ring on the page"),
    (CEL_INK,   CEL_PAGE, True,  "cel street: the inked edge round the street, every button and every door"),
    (CEL_PANEL, CEL_PAGE, False, "cel street: the job marker's solar panel, held to the body threshold a marker is"),
    (CEL_CARD,  CEL_INK,  False, "cel street: a room's switch while it is pressed (its lights lit, its candles "
                                 "flickering), the word in white card on the ink"),
    # ── Paper Street (§133) ─────────────────────────────────────────────────
    # Every word on the printed night or on the theatre's cream card. Nothing set
    # on the floor, which the canvas paints and which carries no word.
    (PS_CREAM,  PS_SKY,  False, "paper street: the name, every heading, the lede, every paragraph, where you "
                                "are standing, and on the front page the toy theatre's words"),
    (PS_DIM,    PS_SKY,  False, "paper street: the trail and the line over the name"),
    (PS_LINK,   PS_SKY,  False, "paper street: every link, the backlink, and on the front page the toy "
                                "theatre's name"),
    (PS_RING,   PS_SKY,  False, "paper street: the focus ring on the night, round a door you are standing at, "
                                "a button and the street itself"),
    (PS_BILL,   PS_SKY,  False, "paper street: the job marker's ticket, held to the body threshold a marker is"),
    (PS_PRINT,  PS_BILL, False, "paper street: every button's word, printed on the cream card, and the words "
                                "when the street cannot be read"),
    (PS_LINK_BILL, PS_BILL, False, "paper street: the link back to the street when it cannot be read, on the card"),
    # ── The Haunted House (§132) ────────────────────────────────────────────
    # Every word on the painted dark, or on a painted board lying on it: a room
    # of the house, a thing in the list, a rule. Nothing set in the seam light.
    (HH_INK,    HH_GROUND, False, "haunted house: the name, every heading, the lede, every paragraph and "
                                  "quotation, and the words on the switch and on every place to look"),
    (HH_INK2,   HH_GROUND, False, "haunted house: the trail, the line over the name, the caption under the set, "
                                  "whose each quotation is, and the credits"),
    (HH_LINK,   HH_GROUND, False, "haunted house: every link, the backlink, the switch that is pressed, a place "
                                  "you have looked, the focus ring, and the job marker's key, held to the body "
                                  "threshold a marker is"),
    (HH_INK,    HH_SLIP,   False, "haunted house: everything on a board: each room of the house, each thing in "
                                  "the list, the switch's label and every rule"),
    (HH_INK2,   HH_SLIP,   False, "haunted house: each room's line, each thing's kind and where it hides, and "
                                  "the switch's note"),
    (HH_LINK,   HH_SLIP,   False, "haunted house: every thing's name and every link on a board, and the focus "
                                  "ring there"),
    # ── Volunteers (§130) ───────────────────────────────────────────────────
    # Every word on the undyed linen, or on a slip lying on it: the help list,
    # the playbooks, the warp's threads and what is not on the loom.
    (VOL_INK,   VOL_LINEN, False, "volunteers: the name, every heading, the lede, every paragraph and quotation, "
                                  "the street door's name and blurb"),
    (VOL_INK2,  VOL_LINEN, False, "volunteers: the trail, the line over the name, the caption under the loom, "
                                  "whose each quotation is, and the credits"),
    (VOL_LINK,  VOL_LINEN, False, "volunteers: every link, the backlink, the street door's knock, the focus ring, "
                                  "and the job marker's bobbin, held to the body threshold a marker is"),
    (VOL_INK,   VOL_CARD,  False, "volunteers: everything on a slip: each thing on the help list, each playbook, "
                                  "the warp's threads and what is not on the loom"),
    (VOL_LINK,  VOL_CARD,  False, "volunteers: every link on a slip, and the focus ring there"),
    # ── Loo With a View (§137) ──────────────────────────────────────────────
    # Every word in the cool shadow, or on a larch panel in it. Nothing set on
    # the light, which is only ever in the drawing.
    (LWV_INK,   LWV_SHADE, False, "loo with a view: every heading, the lede, every paragraph and quotation, "
                                  "and the street door's blurb"),
    (LWV_INK2,  LWV_SHADE, False, "loo with a view: the trail, the line over the name, the words under the "
                                  "view, whose each quotation is, the credits, and the job marker's floor line"),
    (LWV_RIM,   LWV_SHADE, False, "loo with a view: the name, every link, the backlink, the street door's "
                                  "name and knock, and the focus ring"),
    (LWV_INK,   LWV_CARD,  False, "loo with a view: every thing on the list and every rule in here, on its "
                                  "larch panel, and the job marker's paper towel, held to the body threshold "
                                  "a marker is on the shade"),
    (LWV_INK2,  LWV_CARD,  False, "loo with a view: how this room does each thing on the list"),
    (LWV_RIM,   LWV_CARD,  False, "loo with a view: a link on a panel, and the focus ring there"),
    # ── The Quiet Stall (§140) ─────────────────────────────────
    # Every word on flat felt or on a flat wool plate; the cove light's
    # gradient is only in the drawing, and no word stands in it.
    (QST_TEXT,  QST_FELT,  False, "the quiet stall: every paragraph and quotation on the felt, the street door's blurb"),
    (QST_DIM,   QST_FELT,  False, "the quiet stall: the trail, the line over the name, the caption, whose each "
                                  "quotation is, and the job marker's floor line"),
    (QST_COVE,  QST_FELT,  False, "the quiet stall: the name, every heading, and the street door's name"),
    (QST_LINK,  QST_FELT,  False, "the quiet stall: every link on the felt, the backlink, the street door's knock "
                                  "and the focus ring"),
    (QST_WOOL,  QST_FELT,  False, "the quiet stall: the job marker's roll of paper on the cork floor, held to the "
                                  "body threshold a marker is"),
    (QST_INK,   QST_WOOL,  False, "the quiet stall: everything on a wool plate, the shared line for each thing "
                                  "the restroom has, and the words FREE and IN USE on the plates in the drawing"),
    (QST_INK2,  QST_WOOL,  False, "the quiet stall: how this restroom does each thing, under its shared line"),
    (QST_PLUM,  QST_WOOL,  False, "the quiet stall: the name of each thing on a plate, a link there and the "
                                  "focus ring there"),
    # ── Champuru (§136) ─────────────────────────────────────────────────────
    # Every word in the shade: on the flat shade, or on the cloth of a card or
    # of Ryan's words lying in it. Nothing set on the lane.
    (CHP_INK,   CHP_SHADE, False, "champuru: every paragraph, the lede, the house rules and the kitchen's note"),
    (CHP_INK2,  CHP_SHADE, False, "champuru: the trail, the line over the name, the lane in words, the line under "
                                  "Ryan's words, the street door's blurb, and the job marker's floor line"),
    (CHP_SEA,   CHP_SHADE, False, "champuru: the name, every heading, the street door's name, and the focus ring"),
    (CHP_BOUGAIN, CHP_SHADE, False, "champuru: every link, the backlink, the street door's knock, and the job "
                                    "marker's bougainvillea, held to the body threshold a marker is"),
    (CHP_HOT,   CHP_SHADE, False, "champuru: a link under the pointer"),
    (CHP_INK,   CHP_CLOTH, False, "champuru: everything on a card: what is in each dish, its allergens and caffeine, "
                                  "and Ryan's words"),
    (CHP_INK2,  CHP_CLOTH, False, "champuru: each dish's mark and where it comes from"),
    (CHP_SEA,   CHP_CLOTH, False, "champuru: each dish's name, and the focus ring on a card"),
    (CHP_BOUGAIN, CHP_CLOTH, False, "champuru: a link on a card"),
    (CHP_HOT,   CHP_CLOTH, False, "champuru: a link on a card under the pointer"),
    (CHP_CLOTH, CHP_SEA,   False, "champuru: a button's words"),
    (CHP_CLOTH, CHP_INK,   False, "champuru: a button's words under the pointer, and the empty screen's words"),
    # ── Excursions (§141) ───────────────────────────────────────────────────
    # Every word on the dark lobby, or on a brochure's paper in the rack. The
    # street door's words are the lobby's.
    (EXC_INK,   EXC_LOBBY, False, "excursions: every paragraph, the lede, the street door's blurb"),
    (EXC_INK2,  EXC_LOBBY, False, "excursions: the trail, the line over the name, the credits"),
    (EXC_SIGN,  EXC_LOBBY, False, "excursions: the name, every heading, the street door's name, and the focus ring"),
    (EXC_ROUTE, EXC_LOBBY, False, "excursions: every link, the backlink and the street door's knock"),
    (EXC_HOT,   EXC_LOBBY, False, "excursions: a link under the pointer"),
    (EXC_PRINT, EXC_PAPER, False, "excursions: a brochure's line and its title, and the focus ring on a brochure"),
    (EXC_PRINT2, EXC_PAPER, False, "excursions: a brochure's day and gathering, and who made it"),
    (EXC_PLINK, EXC_PAPER, False, "excursions: a brochure's title, which is its link"),
    (EXC_PHOT,  EXC_PAPER, False, "excursions: a brochure's title under the pointer"),
    # ── Retail Therapy (§142) ───────────────────────────────────────────────
    # Norah Hobbs's pairs, with the lights low and then with the lights off,
    # because her page is two palettes and the live checker only sees the
    # first: the hunt ships hidden until somebody turns the lights off.
    (RTH_INK,   RTH_FLOOR, False, "retail therapy, lights low: every paragraph and every heading on the floor"),
    (RTH_INK,   RTH_SHELF, False, "retail therapy, lights low: every word on a shelf, a tag or a card, and a light switch's words"),
    (RTH_QUIET, RTH_FLOOR, False, "retail therapy, lights low: the trail, the switch's note, the way out of a department, the credits"),
    (RTH_QUIET, RTH_SHELF, False, "retail therapy, lights low: where a question hides, and a tag's number"),
    (RTH_REG,   RTH_FLOOR, False, "retail therapy, lights low: the name, every link, the backlink and the focus ring"),
    (RTH_REG,   RTH_SHELF, False, "retail therapy, lights low: a link on a tag or a card, and the focus ring there"),
    (RTH_TAGINK, RTH_TAG,  False, "retail therapy: a light switch that is on, the yellow directory tile, the till's button, the door sign"),
    (RTH_FLOOR, RTH_REG,   False, "retail therapy, lights low: a teal directory tile's words, and the sign over the shop"),
    (RTH_FLOOR, RTH_INK,   False, "retail therapy, lights low: the store directory's words"),
    (RTH_TAG,   RTH_INK,   True,  "retail therapy, lights low: the store directory's heading, and the focus ring on a tile"),
    (RTH_WHITE, RTH_BRICK, False, "retail therapy, lights low: the till's sign, the shop tile, and You are here"),
    (RTH_OINK,  RTH_OFLOOR, False, "retail therapy, lights off: every paragraph and every heading on the floor"),
    (RTH_OINK,  RTH_OSHELF, False, "retail therapy, lights off: every word on a shelf, a tag or a card"),
    (RTH_OQUIET, RTH_OFLOOR, False, "retail therapy, lights off: the switch's note, the way out of a department"),
    (RTH_OQUIET, RTH_OSHELF, False, "retail therapy, lights off: where a question hides"),
    (RTH_OREG,  RTH_OFLOOR, False, "retail therapy, lights off: every link, every department's name, the focus ring"),
    (RTH_OREG,  RTH_OSHELF, False, "retail therapy, lights off: a link on a card"),
    (RTH_OTAGINK, RTH_OTAG, False, "retail therapy, lights off: a light switch that is on, the yellow tile"),
    (RTH_OFLOOR, RTH_OREG, False, "retail therapy, lights off: a green directory tile's words"),
    (RTH_OFLOOR, RTH_OINK, False, "retail therapy, lights off: the store directory's words and heading, and the focus ring on a tile"),
    (RTH_WHITE, RTH_OBRICK, False, "retail therapy, lights off: the till's sign, the shop tile, and You are here"),
] + [
    (fg, bg, False, f"retail therapy: the {name} book spine's words in the little free library")
    for bg, fg, name in RTH_BOOKS
] + [
    # ── The Comfort Station (§138) ──────────────────────────────────────────
    (CST_INK,   CST_TILE,  False, "comfort station: every paragraph, the lede, the house rules, every quotation"),
    (CST_INK2,  CST_TILE,  False, "comfort station: the trail, the line over the name, the hall in words, the credits "
                                  "and every quotation's credit"),
    (CST_TRIM,  CST_TILE,  False, "comfort station: the name, every heading, and the street door's name"),
    (CST_LINK,  CST_TILE,  False, "comfort station: every link, the backlink, the street door's knock, and the focus ring"),
    (CST_HOT,   CST_TILE,  False, "comfort station: a link under the pointer"),
    (CST_INK,   CST_PANEL, False, "comfort station: what every restroom has, on each tiled panel"),
    (CST_INK2,  CST_PANEL, False, "comfort station: how the comfort station does each thing, on its panel"),
    (CST_TRIM,  CST_PANEL, False, "comfort station: the name of each thing on its panel"),
    (CST_LINK,  CST_PANEL, False, "comfort station: a link on a panel, and the focus ring there"),
    (CST_GLOW,  CST_TRIM,  False, "comfort station: FREE and LIFT on the green plates in the hall's drawing"),
    (CST_GLOW,  CST_INUSE, False, "comfort station: IN USE on the red plates in the hall's drawing"),
    # ── The Seaside Convenience (§139) ──────────────────────────────────────
    # Every word on the haze over the front, or on a card of cream enamel; the
    # enamel signs cream on the iron green. Nothing set on the drawing.
    (SEA_INK,   SEA_HAZE,  False, "seaside convenience: every paragraph, the lede, every quotation, what is not "
                                  "here and the credits"),
    (SEA_INK2,  SEA_HAZE,  False, "seaside convenience: the trail, the line over the name, the caption under the "
                                  "front, and who said each quotation"),
    (SEA_IRON,  SEA_HAZE,  False, "seaside convenience: the name, every heading, and the focus ring"),
    (SEA_BUOY,  SEA_HAZE,  False, "seaside convenience: every link, the backlink, the job marker's link"),
    (SEA_HOT,   SEA_HAZE,  False, "seaside convenience: a link under the pointer"),
    (SEA_INK,   SEA_CREAM, False, "seaside convenience: everything on a card: each thing on the list and every "
                                  "quotation, and the street door's blurb"),
    (SEA_INK2,  SEA_CREAM, False, "seaside convenience: how this room does each thing, under it on its card"),
    (SEA_IRON,  SEA_CREAM, False, "seaside convenience: each thing's name on its card, the street door's name, "
                                  "and the focus ring on a card"),
    (SEA_BUOY,  SEA_CREAM, False, "seaside convenience: a link on a card, and the street door's knock"),
    (SEA_HOT,   SEA_CREAM, False, "seaside convenience: a link on a card under the pointer"),
    (SEA_CREAM, SEA_IRON,  False, "seaside convenience: the enamel sign on the street door and in the drawing"),
    # ── The Sunshine Sanctuary for Sick Dragons (§145) ──────────────────────
    # Every word on the smoky sky or on a card of sand. Nothing set in the yard.
    (SSD_SOOT,  SSD_SMOG,  False, "sunshine sanctuary: the name, every heading, every paragraph and quotation, and "
                                  "the focus ring"),
    (SSD_SOOT2, SSD_SMOG,  False, "sunshine sanctuary: the trail, the line over the name, the caption under the "
                                  "yard, whose each quotation is, and the credits"),
    (SSD_SCALE, SSD_SMOG,  False, "sunshine sanctuary: every link and the backlink"),
    (SSD_SOOT,  SSD_SAND,  False, "sunshine sanctuary: everything on a card: what is in the yard and what is not, "
                                  "and the focus ring there"),
    (SSD_SOOT2, SSD_SAND,  False, "sunshine sanctuary: the job marker's quieter words if they ever sit on a card"),
    (SSD_SCALE, SSD_SAND,  False, "sunshine sanctuary: a link on a card"),
    (SSD_SOOT2, SSD_SMOG,  False, "sunshine sanctuary: the job marker's bucket, held to the body threshold a "
                                  "marker is"),
    # ── Widdershins (§135) ──────────────────────────────────────────────────
    # Every word on the night side: the flat night, a card lying in it, or one
    # of Star Stuff's figures on its slab. Nothing set on the lit city.
    (WDS_INK,   WDS_NIGHT, False, "widdershins: every paragraph, quotation and card heading's words, the street "
                                  "door's blurb"),
    (WDS_INK2,  WDS_NIGHT, False, "widdershins: the trail, the line over the name, the caption under the city, "
                                  "whose each quotation is, and the credits"),
    (WDS_INK3,  WDS_NIGHT, False, "widdershins: the job marker's cobblestone, held to the body threshold a marker is"),
    (WDS_DAWN,  WDS_NIGHT, False, "widdershins: the name, every heading, every link, the backlink, the street "
                                  "door's name and knock, and the focus ring"),
    (WDS_EDGE,  WDS_NIGHT, False, "widdershins: a link under the pointer"),
    (WDS_INK,   WDS_SLAB,  False, "widdershins: everything on a card: each of the Watch, each of the people we "
                                  "recognise, what is not in the city"),
    (WDS_INK2,  WDS_SLAB,  False, "widdershins: each card's book and year, each figure's caption, and Star Stuff's "
                                  "secondary words in its figures"),
    (WDS_INK3,  WDS_SLAB,  False, "widdershins: Star Stuff's dim words in its figures"),
    (WDS_DAWN,  WDS_SLAB,  False, "widdershins: each card's name, every link on a card or a caption, the focus ring "
                                  "there, and Star Stuff's gold in its figures"),
    (WDS_HEATHER, WDS_SLAB, False, "widdershins: Star Stuff's violet words in its figures"),
    (WDS_RIVER, WDS_SLAB,  False, "widdershins: Star Stuff's cyan words in its figures"),
    (WDS_MOSS,  WDS_SLAB,  False, "widdershins: Star Stuff's green words in its figures"),
    (WDS_INK2,  WDS_SKY,   False, "widdershins: the compass's hubward, rimward and turnwise, in the city's night sky"),
    (WDS_DAWN,  WDS_SKY,   False, "widdershins: the compass's widdershins, in the city's night sky"),
    # ── The Clacks Tower (§143) ─────────────────────────────────────────────
    # Every word in a square of sun or in the shade between them; nothing set
    # in the drawing.
    (CLK_TIMBER, CLK_SHADE, False, "clacks tower: the lede, the lines about the rooms down the ladder, and the "
                                   "job marker's shutter pin, held to the body threshold a marker is"),
    (CLK_TIMBER2, CLK_SHADE, False, "clacks tower: the trail, the line over the name, the caption under the "
                                    "cabin and the credits"),
    (CLK_SKY,   CLK_SHADE, False, "clacks tower: the name, every heading, every link in the shade, the "
                                  "backlink and the focus ring there"),
    (CLK_DAY,   CLK_SHADE, False, "clacks tower: a link in the shade under the pointer"),
    (CLK_TAR,   CLK_DAY,   False, "clacks tower: every word in a square of sun: each section, every quotation "
                                  "and what is not up here"),
    (CLK_WIRE,  CLK_DAY,   False, "clacks tower: a link in a square of sun, a quotation's rule, and the focus "
                                  "ring there"),
    (CLK_WIRE2, CLK_DAY,   False, "clacks tower: whose each quotation is, under it in its square"),
    # ── The Golem Trust (§144) ─────────────────────────────────────────────
    # Every word on the lit clay, on a quotation's thicker clay, or chalk on a
    # slate. The share card's words are on its slate.
    (GTR_INK,   GTR_PANE,  False, "the golem trust: every paragraph, the name, every heading, the credits, and the focus ring"),
    (GTR_INK2,  GTR_PANE,  False, "the golem trust: the trail, the line over the name, and the line under a quotation"),
    (GTR_LINK,  GTR_PANE,  False, "the golem trust: every link and the backlink"),
    (GTR_HOT,   GTR_PANE,  False, "the golem trust: a link under the pointer"),
    (GTR_INK,   GTR_PANE2, False, "the golem trust: a quotation's words, and the focus ring in one"),
    (GTR_INK2,  GTR_PANE2, False, "the golem trust: who said a quotation and where it was read"),
    (GTR_LINK,  GTR_PANE2, False, "the golem trust: a link under a quotation"),
    (GTR_HOT,   GTR_PANE2, False, "the golem trust: a link under a quotation, under the pointer"),
    (GTR_CHALK, GTR_SLATE, False, "the golem trust: the words held up on a slate, the focus ring there, a link on it "
                                  "under the pointer, and the share card's name and lines"),
    (GTR_CHALK2, GTR_SLATE, False, "the golem trust: who said the words on a slate, and the share card's line over the name"),
    (GTR_PANE,  GTR_SLATE, False, "the golem trust: a link on a slate"),
    # ── Breaker Breaker (§125) ──────────────────────────────────────────────
    # Every word on the dark, which is the cab, the road and the sky alike, or on
    # the screen's glass; no word on a lamp.
    (BKB_TEXT,  BKB_NIGHT, False, "breaker breaker: every paragraph, heading and quotation, the slang's meanings, "
                                  "the records' runtimes and the blurb on the street door"),
    (BKB_DIM,   BKB_NIGHT, False, "breaker breaker: the trail, the line over the name, the caption under the "
                                  "convoy, whose each quotation is, the records' lines, each song's length, the "
                                  "credits, and the job marker's microphone, held to the body threshold a marker is"),
    (BKB_AMBER, BKB_NIGHT, False, "breaker breaker: the name, every link and the backlink, each piece of slang, "
                                  "what our CB took, the focus ring, the songs' own buttons, the door's name and "
                                  "knock, and the marker's push-to-talk button"),
    (BKB_NIGHT, BKB_AMBER, False, "breaker breaker: Put it on in the cab, and a song's button under the pointer"),
    (BKB_TEXT,  BKB_GLASS, False, "breaker breaker: the screen in the cab's own words, and a song's plate after "
                                  "its press"),
    (BKB_AMBER, BKB_GLASS, False, "breaker breaker: the screen's name on its glass, and PRESS PLAY on a plate"),
    # FANTASY FANCY DRESS: every word stands on the dark in front of the sheers
    # or on a plate a little lighter, never in the light; the gold sheer names
    # each rail and rings the focus, and a gold or rose button carries the dark.
    (FFD_INK,     FFD_GROUND,  False, "fantasy fancy dress: the name, the line under it, the lede, every heading, the house rules"),
    (FFD_INK,     FFD_PANEL,   False, "fantasy fancy dress: every piece's name on its rail, the readout, a quiet button's words"),
    (FFD_INK2,    FFD_GROUND,  False, "fantasy fancy dress: the trail, the line over the name, the credits' fine print"),
    (FFD_INK2,    FFD_PANEL,   False, "fantasy fancy dress: how each piece feels and goes on, who came through, the fine print in the mirror"),
    (FFD_LINK,    FFD_GROUND,  False, "fantasy fancy dress: every link on the dark, and the backlink"),
    (FFD_LINK,    FFD_PANEL,   False, "fantasy fancy dress: a link in the mirror"),
    (FFD_GOLD,    FFD_PANEL,   False, "fantasy fancy dress: each rail's name, and the focus ring on a plate"),
    (FFD_GOLD,    FFD_GROUND,  False, "fantasy fancy dress: the focus ring on the dark"),
    (FFD_GROUND,  FFD_GOLD,    False, "fantasy fancy dress: a gold button's words"),
    (BGH_BARK,    BGH_SKY,     False, "bough house: the name, the line under it, the lede, every heading on the sky"),
    (BGH_BARK,    BGH_PLANK,   False, "bough house: every word on a plank -- whose it is, Ben, the song, the pebble path, the credits"),
    (BGH_BARK2,   BGH_SKY,     False, "bough house: the trail and the line over the name"),
    (BGH_BARK2,   BGH_PLANK,   False, "bough house: the song's credit and the fine print on a plank"),
    (BGH_RUST,    BGH_SKY,     False, "bough house: the backlink, and a link on the sky"),
    (BGH_RUST,    BGH_PLANK,   False, "bough house: every link on a plank, GROVE's among them"),
    (BGH_CRIMSON, BGH_SKY,     False, "bough house: a link under the pointer, and the focus ring, on the sky"),
    (BGH_CRIMSON, BGH_PLANK,   False, "bough house: the same on a plank"),
    (BGH_PLANK,   BGH_BARK,    False, "bough house: the record's words, on its bark-dark plate"),
    (BGH_GOLD,    BGH_BARK,    False, "bough house: PRESS PLAY on the record's plate"),
    (BGH_PLANK,   BGH_TRUNK,   False, "bough house: the record's words under the pointer"),
    (BGH_GOLD,    BGH_TRUNK,   False, "bough house: PRESS PLAY under the pointer"),

    # THE LITTLE BIG TOP (love.css §147). Every word sits on flat ground, the
    # night inside the tent or a plum card; the stripes are only in the drawing.
    (AAR_SILVER,  AAR_NIGHT,  False, "aerial arbour: the line under the name, the lede, every word between the cards"),
    (AAR_SILVER,  AAR_PANEL,  False, "aerial arbour: every word on a card, and on the job marker's panel"),
    (AAR_SILVER2, AAR_NIGHT,  False, "aerial arbour: the trail and the line over the name"),
    (AAR_SILVER2, AAR_PANEL,  False, "aerial arbour: the fine print on a card"),
    (AAR_PINK,    AAR_NIGHT,  False, "aerial arbour: the name, the backlink, a link on the night"),
    (AAR_PINK,    AAR_PANEL,  False, "aerial arbour: every heading on a card and every link on one"),
    (AAR_GLOW,    AAR_NIGHT,  False, "aerial arbour: a link under the pointer, and the focus ring, on the night"),
    (AAR_GLOW,    AAR_PANEL,  False, "aerial arbour: the same on a card"),
    (LBW_MOSS,  LBW_DIM,   False, "luis's burrow: the line under the name, the lede, every word between the cushions, a clip's button"),
    (LBW_MOSS2, LBW_DIM,   False, "luis's burrow: the trail, the line over the name and the fine print under the rack"),
    (LBW_LINK,  LBW_DIM,   False, "luis's burrow: the name, the backlink, a link on the dim, PRESS PLAY on a clip"),
    (LBW_GLOW,  LBW_DIM,   False, "luis's burrow: a link under the pointer, and the focus ring, on the dim"),
    (LBW_INK,   LBW_CUSH,  False, "luis's burrow: every word and heading on an orange cushion"),
    (LBW_INK,   LBW_CUSH2, False, "luis's burrow: every word on an apricot cushion, a clip's title, the job marker's panel"),
    (LBW_INK2,  LBW_CUSH2, False, "luis's burrow: a clip's channel, date and runtime"),
    (LBW_CLINK, LBW_CUSH,  False, "luis's burrow: a link on an orange cushion"),
    (LBW_CLINK, LBW_CUSH2, False, "luis's burrow: a link on an apricot cushion and on the job marker's panel"),
    (LBW_MOSS,  LBW_TV,    False, "luis's burrow: the words on the telly while nothing is on it"),
    (LBW_LINK,  LBW_TV,    False, "luis's burrow: the telly's own name on it"),
    (LBW_CUSH2, LBW_INK,   False, "luis's burrow: the words on a button, Put it on the telly and Switch the telly off"),

    # CAVENDISH PRIMARY CLASSROOM (love.css §152). A pale room on a dark street,
    # so its link colour and its focus ring are decided at the room.
    (CPC_INK,   CPC_WALL,  False, "cavendish primary classroom: the line under the name, the lede, and every word on the putty wall"),
    (CPC_INK,   CPC_CARD,  False, "cavendish primary classroom: every word on a sheet, on a setting's button, and on the job marker's panel"),
    (CPC_INK2,  CPC_WALL,  False, "cavendish primary classroom: the trail and the line over the name"),
    (CPC_INK2,  CPC_CARD,  False, "cavendish primary classroom: the fine print and a quotation's credit on a sheet"),
    (CPC_TEAL,  CPC_WALL,  False, "cavendish primary classroom: the name"),
    (CPC_TEAL,  CPC_CARD,  False, "cavendish primary classroom: every heading on a sheet, and a list's markers"),
    (CPC_CARD,  CPC_TEAL,  False, "cavendish primary classroom: the words on a setting that is pressed"),
    (CPC_LINK,  CPC_WALL,  False, "cavendish primary classroom: the backlink, and a link on the putty wall"),
    (CPC_LINK,  CPC_CARD,  False, "cavendish primary classroom: every link on a sheet"),
    (CPC_LINK2, CPC_WALL,  False, "cavendish primary classroom: a link under the pointer, and the focus ring, on the wall"),
    (CPC_LINK2, CPC_CARD,  False, "cavendish primary classroom: the same on a sheet"),
    (CPC_CAVE_INK,  CPC_CAVE, False, "cavendish primary classroom: every word on the cave's dark sheet, its headings and a link under the pointer"),
    (CPC_CAVE_LINK, CPC_CAVE, False, "cavendish primary classroom: every link on the cave's sheet, its markers and its focus ring"),

    # NEW PARTINGTON POWER'S HOUSE (love.css §151). Every word sits on the
    # porch's shade or a card; the pastel farm and the wire are only in the drawing.
    (BKH_TEXT,  BKH_SHADE, False, "new partington power's house: the line under the name, the lede, every word between the cards"),
    (BKH_TEXT,  BKH_BOARD, False, "new partington power's house: every word on a card, and on the job marker's panel"),
    (BKH_DIM,   BKH_SHADE, False, "new partington power's house: the trail and the line over the name"),
    (BKH_DIM,   BKH_BOARD, False, "new partington power's house: the fine print on a card"),
    (BKH_PEACH, BKH_SHADE, False, "new partington power's house: the name"),
    (BKH_PEACH, BKH_BOARD, False, "new partington power's house: every heading on a card, and a list's markers"),
    (BKH_LILAC, BKH_BOARD, False, "new partington power's house: a smaller heading on a card"),
    (BKH_SKY,   BKH_SHADE, False, "new partington power's house: the backlink and a link on the shade"),
    (BKH_SKY,   BKH_BOARD, False, "new partington power's house: every link on a card"),
    (BKH_MINT,  BKH_SHADE, False, "new partington power's house: a link under the pointer, and the focus ring, on the shade"),
    (BKH_MINT,  BKH_BOARD, False, "new partington power's house: the same on a card"),
    (SFB_INK,   SFB_HALL,   False, "scalable feast ballroom: every word on the hall, the lede, the line under the name, the street door's blurb ground"),
    (SFB_INK2,  SFB_HALL,   False, "scalable feast ballroom: the trail, and the street door's blurb"),
    (SFB_GILT,  SFB_HALL,   False, "scalable feast ballroom: the name, the line over it, every heading on the hall, and the street door's name"),
    (SFB_LINK,  SFB_HALL,   False, "scalable feast ballroom: every link and the backlink on the hall, the street door's knock, the focus ring, and the job marker's wire"),
    (SFB_HOT,   SFB_HALL,   False, "scalable feast ballroom: a link under the pointer on the hall"),
    (SFB_INK,   SFB_PLAQUE, False, "scalable feast ballroom: every word on a plaque, in the height and on every card in the hall"),
    (SFB_INK2,  SFB_PLAQUE, False, "scalable feast ballroom: a quotation's credit, and where a living room is"),
    (SFB_GILT,  SFB_PLAQUE, False, "scalable feast ballroom: every heading on a plaque, and a living room's name"),
    (SFB_LINK,  SFB_PLAQUE, False, "scalable feast ballroom: a link on a plaque"),
    (SFB_HOT,   SFB_PLAQUE, False, "scalable feast ballroom: a link under the pointer on a plaque"),
] + [
    (ink, pale, False, f"scalable feast ballroom: {what} under the {cloth} canopy, on the pale of its cloth")
    for cloth, pale in SFB_PALES.items()
    for ink, what in ((SFB_INK, "every word"), (SFB_GILT, "the canopy's name"))
] + [
    (EFW_TEXT,    EFW_NIGHT,   False, "mountain man: the name, the line under it, the lede and the switch's words on the night"),
    (EFW_DIM,     EFW_NIGHT,   False, "mountain man: the trail, the line over the name and the status line on the night"),
    (EFW_LINK,    EFW_NIGHT,   False, "mountain man: the backlink, a link on the night, and the focus ring there"),
    (EFW_LINK2,   EFW_NIGHT,   False, "mountain man: a link under the pointer on the night"),
    (EFW_TEXT,    EFW_PANEL,   False, "mountain man: every word and heading on a panel -- whose it is, the switch, the spring, the wolves, the screen, the window, the cable car, the credits, the job marker's panel, the gallery"),
    (EFW_DIM,     EFW_PANEL,   False, "mountain man: the fine print on a panel -- a row's channel and date, the rack's date line, the playlist's credit, where the photographs were taken, the waiting note"),
    (EFW_LINK,    EFW_PANEL,   False, "mountain man: every link on a panel, David's page among them, and the focus ring there"),
    (EFW_LINK2,   EFW_PANEL,   False, "mountain man: a link under the pointer on a panel"),
    (EFW_TEXT,    EFW_SCREEN,  False, "mountain man: the words on the big screen's plate and on every plate on the rack"),
    (EFW_LINK,    EFW_SCREEN,  False, "mountain man: PRESS PLAY on those plates"),
    (EFW_TEXT,    EFW_IRON,    False, "mountain man: a plate under the pointer"),
    (EFW_TEXT,    EFW_IRON2,   False, "mountain man: every button -- the switch, Next colour, the howl, the window"),
    (EFW_NIGHT,   EFW_LINK,    False, "mountain man: a button under the pointer"),
    (FFD_GROUND,  FFD_ROSE,    False, "fantasy fancy dress: the way back to the Dress-Up Den's words"),
    (FFD_GROUND,  FFD_INK,     False, "fantasy fancy dress: a button under the pointer"),
    (FFD_EDGE,    FFD_PANEL,   False, "fantasy fancy dress: the rim of a quiet button and of a print or colours list, on a plate (a control.s edge, held to the body threshold anyway)"),

    # ── The Community Center (§51) ───────────────────────────────────────────
    (CTR_INK,   CTR_PLASTER, False, "community: the name, the lede, every heading, every paragraph, the "
                                    "house norms and the list of how the radio works, on the lime plaster"),
    (CTR_INK2,  CTR_PLASTER, False, "community: the trail, the lines over and under the name, the fine print, "
                                    "the list numbers and the line of credits"),
    (CTR_LINK,  CTR_PLASTER, False, "community: every link on the plaster and the backlink"),
    (CTR_INK,   CTR_ASH,    False, "community: every word on the front desk, the labels, what you type"),
    (CTR_INK2,  CTR_ASH,    False, "community: the fine print on the desk"),
    (CTR_LINK,  CTR_ASH,    False, "community: the links on the front desk"),
    (CTR_ASH,   CTR_INK,    False, "community: Sign on and Sign off, ash on ink"),
    (CTR_ASH,   CTR_INK2,   False, "community: a button under the pointer"),
    (CTR_GRAIN, CTR_ASH,    False, "community: the desk's edge against its own top, held to the "
                                   "body threshold so the desk reads as a thing standing there"),
    (CTR_GRAIN, CTR_PLASTER, True, "community: the grain edge carrying every pale ash thing against the "
                                   "plaster -- the desk, the pigeonholes, the map and its roller, the zoom "
                                   "buttons, the window's frame and the seat -- since ash on plaster is 1.15"),
    (CTR_INK,   CTR_ASH,    False, "community: the outline carrying every part of the radio on the desk"),
    (CTR_FORM,  CTR_INK,    False, "community: the radio's channel window reading 19"),
    (CTR_INK,   CTR_PLASTER, False, "community: the job marker, a leaf from the sill carried by its ink outline"),
    (CTR_INK,   CTR_PLATE,  False, "community: the name on every slot's label holder on the board"),
    (CTR_INK2,  CTR_PLATE,  False, "community: the line under it saying which room the slot is for, "
                                   "and the rule along the plate's foot"),
    (CTR_INK,   CTR_FORM,   False, "community: every word on the sheet standing in a slot"),
    (CTR_INK2,  CTR_FORM,   False, "community: the rule above how to send it"),
    (CTR_LINK,  CTR_FORM,   False, "community: every link on a slot's sheet"),
    (CTR_GRAIN, CTR_ASH,    True,  "community: each pigeonhole's grain edge against the ash frame, so each "
                                   "slot reads as a slot"),
    (CTR_GRAIN, CTR_HOLLOW, True,  "community: the same edge against the hole's own shade"),
    # The member map, a pull-down wall map: the sea is the north sky's paint, the land the ash, the coast
    # its grain, the pins the links' terracotta with how many in the sheets' white.
    (CTR_FORM,  CTR_LINK,   False, "community: the number on a member map pin, how many of us are there"),
    (CTR_LINK,  CTR_SKY,    True,  "community: a member map pin against the sea, graphics threshold"),
    (CTR_LINK,  CTR_ASH,    True,  "community: a member map pin against the land, graphics threshold"),
    (CTR_GRAIN, CTR_SKY,    True,  "community: the member map's coast against the sea, which is what tells land from sea"),
    (CTR_INK,   CTR_PLATE,  False, "community: the words on the member map's zoom and move buttons"),
    (CTR_INK,   CTR_SKY,    False, "community: a zoom button under the pointer"),
    (CTR_GRAIN, CTR_ASH,    True,  "community: the member map zoomed in, a border or a state line across the land"),
    (CTR_INK,   CTR_PLASTER, False, "community: the door on the street -- its name on the sage plaster"),
    (CTR_INK2,  CTR_PLASTER, False, "community: the door's blurb"),
    (CTR_LINK,  CTR_PLASTER, False, "community: the door's knock, sign on"),

    # ── The CB radio (cb.css, tokens in love.css §2) ─────────────────────────
    # Furniture, not a room: it floats in every room once somebody has signed on,
    # inside a shadow root no room can reach, so these pairs are the whole of
    # what it can ever put on a screen. It keeps its own clothes everywhere.
    (CB_STEEL,  CB_CASE,  False, "cb: every word on the case -- who you are on the channel as, the "
                                 "label over the message box, the status line, every button"),
    (CB_STEEL,  CB_BAR,   False, "cb: the name on the bar and the bar's buttons' words where the "
                                 "bar shows round them"),
    (CB_AMBER,  CB_LCD,   False, "cb: every message, handle and link on the readout, the channel "
                                 "number, and what you type into the message box"),
    (CB_AMBER2, CB_LCD,   False, "cb: the time on each message and the line saying nobody has said "
                                 "anything today"),
    (CB_AMBER,  CB_CASE,  False, "cb: the link to the house norms, and the focus ring on the case"),
    (CB_AMBER,  CB_BAR,   False, "cb: the focus ring on the bar's buttons"),
    (CB_LCD,    CB_AMBER, False, "cb: BASE, the moderators' mark, dark on an amber tag"),
    (CB_AMBER,  CB_LCD,   False, "cb: CLAIMED on a message, amber and outlined on the readout, so it "
                                 "is never mistaken for BASE's filled tag"),
    (CB_AMBER,  CB_CASE,  False, "cb: CLAIMED beside your own handle on the case"),
    (FX_TEXT, FX_CASE, False, "fractal window: every button's words, on the case"),
    (FX_TEXT, FX_BAR,  False, "fractal window: its name on the bar"),
    (FX_DIM,  FX_CASE, False, "fractal window: the words saying what the picture is, the Speed label, "
                              "and every button's border and the frame's rim, held to the body "
                              "threshold for the radio's reason"),
    (FX_DIM,  FX_BAR,  False, "fractal window: the edge of the bar's buttons against the bar"),
    (FX_LIT,  FX_CASE, False, "fractal window: the focus ring, and the pressed speed's edge"),
    (FX_LIT,  FX_BAR,  False, "fractal window: the focus ring on the bar's buttons"),
    (FX_ON,   FX_LIT,  False, "fractal window: the pressed speed's word, dark on lime"),
    (LSM["warm"]["ink"], LSM["warm"]["g"], False, "low-stimulation mode warm: every word, on the ground"),
    (LSM["warm"]["quiet"], LSM["warm"]["g"], False, "low-stimulation mode warm: the CB's quiet lines and its headings, on the ground"),
    (LSM["warm"]["link"], LSM["warm"]["g"], False, "low-stimulation mode warm: every link and the focus ring, on the ground"),
    (LSM["warm"]["line"], LSM["warm"]["g"], True, "low-stimulation mode warm: the edge of every control and box, on the ground (3:1, a control's edge)"),
    (LSM["warm"]["ink"], LSM["warm"]["plate"], False, "low-stimulation mode warm: every word, on the plate (a pressed control, the radio's bar and readout)"),
    (LSM["warm"]["quiet"], LSM["warm"]["plate"], False, "low-stimulation mode warm: the CB's quiet lines and its headings, on the plate (a pressed control, the radio's bar and readout)"),
    (LSM["warm"]["link"], LSM["warm"]["plate"], False, "low-stimulation mode warm: every link and the focus ring, on the plate (a pressed control, the radio's bar and readout)"),
    (LSM["warm"]["line"], LSM["warm"]["plate"], True, "low-stimulation mode warm: the edge of every control and box, on the plate (a pressed control, the radio's bar and readout) (3:1, a control's edge)"),
    (LSM["warm"]["line"], INK2, True, "low-stimulation mode warm: its button's edge in the dial's box, before it is pressed (3:1)"),
    (LSM["cool"]["ink"], LSM["cool"]["g"], False, "low-stimulation mode cool: every word, on the ground"),
    (LSM["cool"]["quiet"], LSM["cool"]["g"], False, "low-stimulation mode cool: the CB's quiet lines and its headings, on the ground"),
    (LSM["cool"]["link"], LSM["cool"]["g"], False, "low-stimulation mode cool: every link and the focus ring, on the ground"),
    (LSM["cool"]["line"], LSM["cool"]["g"], True, "low-stimulation mode cool: the edge of every control and box, on the ground (3:1, a control's edge)"),
    (LSM["cool"]["ink"], LSM["cool"]["plate"], False, "low-stimulation mode cool: every word, on the plate (a pressed control, the radio's bar and readout)"),
    (LSM["cool"]["quiet"], LSM["cool"]["plate"], False, "low-stimulation mode cool: the CB's quiet lines and its headings, on the plate (a pressed control, the radio's bar and readout)"),
    (LSM["cool"]["link"], LSM["cool"]["plate"], False, "low-stimulation mode cool: every link and the focus ring, on the plate (a pressed control, the radio's bar and readout)"),
    (LSM["cool"]["line"], LSM["cool"]["plate"], True, "low-stimulation mode cool: the edge of every control and box, on the plate (a pressed control, the radio's bar and readout) (3:1, a control's edge)"),
    (LSM["cool"]["line"], INK2, True, "low-stimulation mode cool: its button's edge in the dial's box, before it is pressed (3:1)"),
    (LSM["green"]["ink"], LSM["green"]["g"], False, "low-stimulation mode green: every word, on the ground"),
    (LSM["green"]["quiet"], LSM["green"]["g"], False, "low-stimulation mode green: the CB's quiet lines and its headings, on the ground"),
    (LSM["green"]["link"], LSM["green"]["g"], False, "low-stimulation mode green: every link and the focus ring, on the ground"),
    (LSM["green"]["line"], LSM["green"]["g"], True, "low-stimulation mode green: the edge of every control and box, on the ground (3:1, a control's edge)"),
    (LSM["green"]["ink"], LSM["green"]["plate"], False, "low-stimulation mode green: every word, on the plate (a pressed control, the radio's bar and readout)"),
    (LSM["green"]["quiet"], LSM["green"]["plate"], False, "low-stimulation mode green: the CB's quiet lines and its headings, on the plate (a pressed control, the radio's bar and readout)"),
    (LSM["green"]["link"], LSM["green"]["plate"], False, "low-stimulation mode green: every link and the focus ring, on the plate (a pressed control, the radio's bar and readout)"),
    (LSM["green"]["line"], LSM["green"]["plate"], True, "low-stimulation mode green: the edge of every control and box, on the plate (a pressed control, the radio's bar and readout) (3:1, a control's edge)"),
    (LSM["green"]["line"], INK2, True, "low-stimulation mode green: its button's edge in the dial's box, before it is pressed (3:1)"),
    (LSM["red"]["ink"], LSM["red"]["g"], False, "low-stimulation mode red: every word, on the ground"),
    (LSM["red"]["quiet"], LSM["red"]["g"], False, "low-stimulation mode red: the CB's quiet lines and its headings, on the ground"),
    (LSM["red"]["link"], LSM["red"]["g"], False, "low-stimulation mode red: every link and the focus ring, on the ground"),
    (LSM["red"]["line"], LSM["red"]["g"], True, "low-stimulation mode red: the edge of every control and box, on the ground (3:1, a control's edge)"),
    (LSM["red"]["ink"], LSM["red"]["plate"], False, "low-stimulation mode red: every word, on the plate (a pressed control, the radio's bar and readout)"),
    (LSM["red"]["quiet"], LSM["red"]["plate"], False, "low-stimulation mode red: the CB's quiet lines and its headings, on the plate (a pressed control, the radio's bar and readout)"),
    (LSM["red"]["link"], LSM["red"]["plate"], False, "low-stimulation mode red: every link and the focus ring, on the plate (a pressed control, the radio's bar and readout)"),
    (LSM["red"]["line"], LSM["red"]["plate"], True, "low-stimulation mode red: the edge of every control and box, on the plate (a pressed control, the radio's bar and readout) (3:1, a control's edge)"),
    (LSM["red"]["line"], INK2, True, "low-stimulation mode red: its button's edge in the dial's box, before it is pressed (3:1)"),
    (BBR["dusk"]["ink"], BBR["dusk"]["g"], False, "bodymind break (dark devices): every word, on the ground"),
    (BBR["dusk"]["quiet"], BBR["dusk"]["g"], False, "bodymind break (dark devices): the quiet lines, the credit and the runtime, on the ground"),
    (BBR["dusk"]["leaf"], BBR["dusk"]["g"], False, "bodymind break (dark devices): the links, the focus ring and every button's edge, on the ground"),
    (BBR["dusk"]["ink"], BBR["dusk"]["plate"], False, "bodymind break (dark devices): every word, on the forest's plate"),
    (BBR["dusk"]["quiet"], BBR["dusk"]["plate"], False, "bodymind break (dark devices): the quiet lines, the credit and the runtime, on the forest's plate"),
    (BBR["dusk"]["leaf"], BBR["dusk"]["plate"], False, "bodymind break (dark devices): the links, the focus ring and every button's edge, on the forest's plate"),
    (BBR["dusk"]["ink"], BBR["dusk"]["far"], False, "bodymind break (dark devices): every word, on the far trees"),
    (BBR["dusk"]["quiet"], BBR["dusk"]["far"], False, "bodymind break (dark devices): the quiet lines, the credit and the runtime, on the far trees"),
    (BBR["dusk"]["leaf"], BBR["dusk"]["far"], False, "bodymind break (dark devices): the links, the focus ring and every button's edge, on the far trees"),
    (BBR["dusk"]["ink"], BBR["dusk"]["near"], False, "bodymind break (dark devices): every word, on the near trees"),
    (BBR["dusk"]["quiet"], BBR["dusk"]["near"], False, "bodymind break (dark devices): the quiet lines, the credit and the runtime, on the near trees"),
    (BBR["dusk"]["leaf"], BBR["dusk"]["near"], False, "bodymind break (dark devices): the links, the focus ring and every button's edge, on the near trees"),
    (BBR["dusk"]["g"], BBR["dusk"]["leaf"], False, "bodymind break (dark devices): I'm back, the ground on a leaf button"),
    (BBR["mist"]["ink"], BBR["mist"]["g"], False, "bodymind break (light devices): every word, on the ground"),
    (BBR["mist"]["quiet"], BBR["mist"]["g"], False, "bodymind break (light devices): the quiet lines, the credit and the runtime, on the ground"),
    (BBR["mist"]["leaf"], BBR["mist"]["g"], False, "bodymind break (light devices): the links, the focus ring and every button's edge, on the ground"),
    (BBR["mist"]["ink"], BBR["mist"]["plate"], False, "bodymind break (light devices): every word, on the forest's plate"),
    (BBR["mist"]["quiet"], BBR["mist"]["plate"], False, "bodymind break (light devices): the quiet lines, the credit and the runtime, on the forest's plate"),
    (BBR["mist"]["leaf"], BBR["mist"]["plate"], False, "bodymind break (light devices): the links, the focus ring and every button's edge, on the forest's plate"),
    (BBR["mist"]["ink"], BBR["mist"]["far"], False, "bodymind break (light devices): every word, on the far trees"),
    (BBR["mist"]["quiet"], BBR["mist"]["far"], False, "bodymind break (light devices): the quiet lines, the credit and the runtime, on the far trees"),
    (BBR["mist"]["leaf"], BBR["mist"]["far"], False, "bodymind break (light devices): the links, the focus ring and every button's edge, on the far trees"),
    (BBR["mist"]["ink"], BBR["mist"]["near"], False, "bodymind break (light devices): every word, on the near trees"),
    (BBR["mist"]["quiet"], BBR["mist"]["near"], False, "bodymind break (light devices): the quiet lines, the credit and the runtime, on the near trees"),
    (BBR["mist"]["leaf"], BBR["mist"]["near"], False, "bodymind break (light devices): the links, the focus ring and every button's edge, on the near trees"),
    (BBR["mist"]["g"], BBR["mist"]["leaf"], False, "bodymind break (light devices): I'm back, the ground on a leaf button"),
    # Bring Your Muchness (muchness.css), the fanfare for turning up to MAX
    # GLITTER: every word on the sign's night. The letters' shine passes
    # between the two golds and white, so all three are held as the words.
    (MUCH["gold"], MUCH["night"], False, "bring your muchness: the words, in gold, on the sign's night"),
    (MUCH["gold-2"], MUCH["night"], False, "bring your muchness: the words where the shine passes, pale gold, on the sign's night"),
    (MUCH["white"], MUCH["night"], False, "bring your muchness: the words at the shine's brightest, on the sign's night"),
    (MUCH["lilac"], MUCH["night"], False, "bring your muchness: MAX GLITTER over the words, on the sign's night"),
    (MUCH["gold"], MUCH["night"], True, "bring your muchness: the sign's gold edge, on its night (3:1)"),
    ("#F2B93B", "#A01B20", True, "Lunar New Year: the gold on a red envelope and a lantern, large (3:1)"),
    # Seasonal cheer (cheer.css), the chat page's: the line over each greeting, on
    # its sign, which is its theme's bar. CB_ROLES holds the amber and the steel.
    *[(CB_SCHEMES[n]["amber2"], CB_SCHEMES[n]["bar"], False, f"seasonal cheer: the line over the greeting, on {n}'s sign")
      for n in ("Pumpkin Patch", "Día de Muertos", "Diwali", "Thanksgiving", "Hanukkah", "Christmas", "Kwanzaa", "New Year’s", "Lunar New Year", "Valentine's Day")],
    *[(d[ink], d["bar"], False, f"seasonal cheer, {n}: {what}, on its sign") for n, (_g, d) in CHEERS.items()
      for ink, what in (("amber", "the greeting and the sign's edge"), ("amber-2", "the line over the greeting"), ("steel", "the way back"))],
    (CB_STEEL2, CB_CASE,  False, "cb: every button's border and the case's rim, held to the body "
                                 "threshold because a button you cannot find the edge of is a "
                                 "button you cannot find; and the heading over each part of the "
                                 "radio, lettered on the case (2026-10-13)"),
    (CB_AMBER2, CB_CASE,  False, "cb: the quiet lines on the case -- a profile opened from Who's "
                                 "online while it is still looking, and the pets tray's own; "
                                 "the tray had used it since it opened with no pair held"),
    # THE WORLD ROOM (§119): the garden spider's web at dawn. Every ink is held
    # against the dark before it, a garden's bed and an active room's line,
    # because a room's line can stand on any of the three.
    ("#EAEFF8", "#121730", False, "world: every word: the lede, a room's line, a garden's name, the h1, the backlink's neighbours, the job marker, on the dark before the dawn"),
    ("#A9B2CC", "#121730", False, "world: the quiet lines: the trail, the status, when a quiet room was last busy, the small print, on the dark before the dawn"),
    ("#F5C49C", "#121730", False, "world: every link, the tagline, the controls' names and the focus ring, on the dark before the dawn"),
    ("#CBB8F4", "#121730", False, "world: a link you have followed, on the dark before the dawn"),
    ("#A3DDB0", "#121730", False, "world: who is here, in a room's line, on the dark before the dawn"),
    ("#EAEFF8", "#1B2242", False, "world: every word: the lede, a room's line, a garden's name, the h1, the backlink's neighbours, the job marker, on a garden's bed"),
    ("#A9B2CC", "#1B2242", False, "world: the quiet lines: the trail, the status, when a quiet room was last busy, the small print, on a garden's bed"),
    ("#F5C49C", "#1B2242", False, "world: every link, the tagline, the controls' names and the focus ring, on a garden's bed"),
    ("#CBB8F4", "#1B2242", False, "world: a link you have followed, on a garden's bed"),
    ("#A3DDB0", "#1B2242", False, "world: who is here, in a room's line, on a garden's bed"),
    ("#EAEFF8", "#283266", False, "world: every word: the lede, a room's line, a garden's name, the h1, the backlink's neighbours, the job marker, on an active room's line"),
    ("#A9B2CC", "#283266", False, "world: the quiet lines: the trail, the status, when a quiet room was last busy, the small print, on an active room's line"),
    ("#F5C49C", "#283266", False, "world: every link, the tagline, the controls' names and the focus ring, on an active room's line"),
    ("#CBB8F4", "#283266", False, "world: a link you have followed, on an active room's line"),
    ("#A3DDB0", "#283266", False, "world: who is here, in a room's line, on an active room's line"),
    ("#121730", "#FFA08C", False, "world: Call going, on its coral badge"),
    *[(sc[fg], sc[bg], False, f"cb, {name}: {what}")
      for name, sc in CB_SCHEMES.items() for fg, bg, what in CB_ROLES],



]

# THE HERMITAGE'S CHAIRS ARE IN THE LIST AGAIN, and the episode stays written
# down because the way it hid is the interesting part. This file held three
# hexes for those bean bags that the page has NEVER used -- lighter by a long
# way -- while the chairs take their colour inline out of data/hermitage.json,
# and three matching --bag-N properties sat dead in :root keeping the story
# plausible. So every run passed while the magenta measured 2.79 and the teal
# 3.38 against the 4.5 their copy needs. check-contrast-live.py found it by
# measuring what renders. Ryan's call, 2026-09-21: lighten the two, moving
# nothing but the lightness, so all three chairs sit together at 4.80 to 4.82
# rather than one of them jumping to 7.3. WHEN A COLOUR LIVES IN A DATA FILE,
# THE PAIR HAS TO COME FROM THE DATA FILE.

# NOT IN THE LIST, AND IT SHOULD BE: cream (#FFF3E6) on the same #FF5AA6 ground
# measures 2.64 and fails. That is the Pink Pony Club's own h1 and h2, over the
# room's own glow, on the live page -- flat on #FF3D9A they are 3.01, which is
# 3:1 by four thousandths, and any ray at all takes them under. Adding the pair
# here without fixing the room would only turn every run red, and the fix is a
# choice about how that room looks, which is not a checker's to make. It is
# written down here rather than in a commit message because this file is where
# somebody goes looking. The share card leaves the glow off until it is decided.


# ROOMS BROUGHT IN BY tools/import-room.py carry their pairs in their own data
# file, measured off the room as it rendered at import, because their colours
# came in with them rather than being chosen here. WHEN A COLOUR LIVES IN A DATA
# FILE, THE PAIR HAS TO COME FROM THE DATA FILE -- the chairs' lesson above.
# Each entry says it was measured by the import and not chosen by a person, and
# the file is replaced whole when the room is imported again.
IMPORTED_ORNAMENT = {}
for _room in sorted((ROOT / "data" / "rooms").glob("*.json")):
    _r = json.loads(_room.read_text())
    for _p in _r.get("pairs", []):
        PAIRS.append((_p["ink"], _p["ground"], _p["large"],
                      f"{_r['title']} (imported, measured {_r['imported']}): {_p['where']}"))
    IMPORTED_ORNAMENT.update({h.lower(): why for h, why in _r.get("ornament", {}).items()})

fails = []
for fg, bg, large, where in PAIRS:
    need = 3.0 if large else 4.5
    r = ratio(fg, bg)
    tag = "large" if large else "body "
    if r < need:
        fails.append((r, need, fg, bg, where))
        print(f"FAIL  {r:5.2f} (need {need}) {tag}  {fg} on {bg}  — {where}")

# HIGH CONTRAST PROMISES MORE THAN THE BAR: every pair at 7:1, WCAG's
# enhanced level, because that is what somebody choosing it is asking for.
_dims = {k: {p.replace("-", ""): v.upper() for p, v in re.findall(r"--cb-highlight-([a-z0-9-]+):\s*(#[0-9A-Fa-f]{6})", b)}
         for k, b in re.findall(r'html\[data-cb-dim="(\w+)"\] \{([^}]*)\}', (ROOT / "love.css").read_text())}
if _dims != CB_DIM:
    print(f"FAIL  High contrast light's steps of brightness are {_dims} in love.css and {CB_DIM} here.")
    fails.append((0, 7, "", "", "cb: the steps of brightness"))
for name, sc in [(n, CB_SCHEMES[n]) for n in CB_HIGH] + [(f"High contrast light, {k}", {**CB_SCHEMES["High contrast light"], **d}) for k, d in CB_DIM.items()]:
    for fg, bg, what in CB_ROLES:
        r = ratio(sc[fg], sc[bg])
        if r < 7:
            fails.append((r, 7, sc[fg], sc[bg], f"cb, {name}: {what}"))
            print(f"FAIL  {r:5.2f} (need 7) body   {sc[fg]} on {sc[bg]}  — cb, {name}: {what}")

# LESS COLOUR (2026-12-29, Colour under Comfort on the radio): a saturate() filter
# over the CB, whose arithmetic is worked out here as a browser does it. Every
# theme's pairs are measured again at each step the radio offers, words at 4.5 and
# the focus ring on the bar, the one pair that carries no words, at 3. A theme
# that fails keeps its colour, so cb.css and call.js must both name exactly those.
def _less(h, k):
    c = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
    grey = .213 * c[0] + .715 * c[1] + .072 * c[2]
    return "#" + "".join(f"{round(min(255, max(0, grey + (x - grey) * k))):02X}" for x in c)


_steps = [float(x) for x in re.findall(r"saturate\(([\d.]+)\)", (ROOT / "cb.js").read_text())]
_themes = {n: k for k, n in re.findall(r"\['([a-z0-9]+)', '((?:[^'\\]|\\.)*)', '", (ROOT / "call.js").read_text())}
_themes = {n.encode().decode("unicode_escape"): k for n, k in _themes.items()}
_must = set()
for _name, _sc in {**CB_SCHEMES, **{"High contrast light, " + k: {**CB_SCHEMES["High contrast light"], **d} for k, d in CB_DIM.items()}, "Amber": dict(case=CB_CASE, bar=CB_BAR, steel=CB_STEEL, steel2=CB_STEEL2,
                                               lcd=CB_LCD, amber=CB_AMBER, amber2=CB_AMBER2)}.items():
    for _fg, _bg, _ in CB_ROLES:
        if any(ratio(_less(_sc[_fg], _k), _less(_sc[_bg], _k)) < (3 if (_fg, _bg) == ("amber", "bar") else 4.5) for _k in _steps):
            _must.add(_themes.get(_name, _name))
for _mode, _m in BBR.items():
    for _fg, _bg in (("ink", "g"), ("ink", "plate"), ("quiet", "g"), ("quiet", "plate"), ("leaf", "g"), ("leaf", "plate")):
        for _k in _steps:
            if ratio(_less(_m[_fg], _k), _less(_m[_bg], _k)) < 4.5:
                fails.append((0, 4.5, _m[_fg], _m[_bg], f"the break, {_mode}, with less colour"))
                print(f"FAIL  the break, {_mode}: {_fg} on {_bg} with less colour ({_k})")
_in_js = set(re.findall(r"'([a-z0-9]+)'", re.search(r"KEEPS_COLOUR = \[(.*?)\]", (ROOT / "call.js").read_text()).group(1)))
_in_css = set(re.findall(r'data-scheme="([a-z0-9]+)"', re.search(r"([^\n]*)\{ --ease-colour: none; \}", (ROOT / "cb.css").read_text()).group(1)))
if not _steps or not (_must == _in_js == _in_css):
    print(f"FAIL  less colour: {sorted(_must)} cannot be read without their colour, but call.js keeps {sorted(_in_js)} and cb.css {sorted(_in_css)}.")
    fails.append((0, 4.5, "", "", "cb: the themes that keep their colour"))

print(f"\n{len(PAIRS)} pairs checked, {len(fails)} failing.")

# EVERY COLOUR DECLARED IN :root IS EITHER MEASURED ABOVE OR NAMED BELOW WITH A
# REASON, AND THIS REFUSES OTHERWISE. It began as a printed note because the
# list it produced was thirteen colours long and nobody had looked at any of
# them; the list is resolved now, so it can do the job a checker is for.
#
# WHAT RESOLVING THEM TURNED UP, because it is the argument for the check:
# five were a palette the pebbling cabinet outgrew -- declared in :root, painted
# nowhere, and superseded by lighter values in pebbling.js that this file does
# measure. One carried TEXT nobody had noticed (the START button's hover ground)
# and was misnamed after a colour in a different room. One was the Faery Yurt's
# ivy, which Helen's own copy asks you to look at. And one was a brand strip on
# the campfire's television at 1.54 against its own casing -- invisible
# ornament, lightened until it was ornament you can see.
#
# ORNAMENT THAT CARRIES NO TEXT AND IS NOT REQUIRED TO UNDERSTAND ANYTHING IS
# EXEMPT, WITH ITS MEASUREMENT WRITTEN DOWN rather than waved through. The bar
# this site holds decoration to is its own, not WCAG's: a canopy you cannot make
# out is not a canopy, and a quill you cannot pick out is a control you cannot
# use. Neither of those applies to the shading inside a drawing or to a band of
# stained glass, and forcing 3:1 on a jewel colour would wash out the thing it
# is for. Each line says what it is and what it measured.
# MEASURED, BUT NOT AS ITSELF. A flat colour that nothing ever appears on in
# its flat state is checked through the thing it actually becomes. Exempting it
# here is not waving it through; the composite above is the stricter test.
VIA_COMPOSITE = {
    "#0a3240": "arcade: the shoal, the upper half of the kelp bay's water. Everything "
               "there is measured against SHOAL_LIT, what the scanline makes of it, "
               "which is the lighter of the bay's two grounds and therefore the one "
               "that decides.",
    "#c6d8f0": "the run: --run-sky, 1.27 on the grass, a colour in the drawing that carries no word.",
    "#b3a672": "the run: --run-shadow, 1.32 on the grass, a colour in the drawing that carries no word.",
    "#958c5c": "the run: --run-shade, 1.84 on the grass, a colour in the drawing that carries no word.",
    "#6e6a45": "the run: --run-leaf, 2.99 on the grass, a colour in the drawing that carries no word.",
    "#8a845a": "the run: --run-leaf-2, 2.06 on the grass, a colour in the drawing that carries no word.",
    "#4d4835": "the run: --run-bark, 4.96 on the grass, a colour in the drawing that carries no word.",
    "#6b6551": "the run: --run-fence, 3.16 on the grass, a colour in the drawing that carries no word.",
    "#b7a675": "the run: --run-wall, 1.30 on the grass, a colour in the drawing that carries no word.",
    "#5c6e9e": "the run: --run-chair, 2.72 on the grass, a colour in the drawing that carries no word.",
    "#e8c65a": "the run: --run-cushion, 1.11 on the grass, a colour in the drawing that carries no word.",
    "#6a84c9": "the run: --run-cushion-2, 1.98 on the grass, a colour in the drawing that carries no word.",
    "#86a9da": "the run: --run-water, 1.31 on the grass, a colour in the drawing that carries no word.",
    "#9a9c9f": "the run: --run-steel, 1.49 on the grass, a colour in the drawing that carries no word.",
    "#2a3552": "the run: --run-screen, 6.58 on the grass, a colour in the drawing that carries no word.",
    "#2f5bd6": "the run: --run-ball, 3.17 on the grass, a colour in the drawing that carries no word.",
    "#f2a93b": "truckstop: --tks-marigold, 1.65 on the lot, a colour in the drawing that carries no word.",
    "#2f9e80": "truckstop: --tks-jade, 2.75 on the lot, a colour in the drawing that carries no word.",
    "#e2502f": "truckstop: --tks-vermilion, 3.20 on the lot, a colour in the drawing that carries no word.",
    "#4fa3dd": "truckstop: --tks-sky, 2.28 on the lot, a colour in the drawing that carries no word.",
    "#8d4c91": "truckstop: --tks-plum, 4.86 on the lot, a colour in the drawing that carries no word.",
    "#fbf5e4": "truckstop: --tks-canvas, 1.11 on the lot, a colour in the drawing that carries no word.",
    "#d9ecf7": "truckstop: --tks-day, 1.00 on the lot, a colour in the drawing that carries no word.",
    "#8f8577": "truckstop: --tks-fence, 3.00 on the lot, a colour in the drawing that carries no word.",
    "#faf8f2": "truckstop: --tks-white, 1.14 on the lot, a colour in the drawing that carries no word.",
    "#a7abae": "truckstop: --tks-steel, 1.91 on the lot, a colour in the drawing that carries no word.",
    "#c99a62": "truckstop: --tks-plank, 2.10 on the lot, a colour in the drawing that carries no word.",
    "#3a3f45": "truckstop: --tks-roof, 8.78 on the lot, a colour in the drawing that carries no word.",
    "#fff1b8": "truckstop: --tks-sun, 1.07 on the lot, a colour in the drawing that carries no word.",
    "#c9a271": "truckstop: --tks-kraft, 1.95 on the lot, a colour in the drawing that carries no word.",
    "#f1e9da": "truckstop: --tks-bowl, 1.00 on the lot, a colour in the drawing that carries no word.",
    "#f2d27a": "truckstop: --tks-noodle, 1.22 on the lot, a colour in the drawing that carries no word.",
    "#e9f3f8": "truckstop: --tks-cup, 1.07 on the lot, a colour in the drawing that carries no word.",
    "#3a2416": "truckstop: --tks-pearl, 12.02 on the lot, a colour in the drawing that carries no word.",
    "#d94c3d": "truckstop: --tks-straw, 3.44 on the lot, a colour in the drawing that carries no word.",
    "#6e9a5a": "truckstop: --tks-trees, 2.70 on the lot, a colour in the drawing that carries no word.",
    "#e9c46a": "truckstop: --tks-corn, 1.38 on the lot, a colour in the drawing that carries no word.",
    "#b8926a": "truckstop: --tks-mushroom, 2.36 on the lot, a colour in the drawing that carries no word.",
    "#f5d547": "truckstop: --tks-pineapple, 1.20 on the lot, a colour in the drawing that carries no word.",
    "#5da84a": "truckstop: --tks-herb, 2.42 on the lot, a colour in the drawing that carries no word.",
    "#3b2a24": "truckstop: --tks-bean, 11.25 on the lot, a colour in the drawing that carries no word.",
    "#ddbb6f": "truckstop: --tks-potato, 1.52 on the lot, a colour in the drawing that carries no word.",
    "#c46ea3": "truckstop: --tks-onion, 2.84 on the lot, a colour in the drawing that carries no word.",
    "#c8502c": "truckstop: --tks-pastor, 3.74 on the lot, a colour in the drawing that carries no word.",
    "#b5763c": "truckstop: --tks-carnitas, 3.09 on the lot, a colour in the drawing that carries no word.",
    "#7baa3f": "truckstop: --tks-salsa-verde, 2.27 on the lot, a colour in the drawing that carries no word.",
    "#c4542e": "truckstop: --tks-tinga, 3.73 on the lot, a colour in the drawing that carries no word.",
    "#9ccb62": "truckstop: --tks-lettuce, 1.56 on the lot, a colour in the drawing that carries no word.",
    "#f5eedd": "truckstop: --tks-cream, 1.05 on the lot, a colour in the drawing that carries no word.",
    "#e2b15b": "truckstop: --tks-batter, 1.63 on the lot, a colour in the drawing that carries no word.",
    "#cfe5a8": "truckstop: --tks-cabbage, 1.13 on the lot, a colour in the drawing that carries no word.",
    "#c1462b": "truckstop: --tks-birria-shell, 4.15 on the lot, a colour in the drawing that carries no word.",
    "#8c3a22": "truckstop: --tks-birria, 6.33 on the lot, a colour in the drawing that carries no word.",
    "#f1d470": "truckstop: --tks-cheese, 1.21 on the lot, a colour in the drawing that carries no word.",
    "#d9a35e": "truckstop: --tks-crust, 1.86 on the lot, a colour in the drawing that carries no word.",
    "#efd9a4": "truckstop: --tks-tofu, 1.15 on the lot, a colour in the drawing that carries no word.",
    "#f09b4a": "truckstop: --tks-pickle, 1.83 on the lot, a colour in the drawing that carries no word.",
    "#ebb9a6": "truckstop: --tks-pork-roll, 1.44 on the lot, a colour in the drawing that carries no word.",
    "#9e5a33": "truckstop: --tks-grilled, 4.38 on the lot, a colour in the drawing that carries no word.",
    "#e4c08a": "truckstop: --tks-chicken, 1.42 on the lot, a colour in the drawing that carries no word.",
    "#f6c431": "truckstop: --tks-yolk, 1.35 on the lot, a colour in the drawing that carries no word.",
    "#c9412e": "truckstop: --tks-tomato-sauce, 4.06 on the lot, a colour in the drawing that carries no word.",
    "#d9a65a": "truckstop: --tks-miso, 1.82 on the lot, a colour in the drawing that carries no word.",
    "#f4d03f": "truckstop: --tks-corn-kernel, 1.25 on the lot, a colour in the drawing that carries no word.",
    "#e8d9a8": "truckstop: --tks-clear, 1.16 on the lot, a colour in the drawing that carries no word.",
    "#6faf55": "truckstop: --tks-bokchoy, 2.19 on the lot, a colour in the drawing that carries no word.",
    "#e5d19b": "truckstop: --tks-bamboo, 1.25 on the lot, a colour in the drawing that carries no word.",
    "#2d3a2c": "truckstop: --tks-nori, 9.90 on the lot, a colour in the drawing that carries no word.",
    "#d8b98a": "truckstop: --tks-goma, 1.55 on the lot, a colour in the drawing that carries no word.",
    "#c93c20": "truckstop: --tks-chilli-oil, 4.18 on the lot, a colour in the drawing that carries no word.",
    "#8a5a2b": "truckstop: --tks-shoyu, 4.85 on the lot, a colour in the drawing that carries no word.",
    "#f0e3c8": "truckstop: --tks-tonkotsu, 1.05 on the lot, a colour in the drawing that carries no word.",
    "#b97a55": "truckstop: --tks-chashu, 2.90 on the lot, a colour in the drawing that carries no word.",
    "#b5612b": "truckstop: --tks-red-miso, 3.69 on the lot, a colour in the drawing that carries no word.",
    "#f7e27e": "truckstop: --tks-butter, 1.08 on the lot, a colour in the drawing that carries no word.",
    "#e58a2e": "truckstop: --tks-pumpkin, 2.17 on the lot, a colour in the drawing that carries no word.",
    "#d9712e": "truckstop: --tks-sweet-potato, 2.73 on the lot, a colour in the drawing that carries no word.",
    "#f2db6b": "truckstop: --tks-banana, 1.15 on the lot, a colour in the drawing that carries no word.",
    "#8c4e2a": "truckstop: --tks-jerky, 5.36 on the lot, a colour in the drawing that carries no word.",
    "#6b3022": "truckstop: --tks-liver, 8.38 on the lot, a colour in the drawing that carries no word.",
    "#ee8a6a": "truckstop: --tks-salmon, 2.05 on the lot, a colour in the drawing that carries no word.",
    "#cfe8f5": "truckstop: --tks-water, 1.05 on the lot, a colour in the drawing that carries no word.",
    "#a8561e": "truckstop: --tks-tea, 4.32 on the lot, a colour in the drawing that carries no word.",
    "#f7eda0": "truckstop: --tks-lemonade, 1.01 on the lot, a colour in the drawing that carries no word.",
    "#9e1f3d": "truckstop: --tks-jamaica, 6.39 on the lot, a colour in the drawing that carries no word.",
    "#ef6a73": "truckstop: --tks-sandia, 2.49 on the lot, a colour in the drawing that carries no word.",
    "#c99e74": "truckstop: --tks-milk-tea, 2.01 on the lot, a colour in the drawing that carries no word.",
    "#e7dca8": "truckstop: --tks-jasmine, 1.14 on the lot, a colour in the drawing that carries no word.",
    "#f4a93a": "truckstop: --tks-mango, 1.64 on the lot, a colour in the drawing that carries no word.",
    "#f3f0e6": "truckstop: --tks-coconut, 1.06 on the lot, a colour in the drawing that carries no word.",
    "#cbe38a": "truckstop: --tks-lime, 1.17 on the lot, a colour in the drawing that carries no word.",
    "#24502e": "the green: --grn-wood, 4.35 on the lawn, a colour in the drawing that carries no word.",
    "#3a6b46": "the green: --grn-wood-2, 2.92 on the lawn, a colour in the drawing that carries no word.",
    "#2e5866": "the green: --grn-pond, 3.63 on the lawn, a colour in the drawing that carries no word.",
    "#a9c3c8": "the green: --grn-pond-sky, 1.15 on the lawn, a colour in the drawing that carries no word.",
    "#5a4632": "the green: --grn-board, 4.17 on the lawn, a colour in the drawing that carries no word.",
    "#6b5238": "the green: --grn-timber, 3.40 on the lawn, a colour in the drawing that carries no word.",
    "#3f8a3a": "the green: --grn-leaf, 2.00 on the lawn, a colour in the drawing that carries no word.",
    "#8ca88a": "the green: --grn-sage, 1.22 on the lawn, a colour in the drawing that carries no word.",
    "#2e7a3c": "the green: --grn-fern, 2.48 on the lawn, a colour in the drawing that carries no word.",
    "#6e8a3a": "the green: --grn-reed, 1.83 on the lawn, a colour in the drawing that carries no word.",
    "#b89a62": "the green: --grn-cane, 1.25 on the lawn, a colour in the drawing that carries no word.",
    "#7a62b8": "the green: --grn-lavender, 2.30 on the lawn, a colour in the drawing that carries no word.",
    "#b0508e": "the green: --grn-cone, 2.24 on the lawn, a colour in the drawing that carries no word.",
    "#e8b92e": "the green: --grn-gold, 1.16 on the lawn, a colour in the drawing that carries no word.",
    "#8c7ad8": "the green: --grn-aster, 1.67 on the lawn, a colour in the drawing that carries no word.",
    "#d2402e": "the green: --grn-tomato, 2.18 on the lawn, a colour in the drawing that carries no word.",
    "#e0634f": "the pile: --pil-red, 2.58 on the sand, a colour in the drawing that carries no word.",
    "#f2c94c": "the pile: --pil-yellow, 1.18 on the sand, a colour in the drawing that carries no word.",
    "#4f84cc": "the pile: --pil-blue, 2.84 on the sand, a colour in the drawing that carries no word.",
    "#64ae6c": "the pile: --pil-green, 2.00 on the sand, a colour in the drawing that carries no word.",
    "#f08c42": "the pile: --pil-orange, 1.83 on the sand, a colour in the drawing that carries no word.",
    "#9370c4": "the pile: --pil-purple, 2.92 on the sand, a colour in the drawing that carries no word.",
    "#ee93b5": "the pile: --pil-pink, 1.65 on the sand, a colour in the drawing that carries no word.",
    "#cfe3f2": "the pile: --pil-sky, 1.02 on the sand, a colour in the drawing that carries no word.",
    "#e2c98f": "the pile: --pil-sand-2, 1.20 on the sand, a colour in the drawing that carries no word.",
    "#fffdf4": "the pile: --pil-ring, 1.32 on the sand, a colour in the drawing that carries no word.",
    "#e8f1f4": "the pile: --pil-wrap, 1.17 on the sand, a colour in the drawing that carries no word.",
    "#b8bcc0": "the pile: --pil-tape, 1.42 on the sand, a colour in the drawing that carries no word.",
    "#e5c99a": "the pile: --pil-ply, 1.19 on the sand, a colour in the drawing that carries no word.",
    "#c9a26b": "the pile: --pil-pallet, 1.77 on the sand, a colour in the drawing that carries no word.",
    "#a47a4c": "the pile: --pil-wood, 2.86 on the sand, a colour in the drawing that carries no word.",
    "#5a3a2a": "the pile: --pil-piano, 7.55 on the sand, a colour in the drawing that carries no word.",
    "#f6f1e4": "the pile: --pil-keys, 1.19 on the sand, a colour in the drawing that carries no word.",
    "#a9adb2": "the pile: --pil-tin, 1.68 on the sand, a colour in the drawing that carries no word.",
    "#c3c7cb": "the pile: --pil-steel, 1.27 on the sand, a colour in the drawing that carries no word.",
    "#c8a877": "the pile: --pil-rope, 1.68 on the sand, a colour in the drawing that carries no word.",
    "#6b4e36": "the pile: --pil-bark, 5.65 on the sand, a colour in the drawing that carries no word.",
    "#e2c9a0": "the pile: --pil-cut, 1.19 on the sand, a colour in the drawing that carries no word.",
    "#5e9a54": "the pile: --pil-leaf, 2.51 on the sand, a colour in the drawing that carries no word.",
    "#2a241f": "a quiet pint: --aqp-edge, the edge of a table's top and of your table, 1.13 on the floor. Drawing only, outlined in the line.",
    "#463d35": "a quiet pint: --aqp-wall, the panelled far wall, 1.28 on the floor beside it. A ground in the drawing that carries no word.",
    "#3c342d": "a quiet pint: --aqp-wall2, the panelled side walls, 1.15 on the far wall. Drawing only.",
    "#26211d": "a quiet pint: --aqp-ceil, the ceiling and the drawing's frame, 1.18 on the floor. Drawing only.",
    "#221e1a": "a quiet pint: --aqp-seam, the joints in the panelling and between the boards, 1.22 on the floor. Lines in a drawing, no word.",
    "#141110": "a quiet pint: --aqp-line, every outline in the drawings, 2.15 on a table's top and 1.39 on the floor. It separates things that are close in value on purpose: the browns are muted because nothing is lit warm.",
    "#6a5c4e": "a quiet pint: --aqp-col, a column, a frame, a chair and a stool, 2.10 on the floor and 2.32 on the wood. No word and no control.",
    "#4d4136": "a quiet pint: --aqp-col2, the shadow side of a column and every cut in a carving, 1.37 on the floor. Drawing only.",
    "#8c7b67": "a quiet pint: --aqp-carve, a carved band on a column and its base and top, 3.32 on the floor. Drawing only.",
    "#1c1815": "a quiet pint: --aqp-beam, the face of a beam and the back bar, 1.30 on the floor. Drawing only.",
    "#2a2420": "a quiet pint: --aqp-beam2, the underside of a beam, 1.04 on the ceiling it runs along; its face in --aqp-beam and the line carry it.",
    "#75695a": "a quiet pint: --aqp-fan, a ceiling fan's blades, 2.98 on the ceiling. They never turn. Drawing only.",
    "#151413": "a quiet pint: --aqp-iron, the shut stove, its flue and a fan's hub, 1.36 on the floor. Drawing only.",
    "#24221f": "a quiet pint: --aqp-iron2, the stove's top and its shut door, 1.15 on the ceiling; outlined in the line.",
    "#2a1f1a": "a quiet pint: --aqp-piano, the piano's face, 1.51 on the far wall behind it; outlined in the line.",
    "#3a2b23": "a quiet pint: --aqp-piano2, the piano's side and its bench, 1.28 on the far wall; outlined in the line.",
    "#332821": "a quiet pint: --aqp-door, the door in the far wall, 1.35 on the wall, framed in --aqp-col.",
    "#3d3129": "a quiet pint: --aqp-barfront, the front of the bar, 1.08 on the floor; outlined in the line.",
    "#2c221c": "a quiet pint: --aqp-bartop, the top of the bar, 1.15 on the floor; outlined in the line.",
    "#4f7a71": "a quiet pint: --aqp-sheen, the window's light lying in a mirror's glass, and a bottle, 2.20 on the far wall. Drawing only.",
    "#cfdcd4": "a quiet pint: --aqp-light, a patch of the street's light where a mirror lands it, laid at a third to a half opacity on the floor, a table's top and your table. It is light, not a thing, and carries no word.",
    "#dadbd5": "a quiet pint: --aqp-street, what is in a window, a window's mark on the plan and the street door's lit panes, 7.62 on the far wall. Drawing only.",
    "#8f918b": "a quiet pint: --aqp-kerb, the pavement at the foot of a window, 3.33 on the far wall. Drawing only.",
    "#3e5a53": "a quiet pint: --aqp-leather, the old sea-green leather of an armchair, a sofa and a stool's seat, 1.80 on the floor; outlined in the line.",
    "#314a44": "a quiet pint: --aqp-leather2, the back of an armchair and a sofa, 1.41 on the floor; outlined in the line.",
    "#a9b7b1": "a quiet pint: --aqp-rim, a glass's outline, the bar's foot rail and the ramp's handrails on the plan, 5.97 on a card. It carries every glass on the board, which is why it is held this far apart.",
    "#2f5c55": "a quiet pint: --aqp-mat, a beer mat under a glass and on your table, and the job marker's edge, 1.65 on a card. Detail under a glass the rim already carries.",
    "#3a3732": "a quiet pint: --aqp-out, the areaway outside the door on the plan, 1.14 on the plan's floor. Drawing only.",
    "#463c33": "a quiet pint: --aqp-ramp, the ramp's runs on the plan, 1.26 on the floor, between the handrails that carry them.",
    "#3d342c": "a quiet pint: --aqp-grain, the grain of your table, 1.39 on its top. Drawing only.",
    "#c08a45": "a quiet pint: --aqp-ale, the house ale in a pint glass, 4.12 on a card. The one warm colour in the room, and it is a drink, not a light.",
    "#2a1a12": "a quiet pint: --aqp-stout, the house dark, and the tea in a cup, 1.35 on a card, under its head and inside the rim.",
    "#efe6d2": "a quiet pint: --aqp-froth, the head on a pint and the piano's keys, 10.01 on a card. Drawing only.",
    "#d8b65a": "a quiet pint: --aqp-cider, a cider and the lemon on the lemonade, 6.37 on a card. Drawing only.",
    "#ece4ae": "a quiet pint: --aqp-lemon, the lemonade, 9.63 on a card. Drawing only.",
    "#f6f1d4": "a quiet pint: --aqp-cube, the lemonade's ice, frozen lemonade, on the lemonade. Drawing only.",
    "#5e8f86": "a quiet pint: --aqp-glaze, the sea-green glaze of the teapot, the cup and the chips' bowl, 3.40 on a card; outlined in the line.",
    "#b9d1cb": "a quiet pint: --aqp-water, the water in a jug and a glass, 7.72 on a card. Drawing only.",
    "#e4ded0": "a quiet pint: --aqp-plate, a plate, 9.27 on a card. Drawing only.",
    "#c79c66": "a quiet pint: --aqp-bread, a roll, 4.96 on a card. Drawing only.",
    "#e8d3a8": "a quiet pint: --aqp-crumb, the flour on a roll, on the roll. Drawing only.",
    "#6e5648": "a quiet pint: --aqp-mush, a grilled mushroom in a roll, between the bread. Drawing only.",
    "#7b4433": "a quiet pint: --aqp-steak, a steak in a roll, between the bread. Drawing only.",
    "#e3d7a8": "a quiet pint: --aqp-onion, the onions in a roll, on the filling. Drawing only.",
    "#e2c27a": "a quiet pint: --aqp-chip, a chip, 7.24 on a card, outlined in the line.",
}

ORNAMENT = {
    "#cdbf9c": "community showground: --csg-line, the edge of every card, stand, board, table and leaflet and the dashes over who has seen a stand, 1.59 on --csg-canvas. It carries no word; nothing on the field is told apart by this line alone.",
    "#7fb05c": "community showground: --csg-turf, the grass in the drawing. It carries no word.",
    "#93bf6c": "community showground: --csg-mown, the paler stripes the mower left in the drawing. It carries no word.",
    "#c6e3ee": "community showground: --csg-sky, the sky in the drawing. It carries no word.",
    "#4e7f45": "community showground: --csg-hedge, the far hedge in the drawing. It carries no word.",
    "#b59a63": "community showground: --csg-rope, the guy ropes and the bunting's string in the drawing and the front edge of a table, 2.36 on --csg-canvas. It carries no word.",
    "#c8a274": "horizons cafe: --hzc-wood, the timber frame round every photograph and display board, the front edge of a table and the floor in the drawing, 2.17 on --hzc-snow and 2.33 on --hzc-paper. It carries no word.",
    "#b4583a": "horizons cafe: --hzc-terra, the terracotta pots and one armchair in the drawing, 4.39 on --hzc-snow. It carries no word.",
    "#3f8a5b": "horizons cafe: --hzc-leaf, every leaf in the drawing, 3.86 on --hzc-snow. It carries no word.",
    "#bcd8ea": "horizons cafe: --hzc-sky, the sky in the drawn windows, 1.46 on --hzc-paper. It carries no word; the rock under it is what draws the peaks.",
    "#7f8fa0": "horizons cafe: --hzc-rock, the rock of the drawn peaks and the steam off a cup, 3.26 on --hzc-paper. It carries no word.",
    "#b9c6bf": "horizons cafe: --hzc-line, the edge of every card, leaflet and table, 1.62 on --hzc-snow and 1.74 on --hzc-paper. It carries no word; nothing in the room is told apart by this line alone.",
    "#3b6b7a": "horizons cafe: --hzc-chair, two armchairs in the drawing, 5.41 on --hzc-snow. It carries no word.",
    "#e3a857": "horizons cafe: --hzc-cushion, the cushion on every armchair in the drawing, 1.93 on --hzc-snow; it sits on the chair, not the ground. It carries no word.",
    "#7fa6c9": "midwinter in the yurt: --mdw-frost, the edge of every card, picture and button, 6.77 on --mdw-night and 5.65 on --mdw-drift. It carries no word.",
    "#7a3a45": "space time: --spt-line, the edge of every card, picture and button, 2.29 on --spt-deep and 2.11 on --spt-panel. It carries no word; a hovered button's edge is the near blue.",
    "#aebbd3": "cloud atlas: --cla-under, the shade along the foot of every cloud, in the drawing and under every card, 1.79 on --cla-cloud and 7.79 on --cla-sky. It carries no word.",
    "#2b3a5e": "cloud atlas: --cla-rock, the mountain and the ground in the drawing, 1.34 on --cla-sky and 1.58 on --cla-sky-2. It carries no word; the snow and the lit window are what pick the peak out.",
    "#6f82ac": "cloud atlas: --cla-rule, the edge of the drawing and of a play button and the dashed box round the notes before the films, 3.92 on --cla-sky and 3.55 on --cla-cloud. It carries no word.",
    "#9fb4c2": "the left hand of darkness: --lhd-shade, the shade down the right edge of a card in the light half, the edge of the drawing, its far hills and the cracks in its ice, 1.85 on --lhd-ice and 2.15 on --lhd-drift. It carries no word.",
    "#4a5068": "the left hand of darkness: --lhd-line, the edge of a card in the dark half and of the far hills at night, 2.32 on --lhd-night and 2.05 on --lhd-night-2. It carries no word.",
    "#cfdde6": "the left hand of darkness: --lhd-sky, the daylit half of the sky in the drawing, 1.2 on --lhd-ice. It carries no word; the dark disc and the cabin's ink are what stand on it.",
    "#ff9a78": "space time: --spt-far, the far galaxies in the drawing and the rule over the farthest picture, 9.24 on --spt-deep. It carries no word.",
    "#5e6f9e": "the star window: --stw-line, the lines that join the constellations and the edge of every panel and button, 3.97 on --stw-sky and 3.51 on --stw-panel. It carries no word; a picked constellation is drawn in the gold.",
    "#8a5fa8": "the kaleidoscope: --kld-tube, the rim of the glass and the edge of every button and picture, 3.67 on --kld-velvet and 3.27 on --kld-panel. It carries no word.",
    "#3f5b34": "the secret garden: --sgd-ivy, the ivy over the wall and the rule beside a quotation, 1.43 on --sgd-brick and 4.95 on --sgd-door. It carries no word.",
    "#8fb069": "the secret garden: --sgd-leaf, young leaves and the green points coming up, 4.46 on --sgd-brick and 5.79 on --sgd-brick-2. It carries no word.",
    "#ee9aae": "the secret garden: --sgd-rose, the roses in the garden behind the door, 6.65 on --sgd-brick-2 and 1.38 on --sgd-door. It carries no word.",
    "#f4d35e": "the secret garden: --sgd-bloom, the daffodils and the gold leaves of autumn, 9.66 on --sgd-brick-2 and 7.45 on --sgd-brick. It carries no word.",
    "#a98be0": "the secret garden: --sgd-crocus, the crocuses, 5.03 on --sgd-brick-2 and 3.88 on --sgd-brick. It carries no word.",
    "#c6ddea": "the secret garden: --sgd-sky, the sky over the garden through the open door, 7.76 on --sgd-brick and 10.07 on --sgd-brick-2. It carries no word.",
    "#9a9388": "the secret garden: --sgd-stem, the stone of the arch, the sleeping rose stems, the spade and the robin's back, 3.59 on --sgd-brick and 4.65 on --sgd-brick-2. It carries no word.",
    "#dc6a3c": "the secret garden: --sgd-robin, the robin's breast and the hips on the stems in autumn, 3.21 on --sgd-brick and 4.16 on --sgd-brick-2. It carries no word.",
    "#2c1b15": "the secret garden: --sgd-earth, the bed at the foot of the wall, the door's iron hinges and the edge of every plank, 1.51 on --sgd-brick and 10.7 on --sgd-door. It carries no word.",
    "#f1f0ea": "the secret garden: --sgd-snow, snow on the garden in winter, the snowdrops and the white roses, 12.4 on --sgd-brick-2 and 9.56 on --sgd-brick. It carries no word.",
    "#6e8f4e": "the secret garden: --sgd-lawn, the grass of the garden behind the door, 2.96 on --sgd-brick and 3.84 on --sgd-brick-2. It carries no word.",
    "#0f0d22": "a midsummer night's dream: --mnd-deep, the top of the sky and the oaks against it, 1.12 on --mnd-night and 1.36 on --mnd-bower. It carries no word.",
    "#b585e0": "a midsummer night's dream: --mnd-thyme, the wild thyme on the bank and the edge of every panel, 5.99 on --mnd-night and 4.94 on --mnd-bower. It carries no word.",
    "#f2dc6b": "a midsummer night's dream: --mnd-oxlip, the oxlips, 12.33 on --mnd-night and 10.17 on --mnd-bower. It carries no word.",
    "#8577ea": "a midsummer night's dream: --mnd-violet, the nodding violets and the little flower's upper petals, 4.72 on --mnd-night and 3.89 on --mnd-bower. It carries no word.",
    "#f7ddc8": "a midsummer night's dream: --mnd-woodbine, the honeysuckle and the bed of petals, 13.07 on --mnd-night and 10.77 on --mnd-bower. It carries no word.",
    "#f8f4ec": "a midsummer night's dream: --mnd-musk, the musk-roses, 15.51 on --mnd-night and 12.78 on --mnd-bower. It carries no word.",
    "#f29db9": "a midsummer night's dream: --mnd-eglantine, the sweet briar, 8.34 on --mnd-night and 6.88 on --mnd-bower. It carries no word.",
    "#3f6e52": "a midsummer night's dream: --mnd-leaf, the bank and the honeysuckle's stems and leaves, 2.89 on --mnd-night and 2.38 on --mnd-bower. It carries no word.",
    "#b46a7c": "a midsummer night's dream: --mnd-afterglow, the light low in the sky that the sun left behind, 4.29 on --mnd-night and 3.53 on --mnd-bower. It carries no word.",
    "#c39a3e": "avalon: --avl-gold, the sun behind the isle, its road on the water and the lantern in the boat, 2.09 on --avl-mist and 2.47 on --avl-isle. It carries no word.",
    "#afc2c8": "avalon: --avl-water, the lake, the far shores and the top of the sky, 1.47 on --avl-mist and 1.74 on --avl-isle. It carries no word.",
    "#577480": "avalon: --avl-deep, the isle against the sun, its tower, and the waterline under every card, 3.96 on --avl-mist and 4.7 on --avl-isle. It carries no word.",
    "#56733f": "avalon: --avl-leaf, the reeds and the apple trees' leaves, 4.26 on --avl-mist and 5.05 on --avl-isle. It carries no word.",
    "#f2c4cf": "avalon: --avl-blossom, the apple blossom, 1.23 on --avl-mist and 1.46 on --avl-isle. It carries no word.",
    "#1e252b": "avalon: --avl-barge, the boat and the heads of the reed-mace, 12.33 on --avl-mist and 14.61 on --avl-isle. It carries no word.",
    "#e89ab0": "the faery yurt: the rose wash in the fog behind the looking-glass, 1.82 on the meadow it lies "
               "over. It carries no word: nothing in that fog is one.",
    "#f2b98a": "the faery yurt: the peach wash in the fog behind the looking-glass, 1.46 on the meadow. It "
               "carries no word.",
    "#eedc7a": "the faery yurt: the lemon wash in the fog behind the looking-glass, 1.17 on the meadow. It "
               "carries no word.",
    "#8fd0a6": "the faery yurt: the mint wash in the fog behind the looking-glass, 1.50 on the meadow. It "
               "carries no word.",
    "#8dbbe3": "the faery yurt: the sky wash in the fog behind the looking-glass, 1.71 on the meadow. It "
               "carries no word.",
    "#b49bd9": "the faery yurt: the lilac wash in the fog behind the looking-glass, 2.05 on the meadow. It "
               "carries no word.",
    "#d3a27a": "the golem trust: the clay where a thumb pressed harder in every window pane, and the rule under "
               "every heading and beside every quotation, 1.73 on the lit clay. It carries no word.",
    "#1e1a22": "the golem trust: the hall's wall where no window is, 12.99 against the lit clay round the drawing. "
               "It carries no word.",
    "#433a4a": "the golem trust: the window frames, the drawers and the long table, 1.58 on the dark wall, which "
               "the windows' light carries round them. They carry no word.",
    "#a55a3c": "the golem trust: a slate's frame of fired clay, 3.86 on the lit clay and 2.41 on the slate inside "
               "it. It carries no word.",
    "#7c3f2a": "the golem trust: a golem in outline against the light, 6.12 on the lit clay of the windows, 2.12 "
               "where an arm crosses the dark wall. It carries no word.",
    "#f7f0d8": "excursions: the backlit map's lit face and the edge of every brochure turned to it, 14.19 on the "
               "lobby. It carries no word: the map is drawn with none.",
    "#5da9d6": "excursions: the lakes on the backlit map, 2.27 on its face. They carry no word.",
    "#5e9f63": "excursions: the woods on the backlit map, 2.78 on its face. They carry no word.",
    "#8a9099": "excursions: the wire of the rack and the map's frame, 5.03 on the lobby. They carry no word.",
    "#2a2f37": "excursions: the terrazzo under the rack and every brochure's shadow, 1.20 on the lobby. It "
               "carries no word.",
    "#c9d3cb": "retail therapy: Norah Hobbs's rules between departments and round every card, 1.25 on her "
               "floor. They carry no word.",
    "#e8ddb2": "retail therapy: the shop windows in Norah Hobbs's storefront, 3.87 on the brick. They carry no word.",
    "#7a5232": "retail therapy: the little free library's wooden house, 5.93 on the shelf inside it. It carries "
               "no word.",
    "#3b4252": "retail therapy: the shutters that come down over the windows with the lights off, 1.91 on the "
               "brick. They carry no word.",
    "#2a303d": "retail therapy: the slats in the shutters, 1.31 on them. They carry no word.",
    "#2c3344": "retail therapy, lights off: the rules between departments, 1.45 on the dark floor. They carry "
               "no word.",
    "#232a3b": "retail therapy, lights off: the shop windows behind the shutters, 1.06 on the dark brick. They "
               "carry no word.",
    "#0b0e16": "retail therapy, lights off: the night over the shop front, 1.43 against the dark brick. It "
               "carries no word.",
    "#dce6ce": "garden on Cel Street: --gd-sky, the softer sky over the garden walked into, 1.26 against a limewashed board. Drawn only in that scene; it carries no word.",
    "#d1d7bc": "garden on Cel Street: --gd-gravel, the path, 1.45 under a limewashed board, so the board is still the palest thing there. It carries no word.",
    "#bcc4a4": "garden on Cel Street: --gd-gravel-2, the leaf shadow and the pebbles on the path, 1.22 on the gravel. It carries no word.",
    "#7fa458": "garden on Cel Street: --gd-lawn, the lawn and its mown stripes, 1.23 against --gd-lawn-2. It carries no word.",
    "#6e9449": "garden on Cel Street: --gd-lawn-2, the lawn's darker stripe and the grass, 2.36 against the gravel. It carries no word.",
    "#3e6c64": "garden on Cel Street: --gd-water, the pond and the fountain's still water, 4.01 against the gravel. It carries no word.",
    "#6a958c": "garden on Cel Street: --gd-water-2, the sky lying on the still water, 1.78 on --gd-water. It carries no word.",
    "#b7b4a0": "garden on Cel Street: --gd-stone, the fountain, the pond's rim and the gazebos' floors, 1.41 on the gravel. It carries no word.",
    "#8f8c79": "garden on Cel Street: --gd-stone-2, the shaded side of the stone and the benches' iron, 1.62 on --gd-stone. It carries no word.",
    "#d88aa0": "garden on Cel Street: --gd-petal, a rose and a flower in the borders, 1.34 on the lawn. It carries no word.",
    "#e2b53c": "garden on Cel Street: --gd-sun, a yellow flower in the borders, 1.82 on the lawn. It carries no word.",
    "#a8792c": "looking-glass house: --lgh-gilt, the frame of the glass, the cork board's frame, the rules under the headings and the mantelpiece, 3.17 on the silver. It carries no word.",
    "#d9b25a": "looking-glass house: --lgh-gilt-2, the gilt's highlights and the Queen's crown, 1.64 on the silver. It carries no word.",
    "#c6cfca": "looking-glass house: --lgh-silver, the edge of the glass inside its frame, 1.31 on the silver. It carries no word.",
    "#f4f7f5": "looking-glass house: --lgh-mist, the sheen across the glass and the mist behind the board, 1.13 on the silver. It carries no word.",
    "#b98c5e": "looking-glass house: --lgh-cork, the pin board, 2.47 on the silver; nothing stands on the cork but the cards, 2.86 on it. It carries no word.",
    "#9c7349": "looking-glass house: --lgh-cork-2, the cork's speckle, 1.41 on the cork. It carries no word.",
    "#fffef8": "looking-glass house: --lgh-pawn, the white pawn and the white pins, carried by their outline in --lgh-ink, 16.36. It carries no word.",
    "#e8eed9": "looking-glass house: --lgh-meadow, the pale fields of the chessboard country, 1.03 on the silver. It carries no word.",
    "#a9c29a": "looking-glass house: --lgh-field, the green fields of the chessboard country, 1.62 on the meadow. It carries no word.",
    "#5e7f55": "looking-glass house: --lgh-hedge, the hedges between the fields, 3.80 on the meadow. It carries no word.",
    "#4f7fa3": "looking-glass house: --lgh-brook, the brooks across the board, 3.61 on the meadow. It carries no word.",
    "#1f4a44": "the road to rivendell: --rvd-pine, the wooded cliffs of the valley and a wash under the map's woods, 1.58 on the dusk and 1.29 on the slate. It carries no word.",
    "#8fc3cc": "the road to rivendell: --rvd-water, the river in the valley and the sea, lakes and rivers of the map, 6.61 on the slate and 1.46 on the vellum, where every water is drawn round in the sepia ink. It carries no word.",
    "#6f8a8f": "the road to rivendell: --rvd-rock, the far peaks, the walls of the house in the valley and the edge of every panel, 3.48 on the slate and 4.26 on the dusk. It carries no word.",
    "#c6d0cb": "the road to rivendell: --rvd-stone, the carved stone of the house, the bridge and the birch in the valley drawing, 9.92 on the dusk and 8.1 on the slate. It carries no word.",
    "#d9a441": "the road to rivendell: --rvd-leaf, the valley's trees in autumn gold, the round door in the hill and the Golden Wood on the map, 6.97 on the dusk, 4.4 on the pine and 1.7 on the vellum, where each tree is drawn round in the sepia ink. It carries no word.",
    "#b5622f": "the road to rivendell: --rvd-ember, the russet leaves among the gold, 3.55 on the dusk and 2.24 on the pine, and the faint stains of age on the vellum. It carries no word.",
    "#091a20": "the road to rivendell: --rvd-deep, the top of the sky, the firs and the near rock in the valley drawings, 1.13 on the dusk and 1.39 on the slate: shapes told apart from the lit things, never from each other. It carries no word.",
    "#8a5cff": "play pod: --ppd-uv, the UV tube and its glow, the trays' rims and the panels' edges, 4.67 on the night. The lamp's light; it carries no word.",
    "#ff5cc8": "play pod: --ppd-pink, the foam paint glowing in the drawing and an idea's edge, 7.04 on the night. It carries no word, though it would clear the bar.",
    "#5cffa3": "play pod: --ppd-green, foam paint and a glow stick in the drawing and an idea's edge, 15.05 on the night. It carries no word.",
    "#8ce8ff": "play pod: --ppd-blue, the tonic water glowing in the drawing and an idea's edge, 13.95 on the night. It carries no word.",
    "#ffae5c": "play pod: --ppd-orange, a glow stick in the drawing and an idea's edge, 10.59 on the night. It carries no word.",
    "#3a2766": "play pod: --ppd-line, the outlines and the stand under the lamp, 1.54 on the night. Dark on dark on purpose, aria-hidden, and it carries no word.",
    "#eee7da": "play pod: --ppd-day, the room's wall in the drawing with the lamp off, aria-hidden. It carries no word.",
    "#d8cdba": "play pod: --ppd-day-floor, the floor in the drawing with the lamp off, 1.29 on the wall. It carries no word.",
    "#2a2a2e": "play pod: --ppd-day-tray, the black tuff tray with the lamp off, 11.63 on the wall. It carries no word.",
    "#6a6a72": "play pod: --ppd-day-stand, the stand and outlines with the lamp off, 4.36 on the wall. It carries no word.",
    "#e3a6c6": "play pod: --ppd-day-pink, the foam paint with the lamp off, 7.17 on the tray. It carries no word.",
    "#a6d6b2": "play pod: --ppd-day-green, the foam paint and a glow stick with the lamp off, 8.77 on the tray. It carries no word.",
    "#e9de98": "play pod: --ppd-day-yellow, the finger marks with the lamp off, 10.46 on the tray. It carries no word.",
    "#bfd9e3": "play pod: --ppd-day-blue, the tonic water with the lamp off, 1.20 on the wall and 9.70 on the tray. It carries no word.",
    "#c9c2d6": "play pod: --ppd-day-tube, the UV tube and the galaxy jar's stars with the lamp off, 1.40 on the wall. It carries no word.",
    "#ff8a2e": "glow wild hollow: --gwh-flame, the bonfire's flames under Fire, 8.25 on the night. Drawing only, on a canvas; it carries no word.",
    "#ffd27a": "glow wild hollow: --gwh-flame-2, the bonfire's hottest flame and its sparks, 13.63 on the night. Drawing only; it carries no word.",
    "#c2401e": "glow wild hollow: --gwh-ember, the bonfire's outer flame and embers, 3.74 on the night. Drawing only; it carries no word.",
    "#3b2a20": "glow wild hollow: --gwh-fire-log, the bonfire's logs, 1.42 on the night. Dark on dark on purpose, aria-hidden, and it carries no word.",
    "#7cf2a8": "glow wild hollow: --gwh-fox, the foxfire on the log, the mushroom's gills and spots, and the crystal jelly's light, 13.98 on the night. A living light; it carries no word.",
    "#14241e": "glow wild hollow: --gwh-hill, the dark slopes, the mushroom's cap and the ground, 1.20 on the night. Dark on dark on purpose, aria-hidden, and it carries no word.",
    "#123049": "glow wild hollow: --gwh-wave, the sea's water and the grass stems, 1.43 on the night. The sea is dark until something moves it; it carries no word.",
    "#eff1e3": "the herb basket: --herb-cloth, the linen every herb is drawn on and that lines the basket, with the line round it at 12.16. It carries no word.",
    "#22301e": "the herb basket: --herb-line, the outline of every herb, the basket and the cauldron, 12.16 on the linen. It carries no word.",
    "#c69552": "the herb basket: --herb-wicker, the basket, outlined in the line at 5.18. It carries no word; the basket is described in its label.",
    "#8a5e2e": "the herb basket: --herb-wicker-2, the basket's weave and rim, 2.10 on the wicker. It carries no word.",
    "#2b2a30": "the herbery: --herb-iron, the cauldron, outlined in the line. It carries no word; the cauldron is aria-hidden and what you stirred is said in words beside it.",
    "#5a5662": "the herbery: --herb-iron-2, the cauldron's rim and shine, 1.99 on the iron. It carries no word.",
    "#4a6a4e": "the herb basket: --herb-rosemary, Rosemary drawn, 5.30 on the linen and outlined in the line. It carries no word; its name is beside it.",
    "#8ea2dc": "the herb basket: --herb-rosemary-2, Rosemary's flowers, berries or veins, 2.41 against its leaves. It carries no word.",
    "#657a44": "the herb basket: --herb-thyme, Thyme drawn, 4.15 on the linen and outlined in the line. It carries no word; its name is beside it.",
    "#d69bc6": "the herb basket: --herb-thyme-2, Thyme's flowers, berries or veins, 2.12 against its leaves. It carries no word.",
    "#3a9a58": "the herb basket: --herb-mint, Mint drawn, 3.09 on the linen and outlined in the line. It carries no word; its name is beside it.",
    "#c8ebcb": "the herb basket: --herb-mint-2, Mint's flowers, berries or veins, 2.73 against its leaves. It carries no word.",
    "#2e8a3c": "the herb basket: --herb-basil, Basil drawn, 3.81 on the linen and outlined in the line. It carries no word; its name is beside it.",
    "#b9e2b5": "the herb basket: --herb-basil-2, Basil's flowers, berries or veins, 3.03 against its leaves. It carries no word.",
    "#2c573a": "the herb basket: --herb-bay, Bay drawn, 7.25 on the linen and outlined in the line. It carries no word; its name is beside it.",
    "#a9c9ae": "the herb basket: --herb-bay-2, Bay's flowers, berries or veins, 4.60 against its leaves. It carries no word.",
    "#6d8a58": "the herb basket: --herb-lavender, Lavender drawn, 3.38 on the linen and outlined in the line. It carries no word; its name is beside it.",
    "#8a63c6": "the herb basket: --herb-lavender-2, Lavender's flowers, berries or veins, 1.16 against its leaves. It carries no word.",
    "#c7385a": "the herb basket: --herb-rose, Rose drawn, 4.43 on the linen and outlined in the line. It carries no word; its name is beside it.",
    "#4c7d44": "the herb basket: --herb-rose-2, Rose's flowers, berries or veins, 1.04 against its leaves. It carries no word.",
    "#557540": "the herb basket: --herb-elder, Elder drawn, 4.58 on the linen and outlined in the line. It carries no word; its name is beside it.",
    "#f2e8c2": "the herb basket: --herb-elder-2, Elder's flowers, berries or veins, 4.27 against its leaves. It carries no word.",
    "#6b8c56": "the herb basket: --herb-yarrow, Yarrow drawn, 3.33 on the linen and outlined in the line. It carries no word; its name is beside it.",
    "#f6f2e4": "the herb basket: --herb-yarrow-2, Yarrow's flowers, berries or veins, 3.40 against its leaves. It carries no word.",
    "#4a7a3a": "the herb basket: --herb-hawthorn, Hawthorn drawn, 4.44 on the linen and outlined in the line. It carries no word; its name is beside it.",
    "#b5262f": "the herb basket: --herb-hawthorn-2, Hawthorn's flowers, berries or veins, 1.26 against its leaves. It carries no word.",
    "#b98a55": "the crystal pouch: --crys-bag, the leather of the drawstring pouch, outlined in the line at 4.97. It carries no word; the pouch is described in its label.",
    "#7e5530": "the crystal pouch: --crys-bag-2, the pouch's folds and its gathered neck, 2.11 on the leather. It carries no word.",
    "#9e3328": "the crystal pouch: --crys-cord, the drawstring and its bow, 2.31 on the leather. It carries no word.",
    "#ede6f2": "the crystal pouch: --crys-cloth, the disc every crystal is drawn on in Profile and on a profile, with the line round it at 12.51. It carries no word; the crystal's name is beside it.",
    "#2a2233": "the crystal pouch: --crys-line, the outline of every crystal and of its cloth, 12.51 on the cloth, so every stone reads by its outline whatever its fill. It carries no word.",
    "#8a55c0": "the crystal pouch: --crys-amethyst, Amethyst drawn, 4.15 on the cloth and outlined in the line. It carries no word; its name is beside it.",
    "#d3b4f0": "the crystal pouch: --crys-amethyst-2, Amethyst's shine, 2.79 on its stone. It carries no word.",
    "#e3a02e": "the crystal pouch: --crys-citrine, Citrine drawn, 1.84 on the cloth and outlined in the line. It carries no word; its name is beside it.",
    "#fbe08a": "the crystal pouch: --crys-citrine-2, Citrine's shine, 1.73 on its stone. It carries no word.",
    "#8c1c2c": "the crystal pouch: --crys-garnet, Garnet drawn, 7.42 on the cloth and outlined in the line. It carries no word; its name is beside it.",
    "#d9566a": "the crystal pouch: --crys-garnet-2, Garnet's shine, 2.37 on its stone. It carries no word.",
    "#c3d2e2": "the crystal pouch: --crys-moonstone, Moonstone drawn, 1.26 on the cloth and outlined in the line. It carries no word; its name is beside it.",
    "#f4f8fc": "the crystal pouch: --crys-moonstone-2, Moonstone's shine, 1.44 on its stone. It carries no word.",
    "#46545f": "the crystal pouch: --crys-labradorite, Labradorite drawn, 6.39 on the cloth and outlined in the line. It carries no word; its name is beside it.",
    "#5fc0d8": "the crystal pouch: --crys-labradorite-2, Labradorite's shine, 3.72 on its stone. It carries no word.",
    "#22408f": "the crystal pouch: --crys-lapis-lazuli, Lapis lazuli drawn, 7.83 on the cloth and outlined in the line. It carries no word; its name is beside it.",
    "#e2be4a": "the crystal pouch: --crys-lapis-lazuli-2, Lapis lazuli's shine, 5.32 on its stone. It carries no word.",
    "#38b3a8": "the crystal pouch: --crys-turquoise, Turquoise drawn, 2.10 on the cloth and outlined in the line. It carries no word; its name is beside it.",
    "#1e5e58": "the crystal pouch: --crys-turquoise-2, Turquoise's shine, 2.92 on its stone. It carries no word.",
    "#f0b0c2": "the crystal pouch: --crys-rose-quartz, Rose quartz drawn, 1.47 on the cloth and outlined in the line. It carries no word; its name is beside it.",
    "#fce3ea": "the crystal pouch: --crys-rose-quartz-2, Rose quartz's shine, 1.48 on its stone. It carries no word.",
    "#ddeaf0": "the crystal pouch: --crys-clear-quartz, Clear quartz drawn, 1.01 on the cloth and outlined in the line. It carries no word; its name is beside it.",
    "#fbfdff": "the crystal pouch: --crys-clear-quartz-2, Clear quartz's shine, 1.20 on its stone. It carries no word.",
    "#6a5244": "the crystal pouch: --crys-smoky-quartz, Smoky quartz drawn, 5.93 on the cloth and outlined in the line. It carries no word; its name is beside it.",
    "#a88e7d": "the crystal pouch: --crys-smoky-quartz-2, Smoky quartz's shine, 2.35 on its stone. It carries no word.",
    "#16121b": "the crystal pouch: --crys-obsidian, Obsidian drawn, 15.14 on the cloth and outlined in the line. It carries no word; its name is beside it.",
    "#6e6878": "the crystal pouch: --crys-obsidian-2, Obsidian's shine, 3.44 on its stone. It carries no word.",
    "#a35f1a": "the crystal pouch: --crys-tigers-eye, Tiger's eye drawn, 4.09 on the cloth and outlined in the line. It carries no word; its name is beside it.",
    "#edb55a": "the crystal pouch: --crys-tigers-eye-2, Tiger's eye's shine, 2.70 on its stone. It carries no word.",
    "#7e4fa8": "myths and legends: --myth-amethyst, the crystals in the Alchemist's Arch, the dawn sky and the shelf's spines, 3.09 on the wall. It carries no word; every drawing is described in its aria-label or is aria-hidden.",
    "#c9a2ec": "myths and legends: --myth-amethyst-2, the crystals' facets and glints, 8.52 on the wall. It carries no word.",
    "#d98a2b": "myths and legends: --myth-amber, the amber stones in the arch, the panels' left edges and the dawn, 6.59 on the wall. It carries no word; the job marker drawn in it has its own pair.",
    "#f6c46a": "myths and legends: --myth-amber-2, the sun and the light through the amber, 11.26 on the wall. It carries no word.",
    "#cfc6b4": "myths and legends: --myth-chalk, the stone of the arch and its keystone, drawn at under half strength over the wall. It carries no word.",
    "#ff6fcf": "bring your muchness: --much-pink, a spark of glitter and the glow round the sign, 7.34 on the sign's night and 2.49 on white; outlined in the night so it shows on any room, aria-hidden, and it carries no word.",
    "#7fd4ff": "bring your muchness: --much-sky, a spark of glitter, 11.12 on the night and 1.65 on white; outlined in the night, aria-hidden, and it carries no word.",
    "#7cf2c0": "bring your muchness: --much-mint, a spark of glitter, 13.35 on the night and 1.37 on white; outlined in the night, aria-hidden, and it carries no word.",
    "#b48cff": "bring your muchness: --much-violet, a spark of glitter, 7.09 on the night and 2.58 on white; outlined in the night, aria-hidden, and it carries no word.",
    "#c08cff": "bring your muchness: --much-aura, the glow behind Esmx, at under two thirds strength over whatever room; aria-hidden, and it carries no word.",
    "#1a2722": "bodymind break: --bbr-dusk-far, the far treeline in the dusk, 1.07 on its ground; barely there on purpose, aria-hidden, and it carries no word (the words are held against it in PAIRS).",
    "#1f2e28": "bodymind break: --bbr-dusk-near, the near treeline in the dusk, 1.17 on its ground; barely there on purpose, aria-hidden, and it carries no word (the words are held against it in PAIRS).",
    "#d6e1d9": "bodymind break: --bbr-mist-far, the far treeline in the mist, 1.11 on its ground; barely there on purpose, aria-hidden, and it carries no word (the words are held against it in PAIRS).",
    "#c9d7cd": "bodymind break: --bbr-mist-near, the near treeline in the mist, 1.23 on its ground; barely there on purpose, aria-hidden, and it carries no word (the words are held against it in PAIRS).",
    "#91918e": "tasks: --cb-status-gray-dot, the dot before Not Started on its pill, 2.44 on the fill; the word carries the status, the dot is Notion's ornament.",
    "#2383e2": "tasks: --cb-status-blue-dot, the dot before Started on its light blue pill, 3.00 on the fill; the word carries the status.",
    "#448361": "tasks: --cb-status-green-dot, the dot before Completed on its pill, 3.68 on the fill; the word carries the status.",
    "#9f6b53": "tasks: --cb-status-brown-dot, the dot before Canceled on its pill, 3.47 on the fill; the word carries the status.",
    "#cb912f": "tasks: --cb-status-yellow-dot, the dot before Deferred on its pill, 2.36 on the fill; the word carries the status.",
    "#4b567f": "world: --www-thread, the silk the dawn has not reached and a quiet room's bead, 2.47 on the sky; it carries no word.",
    "#f0cfae": "world: --www-glint, the silk the dawn has reached and the ring round an active room's bead, 11.96 on the sky; it carries no word.",
    "#ffe6c4": "world: --www-bead, a drop of dew the dawn has lit and an active room's bead, 14.58 on the sky; it carries no word.",
    "#5e8f6a": "world: --www-moss, the gardens at the web's anchors, 4.71 on the sky; it carries no word.",
    "#323d70": "world: --www-rim, a garden bed's edge, 1.71 on the sky; it carries no word.",
    "#3a456f": "world: --www-body, the spider, outlined in the silk, 1.90 on the sky; it carries no word.",
    "#2a2420": "mountain man: --efw-floor, the floorboards, 1.08 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#5a3e2b": "mountain man: --efw-log, the log walls, 1.69 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#3a281c": "mountain man: --efw-log-2, the dark between the logs, the sill and every photograph's frame, 1.18 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#2f3440": "mountain man: --efw-iron, the stove, the screen's frame and the speakers; also a ground for a plate under the pointer, held above, 1.32 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#4a5160": "mountain man: --efw-iron-2, the stove's trim and the speakers' cones; also every button's ground, held above, 2.07 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#0a0d14": "mountain man: --efw-screen, the screen's black; a ground for the plates, held above, 1.18 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#0b1020": "mountain man: --efw-sky, the night outside the window and the firebox; a ground for the moon and the fire, each measured here, 1.15 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#eaf0ff": "mountain man: --efw-moon, the moon, the stars, the steam, the wisps and the coffee's steam, 16.59 on the sky outside, 14.44 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#182a44": "mountain man: --efw-ridge, the mountain's shoulder through the window, 1.31 on the sky, 1.14 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#26405f": "mountain man: --efw-lake, the lake, 1.79 on the sky, 1.55 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#ffb347": "mountain man: --efw-flame, the fire's outer flame and its glow, 10.63 on the firebox, 9.25 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#e2571f": "mountain man: --efw-ember, the fire's base, 5.06 on the firebox, 4.41 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#fff1b8": "mountain man: --efw-heart, the fire's heart, 16.70 on the firebox, 14.53 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#e9dfd2": "mountain man: --efw-cup, the cups, the pot, the bowls and the diffuser, 7.39 on the logs, 12.51 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#3b5b6b": "mountain man: --efw-velvet, the sofas and the chairs, 2.27 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#2e4855": "mountain man: --efw-velvet-2, the seams of the sofas, 1.71 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#c9823a": "mountain man: --efw-cushion, the cushions, 3.12 on the logs, 5.29 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#4c5a6e": "mountain man: --efw-rug, the rug, 2.35 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#6b4a33": "mountain man: --efw-wood, the low table and the side table, 2.08 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#9aa3b2": "mountain man: --efw-wolf, the wolf on the rug and the pack through the window, 7.44 on the sky, 6.48 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#27d3c4": "mountain man: --efw-led-1, the strips in teal, a bean bag in it, and every cushion while the strips are this colour, the colour they start in, 5.19 on the logs, 8.79 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#e34fbf": "mountain man: --efw-led-2, the strips in magenta, a bean bag in it, and every cushion while the strips are this colour, 2.84 on the logs, 4.81 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#8ad24a": "mountain man: --efw-led-3, the strips in lime, a bean bag in it, and every cushion while the strips are this colour, 5.28 on the logs, 8.94 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#6e7bff": "mountain man: --efw-led-4, the strips in periwinkle, a bean bag in it, and every cushion while the strips are this colour, 2.75 on the logs, 4.66 on the night, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#ff4d4d": "mountain man: --efw-rb-red, the strips in red, one of the rainbow the visitor can pick, 5.04 on the night and 2.97 on the logs, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#ff9a2e": "mountain man: --efw-rb-orange, the strips in orange, one of the rainbow the visitor can pick, 7.78 on the night and 4.59 on the logs, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#ffe04d": "mountain man: --efw-rb-yellow, the strips in yellow, one of the rainbow the visitor can pick, 12.57 on the night and 7.42 on the logs, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#4dd66a": "mountain man: --efw-rb-green, the strips in green, one of the rainbow the visitor can pick, 8.74 on the night and 5.16 on the logs, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#4da3ff": "mountain man: --efw-rb-blue, the strips in blue, one of the rainbow the visitor can pick, 6.27 on the night and 3.71 on the logs, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#6a5bff": "mountain man: --efw-rb-indigo, the strips in indigo, one of the rainbow the visitor can pick, 3.57 on the night and 2.11 on the logs, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#c45cff": "mountain man: --efw-rb-violet, the strips in violet, one of the rainbow the visitor can pick, 4.96 on the night and 2.93 on the logs, in a drawing that is aria-hidden and described in the lede; it carries no word.",
    "#30171f": "reading room: --rdr-panel, the switches' panel and the hearth's stone surround, 1.10 on the wall. A ground, and every ink on it is measured above.",
    "#6a2a3e": "reading room: --rdr-velvet, the sofa and the rug in the scene drawing, 1.74 on the wall. It carries no word; the drawing is described in its aria-label.",
    "#7a4530": "reading room: --rdr-leather, the two armchairs, 2.35 on the wall. It carries no word.",
    "#3e2318": "reading room: --rdr-timber, the bookcases' frames and planks and the mantel, 1.26 on the wall. It carries no word; the spines on the planks carry their own measured pairs.",
    "#15100f": "reading room: --rdr-stone, the floor and the inside of the hearth, 1.04 on the wall. It carries no word.",
    "#b8481e": "reading room: --rdr-ember, the outer flame and the fire's glow, 3.44 on the wall and 3.58 on the stone. It carries no word.",
    "#3a5b85": "battle jacket: --bj-denim, the jacket's denim, 2.67 on the radio's case and 2.64 on its readout. A picture in a role=img whose words are the patches sewn on it; it carries no word, and every patch on it is lettered in its own room's inks, held to 4.5 by make-patches.py.",
    "#1e3250": "battle jacket: --bj-seam, the jacket's outline, 1.85 on the denim. It carries no word.",
    "#e3b354": "battle jacket: --bj-stitch, the dashed gold stitching across the yoke and the hem, 3.60 on the denim. It carries no word.",
    "#6f8f3e": "chaosgarden: --wsc-ground, the ground, 1.85 on the sky. In the garden in the wind, which is aria-hidden and in words beside it; it carries no word.",
    "#557a2e": "chaosgarden: --wsc-grass, the grass, 2.49 on the sky. In the garden in the wind, which is aria-hidden and in words beside it; it carries no word.",
    "#3e6b2c": "chaosgarden: --wsc-stem, a stem, 3.13 on the sky. In the garden in the wind, which is aria-hidden and in words beside it; it carries no word.",
    "#4c8a36": "chaosgarden: --wsc-leaf, a leaf, 2.10 on the sky. In the garden in the wind, which is aria-hidden and in words beside it; it carries no word.",
    "#d7362b": "chaosgarden: --wsc-red, a red flower, 2.35 on the sky. In the garden in the wind, which is aria-hidden and in words beside it; it carries no word.",
    "#f08a24": "chaosgarden: --wsc-orange, an orange flower, 1.25 on the sky. In the garden in the wind, which is aria-hidden and in words beside it; it carries no word.",
    "#f3d23b": "chaosgarden: --wsc-yellow, a yellow flower, 1.35 on the sky. In the garden in the wind, which is aria-hidden and in words beside it; it carries no word.",
    "#e46fa8": "chaosgarden: --wsc-pink, a pink flower, 1.47 on the sky. In the garden in the wind, which is aria-hidden and in words beside it; it carries no word.",
    "#4f7fd6": "chaosgarden: --wsc-blue, a blue flower, 1.96 on the sky. In the garden in the wind, which is aria-hidden and in words beside it; it carries no word.",
    "#8458b8": "chaosgarden: --wsc-violet, a violet flower, 2.57 on the sky. In the garden in the wind, which is aria-hidden and in words beside it; it carries no word.",
    "#fbf7ec": "chaosgarden: --wsc-white, a white flower, 1.87 on the sky. In the garden in the wind, which is aria-hidden and in words beside it; it carries no word.",
    "#3b2a1a": "chaosgarden: --wsc-eye, a flower's eye, 6.84 on the sky. In the garden in the wind, which is aria-hidden and in words beside it; it carries no word.",
    "#f7f9ff": "chaosgarden: --wsc-fluff, seed blowing in the air, 1.90 on the sky. In the garden in the wind, which is aria-hidden and in words beside it; it carries no word.",
    "#c9bfa8": "honestybox: --hbx-wool-line, the dashed rule between items on the board, 9.64 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#3a3d33": "honestybox: --hbx-kerb, the kerb, 1.59 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#8a8c7e": "honestybox: --hbx-kerb-edge, the kerb's edge, 5.14 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#2a241c": "honestybox: --hbx-roof, the stand's roof, 1.15 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#22324a": "honestybox: --hbx-pv, the panel on the roof, 1.36 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#706b5b": "honestybox: --hbx-post, the posts and the lamp's housing, 3.31 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#8c5e34": "honestybox: --hbx-wood, the shelves, the box and the board's frame, 3.16 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#e9c64b": "honestybox: --hbx-corn, corn, 10.60 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#e0802f": "honestybox: --hbx-squash, a squash, 6.12 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#c8322a": "honestybox: --hbx-pepper, a pepper and the tomatoes, 3.31 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#4f8a3a": "honestybox: --hbx-leaf, herbs and stems, 4.22 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#f28c1e": "honestybox: --hbx-marigold, a marigold, 7.16 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#b9a27e": "honestybox: --hbx-carton, the egg carton, 7.15 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#f7f0e1": "honestybox: --hbx-egg, an egg, 15.51 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#f0e9db": "honestybox: --hbx-wool, a skein of wool, 14.57 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#a8875a": "honestybox: --hbx-bag, a bag of nuts, 5.26 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#c9a86a": "honestybox: --hbx-rope, the coil of rope, 7.79 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#d8cfb8": "honestybox: --hbx-cloth, folded cloth, 11.35 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#7fa35a": "honestybox: --hbx-packet, a seed packet, 6.11 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#daddd6": "honestybox: --hbx-fridge, the fridge and the freezer, 12.82 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#3f5a3a": "honestybox: --hbx-battery, the battery, 2.29 on the night. In the stand under its lamp, which is aria-hidden and in words beside it, the board's rules, or the door's awning; it carries no word.",
    "#dce0d8": "dairy: --dry-grout, the tile's grout, behind every word, 1.25 on the tile. In the old dairy, which is aria-hidden and in words beside it, or the tile's grout behind the words; it carries no word.",
    "#23603f": "dairy: --dry-band-grout, the green band's grout, 6.99 on the tile. In the old dairy, which is aria-hidden and in words beside it, or the tile's grout behind the words; it carries no word.",
    "#e9f1f2": "dairy: --dry-window, a high window, 1.07 on the tile. In the old dairy, which is aria-hidden and in words beside it, or the tile's grout behind the words; it carries no word.",
    "#c9cec4": "dairy: --dry-floor, the floor, 1.50 on the tile. In the old dairy, which is aria-hidden and in words beside it, or the tile's grout behind the words; it carries no word.",
    "#b9c0bf": "dairy: --dry-steel, the steel counter, pasteuriser and churns, 1.73 on the tile. In the old dairy, which is aria-hidden and in words beside it, or the tile's grout behind the words; it carries no word.",
    "#6f7877": "dairy: --dry-steel-dark, the steel's dark edges, 4.25 on the tile. In the old dairy, which is aria-hidden and in words beside it, or the tile's grout behind the words; it carries no word.",
    "#f1d58a": "dairy: --dry-cheese, a cheese, 1.35 on the tile. In the old dairy, which is aria-hidden and in words beside it, or the tile's grout behind the words; it carries no word.",
    "#f6e3a8": "dairy: --dry-cheese-top, the top of the cheese, 1.20 on the tile. In the old dairy, which is aria-hidden and in words beside it, or the tile's grout behind the words; it carries no word.",
    "#d5dad2": "dairy: --dry-table, a table, 1.33 on the tile. In the old dairy, which is aria-hidden and in words beside it, or the tile's grout behind the words; it carries no word.",
    "#eef0ea": "dairy: --dry-plate, a plate, 1.08 on the tile. In the old dairy, which is aria-hidden and in words beside it, or the tile's grout behind the words; it carries no word.",
    "#e08a2e": "dairy: --dry-squash, the squash on a plate, 2.51 on the tile. In the old dairy, which is aria-hidden and in words beside it, or the tile's grout behind the words; it carries no word.",
    "#fafaf5": "dairy: --dry-milk, a glass of milk, 1.02 on the tile. In the old dairy, which is aria-hidden and in words beside it, or the tile's grout behind the words; it carries no word.",
    "#e08a3c": "mixedfarm: --atn-warm, the sun's edge on every card, 1.51 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#6e86c9": "mixedfarm: --atn-cool, the moon's edge on every card, 2.01 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#4a2f3a": "mixedfarm: --atn-roof, the screen's frame, 6.77 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#f7a44a": "mixedfarm: --atn-sun, the sun, 1.15 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#f4f1e6": "mixedfarm: --atn-moon, the moon, 1.56 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#7f8f5a": "mixedfarm: --atn-pasture, the pasture, 1.99 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#ffb566": "mixedfarm: --atn-rim-warm, the warm rim on everything, 1.01 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#dce4ff": "mixedfarm: --atn-rim-cool, the silver rim on everything, 1.39 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#4a3526": "mixedfarm: --atn-trunk, a trunk, 6.52 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#4e6b3a": "mixedfarm: --atn-leaf, a tree's crown, 3.42 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#8fa7d9": "mixedfarm: --atn-brook, the brook, 1.37 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#a8432f": "mixedfarm: --atn-barn, the barn, 3.39 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#5e2a22": "mixedfarm: --atn-barn-door, the barn's door, 6.51 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#f5efe4": "mixedfarm: --atn-dairy, the old dairy's walls, 1.54 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#6b4a33": "mixedfarm: --atn-soil, a mound of earth, 4.49 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#e8c547": "mixedfarm: --atn-corn, a cob of corn, 1.05 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#6e8b3d": "mixedfarm: --atn-corn-stalk, a corn stalk, 2.20 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#3f6b2e": "mixedfarm: --atn-bean, a bean vine, 3.55 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#e07b2a": "mixedfarm: --atn-squash, a squash, 1.69 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#557a34": "mixedfarm: --atn-squash-leaf, a squash leaf, 2.82 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#efe6da": "mixedfarm: --atn-fleece, a sheep's fleece, 1.43 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#b08a62": "mixedfarm: --atn-goat, a goat, 1.79 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#3a2b2b": "mixedfarm: --atn-face, an animal's face and legs, 7.63 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#f3ede0": "mixedfarm: --atn-hen, a white hen, 1.51 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#9a5b2e": "mixedfarm: --atn-hen-brown, a brown hen, 3.05 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#c0392b": "mixedfarm: --atn-comb, a hen's comb, 3.08 on the sky. In the farm in its two lights, which is aria-hidden and in words beside it, or an edge on a card; it carries no word.",
    "#e2d9bf": "gentlehelp: --ghc-rib, a hoop, and the table's rules, 1.25 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#fffbee": "gentlehelp: --ghc-door, the lit doorway at the far end, 1.09 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#d9cfb0": "gentlehelp: --ghc-floor, the floor of the beds, 1.38 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#c9bc97": "gentlehelp: --ghc-path, the path down the middle, 1.67 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#3e7d3a": "gentlehelp: --ghc-leaf, a fan leaf, 4.43 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#5c9a47": "gentlehelp: --ghc-leaf-light, a young leaf at the top, 3.01 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#3a6b33": "gentlehelp: --ghc-stem, a stem, 5.58 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#a9c46e": "gentlehelp: --ghc-bud, a flower, 1.72 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#7a4e9e": "gentlehelp: --ghc-bud-purple, a purple flower, 5.45 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#d97d33": "gentlehelp: --ghc-pistil, the orange hairs on a flower, 2.68 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#fffefb": "gentlehelp: --ghc-trichome, the frost of resin on a flower, 1.12 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#e4dbc2": "gentlehelp: --ghc-shadow, the soft shadow under a plant and a card, 1.22 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#5fa84a": "gentlehelp: --ghc-basil, basil, 2.59 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#ee9b2c": "gentlehelp: --ghc-marigold, a marigold, 1.99 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#c9c34a": "gentlehelp: --ghc-dill, dill's yellow heads, 1.63 on the skin. In the hoop house, which is aria-hidden and in words beside it; it carries no word.",
    "#203e6b": "solarfarm: --bds-cell, the cells' hairline grid in the glass, behind every word, 1.37 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#b4dcf6": "solarfarm: --bds-sky, the sky in the view, 10.15 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#7fbfec": "solarfarm: --bds-sky-high, the top of the sky, 7.39 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#c9d2dc": "solarfarm: --bds-frame, a panel's frame, and the shed's roof, 9.60 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#fffef6": "solarfarm: --bds-glint, the noon sun, and the sun along every panel's top edge, 14.52 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#8b97a3": "solarfarm: --bds-post, a panel's post, and a tomato cage, 4.93 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#a07b53": "solarfarm: --bds-soil, the soil in the sun, 3.81 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#6e573f": "solarfarm: --bds-shade, the soil in a panel's shade, 2.17 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#3f8f3c": "solarfarm: --bds-leaf, a leaf, 3.64 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#2d6b2c": "solarfarm: --bds-leaf-dark, a stem, 2.27 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#e2382e": "solarfarm: --bds-chiltepin, a chiltepin pepper, 3.38 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#2a7a2f": "solarfarm: --bds-jalapeno, a jalapeño, 2.74 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#e8553a": "solarfarm: --bds-tomato, a cherry tomato, 4.05 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#5dae47": "solarfarm: --bds-basil, basil, 5.32 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#f2eee3": "solarfarm: --bds-fleece, a sheep, 12.67 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#3a3330": "solarfarm: --bds-face, a sheep's face and legs, 1.19 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#d8dee4": "solarfarm: --bds-battery, the battery shed, 10.83 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#5e6b78": "solarfarm: --bds-wire, the line to the street, 2.69 on the glass. In the rows at noon, which are aria-hidden and in words beside them, or behind them; it carries no word.",
    "#0a0a0a": "sanctuary: --anm-case, the viewer's and the screen's housing, 1.07 on the night. In the viewer, which is aria-hidden and in words beside it; it carries no word, and it has no hue.",
    "#3b3b3b": "sanctuary: --anm-edge, the faint warmth round a card, 1.66 on the night. In the viewer, which is aria-hidden and in words beside it; it carries no word, and it has no hue.",
    "#060606": "sanctuary: --anm-sky, the sky in the viewer, and the empty screen, 1.09 on the night. In the viewer, which is aria-hidden and in words beside it; it carries no word, and it has no hue.",
    "#1a1a1a": "sanctuary: --anm-trees, the trees along the back, 1.07 on the night. In the viewer, which is aria-hidden and in words beside it; it carries no word, and it has no hue.",
    "#242424": "sanctuary: --anm-ground-far, the far ground, 1.20 on the night. In the viewer, which is aria-hidden and in words beside it; it carries no word, and it has no hue.",
    "#383838": "sanctuary: --anm-ground, the near ground, 1.58 on the night. In the viewer, which is aria-hidden and in words beside it; it carries no word, and it has no hue.",
    "#0d0d0d": "sanctuary: --anm-water, the wetland, 1.05 on the night. In the viewer, which is aria-hidden and in words beside it; it carries no word, and it has no hue.",
    "#4c4c4c": "sanctuary: --anm-reed, the reeds, 2.16 on the night. In the viewer, which is aria-hidden and in words beside it; it carries no word, and it has no hue.",
    "#5a5a5a": "sanctuary: --anm-wall, the barn's and the hut's walls, and Otis's perch, 2.69 on the night. In the viewer, which is aria-hidden and in words beside it; it carries no word, and it has no hue.",
    "#151515": "sanctuary: --anm-roof, a roof, facing the cold sky, 1.02 on the night. In the viewer, which is aria-hidden and in words beside it; it carries no word, and it has no hue.",
    "#d6d6d6": "sanctuary: --anm-door, a doorway with somebody warm inside, 12.78 on the night. In the viewer, which is aria-hidden and in words beside it; it carries no word, and it has no hue.",
    "#9e9e9e": "sanctuary: --anm-halo, the warmth coming off a body, 6.94 on the night. In the viewer, which is aria-hidden and in words beside it; it carries no word, and it has no hue.",
    "#f7f7f7": "sanctuary: --anm-body, a resident or a wild neighbour, white with their warmth, 17.34 on the night. In the viewer, which is aria-hidden and in words beside it; it carries no word, and it has no hue.",
    "#2e2e2e": "sanctuary: --anm-wire, the mews' wire, 1.37 on the night. In the viewer, which is aria-hidden and in words beside it; it carries no word, and it has no hue.",
    "#9fc2de": "natures: --ncx-sky-high, the top of the sky in the view, 6.74 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#d9e8f1": "natures: --ncx-sky, the sky in the view, 10.05 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#fbfbf6": "natures: --ncx-cloud, the clouds, and a flower in the chaos gardens, 12.13 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#c9d3da": "natures: --ncx-cloud-under, the grey under each cloud, 8.28 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#7e98a3": "natures: --ncx-ridge, the far ridge, 4.14 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#a6c46a": "natures: --ncx-pasture, a sunlit pasture, and the valley floor, 6.43 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#dcc56e": "natures: --ncx-wheat, a field of wheat, 7.34 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#b98d5c": "natures: --ncx-plough, a ploughed field, 4.21 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#c5d589": "natures: --ncx-meadow, a meadow, 7.94 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#34502f": "natures: --ncx-hedge, every hedgerow, the reeds and the panels' posts, 1.40 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#86b3cc": "natures: --ncx-water, the sanctuary's wetland, 5.59 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#4e7a3f": "natures: --ncx-tree, a tree, 2.50 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#3b2e22": "natures: --ncx-trunk, every trunk, and a sheep's face, 1.04 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#8e7b66": "natures: --ncx-byre, the sanctuary's low barn and its ramp, 3.10 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#f1eee3": "natures: --ncx-tunnel, a hoop house, 10.84 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#c9c3b2": "natures: --ncx-tunnel-rib, a hoop house's ribs, 7.15 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#22365a": "natures: --ncx-pv, a solar panel, 1.04 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#fffdf2": "natures: --ncx-glint, the sun along a panel's top edge, 12.34 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#f4f0e4": "natures: --ncx-fleece, a sheep, 11.05 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#a9463b": "natures: --ncx-barn, the farm's red barn, 2.17 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#6e2a24": "natures: --ncx-barn-door, its door, 1.21 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#4a3a33": "natures: --ncx-roof, its roof's edge, 1.17 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#c9b04a": "natures: --ncx-corn, the corn, 5.87 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#e2557a": "natures: --ncx-bloom-1, a flower thrown across the chaos gardens, 3.48 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#f2b33d": "natures: --ncx-bloom-2, a flower thrown across the chaos gardens, 6.77 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#8c6cd6": "natures: --ncx-bloom-3, a flower thrown across the chaos gardens, 3.14 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#3f9fd8": "natures: --ncx-bloom-4, a flower thrown across the chaos gardens, 4.29 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#0f2418": "natures: --ncx-cloud-shadow, the clouds' shadows lying on the fields, at half strength and blurred, 1.30 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#142319": "natures: --ncx-wood, the wood either side of the stile, 1.30 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#8b6b47": "natures: --ncx-stile, the stile, 2.57 on the shade. In the view from the stile, which is aria-hidden and in words beside it; it carries no word.",
    "#39d16f": "executive session: EXIT lettered on the sign in the drawing, 9.23 on the dark room. Drawing "
               "only, aria-hidden; the room's light, and the page says in words what it is.",
    "#1e5a36": "executive session: the sign's green lying over the wall and floor, the chairs' lit edges and "
               "the edge of each board member's panel, 2.25 on the dark room. It carries no word.",
    "#29312c": "executive session: the door's frame, the sign's box and the floor's edge, 1.38 on the dark "
               "room. Drawing only.",
    "#0b0e0c": "executive session: the door, the table and the chairs, 1.05 on the dark room. Drawing only.",
    "#e26aa0": "moderators: a shopfront's pink come up onto the ceiling, 5.91 on the dark room. Light, drawn; no word.",
    "#e9c46a": "moderators: a shopfront's gold come up onto the ceiling, 10.92 on the dark room. Light, drawn; no word.",
    "#56c49a": "moderators: a shopfront's green come up onto the ceiling, 8.48 on the dark room. Light, drawn; no word.",
    "#6aa8e2": "moderators: a shopfront's blue come up onto the ceiling, 7.22 on the dark room. Light, drawn; no word.",
    "#a98be8": "moderators: a shopfront's violet come up onto the ceiling, 6.56 on the dark room. Light, drawn; no word.",
    "#2e2a3a": "moderators: the window's bars, the desk, the radio and the chair, 1.31 on the dark room. Drawing only.",
    "#0e0c12": "moderators: the window's glass, 1.07 on the dark room. Drawing only.",
    "#ede7da": "board: the lampshades, 14.60 on the dark room. Drawing only; they carry no word.",
    "#a88a4e": "board: the lamps' brass stems, 5.49 on the dark room. Drawing only.",
    "#3a3342": "board: the table's edge, the chairs and the far wall, 1.48 on the dark room. Drawing only.",
    "#7e91a6": "directors: the hall's light where it falls off across the floor, and the edge of every "
               "director's panel, 4.98 on the dark room. The room's light, drawn; it carries no word.",
    "#3b4557": "directors: the door's frame and the floor's edge, 1.67 on the dark room. Drawing only.",
    "#11151c": "directors: the table and chairs, dark against the light, 1.32 on the floor. Drawing only.",
    "#b98e3e": "directors: DIRECTORS gilded on the frosted pane, backwards from inside, 2.37 on the glass. "
               "Drawing only, aria-hidden, and it is the room's name, which the h1 says in full strength.",
    "#ffffff": "fishbowl: the sun bent by the water into bright lines on the gravel and the sill, and the "
               "glint on the glass, 1.22 on the room's water. The room's light, drawn; it carries no word.",
    "#8fcbc3": "fishbowl: the glass of the bowl, the waterline and the sill's edge, 1.50 on the water. Drawing "
               "only; it carries no word.",
    "#f3ecdd": "fishbowl: the sill in the sun, 1.03 on the water. A ground for drawings only; no word stands on it.",
    "#e4762a": "fishbowl: the goldfish, 2.50 on the water. It carries no word; every link is the same orange "
               "taken dark enough to read, measured above.",
    "#f7e0cb": "fishbowl: the shells of the outer ring, 1.05 on the water and outlined in the room's ink. "
               "Drawing only.",
    "#cdbe9e": "fishbowl: the gravel in the bowl, 1.51 on the water. Drawing only.",
    "#93a5a1": "fishbowl: the stones of the inner ring, 2.12 on the water and outlined in the room's ink. "
               "Drawing only; the ring and its gap are said in words on the page.",
    "#5f5a55": "town hall: the grey granite of the floor, the cornice and the plaques over the doors in the "
               "drawing, and the frame of every door, 1.98 on the hall's shade and 1.65 on the drum wall. It "
               "carries no word: a door is named in its own words, and a door not open yet says so in words "
               "as well as in its dashed frame.",
    "#7e332d": "town hall: the red porphyry rings in the floor of the drawing, 1.54 on the shade and 1.28 on "
               "the granite. Drawing only; it carries no word.",
    "#cfe3ee": "town hall: the sky in the hole at the top of the dome, in the drawing and on the street "
               "door's awning, 10.20 on the shade. It carries no word.",
    "#25221f": "town hall: the dome's coffers and the dark of the doorways in the drawing, 1.17 on the "
               "shade. It carries no word.",
    "#c3cecc": "mud room: the water on the Slake -- the creek, the channels and the sky lying in the "
               "mud in the view -- 8.94 on the mud. It carries no word; it is the light the room is "
               "lit by, and every word is set in the room's own inks, measured above.",
    "#2f3a2d": "mud room: the land behind the sea wall and the island's grass on the map, 1.21 on the "
               "mud. A ground for drawings, carrying no word: every name on the map stands on its "
               "own dark halo, measured above as the deep ground.",
    "#6f8c55": "mud room: the marsh's lines on the map -- samphire tufts, the sea wall's grass, the "
               "foreshore's edge -- 3.81 on the mud and 2.79 on the marsh ground. Drawing only, "
               "and every place it draws is named in words beside the map.",
    "#34432f": "mud room: the saltmarsh as a ground on the map, 1.37 on the mud. It carries no word.",
    "#bfa56a": "mud room: the reeds in the view and the map, and the boat's timbers, 6.04 on the mud. "
               "It carries no word.",
    "#7e908e": "mud room: the tide laid over the mud on the map while it is in, 4.30 on the mud, and "
               "the rule above each place in the guidebook. Nothing is set on it: the names over it "
               "stand on their halos, and places under water are shown faded rather than hidden.",
    "#2b303c": "rave: the hangar's scaffolding, roof ribs and every rail and frame in the drawing, "
               "1.52 on the hangar and 1.34 on a deck. It carries no word.",
    "#ffffff": "rave: the strobe's flash, laid over the hangar picture only after two presses. "
               "Nothing is ever written on a flash, and make-rave.py refuses it with any colour in it.",
    "#2a89a8": "cave: the ice where it thins, and the edge of every play plate, 2.99 on the deep ice; drawn, and no word stands on it",
    "#5dbbd6": "cave: the ice where it glows, the melt's scallops and the melt on the floor, 5.45 on the deep ice; drawn, and no word stands on it",
    "#3a2c22": "campfire: the logs' bark, 1.40 on the night, and the job marker's log and floor line; they carry nothing",
    "#57504b": "campfire: the stones round the fire and the smoke, 2.38 on the night; drawn, and carry no word",
    "#2c7f8a": "watering hole: the rim of the pool, 3.75 on the sand; drawn, and carries no word",
    "#857e73": "watering hole: the elephants', the rhinos' and the ostriches' dust-grey, 3.24 on the sand and "
               "3.97 against the black shadow each one stands in; drawn, and carries no word",
    "#ad9c80": "watering hole: the gemsbok's grey-fawn, 2.16 on the sand, held off it by the black markings "
               "and the shadow under it; drawn, and carries no word",
    "#00a3d1": "editorial room: the colour bar's process cyan, 6.11 on the studio; a printer's mark, and it carries no word",
    "#d6246e": "editorial room: the colour bar's process magenta and the proofreader's mark in the margin, 4.49 on the table; marks, and no word stands in them",
    "#f2c200": "editorial room: the colour bar's process yellow, 10.67 on the studio; a printer's mark, and it carries no word",
    "#3a4550": "editorial room: the table's light on the dark studio, the switched-off lamp caught from below, and the job marker's floor line, 1.83 on the studio; they carry nothing",
    "#2f7d4f": "operations room: the water main, 3.21 on the concrete; drawn in its service colour, and carries no word",
    "#3e6fa6": "operations room: the air main, 3.10 on the concrete; drawn, and carries no word",
    "#4a5157": "operations room: the pipework's brackets, the valve wheels, the lamp's cage and the clipboard, 2.01 on the concrete, and the job marker's floor line; they carry nothing",
    "#ffe7a6": "operations room: the bulb and its light, 13.27 on the concrete; drawn, and no word stands in it",
    "#13283a": "events room: the sea in the window, 1.05 on the wall; the window is drawn and carries no word",
    "#3c5670": "events room: the sky at dusk in the window, 2.08 on the wall; drawn, and carries nothing",
    "#3a4652": "events room: the ladder, the table's legs and the window's frame, 1.65 on the wall, and the job marker's floor line; they carry nothing",
    "#8c876f": "events room: the lamp's light lying on the floor under the table, 4.39 on the wall; drawn, and nothing stands on it",
    "#2c3f46": "cooldown: the vending machine's cabinet, 1.46 on the room, and the floor line under "
               "the job marker. It carries one line of the machine's own words, measured above.",
    "#c9b6f2": "cooldown: the lilac band across the top of a slot, 1.67 on the glass. It carries no "
               "word, and every slot says what it is in words.",
    "#f2db8a": "cooldown: the butter band across the top of a slot, 1.26 on the glass. No word.",
    "#9fd3f2": "cooldown: the sky band across the top of a slot, and the water in the cooler in the "
               "drawing, 1.47 on the glass. No word.",
    "#f2a7c3": "cooldown: the rose band across the top of a slot, 1.73 on the glass. No word.",
    "#f6fcff": "doom scoop: the cabinet's cold tube along the lid, 17.27 on the well. It lights the "
               "drawing and carries no word.",
    "#111e22": "doom scoop: the front of the counter in the drawing and the ring just inside the "
               "cabinet's frame, 1.14 on the shop. Shading; it carries no word.",
    "#a8322a": "broadside: the red inside of every open gunport lid in the drawing of the "
               "ship, 2.69 on the hull. It carries no word.",
    "#2e4a4f": "broadside: the sea under the hull, 1.88 on the hull, and the print on the "
               "little sheets in the drawing. It carries no word.",
    "#dce6e0": "broadside: the sun's glare thrown up off the water, the only light in the "
               "drawing, 7.44 on the sea and 14.02 on the hull. It carries no word and it "
               "does not move.",
    "#c9d3d1": "broadside: the haze of sky above the ship, 11.70 against the hull. It carries "
               "no word.",
    "#d8d2c4": "broadside: the hairline round a sheet and under a column's head, 1.51 on the "
               "paper. It separates nothing a reader needs: the sheet is white on a black "
               "hull (17.91) and every word on it is measured above.",
    "#b9cad4": "live room: the acoustic panels on the live room's walls, 1.30 on the lit room "
               "behind them. They are shading inside a drawing and carry no word.",
    "#6e8292": "live room: the microphone, the stool and the amp standing in the live room, 3.07 "
               "on the lit room, and their reflection in the inner pane. They carry no word.",
    "#e5483c": "live room: the red lamp over the glass and the dots of red on the desk, 4.01 on "
               "the control room. Lit and steady at every setting; it carries no word.",
    "#62d38e": "live room: the desk's green level lights, 8.46 on the room. They carry no word "
               "and they do not move.",
    "#5a2417": "cavendish: the mahogany of every door, 1.39 on the hall wall, which is why the "
               "Coade stone case round it is what separates it (5.76). It carries only the "
               "plate, the note and the handle, each on a ground of its own, and the line "
               "under the handle, which is measured as a pair.",
    "#dccfb3": "cavendish: the Coade stone case, the string course and the glazing bars, 5.76 "
               "on the wall. It carries no word.",
    "#eef0dc": "cavendish: the daylight in every fanlight, from the room behind the door. It "
               "carries no word.",
    "#86ae8f": "cavendish: the green transparent canvas of the blinds, 3.58 on the wall. It "
               "carries no word.",
    "#151d2d": "pando: the near hill, the dark ground the root runs through, 1.28 on the "
               "valley's shade, which is the far ridge behind it. It carries no word; the root is "
               "drawn on it at 6.69 and the foot of every stem at 3.87.",
    "#e2b04a": "pando: the lit leaves, 6.63 on the shade and 3.21 against the pink band the "
               "tallest crowns reach into, so a crown does not vanish where the light is. It "
               "carries no word, which is what keeps the room off the Chappell's gold.",
    "#8c6a2a": "pando: the leaves in shade, 2.65 on the shade and 2.50 behind the lit ones. It "
               "carries no word.",
    "#3b4468": "pando: the earth's shadow on the sky, 1.39 on the valley's shade and 1.49 under "
               "the pink band. It carries no word.",
    "#7e5266": "pando: the pink band above the earth's shadow, darkened from a brighter rose so "
               "that the gold crowns reaching into it measure 3.21 and the bark 5.22 rather "
               "than 1.40 and 2.27. It carries no word, and is in the street door's awning.",
    "#6e7a8c": "pando: the bark at a stem's foot, in the shade, 3.04 on the shade and 2.58 on "
               "the fence's board, where it is the fence's rails. It carries no word.",
    "#9aa4b2": "pando: the one root, 6.69 on the dark under the ground and 5.24 on the shade. "
               "It carries no word; the sentence under the grove says it is there.",
    "#2e2c33": "pando: the dark scars on the bark, 11.25 on the lit bark and 3.17 on the bark "
               "in shade. They carry no word.",
    "#9db5d6": "dogs: a shadow on snow, blue because it is lit only by the sky, 1.79 on the "
               "snow. It carries no word.",
    "#7f96b6": "dogs: the paw prints, the snow's edge and every card's border, 2.58 on the snow. "
               "They carry no word.",
    "#c9d6e6": "dogs: the winter sky, 1.26 against the snow, which is brighter than it. It carries "
               "no word.",
    "#f6edd3": "dogs: the low sun, 1.26 on the sky. It carries no word.",
    "#3b2b1f": "dogs: the stripes on a brindle coat, 1.73 on chocolate brown. They carry no word.",
    "#1f1d22": "dogs: a black coat, 14.25 on the snow. It carries no word.",
    "#2d665c": "brass tacks: a streak of patina in the green, 1.94 on the wall. Drawing only.",
    "#5e9f8e": "brass tacks: a paler streak of patina, 4.19 on the wall. Drawing only.",
    "#a9873d": "brass tacks: a plate's lower edge in shade and a tack's rim, 1.66 on the brass. It carries no word.",
    "#fcedb8": "brass tacks: the hard bright line along a plate's top edge, 1.74 on the brass. It carries no word.",
    "#ebc66b": "brass tacks: a tack's head, 1.24 on the brass and ringed in the plate's shade. It carries no word.",
    "#2c3238": "smalls: the floorboards overhead, 1.26 on the dust, and the awning of the street door. Drawing only.",
    "#fff7de": "smalls: the brightest line of daylight where a crack is, 12.10 on the boards. It carries no word.",
    "#e3a5a0": "smalls: ears, tails and feet, 1.66 on the daylight and outlined in the dark ink. It carries no word.",
    "#faf7f0": "smalls: a white coat, 1.16 on the daylight and carried by its dark outline. It carries no word.",
    "#26262b": "smalls: a black coat, 12.09 on the daylight behind it. It carries no word.",
    "#7b5335": "smalls: a brown coat, 5.39 on the daylight. It carries no word.",
    "#8e9195": "smalls: a grey coat, 2.54 on the daylight and outlined in the dark ink. It carries no word.",
    "#eadbba": "smalls: a cream coat, 1.10 on the daylight and carried by its dark outline. It carries no word.",
    "#d39a46": "smalls: a golden coat, 1.99 on the daylight and outlined in the dark ink. It carries no word.",
    "#c8a26b": "smalls: a sandy coat, 1.91 on the daylight and outlined in the dark ink. It carries no word.",
    "#cd7337": "smalls: a ginger patch, 2.76 on the daylight, on a white guinea pig outlined in the dark ink. It carries no word.",
    "#d4c0a0": "smalls: a beige coat, 1.42 on the daylight and carried by its dark outline. It carries no word.",
    "#563f32": "smalls: a sable coat, 7.83 on the daylight. It carries no word.",
    "#a76f49": "smalls: a cinnamon coat, 3.36 on the daylight. It carries no word.",
    "#d7c8b0": "smalls: a pale hedgehog's spines, 1.32 on the daylight and carried by the dark outline. It carries no word.",
    "#42382f": "smalls: a dark coat, 9.17 on the daylight. It carries no word.",
    "#ccaf8b": "smalls: a hedgehog's face, 1.67 on the daylight and outlined in the dark ink. It carries no word.",
    "#6e4a2e": "dogs: a chocolate brown coat, 6.68 on the snow. It carries no word.",
    "#d6a548": "dogs: a golden coat, 1.92 on the snow and outlined in the dark ink. It carries no word.",
    "#f9f7f1": "dogs: a white coat, 1.09 on the snow, which is why every dog is outlined. It carries "
               "no word.",
    "#e8d6ae": "dogs: a cream coat, 1.22 on the snow, outlined. It carries no word.",
    "#8e959e": "dogs: a grey coat, 2.58 on the snow, outlined. It carries no word.",
    "#b9824a": "dogs: tan points on a black-and-tan or tricolour coat, 2.82 on the snow. They carry "
               "no word.",
    "#efe4c0": "cats: the torch's pool that every cat is drawn in, 15.68 on the dark and 13.51 on "
               "the shelter's floor. No word is set on it; every cat on it is outlined in the dark's "
               "own colour, because a white cat is 1.16 against it.",
    "#6f6a5a": "cats: the edge of the torch's pool, where it fades, 3.68 on the dark. It carries no word.",
    "#3b3027": "cats: the stripes on a tabby and the patches' edges, 2.63 on brown tabby and 4.28 on "
               "ginger. They carry no word.",
    "#1b1a1e": "cats: a black coat, 13.63 on the torch's pool. It carries no word.",
    "#cf843a": "cats: a ginger coat, 2.36 on the pool and outlined in the dark. It carries no word.",
    "#8f949c": "cats: a grey coat, 2.40 on the pool and outlined. It carries no word.",
    "#f7f4ec": "cats: a white coat, 1.16 on the pool, which is why every cat is outlined. It carries "
               "no word.",
    "#e6cd9c": "cats: a cream coat, 1.22 on the pool, outlined. It carries no word.",
    "#8c6b48": "cats: a brown tabby coat, 3.83 on the pool. It carries no word.",
    "#7d8189": "cats: a grey tabby coat, 3.08 on the pool. It carries no word.",
    "#9ca1ab": "cats: a blue-cream coat, 2.04 on the pool, outlined. It carries no word.",
    "#6e8c72": "stair: the painted line between the pale wall and the dado, 2.76 on both. It "
               "carries no word.",
    "#8e948a": "stair: the bare concrete of the treads, 2.31 on the wall and 3.30 on the dado, "
               "with a white nosing on every one at 2.85. It carries no word.",
    "#fff3c8": "stair: the bulkhead lamp on the landing, 1.21 on the wall and drawn inside its "
               "white case. It carries no word.",
    "#251028": "learning large: the roof glass in the drawing of the glasshouse, 1.07 on the night. "
               "It carries no word; what shows in it is the lamp's reflection.",
    "#3e2a42": "learning large: the lamp's housing, the glazing bars, the shelf and the bench screen's "
               "bezel, 1.45 on the night and 1.29 on a tray. It carries no word.",
    "#ff4a5e": "learning large: the red diodes in the lamp and the red side of every shadow, 5.76 on the "
               "night and 5.10 on a tray. It carries no word.",
    "#5a63ff": "learning large: the blue diodes in the lamp and the blue side of every shadow, 4.20 on "
               "the night and 3.72 on a tray. It carries no word.",
    "#dde4e7": "cookin: the fogged glass in the drawing and on the door, and the fold along the top of "
               "every card, 1.08 on the wall and 1.29 on card stock. It carries no word.",
    "#8db8e0": "cookin: the day seen through a clear run down the glass, in the drawing and on the door, "
               "1.62 on the fogged glass and 1.75 on the wall. It carries no word.",
    "#b8bdc3": "cookin: the steel of the line, the sills, the tray slide over every heading and the "
               "teaching screen's bezel, 1.59 on the wall and 1.89 on card stock. It carries no word.",
    "#6e757e": "cookin: the window frames, the table legs, the chairs, the placard station and every "
               "card's edge, 3.92 on the wall and 4.66 on card stock. It carries no word.",
    "#f4f6fa": "cookin: the white flecks in the soup kettle's enamel, drawn on --hgc-enamel. It carries "
               "no word.",
    "#dcd6cb": "cookin: the floor in the drawing, 1.22 on the wall. It carries no word.",
    "#cbe7f4": "purrs: the glass in every window, 1.51 on the wall and 1.22 on the frame, drawn in the "
               "ink. It carries no word.",
    "#e4f2f8": "purrs: the clear glass bridge across the ceiling and the cold brew's glass, 1.70 on the "
               "wall, drawn in the ink. It carries no word.",
    "#f7e4c4": "purrs: the shelves, the ledge, the sills and the tables, 1.56 on the wall, every one "
               "outlined in the ink. It carries no word.",
    "#ddb57e": "purrs: the cat tree's sisal, the basket and the cardboard box, 1.02 on the wall and "
               "carried by the ink outline at 8.87, the way the shelter's white cats are. It carries no "
               "word.",
    "#e5b347": "purrs: the knitted blanket on your lap, the hammock and the tree's carpet, 1.01 on the "
               "wall and 1.37 on the floor, carried by the ink outline at 8.77. It carries no word.",
    "#d98c74": "purrs: the floor, in the room and under your table, 1.36 on the wall. It carries no word.",
    "#e08a73": "purrs: the inside of a cubby, the basket and the hatch, 1.34 on the wall, outlined in "
               "the ink. It carries no word.",
    "#5b3a27": "purrs: coffee in a mug, 1.64 on the teal glaze and 5.19 on the wall. It carries no word.",
    "#c99a6b": "purrs: crema, a flat white, chai, and the cat drawn in a latte's foam, 2.43 on the "
               "glaze. It carries no word.",
    "#f6e7d2": "purrs: steamed oat milk's foam, 5.06 on the glaze. It carries no word.",
    "#6a3424": "purrs: hot chocolate, and the cocoa dusted on a cappuccino, 1.60 on the glaze. It carries "
               "no word.",
    "#c2611e": "purrs: black tea and rooibos in the mug, 1.47 on the glaze. It carries no word.",
    "#b5b155": "purrs: green tea in the mug, 2.75 on the glaze. It carries no word.",
    "#7ba24c": "purrs: a matcha latte, 2.08 on the glaze. It carries no word.",
    "#e2b94b": "purrs: white tea, oolong and the tisanes in the mug, 3.30 on the glaze. It carries no word.",
    "#a2313f": "purrs: hibiscus in the mug, beetroot in a sandwich, and a crinkle ball and a feather in "
               "the room, 6.49 on a plate and 3.54 on the wall. It carries no word.",
    "#f5e6c8": "purrs: white bread, 1.16 on the plate, every slice outlined in the ink. It carries no word.",
    "#c8955e": "purrs: brown bread, and the edge of your table seen from your seat, 2.50 on the plate. It "
               "carries no word.",
    "#8b5e3c": "purrs: rye bread, 5.26 on the plate. It carries no word.",
    "#6fa84e": "purrs: cucumber, mint, cress, rocket and the herbs in a sandwich, 2.68 on the plate. It "
               "carries no word.",
    "#f0cf55": "purrs: egg, banana and mustard in a sandwich, 1.44 on the plate. It carries no word.",
    "#ee8f73": "purrs: smoked salmon in a sandwich, 2.25 on the plate. It carries no word.",
    "#e9a39a": "purrs: ham in a sandwich, 1.95 on the plate. It carries no word.",
    "#e3a53d": "purrs: coronation chickpea and cheddar in a sandwich, 2.04 on the plate. It carries no "
               "word.",
    "#efe2c4": "purrs: cream cheese, hummus and mayonnaise in a sandwich, 1.21 on the plate. It carries "
               "no word.",
    "#d2483a": "purrs: tomato and roast pepper in a sandwich, 4.19 on the plate. It carries no word.",
    "#b07a44": "purrs: peanut butter and pickle in a sandwich, 3.46 on the plate. It carries no word.",
    "#220e1b": "brewstew: the floor and the night wood outside the window, 1.14 on the heather. It carries no word.",
    "#4e2640": "brewstew: the logs, the beam, the edge of a card and the frame of the looking-glass, 1.29 on the heather. Outlined in the iron. It carries no word.",
    "#160911": "brewstew: the shut stove and every outline in the drawings, 1.55 on the logs. It carries no word.",
    "#a9c9bc": "brewstew: the stoneware glaze of every pot, beaker, bowl and jar, 9.04 on the heather and 1.04 on the table. It carries no word.",
    "#e6dece": "brewstew: the window frame, the shelves, a mushroom's stem and a spoon, 12.06 on the heather. It carries no word.",
    "#d8c3a6": "brewstew: the cut face of a log, a table and a bread board, 9.43 on the heather. It carries no word.",
    "#a98c70": "brewstew: the rings in a slice of log, 1.84 on its face. It carries no word.",
    "#7fa36a": "brewstew: the moss, a fern frond, and herbs on a soup, 5.64 on the heather. It carries no word.",
    "#dcebe6": "brewstew: a jam jar and a bottle by the door, 13.11 on the heather. It carries no word.",
    "#d9d7e3": "brewstew: an old tin and an honesty pod, 11.35 on the heather. It carries no word.",
    "#e8c66a": "brewstew: chamomile, elderflower and ginger in a beaker, a focaccia's crust and the oil for the bread, 1.08 on the glaze. It carries no word.",
    "#c8d57e": "brewstew: peppermint, lemon balm and fennel in a beaker, 1.13 on the glaze. It carries no word.",
    "#b3384a": "brewstew: rosehip and hibiscus in a beaker and beetroot in a bowl, 3.29 on the glaze. It carries no word.",
    "#c46a32": "brewstew: rooibos and spiced apple in a beaker, 2.16 on the glaze. It carries no word.",
    "#e6a2a8": "brewstew: rose tea, a little pot by the door and the rug, 1.17 on the glaze and 8.81 on the floor. It carries no word.",
    "#a08670": "brewstew: mushroom soup, and the buckwheat loaf's crumb, 1.92 on the glaze. It carries no word.",
    "#e39b3e": "brewstew: roast squash in a bowl, 1.30 on the glaze. It carries no word.",
    "#e2dcaf": "brewstew: leek and potato in a bowl, 1.28 on the glaze. It carries no word.",
    "#8ebf5b": "brewstew: pea and mint in a bowl, 1.21 on the glaze. It carries no word.",
    "#d2663a": "brewstew: red lentil and white bean stew in a bowl, 2.06 on the glaze. It carries no word.",
    "#a8744a": "brewstew: the root stew, and the walnut loaf's crumb, 2.24 on the glaze. It carries no word.",
    "#f0e6cc": "brewstew: a swirl of oat cream on a soup, and bunny tails by the door, 1.44 on the glaze. It carries no word.",
    "#be874f": "brewstew: a loaf's crust, 1.81 on the board. It carries no word.",
    "#f1e0c0": "brewstew: a loaf's crumb and a dumpling, 1.32 on the board. It carries no word.",
    "#7c5337": "brewstew: rye's crust and a pine cone, 3.90 on the board. It carries no word.",
    "#a08acd": "brewstew: lavender and thistle by the door and in the herbs on the beam, 5.38 on the heather. It carries no word.",
    "#d9c68c": "brewstew: oat grass, catkins and the herbs' string, 9.53 on the heather. It carries no word.",
    "#c885b8": "brewstew: heather and statice by the door, a stool's cushion and the rug's edge, 5.76 on the heather. It carries no word.",
    "#c9cbc4": "notebook: the dot grid, 1.57 on the paper. A layer behind the words, drawn on the "
               "body's ::before so check-contrast-live.py measures every word against the flat paper; "
               "a dot carries no word.",
    "#b9d3b3": "notebook: sage washi tape across the top of a card, and a ribbon marker in the "
               "drawing, 1.54 on the paper. It carries no word.",
    "#f1c6c0": "notebook: blush washi tape across a card, and the other ribbon marker, 1.48 on the "
               "paper. It carries no word.",
    "#e2ebf8": "notebook: the window's patch at dawn in the drawing of the day, 1.31 on the page in "
               "shade and 1.15 on the paper. Light, drawn; no word stands on it.",
    "#fbf1cf": "notebook: the window's patch in the morning, 1.39 on the page in shade. Light, drawn; "
               "no word stands on it.",
    "#fffdf5": "notebook: the window's patch at noon, 1.54 on the page in shade. Light, drawn; no "
               "word stands on it.",
    "#fce2b8": "notebook: the window's patch in the afternoon, 1.25 on the page in shade. Light, "
               "drawn; no word stands on it.",
    "#f8d5c8": "notebook: the window's patch at dusk, 1.15 on the page in shade. Light, drawn; no "
               "word stands on it.",
    "#23605a": "fridge: a magnet's edge and shadow, 2.89 on the enamel and 6.84 on the magnet, "
               "and the seam under the freezer door. It carries no word; it is what lifts a "
               "white magnet (2.37 on the enamel) off the door, the way it does on a real one.",
    "#dce3e2": "fridge: the chrome handles, 1.93 on the enamel, with the magnet's edge colour "
               "round them on the share card. They carry no word.",
    "#8a5b36": "plural mural: the chalkboard's wooden frame, 2.12 on the road and 2.33 on the "
               "slate. It carries no word. It is also what separates the board from the road, "
               "because the slate itself is 1.10 against the tarmac, and a board is not a control.",
    "#9ccbea": "community library: the sky in the windows, 1.52 on the plaster, and the panes "
               "in the street door's awning. It carries no word; what matters is that it is sky.",
    "#7a4e26": "community library: the shelving, the desk and the dashed edge of the gap in the "
               "stacks, 6.25 on the plaster. It carries no word: the collections on the desk are "
               "on white cards, each with a margin of card round its link.",
    "#6e55a8": "l-space: the shelves, drawn as the lines of a grid bending into the well, 3.07 on "
               "the violet. Nothing is set on them.",
    "#0d0222": "l-space: the bottom of the well, 1.10 against the violet, where the shelves bend "
               "out of sight. A gradient in the drawing; no word is ever over it.",
    "#c4561d": "oook: the turtle and the edge of the Disc in the drawing, 3.22 on the rust. It "
               "carries no word.",
    "#8a3a12": "oook: the lines on the turtle's shell, 1.85 on the rust and drawn over the "
               "turtle rather than on the ground. It carries no word.",
    "#fff2b8": "oook: the Disc's small sun and the peak of the mountain at the Hub, 12.78 on the "
               "rust. It carries no word.",
    "#e6cfa8": "plural mural: the wall's own sunlit concrete round the edge of whatever is "
               "painted, 8.08 on the road. Nothing is set on it; the stage stands on it and "
               "the lamppost's shadow falls across it.",
    "#9c7f63": "plural mural: the capping along the top of the wall and its drainpipe, 3.28 on "
               "the road and 2.46 on the render, and the capping over the street door. It "
               "carries no word.",
    "#f2b880": "plural mural: the strip of evening sky over the wall, 6.96 on the road. It "
               "carries no word; the sun it stands for is behind you.",
    "#d8412f": "now playing: the red screen, 3.78 on the stock. It prints the disc in the "
               "ornament, the rule over every room on the bill, the underline on a link and "
               "the slipped edge on the display type, and carries no word: every word is "
               "printed on both screens, in --np-both at 14.63.",
    "#2e5647": "now playing: the lit side of the column's painted iron, 2.20 on the night. "
               "It carries no word, and on the job marker it is the brush's ferrule and the "
               "kerb line, detail rather than the shape a marker is found by.",
    "#1e3a31": "now playing: the column's painted iron where it turns away from the windows, "
               "1.48 on the night. It shows only as the bands either side of the sheet and "
               "the cap on top, and carries nothing.",
    "#d9483e": "faery yurt: the toadstools round Helen's stove and hollow stump, her ask of "
               "2026-10-16, 3.99 on the canvas and spotted in --tallow. Drawing only; it "
               "carries no word.",
    "#4e3482": "faery yurt: Helen's moon stone on her windowledge, her ask of 2026-10-16, "
               "1.73 on the canvas, so the stone is outlined in --moonstone-2 (5.00 on the "
               "canvas) and glittered in --candle and --tallow. Drawing only; it carries no word.",
    "#9a7cd0": "faery yurt: the moon stone's outline and the purple flowers pressed into "
               "Helen's moon spoon, 2026-10-16, 5.00 on the canvas and 4.03 on the sill's "
               "timber. Drawing only; it carries no word.",
    "#d3cbbd": "bough house: the grain along every plank, the lower edge of a card and the far "
               "trunks of the grove, 1.30 on the planks and 1.40 on the sky; it carries no word.",
    "#d9952b": "bough house: the gold leaves, the low sun on the trunk's west side, the window "
               "and the lit edge under every card, 2.03 on the sky; it carries no word there, "
               "and where it does, PRESS PLAY on the record's plate, it is held as a pair above.",
    "#c2631b": "bough house: the amber leaves and the shingle lines on the roof, 3.29 on the sky; "
               "it carries no word.",
    "#5e6b2e": "bough house: the last green leaves, 4.64 on the sky; it carries no word.",
    "#3b1a5c": "aerial arbour: the canvas's purple stripes in the drawing, 1.34 on the night; it "
               "carries no word, and nothing is ever set on a stripe.",
    "#123f48": "aerial arbour: the canvas's teal stripes, 1.65 on the night; it carries no word.",
    "#5e1745": "aerial arbour: the canvas's dark pink stripes, 1.52 on the night; it carries no word.",
    "#b0246e": "aerial arbour: the dark pink silk, the hoop's tape, the hammock, a beanbag and the "
               "pink scallops of the valance on every card, 2.61 on a card; it carries no word.",
    "#1e8c8a": "aerial arbour: the teal silk, a beanbag, the leaves on the birch and the teal "
               "scallops of the valance, 4.07 on a card; it carries no word.",
    "#4b2a6e": "aerial arbour: the purple beanbag, 1.67 on the night, edged in the night itself; "
               "it carries no word.",
    "#22102f": "aerial arbour: the round rug on the floor, 1.07 on the night, ringed in the "
               "pink silk's colour; it carries no word.",
    "#e9e6ef": "aerial arbour: the silver birch's bark, 15.35 on the night; it carries no word.",
    "#2b1e36": "aerial arbour: the dark marks across the birch's bark and its outline, 12.69 on "
               "the bark; it carries no word.",
    "#f4f1ff": "aerial arbour: the fairy lights, one string down every seam, 17.01 on the night "
               "and steady at every setting; they carry no word.",
    "#c9c3da": "aerial arbour: the hoop, the aerial pole, the tightrope, the wall's poles and "
               "the rope along the top of every card, 9.67 on a card; it carries no word.",
    "#9a93ae": "aerial arbour: the ropes, the rope ladder and the hammock's ties, 6.45 on the "
               "night; it carries no word.",
    "#8dc456": "luis's burrow: --lbw-wood, the near leaves of the wood through the mouth, 7.75 on the dim; it carries no word.",
    "#4f8a33": "luis's burrow: --lbw-wood-2, the far leaves of the wood through the mouth and the ground there, 3.83 on the dim; it carries no word.",
    "#f3e7a2": "luis's burrow: --lbw-sun, the daylight in the mouth and the pale wedge of it on the floor, 12.79 on the dim; it carries no word.",
    "#28331f": "luis's burrow: --lbw-wall, the cave's wall, 1.21 on the dim; it carries no word.",
    "#3a4526": "luis's burrow: --lbw-root, the roots through the ceiling, the trunks in the wood and the mouth's rim, 1.57 on the dim; it carries no word.",
    "#3f5a2a": "luis's burrow: --lbw-felt, the moss, the green blanket and cushion, the telly's case, its frame and a clip's border, 2.07 on the dim; it carries no word.",
    "#e2672a": "luis's burrow: --lbw-blanket, the orange blanket over the floor, 4.74 on the dim; it carries no word.",
    "#e57b33": "luis's burrow: --lbw-fox, the fox, edged in the fluff colour because it is 1.16 on the blanket it sleeps on, 5.50 on the dim; it carries no word.",
    "#f3e9d6": "luis's burrow: --lbw-fluff, the rabbits, the owl's face, the fox's tail tip and every animal's outline, 13.31 on the dim; it carries no word.",
    "#9aa389": "luis's burrow: --lbw-owl, the owl, the rabbits' outlines and the telly's aerials, 6.08 on the dim; it carries no word.",
    "#2e4a33": "luis's burrow: --lbw-glass, the telly's glass in the drawing, 1.64 on the dim; it carries no word.",
    "#e2d8c8": "cavendish primary classroom: --cpc-plaster, the drawn back wall, and the edge of every sheet, 1.14 on the wall; it carries no word.",
    "#f2eee6": "cavendish primary classroom: --cpc-ceiling, the ceiling, the lamps while they are off, the sheets on the pinboard and the control plate, 1.07 on the wall; it carries no word.",
    "#c9a27a": "cavendish primary classroom: --cpc-cork, the cork floor, 1.90 on the wall; it carries no word.",
    "#b48a62": "cavendish primary classroom: --cpc-cork-2, the floor's seams, 2.51 on the wall; it carries no word.",
    "#d7bc92": "cavendish primary classroom: --cpc-birch, the door frames, the shelf, the tables and the desk top, 1.47 on the wall; it carries no word.",
    "#b08a5c": "cavendish primary classroom: --cpc-birch-2, the furniture's edges, the fence, the drawing's frame and the settings' edge, 2.55 on the wall; it carries no word.",
    "#8fafb8": "cavendish primary classroom: --cpc-felt, the pinboard, the blinds, the watering hole's tab and cushions, 1.88 on the wall; it carries no word.",
    "#d9a94f": "cavendish primary classroom: --cpc-ochre, the campfire rug, its tab and the blocks, 1.74 on the wall; it carries no word.",
    "#c88b76": "cavendish primary classroom: --cpc-clay, the library's tab, the instructions box, the sail and cushions, 2.28 on the wall; it carries no word.",
    "#5b3a6b": "cavendish primary classroom: --cpc-plum, the cave's cloth, its tab and a set of ear defenders, 7.48 on the wall; it carries no word.",
    "#6e8f5a": "cavendish primary classroom: --cpc-leaf, the tree, the habitat's tab and a book, 2.95 on the wall; it carries no word.",
    "#a5c08a": "cavendish primary classroom: --cpc-grass, the garden's grass, 1.61 on the wall; it carries no word.",
    "#dce8eb": "cavendish primary classroom: --cpc-sky, the sky through the doors, 1.01 on the wall; it carries no word.",
    "#b8c9cf": "cavendish primary classroom: --cpc-glass, the blinds' slats, 1.38 on the wall; it carries no word.",
    "#3b4447": "cavendish primary classroom: --cpc-screen, the panel, the headphones and the loose parts tray, 8.05 on the wall; it carries no word.",
    "#9fa7a8": "cavendish primary classroom: --cpc-steel, the stands, the lamps' rims and the fan, 1.98 on the wall; it carries no word.",
    "#f4d9a2": "cavendish primary classroom: --cpc-lamp, a lamp lit, and the cave's lights on, 1.11 on the wall; it carries no word.",
    "#2a2735": "cavendish primary classroom: --cpc-dusk, the room with its lamps turned down, laid over the drawing at a quarter at most, 11.76 on the wall; it carries no word.",
    "#9c4f3b": "new partington power's house: --bkh-brick, the house's wall, the knee wall and the course of brick along the top of every card, 2.17 on the shade, 3.04 on the mortar between; it carries no word.",
    "#7a3b2d": "new partington power's house: --bkh-brick-2, the darker bricks among them and the doormat, 1.51 on the shade; it carries no word.",
    "#c9b9a2": "new partington power's house: --bkh-mortar, the mortar, the back fence, the tools' steel and the soldering iron's stand, and the job marker's screw, 6.61 on the shade; it carries no word.",
    "#8e6c4a": "new partington power's house: --bkh-wood, the chairs, the little table, the door-bench, the sawhorses, the pegboard and the stool, 2.66 on the shade and 1.69 on the boards; it carries no word.",
    "#e8dfcc": "new partington power's house: --bkh-post, the porch's posts, rail and beam, the door frame and the screw's head on the job marker, 9.58 on the shade; it carries no word.",
    "#4b524a": "new partington power's house: --bkh-floor, the painted porch boards and the porch roof's underside, 1.57 on the shade; it carries no word.",
    "#2a2f33": "new partington power's house: --bkh-crt, the old television's case, the VCR, the tapes and the extension lead, 1.07 on the shade and 2.83 on the bench; it carries no word.",
    "#7fa0a8": "new partington power's house: --bkh-glass, the old television's screen, switched off, 4.53 on the shade; it carries no word.",
    "#dce9f3": "new partington power's house: --bkh-far-sky, the sky over the farm through the screen, 10.27 on the shade; it carries no word.",
    "#cce0b8": "new partington power's house: --bkh-far-green, the farm's green fields through the screen, 9.02 on the shade; it carries no word.",
    "#eedfb6": "new partington power's house: --bkh-far-wheat, the farm's pale fields through the screen and the tape measure, 9.59 on the shade; it carries no word.",
    "#a9c4a0": "new partington power's house: --bkh-far-hedge, the hedges, the trees and the corn through the screen, 6.70 on the shade; it carries no word.",
    "#b9475f": "scalable feast ballroom: --sfb-rose, the striped cabana's cloth and a valance of scallops along its card, 4.33 on the hall; it carries no word.",
    "#2e7c79": "scalable feast ballroom: --sfb-teal, the round pavilion's silk and its card's valance, 4.18 on the hall; it carries no word.",
    "#6d3a79": "scalable feast ballroom: --sfb-plum, the four-poster's velvet and its card's valance, 7.06 on the hall; it carries no word.",
    "#d99a2a": "scalable feast ballroom: --sfb-saffron, the bell tent's canvas and its card's valance, 2.08 on the hall; it carries no word.",
    "#6e8b5b": "scalable feast ballroom: --sfb-sage, the sail's linen and its card's valance, 3.25 on the hall; it carries no word.",
    "#4766a8": "scalable feast ballroom: --sfb-blue, the hangings under the crown and their card's valance, 4.79 on the hall; it carries no word.",
    "#c9a043": "scalable feast ballroom: --sfb-gilt, the gilt on every frame, coffer, pilaster, chain and post, 2.08 on the hall; it carries no word.",
    "#e9cf86": "scalable feast ballroom: --sfb-gilt-hi, the light on the gilt, 1.30 on the hall; it carries no word.",
    "#8c6a22": "scalable feast ballroom: --sfb-gilt-dark, the gilt's shadowed edges and the fine line inside every plaque, 4.26 on the hall; it carries no word.",
    "#fff9ea": "scalable feast ballroom: --sfb-crystal, the chandeliers' globes, beads and drops and the job marker's drop, 1.12 on the hall, always edged in --sfb-glass-edge or --sfb-gilt-ink; it carries no word.",
    "#9fb2b4": "scalable feast ballroom: --sfb-glass-edge, the edge of every crystal, 1.88 on the hall; it carries no word.",
    "#fffcf3": "scalable feast ballroom: --sfb-glint, the glints on the gilt and the crystal that brighten and fade at MAX GLITTER, 1.15 on the hall; it carries no word.",
    "#cfdad6": "scalable feast ballroom: --sfb-glass, the tall mirrors, 1.22 on the hall; it carries no word.",
    "#b9d2dd": "scalable feast ballroom: --sfb-sky, the sky painted in the ceiling, 1.34 on the hall; it carries no word.",
    "#f6f2e6": "scalable feast ballroom: --sfb-cloud, the clouds in the painted sky, 1.05 on the hall; it carries no word.",
    "#efe1c3": "scalable feast ballroom: --sfb-ceiling, the coffers of the ceiling, 1.09 on the hall; it carries no word.",
    "#eadfc6": "scalable feast ballroom: --sfb-panel, the cove, the wainscot and the pilasters, 1.13 on the hall; it carries no word.",
    "#e4d7ba": "scalable feast ballroom: --sfb-wall, the wall the height runs down, behind every plaque, 1.21 on the hall; it carries no word.",
    "#c38b4c": "scalable feast ballroom: --sfb-oak, the parquet, 2.51 on the hall; it carries no word.",
    "#a06c35": "scalable feast ballroom: --sfb-oak-2, the parquet's darker blocks and joints, 3.81 on the hall; it carries no word.",
    "#dcae72": "scalable feast ballroom: --sfb-oak-3, the parquet's lighter blocks, 1.73 on the hall; it carries no word.",
    "#7e2f4a": "scalable feast ballroom: --sfb-velvet, every sofa, chair, settee and chaise, 7.47 on the hall; it carries no word.",
    "#b85a72": "scalable feast ballroom: --sfb-plush, their seats and footstools, 3.77 on the hall; it carries no word.",
    "#fbf3e3": "scalable feast ballroom: --sfb-cream, the cushions, the cabana's cream stripes and the long table's cloth, 1.06 on the hall; it carries no word.",
    "#9b3b3b": "scalable feast ballroom: --sfb-rug, every rug, and the rug along the foot of a living room's card, 5.80 on the hall; it carries no word.",
    "#d7b26a": "scalable feast ballroom: --sfb-rug-2, the border of every rug, 1.71 on the hall; it carries no word.",
    "#f07ac0": "campgrounds: --camp-through, the Aerial Arbour's canvas lit from inside, every "
               "other stripe on its sign, 6.99 on the dusk. It carries no word.",
    "#f7c08e": "campgrounds: --camp-breath, Luis's Burrow's warm breath rising lit out of its mouth on its sign, 10.92 on the dusk. It carries no word.",
    "#1c1917": "bough house: Ben, a tiny black dog, 13.97 on the sky, edged in the planks' own "
               "colour so he is not lost against the bark; he carries no word.",
    "#fff1dc": "fantasy fancy dress: the light at the back of the shop, 16.20 on the dark, "
               "seen only through the sheers in the drawing, and it carries no word: nothing in "
               "this room stands in the light.",
    "#9fe3c6": "fantasy fancy dress: the mint sheer, 12.26 on the dark, drawn at a third of "
               "its strength over the light, and the rim of the stock on the rail. It carries "
               "no word.",
    "#bba6f7": "fantasy fancy dress: the lilac sheer, 8.51 on the dark, drawn at a third of "
               "its strength, and the rim of the beads on the rail. It carries no word.",
    "#0c0a19": "fantasy fancy dress: the stock on the rail, dark against the light at 1.09 on "
               "the dark and carried by its rim of sheer colour, and the frame round the "
               "bodymind. It carries no word.",
    "#5a5460": "chimera obscura: an unpicked choice's edge, the bench's box edges and the animal "
               "pickers' borders, 2.65 on the black and 2.41 on the box, beside words in --chm-text "
               "at 14.3; a picked choice's edge is --chm-link at 11.01. It carries no word.",
    "#bdb6aa": "chimera obscura: where the table's light falls off at its edge, 9.63 on the black. It "
               "is a gradient under the drawing and carries no word.",
    "#a57e45": "chimera obscura: the lens's brass housing in the drawing, the rule beside the quote, "
               "the street door's frame and the rim of the job marker's lens cap, 5.23 on the black. "
               "It carries no word.",
    "#2b2830": "chimera obscura: the table's pedestal and rim, and the ceiling's edge, in the drawing, "
               "1.34 on the black. It carries no word.",
    "#3a3640": "chimera obscura: the rail round the table in the drawing, 1.64 on the black. It carries "
               "no word.",
    "#fefcf5": "the source: the rim of every pool, the brightest stone, in the drawing and round each "
               "pool on the page, 1.13 on the stone and 1.40 on the water: a rim is carried by the hard "
               "shadow under it, not by its own edge. It carries no word.",
    "#e6ddcb": "the source: the stone face below every rim in the drawing, and the hill behind it, "
               "1.18 on the stone. It carries no word.",
    "#c9bca3": "the source: the hard shadow under every rim, in the drawing and under each pool on the "
               "page, the drips down the stone faces, and the marker's floor, 1.63 on the stone and 1.39 "
               "on a stone face. It carries no word.",
    "#cfe3ea": "the source: the sky over the hill in the drawing, 1.16 on the stone: the stone is "
               "brighter than the sky, which is the room's light. It carries no word.",
    "#5bb3ae": "the source: the deep water in every pool and the spring in the drawing, 1.73 on the "
               "milky water. It carries no word.",
    "#c0703a": "the source: the rust streaks down the stone faces in the drawing, 2.77 on a face. The "
               "marker's drips use --src-rust instead, which is measured as text. It carries no word.",
    "#eeebe3": "show your work: the street side of the drawing, the siding round the opening and the "
               "driveway in the day, 2.11 against the concrete lines on it. It carries no word.",
    "#a7a398": "show your work: the concrete floor where the day lands on it in the drawing, the siding's "
               "lines, 4.27 on the inside walls. It carries no word.",
    "#3a3e44": "show your work: the garage's back wall and the far end of the floor in the drawing, 1.52 on "
               "the shade, which is how a wall out of the day looks. It carries no word.",
    "#d7d8d3": "show your work: the door's panels rolled up under the header, in the drawing and on the street "
               "door's awning, and the bench top, 7.50 on the wall. It carries no word.",
    "#6f757c": "show your work: the tools, the bench's apron and legs, the door's tracks, seams and handle, "
               "and the side walls by the door, 2.31 on the wall and 3.25 on the door. It carries no word.",
    "#e07a3c": "show your work: the outline painted round every tool on the shadow board, 3.59 on the wall, "
               "which is what shows where each tool goes and that one is out. It carries no word.",
    "#ff4130": "breaker breaker: the red lamps on the back of every rig in the drawing, the radio's readout, "
               "the red lamps on the street door's awning, the last lamp under every heading and the dotted "
               "edge round Convoy, 5.56 on the night. They are lamps, and carry no word.",
    "#4f8ecb": "coping: the clear sky in the eye in the drawing and on the street door's awning, the "
               "windows of two doors, and the rule beside every quotation, 3.07 on the floor and 3.46 on a "
               "slip, which is what marks a quotation as one beside its words. It carries no word.",
    "#2f6fb0": "coping: the sky straight up at the top of the drawing, the deep end of the sky's gradient, "
               "5.22 against the cloud tops. It carries no word.",
    "#dce3e9": "coping: the body of the cloud wall in the drawing, every door's frame and panels, and the "
               "street door's awning, 2.67 on the sky and 1.15 on the floor, carried by --cop-ink round every "
               "door at 11.95. It carries no word.",
    "#a8b3be": "coping: the cloud wall's towers further down in the drawing and at the edges of a wide window, "
               "the planks and slats on the "
               "doors, the padded door's lattice, and the cope map's branches, 1.89 on the floor and 2.13 on "
               "a slip: a hairline that shows which answer is whose. It carries no word.",
    "#5f6b78": "coping: the foot of the cloud wall in the drawing, where the rain starts, and the same foot at "
               "the edges of a wide window, 2.55 against the towers above it. It carries no word.",
    "#27313c": "coping: the storm at the very foot of the wall in the drawing, the storm at both edges of a "
               "wide window, and the street door's awning and border, 11.72 against the floor beside it. It "
               "stands beside the words and never under them, and carries no word.",
    "#7e8a97": "coping: the rain slanting out of the storm at the foot of the cloud wall in the drawing, "
               "3.75 on the storm, which is how rain looks. It carries no word.",
    "#c9d1d7": "coping: the floor of the eye out of the sun in the drawing, and the shadow straight under "
               "every door, 1.37 on the floor, which is how a shadow at noon looks. It carries no word.",
    "#f1b53a": "coping: the sun on the top edge of everything, every heading's line, every slip's and every "
               "door's top, the star on one door and the marker's packet top, 1.63 on the floor and 8.41 "
               "against --cop-ink. It is light landing, and carries no word.",
    "#383a5b": "pets: the far wall in the drawing and behind every flap, 1.25 against the dusk beside the "
               "picture, which is how a wall looks at the end of the day. It carries no word.",
    "#1e1f34": "pets: the skirting board, the window's frame and sill, the flaps' frames and the floorboards' "
               "joins in the drawing, and the foot of the street door, 1.48 on the wall, carried by "
               "--pts-night along its top. At the right edge of a wide window it is the room going dark, "
               "beside the words and never under them. It carries no word.",
    "#403a56": "pets: the floorboards in the drawing and under every flap, and the floor at the left edge of a "
               "wide window, 1.27 against the dusk, a floor at dusk. It carries no word.",
    "#533f5b": "pets: the rug the animals are asleep on in the drawing, 1.14 on the boards, carried by "
               "--pts-night round its edge at 1.91 and a ring of --pts-flap inside it. It carries no word.",
    "#6e6a8c": "pets: what is left of the light lying on the floor in the drawing and on every flap's floor, "
               "the rabbit, the hinge bars, the sill's top, the edge of every slip at 2.66 on the dusk and "
               "2.27 on a slip, and the window light at the left edge of a wide window. It carries no word.",
    "#8ea2cf": "pets: the sky in the window, a flap's little windows and a lens, and the rule beside every "
               "quotation, 5.32 on the dusk, which is what marks a quotation as one. It carries no word.",
    "#56679c": "pets: the sky at the top of the window in the drawing, the ball on the Run's flap and the "
               "street door's awning, 2.15 against the paler sky below it. It carries no word.",
    "#e9b983": "pets: the last of the light, low in the window and down the window side of everything, every "
               "heading's bar, every slip's and every flap's left edge, 7.60 on the dusk and 6.50 on a slip. "
               "It is light landing, and carries no word.",
    "#14152a": "pets: every outline in the drawing, the trees outside the window, the inside of a mouse hole, a "
               "lens's ring and the street door's edge, 5.27 against the dog and 5.85 against the cat. It "
               "carries no word.",
    "#5e6286": "pets: every flap and the lamp, which is off, 1.85 on the wall and 2.74 in its frame, carried "
               "by --pts-night round each. It carries no word.",
    "#a68567": "pets: the dog asleep on the rug in the drawing, 2.77 on the rug and 5.27 against the outline "
               "round it. It carries no word, and nobody in particular.",
    "#c08758": "pets: the cat curled up beside the dog in the drawing, 3.07 on the rug and 5.85 against the "
               "outline round it. It carries no word, and nobody in particular.",
    "#d9cdb2": "volunteers: the room's wall behind the loom in the drawing and the window's bars, 1.27 against "
               "the linen beside the picture and 1.12 against the window's sky, carried by the loom's wood round "
               "it at 4.32. It carries no word.",
    "#7a5235": "volunteers: the loom, its beams and the shuttle in the drawing, and the ends of the job marker's "
               "bobbin, 5.47 on the linen and 4.32 on the wall. It carries no word.",
    "#3b2a21": "volunteers: every outline, the knots between the bands, and the edge of every slip, the loom and "
               "the street door, 10.98 on the linen. It carries no word.",
    "#c9dce6": "volunteers: the sky at the top of the window behind the loom, 1.12 against the wall round it, "
               "carried by the loom's wood. It carries no word.",
    "#fbf8f0": "volunteers: the daylight low in the window, coming between the bare warp threads and lying "
               "level across the top of the cloth, 1.33 against the sky above it. It is light landing, and "
               "carries no word.",
    "#a08f70": "volunteers: the bare warp threads against the window, 2.97 on the daylight and 2.23 on the sky, "
               "and the thread on the shuttle's bobbin. It carries no word.",
    "#e9dfc6": "volunteers: the undyed warp where it crosses each band of weft, and the warp stripe on every "
               "heading's band, every dye's strip and the street door's awning, 1.54 against the weld, its "
               "palest band, and 8.12 against the indigo. It carries no word.",
    "#b4443a": "volunteers: the madder band of weft in the drawing, on a heading's band and a slip's strip, "
               "4.41 on the linen. It carries no word.",
    "#d8b13c": "volunteers: the weld band of weft, on a slip's strip and the street door's awning, 1.64 on "
               "the linen, carried by --vol-knot round every strip at 6.68. It carries no word.",
    "#46699a": "volunteers: the woad band of weft, a heading's band and the rule beside every quotation, 4.51 "
               "on the linen, which is what marks a quotation as one. It carries no word.",
    "#7b5539": "volunteers: the walnut band of weft, on a heading's band and a slip's strip, 5.28 on the "
               "linen. It carries no word.",
    "#a33a6b": "volunteers: the cochineal band of weft, on a heading's band and a slip's strip, 5.01 on the "
               "linen. It carries no word.",
    "#7f8e50": "volunteers: the lichen band of weft, on a heading's band and a slip's strip, 2.87 on the "
               "linen, carried by --vol-knot round every strip at 3.83. It carries no word.",
    "#5c3f74": "volunteers: the logwood band of weft, on a heading's band and a slip's strip, 6.99 on the "
               "linen. It carries no word.",
    "#cb7f38": "volunteers: the onion-skin band of weft, on a heading's band and a slip's strip, 2.55 on the "
               "linen, carried by --vol-knot round every strip at 4.31. It carries no word.",
    "#2e3b6a": "volunteers: the indigo band of weft, on a heading's band and a slip's strip, 8.66 on the "
               "linen. It carries no word.",
    "#a9bdd0": "loo with a view: the night sky that stays light, through the glass wall in the drawing and on the street door's awning, 6.72 on the shade beside the picture. It carries no word.",
    "#f6d7a2": "loo with a view: the sky low round the midnight sun in the drawing and the door's awning, 1.39 against the sky above it. It carries no word.",
    "#fff3d8": "loo with a view: the sun sitting on the horizon in the drawing and the door's awning, 1.75 against the sky. It carries no word.",
    "#3a4653": "loo with a view: the mountains either side of the fjord in the drawing, 4.99 against the sky, with --lwv-rim along their ridges at 6.95 against the low sky. It carries no word.",
    "#2f4a58": "loo with a view: the fjord under the sun in the drawing and the door's awning, 4.85 against the sky. It carries no word.",
    "#f8dfa8": "loo with a view: the sun's road across the water and its light lying on the floor toward you, in the drawing only, 9.96 on the shade. It is light landing, and carries no word.",
    "#4a545e": "loo with a view: the board-marked concrete walls and floor in the drawing, 1.68 on the shade beside the picture, carried by the drawing's own outline. It carries no word.",
    "#7a3f24": "loo with a view: the rusted steel between the panes in the drawing and under the door's awning, 4.24 against the sky and 6.28 against the light on the floor, with gold down both its edges. It carries no word.",
    "#8c6b4a": "loo with a view: the larch wall of stalls, the basins' counter and the bench in the drawing, 2.67 on the shade and 3.73 against the light on the floor, each with gold along its top. It carries no word.",
    "#151b22": "loo with a view: every outline, the ceiling over the glass and the long shadows on the floor in the drawing, the edge of every panel and the job marker's towel, 8.98 against the sky. It carries no word.",
    "#3a3340": "the quiet stall: --qst-shade, the stall doors and the cove's lip in the drawing, the felt panels "
               "and the street door's border and awning lip, 1.27 on the felt, every door outlined in --qst-ink. "
               "It carries no word.",
    "#b48a5f": "the quiet stall: --qst-cork, the cork floor and shelf in the drawing and the rule beside every "
               "quotation, 3.08 on the felt. It carries no word.",
    "#7f5d3f": "the quiet stall: --qst-cork-dark, the cork's speckle and the roll's core on the job marker, 1.62 "
               "on the felt and carried by the cork round it. It carries no word.",
    "#7a5e86": "the quiet stall: --qst-blanket, the heavy blanket folded on the bench in the drawing, 1.73 on "
               "the felt and outlined in --qst-ink. It carries no word.",
    "#d69276": "the quiet stall: --qst-busy, the square lamp over a stall in use in the drawing, 3.77 on the "
               "felt; the plate beside it says IN USE in words, so the colour is never the only way to tell.",
    "#c9a9be": "pink pony club: --pony-ball, the mirrorball's darker facets, between its cream ones, 1.94 on "
               "the cream and drawn only on the ball. It carries no word.",
    "#3e8edc": "cel street: --cel-sky, the sky overhead in the street and in the drawing over the name, 3.15 on the page, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#bfe3f7": "cel street: --cel-haze, the sky at the horizon and the haze down the street, 1.24 on the page; behind the canvas while it loads, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#b9cce8": "cel street: --cel-cloud-shade, the underside of a cloud, 2.11 on the sky, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#5c6470": "cel street: --cel-road, the road, 5.48 on the page, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#f3f1ea": "cel street: --cel-paint, the paint on the road, 3.04 on the sky and well clear of the road, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#cbc4b5": "cel street: --cel-walk, the pavement and the ground beyond the buildings, 1.59 on the page, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#e3ded3": "cel street: --cel-kerb, the kerb, the pavement's seams and the balconies, 2.56 on the sky, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#a9a39a": "cel street: --cel-pole, the utility poles and their crossarms, 2.29 on the page and inked round, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#20232c": "cel street: --cel-wire, the wires between the poles, 4.56 on the sky, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#c7cdd6": "cel street: --cel-frame, every metal frame and fitting, a solar panel's frame and a water tank, 2.15 on the sky and inked round, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#3b6ea8": "cel street: --cel-glass, a window, 4.83 on the page, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#ddf0ff": "cel street: --cel-glint, the light in a window and on a solar panel, 2.94 on the sky, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#4fa845": "cel street: --cel-leaf, a street tree's leaves, 2.74 on the page and inked round, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#6e4a33": "cel street: --cel-trunk, a street tree's trunk, 7.15 on the page, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#7fa9c4": "cel street: --cel-hill, the hills in the haze, 2.30 on the page, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#f4f1e8": "cel street: --cel-wall-1, an apartment block's wall, 3.04 on the sky and inked round, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#e9915a": "cel street: --cel-wall-2, an apartment block's wall, 2.22 on the page and inked round, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#9b6b4e": "cel street: --cel-wall-3, an apartment block's wall, 4.18 on the page and inked round, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#d9c9a6": "cel street: --cel-wall-4, an apartment block's wall, 2.10 on the sky and inked round, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#d8343c": "cel street: --cel-sign-red, a road sign's ring and a vending machine, 4.30 on the page, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#2f6fc4": "cel street: --cel-sign-blue, a road sign, a vending machine and the parked car, 4.59 on the page, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#f4c21e": "cel street: --cel-sign-yellow, the bicycle's frame, 2.06 on the sky and inked round, in the canvas or the drawing over the name, aria-hidden. It carries no word.",
    "#2b2a33": "paper street: --ps-road, the road painted on the stage floor, 1.21 on the pavement and 1.13 on "
               "the night, drawn on the canvas, aria-hidden. It carries no word.",
    "#3a3644": "paper street: --ps-pave, the pavement painted on the stage floor, 1.37 on the night, drawn on "
               "the canvas and in the theatre's front, aria-hidden. It carries no word.",
    "#cfc6b2": "paper street: --ps-kerb, the kerb lines either side of the road, 8.35 on the road, on the "
               "canvas, aria-hidden. It carries no word.",
    "#e8dcbf": "paper street: --ps-line, the dashed centre line, 10.41 on the road, on the canvas and in the "
               "theatre's front, aria-hidden. It carries no word.",
    "#8f8370": "paper street: --ps-tab, the fold under every flat that keeps it standing, 3.15 on the "
               "pavement. It carries no word.",
    "#ffedb8": "haunted house: the work lights coming through the seams of the set, round and under its "
               "door, between the boards over its windows and under every heading and every place to look, "
               "15.75 on the ground. It is only ever a hairline, and no word is set in it.",
    "#0d0b10": "haunted house: the dark warehouse round the set and behind the boarded windows in the drawing, "
               "1.07 against the ground, which is how a warehouse looks with the lights off. It carries no word.",
    "#22202a": "haunted house: the warehouse's steel columns and beam in the drawing, 1.22 on the warehouse's "
               "dark. It carries no word.",
    "#1d1c21": "haunted house: the warehouse's concrete floor in the drawing, 1.16 on its dark. It carries no "
               "word.",
    "#2c2434": "haunted house: the painted flats of the house's front in the drawing, 1.31 on the warehouse's "
               "dark, carried by the seams of light round them at 12.82 and the painted trim. It carries no word.",
    "#7d7288": "haunted house: the painted trim on the set, and the edge of every board, switch and place to "
               "look, 4.04 on the ground and 3.60 on a board, over the 3 a control's edge needs. It carries no "
               "word.",
    "#3a2c3e": "haunted house: the door in the drawing, 1.14 against the painted flats, carried by the light "
               "all round its edges. It carries no word.",
    "#5a4733": "haunted house: the boards nailed over the windows in the drawing, 1.69 on the painted flats "
               "and 2.22 on the dark behind them, carried by the light between them. It carries no word.",
    "#3b3740": "haunted house: the gaffer tape over the seams in the drawing, where the light stops, 1.28 on "
               "the flats. It carries no word.",
    "#6b5235": "haunted house: the timber jacks holding up the set in the drawing, 2.69 on the warehouse's "
               "dark. It carries no word.",
    "#3d3542": "haunted house: the painted porch steps in the drawing, 1.67 on the dark. It carries no word.",
    "#b8612a": "haunted house: the pumpkin nobody lit on the porch steps in the drawing, 4.46 on the dark. It "
               "carries no word.",
    "#edb46a": "champuru: the light the sunlit wall throws across the lane, down the side of every card, Ryan's "
               "words and the kitchen's note that faces the wall, 1.64 on the cloth and 1.44 on the shade, and "
               "the chair's lit rail and the cloth's lit side in the lane. It is light landing; it carries no word.",
    "#8f8798": "champuru: every outline, round every card and under every heading, 2.68 on the shade and 3.05 on "
               "the cloth, and every line in the lane. It carries no word.",
    "#fff4dc": "champuru: the whitewashed wall in full sun and the strip of sun at its foot, 5.48 on the sky and "
               "1.60 against the coral stone across from it. It carries no word.",
    "#2d62b3": "champuru: the sky over the lane, and round the drawing, 5.48 against the sunlit wall. It carries "
               "no word.",
    "#2f8e96": "champuru: the sea at the end of the lane, 1.55 under the sky, with a line of the sun along its "
               "horizon. It carries no word.",
    "#3e8c84": "champuru: the door and the shutter on the sunlit wall, 3.63 on the whitewash and outlined. They "
               "carry no word.",
    "#cbc3b3": "champuru: the coral-stone wall in shade, 1.60 against the sunlit wall across the lane and 1.36 "
               "against the paving, the two walls told apart by the eave and the stone's joints. It carries no "
               "word.",
    "#9e9582": "champuru: the joints in the coral stone, 1.70 on the stone. They carry no word.",
    "#b3452e": "champuru: the red-tiled eave, 3.15 on the stone under it, a tomato on a plate, and the tiles on "
               "the street door's awning. It carries no word.",
    "#7e2e1f": "champuru: the grooves between the tiles and the chopsticks, 1.66 on the tiles. They carry no word.",
    "#c42f7e": "champuru: the bougainvillea over the sunlit wall, 4.74 on the whitewash, and the flowers on the "
               "street door's awning. It carries no word; the job marker's flower is --chp-bougain, measured "
               "in PAIRS.",
    "#3d7340": "champuru: the bougainvillea's leaves, 5.16 on the whitewash, and the greens on a plate, 5.64 on "
               "the plate. It carries no word.",
    "#cbc4d1": "champuru: the soft shadows on the paving, falling away from the sunlit wall, and the paving's "
               "joints, 1.32 on the shade. They carry no word.",
    "#6b3a8c": "champuru: the purple sweet potato on a plate, 8.05 on the plate. It carries no word.",
    "#c3b3e6": "comfort station: the aged violet glass of the vault lights, in the hall's ceiling, the door's "
               "awning and along the top of every panel, 6.40 on the iron it is set in and 1.70 on the tile; the "
               "job marker's prism is carried by its outline in --cst-ink. It carries no word.",
    "#34343d": "comfort station: the cast-iron grid the prisms are set in, 10.89 on the tile. It carries no word.",
    "#fffef3": "comfort station: the day at the top of the steps, 1.12 on the tile and 12.16 on the iron round it. "
               "It carries no word.",
    "#c9c5bc": "comfort station: the grout between the tiles, in the drawing and round every panel, 1.52 on the "
               "tile. It carries no word, and no word sits on the tiling.",
    "#a98638": "comfort station: the brass rails, the lift's doors, the taps, the mirror's frame and the plates' "
               "edges, 3.02 on the tile. It carries no word.",
    "#7a5432": "comfort station: the oak stall doors, the towel box and the bench, 5.91 on the tile. It carries "
               "no word.",
    "#ded7ca": "comfort station: the terrazzo floor and the steps, 1.26 on the tile, and the daylight lies on it in "
               "dots of --cst-glow, 1.36. It carries no word.",
    "#8b8378": "comfort station: a chip in the terrazzo, 2.61 on it. It carries no word.",
    "#b39c72": "comfort station: a chip in the terrazzo, 1.85 on it. It carries no word.",
    "#6c7884": "comfort station: a chip in the terrazzo, 3.15 on it. It carries no word.",
    "#dde9ee": "seaside convenience: the hazy sky in the drawing, 6.45 against the iron round it. It carries "
               "no word.",
    "#8db8c2": "seaside convenience: the sea in the drawing, 1.74 under the sky and 1.91 against the page's "
               "haze, told from both by the iron railings in front of it. It carries no word.",
    "#fffffb": "seaside convenience: the glare lying on the sea in the drawing, 2.14 on the water. It carries "
               "no word.",
    "#cfe4d8": "seaside convenience: the glazed tile walls of the pavilion in the drawing, 5.98 against the "
               "iron frame round them. They carry no word.",
    "#a9cdbd": "seaside convenience: the darker band of tile at the foot of the pavilion, the tile joints, and "
               "the street door's plinth, 1.30 on the tile and 1.60 on the cream. They carry no word.",
    "#d7e8ec": "seaside convenience: the glass canopy in the drawing and the street door's awning, 6.33 "
               "against the iron ribs over it. It carries no word.",
    "#c8d6e2": "seaside convenience: the faint blue shadows on the promenade, 1.10 on the paving, faint on "
               "purpose: the light is the haze. They carry no word.",
    "#e8ddbf": "seaside convenience: the promenade's paving in the drawing, 1.59 against the sea beyond the "
               "railings. It carries no word.",
    "#2e7d4f": "seaside convenience: the little lamp over a free cubicle in the drawing, 4.67 on the cream "
               "door under it. The words Free and In use say the same on the page, so the colour is never the "
               "only way to tell.",
    "#b23a2e": "seaside convenience: the little lamp over a cubicle in use in the drawing, 5.49 on the cream "
               "door under it. The words say the same on the page.",
    "#5f8a5c": "sunshine sanctuary: a dragon's belly and its folded wings, 3.06 against its own scales and 2.95 "
               "on the sand. It carries no word.",
    "#dfc994": "sunshine sanctuary: the thicker smoke low down by the wall and the water in a bucket, 1.30 on the "
               "smoky sky. It carries no word.",
    "#f1cb8b": "sunshine sanctuary: the sun, a pale disc the smoke has turned down, 1.38 on the sky and rimmed in "
               "--ssd-flame-2. make-sunshine-sanctuary.py holds it darker than every flame. It carries no word.",
    "#fff4cf": "sunshine sanctuary: the dragons' breaths of flame, the brightest things in the yard, 11.08 against "
               "a dragon's scales and outlined in --ssd-soot wherever they stand on the sky or the sand. They carry "
               "no word.",
    "#f2a23a": "sunshine sanctuary: the hot middle of a flame and the sun's rim, 1.91 inside the flame. It carries "
               "no word.",
    "#6d3a2b": "sunshine sanctuary: the brick wall and the pens, 4.32 on the smoky sky and 6.79 on the sand, and "
               "the rule beside every quotation. It carries no word.",
    "#c2a877": "sunshine sanctuary: the soft shadow round a thing's feet and the ripples in the sand, 1.70 on the "
               "sand, nearly not there on purpose. It carries no word.",
    "#d7ae5e": "sunshine sanctuary: the straw spilling out of a doorway, 1.54 on the sand and outlined in "
               "--ssd-soot at 7.64. It carries no word.",
    "#4b4642": "sunshine sanctuary: the buckets and the open gate, 6.90 on the sand. It carries no word.",
    "#b39563": "sunshine sanctuary: the chimneys over the wall, their smoke and a card's soft shadow, 1.34 on the "
               "smoky sky. It carries no word.",
    "#bba6f0": "widdershins: Star Stuff's violet, also the rule beside every quotation, 8.39 on the night, which "
               "is what marks a quotation as one. It is measured as words in PAIRS too.",
    "#5e596e": "widdershins: every outline, in the city, round every card and figure and under every heading, "
               "2.67 on the night, 2.54 on the night roofs and 3.55 on the lit plaster. It carries no word.",
    "#ffe3a6": "widdershins: the morning's edge across the city and the corner of every card, 8.55 on the night "
               "sky and 1.16 on the morning sky it is the edge of, where the lit roofs carry it. It is light "
               "landing; as a link under the pointer it is measured in PAIRS.",
    "#3a3c57": "widdershins: the city's night sky, 1.68 against the page's night round the picture, carried by the "
               "picture's outline. It is measured as the ground of the compass's words in PAIRS.",
    "#f1d39a": "widdershins: the morning sky past the edge, 3.50 against the lit tiles. It carries no word.",
    "#1c1b25": "widdershins: the roofs at night, 1.59 on the night sky, silhouettes carried by --wds-line round "
               "every one at 2.54, which is how a skyline looks before the morning. It carries no word.",
    "#26242f": "widdershins: the walls of the front row at night, 1.43 on the night sky and outlined like the roofs. "
               "It carries no word.",
    "#a9583d": "widdershins: the tiles past the morning's edge, and the lit corner of every card and the street "
               "door's awning, 3.50 on the morning sky and 3.54 on the page's night. It carries no word.",
    "#d9b78c": "widdershins: the plaster past the morning's edge, 2.68 against the lit tiles and outlined at 3.55. "
               "It carries no word.",
    "#121118": "widdershins: the windows, dark on both sides of the edge because nobody has lit a lamp, 9.92 on the "
               "lit plaster and 1.23 on the night walls. They carry no word.",
    "#3b3a29": "widdershins: the river at night, 1.56 against the page's night, under the picture's outline. It "
               "carries no word.",
    "#4e4c35": "widdershins: the crust on the river at night, 1.32 on the river. It carries no word.",
    "#8a7d4b": "widdershins: the river in the morning, 2.84 against the morning sky and 2.17 against the lit "
               "plaster above it. It carries no word.",
    "#6e6338": "widdershins: the crust on the river in the morning, 1.46 on the lit river. It carries no word.",
    "#c9a24a": "widdershins: the brass bridge, 4.80 on the river at night and 1.71 on it in the morning, where it "
               "is lit from behind. It carries no word.",
    "#454d58": "clacks tower: every outline, round the cabin and between the planks, and the boards on a "
               "shut shutter, 1.98 on the shade, 1.66 on the planked wall and 7.52 on a square of sun. It carries "
               "no word.",
    "#262b33": "clacks tower: the planked wall and the floorboards in the drawing, 1.19 against the shade round "
               "them, carried by the picture's outline; the squares of sun lie on it at 12.51. It carries no word.",
    "#5e6773": "clacks tower: the beams, the bench, the hatch, the ladder's rails and the shutters' frames, 2.48 "
               "on the planked wall and 3.43 against the sky through an open shutter. It carries no word.",
    "#7f95a6": "clacks tower: the next hill, seen through the open shutters, 1.86 on the sky, which is how a "
               "hill looks at noon a long way off. It carries no word.",
    "#4b5866": "clacks tower: the next tower on the next hill, 2.34 on the hill and 4.35 on the sky. It carries "
               "no word.",
    "#ee9cc4": "widdershins: Star Stuff's pink, the dashed box round what does not pass the sieve in its figure, "
               "7.83 on the slab. It carries no word.",
    "#2e2c30": "breaker breaker: the shapes you can just make out in the dark, the mirror, the dash, the "
               "radio, its knobs and the microphone's cord in the drawing, and the screen's frame, 1.40 on the "
               "night, which is how a dash looks at night. It carries no word.",
    "#3f6a8c": "show your work: the backs of the cards nobody has turned over yet, in the box at the end of "
               "the bench, each edged in --syw-card at 5.14, 1.87 on the wall. It carries no word.",
    "#8c96a0": "community care: the rain sky over the roof in the drawing and on the street door's "
               "awning, and the umbrellas' poles under the roof, 5.46 on the paving. It carries no word.",
    "#c9d1d8": "community care: the rain falling on the roof, 1.95 on the sky, which is how rain looks. "
               "It carries no word.",
    "#16141b": "community care: every umbrella's ribs and outline, and the talk's button under the "
               "pointer; the outline is 6.07 on the sky and 3.91 to 7.20 against the umbrellas, which is "
               "what carries one umbrella from the next. It carries no word but the button's, measured.",
    "#e4563f": "community care: the red umbrellas, 1.23 on the sky, carried by their outline at 4.96, and "
               "a heading's hem, 4.46 on the paving. It carries no word.",
    "#8c5fcb": "community care: the purple umbrellas, 1.51 on the sky, carried by their outline at 4.01, "
               "and a heading's hem, 3.61 on the paving. It carries no word.",
    "#74b347": "community care: the green umbrellas, 1.19 on the sky, carried by their outline at 7.20, "
               "and a heading's hem, 6.47 on the paving. It carries no word.",
    "#d9479a": "community care: the pink umbrella, 1.31 on the sky, carried by its outline at 4.62, and a "
               "heading's hem, 4.16 on the paving. It carries no word.",
    "#3d6fdb": "community care: the blue umbrella, 1.55 on the sky, carried by its outline at 3.91, and a "
               "heading's hem, 3.51 on the paving. It carries no word.",
    "#b5591f": "bodymind booth: the floor under the booth in its drawing, 1.85 on the curtain. "
               "It carries no word and is the only thing in the drawing with no ink outline, "
               "because it is a shadow.",
    "#8d959c": "bodymind booth: the booth's steel, its stool and its slots, 1.18 on the curtain "
               "and 2.72 on the enamel, every piece carried by its --bmb-ink outline at 6.88; and "
               "the edge of a choice's pill, 2.72 on its plate, beside words in --bmb-ink at "
               "15.81. It carries no word.",
    "#7a4b2e": "dress-up den: the wooden valet stand, 4.53 on the wall and carried by its "
               "--dd-ink outline at 11.12. It carries no word.",
    "#eef6ff": "dress-up den: the crystal hanging in the window, 1.48 on the wall and carried "
               "by its --dd-ink outline at 11.12. Drawing only.",
    "#e5432f": "dress-up den: band 1 of the spectrum the crystal throws on the wall and the "
               "tomato cloth on the rails, 2.52 on the wall; every garment is carried by its "
               "--dd-ink outline at 11.12. It carries no word: a rainbow on the wall is light,"
               " not a label, and nothing is set on cloth.",
    "#f2a900": "dress-up den: band 2 of the spectrum the crystal throws on the wall and the "
               "marigold cloth on the rails, 1.25 on the wall; every garment is carried by its"
               " --dd-ink outline at 11.12. It carries no word: a rainbow on the wall is "
               "light, not a label, and nothing is set on cloth.",
    "#e8d12a": "dress-up den: band 3 of the spectrum the crystal throws on the wall, 1.04 on "
               "the wall; every garment is carried by its --dd-ink outline at 11.12. It "
               "carries no word: a rainbow on the wall is light, not a label, and nothing is "
               "set on cloth.",
    "#5dbb4a": "dress-up den: band 4 of the spectrum the crystal throws on the wall, 1.50 on "
               "the wall; every garment is carried by its --dd-ink outline at 11.12. It "
               "carries no word: a rainbow on the wall is light, not a label, and nothing is "
               "set on cloth.",
    "#2f8fd8": "dress-up den: band 5 of the spectrum the crystal throws on the wall, 2.16 on "
               "the wall; every garment is carried by its --dd-ink outline at 11.12. It "
               "carries no word: a rainbow on the wall is light, not a label, and nothing is "
               "set on cloth.",
    "#7b3fc4": "dress-up den: band 6 of the spectrum the crystal throws on the wall and the "
               "violet cloth on the rails, 3.89 on the wall; every garment is carried by its "
               "--dd-ink outline at 11.12, and a cloth this dark by its own fill as well. It "
               "carries no word: a rainbow on the wall is light, not a label, and nothing is "
               "set on cloth.",
    "#9bd93a": "dress-up den: the lime cloth on the rails, 1.05 on the wall; every garment is "
               "carried by its --dd-ink outline at 11.12. It carries no word; nothing is set "
               "on cloth.",
    "#2bc4c0": "dress-up den: the turquoise cloth on the rails, 1.33 on the wall; every "
               "garment is carried by its --dd-ink outline at 11.12. It carries no word; "
               "nothing is set on cloth.",
    "#28307a": "dress-up den: the indigo cloth on the rails, 7.26 on the wall; every garment "
               "is carried by its --dd-ink outline at 11.12, and a cloth this dark by its own "
               "fill as well. It carries no word; nothing is set on cloth.",
    "#0f7c7a": "dress-up den: the teal cloth on the rails, 3.11 on the wall; every garment is "
               "carried by its --dd-ink outline at 11.12, and a cloth this dark by its own "
               "fill as well. It carries no word; nothing is set on cloth.",
    "#f6ebd2": "dress-up den: the cream cloth on the rails, 1.36 on the wall; every garment is"
               " carried by its --dd-ink outline at 11.12. It carries no word; nothing is set "
               "on cloth.",
    "#ff3d8b": "dress-up den: the hotpink cloth on the rails, 2.07 on the wall; every garment "
               "is carried by its --dd-ink outline at 11.12. It carries no word; nothing is "
               "set on cloth.",
    "#e8b923": "dress-up den: the gold cloth on the rails, 1.14 on the wall; every garment is "
               "carried by its --dd-ink outline at 11.12. It carries no word; nothing is set "
               "on cloth.",
    "#7ec8f2": "dress-up den: the sky cloth on the rails, 1.14 on the wall; every garment is "
               "carried by its --dd-ink outline at 11.12. It carries no word; nothing is set "
               "on cloth.",
    "#6b1f5c": "dress-up den: the plum cloth on the rails, 6.59 on the wall; every garment is "
               "carried by its --dd-ink outline at 11.12, and a cloth this dark by its own "
               "fill as well. It carries no word; nothing is set on cloth.",
    "#9fe2bf": "dress-up den: the mint cloth on the rails, 1.08 on the wall; every garment is "
               "carried by its --dd-ink outline at 11.12. It carries no word; nothing is set "
               "on cloth.",
    "#ff7f66": "dress-up den: the coral cloth on the rails, 1.54 on the wall; every garment is"
               " carried by its --dd-ink outline at 11.12. It carries no word; nothing is set "
               "on cloth.",
    "#5e7a2e": "dress-up den: the moss cloth on the rails, 3.03 on the wall; every garment is "
               "carried by its --dd-ink outline at 11.12, and a cloth this dark by its own "
               "fill as well. It carries no word; nothing is set on cloth.",
    "#a8481f": "dress-up den: the rust cloth on the rails, 3.61 on the wall; every garment is "
               "carried by its --dd-ink outline at 11.12, and a cloth this dark by its own "
               "fill as well. It carries no word; nothing is set on cloth.",
    "#3e5f8a": "dress-up den: the denim cloth on the rails, 4.06 on the wall; every garment is"
               " carried by its --dd-ink outline at 11.12, and a cloth this dark by its own "
               "fill as well. It carries no word; nothing is set on cloth.",
    "#141414": "dress-up den: the black cloth on the rails, 11.43 on the wall; every garment "
               "is carried by its --dd-ink outline at 11.12, and a cloth this dark by its own "
               "fill as well. It carries no word; nothing is set on cloth.",
    "#c9ccd3": "dress-up den: the silver cloth on the rails, 1.00 on the wall; every garment "
               "is carried by its --dd-ink outline at 11.12. It carries no word; nothing is "
               "set on cloth.",
    "#34343b": "dress-up den: the coal cloth on the rails, 7.66 on the wall; every garment is "
               "carried by its --dd-ink outline at 11.12, and a cloth this dark by its own "
               "fill as well. It carries no word; nothing is set on cloth.",
    "#f07a1a": "dress-up den: the pumpkin cloth on the rails (Halloween, 2026-10-28), 1.74 on the wall; "
               "every garment is carried by its --dd-ink outline at 6.40. It carries no word; nothing "
               "is set on cloth.",
    "#bac5b0": "community: --ctr-hollow, the window bay's depth in the drawing and the inside of every "
               "pigeonhole on the board, 1.22 on the plaster and 1.41 against the ash. Every hole is carried by "
               "its grain edge at 3.65; it carries no word, and the sheet and the plate in it are measured above.",
    "#7e9470": "community: --ctr-wool, the seat's cushion, the throw's stripes, the radio's knobs and the "
               "line under every heading, 2.25 on the plaster and 2.59 on the ash. It says where a part "
               "begins, which the heading's words already say; it carries no word.",
    "#c3ceb6": "community: --ctr-ridge, the far hill in the window, the path over it and the folded throw, "
               "1.37 on the sky. Drawing in an aria-hidden picture the lede describes; it carries no word.",
    "#a9bb93": "community: --ctr-hill, the hill in the window, a cushion and the door's awning, 1.72 on the "
               "sky. Drawing; it carries no word.",
    "#8aa076": "community: --ctr-hill-2, the near slope in the window and the door's awning, 2.38 on the "
               "sky. Drawing; it carries no word.",
    "#5e7556": "community: --ctr-tree, the trees on the hill and the grass on the near slope, 2.46 on the "
               "hill. Drawing; it carries no word.",
    "#4e7a4a": "community: --ctr-leaf, the plant on the sill and the job marker's leaf, 2.78 on the bay and "
               "3.40 on the plaster. The marker's leaf is carried by its --ctr-ink outline at 10.38; it "
               "carries no word.",
    "#b4643e": "community: --ctr-pot, the terracotta pot on the sill, 3.41 on the ash, carried by its grain "
               "outline. Drawing; it carries no word.",
    "#b5562c": "vital: the terracotta of every pot on the shelf, cut open, 2.56 on the wall and 2.95 "
               "against its own soil. Every pot is carried by its --vpl-ink outline at 3.56; it carries no word.",
    "#3a2618": "vital: the soil inside every pot, 7.54 on the wall. It carries no word; what grows in it "
               "is drawn in the food inks with an ink outline, which is the Garden's soil-line rule.",
    "#fffdf6": "vital: the cut face of the bowl in the builder's drawing, 1.06 on the panel, carried by "
               "its --vpl-ink outline at 16.98. Drawing only.",
    "#f7edcf": "vital: the rice ink -- rice, tofu, garlic, the white of a scallion, every root on the "
               "shelf -- 1.08 on the panel and 12.22 on the soil. Carried by its ink outline. Drawing only.",
    "#f2c14a": "vital: the gold ink -- potatoes, polenta, lemons, ginger -- 1.56 on the panel, 1.13 on the "
               "wall and 8.50 on the soil. Carried by its ink outline. Drawing only.",
    "#c99a5e": "vital: the tan ink -- beans, tempeh, pita, the shelf's plank -- 2.35 on the panel, "
               "carried by its ink outline. Drawing only.",
    "#7a4a26": "vital: the brown ink -- lentils, mushrooms, the lemon tree's trunk, a slice of bread's "
               "crust -- 6.87 on the panel. Drawing only.",
    "#3b2427": "vital: the bean ink -- black beans, soy sauce, olives -- 13.26 on the panel and 1.21 "
               "against the ink outline, so it is told apart by its shape. Drawing only.",
    "#3f8f3a": "vital: the green ink -- greens, broccoli, scallions in a bowl -- 3.74 on the panel. "
               "Drawing only; the leaves on the shelf are --vpl-leaf, which is a pair.",
    "#9ccb5a": "vital: the sprout ink -- napa cabbage, snap peas, lime -- 1.75 on the panel and 1.00 on "
               "the wall, carried by its ink outline at 9.14. Drawing only.",
    "#d2432e": "vital: the red ink -- chili, tomato, bell pepper, sriracha, the red potatoes on the "
               "shelf -- 4.25 on the panel and 3.12 on the soil. THE ONLY RED IN THE ROOM and it is "
               "food: nothing the room itself wears is red. Drawing only.",
    "#ec8a2b": "vital: the orange ink -- carrots, kimchi, papaya -- 2.36 on the panel and 5.60 on the "
               "soil, carried by its ink outline. Drawing only.",
    "#7a2c68": "vital: the plum ink -- red onions, blueberries, black salt -- 8.15 on the panel. "
               "Drawing only.",
    "#e9cf72": "vital: the oil ink -- oils, mirin, vinegar -- 1.43 on the panel, a drizzle carried by "
               "its ink edge. Drawing only.",
    "#f4eedf": "vital: rice paper, a wrap in the drawing, 1.07 on the panel, carried by its ink "
               "outline. Drawing only.",
    "#1f2e24": "vital: nori, a wrap in the drawing, 13.20 on the panel. Drawing only.",
    "#2c6553": "map: the fine grid printed on the cutting mat, 1.16 on the mat. It carries nothing.",
    "#4f8c76": "map: the heavy grid printed on the mat, the line the job marker stands on and the "
               "rule over the tags, 2.00 on the mat. It carries nothing.",
    "#fffefa": "map: the lit top face of every piece of card and the lit side of every tent, 1.28 on "
               "the board. It carries no word; the pencil edge carries the building.",
    "#c9c3b5": "map: the shaded side face of every building and tent, 1.36 on the board. It carries no word.",
    "#d93a2b": "map: the red head of a pin -- 2.73 on the yellow tape it is drawn on and 4.13 on a tag at "
               "the mat's edge (1.72 against the mat itself). The words on the tape say what it means, "
               "never the colour.",
    "#211e1b": "collection: the cabinets, one step up from the dark, 1.13 on it. A cabinet carries "
               "no word -- every word is on a label -- and is told from the floor by its outline in "
               "--cc-line and by its label.",
    "#6a6258": "collection: the line every piece of furniture is drawn in, and every cabinet's "
               "outline, 3.12 on the dark and 2.76 on a cabinet. It carries nothing; the "
               "furniture is the house's and is described in words under the drawing.",
    "#dce6f4": "collection: THE DAYLIGHT LAMP over Ryan's pens, paper and ink, 14.85 on the dark. A glow "
               "behind the things in a lit cabinet at under a third of its strength, never a "
               "ground under any word and never laid over a photograph.",
    "#f4d2a8": "collection: THE STRIP LIGHT inside Ryan's perfume cupboard's door, 13.04 on the dark. "
               "Its bar and its glow, behind the things in the cabinet when there are any; never a "
               "ground under any word and never laid over a photograph.",
    "#b3a7bd": "samefood: the rim of every plate and every well in the drawing, the rim of every "
               "plate on the page, and the ring round the dot beside each house rule. 1.77 on the "
               "table and 2.19 on the plate; it carries no word, and the plates are told from the "
               "table by their ring of shade and their colour as well as by the rim.",
    "#d4cbdc": "samefood: the soft ring of shade the overhead light puts round every object on "
               "the table and every plate on the page, 1.21 on the table. It is the light drawing a "
               "gap round each thing; it carries nothing.",
    "#efc75e": "samefood: the popcorn in the drawing, 1.25 on the table and 1.40 on the well, "
               "carried by an --sf-ink-2 outline at 6.97 on the well.",
    "#7c9a45": "samefood: the pesto pasta in the drawing, 2.77 on the well, carried by its "
               "--sf-ink-2 outline.",
    "#c0463b": "samefood: the apple slices in the drawing, 4.35 on the well, with their outline.",
    "#b57a3e": "samefood: the peanut butter in the drawing, 3.13 on the well, with its outline.",
    "#f29b38": "samefood: Helen's cheese in the drawing, 1.91 on the well, carried by its "
               "--sf-ink-2 outline at 3.65 against it.",
    "#b3261e": "samefood: Ronan's ketchup in its own ramekin in the drawing, 5.66 on the "
               "ramekin's well. Ronan asks for red things in a ramekin of their own, and "
               "make-samefood.py holds his food, and nobody else's, to that.",
    "#ebcf93": "samefood: the broth in Ryan's bowl of ramen, 1.31 against the bowl's rim; the "
               "bowl is carried by its --sf-rim edge and ring of shade. Drawing only.",
    "#f7ebc0": "samefood: the noodles in the ramen, 1.27 on the broth, each drawn over an "
               "--sf-ink-2 stroke at 5.32 on the broth, which is what carries it.",
    "#4f8f35": "samefood: the green onion floating in the ramen, 2.61 on the broth. Drawing "
               "only.",
    "#d9a04e": "samefood: Ronan's chicken nuggets in the drawing, 2.00 on the bowl's well, "
               "carried by their --sf-ink-2 outline. Drawing only.",
    "#e6bc77": "samefood: the bread of Chelsea's strawberry Uncrustable in the drawing, its "
               "crimped edge and its sealed middle, 1.54 on the bowl's well, carried by its "
               "--sf-ink-2 outline. Drawing only.",
    "#f1dd9e": "samefood: the rice in Norah's bowl of Knorr Chicken Broccoli Rice in the "
               "drawing, 1.17 on the bowl's well, carried by its --sf-ink-2 outline at 5.97. "
               "Drawing only.",
    "#4e7f32": "samefood: the broccoli florets in Norah's rice in the drawing, 3.54 on the rice "
               "and 4.13 on the bowl's well, with their outline. Drawing only.",
    "#6b4430": "samefood: the coffee in the mug in the drawing, 8.07 on the mug's plate-coloured "
               "rim. Drawing only.",
    "#2a2721": "nothing for sale: the lit middle of the ring in the drawing, and the hairlines "
               "between the rules. 1.27 on the gravel; it carries no word.",
    "#1f1d19": "nothing for sale: the cars' bodies and the cardboard signs in the drawing, 1.12 "
               "on the gravel. Drawing only.",
    "#070706": "nothing for sale: the fan of shadows under every table, one for every car, and the "
               "wheels. 1.07 on the gravel; the shadows are the room's whole picture and carry "
               "no word.",
    "#5a4038": "repeater: the skyglow along the horizon and the hairlines between the rules. "
               "1.91 on the cloud; the ridge stands against it at 2.14, which is the room's whole "
               "picture. It carries no word.",
    "#070606": "repeater: the ridge, the mast and the hut, 1.12 on the cloud overhead. Everything "
               "in the room is a silhouette on purpose; nothing is written on one.",
    "#ff3b30": "repeater: the two steady red lamps on the mast, 5.09 on the cloud. Drawing, "
               "carrying no word, and never blinking.",
    "#2a2e38": "small hours: the diner's wall and the frame round every window, 1.39 on the lot. "
               "It carries no word; the window it frames does.",
    "#3a3f4a": "small hours: the hairlines between the house rules and the kerb under the job "
               "marker, 1.83 on the lot. Paint, carrying no word.",
    "#c7cbd3": "small hours: the chrome -- the roof trim, the window frames' inner line, the stools, "
               "the hairlines on the menu board. 1.48 on the glass, 11.61 on the lot, and nothing is "
               "written in it on either.",
    "#1f8a84": "small hours: the formica counter and the rule beside each quotation. 3.79 on the "
               "glass, under the body bar, so no word is set in it; the heading ink is the darker "
               "--sh-teal.",
    "#b8323c": "small hours: the booth and stool vinyl, seen through the glass. 3.20 on the lot; "
               "drawing, carrying no word. Also the red crayon: see the placemat's crayons below.",
    # THE PLACEMAT'S CRAYONS. Marks a visitor makes on white paper, carrying no
    # word. In the crayon box each is drawn with an --sh-ink outline and named in
    # words beside its own radio button, so no crayon has to stand out from the
    # glass by its colour, and colour is never the only way to tell them apart.
    "#e57a2e": "small hours: the orange crayon, 2.94 on the placemat's paper and 2.66 on the glass. "
               "Outlined in ink and named beside it; carries no word.",
    "#f5c518": "small hours: the yellow crayon, 1.63 on the paper and 1.48 on the glass, which is why "
               "every crayon in the box is outlined in ink. Named beside it; carries no word.",
    "#2e62c9": "small hours: the blue crayon, 5.67 on the paper and 5.14 on the glass. Named beside "
               "it; carries no word.",
    "#7a4aae": "small hours: the purple crayon, 6.14 on the paper and 5.58 on the glass. Named beside "
               "it; carries no word.",
    "#8b5a2b": "small hours: the brown crayon, 5.84 on the paper and 5.30 on the glass. Named beside "
               "it; carries no word.",
    "#3b3842": "dance, punks: the runway's faded markings -- centre line, edges, the horizon "
               "-- and the rule beside each house rule. 1.72 on the tarmac; unlit paint, and "
               "it carries no word.",
    "#1e1b24": "dance, punks: the dancers' own bodies in the crowd, 1.16 on the tarmac. They are "
               "seen by the headset glow round them, which is the room's whole lighting model, "
               "and they carry no word.",
    "#121116": "dance, punks: the runway's surface, 1.05 on the tarmac beside it. Drawing only.",
    "#9a2a3a": "picture house: the curtain's folds either side of the screen, and the edge "
               "of every seat. 1.36 on the velvet; it carries no word.",
    "#ffe3a0": "picture house: the bare bulbs in the sconces and in the street door's awning, "
               "8.26 on the velvet, and the halo round each. Warm on purpose, and never blue. "
               "Drawing, carrying no word.",
    "#c9953c": "picture house: the brass -- the sconces, the stepped frame round each screen, "
               "every hairline, the border of every card and plate, and the floor line under "
               "the job marker. 3.87 on the velvet and 5.25 on the cards, which clears the 3:1 "
               "a control's edge needs under 1.4.11, and under the body bar on the velvet, so "
               "nothing is written in it.",
    "#8e3526": "laughingstock: the lit face of every brick inside the follow spot's pool, and the "
               "courses on the street door's awning. 2.43 on the house and 6.92 under the "
               "spot; it carries no word. RED AND NOT BROWN on purpose -- if it browns, the "
               "room has become The Den with a microphone in it.",
    "#3a1713": "laughingstock: the same brick out of the light, and the shadows of the mic "
               "stand and the stool thrown straight back onto the wall. 1.19 on the house, "
               "2.05 against the lit brick; it carries no word.",
    "#231513": "laughingstock: the mortar joints out of the light, and between the courses on "
               "the street door's awning. 1.07 on the house; it carries no word.",
    "#c9a48e": "laughingstock: the mortar joints inside the pool, 3.42 against the lit brick "
               "around them. Drawing, carrying no word.",
    "#7d6a60": "laughingstock: every hairline in the room, the stage's top edge, the ramp, the "
               "mic cable, the border of every press-to-play plate, and the floor line under "
               "the set list. 3.71 on the house and 3.90 on the plate, which clears the 3:1 a "
               "control's edge needs under 1.4.11, and under the body bar, so nothing is "
               "ever written in it.",
    "#e4efe2": "dead tired: the corridor's light, through the gap in the door and lying "
               "across the floor as one hard wedge, 14.78 against the room. NOTHING IS SET "
               "IN IT, and not because anything would fail there: it is the room's one rule "
               "about colour. Masking is performing under a light, and every word in that "
               "room stays in the shade on purpose. It is also the sliver in the street "
               "door's awning, which carries nothing either.",
    "#170e15": "dead tired: the door slab, the switched-off light on the ceiling and the "
               "dark of the street door's awning, 1.08 against the room. The darkest thing "
               "in a room with the lights off, carrying no word. There are no panels in "
               "that room, so it never becomes a ground.",
    "#8b7889": "dead tired: the pegs' rail and pegs, the fine lines in every drawing, the "
               "hairlines between the standing orders, the frame of the door, and the "
               "border of the talking piece's buttons and box. 4.29 on the room, which "
               "clears the 3:1 a control's edge needs under 1.4.11 and is under the body "
               "bar, so nothing is ever written in it.",
    "#bec6c8": "404: the farthest rooftops going back into the fog, 1.22 on the air. They "
               "are SUPPOSED to be nearly gone -- in fog that is the only thing distance "
               "is -- and nothing is ever set on them: the bank is in the flow above the "
               "sign, never behind a word.",
    "#a7b1b4": "404: the nearer rooftops, 1.53 on the air. Paler than anything that carries "
               "text by a long way, for the same reason as the far ones.",
    "#e6eaea": "404: the halo round a distant lamp, 1.18 on the air, lighter than it. It is "
               "the only light in the drawing and it lights nothing.",
    "#5e6b70": "404: the post the house-number plate stands on, 3.86 on the air. The one "
               "near object that is not a sign, and it carries no word; the plate above it "
               "carries its own ground.",
    "#6e6880": "sithen: the thorn trees and branches in the mound drawing, the rule under the half of each taboo that is ours, and the edge of every banked panel, 3.69 on the field and 3.30 on the bank. It is the one colour in that room that is supposed to be faint -- a thorn that measured 4.5 would be a painted line rather than a branch -- and it never carries a word. The room's own job marker is drawn in the moon rather than in this, because a marker is held to the body threshold and this would not clear it.",
    "#55544e": "glow: a toy with no light in it yet, 2.58 on the shop's dark and 2.35 on a shelf. Every dark toy is outlined in --gg-dim, which carries it, and the words under it say it is dark.",
    "#2a2a34": "glow: the shelves themselves and the edge of the shop, 1.66 on the dark. No word and no control.",
    "#b8384f": "big steep: a red wine's bottle with the light through it, 2.99 on the rock and 2.47 in a niche. It fills a vessel, is outlined in the cream, and carries no word; the words say what the drink is.",
    "#2a1a14": "big steep: a stout's vessel, nearly black, which is what a stout looks like with a light behind it. Outlined in the cream and carrying no word.",
    "#d9577a": "big steep: the hibiscus kombucha's vessel with the light through it, 4.49 on the rock and 3.72 in a niche. Outlined in the cream and carrying no word.",
    "#44464a": "big steep: the racks, stanchions and strata in the rock, 1.78 on the rock. No word and no control.",
    "#3b4043": "mycelium: the growing shelves standing in the dark behind the pass and the rule between two crops, 1.73 on the dark. They carry no word and no control.",
    "#bfd0cc": "breezy: the lines of moving air under the hall's fans, 1.36 on the wall. Drawn air, carrying no word and no control.",
    "#f7d98c": "breezy: the lamp under every ceiling fan and the light it throws, 1.17 on the wall and 1.30 on a card. Every lamp is outlined in the ink, which carries it; the fill is the light.",
    "#6f7f86": "breezy: the cage wire over every fan's blades and the shadow under a card, 3.52 on the wall, 3.92 on a card and 3.33 on a running one. Wire, not an outline anybody needs: every fan's body is drawn in the ink.",
    "#5e6c72": "frosty: a bead of damp holding no light, in the wall and along the lip of every ledge, 3.44 on the rock and 3.05 on a ledge. It carries no word and no control; every word in the room is measured above against both grounds.",
    "#4a4741": "caverns: the seams in the rock, the stanchions under the rail and the rule between two plates on the lift panel, 2.10 on the rock, 1.84 on the wall and 1.60 on the steel. It carries no word and no control; every word down there is measured above against all three grounds.",
    "#6e7358": "outskirts: the dead grass along the foot of the share card and the dashed post beside a turning that is named and not built, 4.04 on the road and 3.51 on a sign. It carried the topline note and the line under every turning until it was measured, and both were moved to the fine print's own colour; what is left draws weeds and dashes a post. Every word on that road is measured above against both grounds.",
    "#b6342f": "lagoon: the frame round the drive-in screen, the post under every lobby card and the border on every press, 3.35 on the water and 3.05 on a card. It is the poster red this room is actually built out of and it never says anything -- LAG_POSTER is the lighter one that carries text, and the two exist separately so that the room is never tempted to let this one speak.",
    "#6b665d": "danny: the kerbstones down both sides of the road, the joints between "
               "them, the dashes between entries in the running order, the drain and "
               "the manhole in the drawing, and the rule round the one quotation. 3.08 "
               "on the tar and 2.62 inside the lamp's pool. A kerb that measured 4.5 "
               "would be a painted line rather than a stone, and this is the one room "
               "on the street where the edge of the page is a physical object. Every "
               "word in the room is measured above against both grounds.",
    "#c9b693": "zibaldone: the fold down the left of every sheet and the hairline round "
               "a pasted leaf, 1.63 on the page and 1.46 on a leaf. The guild's hairline "
               "rule at 2.22 is the precedent and the argument is the same one: it "
               "carries no text and it is SUPPOSED to be faint, because a fold that "
               "measured 4.5 would be a printed bar rather than a crease. A leaf is "
               "carried by its own paper, its shadow and the tape across the top of it.",
    "#dfcda8": "zibaldone: gummed paper -- the strip of tape holding each leaf down and "
               "the rule beside a margin note, 1.29 on the page and 1.15 on a leaf. It "
               "is the palest thing in the room on purpose and it never carries a word "
               "there. On the DESK it carries the way back to the street, at 10.10, and "
               "that pair is measured above.",
    "#3a2e24": "zibaldone: the lighter grain of the walnut the book is lying on, 1.20 "
               "against the desk. Two tones of one surface, and nothing is ever set on "
               "it -- the desk's own two pieces of text are measured above against the "
               "darker tone, which is the harder of the two.",
    "#a2977e": "guild: the hairline rule between jobs and under the docket, 2.22 on the "
               "manila. It carries no text and is the one thing in that room that is "
               "SUPPOSED to be faint -- a printed rule that cleared 4.5 would be a bar. "
               "The room's own inks are all measured above, against both papers.",
    "#38491f": "yurt: the dark half of Helen's ivy, 2.53 against the ivy it shades. "
               "Two tones of one drawn plant; the plant itself clears 3.9 on every "
               "ground it is on, which is the thing you have to be able to see.",
    "#3a2a20": "yurt: the plank under the bookshelf, 1.38 on the tent ground. It is a "
               "gradient to transparent that reads as the shelf's shadow, not an object. "
               "It is Helen's and is left as she drew it; the measurement is here so the "
               "next person finds a decision rather than an oversight.",
    "#8b0e33": "chappell: ruby in the glass band and the rose window, 1.95 on the nave.",
    "#14406e": "chappell: sapphire, 1.75 on the nave.",
    "#0e5c3a": "chappell: emerald, 2.30 on the nave.",
    "#5b2a8f": "chappell: amethyst, 1.91 on the nave. The four glass colours carry no "
               "text -- love.css has said so since that room was built -- and they are "
               "deep because stained glass is. Lifting them to 3:1 would not make the "
               "window clearer, it would make it not a window.",
    # The Chappell walked into on Cel Street (cel-in-the-chappell.js): the glass
    # with the day behind it, the light it throws, and the building. Drawing in
    # a WebGL scene; no word is set in any of them. Measured on the nave, and
    # the glass also on the lead it is set in and the wall it stands in.
    "#e0244f": "chappell on cel street: --chap-ruby, lit ruby glass and the light it throws, "
               "3.99 on the nave, 4.27 on the lead, 3.18 on the wall. It carries no word.",
    "#2f7bea": "chappell on cel street: --chap-sapphire, lit sapphire glass and its light, "
               "4.53 on the nave, 4.85 on the lead, 3.61 on the wall. It carries no word.",
    "#27c47f": "chappell on cel street: --chap-emerald, lit emerald glass and its light, "
               "8.18 on the nave, 8.75 on the lead, 6.52 on the wall. It carries no word.",
    "#b16cff": "chappell on cel street: --chap-amethyst, lit amethyst glass, the rose's light "
               "and its halo, 5.69 on the nave, 6.09 on the lead, 4.53 on the wall. It carries no word.",
    "#f1e6ff": "chappell on cel street: --chap-pale, the stones in the rose's rim, the eyes of "
               "the medallions and the shafts of light in the air, 15.42 on the nave. It carries no word.",
    "#4b3680": "chappell on cel street: --chap-stone, the piers and the chancel steps, 1.88 on "
               "the nave and 1.50 on the wall. Stone in the dark; every edge is inked. No word.",
    "#2c1f52": "chappell on cel street: --chap-wall, the walls and the piers' bases, 1.26 on the "
               "nave. The dark the glass glows in; it carries no word.",
    "#2f38a6": "chappell on cel street: --chap-vault, the starred vault, 1.97 on the nave; its "
               "gold stars and ribs are 5.69 on it. It carries no word.",
    "#33265c": "chappell on cel street: --chap-flag, a flagstone, 1.39 on the nave and 1.16 "
               "against the other flag; the gold studs are 8.09 on it. Floor, no word.",
    "#281c4b": "chappell on cel street: --chap-flag-2, the other flagstone, 1.20 on the nave. "
               "Floor, no word.",
    "#143a24": "jungle: the hairline round a gallery panel and a stripe in that door's "
               "awning, 1.30 on the understory. A separator inside a room that is dark "
               "on purpose; every word in there is measured against the shaft composite.",
    "#6b4f35": "board: the cork behind the paper, 1.99 against the ink on the cards "
               "laid over it. Nothing reads directly on the cork except the contents "
               "list, which is measured above in paper rather than ink; every card is "
               "opaque, so the cork is the surface a pin goes into and not a ground "
               "type sits on.",
    "#486a61": "board: the lit top edge of the frame and the dashed rule round the back-"
               "issue rack, 2.30 on the night outside it. Structure you feel rather "
               "than read -- the rack's own heading and text are measured above.",
    "#f6e3b8": "board: the lamp over the noticeboard, a 42% radial wash that lands on "
               "the frame and the cork and never under a word. Also measured as type "
               "above, because the rack's heading is set in it.",
    "#e3dccb": "mopery: the mount each of Dore's engravings is printed on, 12.01 on the "
               "case panel behind it. The plates are near-white at the edges and would "
               "float with no object under them on a blue-black wall; this is the paper "
               "they were printed on, and nothing is set on it. Not in :root -- it is "
               "written into the rule -- and measured here because the number is worth "
               "having in the one place this site keeps numbers.",
    "#d8d0be": "mopery: the mount behind each leaf of the 1865 scan, 10.69 on the same "
               "panel. Same reason as the plates' mount and the same lack of text on it.",
    "#6a4a2a": "mopery: the wax of every candle on the top shelf and down both jambs "
               "of the parlour screen, 1.66 on the room. It is a drawn object carrying "
               "no words, and the room's argument depends on the candlelight NOT "
               "reaching the walls -- lifting it would be lighting the library.",
    "#3a434e": "mopery: every hairline in the room -- the case borders, the rules under "
               "a shelf card, the double rule between sections, the shelf board itself. "
               "2.23 on the room. Structure you feel rather than read; nothing is set "
               "in it.",
    "#3a342f": "oracle: the cut rule, the edge of every card and the line above each "
               "plate's credit, 1.36 on the slate. A stonecutter's hairline, and the "
               "only thing in that room that is not either a picture or a sentence.",
    "#8a8073": "doomscroll: the rules between items, the double rule under the masthead "
               "and the curl at each end of the roll, 2.70 on the paper. Printed rules "
               "carry no words; every line of type on that scroll is measured above.",
    "#4e6b2e": "sweetgrass: every drawn blade in the back row of every band, the rule "
               "under each recording, the stem beside a quotation and the ring of "
               "stones round the fire. 2.93 on the meadow ground and 2.49 under the "
               "sun wash. It carries no words and never has; it is measured because "
               "the Jungle Room's canopy came out at 2.18 and was a smudge nobody "
               "could tell one leaf from another in, and a meadow has the same "
               "problem the moment its darkest green stops separating from the "
               "ground. The two greens in front of it clear the body threshold.",
    "#bfe07a": "campgrounds: the fireflies in pitch 02's drawing, 12.00 on the field "
               "and 10.89 on the spruce masses in it. A "
               "picture's ink rather than a room's palette, hardcoded in "
               "campgrounds.html the way the yurt's candle and the hermitage's moon "
               "are — and the one lit colour that pitch is allowed, because the other "
               "two are taken. It is CARRIED rather than emitted or caught: many "
               "small lights held in the grass, no source you could point at.",
    "#04070a": "feed: the hard dark line between the flaps in that room's DOOR "
               "awning on the street, 1.15 on a flap face. The one place in this room "
               "a flat seam still reads as a seam: a door awning is a picture of a "
               "board seen from across the street, and there are no letters on it.",
    "#0f1417": "feed: the lower leaf of every flap, a solid band across the foot of "
               "each row, 1.06 on the flap face above it. NOTHING IS SET ON IT, which "
               "is the whole reason it is down there: it began as a hairline through "
               "the middle of the letters -- what a real Solari flap does -- and read "
               "as a strikethrough on the share card, then as a strikethrough through "
               "the second line of every WRAPPED title on a phone, which is worse. A "
               "real board's rows are one line of fixed-width characters and cannot "
               "wrap; ours carry the titles people actually gave their pages. So there "
               "is no proportion of a row that is not inside somebody's sentence, and "
               "the leaf lives at the foot.",
    "#313a3f": "feed: the lit fold along the top of that leaf, 1.51 on the flap face "
               "and 1.60 on the leaf. The edge of a moving part, carrying no words.",
    "#9db183": "garden: the hairline round every limewashed board, label and panel in "
               "that room, 2.13 on the path, 2.27 on the board and 2.02 under the leaf "
               "shadow. It is the guild's printed rule's job in a garden -- structure you "
               "feel rather than read -- and it is what makes a board 1.07 lighter than "
               "the ground visible at all. Nothing is set in it.",
    "#4e5865": "rabbit hole: the ribs of the shaft in the drawing at the top of the room, "
               "and the hairline down the left of every step on the trail. 1.95 on the "
               "slate, 2.37 on a ledge, 2.68 on a deep ledge. It is the wall of a hole "
               "seen in the dark and nothing is set in it -- the trail's own words are "
               "RH_BRASS and RH_DIM, both measured above. Held deliberately low: a shaft "
               "you could read the sides of clearly would not be a shaft.",
    "#3a3026": "rabbit hole: the roots coming down into the hole at the near rim of the "
               "drawing, 1.44 against the dark inside the shaft they hang in. Ornament "
               "inside one <svg>, carrying no text, and the whole drawing has an "
               "aria-label describing it.",
    "#98a0a3": "foundry: the lead rule round every panel in the workshop, the hairline "
               "between the controls and the inks, and the edge of each specimen card. "
               "3.66 on the floor and 4.81 on a bench. It is the metal the room is built "
               "out of and nothing is ever set in it -- the room's own inks are bone, oil "
               "and brass, all measured above.",
    "#6e7a80": "foundry: the north light itself, which is a wash rather than a surface. "
               "1.52 against the floor at its strongest stop. It carries no text; what it "
               "composites the floor INTO is FO_LIT, and that is held as a ground above.",
    "#16181d": "the door marked E: the far trunks, 1.06 on the night. The woods are grey on grey on purpose, because nothing out there is lit. It carries no word.",
    "#1d1f25": "the door marked E: the near trunks, 1.15 on the night. It carries no word.",
    "#15161a": "the door marked E: the cabin's roof against the dark, 1.04 on the night. It carries no word.",
    "#1b1c20": "the door marked E: the cabin's log wall, 1.11 on the night. It carries no word.",
    "#0b0c0f": "the door marked E: a joint between the logs or the planks, 1.15 on the wall. It carries no word.",
    "#262326": "the door marked E: the door's frame, 1.10 on the wall. It carries no word.",
    "#2e2724": "the door marked E: the door, 1.16 on the wall. A shut door at night is dark; what draws its shape is the light round its edges, --wd-glow at 11.23 on the night. It carries no word.",
    "#07080a": "the door marked E: the door's iron straps and ring, 1.37 on the door. It carries no word.",
    "#13141a": "the door marked E: the floor of the woods, 1.03 on the night. It carries no word.",
    "#22232a": "the door marked E: a leaf on the floor of the woods, 1.17 on the ground. It carries no word.",
    "#202128": "the door marked E: the stone at the threshold, 1.15 on the ground. It carries no word.",
    "#f8d594": "behind the door marked E: a light's gold, only ever as a soft disc out of focus, 12.96 on the room at full strength and drawn at a quarter to four fifths of that. It carries no word.",
    "#3a2730": "behind the door marked E: the record player's body, 1.17 on the blanket. What sets it off the blanket is the candlelight along its edge, --snug-rim, below. It carries no word.",
    "#b9707f": "behind the door marked E: the candlelight along the record player's edge, 3.76 on its body and 4.42 on the blanket. It carries no word.",
    "#2b2a2e": "behind the door marked E: the turntable's platter, 1.03 on the body. It carries no word.",
    "#0d0a0c": "behind the door marked E: the record, 1.38 on the platter. It carries no word.",
    "#262126": "behind the door marked E: a groove in the record, 1.25 on the record. It carries no word.",
    "#ead3cf": "behind the door marked E: the record's label, 13.81 on the record. It carries no word.",
    "#8f8a8d": "behind the door marked E: the tonearm and the knobs, 4.09 on the body. It carries no word.",
    "#6e6a6b": "behind the door marked E: a sleeve's grey, 3.06 on the blanket. The sleeves are black and white and out of focus, and carry no word.",
    "#9a9596": "behind the door marked E: a lighter sleeve's grey, 5.52 on the blanket. It carries no word.",
    "#4a4648": "behind the door marked E: the darkest sleeve's grey, 1.76 on the blanket, with a lighter grey blurred into it so it stands off the blanket. It carries no word.",
    "#d9d4d2": "behind the door marked E: the blur of light in a sleeve, 3.63 on the sleeve's grey. It carries no word.",
    "#f1e3d3": "behind the door marked E: a candle's wax, 14.47 on the room and 10.32 on the mantel. Every candle is lit, and none carries a word.",
    "#cdb6a4": "behind the door marked E: a candle's shaded side and the pool at its top, 1.54 on the wax. It carries no word.",
    "#e8774e": "behind the door marked E: the red at the foot of the fire and of its outer tongues, 6.74 on the dark of the hearth. It flickers with the fire, by a tenth at most, and carries no word.",
    "#241920": "behind the door marked E: the floor of the cabin, 1.07 on the wall. It carries no word.",
    "#4a3b42": "behind the door marked E: the hearth's stones, 1.73 on the wall. It carries no word.",
    "#3b2e35": "behind the door marked E: the mortar between the hearth's stones, the crate's slats, 1.23 on the stones. It carries no word.",
    "#4a3036": "behind the door marked E: the logs in the fire, 1.66 on the dark of the hearth. It carries no word.",
    "#3e2c34": "behind the door marked E: the mantel, the crate and the low table, 1.40 on the wall and 1.31 on the floor; each has the candlelight along its top edge, --snug-rim. It carries no word.",
    "#c79a62": "behind the door marked E: the knitted blanket, 5.44 on the rug. It carries no word.",
    "#b97f8d": "behind the door marked E: the wool blanket and the cushion, 4.29 on the rug and 1.27 on the knitted one. It carries no word.",
    "#e8d8ce": "behind the door marked E: the fleece blanket, a bottle's label and the popcorn, 10.01 on the rug. It carries no word.",
    "#233128": "behind the door marked E: a bottle of wine, 1.34 on the wall, which is why every bottle is drawn round in --snug-glassline. It carries no word.",
    "#c9bdc4": "behind the door marked E: the edge of a bottle, a glass and the jar, 10.03 on the wall. It carries no word.",
    "#8c2541": "behind the door marked E: the wine in the glass, 2.13 on the wall. It carries no word.",
    "#86a866": "behind the door marked E: the weed in the jar and a strawberry's leaves, 6.78 on the wall. It carries no word.",
    "#a673a9": "behind the door marked E: the grapes, 3.73 on the rug they sit on, a bunch you know by its shape. It carries no word.",
    "#d4475d": "behind the door marked E: the strawberries, 3.03 on the plate. It carries no word.",
    "#5a3329": "behind the door marked E: the chocolate and the chips in a cookie, 7.59 on the plate. It carries no word.",
    "#bfe07a": "campgrounds: --camp-firefly, the meadow's fireflies low in the grass across the field, 12.00 on the dusk. It carries no word.",
    "#a3d4df": "campgrounds: --camp-screen, the hermitage's one window, a screen rather than a flame, 11.05 on the dusk. It carries no word.",
    "#e8c33a": "campgrounds: --camp-sunflower, the hermitage's three sunflowers across the field, 10.43 on the dusk. It carries no word.",
    "#bdf2da": "campgrounds: --camp-foxfire, the light growing in the tea room's logs, 14.31 on the dusk. It carries no word.",
    "#f08a5d": "campgrounds: --camp-lingers, the last sun on the top of the Bough House's tree, 7.20 on the dusk. It carries no word.",
    "#dcebff": "campgrounds: --camp-far, the summit's window among the stars, 14.73 on the dusk. It carries no word.",
    "#2a3a31": "campgrounds: the board's frame and the post each pitch hangs off, 1.48 "
               "on the field. That field is deliberately the dimmest ground on the "
               "street and its type carries all of it -- bone at 14.7, moss at 7.3. The "
               "post is structure you feel rather than read.",
}

# THE CB THEMES' DRAWINGS (2026-10-17). Each ink below is only ever a drawing in
# the radio's trim, under its bar or at its foot, aria-hidden and carrying no
# word, so it is ornament; its measurement on its own theme's case is worked
# out here rather than typed, so a changed case cannot leave a stale number.
# Max Glitter's drawings are the street's own palette, measured above.
CB_ORNAMENT = [
    ("Solarized dark", "#B58900", "the yellow in Solarized's stripe of accents (and its readout ink)"),
    ("Solarized dark", "#CB4B16", "the orange in Solarized's stripe"),
    ("Solarized dark", "#DC322F", "the red in Solarized's stripe"),
    ("Solarized dark", "#D33682", "the magenta in Solarized's stripe"),
    ("Solarized dark", "#6C71C4", "the violet in Solarized's stripe"),
    ("Solarized dark", "#268BD2", "the blue in Solarized's stripe"),
    ("Solarized dark", "#2AA198", "the cyan in Solarized's stripe (and its quiet ink)"),
    ("Solarized dark", "#859900", "the green in Solarized's stripe"),
    ("Biophilic", "#9CAA86", "the lichen under the mushrooms and on the paler ivy leaves"),
    ("Biophilic", "#4E8C7A", "verdigris ivy leaves"),
    ("Biophilic", "#C9922E", "a marigold mushroom cap"),
    ("Biophilic", "#C4553C", "a coral mushroom cap, the yurt's toadstool after queering.earth's coral"),
    ("Star Stuff", "#FBBF24", "a gold star and the planet's ring"),
    ("Star Stuff", "#F472B6", "a pink star"),
    ("Star Stuff", "#22D3EE", "a cyan star"),
    ("Star Stuff", "#4ADE80", "a green star"),
    ("LCARS", "#FF9966", "a peach segment of the bar under the bar, and the elbow's second band"),
    ("LCARS", "#CC6666", "a red segment"),
    ("LCARS", "#FFCC66", "a gold segment"),
    ("Solarpunk", "#E3B23C", "the sunflowers' petals"),
    ("Solarpunk", "#5E8C3A", "the vine's leaves"),
    ("Solarpunk", "#3E8E8A", "the water along the foot"),
    ("Solarpunk", "#B8662E", "the sunflowers' faces and the copper of the vine"),
    ("Solarpunk", "#2E4F78", "the solar panel"),
    ("Biomechanical", "#2F3631", "the ribs' shadow side; held low on purpose, the dark between the bones"),
    ("Biomechanical", "#5B665D", "the vertebrae"),
    ("Biomechanical", "#9BA79C", "the wet sheen along the bone"),
    ("Greeble", "#7F868C", "a raised plate"),
    ("Greeble", "#4A5056", "the shadow under a plate, a vent's slot and a pipe"),
    ("Greeble", "#D7DBDE", "a plate's lit edge"),
    ("Greeble", "#E0B32E", "the hazard stripe"),
    ("Greeble", "#C8382E", "a red lamp"),
    ("Greeble", "#3FA34D", "a green lamp, and Crip Cyborg's oxygen cylinders"),
    ("Crip Cyborg", "#9FD3E0", "clear tubing: the CPAP hose, the oxygen line and the PEG tube"),
    ("Crip Cyborg", "#8E6BBF", "a port"),
    ("Crip Cyborg", "#3A7BD5", "a tube's clamp"),
    ("Crip Cyborg", "#8C969C", "the rack, a cylinder's valve and a prosthetic leg's pylon"),
    ("Unicorn Poop", "#FF8FB1", "pink in every gradient"),
    ("Unicorn Poop", "#FFC48C", "peach in every gradient"),
    ("Unicorn Poop", "#FFF08C", "lemon in every gradient, nearly the case: the rainbow's palest band"),
    ("Unicorn Poop", "#9CF2B5", "mint in every gradient"),
    ("Unicorn Poop", "#8FD6FF", "sky in every gradient"),
    ("Unicorn Poop", "#C9A7FF", "lilac in every gradient"),
    ("Wabi-sabi", "#C9B38B", "the tea stain, held low on purpose"),
    ("Wabi-sabi", "#B8902F", "the gold in the mended crack"),
    ("Wabi-sabi", "#7C8560", "the moss"),
    ("Zelda Amp", "#E04848", "a heart in the row of hearts"),
    ("Zelda Amp", "#4E8F3A", "a hedge"),
    ("Zelda Amp", "#2E6B2A", "a hedge's shaded side, held low on purpose"),
    ("Zelda Amp", "#7C8B6E", "a stone block"),
    ("Microchip", "#C9A23E", "a copper trace"),
    ("Microchip", "#15181A", "a chip's black body, which its silver pins draw round"),
    ("Microchip", "#B8BCC0", "a pin and a solder pad"),
    ("Microchip", "#D8C69A", "a resistor's body"),
    ("Microchip", "#FF5A4E", "an LED"),
    ("ASCII-Amp", "#D070F0", "the magenta characters"),
    ("Super Mario Land Amp", "#8FA8F8", "the sky behind the pyramids"),
    ("Super Mario Land Amp", "#D8682A", "a brick"),
    ("Super Mario Land Amp", "#3C9A3C", "a pipe"),
    ("Super Mario Land Amp", "#C9A04A", "a pyramid's shaded side"),
    ("Dig Dug Amp", "#F8B800", "the top layer of earth"),
    ("Dig Dug Amp", "#E87800", "the second layer"),
    ("Dig Dug Amp", "#C83000", "the third layer"),
    ("Dig Dug Amp", "#8A2008", "the deepest layer, held low on purpose"),
    ("Dig Dug Amp", "#8C5A3C", "a rock"),
    ("Dig Dug Amp", "#2038C8", "the sky over the ground"),
    ("deviantAMP", "#4A9F5E", "a slider and the lit lamp"),
    ("deviantAMP", "#7C8A7E", "a rail and a groove"),
    ("HP 49G", "#5A54C8", "a shifted key"),
    ("HP 49G", "#E05A5A", "a red key"),
    ("HP 49G", "#E8ECF4", "a white key"),
    ("HP 49G", "#3A4258", "a dark key and the screen's bezel"),
    ("Winamp Mario", "#C84C0C", "a brick"),
    ("Winamp Mario", "#FCB800", "a coin"),
    ("Winamp Mario", "#00A800", "a hill and a pipe"),
    ("Winamp Mario", "#80D010", "a hill's light side"),
    ("The Cube", "#8DC63F", "a cube's top"),
    ("The Cube", "#5E9C2A", "a cube's lit side"),
    ("The Cube", "#3D6B1C", "a cube's shaded side, held low on purpose"),
    ("The Cube", "#8E9396", "a grey slab"),
    ("Pip-Boy 3000", "#2E6B34", "a gauge's ticks and the screen's lines, held low on purpose"),
    ("Pip-Boy 3000", "#5CFF6A", "a lit needle and lamp"),
    ("Game Boy", "#8BAC0F", "the screen's lighter green"),
    ("Game Boy", "#306230", "the screen's darker green"),
    ("Game Boy", "#A0285A", "the A and B buttons"),
    ("Game Boy", "#2A2A2A", "the cross pad"),
    ("Game Boy", "#E03030", "the power lamp"),
    ("TI-82", "#3A3634", "the calculator's body"),
    ("TI-82", "#5A5654", "a key"),
    ("TI-82", "#3C5A9A", "the second-function key"),
    ("TI-82", "#8E8A84", "a grey key"),
    ("Divine Louise Brooks", "#E0A63A", "a mustard block"),
    ("Divine Louise Brooks", "#EF7A2A", "an orange block"),
    ("Divine Louise Brooks", "#120404", "the black swoosh, held low on purpose: the deep red is what it is drawn against"),
    ("Divine Louise Brooks", "#D9647A", "a rose block"),
    ("Paula's Page", "#3E9E2A", "a fern"),
    ("Paula's Page", "#C8A048", "the bamboo"),
    ("Paula's Page", "#8A6CFF", "the purple banner"),
    ("Paula's Page", "#E8357A", "a flower"),
    ("Paula's Page", "#E0402A", "the lizard's back"),
    ("Paula's Page", "#2E7A1E", "a leaf's shaded side, held low on purpose"),
    ("Shop Til U Drop!", "#FF6600", "a neon orange block"),
    ("Shop Til U Drop!", "#99FF33", "a lime squiggle"),
    ("Shop Til U Drop!", "#FFD700", "the gold of a shopping bag"),
    ("mansnhomepage", "#F8B6CF", "a pink check"),
    ("mansnhomepage", "#FBEFA0", "a yellow check, nearly the case"),
    ("mansnhomepage", "#BDEBD2", "a mint check"),
    ("mansnhomepage", "#D7C8F5", "a lavender check"),
    ("mansnhomepage", "#F2C230", "a sunflower's petals"),
    ("mansnhomepage", "#8CC06A", "a leaf"),
    ("mansnhomepage", "#F29A3A", "a crayon scribble"),
    ("Double U for W", "#D8DCE6", "a chalk scribble"),
    ("Double U for W", "#5A6688", "a fainter chalk line, held low on purpose"),
    ("Beatnik Termites", "#D63939", "a doodled guitar, drum or note"),
    ("Beatnik Termites", "#8A8A8A", "a chain link"),
    ("Beatnik Termites", "#C8C8C8", "a chain link's shine, held low on purpose"),
    ("The Green Room", "#999900", "a column's olive border"),
    ("The Green Room", "#009900", "a green panel"),
    ("The Green Room", "#6E6E3A", "the frame's bevel, held low on purpose"),
    ("Sarah's Room", "#FF66CC", "a pink star"),
    ("Sarah's Room", "#FF9933", "an orange star"),
    ("Sarah's Room", "#66FF66", "a green star"),
    ("Sarah's Room", "#B48CFF", "a violet star"),
    ("Sarah's Room", "#C8D2FF", "a twinkle in the starry sky"),
    ("Castle Crashers", "#E03A3A", "a red pennant and turret"),
    ("Castle Crashers", "#3A6FE0", "a blue pennant and turret"),
    ("Castle Crashers", "#3FB24A", "a green pennant"),
    ("Castle Crashers", "#F28A1E", "an orange pennant"),
    ("Castle Crashers", "#B9B2A6", "castle stone"),
    ("Castle Crashers", "#5CC24A", "the grass"),
    ("Dragon Age: Inquisition", "#3EE0A0", "a green rift"),
    ("Dragon Age: Inquisition", "#A6FFD8", "a rift's bright heart"),
    ("Dragon Age: Inquisition", "#3A4040", "old stone, held low on purpose"),
    ("Metroid", "#0058F8", "blue cavern rock"),
    ("Metroid", "#00A8A8", "teal cavern rock"),
    ("Metroid", "#F878F8", "an energy square"),
    ("Metroid", "#D82800", "lava under the rock"),
    ("Mega Man", "#0070EC", "a blue panel"),
    ("Mega Man", "#BCBCBC", "riveted metal and a ladder"),
    ("Mega Man", "#FCE4A0", "an energy meter's segment"),
    ("Mega Man", "#00A800", "a green pipe"),
    ("Fable III", "#FFD86A", "the golden trail"),
    ("Fable III", "#4A4440", "ironwork, held low on purpose"),
    ("Fable III", "#6E5E4C", "a cobble"),
    ("Fable III", "#FFF0B0", "the trail's brightest spark"),
    ("Skyrim", "#F2F6F8", "snow on a peak and falling"),
    ("Skyrim", "#5A6068", "a mountain"),
    ("Skyrim", "#8E8A80", "the knotwork"),
    ("Skyrim", "#6EE0B8", "the aurora"),
    ("Doom", "#FF5A1A", "fire"),
    ("Doom", "#FFC03A", "a flame's bright tip"),
    ("Doom", "#6A5E56", "riveted metal"),
    ("Doom", "#A89A8E", "a rivet"),
    ("Doom", "#6EC21E", "toxic slime"),
    ("Portal", "#2D8CFF", "the blue portal"),
    ("Portal", "#FF8A1A", "the orange portal"),
    ("Portal", "#C9D0D6", "a test-chamber panel"),
    ("Portal", "#9AA4AE", "a panel's seam"),
    ("The Witcher 3", "#1F2A22", "a pine against the night, held low on purpose"),
    ("The Witcher 3", "#E8E4D8", "the moon"),
    ("The Witcher 3", "#4A5054", "mist, held low on purpose"),
    ("The Witcher 3", "#9A1E18", "a red moon, now and then"),
    ("Grand Theft Auto V", "#FFC04A", "the sunset's yellow"),
    ("Grand Theft Auto V", "#FF7A4A", "the sunset's orange"),
    ("Grand Theft Auto V", "#E84A8A", "the sunset's pink"),
    ("Grand Theft Auto V", "#8A3AB0", "the sunset's purple"),
    ("Grand Theft Auto V", "#07040F", "a palm in silhouette"),
    ("Grand Theft Auto V", "#2A1A44", "the skyline, held low on purpose"),
    ("The Legend of Zelda", "#00A800", "a tree"),
    ("The Legend of Zelda", "#C84C0C", "a rock"),
    ("The Legend of Zelda", "#3CBCFC", "water"),
    ("The Legend of Zelda", "#7A4A1C", "a tree's trunk"),
    ("Shadow of Mordor", "#FF5A1E", "lava"),
    ("Shadow of Mordor", "#FFB040", "lava's brightest glow"),
    ("Shadow of Mordor", "#2A2626", "black mountains, held low on purpose"),
    ("Shadow of Mordor", "#6A625E", "drifting ash"),
    ("Shadow of Mordor", "#CFE8FF", "pale wraith-light"),
    ("Shadow of Mordor", "#C9A54A", "a rune medallion's gold ring and mark"),
    ("Shadow of Mordor", "#6FA8D8", "a rune medallion in wraith-blue"),
    ("Black Leather Lagoon", "#B6342F", "a cattail, the Lagoon's blood red"),
    ("Kelp Forest", "#B8892C", "a kelp blade"),
    ("Kelp Forest", "#7A5A1E", "a kelp stipe, the stalk, held low on purpose"),
    ("Kelp Forest", "#D9A93E", "a kelp float"),
    ("Kelp Forest", "#A97650", "an otter's fur, carried by its outline"),
    ("Kelp Forest", "#7E5236", "an otter's fur in shade, held low on purpose"),
    ("Kelp Forest", "#E9D6B4", "an otter's pale face"),
    ("Kelp Forest", "#2B1A12", "an otter's nose, eyes and outline, which carry the otter on the water"),
    ("Kelp Forest", "#14505E", "open water, held low on purpose"),
    ("Kelp Forest", "#6FD3DC", "light through the water"),
    ("Kelp Forest", "#CFF4F0", "a bubble"),
    ("Kelp Forest", "#F2B8A0", "a shell"),
    ("Kelp Forest", "#7A3A6A", "a sea urchin, held low on purpose"),
    ("Fairy Lights", "#6E5A7C", "the wire the bulbs hang from, held low on purpose"),
    ("Fairy Lights", "#A896B6", "a bulb's socket"),
    ("Fairy Lights", "#9EE6C9", "a mint bulb"),
    ("Fairy Lights", "#A3CDF6", "a sky-blue bulb"),
    ("Fairy Lights", "#C9A9F3", "a lilac bulb"),
    ("Fairy Lights", "#F7AA82", "a peach bulb"),
    ("Fairy Lights", "#C9A0A0", "a Faery Yurt faery's gauzy wings, tint 1, the yurt's own"),
    ("Fairy Lights", "#A3B59A", "a Faery Yurt faery's gauzy wings, tint 2, the yurt's own"),
    ("Fairy Lights", "#A99BC2", "a Faery Yurt faery's gauzy wings, tint 3, the yurt's own"),
    ("Fairy Lights", "#93A7B8", "a Faery Yurt faery's gauzy wings, tint 4, the yurt's own"),
    ("Fairy Lights", "#CDB98A", "a Faery Yurt faery's gauzy wings, tint 5, the yurt's own"),
    ("Fairy Lights", "#B897A8", "a Faery Yurt faery's gauzy wings, tint 6, the yurt's own"),
    ("Fairy Lights", "#B7A48E", "a Faery Yurt faery's gauzy wings, tint 7, the yurt's own"),
    ("Fairy Lights", "#F1D3C2", "a Faery Yurt faery's skin, the yurt's 1 of five"),
    ("Fairy Lights", "#E5B99E", "a Faery Yurt faery's skin, the yurt's 2 of five"),
    ("Fairy Lights", "#C68E6E", "a Faery Yurt faery's skin, the yurt's 3 of five"),
    ("Fairy Lights", "#A2694E", "a Faery Yurt faery's skin, the yurt's 4 of five"),
    ("Fairy Lights", "#7A4E3A", "a Faery Yurt faery's skin, the yurt's 5 of five"),
    ("Fairy Lights", "#8A3B2E", "a Faery Yurt faery's hair, the yurt's 1 of seven, the darkest held low on purpose and carried by the glow behind it"),
    ("Fairy Lights", "#A3503A", "a Faery Yurt faery's hair, the yurt's 2 of seven, the darkest held low on purpose and carried by the glow behind it"),
    ("Fairy Lights", "#5B2A26", "a Faery Yurt faery's hair, the yurt's 3 of seven, the darkest held low on purpose and carried by the glow behind it"),
    ("Fairy Lights", "#3A2A26", "a Faery Yurt faery's hair, the yurt's 4 of seven, the darkest held low on purpose and carried by the glow behind it"),
    ("Fairy Lights", "#D9B26A", "a Faery Yurt faery's hair, the yurt's 5 of seven, the darkest held low on purpose and carried by the glow behind it"),
    ("Fairy Lights", "#B86A7A", "a Faery Yurt faery's hair, the yurt's 6 of seven, the darkest held low on purpose and carried by the glow behind it"),
    ("Fairy Lights", "#E8DCC4", "a Faery Yurt faery's hair, the yurt's 7 of seven, the darkest held low on purpose and carried by the glow behind it"),
    ("Fairy Lights", "#5A7848", "a Faery Yurt faery's mossy cloak, the yurt's 1 of six"),
    ("Fairy Lights", "#4F6638", "a Faery Yurt faery's mossy cloak, the yurt's 2 of six"),
    ("Fairy Lights", "#8A6A7A", "a Faery Yurt faery's mossy cloak, the yurt's 3 of six"),
    ("Fairy Lights", "#6E6290", "a Faery Yurt faery's mossy cloak, the yurt's 4 of six"),
    ("Fairy Lights", "#8A5A3C", "a Faery Yurt faery's mossy cloak, the yurt's 5 of six"),
    ("Fairy Lights", "#46664F", "a Faery Yurt faery's mossy cloak, the yurt's 6 of six"),
    ("Fairy Lights", "#7E9A64", "the lighter fold of a Faery Yurt faery's cloak, the yurt's 1 of six"),
    ("Fairy Lights", "#6D8A56", "the lighter fold of a Faery Yurt faery's cloak, the yurt's 2 of six"),
    ("Fairy Lights", "#B897A8", "the lighter fold of a Faery Yurt faery's cloak, the yurt's 3 of six"),
    ("Fairy Lights", "#A99BC2", "the lighter fold of a Faery Yurt faery's cloak, the yurt's 4 of six"),
    ("Fairy Lights", "#B7804F", "the lighter fold of a Faery Yurt faery's cloak, the yurt's 5 of six"),
    ("Fairy Lights", "#7FA08A", "the lighter fold of a Faery Yurt faery's cloak, the yurt's 6 of six"),
    ("Fairy Lights", "#C9564F", "a bloom in a Faery Yurt faery's crown and posy, the yurt's 1 of five"),
    ("Fairy Lights", "#E28AA8", "a bloom in a Faery Yurt faery's crown and posy, the yurt's 2 of five"),
    ("Fairy Lights", "#F2E6D4", "a bloom in a Faery Yurt faery's crown and posy, the yurt's 3 of five"),
    ("Fairy Lights", "#E8C547", "a bloom in a Faery Yurt faery's crown and posy, the yurt's 4 of five"),
    ("Fairy Lights", "#D9B8C4", "a bloom in a Faery Yurt faery's crown and posy, the yurt's 5 of five"),
    ("Fairy Lights", "#B7804F", "a faery's little curled horns"),
    ("Fairy Lights", "#E9C874", "a faery's star"),
    ("Fairy Lights", "#F2B673", "a faery's star"),
    ("Fairy Lights", "#DA8E92", "the big fairy's rose fae skin, carried by its outline"),
    ("Fairy Lights", "#B5636F", "the big fairy's skin in shade"),
    ("Fairy Lights", "#E86F86", "the big fairy's blush"),
    ("Fairy Lights", "#2B0F33", "the big fairy's plum outline, which carries her on any card, held low on purpose"),
    ("Fairy Lights", "#A8392E", "the big fairy's red hair"),
    ("Fairy Lights", "#D9674A", "the light in her red hair"),
    ("Fairy Lights", "#C2263A", "a red rose"),
    ("Fairy Lights", "#7E1426", "a red rose's heart, held low on purpose"),
    ("Fairy Lights", "#B3AE4A", "lichen gold in the moss"),
    ("Fairy Lights", "#D9623A", "a falling autumn leaf"),
    ("Fairy Lights", "#B98BEA", "a butterfly wing, violet"),
    ("Fairy Lights", "#F6A9D9", "a butterfly wing, pink"),
    ("Fairy Lights", "#7FE0DE", "a butterfly wing's teal edge"),
    ("Fairy Lights", "#3B1650", "a butterfly wing's veins, held low on purpose"),
    ("Fairy Lights", "#5A1F72", "the dusk the big fairy stands in, laid thin, held low on purpose"),
    ("Fairy Lights", "#FFD3E2", "the pink light round the big fairy"),
    ("Fairy Lights", "#6FE6EE", "a sparkle, cyan"),
    ("Fairy Lights", "#F27BD6", "a sparkle, magenta"),
    ("Fairy Lights", "#F6EA7A", "a sparkle, yellow"),
    ("Fairy Lights", "#8FF0A8", "a sparkle, green"),
    ("Cloud City", "#3A3577", "the evening sky high up, laid in a gradient, held low on purpose"),
    ("Cloud City", "#8E4A8C", "the dusk in the sky, and the afterglow's highest lines"),
    ("Cloud City", "#E8577A", "the rose in the sunset, and the striped sun's lowest bar"),
    ("Cloud City", "#FFDCC8", "the sun on the tops of the cloud"),
    ("Cloud City", "#E7A3AE", "the cloud"),
    ("Cloud City", "#9A7BA8", "the cloud in shade underneath"),
    ("Cloud City", "#5B4F8C", "far cloud low on the horizon, held low on purpose"),
    ("Cloud City", "#F6EEE6", "the city's towers and deck in the sun"),
    ("Cloud City", "#B7B3D3", "the city in shade, its underside"),
    ("Cloud City", "#2A3263", "the city's outline and a cloud car's, held low on purpose"),
    ("Cloud City", "#FFE7A0", "a lit window"),
    ("Cloud City", "#6E6A9C", "the city's stalk"),
    ("Cloud City", "#E06A3A", "a cloud car"),
    ("Cloud City", "#A84A2A", "a cloud car's pod behind, in shade"),
    ("Cloud City", "#A8D4F0", "a cloud car's glass"),
    ("Pumpkin Patch", "#F2781E", "a pumpkin"),
    ("Pumpkin Patch", "#C2550F", "a pumpkin's ribs at its sides"),
    ("Pumpkin Patch", "#5A2406", "a pumpkin's outline, held low on purpose"),
    ("Pumpkin Patch", "#6B7A2E", "a pumpkin's stem"),
    ("Pumpkin Patch", "#FFD86B", "a carved face glowing from inside, and a bat's eyes"),
    ("Pumpkin Patch", "#120914", "a bat, outlined in the theme's lilac"),
    ("Pumpkin Patch", "#F7E6B8", "the harvest moon"),
    ("Pumpkin Patch", "#C9A86A", "a crater on the moon, at a third"),
    ("Pumpkin Patch", "#5E8F33", "the vine and its tendrils"),
    ("Pumpkin Patch", "#4F7F2C", "a pumpkin leaf"),
    ("Pumpkin Patch", "#2E1B45", "the night sky in the profile effect, laid in a gradient, held low on purpose"),
    ("Pumpkin Patch", "#4E2452", "the night's foot in the profile effect, held low on purpose"),
    ("Pumpkin Patch", "#23121A", "the hill the pumpkins grow on in the profile effect, held low on purpose"),
    ("Pumpkin Patch", "#6B4A3A", "the fence in the profile effect"),
    ("Friendly Ghosts", "#F3FAFF", "a ghost's sheet"),
    ("Friendly Ghosts", "#B8CDDC", "the shade down a ghost's side and its outline"),
    ("Friendly Ghosts", "#14222C", "a ghost's eyes and smile, held low on purpose against the case: they are on the sheet"),
    ("Friendly Ghosts", "#F59AC0", "a ghost's pink cheeks"),
    ("Friendly Ghosts", "#4A5C66", "a plain stone, outlined in the theme's grey"),
    ("Friendly Ghosts", "#2A383F", "the crack in a stone"),
    ("Friendly Ghosts", "#FFF2C4", "the crescent moon"),
    ("Friendly Ghosts", "#9DB8C4", "the mist, at a third"),
    ("Friendly Ghosts", "#1C3646", "the midnight sky in the profile effect, laid in a gradient, held low on purpose"),
    ("Friendly Ghosts", "#142A33", "the field under the mist in the profile effect, held low on purpose"),
    ("Maple Grove", "#D93A2B", "a red maple leaf"),
    ("Maple Grove", "#F07A22", "an orange maple leaf"),
    ("Maple Grove", "#F2B632", "a gold maple leaf"),
    ("Maple Grove", "#F6DA5E", "a yellow maple leaf"),
    ("Maple Grove", "#7A2A12", "a leaf's veins, on the leaf"),
    ("Maple Grove", "#B0743A", "an acorn"),
    ("Maple Grove", "#6E4626", "an acorn's cap"),
    ("Maple Grove", "#7A4A2C", "the branch and its twigs"),
    ("Sweater Weather", "#FBF4E8", "the knitting, the ground the drawing lies on, and the hearts in its band"),
    ("Sweater Weather", "#D3BE9E", "the stitches, row on row, and the cable's strand in shade"),
    ("Sweater Weather", "#BE9A6E", "the cable's other strand"),
    ("Sweater Weather", "#A8322A", "the cranberry band"),
    ("Sweater Weather", "#2F6B45", "the pine diamonds in it"),
    ("Sweater Weather", "#C24A3A", "the mug of cocoa"),
    ("Sweater Weather", "#6A3A22", "the cocoa in it"),
    ("Día de Muertos", "#FF4FA0", "a pink flag of papel picado"),
    ("Día de Muertos", "#FF8A1E", "an orange flag of papel picado"),
    ("Día de Muertos", "#FFD23A", "a yellow flag of papel picado"),
    ("Día de Muertos", "#38C46B", "a green flag of papel picado, and a marigold's leaf"),
    ("Día de Muertos", "#3FA7FF", "a blue flag of papel picado, and a calavera's flower eye"),
    ("Día de Muertos", "#A45CFF", "a purple flag of papel picado"),
    ("Día de Muertos", "#F59A12", "a cempasúchil marigold"),
    ("Día de Muertos", "#D86A0A", "a marigold's petals in shade"),
    ("Día de Muertos", "#FFF0D2", "a candle"),
    ("Día de Muertos", "#FFC845", "a candle's flame"),
    ("Día de Muertos", "#FFE2A0", "a flame's glow, at a sixth"),
    ("Día de Muertos", "#FAF3E8", "a calavera"),
    ("Día de Muertos", "#2A1630", "a calavera's eyes, nose and smile, on the calavera"),
    ("Día de Muertos", "#E8D9C6", "the string the papel picado hangs on"),
    ("Día de Muertos", "#2C1840", "the night in the profile effect, held low on purpose"),
    ("Diwali", "#B5562A", "a clay diya"),
    ("Diwali", "#7A3216", "a diya's rim and shade"),
    ("Diwali", "#FFD24A", "a diya's flame"),
    ("Diwali", "#FF8A1F", "the heart of a flame"),
    ("Diwali", "#FFE7A6", "a flame's glow, at a sixth"),
    ("Diwali", "#E0399A", "a rangoli's magenta"),
    ("Diwali", "#22B3A6", "a rangoli's teal"),
    ("Diwali", "#F6C93B", "a rangoli's yellow"),
    ("Diwali", "#F27A1E", "a rangoli's orange, and a marigold"),
    ("Diwali", "#8A4FD6", "a rangoli's purple"),
    ("Diwali", "#E8452E", "a hanging lantern"),
    ("Diwali", "#3E8E4A", "a mango leaf on the toran"),
    ("Diwali", "#2A1A48", "the night in the profile effect, held low on purpose"),
    ("Thanksgiving", "#D9862E", "a pumpkin pie's filling"),
    ("Thanksgiving", "#C9934F", "a pie's crust"),
    ("Thanksgiving", "#C9952F", "an ear of wheat"),
    ("Thanksgiving", "#E8B830", "an ear of corn"),
    ("Thanksgiving", "#B9A06A", "a corn husk"),
    ("Thanksgiving", "#B8322A", "an apple"),
    ("Thanksgiving", "#8E1F2E", "a cranberry, and a leaf's veins"),
    ("Thanksgiving", "#5E7E3A", "a green gourd, and a leaf on an apple"),
    ("Thanksgiving", "#E07A1E", "a squash"),
    ("Thanksgiving", "#C6541E", "an autumn leaf on the garland"),
    ("Thanksgiving", "#8C6A44", "the twine and the stems"),
    ("Thanksgiving", "#F4D9B8", "the evening in the profile effect, held light on purpose"),
    ("Hanukkah", "#C9D2E2", "the hanukkiah's silver"),
    ("Hanukkah", "#8A96AE", "the hanukkiah in shade"),
    ("Hanukkah", "#4F8BE8", "a blue candle"),
    ("Hanukkah", "#F2F5FA", "a white candle"),
    ("Hanukkah", "#FFC845", "a candle's flame"),
    ("Hanukkah", "#FF8E2E", "the heart of a flame"),
    ("Hanukkah", "#FFE7A6", "a flame's glow, at a sixth"),
    ("Hanukkah", "#3D72D6", "a dreidel"),
    ("Hanukkah", "#E8EEF8", "a dreidel's lit side"),
    ("Hanukkah", "#E2B13C", "gelt, chocolate coins in gold foil"),
    ("Hanukkah", "#B8872A", "gelt's rim"),
    ("Hanukkah", "#16306A", "the night in the profile effect, held low on purpose"),
    ("Christmas", "#2F7A4A", "a tree"),
    ("Christmas", "#1F5A36", "a tree in shade"),
    ("Christmas", "#D8343B", "a red bauble, a gift and a bow"),
    ("Christmas", "#F2C04A", "a gold bauble and the star"),
    ("Christmas", "#F4F8FB", "snow"),
    ("Christmas", "#6B4426", "a tree's trunk"),
    ("Christmas", "#2E8A4E", "a holly leaf"),
    ("Christmas", "#E0404A", "a holly berry"),
    ("Christmas", "#4FA3E8", "a blue light"),
    ("Christmas", "#5CCB7A", "a green light"),
    ("Christmas", "#F07AB8", "a pink light"),
    ("Christmas", "#B86B32", "gingerbread"),
    ("Christmas", "#FFFDF8", "icing on gingerbread"),
    ("Christmas", "#3E5A4A", "the wire the lights hang on"),
    ("Christmas", "#173A2B", "the night in the profile effect, held low on purpose"),
    ("Kwanzaa", "#D2342E", "a red candle and the mkeka's red"),
    ("Kwanzaa", "#2E2622", "the black candle, outlined in the theme's light"),
    ("Kwanzaa", "#2F9E4E", "a green candle and the mkeka's green"),
    ("Kwanzaa", "#8A5A2E", "the kinara's wood"),
    ("Kwanzaa", "#5E3A1A", "the kinara's wood in shade"),
    ("Kwanzaa", "#FFC845", "a candle's flame"),
    ("Kwanzaa", "#FFE2A0", "a flame's glow, at a sixth"),
    ("Kwanzaa", "#E2B13C", "the mkeka's gold and the unity cup"),
    ("Kwanzaa", "#E8B830", "an ear of corn, the muhindi"),
    ("Kwanzaa", "#B9A06A", "a corn husk"),
    ("Kwanzaa", "#F28A1E", "a fruit in the harvest, the mazao"),
    ("Kwanzaa", "#2A1E14", "the evening in the profile effect, held low on purpose"),
    ("New Year’s", "#F5C84C", "gold confetti and a streamer"),
    ("New Year’s", "#DDE3EE", "silver confetti and the clock's face"),
    ("New Year’s", "#FF6FB5", "a pink firework and confetti"),
    ("New Year’s", "#5BE0F0", "a cyan firework and confetti"),
    ("New Year’s", "#A98BFF", "a violet firework and confetti"),
    ("New Year’s", "#7EEA8E", "a green firework and confetti"),
    ("New Year’s", "#FFA552", "an orange firework and confetti"),
    ("New Year’s", "#C9A33A", "the clock's rim"),
    ("New Year’s", "#1B1D44", "the clock's hands, on its face"),
    ("New Year’s", "#1A1E52", "the midnight in the profile effect, held low on purpose"),
    ("Valentine's Day", "#4A1233", "the evening low down, held low on purpose"),
    ("Valentine's Day", "#7A1536", "the cloth on the table and a letter's fold, held low on purpose"),
    ("Valentine's Day", "#E5304F", "a red heart, a rose and a letter's seal"),
    ("Valentine's Day", "#FF7FA5", "a pink heart and a letter"),
    ("Valentine's Day", "#FFD0DC", "a pale heart and a letter"),
    ("Valentine's Day", "#FF8C73", "a coral heart"),
    ("Valentine's Day", "#B98BE0", "a violet heart and a vase"),
    ("Valentine's Day", "#F2BE5C", "the cord the hearts hang on and a flower's middle"),
    ("Valentine's Day", "#4E9A5C", "a rose's stem and leaf"),
    ("Lunar New Year", "#5A1226", "the night low down in the profile effect and the cheer, held low on purpose"),
    ("Lunar New Year", "#E0322B", "a lantern, an envelope and the dragon"),
    ("Lunar New Year", "#A01B20", "a lantern in shade and an envelope's flap, held low on purpose"),
    ("Lunar New Year", "#F2B93B", "gold on everything"),
    ("Lunar New Year", "#B97F1E", "gold in shade"),
    ("Lunar New Year", "#FFE3A0", "a lantern's light and the dragon's pearl"),
    ("Lunar New Year", "#FFC2CF", "plum blossom"),
    ("Lunar New Year", "#F0728F", "plum blossom's heart and a petal"),
    ("Lunar New Year", "#7A4B38", "the plum branch"),
    ("Lunar New Year", "#F58A1F", "a tangerine"),
    ("Lunar New Year", "#3E8E4A", "a tangerine's leaf"),
    ("Lunar New Year", "#2FA88A", "the dragon's mane and fins"),
    ("Lunar New Year", "#2A0910", "the dragon's eye, on its white, held low on purpose"),
]
for _theme, _hex, _what in CB_ORNAMENT:
    ORNAMENT.setdefault(_hex.lower(), f"cb, {_theme}: {_what}, "
                        f"{ratio(_hex, CB_SCHEMES[_theme]['case']):.2f} on its case. A drawing in "
                        "the radio's trim, aria-hidden, and it carries no word.")

for _name, (_ground, _inks) in CHEERS.items():
    for _ink, _hex in _inks.items():
        ORNAMENT.setdefault(_hex.lower(), f"seasonal cheer, {_name}: its {_ink}, {ratio(_hex, _inks[_ground]):.2f} on the "
                            f"{_ground} behind it. Part of a picture, aria-hidden, and it carries no word.")

# PROFILE EFFECTS IN PALETTES OF THEIR OWN (2026-10-19). Each ink below is only
# ever part of a scene drawn over somebody's profile, aria-hidden and carrying no
# word, so it is ornament; its measurement on its own scene's ground is worked out
# here rather than typed, so a changed ground cannot leave a stale number.
PFX_ORNAMENT = [
    ("Howling Wolf", "the night sky", "#0D1830", [
        ("#0D1830", "the night sky itself"),
        ("#1C2D4E", "the sky low down, laid over the night"),
        ("#F1EEDA", "the full moon"),
        ("#D3CFB6", "the seas on the moon"),
        ("#A8BCDD", "the moon's halo and the howl going out towards it, laid thin"),
        ("#DCE5F6", "a star"),
        ("#33476B", "thin cloud across the moon"),
        ("#070D1A", "the far ridge, the wolf's open mouth and its nose, held low on purpose"),
        ("#141E31", "the crag the wolf sits on, its top edged in the moon's light"),
        ("#0A1222", "a pine on the ridge, held low on purpose"),
        ("#2C3648", "the wolf, a silhouette against the moon"),
        ("#56657E", "the wolf's chest and ear"),
        ("#C3D2E8", "the moon's light along the wolf's front and the crag"),
    ]),
    ("Starward Dreaming", "the night sky", "#0A0A22", [
        ("#0A0A22", "the night sky itself"),
        ("#04040F", "the sky darkening to the trees"),
        ("#2E3168", "the Milky Way, blurred"),
        ("#6A70B4", "the bright core of the Milky Way, blurred"),
        ("#F5F2FF", "a white star"),
        ("#A9B8FF", "a blue star"),
        ("#FFE2AE", "a warm star, and an ember become one"),
        ("#030409", "the woods and the crowns round the clearing, held low on purpose"),
        ("#170F19", "a trunk, held low on purpose"),
        ("#8E4628", "the fire's light up a trunk"),
        ("#D2763A", "the fire's light at a trunk's foot"),
        ("#FF9B3D", "a flame"),
        ("#FFD47E", "the heart of a flame"),
        ("#E0502A", "the foot of a flame"),
        ("#FFB65C", "an ember"),
        ("#FF8A3A", "the fire's glow and an ember's, laid thin and blurred"),
    ]),
    ("Leaping Dolphins", "the sea", "#1B2B50", [
        ("#2E2350", "the sky high up"),
        ("#C24F6E", "the sunset's rose"),
        ("#F59A55", "the sky at the horizon, and the horizon line"),
        ("#FFD983", "the sun"),
        ("#FFB24E", "the sun's edge and its glow"),
        ("#1B2B50", "the sea itself"),
        ("#2C4677", "the sea near the horizon, and its swell"),
        ("#FFCB78", "a dapple of sunlight on the sea, and the sun along a dolphin's back"),
        ("#F68D6D", "a rosier dapple, and a streak of cloud"),
        ("#3A4868", "a dolphin, carried by its outline"),
        ("#A7B2CB", "a dolphin's belly"),
        ("#121A33", "a dolphin's outline and eye, held low on purpose"),
        ("#EDF2FA", "spray where a dolphin breaks the surface"),
        ("#1A1430", "a gull against the sunset"),
    ]),
    ("Autumn Falls", "the afternoon sky", "#F7D9A0", [
        ("#F7D9A0", "the afternoon sky itself"),
        ("#F2B872", "the warmer sky low down"),
        ("#4B2F1F", "the tree's bark"),
        ("#7A4E33", "the light down the bark"),
        ("#C93A2B", "a red leaf"),
        ("#E8772B", "an orange leaf"),
        ("#F2B43C", "a gold leaf, and an acorn"),
        ("#F6D55E", "a yellow leaf"),
        ("#96471F", "a rust leaf, and the far trees, laid thin"),
        ("#6E3B1E", "the inside of a pile of leaves, an acorn's cup"),
        ("#6F8B3B", "the grass"),
        ("#2B1A12", "every outline, a face's eyes and smile"),
        ("#FFF0C8", "the low sun's light, blurred"),
        ("#F4D7C2", "a child's skin"),
        ("#E3B590", "a child's skin"),
        ("#C48C63", "a child's skin"),
        ("#92603F", "a child's skin"),
        ("#5D3A27", "a child's skin"),
        ("#22170F", "a child's hair"),
        ("#6B3A1E", "a child's hair"),
        ("#D8A441", "a child's hair"),
        ("#A8402A", "a child's hair"),
        ("#2E8686", "a child's jumper"),
        ("#3E6DB0", "a child's jumper, and the ear defenders"),
        ("#7B4F9C", "a child's jumper"),
        ("#D25A7A", "a child's jumper, and the ties in a child's bunches"),
        ("#2F4E7A", "the wheelchair's frame and hand rims"),
    ]),
]
for _effect, _where, _ground, _inks in PFX_ORNAMENT:
    for _hex, _what in _inks:
        ORNAMENT.setdefault(_hex.lower(), f"profile effect {_effect}: {_what}, "
                            f"{ratio(_hex, _ground):.2f} on {_where}. Drawn over a profile, "
                            "aria-hidden, and it carries no word.")

# MEASURED MEANS "IN A PAIR", not "appears somewhere in this file". The first
# version scanned the whole source, which meant the ORNAMENT list below counted
# its own entries as measured and the check passed while doing nothing at all --
# a vacuous green, which is worse than the printed note it replaced. Tested by
# adding a colour to :root and watching it refuse.
measured = {c.lower() for fg, bg, _, _ in PAIRS for c in (fg, bg)}
stray = [h for h in sorted(declared() - measured)
         if h not in ORNAMENT and h not in VIA_COMPOSITE and h not in IMPORTED_ORNAMENT]
if stray:
    print("\nREFUSING: declared in love.css's :root and measured nowhere here:")
    for h in stray:
        print("   " + h)
    print("\nMeasure it, or name it in ORNAMENT or VIA_COMPOSITE with what it is\n"
          "and what it measured.\n"
          "A colour this file has never seen is a colour nothing is checking.")
    sys.exit(1)

sys.exit(1 if fails else 0)
