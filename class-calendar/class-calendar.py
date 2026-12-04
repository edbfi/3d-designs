"""Class calendar: "I dag er / mandag / den / 30. / november" on drums stacked in one slim column.

Three rows screw together into a column: the weekday, the date (its two digits on one axle) and
the month. Each drum is a prism whose flat faces carry slide-in tiles, printed face down with
their word inlaid flush in a second colour. Knobs outside the side walls turn the drums: a
knob's stub passes through a slot in the wall into a hex socket in the drum's hub; a collar on
the stub inside the wall keeps the knob on, so the knobs, the drum and its cap turn as one. Next to
the drum's cam end, a wavy cam ring turns with it; a tongue cut in the row's back lid presses a
nose into the cam's valleys, which gives the quiet click and lines each face up with the window.
A foot folds out of the bottom row's back so the column stands on a table; keyholes in the top
row's lid hang it on a wall. Everything is printed in PLA and goes together without screws: the
rows slide together on dovetails, the lids snap in, and the foot snaps onto its pivots.

Module coordinates, in millimetres: X runs along the axle (left to right as you face the
calendar), Y is up and Z points at the viewer, with the axle on the X axis. The face showing in
a window is the one at +Z. The calendar's coordinates have the front on z = 0 and the bottom
left corner of the front at x = y = 0; `calendar()` turns the result Z-up for the viewer.
"""
from dataclasses import dataclass, field
from functools import cached_property
from math import cos, pi, sin, sqrt, tan
from pathlib import Path

import build123d as bd

HERE = Path(__file__).resolve().parent
FONT = HERE / "fonts" / "AtkinsonHyperlegible-Bold.ttf"

# Colours (sRGB). One warm white and one charcoal spool serve the housings, drums, knobs and all
# the lettering; the weekday tiles add their seven colours.
WHITE = "#ECE8E1"  # warm white: knobs, the housings' lettering, date and month tiles
CHARCOAL = "#3A3D42"  # housings, lids, drums, caps, foot, dark lettering
WEEKDAY_COLOURS = [  # one colour per weekday, each with whichever lettering contrasts more on it
    ("#2E9E4F", CHARCOAL),  # Monday: green
    ("#7B4FA6", WHITE),  # Tuesday: purple
    ("#F07D1A", CHARCOAL),  # Wednesday: orange
    ("#2F6DB5", WHITE),  # Thursday: blue
    ("#F4D21F", CHARCOAL),  # Friday: yellow
    ("#E86FA0", CHARCOAL),  # Saturday: pink
    ("#D23A33", WHITE),  # Sunday: red
]
PLAIN = (WHITE, CHARCOAL)  # date and month tiles

LANGUAGES = ("da", "en")
HEADER = {"da": "I dag er", "en": "Today is"}  # above the weekday
ARTICLE = {"da": "den", "en": None}  # above the date: "den 30." in Danish, nothing in English
WEEKDAYS = {  # Danish writes weekdays and months in lowercase
    "da": ["mandag", "tirsdag", "onsdag", "torsdag", "fredag", "lørdag", "søndag"],
    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
}
MONTHS = {
    "da": ["januar", "februar", "marts", "april", "maj", "juni", "juli", "august", "september",
           "oktober", "november", "december"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September",
           "October", "November", "December"],
}
DATE_DOT = {"da": ".", "en": ""}  # "den 30. november", "30 November"
TENS_FACES = [None, "1", "2", "3"] * 2  # eight faces, the four tens twice; blank, not 0, before 1 to 9

# Faces and tiles
WEEKDAY_FACE = 39.0  # face pitch of each drum: the width of one face, across the text lines
UNITS_FACE = 30.0
MONTH_FACE = 26.0
TEXT_MARGIN = 3.0  # least space between a word and the window's ends
DIGIT_MARGIN = 1.0  # a digit to the cap end it hugs, so the date's two digits sit close
TEXT_V_MARGIN = 1.5  # least space between the lettering and the window's top and bottom
LABEL_SIZE = 20.0  # font size of the words inlaid in the housings: "I dag er", "den"
WINDOW_H_CLR = 1.6  # window height is the face pitch less this: one face shows, its neighbours stay hidden
TILE_T = 2.4  # tile plate thickness
TILE_GAP = 0.6  # gap between neighbouring tile faces
TILE_END = 0.3  # tile's clearance at each end: the cap and the cam ring
INLAY = 0.6  # text inlay depth: three 0.2 mm layers
RIB_W = 7.0  # dovetail rib width where it meets the tile
RIB_H = 1.8  # dovetail rib height
RIB_FLARE = 30.0  # dovetail side angle from the rib's axis, degrees: within 45 degrees of vertical as printed
SLOT_CLR = 0.2  # dovetail slot clearance, per side
SLOT_DEPTH = RIB_H + 0.3

# Drum core, cam ring and cap
CORE_WALL = 4.5  # core tube wall, which holds the dovetail slots
HUB_R = 8.5  # solid hub along the core's axis, with a hex socket in each end
HEX_AF = 10.0  # hex key across its flats
HEX_CLR = 0.15  # hex key in its socket, per side
KEY_L = 10.0  # hex key length, into the drum's end
SOCKET_DEPTH = KEY_L + 0.5  # socket depth from the drum's end face, past the key's tip
MOUTH = 0.4  # chamfer on hole mouths that print on the bed, against elephant's foot
CAP_T = 2.5  # end cap, which locks the tiles in
CAP_OVER = 0.6  # cap radius beyond the core's flat faces: it covers the dovetail slots
CAP_BOSS_H = 4.0  # depth the cap's key boss enters the core
KEY_CLR = 0.25  # cap boss clearance in the core, per side
CAM_T = 5.0  # cam ring width along the axle
CAM_LIFT = 2.0  # cam lobe height: how far the nose rises between faces
CAM_CLEAR = 0.3  # cam valleys beyond the core tube's corners, which stand on the ring as printed
NOSE_PRELOAD = 0.2  # how far the nose presses into a valley at rest, so the drum doesn't rattle
PIN_D = 8.0  # the date's coupler pin: the tens drum's cap end turns on it inside the units drum's
PIN_BORE = PIN_D + 0.6

# Knobs
KNOB_D = 50.0
KNOB_W = 18.0
KNOB_GAP = 0.4  # knob to the side wall
KNOB_CHAMFER = 1.5
KNOB_GROOVES = 24
KNOB_GROOVE_R = 2.2
NECK_D = 12.0  # the stub's round neck, which turns in the side wall's slot
NECK_CLR = 0.2  # neck in its slot, per side
COLLAR_D = 18.0  # the stub's collar inside the side wall: it keeps the knob on, and the drum's cap
COLLAR_CONE = (COLLAR_D - NECK_D) / 2  # its wall side is a 45 degree cone down to the neck, so it prints face down

