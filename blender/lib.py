"""Building blocks for the game's models.

Units: 1 = one tile. Z is up and the front faces -Y, which becomes +Z in the game.
Most models are one mesh; the penguin also has limbs, and rooms have marked places.
Colors are stored on the faces, with a few materials: "body" (plain), "glow" (lit
windows and lamps), "glass" (see-through) and "tint" (recolored by the game), and three for a lamp that goes off.
A model is built at one of two qualities from the same script: "full" to judge its
likeness, and "web" for the game.
"""

import itertools
import math
from collections import defaultdict
from contextlib import contextmanager

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector, noise
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

MATERIALS = ("body", "glow", "tint", "glass", "lamplight", "lampglass", "lampshine")
"""The last three belong to a lamp that the game turns off and on: what shines, panes in its light, and the light that it throws on
things or into the air, which is added to what is behind it."""

SNOW = "#f6faff"
SNOW_SHADE = "#cfdcf2"
SEA_LEVEL = -0.3
"""The top of the sea, SEA_LEVEL in src/sim/coast.ts: the island's snow is at 0."""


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
        self.lamps = []
        """What shines on things near it in a room, as (place, color, strength, reach)."""
        self.inside: tuple[float, float] | None = None
        """How far a room reaches to both sides and to the back, up to its walls."""
        self.flare = 0
        """How much wider everything gets per unit of height, for a cartoon look."""
        self.seen_from_below = False
        """Keeps the faces that point down, which the web version leaves out of what stands on the ground."""
        self.stretch = 1
        """Scales the finished height."""
        self.is_outdoors = False
        """A room in the open air has a sky and a sea around it, which glow, and aren't cut up to be shaded as rooms are."""
        self.is_room = False
        """Rooms are seen from near: small bevels stay, and where things meet they are shaded softly."""
        self.is_glass_clear = False
        """Light gets through glass, such as down to the bottom of a pool: what is behind it is shaded as if it weren't there."""
        self.is_glow_clear = False
        """With clear glass, the same for what glows, such as a rainbow."""
        self.wall_at = None
        """How far back a wall is that faces the viewer and is made of many small faces: shaded evenly, as large ones are."""

    def q(self, full, web):
        """Returns `full` for the detailed version and `web` for the light one in the game. Rooms are seen from near, and
        alone, so numbers there are halfway between the two."""
        if self.full:
            return full
        return (full + web + 1) // 2 if self.is_room and type(full) is type(web) is int else web

    def _sides(self, sides, r):
        """How many sides something round gets. Rooms are seen from near, so there it has enough to look round, more if it
        is large. Six or fewer are meant to be seen."""
        if self.full or not self.is_room or sides <= 6:
            return sides
        return max(sides, min(32, 12 + 4 * int(r * self._matrix.median_scale * 10 / 2)))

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
    def bent_by_walls(self):
        """Bends everything made inside back before the walls of the room, as leaves do."""
        known = len(self.bm.verts)
        yield
        if not self.inside:
            return
        wide, deep = self.inside
        soft = 0.12 * self._matrix.median_scale
        for v in list(self.bm.verts)[known:]:
            for axis, sign, far in ((0, 1, wide), (0, -1, wide), (1, 1, deep)):
                over = v.co[axis] * sign - (far - soft)
                if over > 0:
                    v.co[axis] = sign * (far - 0.1 * soft - 0.9 * soft * math.exp(-over / (0.9 * soft)))

    @contextmanager
    def toned(self, tone):
        """Paints over everything made inside that doesn't shine: `tone` gives how much of its red, green and blue is left at a point,
        such as less in the dark corners of a room. The point is as seen from here."""
        known, back = len(self.bm.faces), self._matrix.inverted()
        yield
        layer, body = self.bm.loops.layers.color["Color"], MATERIALS.index("body")
        for face in itertools.islice(self.bm.faces, known, None):
            for corner in face.loops if face.material_index == body else ():
                *color, alpha = corner[layer]
                corner[layer] = (*[c * left for c, left in zip(color, tone(back @ corner.vert.co))], alpha)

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

    def piece(self, name, x=0, y=0, z=0):
        """The same in a room: see src/render/beacon.ts for how the game moves one."""
        return self.limb(f"piece_{name}", x, y, z)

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

    def here(self):
        """Where the origin of what is being made is in the whole model."""
        return self._matrix.translation.copy()

    def spot(self, kind, x=0, y=0, z=0, turn: float = 0):
        """Marks a place in a room where a penguin can do something, or where a pet lives, facing -Y unless turned."""
        with self.at(x, y, z, turn=turn):
            self.places.append((kind, self._matrix.copy()))

    def moving(self, what, size=1.0):
        """Marks where the game draws something that moves by itself, so large and turned as here: see src/render/moving.ts."""
        with self.at(scale=size):
            self.spot(what)

    def way_to(self, room, x=0, y=0, z=0):
        """Marks the middle of a way to another room, by that room's name."""
        self.spot(f"door_{room}", x, y, z)

    def aisle(self, *points):
        """The line penguins walk along between spots. It starts where they come in. It ends in a ring if it comes to one of its points again."""
        for point in points:
            self.spot("aisle", *point)

    def stairs(self, name, *points):
        """A way penguins go up onto a stage, from the floor to its top. Each has a name of its own."""
        for point in points:
            self.spot(f"stairs_{name}", *point)

    def side_way(self, name, *points):
        """A way that leads off the aisle on the same floor, to places that can't be reached straight from it."""
        self.stairs(name, *points)

    def ladder(self, before, foot, top):
        """A second way in and out: where penguins step up to it, stand at its foot, and are out of sight at its top."""
        for point in (before, foot, top):
            self.spot("ladder", *point)

    def rigging(self, deck, rail, foot, top, edge, nest):
        """A rope ladder up to a place on a mast: where penguins step up to it on the deck, on the rail, on its lowest rungs, at its topmost
        ones, before the edge of that place, and that place."""
        for point in (deck, rail, foot, top, edge, nest):
            self.spot("rigging", *point)

    def lane(self, name, start, near, far, out):
        """A lane of a pool: where swimmers jump in, the two ends of the lane in the water, and where they climb out by the far
        one. Each has a name of its own. Its start is also the place where a penguin can swim `lengths`."""
        for point in (start, near, far, out):
            self.spot(f"lane_{name}", *point)
        self.spot("lengths", *start, turn=math.degrees(math.atan2(near[0] - start[0], start[1] - near[1])))

    def table(self, radius):
        """Something round in the middle of the floor, which penguins walk around."""
        with self.at(scale=radius):
            self.spot("table")

    def lamp(self, x: float = 0, y: float = 0, z: float = 0, color="#ffc27a", strength: float = 1.2, reach: float = 1.2):
        """Lets a lamp or a fire shine on what is near it in a room, up to `reach`, twice as brightly at most where `strength` is 1. It
        shines through what glows and through glass, so its place is inside its bulb or shade."""
        self.lamps.append((self._matrix @ Vector((x, y, z)), Vector(rgba(color)[:3]), strength, reach * self._matrix.median_scale))

    # --- solids; all stand on (0, 0, 0) unless moved with at() ---

    def box(self, w, d, h, color, bevel: float = 0, top=(1, 1), **kw):
        """A block; `top` scales its upper face to taper it."""
        part = bmesh.new()
        bmesh.ops.create_cube(part, size=1)
        for v in part.verts:
            s = top if v.co.z > 0 else (1, 1)
            v.co = Vector((v.co.x * w * s[0], v.co.y * d * s[1], (v.co.z + 0.5) * h))
        # Small bevels can't be seen from afar, so the web version only has them in rooms.
        if bevel and (self.full or self.is_room or bevel > 0.04):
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

    def pierced(self, rows, holes, color, outline=None, **kw):
        """A level sheet through rows of points, with openings along outlines given as points (x, y), and cut off along another
        `outline` if there is one."""
        around = [[Vector(p) for p in hole] for hole in (*holes, *([outline] if outline else []))]
        points = [Vector(p[:2]) for row in rows for p in row] + [p for hole in around for p in hole]
        edges, start = [], len(points) - sum(map(len, around))
        for hole in around:
            edges += [(start + i, start + (i + 1) % len(hole)) for i in range(len(hole))]
            start += len(hole)
        points, _, faces, *_ = delaunay_2d_cdt(points, edges, [], 0, 1e-5)

        def is_open(face):
            middle = sum((points[i] for i in face), Vector((0, 0))) / 3
            if outline and not _is_within(middle, around[-1]):
                return True
            return any(_is_within(middle, hole) for hole in around[: len(holes)])

        part = bmesh.new()
        corners = [part.verts.new((*p, rows[0][0][2])) for p in points]
        for face in faces:
            if not is_open(face):
                part.faces.new([corners[i] for i in face])
        bmesh.ops.delete(part, geom=[v for v in part.verts if not v.link_faces], context="VERTS")
        self._commit(part, color, **kw)

    def painted(self, outline, patches, color, place, step=0.08, **kw):
        """A surface with patterns, whose edges stay sharp: an outline (x, z), counter-clockwise from the front, and `patches` in it, each
        an outline and its color, later ones on top, or a hole without one. `place` gives the point for each (x, z), so that it can be
        curved."""
        shapes = [[Vector(p) for p in shape] for shape in (outline, *(shape for shape, _ in patches))]
        points, edges = [], []
        for shape in shapes:
            start = len(points)
            points += shape
            edges += [(start + i, start + (i + 1) % len(shape)) for i in range(len(shape))]
        xs, zs = ([p[i] for p in shapes[0]] for i in (0, 1))
        for i, j in itertools.product(range(math.ceil((max(xs) - min(xs)) / step)), range(math.ceil((max(zs) - min(zs)) / step))):
            point = Vector((min(xs) + (i + 0.5) * step, min(zs) + (j + 0.5) * step))
            if _is_within(point, shapes[0]):
                points.append(point)
        points, _, faces, *_ = delaunay_2d_cdt(points, edges, [], 0, 1e-5)
        part = bmesh.new()
        corners = [part.verts.new(place(*p)) for p in points]
        shades = []
        for face in faces:
            middle = sum((points[i] for i in face), Vector((0, 0))) / 3
            shade = next((shade for shape, (_, shade) in zip(shapes[:0:-1], patches[::-1]) if _is_within(middle, shape)), color)
            if shade and _is_within(middle, shapes[0]):
                part.faces.new([corners[i] for i in face])
                shades.append(shade)
        bmesh.ops.delete(part, geom=[v for v in part.verts if not v.link_faces], context="VERTS")
        part.faces.index_update()
        self._commit(part, lambda face: shades[face.index], **kw)

    def flakes(self, faces, **kw):
        """Many loose flat faces at once, such as leaves: each its corners, counter-clockwise as seen from outside, and its color."""
        part = bmesh.new()
        for corners, _ in faces:
            part.faces.new([part.verts.new(p) for p in corners])
        part.faces.index_update()
        self._commit(part, lambda face: faces[face.index][1], **kw)

    def hull(self, points, colors, edge, blunt=0.02):
        """The solid around some points, such as a stone or a gem: large faces, each colored by the first function, and `blunt` edges
        between them, by the second."""
        part = bmesh.new()
        for p in points:
            part.verts.new(p)
        found = bmesh.ops.convex_hull(part, input=part.verts[:])
        bmesh.ops.delete(part, geom=[v for v in found["geom_interior"] if isinstance(v, bmesh.types.BMVert)], context="VERTS")
        bmesh.ops.dissolve_limit(part, angle_limit=math.radians(14), verts=part.verts[:], edges=part.edges[:])
        part.normal_update()
        large = [face.normal.copy() for face in part.faces]
        sides = [(face.normal.copy(), face.calc_center_median()) for face in part.faces]
        bmesh.ops.bevel(part, geom=part.edges[:], offset=blunt, segments=1, affect="EDGES", profile=0.5)
        for v in part.verts:  # between edges closer than that it would stick out in a thin point
            for way, on in sides:
                v.co -= way * max(0, (v.co - on).dot(way))
        self._commit(part, lambda face: (colors if max(face.normal.dot(way) for way in large) > 0.9995 else edge)(face))

    def lathe(self, profile, color, sides=None, smooth=True, squash: float = 1, **kw):
        """Spins (radius, height) points around Z. A radius of 0 closes an end. `squash` flattens it front to back."""
        sides = self._sides(sides or self.q(48, 12), max(r for r, _ in profile))
        angles = [2 * math.pi * (i + 0.5) / sides for i in range(sides)]
        rings = [[(r * math.cos(a), r * math.sin(a) * squash, z) for a in angles] if r else [(0, 0, z)] for r, z in profile]
        self.loft(rings, color, smooth=smooth, **kw)

    def cyl(self, r, h, color, top=None, sides=None, smooth=False, **kw):
        """An upright cylinder, or a cone when `top` gives a different upper radius."""
        self.lathe([(r, 0), (r if top is None else top, h)], color, sides=sides, smooth=smooth, **kw)

    def ball(self, r, color, scale=(1, 1, 1), sides=None, **kw):
        """Centered on the origin, unlike the other solids."""
        sides = self._sides(sides or self.q(40, 10), r * max(scale))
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
        sides = sides or (8 if self.is_room and not self.full else self.q(12, 5))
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
        if not self.full and not self.seen_from_below:  # nobody looks up from below the ground
            hidden = [f for f in self.bm.faces if f.normal.z < -0.95]
            bmesh.ops.delete(self.bm, geom=hidden, context="FACES")
        if self.is_room:
            shade_corners(self.bm, self.is_outdoors, self.is_glass_clear, self.wall_at, self.is_glow_clear)
            shine(self.bm, self.lamps)
            for shape in (self.bm, *(shape for _, shape, _ in self.limbs)):
                round_off(shape)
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


