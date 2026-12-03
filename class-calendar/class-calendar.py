"""Class calendar: "I dag er mandag / 30. november" on drums behind windows, turned by thumbwheels.

Four modules sit on a back panel in two rows: the header and the weekday on top, the date and the
month below. Each drum is a prism whose flat faces carry slide-in tiles, printed face down with
their word inlaid flush in a second colour. A drum's thumbwheel is its own end, standing through
a slot in the front beside its window. Next to the thumbwheel, a wavy cam ring turns with the
drum; a tongue cut in the module's back lid presses a nose into the cam's valleys, which gives
the quiet click and lines each face up with the window.

Module coordinates, in millimetres: X runs along the axle (left to right as you face the
calendar), Y is up and Z points at the viewer, with the axle on the X axis. The face showing in
a window is the one at +Z. The calendar's coordinates have the back panel's front face on z = 0
and its lower left corner at the origin; `calendar()` turns the result Z-up for the viewer.
"""
from dataclasses import dataclass, field
from functools import cached_property
from math import cos, pi, sin, sqrt, tan
from pathlib import Path

import build123d as bd

HERE = Path(__file__).resolve().parent
FONT = HERE / "fonts" / "AtkinsonHyperlegible-Bold.ttf"

# Colours (sRGB). One warm white and one charcoal spool serve the housings, drums, panel and
# all the lettering; the weekday tiles add their seven colours.
WHITE = "#ECE8E1"  # warm white: housings, lids, spacers, light lettering, date and month tiles
CHARCOAL = "#3A3D42"  # drums, caps, axles, back panel, stand, dark lettering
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
HEADER = {"da": "I dag er", "en": "Today is"}
WEEKDAYS = {
    "da": ["Mandag", "Tirsdag", "Onsdag", "Torsdag", "Fredag", "Lørdag", "Søndag"],
    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
}
MONTHS = {
    "da": ["Januar", "Februar", "Marts", "April", "Maj", "Juni", "Juli", "August", "September",
           "Oktober", "November", "December"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September",
           "October", "November", "December"],
}
DATE_DOT = {"da": ".", "en": ""}  # "30. november", "30 November"
TENS_FACES = [None, "1", "2", "3"] * 2  # eight faces, the four tens twice; blank, not 0, before 1 to 9

# Faces and tiles
FACE = 28.0  # face pitch: the width of one drum face, across the text lines
FONT_SIZE = 22.5  # 15 mm capitals; ascenders to descenders span 0.96 of this
TEXT_MARGIN = 3.0  # least space between the text and the window's ends
WINDOW_H = FACE - 1.6  # window height: one face shows, its neighbours stay hidden
TILE_T = 2.4  # tile plate thickness
TILE_GAP = 0.6  # gap between neighbouring tile faces
TILE_END = 0.3  # tile's clearance at each end: the cap and the cam ring
INLAY = 0.6  # text inlay depth: three 0.2 mm layers
RIB_W = 7.0  # dovetail rib width where it meets the tile
RIB_H = 1.8  # dovetail rib height
RIB_FLARE = 30.0  # dovetail side angle from the rib's axis, degrees: within 45 degrees of vertical as printed
SLOT_CLR = 0.2  # dovetail slot clearance, per side
SLOT_DEPTH = RIB_H + 0.3

# Drum core, cam ring, cap and axle
CORE_WALL = 4.5  # core tube wall, which holds the dovetail slots
AXLE_D = 8.0  # printed axle; flats front and back so it prints flat
AXLE_FLAT = 3.4  # half-thickness across the flats
AXLE_CHAMFER = 5.2  # |y| + |z| limit: 45 degree flanks from the flats to the round
BORE = AXLE_D + 0.6  # drum bore: 0.3 mm running clearance per side
MOUTH = 0.4  # chamfer on bore mouths that print on the bed, against elephant's foot
HUB_R = 8.5  # hub tube outer radius
CAP_T = 2.5  # end cap, which locks the tiles in
CAP_OVER = 0.6  # cap radius beyond the core's flat faces: it covers the dovetail slots
CAP_BOSS_H = 4.0  # depth the cap's key boss enters the core
KEY_CLR = 0.25  # cap boss clearance in the core, per side
CAM_T = 5.0  # cam ring width along the axle
CAM_LIFT = 2.0  # cam lobe height: how far the nose rises between faces
CAM_CLEAR = 0.3  # cam valleys beyond the core tube's corners, which stand on the ring as printed
NOSE_PRELOAD = 0.2  # how far the nose presses into a valley at rest, so the drum doesn't rattle

# Thumbwheel
WHEEL_W = 8.0  # thumbwheel width along the axle
WHEEL_PROUD = 6.0  # how far the thumbwheel stands in front of the front face
KNURLS = 40  # grooves round the thumbwheel
KNURL_R = 1.4
WHEEL_CHAMFER = 1.0

