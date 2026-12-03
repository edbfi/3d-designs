"""Build and slice-check the class calendar's Bambu Studio projects, and export its STEP.

  ../tools/docker/run.sh python3 tools/build.py --jobs 2
  ../tools/docker/run.sh python3 tools/build.py --jobs 2 --only a1-mini

The projects and the STEP go to build/release/; docs/build-summary.* is rewritten after a full
build.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import importlib.util
import json
import multiprocessing
import struct
from pathlib import Path
import zipfile

import build123d as bd

ROOT = Path(__file__).resolve().parents[1]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


design = load_module("class_calendar", ROOT / "class-calendar.py")
bambu = load_module("lettering_build", ROOT.parent / "streaming-lettering" / "tools" / "build.py")

PRINTERS = ["a1-mini", "a2l"]
# One project per printer for the mechanism, and one for each language's lettering: Bambu Studio
# takes at most 36 plates in a project, and a set needs the mechanism and one language.
LANGUAGES = {"da": "danish", "en": "english"}
PRODUCTS = ["mechanism", *LANGUAGES.values()]
PALETTE = [design.WHITE, design.CHARCOAL] + [bg for bg, _ in design.WEEKDAY_COLOURS]
# Weekday tile plates: at most three background colours and one lettering colour each, so every
# plate fits a four-slot AMS lite.
WEEKDAY_PLATES = [[0, 1, 2], [3, 5, 6], [4]]


class Project(bambu.Project):
    @property
    def key(self):
        return f"class-calendar-{self.product}-{self.printer}"


def export_mesh(shape, path):
    if not shape.is_valid or not bd.export_stl(shape, str(path), tolerance=0.012, angular_tolerance=0.12):
        raise ValueError(f"Invalid geometry or export failure for {path.name}")
    if bambu.stl_bad_edges(path) or bambu.stl_slivers(path):
        raise ValueError(f"Open mesh or stray slivers in {path.name}")


def colour_of(shape):
    rgb = tuple(shape.color)[:3]
    return "#" + "".join(f"{round(channel * 255):02X}" for channel in rgb)


def tiles(p, language):
    """[(label, solids)] for every face of a placed drum, in print pose."""
    out = []
    for k in range(p.drum.n):
        solids = design.tile(p, k, language)
        word = p.faces[language][k][0]
        out.append((f"{p.name} {word or 'blank'}", design.on_bed(solids, design.FACE_DOWN)))
    return out


def plate_groups(layout, product, printer):
    """[(plate name, object label, solids)], in plate order. A plate that overflows the bed is
    split by the packer into "<name> 1 of n" and so on."""
    mods = layout.mods
    if product != "mechanism":
        language = next(lang for lang, name in LANGUAGES.items() if name == product)
        groups = [("Header", "Header", design.header_prints(layout, language))]
        week = tiles(mods["weekday"].drums[0], language)
        for i, days in enumerate(WEEKDAY_PLATES, start=1):
            groups += [(f"Weekday tiles {i}", *week[d]) for d in days]
        units = tiles(mods["date"].drums[1], language)
        months = tiles(mods["month"].drums[0], language)
        return groups + [("Date and month tiles", label, solids) for label, solids in units + months]
    parts = design.prints(layout)
    groups = [("Fit test (print first)", name, solids) for name, solids in design.fit_test().items()]
    drum_modules = [mods[k] for k in ("weekday", "date", "month")]
    for kind in ("housing", "lid", "spacer"):
        groups += [(f"{kind.capitalize()}s", f"{m.name} {kind}", parts[f"{m.name} {kind}"]) for m in drum_modules]
    drums = [p for m in drum_modules for p in m.drums]
    groups += [("Drums", f"{p.name} drum", parts[f"{p.name} drum"]) for p in drums]
    groups += [("Drums", f"{p.name} cap", parts[f"{p.name} cap"]) for p in drums]
    groups += [("Drums", f"{m.name} axle", parts[f"{m.name} axle"]) for m in drum_modules]
    pieces = design.panel_pieces(layout, split=printer == "a1-mini")
    groups += [("Back panel", name, solids) for name, solids in pieces.items()]
    groups += [("Back panel", "Stand fin", parts["Stand fin"]) for _ in range(2)]
    # The tens tiles are blank, 1, 2 and 3 in every language.
    tens = mods["date"].drums[0]
    return groups + [("Tens tiles", label, solids) for label, solids in tiles(tens, "da")]


def make_project(layout, product, printer, build):
    meshes = build / "stl" / f"{product}-{printer}"
    meshes.mkdir(parents=True, exist_ok=True)
    groups = plate_groups(layout, product, printer)

    def part(item):
        index, solid = item
        path = meshes / f"{index:03}-{bambu.slug(solid.label).replace('.', '')}.stl"
        export_mesh(solid, path)
        return bambu.Part(solid.label, {}, PALETTE.index(colour_of(solid)) + 1, stl=path, bbox=bambu.stl_bbox(path))

    # One at a time: meshing in parallel threads gave an open mesh now and then.
    solids = [solid for _, _, group in groups for solid in group]
    parts = iter([part(item) for item in enumerate(solids)])
    plates = {}
    for plate, label, group in groups:
        plates.setdefault(plate, []).append(bambu.Group(label, [next(parts) for _ in group]))
    palette = PALETTE if product != "mechanism" else PALETTE[:2]
    return Project(product, printer, palette, [bambu.PlateSpec(name, members) for name, members in plates.items()])


def stand_up(path):
    """Turn a binary STL a quarter turn about X, +Z to -Y, in place."""
    data = bytearray(path.read_bytes())
    for i in range(struct.unpack_from("<I", data, 80)[0]):
        offset = 84 + 50 * i
        values = struct.unpack_from("<12f", data, offset)
        turned = [v for k in range(0, 12, 3) for v in (values[k], -values[k + 2], values[k + 1])]
        struct.pack_into("<12f", data, offset, *turned)
    path.write_bytes(data)


def in_child(fn, *args):
    """Run fn in a fresh process and rebuild the project it describes. The geometry stays in
    memory until its process ends, and Bambu Studio needs the container's memory to slice the
    largest plates. The project comes back as plain data: its classes, loaded from a file
    path, don't pickle."""
    with ProcessPoolExecutor(max_workers=1, mp_context=multiprocessing.get_context("spawn")) as pool:
        product, printer, palette, plates = pool.submit(fn, *args).result()
    specs = [bambu.PlateSpec(name, [bambu.Group(label, [bambu.Part(*part) for part in parts])
                                    for label, parts in groups]) for name, groups in plates]
    return Project(product, printer, palette, specs)