SHADE = {"reach": 0.75, "rays": 32, "dark": (0.42, 0.4, 0.42), "open": 0.1, "grid": 0.19, "wide": 0.12, "wall": 1, "on_wall": 0.43}
"""How far away something shades a corner, how many ways are looked, and what the darkest shade does to a color. What
covers no more than `open` doesn't shade a place, or walls would be darker than their paint all over. Faces larger than
`wide` are cut along a grid of that size, so that their middle can be shaded too. Upright faces larger than `wall` get no more
than `on_wall` of the shade, which would look like stains there."""

ROUND = math.radians(40)
"""Faces that meet at a smaller angle than this look like one round surface."""


def _all_around(count):
    """Directions spread evenly over the half of a ball around +Z, more of them near that."""
    turn = math.pi * (3 - math.sqrt(5))
    result = []
    for k in range(count):
        flat = math.sqrt((k + 0.5) / count) * 0.97
        result.append(Vector((flat * math.cos(k * turn), flat * math.sin(k * turn), math.sqrt(1 - flat * flat))))
    return result


def round_off(shape):
    """Makes round things look round: only edges sharper than ROUND stay sharp."""
    shape.normal_update()
    for edge in shape.edges:
        faces = edge.link_faces
        edge.smooth = len(faces) == 2 and (all(f.smooth for f in faces) or edge.calc_face_angle(0) < ROUND)
    for face in shape.faces:
        face.smooth = True


