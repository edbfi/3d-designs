# Class calendar

A turn-and-click calendar for a classroom, read top to bottom: "I dag er / mandag / den / 30. / november", or "Today is / Monday / 30 / November". Children set it each morning with the knobs on its sides. Every turn clicks one word or digit into place, quietly, and the drums turn both ways. The mechanism is closed in, and nothing comes loose.

![The calendar standing on its foot](docs/images/calendar.png)

- **One slim column:** three rows that slide together. The weekday is on top with "I dag er" above it, then the date with "den" above it, then the month.
- **Drums with tiles:** each row has a drum behind a window. Each drum is a prism whose faces carry slide-in tiles, each with its word inlaid flush in a second colour. Each weekday has its own colour: Monday green, Tuesday purple, Wednesday orange, Thursday blue, Friday yellow, Saturday pink and Sunday red, lettered in white or charcoal, whichever reads better on it.
- **Knobs:** the weekday and month have a knob on each side, so a child can turn from either side. The date's two digits are two drums, each with its own knob: the left knob turns the left digit. The tens show blank, 1, 2 or 3, so the 5th reads "5.", not "05.".
- **Wall or table:** two keyholes in the back hang it on a wall. A foot folds out of the back of the bottom row and locks square, so the column stands on a table and a push on a knob can't tip it over. On the wall, the foot folds flat into the back.

## What you need

- The mechanism file and one language file for your printer (below), and PLA in warm white, charcoal and the seven weekday colours.
- No screws: it is all PLA, and the parts slide, snap and click together. A small flat screwdriver helps to open a lid again.
- To hang it: two wall screws with heads up to 9 mm across and shanks up to 4 mm, standing 22 to 24 mm out of the wall: the heads go through the keyholes in the top row's lid and rest inside the row, just in front of it.

## Pick the files

Download the mechanism and one language for your printer and open them in Bambu Studio. The printer, plates and filament are already set. For times and grams, see [`docs/build-summary.md`](docs/build-summary.md).

| Printer | Mechanism | Danish | English |
|---|---|---|---|
| A1 mini | [`class-calendar-mechanism-a1-mini.3mf`](https://github.com/edbfi/3d-designs/releases/download/class-calendar-latest/class-calendar-mechanism-a1-mini.3mf) | [`class-calendar-danish-a1-mini.3mf`](https://github.com/edbfi/3d-designs/releases/download/class-calendar-latest/class-calendar-danish-a1-mini.3mf) | [`class-calendar-english-a1-mini.3mf`](https://github.com/edbfi/3d-designs/releases/download/class-calendar-latest/class-calendar-english-a1-mini.3mf) |
| A2L | [`class-calendar-mechanism-a2l.3mf`](https://github.com/edbfi/3d-designs/releases/download/class-calendar-latest/class-calendar-mechanism-a2l.3mf) | [`class-calendar-danish-a2l.3mf`](https://github.com/edbfi/3d-designs/releases/download/class-calendar-latest/class-calendar-danish-a2l.3mf) | [`class-calendar-english-a2l.3mf`](https://github.com/edbfi/3d-designs/releases/download/class-calendar-latest/class-calendar-english-a2l.3mf) |

Every file uses Bambu PLA Basic, the stock 0.20 mm Standard profile and the textured PEI plate. Nothing needs supports, and every part fits the A1 mini's bed whole.

- **Mechanism:** charcoal for the month row's housing, the lids, drums, caps, coupler and foot, warm white for the knobs. It also holds the tens tiles, which are the same in every language. Plate 1 is the [fit test](#fit-test).
- **Language:** the weekday and date rows' housings, with "I dag er" and "den" (or "Today is") inlaid in warm white, and the weekday, units and month tiles. No plate uses more than four filaments, so each one fits an AMS lite. The weekday tiles are spread over several plates for that reason, grouped by lettering colour.

The springs (the click tongues and the lid latches) bend only a little, so PLA keeps them springy.

## Fit test

Print it first, in the filament you'll use for the drums and knobs.

| Sample | Check | If it's wrong |
|---|---|---|
| Tile slice in the core slice | The tile slides into each slot with light friction and doesn't fall out. | `SLOT_CLR` |
| Stub's hex in the core slice | The hex slides in without forcing and doesn't wobble. | `HEX_CLR` |
| Stub's neck in the wall slice | The neck turns freely in the slot without rattling. | `NECK_CLR` |
| Rail in the groove | The rail slides in from the groove's open end with light friction and doesn't wobble. | `RAIL_CLR` |

If anything is wrong, change that setting at the top of [`class-calendar.py`](class-calendar.py) and rebuild (see [Rebuilding](#rebuilding-the-print-files)).

## Assembly

1. **Rows:** stand the month row's housing on a table. Slide the date row's housing onto it from behind, its grooves over the rails in the month row's top corners, until the fronts line up. Slide the weekday row's onto the date row's the same way.
2. **Tiles:** slide each tile into its drum's slot from the cap end, in order. The next day, date or month goes on the face below the current one. Push the cap's key into the core, which locks the tiles in.
3. **Knobs:** push a knob's hex into each end of the weekday and month drums, through the cap at the cap end. For the date, push the coupler's hex through the tens drum's cap and its pin into the units drum's cap, then a knob into each drum's other end.
4. **Drums:** lower each drum, with its knobs on, into its row from behind: the knobs' necks go down the slots in the side walls, their collars inside the walls and their grips outside. The walls now hold the knobs on.
5. **Lids:** push each lid in, its tabs down into the slots above the necks and its noses against the cam rings, until its latches click into the walls. A lid also locks the row it closes onto the row below. To take a lid out again, push each latch's free end inward with a small flat screwdriver, through the slot beside it, and pull.
6. **Foot:** push the foot into the recess behind the bottom row's lid, pins first, until its pins click into the holes in the side walls.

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
