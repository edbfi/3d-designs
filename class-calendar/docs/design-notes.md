# Design notes

How the concept was chosen, and the numbers behind each decision. The calendar has not been test-printed yet: the fits, the click and the stand are as designed, not as measured.

## Brief

A colleague's AI-generated picture of a classroom calendar: three rows (weekday, date 00–31, month) on drums behind windows, turned by knobs that click, 360 × 250 × 50 mm, for a special-needs class. The wishes were simple to use, quiet, robust, enclosed and no loose parts; for this build, also children turning it themselves, Danish and English, on a wall or standing on its own in front of a table, and printing on an A1 mini or A2L with a four-slot AMS lite.

## Concept

Three reviewers (Claude Opus, GPT Sol and Gemini 4 Neon) were asked independently which display to use. All three chose prism drums with slide-in face tiles.

| Concept | Why it won or lost |
|---|---|
| **Prism drums with tiles** (chosen) | Turns both ways and wraps round (December to January) by itself. Every face is captive. Flat tiles print crisp multi-colour text and can be swapped for another language. |
| Split-flap | About 60 mm deep, but the flaps drop with a click, turn one way only, and 33 thin flaps are fragile in children's hands. |
| Discs behind windows | Thin, but a full month name read upright needs a disc about 335 mm across at 18 mm text. |
| Sliding strips or belts | The loop for 12 positions is far longer than the box, or needs hinges that rattle and wear. |

## Drum size

A prism with N faces of pitch s is s / sin(π/N) across its corners, and that sets the module's depth. With s = 28 mm (15 mm capitals, ascenders to descenders 21.6 mm, plus margins):

| Drum | N | Across the corners |
|---|---|---|
| Weekday | 7 | 65 mm |
| Units | 10 | 91 mm |
| Tens | 8 (blank, 1, 2, 3 twice) | 93 mm, with a 35.7 mm pitch so its faces sit as far out as the units' |
| Month | 12 | 108 mm |

The picture's 50 mm depth leaves about 11 mm of face for the month: 7 mm text. The month drum, its thumbwheel standing 6 mm proud of the front and the click behind it make the calendar about 13 cm deep; the shallower modules stand on spacers so every front sits in one plane.

The longest words set the drum length: "Wednesday" is 121 mm and "September" 115 mm at this size, and each window leaves 3 mm either side.

## Decisions

| Decision | Value | Why |
|---|---|---|
| Layout | Header and weekday on top, date and month below | Reads as a sentence and keeps it near square, 301 × 246 mm, instead of the picture's 360 × 250 with a title row. |
| Date | Tens and units on one axle, one thumbwheel each, cap to cap in one window | A single knob that skips 31 to 01 needs a carry mechanism like a big-date watch's: more parts that can jam. Turning both wheels four days a month is also a tens-and-units lesson. 00 and 32–39 can be set; that's left to the adult. |
| Tens | Blank, not 0 | "5." reads as a date; "05." doesn't. |
| Thumbwheels | The drum's own end, 6 mm proud of the front, 0.8 mm from its slot's edges | Next to its window, so the child sees what it turns. Nothing sticks out to snap off, and the small gap keeps fingers from being drawn in. |
| Click | A wavy cam ring beside each thumbwheel; a 2.2 mm tongue cut in the back lid presses a rounded nose into its valleys | No ratchet teeth to snap. At rest the nose presses 0.2 mm, so the drum doesn't rattle and PLA has almost no load to creep under; between faces it rises 2 mm. The cam sits at the thumbwheel end, so the caps at the other end can be thin and the two date digits sit close. |
| Tiles | Printed face down on the textured plate, text inlaid 0.6 mm (three layers), dovetail rib on the back | Crisp, flush lettering in the first layers, so a plate changes colour only a few times. The rib slides into the core, and the cap closes the slots. |
| Weekday plates | Three colours and the lettering per plate at most | Fits a four-slot AMS lite. |
| Stand | Two fins at the lower corners that swing out square to the panel | The calendar stands on its flat bottom, its weight roughly 60 mm in front of the panel. A leg that tilted it back would need about 30° of tilt before it bore any weight, and a leg long enough to reach the table from the panel can't fold inside it. The fins take a backward push in their own plane; their tails stop them at 90°, and their toes stand 1 mm off the table. |
| Wall | Two keyholes, their heads' pockets hidden behind modules; bumpers keep the panel square over the folded fins | |
| Projects | Mechanism, Danish and English, per printer | Bambu Studio takes at most 36 plates in a project; together they needed 41 on the A1 mini. |
