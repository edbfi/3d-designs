# Class calendar

A turn-and-click calendar for a classroom, read top to bottom: "I dag er / mandag / den / 30. / november", or "Today is / Monday / 30 / November". Children set it each morning with the knobs on its sides. Every turn clicks one word or digit into place, quietly, and the drums turn both ways. The mechanism is closed in, and nothing comes loose.

![The calendar standing on its foot](docs/images/calendar.png)

- **One slim column:** three rows screwed together. The weekday is on top with "I dag er" above it, then the date with "den" above it, then the month.
- **Drums with tiles:** each row has a drum behind a window. Each drum is a prism whose faces carry slide-in tiles, each with its word inlaid flush in a second colour. Each weekday has its own colour: Monday green, Tuesday purple, Wednesday orange, Thursday blue, Friday yellow, Saturday pink and Sunday red, lettered in white or charcoal, whichever reads better on it.
- **Knobs:** the weekday and month have a knob on each side, so a child can turn from either side. The date's two digits are two drums, each with its own knob: the left knob turns the left digit. The tens show blank, 1, 2 or 3, so the 5th reads "5.", not "05.".
- **Wall or table:** two keyholes in the back hang it on a wall. A foot folds out of the back of the bottom row and locks square, so the column stands on a table and a push on a knob can't tip it over. On the wall, the foot folds flat into the back.

## What you need

- The mechanism file and one language file for your printer (below), and PLA in warm white, charcoal and the seven weekday colours.
- 14 M3 × 10 pan-head screws: 12 hold the rows' back lids, 2 are the foot's pivots.
- 8 M3 × 12 socket-head (hex) screws join the rows.
- 6 M3 × 35 pan-head screws hold the knobs on the drums.
- A 2.5 mm L-shaped hex key, to join the rows from inside.
- To hang it: two wall screws with heads up to 9 mm across and shanks up to 4 mm, standing 22 to 24 mm out of the wall: the heads go through the keyholes in the top row's lid and rest inside the row, just in front of it.

The screws cut their own thread in the plastic.

## Pick the files

Download the mechanism and one language for your printer and open them in Bambu Studio. The printer, plates and filament are already set. For times and grams, see [`docs/build-summary.md`](docs/build-summary.md).

