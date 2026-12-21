"""Building blocks for the game's models.

Units: 1 = one tile. Z is up and the front faces -Y, which becomes +Z in the game.
Most models are one mesh; the penguin also has limbs, and rooms have marked places.
Colors are stored on the faces, with up to four materials: "body" (plain), "glow" (lit
windows and lamps), "glass" (see-through) and "tint" (recolored by the game).
A model is built at one of two qualities from the same script: "full" to judge its
likeness, and "web" for the game.
"""

import itertools
import math
from contextlib import contextmanager

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector, noise

MATERIALS = ("body", "glow", "tint", "glass")

SNOW = "#f6faff"
SNOW_SHADE = "#cfdcf2"
SEA_LEVEL = -0.3
"""The top of the sea, SEA_LEVEL in src/sim/grid.ts: the island's snow is at 0."""


def coast_height(out):
    """The height of the island's beach so far out from the edge of its snow."""
    for (a, za, _), (b, zb, _) in itertools.pairwise(BEACH):
        if out <= b:
            return za + (zb - za) * max(0, out - a) / (b - a)
    return BEACH[-1][1]


ISLAND_SNOW = "#eef6fd"
"""The island's own snow, as src/render/island.ts colours it on average, between its brightest and its drifts' shade."""
BEACH = ((0.0, 0.0, "#f4faff"), (0.12, -0.03, "#f3efe4"), (0.4, SEA_LEVEL, "#e6dcc6"), (0.9, SEA_LEVEL - 0.4, "#d2c6ad"))
"""The island's beach, from its snow down into the sea: how far out from the edge of the snow, how high, and the colour.
Keep it in step with COAST_RINGS in src/render/island.ts, so that a shore place's own beach matches the island's."""
SHORE_TOP = -0.006
"""The top of a shore place's own ground: a little under the island's snow, so that wherever the island's snow is
there, it shows, and the place's ground shows only where it reaches out past the island's snow over its beach."""
SHORE_BANK = tuple((out, coast_height(out + 0.024)) for out in (0.096, 0.376, 0.47))
"""How far out from the edge of a shore place's own ground each ring of its bank is, and how high. The bank is the
island's beach from where that has come down to SHORE_TOP, 0.024 out from the snow, with a ring wherever that has one."""
GLASS = "#93d3e8"


def rgba(color):
    """Turns '#rrggbb' into the four numbers a color layer takes. Those store screen colors, so nothing is converted."""
    return (*[int(color[i : i + 2], 16) / 255 for i in (1, 3, 5)], 1.0)