def as_data(project):
    plates = [(spec.name, [(g.label, [(p.name, p.params, p.filament, p.seam_dir, p.stl, p.bbox) for p in g.parts])
                           for g in spec.groups]) for spec in project.plates]
    return project.product, project.printer, project.filaments, plates


def project_in_child(product, printer, build):
    return as_data(make_project(design.Layout(design.modules()), product, printer, build))


def export_assembly(release, build):
    """The STEP export and the picture's meshes, from one build of the assembled calendar."""
    assembly = design.calendar("da", standing=True)
    if not bd.export_step(assembly, str(release / "class-calendar.step")):
        raise RuntimeError("STEP export failed")
    return as_data(showcase_project(assembly, build))


def showcase_project(assembly, build):
    """The README picture's project: the assembled calendar standing on one A2L plate. It is
    assembled for its thumbnail only, never sliced or released, so its meshes are coarse."""
    meshes = build / "stl" / "showcase"
    meshes.mkdir(parents=True, exist_ok=True)
    parts = []
    for i, solid in enumerate(assembly.children):
        path = meshes / f"{i:03}.stl"
        if not bd.export_stl(solid, str(path), tolerance=0.2, angular_tolerance=0.5):
            raise ValueError(f"showcase: export failed for {solid.label}")
        # The children keep their places in the calendar's own frame, facing +Z: stand the mesh
        # up to face -Y. Turning the meshes is cheap; moving the shapes copies all their geometry.
        stand_up(path)
        parts.append(bambu.Part(f"{i:03}", {}, PALETTE.index(colour_of(solid)) + 1, stl=path, bbox=bambu.stl_bbox(path)))
    return Project("showcase", "a2l", PALETTE, [bambu.PlateSpec("Calendar", [bambu.Group("Class calendar", parts)])])