# Module housing, lid and spacer
WALL = 3.0  # side, top and bottom walls
FRONT_T = 3.0  # front plate
LID_T = 3.0  # back lid
CLR_FRONT = 1.2  # drum corners to the front plate
CLR_BACK = 1.5  # thumbwheel to the walls and lid
AXIAL_CLR = 0.5  # drum ends to the side walls, and between drums sharing an axle
SLOT_GAP = 0.8  # thumbwheel to the edges of its slot: small, so fingers can't be drawn in
WINDOW_CHAMFER = 2.0  # leaves a 1 mm edge round the window
WINDOW_MARGIN = 2.5  # core's cap end to the window's end
DIVIDER = 8.0  # window end to the core's cam end: front plate between window and thumbwheel
MERGE_WINDOWS = 15.0  # windows of drums on one axle closer than this become one
CORNER_R = 8.0
EDGE_CHAMFER = 1.2  # front perimeter
SCREW_PILOT = 2.6  # M3 screws cut their own thread in the bosses
SCREW_CLEAR = 3.4
SCREW_HEAD = 6.4  # pocket for an M3 pan head
BOSS_R = 4.0
SLOT_FIT = 0.1  # axle in its wall slot, per side
SPACER_MIN = 6.0  # the deepest module's spacer: room for its tongue to flex
FLANGE_T = 2.5  # spacer flange, which clamps the lid
COLUMN_R = 4.0  # spacer columns the panel screws into
PANEL_SCREW_DEPTH = 9.0  # pilot depth for the panel screws (M3 x 10)

# Detent tongue, cut in the back lid
TONGUE_LEN = 30.0
TONGUE_W = 8.0
TONGUE_T = 2.2
TONGUE_GAP = 0.8
NOSE_W_CLR = 0.6  # nose to each side of the cam ring
NOSE_DEPTH = 5.0  # nose size across the cam, along Y

# Back panel, wall hanging and stand
GAP = 6.0  # between modules, where the panel shows
BORDER = 8.0  # panel beyond the modules at the sides and top; the bottom is flush, so it stands
FLANGE_RIM = 12.0  # width of the spacer's flange round the lid's edge
PANEL_T = 5.0
PANEL_R = 12.0
KEYHOLE_HEAD = 9.0  # keyhole entry, for a wall screw's head
KEYHOLE_SLOT = 4.2  # slot the screw's shank slides up
KEYHOLE_RISE = 10.0
KEYHOLE_LIP = 2.0  # panel left behind the screw head
FIN_LEN = 80.0  # stand fin: pivot to toe
FIN_H = 50.0  # fin height at the pivot
FIN_T = 6.0
FIN_GAP = 1.5  # folded fin to the panel
FIN_X = BORDER + 20  # pivot in from the panel's side edge, clear of the module screws
FIN_Y = 12.0  # fin's lower edge at the pivot, above the table
FIN_TOE = 1.0  # toe above the table: it catches the calendar almost at once if it tips back
FIN_TAIL = FIN_GAP + FIN_T / 2  # fin beyond the pivot: it meets the panel when the fin is square to it
TAIL_RELIEF = 0.5  # the tail's panel-side half is this much shorter, so only its middle meets the panel
EAR_H = 7.0  # hinge ears above and below each fin
EAR_W = 10.0
EAR_CLR = 0.5
BUMPER = 11.0  # bumpers behind the panel: the folded fins and their ears sit inside them
JOINT_W = 12.0  # dovetail tabs joining the panel pieces on a small bed
JOINT_D = 8.0
JOINT_CLR = 0.15


def finish(shape, label, color):
    shape.label = label
    shape.color = color
    return shape


def yz_prism(points, x0, length):
    """Extrude a closed outline given as (y, z) points along +X from x0."""
    face = bd.Plane.YZ.offset(x0) * bd.Polygon(*points, align=None)
    return bd.extrude(face, amount=length, dir=(1, 0, 0))


def x_cylinder(radius, x0, length, y=0.0, z=0.0):
    """A cylinder along X from x0."""
    return bd.Pos(x0 + length / 2, y, z) * bd.Rot(0, 90, 0) * bd.Cylinder(radius, length)


def y_cylinder(radius, y0, length, x=0.0, z=0.0):
    """A cylinder along Y from y0."""
    return bd.Pos(x, y0 + length / 2, z) * bd.Rot(90, 0, 0) * bd.Cylinder(radius, length)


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


def polygon_points(n, apothem):
    """A regular n-gon round the X axis with a face centred on +Z."""
    radius = apothem / cos(pi / n)
    return [(radius * sin(pi / n + 2 * pi * j / n), radius * cos(pi / n + 2 * pi * j / n)) for j in range(n)]


def text_profile(word, size=FONT_SIZE):
    """Word outline on the XY plane, centred on its width, with the baseline placed so every word
    sits at the same height: the font's span from descenders to ascenders is centred on y = 0."""
    span = bd.Text("Tdgyj", font_size=size, font_path=str(FONT), align=None).bounding_box()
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
    then its cam ring and thumbwheel."""
    n: int  # faces
    length: float  # core length along the axle
    face: float = FACE  # face pitch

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
    def end(self):  # far side of the thumbwheel
        return self.length + CAM_T + WHEEL_W

    @cached_property
    def visible(self):
        """(start, end) of the core that shows through the window."""
        return WINDOW_MARGIN, self.length - DIVIDER

    def face_angle(self, k):
        """Rotation about X that brings face k to the front: face 1 sits below face 0, so turning
        the thumbwheel's front upward shows the next face."""
        return 360 * k / self.n

    def cam_radius(self, phi):
        # Valleys sit straight behind the axle (phi = pi) whenever a face is at the front.
        return self.cam_r - CAM_LIFT * (1 + cos(self.n * (phi - pi))) / 2