class Model:
    """A model being built. Each method adds a shape at the place set by at(), and finish() puts the result in the scene."""

    def __init__(self, quality):
        assert quality in ("full", "web")
        self.full = quality == "full"
        self.bm = bmesh.new()
        self.bm.loops.layers.color.new("Color")
        self._matrix = Matrix()
        self.limbs = []
        """Parts the game moves by themselves, as (name, shape, joint)."""
        self.places = []
        """Marked places, as (kind, matrix): where penguins walk and what they do there."""
        self.flare = 0
        """How much wider everything gets per unit of height, for a cartoon look."""
        self.stretch = 1
        """Scales the finished height."""

    def q(self, full, web):
        """Returns `full` for the detailed version and `web` for the light one in the game."""
        return full if self.full else web

    @contextmanager
    def at(
        self,
        x: float = 0,
        y: float = 0,
        z: float = 0,
        turn: float = 0,
        tilt: float = 0,
        lean: float = 0,
        scale: float = 1,
    ):
        """Moves everything made inside: turn around Z, tilt around X, lean around Y (degrees)."""
        before = self._matrix
        angles = Euler([math.radians(a) for a in (tilt, lean, turn)])
        self._matrix = before @ Matrix.Translation((x, y, z)) @ angles.to_matrix().to_4x4() @ Matrix.Scale(scale, 4)
        try:
            yield
        finally:
            self._matrix = before

    @contextmanager
    def limb(self, name, x, y, z):
        """Keeps everything made inside as a part of its own, which the game turns around the given joint."""
        body, self.bm = self.bm, bmesh.new()
        self.bm.loops.layers.color.new("Color")
        try:
            yield
        finally:
            self.limbs.append((name, self.bm, self._matrix @ Vector((x, y, z))))
            self.bm = body

    def _commit(self, part, color, material="body", smooth=False, blend=False):
        """Colors a finished part and adds it. `color` is a hex string or a function of a face, or with `blend` a
        function of a corner's point, so that colours blend across each face from one corner to the next."""
        part.normal_update()
        layer = part.loops.layers.color.new("Color")
        for face in part.faces:
            shade = None if blend else rgba(color(face) if callable(color) else color)
            face.material_index = MATERIALS.index(material)
            face.smooth = smooth
            for loop in face.loops:
                loop[layer] = rgba(color(loop.vert.co)) if blend else shade
        part.transform(self._matrix)
        mesh = bpy.data.meshes.new("part")
        part.to_mesh(mesh)
        part.free()
        self.bm.from_mesh(mesh)
        bpy.data.meshes.remove(mesh)

    def spot(self, kind, x=0, y=0, z=0, turn=0):
        """Marks a place in a room where a penguin can do something, facing -Y unless turned."""
        with self.at(x, y, z, turn=turn):
            self.places.append((kind, self._matrix.copy()))

    def aisle(self, *points):
        """The line penguins walk along between spots. It starts where they come in."""
        for point in points:
            self.spot("aisle", *point)

    # --- solids; all stand on (0, 0, 0) unless moved with at() ---

    def box(self, w, d, h, color, bevel: float = 0, top=(1, 1), **kw):
        """A block; `top` scales its upper face to taper it."""
        part = bmesh.new()
        bmesh.ops.create_cube(part, size=1)
        for v in part.verts:
            s = top if v.co.z > 0 else (1, 1)
            v.co = Vector((v.co.x * w * s[0], v.co.y * d * s[1], (v.co.z + 0.5) * h))
        # Small bevels can't be seen in the game, so the web version skips them.
        if bevel and (self.full or bevel > 0.04):
            bmesh.ops.bevel(part, geom=part.edges[:], offset=bevel, segments=self.q(3, 1), affect="EDGES", profile=0.5)
        self._commit(part, color, **kw)

    def loft(self, rings, color, open_ends=(False, False), **kw):
        """Joins rings of points into a solid, like skin over ribs.

        List each ring counter-clockwise as seen from the last ring's end. A ring of one point makes a tip.
        `open_ends` leaves out the face across the first or the last ring, where it would be hidden inside something.
        """
        part = bmesh.new()
        rings = [[part.verts.new(p) for p in ring] for ring in rings]
        for low, high in itertools.pairwise(rings):
            count = max(len(low), len(high))
            for i in range(count):
                j = (i + 1) % count
                corners = [low[i % len(low)], low[j % len(low)], high[j % len(high)], high[i % len(high)]]
                part.faces.new(list(dict.fromkeys(corners)))
        # Made, then removed if asked, so that the inside-out check below sees a closed solid.
        ends = []
        if len(rings[0]) > 1:
            ends.append((part.faces.new(rings[0][::-1]), open_ends[0]))
        if len(rings[-1]) > 1:
            ends.append((part.faces.new(rings[-1]), open_ends[1]))
        if part.calc_volume(signed=True) < -1e-9:
            raise ValueError("this loft is inside out: list its rings the other way around")
        for face, leave_out in ends:
            if leave_out:
                part.faces.remove(face)
        self._commit(part, color, **kw)

    def sheet(self, rows, color, **kw):
        """An open surface through rows of points.

        Seen from outside, each row runs left to right and lies above the one before.
        """
        part = bmesh.new()
        rows = [[part.verts.new(p) for p in row] for row in rows]
        for low, high in itertools.pairwise(rows):
            for i in range(len(low) - 1):
                part.faces.new((low[i], low[i + 1], high[i + 1], high[i]))
        self._commit(part, color, **kw)

    def lathe(self, profile, color, sides=None, smooth=True, squash: float = 1, **kw):
        """Spins (radius, height) points around Z. A radius of 0 closes an end. `squash` flattens it front to back."""
        sides = sides or self.q(48, 12)
        angles = [2 * math.pi * (i + 0.5) / sides for i in range(sides)]
        rings = [[(r * math.cos(a), r * math.sin(a) * squash, z) for a in angles] if r else [(0, 0, z)] for r, z in profile]
        self.loft(rings, color, smooth=smooth, **kw)

    def cyl(self, r, h, color, top=None, sides=None, smooth=False, **kw):
        """An upright cylinder, or a cone when `top` gives a different upper radius."""
        self.lathe([(r, 0), (r if top is None else top, h)], color, sides=sides, smooth=smooth, **kw)

    def ball(self, r, color, scale=(1, 1, 1), sides=None, **kw):
        """Centered on the origin, unlike the other solids."""
        sides = sides or self.q(40, 10)
        part = bmesh.new()
        bmesh.ops.create_uvsphere(part, u_segments=sides, v_segments=max(4, sides // 2), radius=r)
        for v in part.verts:
            v.co = Vector(a * b for a, b in zip(v.co, scale))
        self._commit(part, color, smooth=True, **kw)

    def slab(self, points, depth, color, back_face=False, **kw):
        """An outline in X and Z, given counter-clockwise from the front, made `depth` thick toward the back.
        Most stand against a wall, so the web version only has a back face when asked."""
        part = bmesh.new()
        front = [part.verts.new((x, 0, z)) for x, z in points]
        back = [part.verts.new((x, depth, z)) for x, z in points]
        part.faces.new(front)
        if back_face or self.full:
            part.faces.new(back[::-1])
        for i in range(len(points)):
            j = (i + 1) % len(points)
            part.faces.new((front[j], front[i], back[i], back[j]))
        self._commit(part, color, **kw)

    def tube(self, points, r, color, sides=None, **kw):
        """A round bar through a list of points."""
        sides = sides or self.q(12, 5)
        pts = [Vector(p) for p in points]
        rings = []
        along = pts[1] - pts[0]
        frame = along.to_track_quat("Z", "Y").to_matrix()
        for i, p in enumerate(pts):
            # Bend the frame along with the bar, so the bar never twists.
            before, along = along, pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
            frame = before.rotation_difference(along).to_matrix() @ frame
            angles = [2 * math.pi * k / sides for k in range(sides)]
            rings.append([p + frame @ Vector((r * math.cos(a), r * math.sin(a), 0)) for a in angles])
        self.loft(rings, color, smooth=True, **kw)

    def text(self, text, size, color, depth=0.03, bold=0.02, width=None, vertical=False, **kw):
        """Raised lettering facing -Y, centered on the origin. `size` is the height of a capital."""
        if vertical:
            for i, letter in enumerate(text):
                with self.at(z=size * 1.22 * ((len(text) - 1) / 2 - i)):
                    self.text(letter, size, color, depth, bold, width, **kw)
            return
        curve = bpy.data.curves.new("text", "FONT")
        curve.body = text
        curve.align_x = "CENTER"
        curve.resolution_u = self.q(4, 2)
        curve.offset = bold
        curve.fill_mode = "FRONT"
        curve.extrude = self.q(0.5, 0.5 if depth > 0.015 else 0)
        obj = bpy.data.objects.new("text", curve)
        part = bmesh.new()
        part.from_mesh(obj.to_mesh())
        curve_depth = 0.5 if curve.extrude else 1
        bpy.data.objects.remove(obj)
        bpy.data.curves.remove(curve)
        xs = [v.co.x for v in part.verts]
        scale = size / CAPITAL
        stretch = width / (max(xs) - min(xs)) if width else scale
        middle = (max(xs) + min(xs)) / 2
        for v in part.verts:
            v.co = Vector(((v.co.x - middle) * stretch, -(v.co.z + curve_depth) * depth, (v.co.y - CAPITAL / 2) * scale))
        self._commit(part, color, **kw)

    # --- things the buildings share ---

    def snow(self, w, d, h, drip=0.06, seed: float = 0, corner=0.3, detail: float = 1):
        """Snow lying on a w by d surface: rounded, with a wavy edge hanging a little over the side."""
        n = self.q(96, max(8, round(16 * detail)))
        radius = min(w, d) * corner
        inward = min(0.16, 0.3 * min(w, d))

        def wave(x, y):
            return noise.noise(Vector((x * 4.3 + seed * 7.3, y * 4.3 - seed * 2.1, seed * 1.7 + 0.5)))

        # (how far outside the edge, height); the first row is the hanging edge.
        rows = [(0.012, None), (0.03, h * 0.3), (-inward * 0.35, h * 0.85), (-inward, h)]
        if not self.full:
            rows = [rows[0], rows[2]]
        rings = []
        for grow, height in rows:
            ring = []
            for x, y in _rounded(w / 2 + grow, d / 2 + grow, max(0.005, radius + grow), n):
                swell = wave(x, y)
                z = -drip * max(0.1, 0.6 + 1.5 * swell) if height is None else height * (1 + 0.14 * swell)
                ring.append((x, y, z))
            rings.append(ring)
        rings.append([(0, 0, h * 1.08)])
        self.loft(rings, lambda f: SNOW_SHADE if f.normal.z < 0.2 else SNOW, smooth=True)

    def gable(self, w, d, rise, color, thick=0.05, over=0.1):
        """A roof of two slopes meeting in a ridge that runs front to back. The origin is between the eaves."""
        slope = math.hypot(w / 2, rise) + over
        angle = math.degrees(math.atan2(rise, w / 2))
        for side in (-1, 1):
            with self.at(z=rise, lean=side * angle), self.at(side * slope / 2):
                self.box(slope, d, thick, color)
        with self.at(z=rise + thick * 0.55):
            self.box(thick * 2, d + 0.01, thick, color)

    def ring(self, r, thick, color):
        """A swimming-ring shape lying flat."""
        n, sides = self.q(28, 9), self.q(12, 5)
        part = bmesh.new()
        rows = []
        for a in (2 * math.pi * k / n for k in range(n)):
            spots = ((r + thick * math.cos(b), thick + thick * math.sin(b)) for b in (2 * math.pi * k / sides for k in range(sides)))
            rows.append([part.verts.new((out * math.cos(a), out * math.sin(a), z)) for out, z in spots])
        for k, row in enumerate(rows):
            after = rows[(k + 1) % n]
            for i in range(sides):
                j = (i + 1) % sides
                part.faces.new((row[i], after[i], after[j], row[j]))
        self._commit(part, color, smooth=True)

    def awning(self, w, reach, drop, colors, stripes, frill=0.07):
        """Striped cloth sloping down and forward from the origin."""
        thick = 0.03
        step = w / stripes
        for i in range(stripes):
            x = -w / 2 + step * (i + 0.5)
            color = colors[i % len(colors)]
            part = bmesh.new()
            rows = [(0, 0), (-reach * 0.55, -drop * 0.42), (-reach, -drop)]
            tops = [[part.verts.new((x + side * step / 2, y, z)) for side in (-1, 1)] for y, z in rows]
            lows = [[part.verts.new((x + side * step / 2, y, z - thick)) for side in (-1, 1)] for y, z in rows]
            for a, b in itertools.pairwise(tops):
                part.faces.new((b[0], b[1], a[1], a[0]))
            for a, b in itertools.pairwise(lows):
                part.faces.new((a[0], a[1], b[1], b[0]))
            for side in (0, 1):
                for k in range(2):
                    quad = (tops[k][side], lows[k][side], lows[k + 1][side], tops[k + 1][side])
                    part.faces.new(quad if side == 0 else quad[::-1])
            self._commit(part, color)
            n = self.q(10, 3)
            edge = [(-math.cos(math.pi * k / n) * step / 2, -math.sin(math.pi * k / n) * frill) for k in range(n + 1)]
            with self.at(x, -reach, -drop):
                self.slab([*edge, (step / 2, thick * 0.3), (-step / 2, thick * 0.3)], 0.015, color)

    def window(self, w, h, frame, pane="#fdf2a0", bars=(1, 1), arch: float = 0, sill=None, border=0.035, depth=0.05):
        """A lit window on a wall facing -Y, centered on its bottom edge. `arch` rounds the top by that height."""

        def outline(grow):
            half = w / 2 + grow
            points = [(-half, -grow), (half, -grow), (half, h - arch)]
            n = self.q(16, 4)
            if arch:
                points += [(half * math.cos(t), h - arch + (arch + grow) * math.sin(t)) for t in (math.pi * k / n for k in range(1, n))]
                points.append((-half, h - arch))
            else:
                points[2] = (half, h + grow)
                points.append((-half, h + grow))
            return points

        with self.at(y=-depth):
            self.slab(outline(border), depth, frame)
        with self.at(y=-depth - 0.004):
            self.slab(outline(0), depth, pane, material="glow")
        bar = border * 0.55
        for i in range(1, bars[0] + 1):
            x = -w / 2 + w * i / (bars[0] + 1)
            with self.at(x, -depth - 0.008):
                self.box(bar, 0.02, h - arch * (0.04 if bars[0] == 1 else 0.35), frame)
        for i in range(1, bars[1] + 1):
            with self.at(0, -depth - 0.006, h * i / (bars[1] + 1) - bar / 2):
                self.box(w, 0.018, bar, frame)
        if sill:
            with self.at(0, -depth / 2 - 0.02, -border - 0.03):
                self.box(w + border * 3, depth + 0.06, 0.035, sill, bevel=0.008)

    def door(self, w, h, frame, leaf, pane="#fdf2a0", leaves=1, glass=(0.5, 0.55), handle="#d9d9d9"):
        """A door on a wall facing -Y, standing on the origin. `glass` is the pane's share of a leaf."""
        self.box(w + 0.1, 0.05, h + 0.05, frame)
        one = w / leaves
        for i in range(leaves):
            x = -w / 2 + one * (i + 0.5)
            with self.at(x, -0.02):
                self.box(one - 0.012, 0.05, h, leaf)
                with self.at(y=-0.006, z=h * (0.94 - glass[1])):
                    self.box(one * glass[0], 0.05, h * glass[1], pane, material="glow")
                side = 1 if i == 0 else -1
                with self.at(side * one * 0.36, -0.035, h * 0.4):
                    self.box(0.022, 0.03, h * 0.16, handle)

    def bush(self, w, d, h, color="#5d9478", light="#a5d0b0", seed: float = 0):
        """A row of leafy clumps."""
        count = max(2, round(w / h * self.q(1.9, 1.2)))
        for i in range(count):
            size = h * (0.56 + 0.1 * math.sin(seed + i * 2.4))
            with self.at(-w / 2 + w * (i + 0.5) / count, 0.18 * d * math.sin(i * 3 + seed), size * 0.8):
                self.ball(size, lambda f: light if f.normal.z > 0.6 else color, scale=(1.05, min(1.1, d / h), 1), sides=self.q(20, 6))

    def finish(self, name):
        """Turns everything made so far into an object in the scene, with its limbs and places beside it."""
        if not self.full:  # nobody looks up from below the ground
            hidden = [f for f in self.bm.faces if f.normal.z < -0.95]
            bmesh.ops.delete(self.bm, geom=hidden, context="FACES")
        for v in self.bm.verts:
            v.co.x *= 1 + self.flare * v.co.z
            v.co.y *= 1 + self.flare * v.co.z
            v.co.z *= self.stretch
        for limb, shape, joint in self.limbs:
            shape.transform(Matrix.Translation(-joint))
            _add_object(limb, shape).location = joint
        for i, (kind, matrix) in enumerate(self.places):
            place = bpy.data.objects.new(f"{kind}-{i}", None)
            place.matrix_world = matrix
            bpy.context.scene.collection.objects.link(place)
        return _add_object(name, self.bm)


def _add_object(name, shape):
    """Puts a finished shape in the scene, with only the materials it uses."""
    mesh = bpy.data.meshes.new(name)
    shape.to_mesh(mesh)
    shape.free()
    used = sorted({p.material_index for p in mesh.polygons})
    for index in used:
        mesh.materials.append(_material(MATERIALS[index]))
    for polygon in mesh.polygons:
        polygon.material_index = used.index(polygon.material_index)
    mesh.color_attributes.active_color_index = 0
    mesh.color_attributes.render_color_index = 0
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


# Height of a capital in Blender's built-in font, at size 1.
CAPITAL = 0.69


def inset(points, by):
    """The outline moved `by` inward (outward if negative), each point along the normal of the line between its two
    neighbours."""
    result = []
    for i, (x, y) in enumerate(points):
        (ax, ay), (bx, by_) = points[i - 1], points[(i + 1) % len(points)]
        nx, ny = -(by_ - ay), bx - ax  # pointing inward for a counter-clockwise outline
        length = math.hypot(nx, ny) or 1
        result.append((x + nx / length * by, y + ny / length * by))
    return result


def beach_color(z):
    """The colour of the island's beach at a height, blended between the heights BEACH gives."""
    if z >= BEACH[0][1]:
        return BEACH[0][2]
    for (_, high, upper), (_, low, lower) in itertools.pairwise(BEACH):
        if z >= low:
            t = (high - z) / (high - low)
            a, b = rgba(upper), rgba(lower)
            return "#" + "".join(f"{round((a[k] + (b[k] - a[k]) * t) * 255):02x}" for k in range(3))
    return BEACH[-1][2]


def _spline(a, b, c, d, t):
    """The point `t` of the way from `b` to `c` on the smooth (Catmull-Rom) curve that comes from `a` and goes on to `d`."""
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3)


def loop(points, count):
    """`count` points round a smooth closed curve through the given ones, in their order."""
    result = []
    n = len(points)
    for k in range(count):
        t = k / count * n
        i = int(t)
        a, b, c, d = (Vector((*points[(i + o) % n], 0)) for o in (-1, 0, 1, 2))
        p = _spline(a, b, c, d, t - i)
        result.append((p.x, p.y))
    return result


def shore(m, outline):
    """A shore place's own ground, shaped like a little headland of the island's beach: flat at SHORE_TOP inside a
    smooth closed curve through the `outline` points, given counter-clockwise from above, with SHORE_BANK round it.

    Where the place stands, the island's own snow or beach or sea is there too, at heights of its own: whichever is
    higher shows. So the bank should be under the island's snow (at 0) or water (SEA_LEVEL) by the edge of the place's
    tiles, wherever the island could have them there: tests/unit/grid.test.ts holds the edge of the island's snow between
    0.88 behind the place's middle and 0.5 in front of it. It is flattened against that edge where it would go beyond."""
    half = 2.0  # from the middle of a place of 4 by 4 tiles to its edge
    edge = loop(outline, m.q(96, 56))

    def ring(out, z):
        return [(max(-half, min(half, x)), max(-half, min(half, y)), z) for x, y in inset(edge, -out)]

    rings = [ring(out, z) for out, z in reversed(SHORE_BANK)] + [ring(0, SHORE_TOP)]
    m.loft(rings, lambda point: beach_color(point.z), open_ends=(True, True), smooth=True, blend=True)
    m.loft([ring(0, SHORE_TOP - 0.005), ring(0, SHORE_TOP)], ISLAND_SNOW, open_ends=(True, False))


def sag(points, droop, per_span=6):
    """Points along a wire hung between the given ones, dipping by `droop` in the middle of each span."""
    result = []
    for a, b in itertools.pairwise(points):
        a, b = Vector(a), Vector(b)
        for k in range(per_span):
            t = k / per_span
            p = a.lerp(b, t)
            p.z -= droop * 4 * t * (1 - t)
            result.append(tuple(p))
    result.append(tuple(points[-1]))
    return result


def curve(points, count):
    """`count` points along a smooth curve through the given ones."""
    pts = [Vector(p) for p in points]
    pts = [2 * pts[0] - pts[1], *pts, 2 * pts[-1] - pts[-2]]
    result = []
    for k in range(count):
        t = k / (count - 1) * (len(points) - 1)
        i = min(int(t), len(points) - 2)
        a, b, c, d = pts[i : i + 4]
        result.append(tuple(_spline(a, b, c, d, t - i)))
    return result


def _rounded(half_w, half_d, radius, count):
    """Evenly spread points around a rectangle with round corners, counter-clockwise."""
    radius = min(radius, half_w, half_d)
    flat_w, flat_d, arc = 2 * (half_w - radius), 2 * (half_d - radius), math.pi * radius / 2
    sides = [(flat_d, half_w, -flat_d / 2), (flat_w, half_d, flat_w / 2), (flat_d, -half_w, flat_d / 2), (flat_w, -half_d, -flat_w / 2)]
    total = 2 * (flat_w + flat_d) + 4 * arc
    points = []
    for k in range(count):
        along = total * (k + 0.5) / count
        for i, (length, edge, start) in enumerate(sides):
            if along <= length:
                move = along if i in (0, 3) else -along
                points.append((edge, start + move) if i % 2 == 0 else (start + move, edge))
                break
            along -= length
            if along <= arc:
                angle = math.pi / 2 * (i + along / arc)
                cx = (half_w - radius) * (1 if i in (0, 3) else -1)
                cy = (half_d - radius) * (1 if i in (0, 1) else -1)
                points.append((cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
                break
            along -= arc
    return points


def _material(name):
    """The scene's material with that name, made the first time it is needed."""
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.85
    color = nodes.new("ShaderNodeVertexColor")
    color.layer_name = "Color"
    links.new(color.outputs["Color"], shader.inputs["Base Color"])
    if name == "glow":
        links.new(color.outputs["Color"], shader.inputs["Emission Color"])
        shader.inputs["Emission Strength"].default_value = 0.45
    return material