def showcase(project, build, docs):
    """Assemble the picture's project and keep Bambu Studio's thumbnail of its plate."""
    work = build / "work" / project.key
    work.mkdir(parents=True, exist_ok=True)
    (work / "assemble.json").write_text(json.dumps(bambu.assemble_json(project, bambu.pack(project))))
    machine, process, filaments = bambu.flat_presets(project, build)
    rc, info = bambu.run_bambu(["--load-settings", f"{machine};{process}", "--load-filaments", ";".join(map(str, filaments)),
                                "--load-assemble-list", work / "assemble.json", "--outputdir", work,
                                "--export-3mf", "assembled.3mf"], work, "assemble.log")
    if rc != 0:
        raise RuntimeError(f"showcase: Bambu assemble failed ({rc}) {info.get('error_string')}")
    image = docs / "images" / "calendar.png"
    image.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(work / "assembled.3mf") as archive:
        image.write_bytes(archive.read("Metadata/plate_1.png"))


def write_summary(results, docs):
    docs.mkdir(parents=True, exist_ok=True)
    lines = ["# Build summary", "",
             "Generated by `tools/build.py`. The released projects are unsliced; the build slices each one with "
             "Bambu Studio's stock 0.20 mm Standard and PLA Basic profiles on the textured PEI plate to check it: "
             "real printer start G-code, closed solids with no stray slivers, no supports and no overhang Bambu "
             "Studio would leave unsupported.", "",
             "| Project | Plate | Time | Filament |", "|---|---|---:|---:|"]
    for result in results:
        for plate in result["plates"]:
            hours, minutes = divmod(plate["minutes"], 60)
            grams = sum(plate["grams"].values())
            lines.append(f"| {result['file']} | {plate['name']} | {hours} h {minutes:02} min | {grams:.0f} g |")
    (docs / "build-summary.md").write_text("\n".join(lines) + "\n")
    (docs / "build-summary.json").write_text(json.dumps(results, indent=1) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--only", choices=PRINTERS)
    # Taken for the repo's common build command; the meshes export one at a time (make_project).
    parser.add_argument("--jobs", type=int, default=2, help="accepted and unused")
    args = parser.parse_args()
    build = ROOT / "build"
    release = build / "release"
    release.mkdir(parents=True, exist_ok=True)
    results = []
    for product, printer in [(product, printer) for printer in PRINTERS for product in PRODUCTS]:
        if args.only and printer != args.only:
            continue
        project = in_child(project_in_child, product, printer, build)
        print(f"Slice-checking {project.key}", flush=True)
        result = bambu.build_project(project, build, release)
        if len(result["plates"]) < len(project.plates):
            raise RuntimeError(f"{project.key}: a plate is missing")
        results.append(result)
        for plate in result["plates"]:
            hours, minutes = divmod(plate["minutes"], 60)
            print(f"  {plate['name']}: {hours} h {minutes:02} min, {sum(plate['grams'].values()):.0f} g", flush=True)
    if not args.only:
        picture = in_child(export_assembly, release, build)
        docs = ROOT / "docs"
        showcase(picture, build, docs)
        previous_summary = docs / "build-summary.json"
        if previous_summary.is_file():
            previous = {r["key"]: r for r in json.loads(previous_summary.read_text())}
            results = [bambu.steady(previous.get(r["key"]), r) for r in results]
        write_summary(results, docs)


if __name__ == "__main__":
    main()