| Printer | Mechanism | Danish | English |
|---|---|---|---|
| A1 mini | [`class-calendar-mechanism-a1-mini.3mf`](https://github.com/edbfi/3d-designs/releases/download/class-calendar-latest/class-calendar-mechanism-a1-mini.3mf) | [`class-calendar-danish-a1-mini.3mf`](https://github.com/edbfi/3d-designs/releases/download/class-calendar-latest/class-calendar-danish-a1-mini.3mf) | [`class-calendar-english-a1-mini.3mf`](https://github.com/edbfi/3d-designs/releases/download/class-calendar-latest/class-calendar-english-a1-mini.3mf) |
| A2L | [`class-calendar-mechanism-a2l.3mf`](https://github.com/edbfi/3d-designs/releases/download/class-calendar-latest/class-calendar-mechanism-a2l.3mf) | [`class-calendar-danish-a2l.3mf`](https://github.com/edbfi/3d-designs/releases/download/class-calendar-latest/class-calendar-danish-a2l.3mf) | [`class-calendar-english-a2l.3mf`](https://github.com/edbfi/3d-designs/releases/download/class-calendar-latest/class-calendar-english-a2l.3mf) |

Every file uses Bambu PLA Basic, the stock 0.20 mm Standard profile and the textured PEI plate. Nothing needs supports, and every part fits the A1 mini's bed whole.

- **Mechanism:** charcoal for the month row's housing, the lids, drums, caps, coupler and foot, warm white for the knobs. It also holds the tens tiles, which are the same in every language. Plate 1 is the [fit test](#fit-test).
- **Language:** the weekday and date rows' housings, with "I dag er" and "den" (or "Today is") inlaid in warm white, and the weekday, units and month tiles. No plate uses more than four filaments, so each one fits an AMS lite. The weekday tiles are spread over several plates for that reason, grouped by lettering colour.

The back lids carry the springs that make the click, and PETG keeps its spring better than PLA does over the years. If you have PETG in charcoal, print the lids in it.

## Fit test

Print it first, in the filament you'll use for the drums and knobs.

| Sample | Check | If it's wrong |
|---|---|---|
| Tile slice in the core slice | The tile slides into each slot with light friction and doesn't fall out. | `SLOT_CLR` |
| Stub's hex in the core slice | The hex slides in without forcing and doesn't wobble. | `HEX_CLR` |
| Stub's neck in the wall slice | The neck turns freely in the slot without rattling. | `NECK_CLR` |

If anything is wrong, change that setting at the top of [`class-calendar.py`](class-calendar.py) and rebuild (see [Rebuilding](#rebuilding-the-print-files)).

## Assembly

1. **Rows:** stand the month row's housing on a table, the date row's on it and the weekday row's on top, fronts flush. From inside each lower housing, through its open back, drive four M3 × 12 socket-head screws up through its top wall into the row above. They sit in the corners next to the side walls, where an L-shaped hex key reaches them.
2. **Tiles:** slide each tile into its drum's slot from the cap end, in order. The next day, date or month goes on the face below the current one. Push the cap's key into the core, which locks the tiles in.
3. **Knobs:** push a knob's hex into the drum's end and fix it with an M3 × 35 screw through the knob. The weekday and month drums get a knob at each end, through the cap at the cap end. For the date, push the coupler's hex through the tens drum's cap, put a knob on each drum's other end, then slide the coupler's pin into the units drum's cap.
4. **Drums:** lower each drum, with its knobs on, into its row from behind, the knobs' necks down the slots in the side walls.
5. **Lids:** put each lid in, its tabs down into the slots above the necks and its noses against the cam rings, and screw it to the housing with four M3 × 10 screws.
6. **Foot:** lay the foot in the recess behind the bottom row's lid and fix it with an M3 × 10 screw through each side wall. Don't overtighten: the foot has to swing.

To set the calendar, turn a knob's front edge up for the next word, down for the one before.

## Changing the words

The weekday, month, header and date lists are at the top of [`class-calendar.py`](class-calendar.py). Each drum's lettering is sized to fit its longest word, and a word that can't fit stops the build. After a change, rebuild.

The click is set by `TONGUE_T` (the spring's thickness) and `CAM_LIFT` (how far it rises between faces). A thicker spring or a higher lift clicks harder.

## Rebuilding the print files

```bash
../tools/docker/run.sh python3 tools/build.py --jobs 2      # everything; CPUS=2 caps the container lower
../tools/docker/run.sh python3 tools/build.py --jobs 2 --only 'mechanism-a1-mini$'   # the projects whose name matches
```

The repo's shared toolchain in [`../tools/docker/`](../tools/docker) pins build123d and Bambu Studio. The script exports every part, slices every plate with the stock Bambu profiles, and refuses to write a project that fails its checks. It writes the projects to `build/release/`. A full build, without `--only`, also writes the STEP export there, and the image and [build summary](docs/build-summary.md) to `docs/`. When a Bambu Studio step fails, its log is in `build/work/<project>/`. Once a change is merged, `../tools/release.sh class-calendar` publishes the [release](https://github.com/edbfi/3d-designs/releases/tag/class-calendar-latest).

To look at the model while changing it, run `cad run class-calendar.py` with [text-to-cad](https://texttocad.dev). It opens the assembled calendar in the CAD Viewer.

The measurements and decisions behind the design are in [`docs/design-notes.md`](docs/design-notes.md).

## MakerWorld and licence

The mechanism and the two languages are separate print profiles of one listing: a set needs the mechanism and one language.

The model, build script and print files are [AGPL-3.0-or-later](../README.md#licence). The lettering uses [Atkinson Hyperlegible](https://www.brailleinstitute.org/freefont/) Bold by the Braille Institute, bundled under the [SIL Open Font License](fonts/OFL-AtkinsonHyperlegible.txt).