# Housing, lid and the rows' joints
WIDTH = 168.0  # every row's outside width: a housing prints face down within an A1 mini's 168 mm usable bed
WALL = 3.0  # side, top and bottom walls
FRONT_T = 3.0  # front plate
LID_T = 3.0  # back lid
RIM = 8.0  # the walls go on behind the lid: room for the tongues and latches to flex, and for the folded foot
LID_CLR = 0.3  # lid to the walls round it, per side
CLR_FRONT = 1.2  # drum corners to the front plate
CLR_BACK = 1.5  # drum corners to the top, bottom and lid
AXIAL_CLR = 0.4  # between drums sharing an axle
END_GAP = 8.5  # drum ends to the side walls: the joints and lid seats stand in these corners, clear of the drum's path as it drops in from behind
BOSS_W = END_GAP - 0.5  # the corner blocks' width along the axle
WINDOW_CHAMFER = 2.0  # leaves a 1 mm edge round the window
WINDOW_MARGIN = 2.5  # core's ends to the window's ends
MERGE_WINDOWS = 15.0  # windows of drums on one axle closer than this become one
CORNER_R = 6.0  # the column's outside corners: with the inside's 1 mm corners, the wall stays 2 mm thick there
INNER_R = 1.0  # the inside's corners: small, so they stay out of the drum's sweep
EDGE_CHAMFER = 1.2  # front perimeter: where rows meet, the chamfers make a groove
SEAT_H = 4.0  # lid seats in the corners, from the lid toward the front: the lid rests on them
SEAT_D = 4.0  # how far a seat stands off the top or bottom wall

# The rows' joints: a dovetail rail on a row's top face in each corner beyond the drums' ends
# slides into a groove in a block in the row above, from behind. The row above's lid then stops
# the rail sliding back out.
RAIL_W = 3.0  # rail width at its root
RAIL_FLARE = 30.0  # dovetail side angle, degrees: within 45 degrees of vertical as printed
RAIL_TIP = 2.0  # the dovetailed height, above the row above's bottom wall
RAIL_CLR = 0.2  # rail in its groove, per side
RAIL_X = 3.6  # the rail's middle in from the side wall's inside face
RAIL_STOP = 7.5  # the rails stop this far behind the front, the rows' fronts lined up, before a 45 degree nose
BLOCK_ROOF = 1.7  # material over the groove

# Lid latches: a beam along the lid's top and bottom edges, cut free on three sides, flexes in the
# lid's own plane, the way printed PLA bends best; the barb on its free end snaps into a pocket in
# the wall.
LATCH_L = 28.0
LATCH_B = 2.0  # beam width, the way it flexes
LATCH_SLOT = 1.8  # wider than the barb's travel, so the beam never bottoms out
LATCH_BARB = 1.2  # how far the barb reaches into the wall
LATCH_BARB_W = 6.0
LATCH_CLR = 0.2

# Detent tongue, cut in the back lid
TONGUE_LEN = 30.0
TONGUE_W = 8.0
TONGUE_T = 2.2
TONGUE_GAP = 0.8
NOSE_W_CLR = 0.6  # nose to each side of the cam ring
NOSE_DEPTH = 5.0  # nose size across the cam, along Y

# Wall hanging and the foot
KEYHOLE_HEAD = 9.0  # keyhole entry, for a wall screw's head
KEYHOLE_SLOT = 4.2  # slot the screw's shank slides up
KEYHOLE_RISE = 10.0
KEYHOLE_X = 25.0  # keyholes either side of the middle, clear of the latches
FOOT_T = 6.0
FOOT_H = 92.0  # pivot to the foot's far end: how far behind the column it reaches
FOOT_CLR = 0.5  # foot to the side walls, per side
FOOT_INSET = 0.5  # the folded foot sits this far inside the back, so its pivot holes stay closed at the back edge
PIVOT_IN = 1.5  # the foot's moulded pivot pins reach this far into the side walls: they snap in as the walls give
PIVOT_CLR = 0.15  # pin in its hole, per side
FOOT_LIFT = 5.0  # the opened foot's underside above the table: it catches the column soon if it tips back, and its pivot holes stay clear of the rounded corner
TAIL_RELIEF = 0.5  # the tail's lid-side half is this much shorter, so it swings clear of the lid


def finish(shape, label, color):
    shape.label = label
    shape.color = color
    return shape


def yz_prism(points, x0, length):
    """Extrude a closed outline given as (y, z) points along +X from x0."""
    face = bd.Plane.YZ.offset(x0) * bd.Polygon(*points, align=None)
    return bd.extrude(face, amount=length, dir=(1, 0, 0))


def xz_prism(points, y0, length):
    """Extrude a closed outline given as (x, z) points along +Y from y0."""
    face = bd.Pos(0, y0, 0) * (bd.Plane.XZ * bd.Polygon(*points, align=None))
    return bd.extrude(face, amount=length, dir=(0, 1, 0))


def xy_prism(points, z0, length):
    """Extrude a closed outline given as (x, y) points along +Z from z0."""
    return bd.extrude(bd.Plane.XY.offset(z0) * bd.Polygon(*points, align=None), amount=length)


def x_cylinder(radius, x0, length, y=0.0, z=0.0):
    """A cylinder along X from x0."""
    return bd.Pos(x0 + length / 2, y, z) * bd.Rot(0, 90, 0) * bd.Cylinder(radius, length)


