"""Dark, with a glowing dance floor, a DJ on a round stage and sofas at the sides."""

import math

import decor as d
import furniture as f
from furniture import D, H, W

DARK, DARKER = "#2c2f48", "#1c1d30"
CYAN, PINK = "#3fe0f0", "#f03ad0"
TILES = ("#f03ad0", "#ff9a1e", "#ffee2e", "#c8f03a", "#f0281e")


def build(m):
    f.floor(m, ("#44546a",), tile=W)
    f.walls(m, DARK, DARKER, door=(-2.3, 0.6, 1.2))
    m.aisle(
        (-2.25, 0.95), (-1.95, 0.5), (-1.9, -0.6), (-1.65, -1.98), (-0.45, -1.98), (0.25, -1.98), (1.65, -1.98), (1.7, -1.355), (1.72, -0.7)
    )
    m.side_way("floora", (-1.05, -0.41), (-0.35, -0.41))  # between the rows of those who dance
    m.side_way("floorb", (1.05, -0.41), (0.35, -0.41))
    m.side_way("lounge", (1.75, 0.2), (2.5, 0.72))
    m.side_way("sofaa", (1.8, -0.645), (2.19, -0.645), (2.61, -0.645))
    m.side_way("sofab", (1.8, -1.355), (2.19, -1.355), (2.61, -1.355))

    # The dance floor.
    with m.at(0, -0.74):
        corners = [(1.62, 0.6), (1.14, 1.11), (-1.14, 1.11), (-1.62, 0.6), (-1.62, -0.6), (-1.14, -1.11), (1.14, -1.11), (1.62, -0.6)]
        m.loft([[(x, y, z) for x, y in corners] for z in (0, 0.05)], "#24262f")
        for i in range(6):
            for j in range(4):
                color = TILES[(i * 2 + j * 3) % 5]
                with m.at(-1.27 + i * 0.508, -0.77 + j * 0.513, 0.05):
                    if i in (0, 5) and j in (0, 3):  # cut off
                        x, y = (0.23 if i == 0 else -0.23), (0.2325 if j == 0 else -0.2325)
                        cut = [(x, y), (-x, y), (x, -y)] if x * y > 0 else [(x, y), (x, -y), (-x, y)]
                        m.loft([[(*p, z) for p in cut] for z in (0, 0.012)], color, material="glow")
                    else:
                        m.box(0.46, 0.465, 0.012, color, material="glow")  # the game lights these up in time
        for i in range(12):  # all facing the player, and nobody right behind another
            m.spot("dance", -1.15 + (i % 4) * 0.7 + (i // 4 % 2) * 0.2, -0.72 + (i // 4) * 0.7, 0.06)

    # The DJ's stage, with a wall of screens behind.
    with m.at(0, 1.5):
        m.cyl(1.15, 0.16, "#5b6a80", sides=36, top=1.1)
        with m.at(0, -0.35, 0.16):
            m.box(1.1, 0.34, 0.24, DARKER, bevel=0.03)
            with m.at(0, -0.175, 0.03):
                m.box(0.86, 0.02, 0.18, CYAN, material="glow")
                with m.at(0, -0.014, 0.09):
                    m.text("DISCO", 0.11, DARKER, depth=0.01)
            for s in (-1, 1):
                with m.at(s * 0.33, 0, 0.24):
                    m.cyl(0.14, 0.025, "#14141c", sides=18)
                    with m.at(z=0.025):
                        m.cyl(0.05, 0.005, PINK, sides=12, material="glow")
    with m.at(0, 1.5, 0.16):
        m.box(0.7, 0.3, 0.14, DARKER)
        m.spot("staff", z=0.14)
    with m.at(0, D / 2 - 0.05, 0.75):
        m.box(1.5, 0.08, 0.8, "#14141c")
        for k in range(9):
            with m.at(-0.62 + k * 0.155, -0.05, 0.08):
                m.box(0.1, 0.01, 0.14 + 0.5 * abs(math.sin(k * 1.7 + 0.5)), (CYAN, PINK, "#8a5af0")[k % 3], material="glow")
    for s in (-1, 1):
        with m.at(s * 1.3, 1.75, turn=-s * 14):
            f.speaker(m, 0.95)
        with m.at(s * 1.62, D / 2 - 0.12):
            for z in range(7):
                with m.at(z=z * 0.26):
                    m.cyl(0.11, 0.2, CYAN, sides=14, material="glow")
                with m.at(z=z * 0.26 + 0.2):
                    m.cyl(0.125, 0.06, "#4a6a8a", sides=14)
    for i in range(7):
        with m.at(-2.7 + i * 0.9, 1.9, H - 0.08, tilt=-50):
            m.cyl(0.1, 0.15, "#3a3a4a", top=0.07, sides=10)
            with m.at(z=-0.012):
                m.cyl(0.085, 0.012, TILES[i % 5], sides=10, material="glow")

    # Sofas, and a lounge corner on a pink carpet.
    with m.at(-2.85, -0.75, turn=90):
        f.sofa(m, 3, "#3d3558", "sit", dark="#2a2440")
    with m.at(2.45, 0.1):
        m.box(1.4, 4.1, 0.014, "#7a2478")
    with m.at(2.4, -1.0):
        f.round_table(m, 0.24, "#b9bec8")
        for x in (-0.07, 0.08):
            with m.at(x, 0, f.TABLE):
                f.cup(m, "#f0722e")
    with m.at(2.4, -0.34):
        f.sofa(m, 2, "#4a3a6a", "drink", dark="#2f2548")
    with m.at(2.4, -1.66, turn=180):
        f.sofa(m, 2, "#4a3a6a", "drink", dark="#2f2548")
    with m.at(W / 2, 0.9, 1.1, turn=-90):
        f.sign(m, "DANCE!", 1.2, 0.5, DARKER, "#ffffff", border=PINK, size=0.2, glow=True)
    with m.at(2.5, D / 2):
        f.stairway(m, 0.6, 1.25, "#4a6a8a", DARKER, step="#5a6068")
        m.way_to("danceLounge", 0, -0.1, 0.6)
        for s in (-1, 1):
            with m.at(s * 0.45, -0.1):
                m.cyl(0.07, 1.35, CYAN, sides=12, material="glow")
    with m.at(-2.0, D / 2, 1.45):
        f.sign(m, "EXIT", 0.44, 0.16, "#1f9a3a", "#eaffea", glow=True)
    # Mirror ball.
    with m.at(-0.8, 0.1, H - 0.05):
        m.cyl(0.008, 0.25, f.METAL, sides=4)
    with m.at(-0.8, 0.1, H - 0.2):
        m.ball(
            0.17,
            lambda face: "#ffffff" if (round(face.normal.x * 5) + round(face.normal.y * 5) + round(face.normal.z * 5)) % 2 else "#aeb9d0",
            sides=16,
        )

    # Neon on the walls: stripes, a star, notes and an arrow to the stairs.
    for s in (-1, 1):
        with m.at(s * (W / 2 - 0.02), 0, 1.68):
            m.box(0.03, 4.3, 0.04, CYAN if s < 0 else PINK, material="glow")
        with m.at(s * (W / 2 - 0.02), 0, 0.16):
            m.box(0.03, 4.3, 0.03, PINK if s < 0 else CYAN, material="glow")
    with m.at(-W / 2, 1.0, 1.1, turn=90), m.at(0, 0, 0, tilt=90):
        m.cyl(0.36, 0.03, DARKER, sides=20)
        with m.at(z=0.03):
            f.star(m, 0.3, "#ffb52e")
    with m.at(-W / 2, 0.1, 0.95, turn=90), m.at(0, -0.02, tilt=90):
        d.music_note(m, "#c8f03a", 0.5)
    with m.at(W / 2, -0.75, 1.0, turn=-90), m.at(-0.2, -0.02, tilt=90):
        d.music_note(m, CYAN, 0.6)
    with m.at(2.5, D / 2 - 0.06, 1.45):
        m.slab([(-0.2, 0), (0.2, 0), (0, 0.22)], 0.03, "#ffee2e", material="glow")
    # A shelf of bottles over the sofa, records, and more loudspeakers with their cables.
    with m.at(-W / 2, -0.95, 0.95, turn=90), m.at(0, -0.09):
        m.box(1.5, 0.18, 0.03, "#4a6a8a")
        with m.at(z=0.03):
            d.bottles(m, 13, ("#f0722e", "#3fe0f0", "#c8f03a", "#f03ad0", "#8a5af0"), h=0.2, gap=0.11)
    for x, y, turn, h in ((-2.95, 1.85, 35, 0.8), (1.95, 1.9, -12, 0.5), (-2.95, -1.95, 60, 0.5)):
        with m.at(x, y, turn=turn):
            f.speaker(m, h)
    m.way_to("boilerRoom", -2.95, 1.7, 0.75)  # the large speaker hides a ladder
    for s in (-1, 1):
        with m.at(s * 1.3, 1.75, 0.95, turn=-s * 14):
            f.speaker(m, 0.4)
        d.speaker_cable(m, [(s * 1.25, 1.5), (s * 1.5, 1.0), (s * 1.1, 0.66), (s * 0.5, 0.46)])
    with m.at(1.5, 1.05, turn=-20):
        f.crate(m, 0.34, "#4a3a6a")
        for i in range(6):
            with m.at(-0.11 + i * 0.045, 0, 0.1):
                m.box(0.02, 0.22, 0.2, TILES[i % 5])
    with m.at(0, 1.15, 0.4):
        for i in range(8):
            with m.at(-0.1 + 0.066 * (i % 4), -0.04 + 0.07 * (i // 4)):
                m.box(0.05, 0.05, 0.014, TILES[i % 5], material="glow")
    # Notes on the carpet, palms that glow and drinks.
    for x, y, turn in ((2.05, 1.2, 20), (2.75, 0.45, -25), (2.0, -1.95, 10)):
        with m.at(x, y, 0.014, turn=turn):
            d.music_note(m, "#b03ab0", 0.36)
    for x, y in ((3.0, 1.55), (3.0, -2.05), (-3.0, 0.55)):
        with m.at(x, y):
            m.lathe([(0.11, 0), (0.15, 0.26), (0, 0.24)], DARKER, sides=10)
            with m.at(z=0.24):
                d.fern(m, 0.34, CYAN, count=9)
    with m.at(2.4, -1.0, f.TABLE), m.at(0.0, 0.12):
        d.bottles(m, 2, (CYAN, PINK), h=0.14)
    for x, y, z, turn in ((-2.2, -1.4, 0, 90), (2.5, 1.1, 0.014, 0)):
        with m.at(x, y, z, turn=turn):
            d.chat(m)