WEEKDAY = Drum(7, 142.0)
MONTH = Drum(12, 142.0)
UNITS = Drum(10, 40.0)
# The tens share the units' axle, so their faces must sit as far out: a wider face pitch on eight faces.
TENS = Drum(8, 36.0, face=2 * UNITS.apothem * tan(pi / 8))


@dataclass(frozen=True)
class Placed:
    """A drum in a module: x0 is its cap end; hand +1 puts its thumbwheel to the right, -1 to the left."""
    drum: Drum
    x0: float
    hand: int
    name: str
    faces: dict  # language -> [(text or None, background, ink)], one per face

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
    profile = text_profile(word)
    width = profile.bounding_box().size.X
    room = drum.visible[1] - drum.visible[0] - 2 * TEXT_MARGIN
    assert width <= room, f"{word!r} is {width:.1f} mm wide; the window holds {room:.1f} mm"
    # Centre the word on the visible part of the core, measured along the module's X.
    shift = p.x(sum(drum.visible) / 2) - p.x(drum.length / 2)
    ink_body = inlay(bd.Pos(shift, 0) * profile, 0)
    return [finish(body - ink_body, f"{name} tile", background), finish(ink_body & body, f"{name} text", ink)]


def place_tile(p, k, parts):
    """Move a display-pose tile onto face k of a placed drum."""
    drum = p.drum
    centre = p.x(drum.length / 2)
    move = bd.Pos(centre, 0, 0) * bd.Rot(drum.face_angle(k), 0, 0) * bd.Pos(0, 0, drum.apothem)
    return [move * s for s in parts]


def core_tube(drum, length, floor=0.0):
    """The slotted core tube and its hub, from x = 0 to length, bored for the axle. A floor at
    the +X end joins the hub to the tube where no cam ring does."""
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
    hub = x_cylinder(HUB_R, 0, length)
    return (tube + hub) - x_cylinder(BORE / 2, -1, length + 2)