def _cut_wide(shape, but_glowing):
    """Cuts wide faces along a grid."""
    whole = [i for i, name in enumerate(MATERIALS) if name.startswith("lamp") or (but_glowing and name == "glow")]
    step = SHADE["grid"]
    for axis in range(3):
        normal = Vector([float(i == axis) for i in range(3)])
        along = [v.co[axis] for v in shape.verts]
        for k in range(math.ceil(min(along) / step), math.floor(max(along) / step) + 1):
            at = k * step + 0.0137  # beside the round numbers that furniture stands at
            wide = [
                f
                for f in shape.faces
                if f.calc_area() > SHADE["wide"]
                and f.material_index not in whole
                and min(v.co[axis] for v in f.verts) < at - 0.02
                and max(v.co[axis] for v in f.verts) > at + 0.02
            ]
            if wide:
                geometry = {*wide, *(e for f in wide for e in f.edges), *(v for f in wide for v in f.verts)}
                bmesh.ops.bisect_plane(shape, geom=list(geometry), plane_co=normal * at, plane_no=normal, dist=0.0001)


def shade_corners(shape, is_outdoors=False, is_glass_clear=False, wall_at=None, is_glow_clear=False):
    """Darkens the colors where little light gets to: in corners, under things and where they stand on something. It is
    worked out here once, so it costs nothing in the game."""
    shape.normal_update()
    is_wall = shape.faces.layers.int.new("wall")
    for face in shape.faces:
        is_there = wall_at is not None and all(abs(v.co.y - wall_at) < 0.002 for v in face.verts)
        face[is_wall] = is_there or (abs(face.normal.z) < 0.1 and face.calc_area() > SHADE["wall"])
    _cut_wide(shape, is_outdoors)
    shape.normal_update()
    tree = BVHTree.FromBMesh(shape)
    if is_glass_clear:
        shape.verts.index_update()
        clear = [MATERIALS.index(name) for name in ("glass", *(("glow",) if is_glow_clear else ()))]
        solid = [[v.index for v in f.verts] for f in shape.faces if f.material_index not in clear]
        tree = BVHTree.FromPolygons([v.co for v in shape.verts], solid)
    layer = shape.loops.layers.color["Color"]
    around, reach = _all_around(SHADE["rays"]), SHADE["reach"]
    shades, beside, corners = {}, defaultdict(set), []
    for face in shape.faces:
        if face.material_index != MATERIALS.index("body") or face.normal.length < 0.5:
            continue
        middle = face.calc_center_median()
        keys = []
        for corner in face.loops:
            normal = _normal(corner)
            key = tuple(round(n, 2) for n in (*corner.vert.co, *normal))
            keys.append(key)
            corners.append((corner, key))
            if key not in shades:
                # From a little inside the face, so that what it joins isn't in the way.
                shades[key] = _shade(tree, corner.vert.co.lerp(middle, 0.04) + normal * 0.004, normal, around, reach)
        for a, b in itertools.pairwise([*keys, keys[0]]):
            beside[a].add(b)
            beside[b].add(a)
    # Corners under something get the shade of those around them, or they would darken what is seen beside them.
    for _ in range(3):
        hidden = [key for key, shade in shades.items() if shade is None]
        around_hidden = [[s for k in beside[key] if (s := shades[k]) is not None] for key in hidden]
        shades.update({key: sum(seen) / len(seen) for key, seen in zip(hidden, around_hidden) if seen})
    # Large walls are bare, so there it has to fade evenly.
    walls = {key for corner, key in corners if corner.face[is_wall] and shades[key] is not None}
    for _ in range(3):
        around_wall = {key: [s for k in beside[key] if (s := shades[k]) is not None] for key in walls}
        shades.update({key: (shades[key] + sum(seen) / len(seen)) / 2 for key, seen in around_wall.items() if seen})
    for corner, key in corners:
        shade = min(shades[key] or 0, SHADE["on_wall"] if corner.face[is_wall] else 1)
        color = corner[layer]
        corner[layer] = (*[c * (1 - shade * (1 - d)) for c, d in zip(color[:3], SHADE["dark"])], color[3])