def column(x, y, z0, height, radius):
    """A cylinder standing along +Z from z0."""
    return bd.Pos(x, y, z0) * bd.Cylinder(radius, height, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def slab(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * bd.Box(
        x1 - x0, y1 - y0, z1 - z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def ring_points(radius_at, count=720):
    """Closed outline round the X axis; radius_at(phi) gives the radius at angle phi from +Z toward +Y."""
    return [(radius_at(2 * pi * i / count) * sin(2 * pi * i / count),
             radius_at(2 * pi * i / count) * cos(2 * pi * i / count)) for i in range(count)]


def polygon_points(n, apothem, turn=0.0):
    """A regular n-gon round the X axis with a face centred on +Z (or a corner, with turn = pi / n)."""
    radius = apothem / cos(pi / n)
    return [(radius * sin(pi / n + turn + 2 * pi * j / n), radius * cos(pi / n + turn + 2 * pi * j / n)) for j in range(n)]


def hex_prism(af, x0, length):
    """A hex key or socket along X, af across its flats."""
    return yz_prism(polygon_points(6, af / 2), x0, length)


def text_size(words, height, width):
    """The largest font size, in half points, at which every word fits a window `height` tall
    (ascenders to descenders of the whole set) and `width` wide."""
    def fits(size):
        if bd.Text("".join(words), font_size=size, font_path=str(FONT)).bounding_box().size.Y > height:
            return False
        return all(bd.Text(w, font_size=size, font_path=str(FONT)).bounding_box().size.X <= width for w in words)
    size = 10.0
    assert fits(size), f"{words} don't fit at all"
    while fits(size + 0.5):
        size += 0.5
    return size


def text_profile(word, size, sample):
    """Word outline on the XY plane, centred on its width, with the baseline placed so every word
    of a set sits at the same height: the set's span from descenders to ascenders (the sample's)
    is centred on y = 0."""
    span = bd.Text(sample, font_size=size, font_path=str(FONT), align=None).bounding_box()
    text = bd.Text(word, font_size=size, font_path=str(FONT), align=None)
    box = text.bounding_box()
    return bd.Pos(-(box.min.X + box.max.X) / 2, -(span.min.Y + span.max.Y) / 2) * text


def inlay(profile, z_face):
    """Lettering sunk INLAY deep below a face at z_face that looks at +Z."""
    return bd.extrude(bd.Pos(0, 0, z_face - INLAY) * profile, amount=INLAY)


# ----------------------------------------------------------------------------- drums

@dataclass(frozen=True)
class Drum:
    """One drum, in its own coordinates: the cap end of its core at x = 0, the core to x = length,
    then its cam ring, whose outer face is the drum's cam end."""
    n: int  # faces
    length: float  # core length along the axle
    face: float  # face pitch

    @cached_property
    def apothem(self):  # axle to a tile's face
        return self.face / (2 * tan(pi / self.n))

    @cached_property
    def radius(self):  # axle to a tile's outer corner
        return self.face / (2 * sin(pi / self.n))

    @cached_property
    def core(self):  # axle to the core's flat faces, where the tiles sit
        return self.apothem - TILE_T

    @cached_property
    def cam_r(self):  # cam peaks
        return self.core / cos(pi / self.n) + CAM_CLEAR + CAM_LIFT

    @cached_property
    def end(self):  # the cam end's face
        return self.length + CAM_T

    @cached_property
    def visible(self):
        """(start, end) of the core that shows through the window."""
        return WINDOW_MARGIN, self.length - WINDOW_MARGIN

    def face_angle(self, k):
        """Rotation about X that brings face k to the front: face 1 sits below face 0, so turning
        the knob's front upward shows the next face."""
        return 360 * k / self.n

    def cam_radius(self, phi):
        # Valleys sit straight behind the axle (phi = pi) whenever a face is at the front.
        return self.cam_r - CAM_LIFT * (1 + cos(self.n * (phi - pi))) / 2


# The weekday and the month fill the row's width; the date's two drums share it, cap to cap.
FULL_LENGTH = WIDTH - 2 * WALL - 2 * END_GAP - CAP_T - CAM_T
HALF_LENGTH = (WIDTH - 2 * WALL - 2 * END_GAP - AXIAL_CLR - 2 * CAP_T - 2 * CAM_T) / 2
WEEKDAY = Drum(7, FULL_LENGTH, WEEKDAY_FACE)
MONTH = Drum(12, FULL_LENGTH, MONTH_FACE)
UNITS = Drum(10, HALF_LENGTH, UNITS_FACE)
# The tens share the units' axle, so their faces must sit as far out: a wider face pitch on eight faces.
TENS = Drum(8, HALF_LENGTH, 2 * UNITS.apothem * tan(pi / 8))


@dataclass(frozen=True)
class Placed:
    """A drum in a module: x0 is its cap end; hand +1 puts its cam end to the right, -1 to the left.
    `cap_end` says what turns it at the cap end: a knob, the date's coupler pin (its hex in this
    drum), or the pin's bearing."""
    drum: Drum
    x0: float
    hand: int
    name: str
    faces: dict  # language -> [(text or None, background, ink)], one per face
    size: dict  # language -> font size
    sample: dict  # language -> every word of the set, for a common baseline
    cap_end: str = "knob"  # "knob", "pin" or "bearing"
    align: str = "centre"  # "centre", or "cap": hug the cap end, for the date's digits

    def x(self, local):
        return self.x0 + self.hand * local

    def span(self, a, b):
        return tuple(sorted((self.x(a), self.x(b))))

    def place(self, shape):
        """Move a part from drum coordinates into the module."""
        if self.hand < 0:
            shape = finish(bd.mirror(shape, bd.Plane.YZ), shape.label, shape.color)
        return bd.Pos(self.x0, 0, 0) * shape


def tile_shape(drum, length):
    """A blank tile in display pose: its face on z = 0 looking at +Z, centred on x = 0. The long
    edges are mitred toward the axle so neighbours clear each other, and a dovetail rib on the
    back slides into the core."""
    half = (drum.face - TILE_GAP) / 2
    back_half = half * (drum.apothem - TILE_T) / drum.apothem
    section = [(-half, 0), (half, 0), (back_half, -TILE_T), (-back_half, -TILE_T)]
    flare = RIB_H * tan(RIB_FLARE * pi / 180)
    rib = [(-RIB_W / 2, -TILE_T + 0.01), (RIB_W / 2, -TILE_T + 0.01),
           (RIB_W / 2 + flare, -TILE_T - RIB_H), (-RIB_W / 2 - flare, -TILE_T - RIB_H)]
    return yz_prism(section, -length / 2, length) + yz_prism(rib, -length / 2, length)


def tile(p, k, language):
    """Face k's tile of a placed drum, in display pose, as [tile] or [tile, lettering]."""
    drum = p.drum
    word, background, ink = p.faces[language][k]
    length = drum.length - 2 * TILE_END
    body = tile_shape(drum, length)
    name = f"{p.name} {word or 'blank'}"
    if word is None:
        return [finish(body, f"{name} tile", background)]
    profile = text_profile(word, p.size[language], p.sample[language])
    width = profile.bounding_box().size.X
    # The same room `modules()` sized the lettering for: a margin at each end, or the digit's own at the cap end.
    room = drum.visible[1] - drum.visible[0] - (TEXT_MARGIN + DIGIT_MARGIN if p.align == "cap" else 2 * TEXT_MARGIN)
    assert width <= room, f"{word!r} is {width:.1f} mm wide; the window holds {room:.1f} mm"
    # Where the word's centre sits along the core, in drum coordinates; then measured along the
    # module's X from the tile's centre, which is how the tile is placed.
    if p.align == "cap":
        middle = TILE_END + DIGIT_MARGIN + width / 2
    else:
        middle = sum(drum.visible) / 2
    shift = p.x(middle) - p.x(drum.length / 2)
    ink_body = inlay(bd.Pos(shift, 0) * profile, 0)
    return [finish(body - ink_body, f"{name} tile", background), finish(ink_body & body, f"{name} text", ink)]


def place_tile(p, k, parts):
    """Move a display-pose tile onto face k of a placed drum."""
    drum = p.drum
    centre = p.x(drum.length / 2)
    move = bd.Pos(centre, 0, 0) * bd.Rot(drum.face_angle(k), 0, 0) * bd.Pos(0, 0, drum.apothem)
    return [move * s for s in parts]


def core_tube(drum, length, floor=0.0):
    """The slotted core tube round its solid hub, from x = 0 to length. A floor at the +X end
    joins the hub to the tube where no cam ring does."""
    outer = yz_prism(polygon_points(drum.n, drum.core), 0, length)
    inner = yz_prism(polygon_points(drum.n, drum.core - CORE_WALL), -1, length + 2)
    tube = outer - inner
    # Dovetail slot: the rib's shape grown by the clearance, cut through the full length.
    w0 = RIB_W / 2 + SLOT_CLR
    w1 = w0 + SLOT_DEPTH * tan(RIB_FLARE * pi / 180)
    c = drum.core
    slot = [(-w0, c + 0.5), (w0, c + 0.5), (w0, c), (w1, c - SLOT_DEPTH), (-w1, c - SLOT_DEPTH), (-w0, c)]
    for k in range(drum.n):
        tube -= bd.Rot(drum.face_angle(k), 0, 0) * yz_prism(slot, -1, length + 2)
    if floor:
        tube += yz_prism(polygon_points(drum.n, drum.core - CORE_WALL + 0.01), length - floor, floor)
    return tube + x_cylinder(HUB_R, 0, length)


def socket(x_face, inward, kind):
    """The hole a key or pin enters through an end face at x_face, going `inward` (+1 or -1)
    along X: a hex socket, or a round bearing for the coupler pin."""
    lo, hi = sorted((x_face - inward, x_face + inward * SOCKET_DEPTH))
    if kind == "bearing":
        return x_cylinder(PIN_BORE / 2, lo, hi - lo)
    return hex_prism(HEX_AF + 2 * HEX_CLR, lo, hi - lo)


def core(drum, cap_end="knob"):
    """Core, cam ring and hub in one piece, in drum coordinates. It prints standing on the cam
    ring; the core's corners stand on the ring."""
    cam = yz_prism(ring_points(drum.cam_radius), drum.length - 0.01, CAM_T + 0.01)
    body = core_tube(drum, drum.length) + cam
    body -= socket(drum.end, -1, "hex")
    # The cam end prints on the bed: a chamfered mouth against elephant's foot.
    body -= hex_prism(HEX_AF + 2 * HEX_CLR + 2 * MOUTH, drum.end - MOUTH, MOUTH + 1)
    # At the cap end, the socket continues the hole through the cap.
    kind = "bearing" if cap_end == "bearing" else "hex"
    return body - socket(-CAP_T, 1, kind)


def cap(drum, cap_end="knob"):
    """End cap, in drum coordinates against the core's x = 0 end. Its polygonal boss keys it into
    the core, its disc covers the dovetail slots so the tiles can't slide out, and the key or pin
    through its middle passes on into the hub."""
    disc = x_cylinder(drum.core + CAP_OVER, -CAP_T, CAP_T)
    boss = yz_prism(polygon_points(drum.n, drum.core - CORE_WALL - KEY_CLR), -0.01, CAP_BOSS_H + 0.01)
    boss -= x_cylinder(HUB_R + KEY_CLR, -1, CAP_BOSS_H + 2)
    body = disc + boss
    if cap_end == "bearing":
        return body - x_cylinder(PIN_BORE / 2, -CAP_T - 1, CAP_T + 2)
    body -= hex_prism(HEX_AF + 2 * HEX_CLR, -CAP_T - 1, CAP_T + 2)
    return body - hex_prism(HEX_AF + 2 * HEX_CLR + 2 * MOUTH, -CAP_T - 1, 1 + MOUTH)


def knob():
    """A knob and its stub, in stub coordinates: the drum's end face on x = 0, the knob outward
    along +X. The hex key enters the drum's socket; the collar sits inside the side wall, the neck
    turns in the wall's slot, and the grip is outside: the wall holds the knob on. It prints face
    down."""
    wall_in = END_GAP  # the side wall's inside face
    key = hex_prism(HEX_AF, -KEY_L, KEY_L + AXIAL_CLR + 0.01)
    key = bd.chamfer(key.faces().sort_by(bd.Axis.X)[0].edges(), 0.6)  # a lead-in at its tip
    a, b = AXIAL_CLR, wall_in - AXIAL_CLR  # the collar's faces, clear of the drum and the wall
    collar = x_cylinder(COLLAR_D / 2, a, b - a - COLLAR_CONE)
    collar += bd.Pos(b - COLLAR_CONE, 0, 0) * bd.Rot(0, 90, 0) * bd.Cone(
        COLLAR_D / 2, NECK_D / 2, COLLAR_CONE, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    outer = wall_in + WALL + KNOB_GAP  # the grip's inner face
    neck = x_cylinder(NECK_D / 2, b - 0.01, outer - b + 0.02)
    grip = x_cylinder(KNOB_D / 2, outer, KNOB_W)
    grip = bd.chamfer(grip.edges().filter_by(bd.GeomType.CIRCLE), KNOB_CHAMFER)
    grip = grip.cut(*[bd.Rot(360 * i / KNOB_GROOVES, 0, 0) * x_cylinder(KNOB_GROOVE_R, outer - 1, KNOB_W + 2, z=KNOB_D / 2)
                      for i in range(KNOB_GROOVES)])
    return finish(key + collar + neck + grip, "Knob", WHITE)


def coupler():
    """The date's coupler, in stub coordinates: the tens drum's cap face on x = 0, the units drum
    along +X. Its hex sits in the tens drum; its pin turns in the units drum's bearing, so the two
    drums carry each other at the middle and turn apart."""
    key = hex_prism(HEX_AF, -KEY_L, KEY_L + 0.01)
    pin = x_cylinder(PIN_D / 2, 0, AXIAL_CLR + SOCKET_DEPTH - 1)
    pin = bd.chamfer(pin.faces().sort_by(bd.Axis.X)[-1].edges(), 0.6)
    return finish(key + pin, "Date coupler", CHARCOAL)


# ----------------------------------------------------------------------------- rows

@dataclass(frozen=True)
class Module:
    """One row of the column, in its own coordinates."""
    name: str
    drums: tuple  # Placed drums, all on one axle
    label: dict = field(default_factory=dict)  # language -> word inlaid above the window, or None
    r_top: float = 2.0  # outside corner radii: more than the front chamfer
    r_bottom: float = 2.0
    foot: bool = False  # the bottom row carries the foot

    @cached_property
    def radius(self):
        return max(p.drum.radius for p in self.drums)

    @cached_property
    def front_in(self):  # axle to the inside of the front plate
        return self.radius + CLR_FRONT

    @cached_property
    def front_out(self):
        return self.front_in + FRONT_T

    @cached_property
    def inner_half(self):  # axle to the inside of the top and bottom walls
        return self.radius + CLR_BACK

    @cached_property
    def outer_h(self):
        return 2 * (self.inner_half + WALL)

    @cached_property
    def z_lid(self):  # the lid's inside face
        return -(self.radius + CLR_BACK)

    @cached_property
    def x_left(self):  # inside face of the left wall
        return min(min(p.span(-CAP_T, p.drum.end)) for p in self.drums) - END_GAP

    @cached_property
    def x_right(self):
        return max(max(p.span(-CAP_T, p.drum.end)) for p in self.drums) + END_GAP

    @cached_property
    def x_mid(self):
        return (self.x_left + self.x_right) / 2

    @cached_property
    def outer_w(self):
        return self.x_right - self.x_left + 2 * WALL

    @cached_property
    def natural_depth(self):  # front face to the back of the walls
        return self.front_out - self.z_lid + LID_T + RIM

    def outline(self, inset=0.0):
        """The row's outline, or the inside's shrunk by inset, with INNER_R corners."""
        face = bd.Rectangle(self.outer_w - 2 * inset, self.outer_h - 2 * inset)
        for sign, radius in ((1, self.r_top), (-1, self.r_bottom)):
            face = bd.fillet([v for v in face.vertices() if sign * v.Y > 0], radius if not inset else INNER_R)
        return bd.Pos(self.x_mid, 0) * face

    @cached_property
    def windows(self):
        """(x start, x end) of each window opening, merging those of drums close together."""
        spans = sorted(p.span(*p.drum.visible) for p in self.drums)
        merged = [list(spans[0])]
        for a, b in spans[1:]:
            if a - merged[-1][1] < MERGE_WINDOWS:
                merged[-1][1] = b
            else:
                merged.append([a, b])
        return [tuple(s) for s in merged]

    @cached_property
    def window_h(self):
        return min(p.drum.face for p in self.drums) - WINDOW_H_CLR

    @cached_property
    def label_y(self):
        """Middle of the front plate between the window's chamfer and the top's."""
        return (self.window_h / 2 + WINDOW_CHAMFER + self.outer_h / 2 - EDGE_CHAMFER) / 2

    @cached_property
    def rails(self):
        """x of the two rails or grooves joining this row to the next, in the corners beyond the
        drum's ends."""
        return [self.x_left + RAIL_X, self.x_right - RAIL_X]

    @cached_property
    def latch_x(self):
        """(fixed end, free end) of the lid latches along X."""
        strain = 3 * LATCH_B * (LATCH_BARB + LATCH_CLR) / (2 * LATCH_L ** 2)
        assert strain < 0.01, f"latch strain {strain:.2%}: too much for PLA"
        return self.x_mid - LATCH_L / 2, self.x_mid + LATCH_L / 2

    @cached_property
    def keyholes(self):
        """(x, y) of each keyhole's entry, for the top row."""
        y = self.radius * 0.6
        # The wall screw's head (about 3 mm tall) rests behind the lid, clear of the drum's sweep.
        assert sqrt((y - KEYHOLE_HEAD / 2) ** 2 + (self.z_lid + 3) ** 2) > self.radius + 1, "keyhole too near the drum"
        return [(self.x_mid - KEYHOLE_X, y), (self.x_mid + KEYHOLE_X, y)]

    @cached_property
    def pivot_y(self):
        """Height of the foot's pivot (its z is FOOT_T / 2 in front of the row's back): see `foot`."""
        return -self.outer_h / 2 + FOOT_LIFT + FOOT_T / 2


def modules():
    """The three rows, bottom to top, each in its own coordinates."""
    room_full = WEEKDAY.visible[1] - WEEKDAY.visible[0] - 2 * TEXT_MARGIN

    def fit(words, face, room):
        return text_size(words, face - WINDOW_H_CLR - 2 * TEXT_V_MARGIN, room)

    week_faces = {lang: [(w, *c) for w, c in zip(WEEKDAYS[lang], WEEKDAY_COLOURS)] for lang in LANGUAGES}
    week_size = {lang: fit(WEEKDAYS[lang], WEEKDAY_FACE, room_full) for lang in LANGUAGES}
    month_faces = {lang: [(w, *PLAIN) for w in MONTHS[lang]] for lang in LANGUAGES}
    month_size = {lang: fit(MONTHS[lang], MONTH_FACE, room_full) for lang in LANGUAGES}
    digits = {lang: [f"{d}{DATE_DOT[lang]}" for d in range(10)] for lang in LANGUAGES}
    room_half = UNITS.visible[1] - UNITS.visible[0] - TEXT_MARGIN - DIGIT_MARGIN
    digit_size = {lang: fit(digits[lang], UNITS_FACE, room_half) for lang in LANGUAGES}
    digit_sample = {lang: "".join(digits[lang]) for lang in LANGUAGES}

    weekday = Module("Weekday", (Placed(WEEKDAY, -WEEKDAY.end / 2 + CAP_T / 2, 1, "Weekday", week_faces, week_size,
                                        {lang: "".join(WEEKDAYS[lang]) for lang in LANGUAGES}),),
                     label=HEADER, r_top=CORNER_R)
    month = Module("Month", (Placed(MONTH, -MONTH.end / 2 + CAP_T / 2, 1, "Month", month_faces, month_size,
                                    {lang: "".join(MONTHS[lang]) for lang in LANGUAGES}),),
                   r_bottom=CORNER_R, foot=True)
    # Tens and units on one axle, cap to cap, their knobs outside. The coupler's hex sits in the
    # tens drum and its pin turns in the units drum.
    tens = Placed(TENS, -AXIAL_CLR / 2 - CAP_T, -1, "Tens", {lang: [(t, *PLAIN) for t in TENS_FACES] for lang in LANGUAGES},
                  digit_size, digit_sample, cap_end="pin", align="cap")
    units = Placed(UNITS, AXIAL_CLR / 2 + CAP_T, 1, "Units", {lang: [(d, *PLAIN) for d in digits[lang]] for lang in LANGUAGES},
                   digit_size, digit_sample, cap_end="bearing", align="cap")
    date = Module("Date", (tens, units), label=ARTICLE)
    rows = [month, date, weekday]
    for m in rows:
        assert abs(m.outer_w - WIDTH) < 0.01, f"{m.name} is {m.outer_w:.2f} mm wide"
    return rows


# ----------------------------------------------------------------------------- the column

@dataclass(frozen=True)
class Layout:
    """Rows bottom to top, all fronts in one plane and all backs in another."""
    rows: tuple

    @cached_property
    def depth(self):
        return max(m.natural_depth for m in self.rows)

    @cached_property
    def bottoms(self):  # each row's bottom, in calendar y
        out, y = [], 0.0
        for m in self.rows:
            out.append(y)
            y += m.outer_h
        return out

    @cached_property
    def height(self):
        return sum(m.outer_h for m in self.rows)

    def move(self, i):
        """Row i's coordinates to the calendar's."""
        m = self.rows[i]
        return bd.Pos(WIDTH / 2 - m.x_mid, self.bottoms[i] + m.outer_h / 2, -m.front_out)

    def rail_span(self, i):
        """(z back, z front) of the rails on row i's top face, in calendar coordinates: from just
        in front of the row above's lid, which stops them sliding back, to RAIL_STOP behind the
        front."""
        above = self.rows[i + 1]
        return above.z_lid - above.front_out + 0.1, -RAIL_STOP


def corner_prism(m, x, points):
    """A (y, z) outline, extruded across the corner beyond the drum's end that holds x, from just
    inside the side wall to the drum's end less a clearance."""
    if x < m.x_mid:
        return yz_prism(points, m.x_left - 0.5, BOSS_W + 0.5)
    return yz_prism(points, m.x_right - BOSS_W, BOSS_W + 0.5)


def rail(x, y_root, z_back, z_front, grow=0.0, tip_extra=0.0, below=0.01):
    """A rail standing on a row's top face at y_root (or, grown, its groove), from z_back to
    z_front, then a 45 degree nose so it prints without support, as it stands out of a wall that
    prints upright."""
    profile = rail_profile(x, y_root, grow, tip_extra, below)
    h = WALL + RAIL_TIP + tip_extra + below
    body = xy_prism(profile, z_back, z_front + h - z_back)
    wedge = [(y_root - below - 1, z_back - 1), (y_root + h + 1, z_back - 1), (y_root + h + 1, z_front - 1),
             (y_root - below - 1, z_front + h + 1)]
    return body & yz_prism(wedge, x - 10, 20)


def rail_profile(x, y_root, grow=0.0, tip_extra=0.0, below=0.01):
    """(x, y) outline of a rail standing on a row's top face at y_root (or, grown, of its groove):
    straight through the row above's bottom wall, then dovetailed inside its corner block."""
    flare = RAIL_TIP * tan(RAIL_FLARE * pi / 180)
    w = RAIL_W / 2 + grow
    y1 = y_root + WALL
    y2 = y1 + RAIL_TIP + tip_extra
    return [(x - w, y_root - below), (x + w, y_root - below), (x + w, y1), (x + w + flare, y2), (x - w - flare, y2), (x - w, y1)]


def housing(layout, i, language=None):
    """A row's front plate and walls in one piece, in row coordinates, as [housing] or
    [housing, lettering]. It prints face down."""
    m = layout.rows[i]
    z_front = m.front_out
    z_back = z_front - layout.depth
    outer = bd.extrude(bd.Plane.XY.offset(z_back) * m.outline(), amount=layout.depth)
    outer = bd.chamfer(outer.faces().sort_by(bd.Axis.Z)[-1].outer_wire().edges(), EDGE_CHAMFER)
    cavity = bd.extrude(bd.Plane.XY.offset(z_back - 1) * m.outline(WALL), amount=m.front_in - z_back + 1)
    shell = outer - cavity
    # Lid seats in the corners the rail blocks don't take, each with a 45 degree chin below it as
    # printed that runs into its wall: the lid rests on them.
    for x in (m.x_left + BOSS_W / 2, m.x_right - BOSS_W / 2):
        for s in (1, -1) if i == 0 else (1,):
            w = s * m.inner_half  # the wall's inside face
            chin = [(w + s * 0.5, m.z_lid), (w - s * SEAT_D, m.z_lid), (w - s * SEAT_D, m.z_lid + SEAT_H),
                    (w + s * 0.5, m.z_lid + SEAT_H + SEAT_D + 0.5)]
            shell += corner_prism(m, x, chin)
    bottom = -m.outer_h / 2
    if i > 0:
        # Blocks in the bottom corners, from the front plate back to the lid, which also seat it,
        # with the grooves for the row below's rails: open at the back, closed at the front.
        rail_front = layout.rail_span(i - 1)[1] + m.front_out
        roof = -m.inner_half + RAIL_TIP + 0.3 + BLOCK_ROOF
        for x in m.rails:
            block = [(-m.inner_half - 0.5, m.z_lid), (roof, m.z_lid), (roof, m.front_in + 0.5), (-m.inner_half - 0.5, m.front_in + 0.5)]
            shell += corner_prism(m, x, block)
            shell -= rail(x, bottom, z_back - 1, rail_front + 0.1, RAIL_CLR, 0.3, 1)
    if i < len(layout.rows) - 1:
        zb, zf = layout.rail_span(i)
        for x in m.rails:
            shell += rail(x, m.outer_h / 2, zb + m.front_out, zf + m.front_out)
    # Pockets in the top and bottom walls for the lid's latches.
    z0 = m.z_lid - LID_T
    barb_h = 0.8 + LID_CLR + LATCH_BARB  # the barb's height through the lid, its ramp included
    xb = m.latch_x[1]
    for s in (1, -1):
        w = s * m.inner_half
        shell -= slab(xb - LATCH_BARB_W - 0.5, xb + 0.5, *sorted((w - s * 0.01, w + s * (LATCH_BARB + LATCH_CLR))),
                      z0 - LATCH_CLR, z0 + barb_h + LATCH_CLR)
    # Windows, with a 45 degree chamfer that opens toward the viewer.
    h = m.window_h
    for start, end in m.windows:
        mid, w = (start + end) / 2, end - start
        shell -= slab(start, end, -h / 2, h / 2, m.front_in - 1, z_front + 1)
        shell -= bd.loft([bd.Plane.XY.offset(z_front - WINDOW_CHAMFER) * bd.Pos(mid, 0) * bd.Rectangle(w, h),
                          bd.Plane.XY.offset(z_front + 0.01) * bd.Pos(mid, 0) * bd.Rectangle(
                              w + 2 * WINDOW_CHAMFER + 0.02, h + 2 * WINDOW_CHAMFER + 0.02)])
    # Neck slots in the side walls, open to the back: a row's drum, with its knobs on, drops in from behind.
    half = NECK_D / 2 + NECK_CLR
    for x0 in (m.x_left - WALL - 1, m.x_right - 1):
        shell -= yz_prism([(-half, z_back - 1), (half, z_back - 1), (half, 0), (-half, 0)], x0, WALL + 2)
        shell -= x_cylinder(half, x0, WALL + 2)
    if m.foot:
        # The foot folds into the rim behind the lid: open the bottom wall there so it can swing
        # out. Its pins snap into holes in the side walls, over a 45 degree lead-in from the back
        # edge as the walls give.
        y_p, z_p = m.pivot_y, z_back + FOOT_INSET + FOOT_T / 2
        shell -= slab(m.x_left, m.x_right, bottom - 1, bottom + WALL + INNER_R + 1, z_back - 1, m.z_lid - LID_T)
        hole = FOOT_T / 2 + PIVOT_CLR
        for xw, d in ((m.x_left, -1), (m.x_right, 1)):
            depth = PIVOT_IN + 0.3
            shell -= x_cylinder(hole, min(xw, xw + d * depth) - 0.01, depth + 0.02, y=y_p, z=z_p)
            lead = [(xw - d * 0.01, z_back - 1), (xw + d * depth, z_back - 1), (xw + d * depth, z_back),
                    (xw - d * 0.01, z_back + depth + 0.01)]
            shell -= xz_prism(lead, y_p - hole, 2 * hole)
    word = m.label.get(language) if language else None
    if not word:
        return [finish(shell, f"{m.name} housing", CHARCOAL)]
    profile = bd.Pos(m.x_mid, m.label_y) * text_profile(word, LABEL_SIZE, word)
    letters = inlay(profile, z_front)
    return [finish(shell - letters, f"{m.name} housing", CHARCOAL), finish(letters & shell, f"{m.name} housing text", WHITE)]


def keyhole(x, y, z_face, thickness):
    """A keyhole through a plate: the wall screw's head enters at the bottom and slides up, its
    shank in the slot and its head behind the plate."""
    head = column(x, y, z_face - 1, thickness + 2, KEYHOLE_HEAD / 2)
    slot = slab(x - KEYHOLE_SLOT / 2, x + KEYHOLE_SLOT / 2, y, y + KEYHOLE_RISE, z_face - 1, z_face + thickness + 1)
    return head + slot + column(x, y + KEYHOLE_RISE, z_face - 1, thickness + 2, KEYHOLE_SLOT / 2)


def lid(layout, i):
    """A row's back lid, in row coordinates. It sits inside the walls against the corner seats and
    blocks, and prints flat on its outside face. Latches on its top and bottom edges snap into the
    walls, tabs fill the neck slots down to the necks, and a detent tongue is cut in it behind each
    cam ring."""
    m = layout.rows[i]
    z0 = m.z_lid - LID_T
    plate = bd.extrude(bd.Plane.XY.offset(z0) * m.outline(WALL + LID_CLR), amount=LID_T)
    xa, xb = m.latch_x
    reach = LID_CLR + LATCH_BARB  # the barb beyond the lid's edge
    for s in (1, -1):
        edge = s * (m.inner_half - LID_CLR)
        # Free the beam: a slot along its inside, and one through the edge at its free end.
        inner = edge - s * LATCH_B
        plate -= slab(xa, xb + LATCH_SLOT, *sorted((inner, inner - s * LATCH_SLOT)), z0 - 1, z0 + LID_T + 1)
        plate -= slab(xb, xb + LATCH_SLOT, *sorted((inner - s * LATCH_SLOT, edge + s)), z0 - 1, z0 + LID_T + 1)
        # The barb: square at the back, where the pocket holds it, and ramped toward the front, so
        # pushing the lid in springs it past the wall.
        barb = [(edge - s * 0.01, z0), (edge + s * reach, z0), (edge + s * reach, z0 + 0.8), (edge - s * 0.01, z0 + 0.8 + reach + 0.01)]
        plate += yz_prism(barb, xb - LATCH_BARB_W, LATCH_BARB_W)
    # Tabs that fill the neck slots from the lid to the necks.
    # Each joins the lid's edge through the wall, then runs forward inside the slot only, clear of the drum.
    half = NECK_D / 2 + NECK_CLR - 0.15
    neck_back = -(NECK_D / 2 + NECK_CLR + 0.1)
    for (x0, x1), (s0, s1) in (((m.x_left - WALL + 0.15, m.x_left + LID_CLR + 0.5), (m.x_left - WALL + 0.15, m.x_left - 0.1)),
                               ((m.x_right - LID_CLR - 0.5, m.x_right + WALL - 0.15), (m.x_right + 0.1, m.x_right + WALL - 0.15))):
        plate += slab(x0, x1, -half, half, z0, m.z_lid)
        plate += slab(s0, s1, -half, half, m.z_lid - 0.01, neck_back)
    for p in m.drums:
        drum = p.drum
        # Nose: rises from the tongue's free end to a rounded tip just inside the cam's valleys.
        nose = p.span(drum.length + NOSE_W_CLR, drum.end - NOSE_W_CLR)
        tip = drum.end - 0.4  # the tongue's free end, under the outer side of the ring
        root = tip - TONGUE_LEN  # toward the middle of the core
        cut = p.span(root, tip + TONGUE_GAP)
        tongue = p.span(root, tip)
        plate -= slab(*cut, -TONGUE_W / 2 - TONGUE_GAP, TONGUE_W / 2 + TONGUE_GAP, z0 - 1, z0 + LID_T + 1)
        plate += slab(*tongue, -TONGUE_W / 2, TONGUE_W / 2, z0, z0 + TONGUE_T)
        z_tip = -(drum.cam_r - CAM_LIFT - NOSE_PRELOAD)
        tip_r = NOSE_DEPTH / 2
        plate += slab(*nose, -tip_r, tip_r, z0 + TONGUE_T - 0.01, z_tip - tip_r)
        plate += x_cylinder(tip_r, nose[0], nose[1] - nose[0], z=z_tip - tip_r)
    if i == len(layout.rows) - 1:
        # The wall screws' heads go through the keyholes and rest just in front of this lid. The
        # README gives the screws' standoff from the wall: keep it in step.
        standoff = layout.depth - (m.front_out - m.z_lid)
        assert 21 < standoff < 22, f"wall screw heads now sit {standoff:.1f} mm out: update the README"
        for x, y in m.keyholes:
            plate -= keyhole(x, y, z0, LID_T)
    return finish(plate, f"{m.name} lid", CHARCOAL)


def foot(layout, angle=0.0):
    """The foot, in the bottom row's coordinates: folded into the rim behind its lid (angle 0) or
    opened by angle degrees. A pin moulded on each side snaps into a hole in the side wall: those
    are its pivots. Opened square, it lies just above the table behind the column and its short tail
    below the pivot meets the lid, which stops it there."""
    m = layout.rows[0]
    z_back = m.front_out - layout.depth
    y_p, z_p = m.pivot_y, z_back + FOOT_INSET + FOOT_T / 2
    tail = (m.z_lid - LID_T) - z_p  # pivot to the lid's back face
    x0, x1 = m.x_left + FOOT_CLR, m.x_right - FOOT_CLR
    body = slab(x0, x1, 0, FOOT_H, -FOOT_T / 2, FOOT_T / 2)
    # The tail. Opening turns a point at radius r on its lid side toward the lid, so that half is
    # rounded inside the pivot-to-lid distance; the other half stays square, and its end face lands
    # flat on the lid at 90 degrees.
    body += slab(x0, x1, -tail, 0.01, -FOOT_T / 2, 0)
    body += slab(x0, x1, -tail, 0.01, 0, FOOT_T / 2) & x_cylinder(tail - TAIL_RELIEF, x0 - 1, x1 - x0 + 2)
    for xa, d in ((x0, -1), (x1, 1)):  # the pivot pins, chamfered so they ride over the walls
        reach = FOOT_CLR + PIVOT_IN
        pin = x_cylinder(FOOT_T / 2, min(xa, xa + d * reach) - 0.01, reach + 0.02)
        pin = bd.chamfer(pin.faces().sort_by(bd.Axis.X)[0 if d < 0 else -1].edges(), 1.0)
        body += pin
    # Room for each detent tongue to flex back through the folded foot.
    for p in m.drums:
        tip = p.drum.end - 0.4
        a, b = p.span(tip - TONGUE_LEN - 1, tip + TONGUE_GAP + 1)
        body -= slab(a, b, -TONGUE_W / 2 - 2 - y_p, TONGUE_W / 2 + 2 - y_p, -FOOT_T, FOOT_T)
    body = bd.Rot(-angle, 0, 0) * body
    return finish(bd.Pos(0, y_p, z_p) * body, "Foot", CHARCOAL)


def drum_parts(p):
    """A placed drum's core, cap, knobs and coupler, in row coordinates."""
    drum = p.drum
    parts = [p.place(finish(core(drum, p.cap_end), f"{p.name} drum", CHARCOAL)),
             p.place(finish(cap(drum, p.cap_end), f"{p.name} cap", CHARCOAL))]
    parts.append(p.place(bd.Pos(drum.end, 0, 0) * knob()))
    if p.cap_end == "knob":
        parts.append(p.place(finish(bd.Pos(-CAP_T, 0, 0) * bd.mirror(knob(), bd.Plane.YZ), "Knob", WHITE)))
    if p.cap_end == "pin":
        parts.append(p.place(finish(bd.Pos(-CAP_T, 0, 0) * bd.mirror(coupler(), bd.Plane.YZ), "Date coupler", CHARCOAL)))
    return parts


SHOWN = {"Weekday": 0, "Tens": 3, "Units": 0, "Month": 10}  # "mandag den 30. november"


def calendar(language="da", standing=False, shown=SHOWN):
    """The whole calendar, Z up, facing -Y; standing opens the foot, and each drum turns to show
    the face `shown` names."""
    layout = Layout(tuple(modules()))
    parts = []
    for i, m in enumerate(layout.rows):
        move = layout.move(i)
        parts += [move * s for s in housing(layout, i, language)]
        parts.append(move * lid(layout, i))
        for p in m.drums:
            turn = move * bd.Rot(-p.drum.face_angle(shown.get(p.name, 0)), 0, 0)
            parts += [turn * s for s in drum_parts(p)]
            for k in range(p.drum.n):
                parts += [turn * s for s in place_tile(p, k, tile(p, k, language))]
    parts.append(layout.move(0) * foot(layout, 90 if standing else 0))
    return bd.Rot(90, 0, 0) * bd.Compound(children=parts, label=f"Class calendar ({language})")


# ----------------------------------------------------------------------------- print poses

def on_bed(shapes, rotation):
    """Turn parts into their print pose and stand them on z = 0, centred on the origin."""
    turned = [rotation * s for s in shapes]
    box = bd.Compound(children=turned).bounding_box()
    move = bd.Pos(-(box.min.X + box.max.X) / 2, -(box.min.Y + box.max.Y) / 2, -box.min.Z)
    return [move * s for s in turned]


FACE_DOWN = bd.Rot(180, 0, 0)  # housings and tiles: their +Z face on the bed
END_DOWN = bd.Rot(0, 90, 0)  # drums and knobs: their +X end (the cam end, the knob's face) on the bed
BOSS_UP = bd.Rot(0, -90, 0)  # caps and the coupler: +X up
AS_IS = bd.Rot(0, 0, 0)  # lids and the foot


def prints(layout):
    """Every printed part except the tiles and the lettered housings, each in its print pose:
    {name: [solids]}."""
    out = {}
    for i, m in enumerate(layout.rows):
        if not m.label:
            out[f"{m.name} housing"] = on_bed(housing(layout, i), FACE_DOWN)
        out[f"{m.name} lid"] = on_bed([lid(layout, i)], AS_IS)
        for p in m.drums:
            out[f"{p.name} drum"] = on_bed([finish(core(p.drum, p.cap_end), f"{p.name} drum", CHARCOAL)], END_DOWN)
            out[f"{p.name} cap"] = on_bed([finish(cap(p.drum, p.cap_end), f"{p.name} cap", CHARCOAL)], BOSS_UP)
    out["Knob"] = on_bed([knob()], END_DOWN)
    out["Date coupler"] = on_bed([coupler()], BOSS_UP)
    out["Foot"] = on_bed([foot(layout)], AS_IS)
    return out


def label_prints(layout, language):
    """The housings that carry words, in their print pose: {name: [housing, lettering]}."""
    # Turned a quarter turn on the bed: across it, with the rails, the date row's housing is too
    # deep to share an A1 mini's plate with the prime tower; along it, it fits beside the tower.
    return {f"{m.name} housing": on_bed(housing(layout, i, language), bd.Rot(0, 0, 90) * FACE_DOWN)
            for i, m in enumerate(layout.rows) if m.label}


FIT_LENGTH = 8.0


def fit_test():
    """Short pieces of the fits that matter: a core slice with its dovetail slots and hex socket,
    a plain tile to slide into it, a knob's stub with its collar to try in the socket, a piece of
    side wall whose slot the stub's neck turns in, and a rail with its groove."""
    slice_ = core_tube(WEEKDAY, FIT_LENGTH, floor=2.0) - hex_prism(HEX_AF + 2 * HEX_CLR, -1, FIT_LENGTH + 2)
    stub = knob() & slab(-KEY_L - 1, END_GAP + WALL, -KNOB_D, KNOB_D, -KNOB_D, KNOB_D)
    half = NECK_D / 2 + NECK_CLR
    wall = slab(0, WALL, -15, 15, -20, 15) - yz_prism([(-half, -21), (half, -21), (half, 0), (-half, 0)], -1, WALL + 2)
    wall -= x_cylinder(half, -1, WALL + 2)
    rail = slab(-6, 6, -2, 0, 0, 2 * FIT_LENGTH) + xy_prism(rail_profile(0, 0), 0, 2 * FIT_LENGTH)
    top = WALL + RAIL_TIP + 0.3 + BLOCK_ROOF
    groove = slab(-6, 6, 0, top, 0, 2 * FIT_LENGTH) - xy_prism(rail_profile(0, 0, RAIL_CLR, 0.3, 1), -1, 2 * FIT_LENGTH + 2)
    return {
        "Core slice": on_bed([finish(slice_, "Core slice", CHARCOAL)], END_DOWN),
        "Tile slice": on_bed([finish(tile_shape(WEEKDAY, FIT_LENGTH), "Tile slice", CHARCOAL)], FACE_DOWN),
        "Stub": on_bed([finish(stub, "Stub", WHITE)], END_DOWN),
        "Wall slice": on_bed([finish(wall, "Wall slice", CHARCOAL)], BOSS_UP),
        "Rail": on_bed([finish(rail, "Rail", CHARCOAL)], AS_IS),
        "Groove": on_bed([finish(groove, "Groove", CHARCOAL)], AS_IS),
    }


if __name__ == "__main__":
    from cad import model

    layout = Layout(tuple(modules()))
    print(f"calendar {WIDTH:.1f} ({WIDTH + 2 * (KNOB_GAP + KNOB_W):.1f} with the knobs) x {layout.height:.1f} x {layout.depth:.1f} mm")
    for m in layout.rows:
        for p in m.drums:
            print(f"  {p.name}: radius {p.drum.radius:.1f}, font {p.size}")
    model(calendar("da", standing=True), name="Class calendar")