def core(drum, wheel_r):
    """Core, cam ring and thumbwheel in one piece, in drum coordinates. It prints standing on the
    thumbwheel; the core's corners stand on the cam ring."""
    cam = yz_prism(ring_points(drum.cam_radius), drum.length - 0.01, CAM_T + 0.02)
    x_wheel = drum.length + CAM_T
    wheel = x_cylinder(wheel_r, x_wheel, WHEEL_W)
    wheel = bd.chamfer(wheel.edges().filter_by(bd.GeomType.CIRCLE), WHEEL_CHAMFER)
    grooves = [bd.Rot(360 * i / KNURLS, 0, 0) * x_cylinder(KNURL_R, x_wheel - 1, WHEEL_W + 2, z=wheel_r)
               for i in range(KNURLS)]
    wheel = wheel.cut(*grooves)
    bore = x_cylinder(BORE / 2, drum.length - 1, CAM_T + WHEEL_W + 2)
    mouth = bd.Pos(drum.end - MOUTH, 0, 0) * bd.Rot(0, 90, 0) * bd.Cone(
        BORE / 2, BORE / 2 + MOUTH + 0.01, MOUTH + 0.01, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    return core_tube(drum, drum.length) + ((cam + wheel) - bore - mouth)


def cap(drum):
    """End cap, in drum coordinates against the core's x = 0 end. Its polygonal boss keys it into
    the core, and its disc covers the dovetail slots so the tiles can't slide out."""
    disc = x_cylinder(drum.core + CAP_OVER, -CAP_T, CAP_T)
    boss = yz_prism(polygon_points(drum.n, drum.core - CORE_WALL - KEY_CLR), -0.01, CAP_BOSS_H + 0.01)
    boss -= x_cylinder(HUB_R + KEY_CLR, -1, CAP_BOSS_H + 2)
    mouth = bd.Pos(-CAP_T + MOUTH, 0, 0) * bd.Rot(0, -90, 0) * bd.Cone(
        BORE / 2, BORE / 2 + MOUTH + 0.01, MOUTH + 0.01, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    return (disc + boss) - x_cylinder(BORE / 2, -CAP_T - 1, CAP_T + CAP_BOSS_H + 2) - mouth


# ----------------------------------------------------------------------------- modules

@dataclass(frozen=True)
class Module:
    name: str
    drums: tuple = ()  # Placed drums, all on one axle
    width: float = 0.0  # outside width, for a module without drums
    half_h: float = 0.0  # outside half-height; at least what the thumbwheels need
    header: dict = field(default_factory=dict)  # language -> lettering, for the header

    @cached_property
    def front_in(self):  # axle to the inside of the front plate
        return max(p.drum.radius for p in self.drums) + CLR_FRONT

    @cached_property
    def front_out(self):
        return self.front_in + FRONT_T if self.drums else 0.0

    @cached_property
    def wheel_r(self):
        return self.front_out + WHEEL_PROUD

    @cached_property
    def x_left(self):  # inside face of the left wall
        if not self.drums:
            return -self.width / 2 + WALL
        return min(min(p.span(-CAP_T, p.drum.end)) for p in self.drums) - AXIAL_CLR

    @cached_property
    def x_right(self):
        if not self.drums:
            return self.width / 2 - WALL
        return max(max(p.span(-CAP_T, p.drum.end)) for p in self.drums) + AXIAL_CLR

    @cached_property
    def outer_w(self):
        return self.x_right - self.x_left + 2 * WALL

    @cached_property
    def outer_h(self):
        need = self.wheel_r + CLR_BACK + WALL if self.drums else 0.0
        assert self.half_h == 0 or self.half_h >= need, f"{self.name}: too low for its thumbwheels"
        return 2 * max(self.half_h, need)

    @cached_property
    def z_lid(self):  # back of the walls, where the lid sits
        return -(self.wheel_r + CLR_BACK)

    @cached_property
    def natural_depth(self):  # front face to the back of the lid
        return self.front_out - self.z_lid + LID_T

    def outline(self, inset=0.0, radius=CORNER_R):
        x_mid = (self.x_left + self.x_right) / 2
        return bd.Pos(x_mid, 0) * bd.RectangleRounded(self.outer_w - 2 * inset, self.outer_h - 2 * inset, radius)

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
    def bosses(self):
        """Lid screw bosses, sunk 1 mm into the top and bottom walls over the cores."""
        y = self.outer_h / 2 - WALL - BOSS_R + 1
        for p in self.drums:
            assert y - BOSS_R > p.drum.radius + 1, f"{self.name}: screw bosses would touch a drum"
        if len(self.drums) == 1:
            xs = [self.drums[0].x(self.drums[0].drum.length * f) for f in (0.25, 0.75)]
        else:
            xs = [p.x(p.drum.length / 2) for p in self.drums]
        return [(x, s * y) for x in xs for s in (-1, 1)]

    @cached_property
    def columns(self):
        """Columns at the back that the panel screws into: near the corners, clear of the bosses."""
        x = self.outer_w / 2 - WALL - COLUMN_R + 1
        y = self.outer_h / 2 - WALL - COLUMN_R + 1
        x_mid = (self.x_left + self.x_right) / 2
        return [(x_mid + sx * x, sy * y) for sx in (-1, 1) for sy in (-1, 1)]


def housing(m):
    """Front plate and walls in one piece, in module coordinates. It prints face down."""
    z_front = m.front_out
    outer = bd.extrude(bd.Plane.XY.offset(m.z_lid) * m.outline(), amount=z_front - m.z_lid)
    outer = bd.chamfer(outer.faces().sort_by(bd.Axis.Z)[-1].outer_wire().edges(), EDGE_CHAMFER)
    # Square inside corners: rounded ones would reach into a thumbwheel's sweep.
    cavity = bd.extrude(bd.Plane.XY.offset(m.z_lid - 1) * m.outline(WALL, 1), amount=m.front_in - m.z_lid + 1)
    shell = outer - cavity
    for x, y in m.bosses:
        post = column(x, y, m.z_lid, m.front_in - m.z_lid + 0.5, BOSS_R)
        shell += post - column(x, y, m.z_lid - 1, 11, SCREW_PILOT / 2)
    # Windows, with a 45 degree chamfer that opens toward the viewer.
    for start, end in m.windows:
        mid, w = (start + end) / 2, end - start
        shell -= slab(start, end, -WINDOW_H / 2, WINDOW_H / 2, m.front_in - 1, z_front + 1)
        shell -= bd.loft([bd.Plane.XY.offset(z_front - WINDOW_CHAMFER) * bd.Pos(mid, 0) * bd.Rectangle(w, WINDOW_H),
                          bd.Plane.XY.offset(z_front + 0.01) * bd.Pos(mid, 0) * bd.Rectangle(
                              w + 2 * WINDOW_CHAMFER + 0.02, WINDOW_H + 2 * WINDOW_CHAMFER + 0.02)])
    # Thumbwheel slots: the chord each thumbwheel cuts through the front plate, plus a small gap.
    chord = sqrt(m.wheel_r ** 2 - m.front_in ** 2) + SLOT_GAP
    for p in m.drums:
        a, b = p.span(p.drum.length + CAM_T, p.drum.end)
        shell -= slab(a - SLOT_GAP, b + SLOT_GAP, -chord, chord, m.front_in - 1, z_front + 1)
    # Axle slots, open to the back: the drums drop in from behind.
    half = AXLE_D / 2 + SLOT_FIT
    for x0 in (m.x_left - WALL - 1, m.x_right - 1):
        shell -= yz_prism([(-half, m.z_lid - 1), (half, m.z_lid - 1), (half, 0), (-half, 0)], x0, WALL + 2)
        shell -= x_cylinder(half, x0, WALL + 2)
    return finish(shell, f"{m.name} housing", WHITE)


def lid(m):
    """Back lid, in module coordinates. It prints flat on its outside face. Tabs drop into the
    wall slots to hold the axle, and a detent tongue is cut in it behind each cam ring."""
    z0 = m.z_lid - LID_T
    plate = bd.extrude(bd.Plane.XY.offset(z0) * m.outline(), amount=LID_T)
    for x, y in m.bosses:
        plate -= column(x, y, z0 - 1, LID_T + 2, SCREW_CLEAR / 2)
    # Tabs that fill the axle slots down to the axle's back flat.
    half = AXLE_D / 2 + SLOT_FIT - 0.15
    for x0 in (m.x_left - WALL + 0.15, m.x_right + 0.15):
        plate += slab(x0, x0 + WALL - 0.3, -half, half, m.z_lid - 0.01, -AXLE_FLAT - 0.1)
    for p in m.drums:
        drum = p.drum
        # Nose: rises from the tongue's free end to a rounded tip just inside the cam's valleys.
        nose = p.span(drum.length + NOSE_W_CLR, drum.length + CAM_T - NOSE_W_CLR)
        tip = drum.length + CAM_T - 0.4  # the tongue's free end, under the thumbwheel side of the ring
        root = tip - TONGUE_LEN  # toward the middle of the core
        cut = p.span(root, tip + TONGUE_GAP)
        tongue = p.span(root, tip)
        plate -= slab(*cut, -TONGUE_W / 2 - TONGUE_GAP, TONGUE_W / 2 + TONGUE_GAP, z0 - 1, z0 + LID_T + 1)
        plate += slab(*tongue, -TONGUE_W / 2, TONGUE_W / 2, z0, z0 + TONGUE_T)
        z_tip = -(drum.cam_r - CAM_LIFT - NOSE_PRELOAD)
        tip_r = NOSE_DEPTH / 2
        plate += slab(*nose, -tip_r, tip_r, z0 + TONGUE_T - 0.01, z_tip - tip_r)
        plate += x_cylinder(tip_r, nose[0], nose[1] - nose[0], z=z_tip - tip_r)
    return finish(plate, f"{m.name} lid", WHITE)


def spacer(m, depth):
    """Frame from the lid back to the panel, so every module's front sits in one plane. Its flange
    clamps the lid's edge, the lid screws pass through it, and the panel screws into its columns.
    It prints flange down."""
    z1 = m.z_lid - LID_T  # against the lid
    z0 = m.front_out - depth  # against the panel
    height = z1 - z0
    assert height >= SPACER_MIN - 0.01, f"{m.name}: spacer too shallow for the tongue to flex"
    ring = bd.extrude(bd.Plane.XY.offset(z0) * m.outline(), amount=height)
    ring -= bd.extrude(bd.Plane.XY.offset(z0 - 1) * m.outline(WALL, 1), amount=height - FLANGE_T + 1)
    ring -= bd.extrude(bd.Plane.XY.offset(z0 - 1) * m.outline(FLANGE_RIM, 1), amount=height + 2)
    for x, y in m.columns:
        ring += column(x, y, z0, height, COLUMN_R) - column(x, y, z0 - 1, PANEL_SCREW_DEPTH + 1, SCREW_PILOT / 2)
    for x, y in m.bosses:
        ring -= column(x, y, z1 - FLANGE_T - 1, FLANGE_T + 2, SCREW_CLEAR / 2)
    for p in m.drums:  # room for each tongue to flex back
        tip = p.drum.length + CAM_T - 0.4
        a, b = p.span(tip - TONGUE_LEN - 1, tip + TONGUE_GAP + 1)
        ring -= slab(a, b, -TONGUE_W / 2 - 2, TONGUE_W / 2 + 2, z1 - FLANGE_T - 1, z1 + 1)
    return finish(ring, f"{m.name} spacer", WHITE)


def axle(m):
    length = m.x_right - m.x_left + 2 * WALL
    x0 = m.x_left - WALL
    rod = x_cylinder(AXLE_D / 2, x0, length)
    rod &= slab(x0 - 1, x0 + length + 1, -AXLE_D, AXLE_D, -AXLE_FLAT, AXLE_FLAT)
    # 45 degree flanks between the flats and the round: printed on a flat, its underside needs them.
    d = AXLE_CHAMFER
    rod &= yz_prism([(0, d), (d, 0), (0, -d), (-d, 0)], x0 - 1, length + 2)
    return finish(rod, f"{m.name} axle", CHARCOAL)


def header_shell(m, depth, language):
    """The header: a shell as deep as the modules, with its words inlaid in the front. It prints
    face down, and the panel screws into columns at its back."""
    z0 = -depth
    outer = bd.extrude(bd.Plane.XY.offset(z0) * m.outline(), amount=depth)
    outer = bd.chamfer(outer.faces().sort_by(bd.Axis.Z)[-1].outer_wire().edges(), EDGE_CHAMFER)
    shell = outer - bd.extrude(bd.Plane.XY.offset(z0 - 1) * m.outline(WALL, 1), amount=depth - FRONT_T + 1)
    for x, y in m.columns:
        shell += column(x, y, z0, depth - FRONT_T + 0.5, COLUMN_R) - column(x, y, z0 - 1, PANEL_SCREW_DEPTH + 1, SCREW_PILOT / 2)
    profile = text_profile(m.header[language])
    assert profile.bounding_box().size.X <= m.outer_w - 2 * (WALL + TEXT_MARGIN), f"{m.header[language]!r} is too wide"
    words = inlay(profile, 0)
    return [finish(shell - words, f"{m.name} {language}", WHITE), finish(words & shell, f"{m.name} {language} text", CHARCOAL)]


def digits(dot):
    return [(f"{d}{dot}", *PLAIN) for d in range(10)]


def modules():
    """The four modules, each in its own coordinates."""
    week_faces = {lang: [(w, *c) for w, c in zip(WEEKDAYS[lang], WEEKDAY_COLOURS)] for lang in LANGUAGES}
    month_faces = {lang: [(w, *PLAIN) for w in MONTHS[lang]] for lang in LANGUAGES}
    weekday = Module("Weekday", (Placed(WEEKDAY, 0, 1, "Weekday", week_faces),))
    month = Module("Month", (Placed(MONTH, 0, 1, "Month", month_faces),))
    # Tens and units on one axle, cap to cap, their thumbwheels outside.
    tens = Placed(TENS, -AXIAL_CLR / 2 - CAP_T, -1, "Tens", {lang: [(t, *PLAIN) for t in TENS_FACES] for lang in LANGUAGES})
    units = Placed(UNITS, AXIAL_CLR / 2 + CAP_T, 1, "Units", {lang: digits(DATE_DOT[lang]) for lang in LANGUAGES})
    date = Module("Date", (tens, units), half_h=month.outer_h / 2)
    header = Module("Header", width=date.outer_w, half_h=weekday.outer_h / 2, header=HEADER)
    return dict(header=header, weekday=weekday, date=date, month=month)


# ----------------------------------------------------------------------------- the calendar

@dataclass(frozen=True)
class Layout:
    """Where the modules sit on the panel: {key: (x, y)} of each module's own origin, and the
    depth every module's front stands from the panel."""
    mods: dict

    @cached_property
    def depth(self):
        return max(m.natural_depth for m in self.mods.values() if m.drums) + SPACER_MIN

    @cached_property
    def col_w(self):
        return (self.mods["date"].outer_w, self.mods["month"].outer_w)

    @cached_property
    def row_h(self):  # bottom row, top row
        return (self.mods["month"].outer_h, self.mods["weekday"].outer_h)

    @cached_property
    def size(self):
        return (2 * BORDER + sum(self.col_w) + GAP, BORDER + sum(self.row_h) + GAP)

    @cached_property
    def origins(self):
        cols = (BORDER, BORDER + self.col_w[0] + GAP)
        rows = (0.0, self.row_h[0] + GAP)
        cells = dict(date=(0, 0), month=(1, 0), header=(0, 1), weekday=(1, 1))
        out = {}
        for key, (c, r) in cells.items():
            m = self.mods[key]
            x = cols[c] + WALL - m.x_left
            y = rows[r] + self.row_h[r] / 2
            out[key] = (x, y)
        return out

    def move(self, key):
        """Module coordinates to calendar coordinates."""
        x, y = self.origins[key]
        return bd.Pos(x, y, self.depth - self.mods[key].front_out)

    @cached_property
    def screws(self):
        """Panel screw positions, in calendar x, y."""
        out = []
        for key, m in self.mods.items():
            x0, y0 = self.origins[key]
            out += [(x0 + x, y0 + y) for x, y in m.columns]
        return out

    @cached_property
    def keyholes(self):
        """Two keyholes under the top row, where a module hides their front openings."""
        w, h = self.size
        y = self.row_h[0] + GAP + self.row_h[1] / 2
        return [(w / 2 - 100, y), (w / 2 + 100, y)]

    @cached_property
    def fins(self):
        """[(pivot x, direction the folded fin points along X)] of the two stand fins. The
        calendar stands on its flat bottom; opened, the fins reach back from its lower corners so
        a push on a thumbwheel can't tip it over."""
        w, _ = self.size
        return [(FIN_X, 1), (w - FIN_X, -1)]


def keyhole(x, y, z_front):
    """A keyhole slot through the panel: the head enters at the bottom from behind and slides up,
    where the slot is narrow on the wall side and the head sits in a pocket nearer the front."""
    lip_z = z_front - PANEL_T
    head = column(x, y, z_front - PANEL_T - 1, PANEL_T + 2, KEYHOLE_HEAD / 2)
    pocket = slab(x - KEYHOLE_HEAD / 2, x + KEYHOLE_HEAD / 2, y, y + KEYHOLE_RISE, lip_z + KEYHOLE_LIP, z_front + 1)
    pocket += column(x, y + KEYHOLE_RISE, lip_z + KEYHOLE_LIP, PANEL_T, KEYHOLE_HEAD / 2)
    slot = slab(x - KEYHOLE_SLOT / 2, x + KEYHOLE_SLOT / 2, y, y + KEYHOLE_RISE, lip_z - 1, z_front + 1)
    slot += column(x, y + KEYHOLE_RISE, lip_z - 1, PANEL_T + 2, KEYHOLE_SLOT / 2)
    return head + pocket + slot


def panel(layout):
    """Back panel, in calendar coordinates: its front on z = 0. It prints face down."""
    w, h = layout.size
    plate = bd.extrude(bd.Pos(w / 2, h / 2, -PANEL_T) * bd.RectangleRounded(w, h, PANEL_R), amount=PANEL_T)
    plate = bd.chamfer(plate.faces().sort_by(bd.Axis.Z)[-1].outer_wire().edges(), EDGE_CHAMFER)
    for x, y in layout.screws:
        plate -= column(x, y, -PANEL_T - 1, PANEL_T + 2, SCREW_CLEAR / 2)
        plate -= column(x, y, -PANEL_T - 1, 1 + PANEL_T - 2.5, SCREW_HEAD / 2)
    for x, y in layout.keyholes:
        plate -= keyhole(x, y, 0)
    # Bumpers keep the panel square to the wall over the folded fins. Like the hinge ears, they
    # must keep clear of the screw heads.
    bumper_r = 7.0
    bumpers = [(w / 2 - 60, h - 30), (w / 2 + 60, h - 30), (w / 2 - 25, 25), (w / 2 + 25, 25)]
    for x, d in layout.fins:  # the folded fins lie between the lower bumpers and the panel's sides
        reach = sorted((x - d * FIN_TAIL, x + d * FIN_LEN))
        for bx, by in bumpers:
            assert not (reach[0] - bumper_r - 1 < bx < reach[1] + bumper_r + 1
                        and by - bumper_r < FIN_Y + FIN_H + EAR_H), "a bumper sits on a folded fin"
    for x, y in bumpers:
        plate += column(x, y, -PANEL_T - BUMPER, BUMPER + 0.01, bumper_r)
    # Hinge ears above and below each fin.
    depth = FIN_GAP + FIN_T + 3
    ears = []
    for x, _ in layout.fins:
        for y0 in (FIN_Y - EAR_CLR - EAR_H, FIN_Y + FIN_H + EAR_CLR):
            ears.append((x, y0))
            ear = slab(x - EAR_W / 2, x + EAR_W / 2, y0, y0 + EAR_H, -PANEL_T - depth, -PANEL_T + 0.01)
            plate += ear - y_cylinder(SCREW_CLEAR / 2, y0 - 1, EAR_H + 2, x=x, z=FIN_PIVOT_Z)
    for sx, sy in layout.screws:
        for x, y in bumpers:
            assert (sx - x) ** 2 + (sy - y) ** 2 > (bumper_r + SCREW_HEAD / 2 + 1) ** 2, "a bumper covers a screw"
        for x, y0 in ears:
            near_x = abs(sx - x) < EAR_W / 2 + SCREW_HEAD / 2 + 1
            near_y = y0 - SCREW_HEAD / 2 - 1 < sy < y0 + EAR_H + SCREW_HEAD / 2 + 1
            assert not (near_x and near_y), "a hinge ear covers a screw"
    return finish(plate, "Back panel", CHARCOAL)


FIN_PIVOT_Z = -PANEL_T - FIN_GAP - FIN_T / 2


def fin(x, d, angle=0.0):
    """A stand fin in calendar coordinates, folded flat behind the panel (angle 0) or opened by
    angle degrees, pointing along d * X from its pivot at x. An M3 screw through each ear,
    cutting its thread in the fin, is a pivot. Its short tail beyond the pivot meets the panel
    when the fin stands square to it, which stops it there; its lower edge falls to a toe just
    clear of the table."""
    pts = [(0, FIN_Y), (8, FIN_Y), (FIN_LEN, FIN_TOE), (FIN_LEN, FIN_TOE + 20), (8, FIN_Y + FIN_H), (0, FIN_Y + FIN_H)]
    body = bd.extrude(bd.Pos(0, 0, -FIN_T / 2) * bd.Polygon(*pts, align=None), amount=FIN_T)
    # The tail. A point of it at radius r, a degrees toward the panel from the fin's midline,
    # reaches the panel's plane once the fin has turned 90 - a degrees, so the panel-side half is
    # rounded inside FIN_TAIL. The other half stays square: its end face lands flat on the panel
    # at 90 degrees, and that's the stop.
    tail = slab(-FIN_TAIL, 0.01, FIN_Y, FIN_Y + FIN_H, -FIN_T / 2, 0)
    tail += slab(-FIN_TAIL, 0.01, FIN_Y, FIN_Y + FIN_H, 0, FIN_T / 2) & y_cylinder(FIN_TAIL - TAIL_RELIEF, FIN_Y - 1, FIN_H + 2)
    body += tail
    for y0 in (FIN_Y - 0.01, FIN_Y + FIN_H - 8):
        body -= y_cylinder(SCREW_PILOT / 2, y0, 8.01)
    if d < 0:
        body = bd.mirror(body, bd.Plane.YZ)
    body = bd.Rot(0, angle * d, 0) * body
    return finish(bd.Pos(x, 0, FIN_PIVOT_Z) * body, "Stand fin", CHARCOAL)


def calendar(language="da", standing=False):
    """The whole calendar, Z up, facing -Y; standing opens the fins."""
    layout = Layout(modules())
    parts = [panel(layout)] + [fin(x, d, 90 if standing else 0) for x, d in layout.fins]
    for key, m in layout.mods.items():
        move = layout.move(key)
        if not m.drums:
            parts += [move * s for s in header_shell(m, layout.depth, language)]
            continue
        parts += [move * housing(m), move * lid(m), move * spacer(m, layout.depth), move * axle(m)]
        for p in m.drums:
            parts += [move * p.place(finish(core(p.drum, m.wheel_r), f"{p.name} drum", CHARCOAL)),
                      move * p.place(finish(cap(p.drum), f"{p.name} cap", CHARCOAL))]
            for k in range(p.drum.n):
                parts += [move * s for s in place_tile(p, k, tile(p, k, language))]
    return bd.Rot(90, 0, 0) * bd.Compound(children=parts, label=f"Class calendar ({language})")


# ----------------------------------------------------------------------------- print poses

def on_bed(shapes, rotation):
    """Turn parts into their print pose and stand them on z = 0, centred on the origin."""
    turned = [rotation * s for s in shapes]
    box = bd.Compound(children=turned).bounding_box()
    move = bd.Pos(-(box.min.X + box.max.X) / 2, -(box.min.Y + box.max.Y) / 2, -box.min.Z)
    return [move * s for s in turned]


FACE_DOWN = bd.Rot(180, 0, 0)  # housings, spacers, panel and tiles: their +Z face on the bed
WHEEL_DOWN = bd.Rot(0, 90, 0)  # drums: +X, the thumbwheel end, on the bed
BOSS_UP = bd.Rot(0, -90, 0)  # caps: the boss, at +X, up
AS_IS = bd.Rot(0, 0, 0)  # lids, axles and the stand


def prints(layout):
    """Every printed part except the tiles, each in its print pose: {name: [solids]}."""
    out = {}
    for key, m in layout.mods.items():
        if not m.drums:
            continue
        out[f"{m.name} housing"] = on_bed([housing(m)], FACE_DOWN)
        out[f"{m.name} lid"] = on_bed([lid(m)], AS_IS)
        out[f"{m.name} spacer"] = on_bed([spacer(m, layout.depth)], FACE_DOWN)
        out[f"{m.name} axle"] = on_bed([axle(m)], AS_IS)
        for p in m.drums:
            out[f"{p.name} drum"] = on_bed([finish(core(p.drum, m.wheel_r), f"{p.name} drum", CHARCOAL)], WHEEL_DOWN)
            out[f"{p.name} cap"] = on_bed([finish(cap(p.drum), f"{p.name} cap", CHARCOAL)], BOSS_UP)
    x, d = layout.fins[0]
    out["Stand fin"] = on_bed([fin(x, d)], AS_IS)
    return out


def header_prints(layout, language):
    m = layout.mods["header"]
    return on_bed(header_shell(m, layout.depth, language), FACE_DOWN)


def panel_pieces(layout, split):
    """The panel whole, or in four pieces joined by dovetail tabs for a small bed. The modules
    span the seams and lock the pieces together."""
    whole = panel(layout)
    if not split:
        return {"Back panel": on_bed([whole], FACE_DOWN)}
    w, h = layout.size
    xm, ym = w / 2, h / 2

    def tab(cx, cy, angle, grow):
        """A dovetail tab reaching along its local +Y from a seam, wider at its tip."""
        pts = [(-JOINT_W / 2 - grow, -1), (JOINT_W / 2 + grow, -1),
               (JOINT_W / 2 + 2 + grow, JOINT_D + grow), (-JOINT_W / 2 - 2 - grow, JOINT_D + grow)]
        prof = bd.Pos(cx, cy) * bd.Rot(0, 0, angle) * bd.Polygon(*pts, align=None)
        return bd.extrude(bd.Pos(0, 0, -PANEL_T - BUMPER - 1) * prof, amount=PANEL_T + BUMPER + 2)

    # Tabs of the right-hand pieces reach left across x = xm; those of the top pieces reach down.
    v_seam = [(xm, h * f, 90) for f in (0.25, 0.75)]
    h_seam = [(w * f, ym, 180) for f in (0.25, 0.75)]
    pieces = {}
    for name, (right, top) in {"lower left": (False, False), "lower right": (True, False),
                               "upper left": (False, True), "upper right": (True, True)}.items():
        x0, x1 = (xm, 2 * w) if right else (-w, xm)
        y0, y1 = (ym, 2 * h) if top else (-h, ym)
        piece = whole & slab(x0, x1, y0, y1, -50, 50)
        for (cx, cy, angle), owns in [(t, right) for t in v_seam] + [(t, top) for t in h_seam]:
            near = (x0 - JOINT_D <= cx <= x1 + JOINT_D) and (y0 - JOINT_D <= cy <= y1 + JOINT_D)
            if not near:
                continue
            piece = piece + (whole & tab(cx, cy, angle, 0)) if owns else piece - tab(cx, cy, angle, JOINT_CLR)
        assert len(piece.solids()) == 1, f"panel {name} is in {len(piece.solids())} pieces"
        pieces[f"Back panel {name}"] = on_bed([finish(piece, f"Back panel {name}", CHARCOAL)], FACE_DOWN)
    return pieces


FIT_LENGTH = 12.0


def fit_test():
    """Short pieces of the fits that matter: a core slice with its dovetail slots and axle bore,
    a plain tile to slide into it, and an axle stub to turn in the bore."""
    weekday = modules()["weekday"]
    rod = axle(weekday) & slab(weekday.x_left - WALL - 1, weekday.x_left + 2 * FIT_LENGTH, -10, 10, -10, 10)
    return {
        "Core slice": on_bed([finish(core_tube(WEEKDAY, FIT_LENGTH, floor=2.0), "Core slice", CHARCOAL)], WHEEL_DOWN),
        "Tile slice": on_bed([finish(tile_shape(WEEKDAY, FIT_LENGTH), "Tile slice", CHARCOAL)], FACE_DOWN),
        "Axle stub": on_bed([finish(rod, "Axle stub", CHARCOAL)], AS_IS),
    }


if __name__ == "__main__":
    from cad import model

    layout = Layout(modules())
    w, h = layout.size
    print(f"calendar {w:.1f} x {h:.1f} mm, modules {layout.depth:.1f} mm deep")
    model(calendar("da", standing=True), name="Class calendar")