LAMP_SIZE = 0.09
"""Lamps are as large as this, which makes the edges of the shadows in their light soft. What is this near to one doesn't stand in
its light, such as its own foot."""
ON_WALL = 0.2
"""What is this near to a wall and faces like it, such as panels and pictures, belongs to it."""


def shine(shape, lamps):
    """Colors what stands near lamps and fires in their light, except for walls. It is worked out here once, after `shade_corners`."""
    if not lamps:
        return
    is_wall, layer = shape.faces.layers.int["wall"], shape.loops.layers.color["Color"]
    walls = {(*[round(n, 1) for n in f.normal], round(f.normal.dot(f.verts[0].co), 1)): f.normal.copy() for f in shape.faces if f[is_wall]}

    def is_lit(face):
        if face.material_index != MATERIALS.index("body") or face[is_wall] or face.normal.length < 0.5:
            return False
        beyond = ((face.normal.dot(normal), normal.dot(face.verts[0].co) - far) for (*_, far), normal in walls.items())
        return not any(alike > 0.9 and abs(out) < ON_WALL for alike, out in beyond)

    shape.verts.index_update()
    shape.faces.index_update()
    lit = [is_lit(face) for face in shape.faces]
    solid = [[v.index for v in f.verts] for f in shape.faces if f.material_index == MATERIALS.index("body")]
    tree = BVHTree.FromPolygons([v.co for v in shape.verts], solid)
    for place, color, strength, reach in lamps:
        bulbs = [place + Vector(way) * LAMP_SIZE for way in ((0, 0, 0), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1))]
        seen = {}
        for vert in shape.verts:
            way = place - vert.co
            far = way.length
            if not 0 < far < reach:
                continue
            for corner in vert.link_loops:
                if not lit[corner.face.index]:
                    continue
                normal = _normal(corner)
                key = (vert.index, *(round(n, 2) for n in normal))
                if key not in seen:
                    start, facing = vert.co + normal * 0.01, max(0, 0.15 + 0.85 * normal.dot(way) / far)
                    ways = [bulb - start for bulb in bulbs]
                    free = sum(tree.ray_cast(start, w, max(0.001, w.length - 2 * LAMP_SIZE))[0] is None for w in ways) if facing else 0
                    seen[key] = strength * (1 - far / reach) ** 1.5 * facing * free / len(bulbs)
                old = corner[layer]
                bright = [c * (1 + seen[key] * part) for c, part in zip(old[:3], color)]
                most = max(1, *bright)  # what is white already takes on the lamp's color instead of getting brighter
                corner[layer] = (*[c / most for c in bright], old[3])


