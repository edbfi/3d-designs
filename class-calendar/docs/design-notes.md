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
| Discs behind windows | Thin, but a full month name read upright needs a disc about 290–335 mm across, as big as the calendar. |
| Sliding strips or belts | The loop for 12 positions is far longer than the box, or needs hinges that rattle and wear. |

## Form

The first build put four boxes (header, weekday, date, month) on a back panel in a 2 × 2 grid. Its preview looked thick and boxy: 301 × 246 × 149 mm standing on its fins. Each box was as deep as its drum, plus a thumbwheel standing out of its front, a spacer to line the fronts up and the panel behind.

The same three reviewers were asked how to make it slimmer and more modern, and each proposed a different form. All three were modelled as look-only mockups to compare by eye.

| Form | Depth | Outcome |
|---|---|---|
| **One column of drums, knobs on the sides** (this design) | 117 mm | Chosen. The drums are kept; the thumbwheels, spacers and panel go. |
| A flat plaque with large discs turning parallel to the wall | 22 mm | Also chosen, as a separate design: it needs a new mechanism, proved by a test print first. |
| A shadow box with loops of hinged cards | 55 mm | Not chosen: 37 hinged cards and their pins can jam and wear. |

## Drum size

A prism with N faces of pitch s is s / sin(π/N) across its corners, and that sets the row's depth. Each drum's face pitch is chosen for its text: the weekday's large, the month's smaller, because the twelve-sided month drum costs the most depth per millimetre of text.

| Drum | N | Face pitch | Across the corners |
|---|---|---|---|
| Weekday | 7 | 39 mm | 90 mm |
| Units | 10 | 30 mm | 97 mm |
| Tens | 8 (blank, 1, 2, 3 twice) | 38.3 mm, so its faces sit as far out as the units' | 100 mm |
| Month | 12 | 26 mm | 100 mm |

Each drum's lettering is fitted to its longest word and its face. The Danish weekdays come out larger than the English, where "Wednesday" sets the size.

## Decisions

| Decision | Value | Why |
|---|---|---|
| Layout | Weekday, date and month rows stacked, the same width, fronts and backs flush | Reads top to bottom like a tear-off calendar. Every housing fits the A1 mini's usable bed (168 mm) whole, so there are no joints across a window. |
| Knobs | Outside the side walls; the weekday and month have one each side | A child turns from either side, and nothing stands out of the front. A knob's stub passes through a slot in the wall into a hex socket in the hub; a collar on the stub inside the wall keeps it on, with no screw. The knobs, drum and cap drop into the housing from behind as one, and the collars keep the caps, and so the tiles, on the drums. |
| Date | Tens and units on one axle, one knob each, cap to cap | A single knob that skips 31 to 01 needs a carry mechanism like a big-date watch's: more parts that can jam. A coupler's hex sits in the tens drum and its pin turns in the units drum, so they carry each other at the middle. The left knob turns the left digit. "0." and 32–39 can be set; that's left to the adult. |
| Tens | Blank, not 0 | "5." reads as a date; "05." doesn't. |
| Click | A wavy cam ring at one end of each drum; a tongue cut in the back lid presses a rounded nose into its valleys | No ratchet teeth to snap. At rest the nose barely presses, so the drum doesn't rattle and PLA has almost no load to creep under; it only bends the tongue between faces, printed flat, so it bends along its layers. The walls go on behind the lid, so the tongue flexes into that recess rather than against the wall. |
| Rows | Joined by dovetail rails in the corners beyond the drums' ends, slid together from behind | No back panel or spacers, which made the first build 22 mm deeper, and no screws. A drum, with its knobs on, drops into its row from behind, so nothing fixed to the housing may stand in its path: the rail blocks and lid seats stand in the corners beyond the drums' ends, where only the knobs' necks pass. That costs the drums some length, and so the weekday a little text size. The row above's lid stops the rails sliding back out. The build checks the drums' path. |
| Lids | Snapped in by a latch on the top and bottom edges | The latch is a beam in the lid's own plane, which is the way printed PLA bends best, and its strain at full travel stays well under PLA's limit; the build asserts it. Its barb is square at the back, so the lid only comes out when the latch is pressed. |
| Corners | Rounded outside, nearly square inside | Larger inside corners reach into the drums' sweep; the outside radius is small enough that the wall stays at least 2 mm thick round it. |
| Words above the windows | "I dag er" and "den" inlaid in the housings; English has nothing above the date | "Den 30." is how Danish says a date; English has no article that reads well without an ordinal ending, and the units drum can't show "st", "nd", "rd" or "th" correctly on its own. The lettered housings go in the language files. |
| Danish words | Lowercase | Danish writes weekdays and months in lowercase. |
| Tiles | Printed face down on the textured plate, text inlaid a few layers deep, dovetail rib on the back | Crisp, flush lettering in the first layers, so a plate changes colour only a few times. The rib slides into the core, and the cap closes the slots. |
| Weekday lettering | White or charcoal, whichever contrasts more with the tile | White on the green, orange and pink came out at 2.3–2.8:1 (WCAG contrast); charcoal gives 3.2–4.0:1 there. |
| Weekday plates | Grouped by lettering colour, three tile colours per plate at most | Fits a four-slot AMS lite. |
| Stand | A foot that folds out of the recess behind the bottom row's lid, on pins moulded on its sides | Opened square, it lies just above the table behind the column, so it catches the column as soon as it tips back. A short tail below its pivot lands flat on the lid at 90°, which stops it there; the tail's lid-side half is rounded so it swings clear. The pins snap into the side walls as they give. The build checks the swing every 10°. |
| Wall | Two keyholes in the top row's lid | The wall screws' heads go through the lid and rest inside the row, in front of it, where the drum's sweep has turned away; the build asserts the room. The lid's edges carry the column's weight into the walls; its latches only resist the small pull of the column leaning off the wall. Folded, the foot is flush with the back. |
| Projects | Mechanism, Danish and English, per printer | A set needs the mechanism and one language. |