def _normal(corner):
    """The direction of the surface at a corner of a face, which is round if it goes on over its edges."""
    face = corner.face
    normals = [f.normal for f in corner.vert.link_faces if f.normal.length > 0.5 and f.normal.angle(face.normal) < ROUND]
    return sum(normals, Vector()).normalized()


def _shade(tree, start, normal, around, reach):
    """How little light gets to a point, from 0 to 1, or None if it is under or inside something and can't be seen."""
    _, over, _, far = tree.ray_cast(start, normal)
    if over and (far < 0.06 or over.dot(normal) > 0):
        return None
    frame = normal.to_track_quat("Z", "Y")
    near = [far for way in around if (far := tree.ray_cast(start, frame @ way, reach)[3]) is not None]
    covered = sum(1 - (far / reach) ** 1.5 for far in near) / len(around)
    return min(1.0, 1.2 * max(0.0, covered - SHADE["open"]))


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


def _is_within(point, outline):
    """Whether a point is inside an outline: a line from there to one side crosses it an odd number of times."""
    crossed = 0
    for a, b in itertools.pairwise([*outline, outline[0]]):
        if (a.y > point.y) != (b.y > point.y):
            crossed += point.x < a.x + (b.x - a.x) * (point.y - a.y) / (b.y - a.y)
    return crossed % 2 == 1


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
