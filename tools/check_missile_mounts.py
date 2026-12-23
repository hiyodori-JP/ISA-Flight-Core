"""Audit every allowed missile against the mounting surfaces in the exported FBX files.

blender -b --factory-startup --python-exit-code 1 -P tools/check_missile_mounts.py
Pass -- --preview to also write the three contact sheets. Positive values are gaps,
negative values are penetration. The probe stations span the launch shoe and measure
the missile's facing skin where the mesh has no separate suspension lug.
"""

import argparse
from dataclasses import dataclass
from functools import cache
import math
from pathlib import Path
import re
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


CORE = Path(__file__).resolve().parent.parent
AIRCRAFT = {
    "F-16C": "ISA_FC_F16C",
    "F-14B": "ISA_F14B",
    "F-15E": "ISA_F15E",
}
FBX_TO_GAME = Matrix(((1, 0, 0), (0, 0, 1), (0, 1, 0)))
DOWN = Vector((0, -1, 0))
FORWARD = Vector((0, 0, 1))
PROBES = (-.115, 0, .115)
HALF_PROBE_WIDTH = .005
MISSILE_KINDS = {"0", "1", "3", "4"}
RAIL_KINDS = {"0", "1"}
TWIN_BODY = {"F-14B": "F14A/F14A", "F-15E": "F15E/F15E"}


def read(path):
    return path.read_text(encoding="utf-8-sig")


def entries(source, kind):
    return [
        {key: quoted or plain.strip() for key, quoted, plain in
         re.findall(r'^[ \t]*(m_\w+)[ \t]+(?:"([^"]*)"|([^\n]+))$', body, re.M)}
        for body in re.findall(rf'{kind} "\{{[0-9A-F]+\}}" \{{(.*?)\n[ \t]*\}}', source, re.S)]


def vector(fields, key):
    return Vector(tuple(map(float, fields.get(key, "0 0 0").split())))


def orientation(angles):
    yaw, pitch, roll = map(math.radians, angles)
    return (Matrix.Rotation(yaw, 3, "Y") @ Matrix.Rotation(-pitch, 3, "X")
            @ Matrix.Rotation(roll, 3, "Z"))


def station_frame(station, position):
    cant = math.radians(float(station.get("m_fCant", 0))) * (-1 if position.x < 0 else 1)
    return Matrix.Rotation(cant, 3, "Z")


@cache
def resource(reference, aircraft):
    guid, relative = reference.split("}", 1)
    for addon in (aircraft, CORE):
        path = addon / relative
        meta = path.with_name(path.name + ".meta")
        if meta.is_file():
            actual = re.search(r'^\s*Name "([^"]+)"', read(meta), re.M)[1]
            if actual != reference:
                raise ValueError(f"{meta}: {actual} differs from {reference}")
            return path
    raise FileNotFoundError(f"{guid}}}{relative}")


@cache
def fbx(prefab, aircraft):
    path = resource(prefab, aircraft)
    model = re.search(r'^\s*Object "([^"]+\.xob)"', read(path), re.M)[1]
    return resource(model, aircraft).with_suffix(".fbx")


@dataclass
class Mesh:
    vertices: list
    faces: list
    tree: BVHTree


@cache
def mesh(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=str(path), use_custom_normals=False)
    vertices, faces = [], []
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH" or obj.name.upper().startswith(("UCX_", "UBX_", "UCP_", "USP_", "COLLIDER")):
            continue
        offset = len(vertices)
        vertices.extend(FBX_TO_GAME @ (obj.matrix_world @ v.co) for v in obj.data.vertices)
        obj.data.calc_loop_triangles()
        faces.extend(tuple(offset + i for i in tri.vertices) for tri in obj.data.loop_triangles)
    if not faces:
        raise ValueError(f"No visible mesh in {path}")
    return Mesh(vertices, faces, BVHTree.FromPolygons(vertices, faces, all_triangles=True))


@dataclass
class Model:
    mesh: Mesh
    origin: Vector
    rotation: Matrix
    integrated: bool = False

    def hit(self, origin, direction, distance):
        inverse = self.rotation.transposed()
        point = self.mesh.tree.ray_cast(inverse @ (origin - self.origin), inverse @ direction, distance)[0]
        return self.origin + self.rotation @ point if point is not None else None

    def intersections(self, part):
        inverse = self.rotation.transposed()
        translation = inverse @ (part.origin - self.origin)
        transform = inverse @ part.rotation
        vertices = [translation + transform @ vertex for vertex in part.mesh.vertices]
        tree = BVHTree.FromPolygons(vertices, part.mesh.faces, all_triangles=True)
        return len(self.mesh.tree.overlap(tree))


def model(path, origin=(0, 0, 0), rotation=None, integrated=False):
    return Model(mesh(path), Vector(origin), rotation if rotation is not None else Matrix.Identity(3), integrated)


@dataclass
class Contact:
    mount: Model
    store: Model
    direction: Vector
    points: list
    radius: float

    def distances(self):
        across = self.direction.cross(FORWARD) * HALF_PROBE_WIDTH
        for point in (p + across * side for p in self.points for side in (-1, 0, 1)):
            # Cast against each mesh independently. Starting the first ray on the
            # store side of the shoe also measures overlap when the store penetrates it.
            mount = self.mount.hit(point + self.direction * .075, -self.direction, .17)
            store = self.store.hit(point - self.direction * (self.radius + .06), self.direction,
                                   2 * self.radius + .17)
            yield (store - mount).dot(self.direction) * 1000 if mount is not None and store is not None else None


@dataclass
class Case:
    number: str
    label: str
    store: str
    contacts: list


def twin_contacts(addon, station, store, weapon, position, frame):
    airframe = model(addon / "Assets/Vehicles/Planes" / f"{TWIN_BODY[addon.name]}.fbx",
                     frame.transposed() @ -position, frame.transposed(), integrated=True)
    on_rail = weapon is not None and weapon["m_eKind"] in RAIL_KINDS and not store.get("m_sRack")
    mount = model(fbx(station["m_sRail" if on_rail else "m_sPylon"], addon))
    path = fbx((weapon or store)["m_sModel"], addon)
    radius = float(weapon["m_fDiameter"]) / 2 if weapon else .35
    shoe = vector(station, "m_vMissile")
    probes = [shoe + FORWARD * z for z in PROBES]

    def aircraft_contact(part, offsets):
        points = []
        for z in offsets:
            at = Vector((0, 0, z))
            skin = airframe.hit(at + DOWN, -DOWN, 3)
            points.append(at if skin is None else skin)
        return Contact(airframe, part, DOWN, points, 0)

    contacts = [aircraft_contact(mount, (-.175, -.115, 0, .115, .175))]
    if on_rail:
        hang = vector(station, "m_vHang").normalized()
        turns = orientation(vector(station, "m_vMissileAngles"))
        contacts.append(Contact(mount, model(path, shoe + hang * radius, turns), hang, probes, radius))
        return contacts

    foot = DOWN * float(station["m_fDrop"])
    if not weapon:
        part = model(path, foot)
        # The Sniper adapter already has a shaped roof. Probe its actual top
        # surface where the Eagle saddle joins it.
        points = [part.hit(point - DOWN, DOWN, 2) for point in probes] if store["m_sId"] == "AAQ33" else probes
        contacts.append(Contact(mount, part, DOWN, points, .13))
        return contacts

    apart = .762 if radius >= .22 else .356
    if rack := store.get("m_sRack"):
        carrier = model(fbx(rack, addon), foot)
        centre = vector(store, "m_vPlace2").z
        contacts.append(aircraft_contact(carrier, [z + centre for z in PROBES]))
        mounts = [(mount, vector(store, "m_vPlace1")), (carrier, vector(store, "m_vPlace2"))]
    else:
        mounts = [(mount, Vector((0, .105 - radius, 0)))]
    for support, place in mounts:
        datum = Vector((0, 0, place.z))
        points = [datum + FORWARD * z for z in (-apart / 2, apart / 2)]
        contacts.append(Contact(support, model(path, foot + place), DOWN, points, radius))
    return contacts


def cases(name, conf, weapons, stores):
    addon = CORE.parent / name
    for station in entries(read(addon / "Configs/Aircraft" / f"{conf}.conf"), "ISA_FC_StationData"):
        position = vector(station, "m_vPosition")
        frame = station_frame(station, position)
        for store_id in filter(None, station["m_sAllowed"].split(",")):
            store = stores[store_id]
            weapon = weapons.get(store.get("m_sWeapon"))
            if name in TWIN_BODY:
                yield Case(station["m_iNumber"], station["m_sLabel"], store_id,
                           twin_contacts(addon, station, store, weapon, position, frame))
                continue
            if weapon is None or weapon["m_eKind"] not in MISSILE_KINDS:
                continue
            contacts = []
            round_path = fbx(weapon["m_sModel"], addon)
            radius = float(weapon["m_fDiameter"]) / 2
            if weapon["m_eKind"] in RAIL_KINDS:
                hang = vector(station, "m_vHang").normalized()
                datum = vector(station, "m_vMissile")
                turns = orientation(vector(station, "m_vMissileAngles"))
                round_model = model(round_path, datum + hang * radius, turns)
                if rail := station.get("m_sRail"):
                    mount = model(fbx(rail, addon))
                else:
                    airframe = addon / "Assets/Vehicles/Planes/F16C/F16C.fbx"
                    mount = model(airframe, frame.transposed() @ -position, frame.transposed(), integrated=True)
                contacts.append(Contact(mount, round_model, hang, [datum + FORWARD * z for z in PROBES], radius))
            else:
                shoe = float(station["m_fPylonContact"])
                foot = Vector((0, -float(station["m_fDrop"]), 0))
                pylon = model(fbx(station["m_sPylon"], addon))
                datum = foot - DOWN * shoe
                if rack := store.get("m_sRack"):
                    carrier = model(fbx(rack, addon), foot)
                    contacts.append(Contact(pylon, carrier, DOWN,
                                            [datum + FORWARD * z for z in (-.178, .178)], shoe))
                    for i in range(1, int(store["m_iCount"]) + 1):
                        place = vector(store, f"m_vPlace{i}")
                        if position.x < 0:
                            place.x = -place.x
                        hang = Vector((math.copysign(1, place.x), 0, 0)) if place.x else DOWN
                        centre = foot + place
                        points = [centre - hang * radius + FORWARD * z for z in PROBES]
                        contacts.append(Contact(carrier, model(round_path, centre), hang, points, radius))
                else:
                    round_model = model(round_path, datum + DOWN * radius)
                    points = [datum + FORWARD * z for z in PROBES]
                    contacts.append(Contact(pylon, round_model, DOWN, points, radius))
            yield Case(station["m_iNumber"], station.get("m_sLabel", station["m_iNumber"]), store_id, contacts)


def clipped(face, axis, limit, sign):
    """Keep the part of a preview polygon on the inside of a clipping plane."""
    result = []
    for a, b in zip(face, face[1:] + face[:1]):
        inside_a = (a[axis] - limit) * sign <= 0
        inside_b = (b[axis] - limit) * sign <= 0
        if inside_a:
            result.append(a)
        if inside_a != inside_b:
            result.append(a.lerp(b, (limit - a[axis]) / (b[axis] - a[axis])))
    return result


def preview_faces(part):
    vertices = [part.rotation @ v + part.origin for v in part.mesh.vertices]
    if part.integrated:
        # Keep the wingtip launcher and a short strip of the wing around it.
        bounds = (.34, .80, 1.12)
        for indices in part.mesh.faces:
            face = [vertices[i] for i in indices]
            for axis, limit in enumerate(bounds):
                face = clipped(clipped(face, axis, limit, 1), axis, -limit, -1)
            if len(face) >= 3:
                yield face
    else:
        for indices in part.mesh.faces:
            yield [vertices[i] for i in indices]


def preview(name, measured):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    shading = scene.display.shading
    shading.color_type = "OBJECT"
    shading.light = "STUDIO"
    shading.show_shadows = False
    shading.show_cavity = True
    shading.background_type = "WORLD"
    scene.world = bpy.data.worlds.new("Backdrop")
    scene.world.color = (.025, .035, .05)
    scene.view_settings.view_transform = "Standard"

    def label(body, x, y, size, color):
        font = bpy.data.curves.new(body, "FONT")
        font.body, font.size = body, size
        obj = bpy.data.objects.new(body, font)
        scene.collection.objects.link(obj)
        obj.location = (x, y, 2)
        obj.color = color

    width, height, cols = 4.8, 1.8, 3
    rows = math.ceil(len(measured) / cols)
    right = Vector((.16, 0, 1)).normalized()
    view = Vector((-1, .21, .16)).normalized()
    axes = Matrix((right, view.cross(right).normalized(), view))
    title_color = (.81, .87, .94, 1)
    label(f"{name}  /  STORE MOUNTS", .25, .64, .32, title_color)
    label(f"{len(measured)} permitted station / store combinations   |   dark: mount   light: store",
          .25, .27, .17, title_color)

    for index, (case, values) in enumerate(measured):
        col, row = index % cols, index // cols
        x, y = width * col, -height * row
        hang = case.contacts[0].direction
        projection = axes @ hang.rotation_difference(DOWN).to_matrix()
        parts = {id(contact.mount): (contact.mount, (.27, .35, .44, 1)) for contact in case.contacts
                 if not contact.mount.integrated or name == "F-16C"}
        for contact in case.contacts:
            if id(contact.store) not in parts:
                parts[id(contact.store)] = (contact.store, (.71, .75, .79, 1))
        projected = []
        for part, color in parts.values():
            vertices, faces = [], []
            for face in preview_faces(part):
                faces.append(tuple(range(len(vertices), len(vertices) + len(face))))
                vertices.extend(projection @ v for v in face)
            projected.append((vertices, faces, color))
        left = min(v.x for vertices, _, _ in projected for v in vertices)
        right = max(v.x for vertices, _, _ in projected for v in vertices)
        bottom = min(v.y for vertices, _, _ in projected for v in vertices)
        top = max(v.y for vertices, _, _ in projected for v in vertices)
        scale = min(1, (width - .4) / max(right - left, .01), (height - .56) / max(top - bottom, .01))
        centre = Vector(((right + left) / 2, (top + bottom) / 2, 0))
        for vertices, faces, color in projected:
            geometry = bpy.data.meshes.new(case.store)
            vertices = [(v - centre) * scale for v in vertices]
            geometry.from_pydata(vertices, [], faces)
            obj = bpy.data.objects.new(case.store, geometry)
            scene.collection.objects.link(obj)
            obj.location = (x + width / 2, y - 1.03, 0)
            obj.color = color
        distances = [value for group in values for value in group]
        worst = "NO HIT" if None in distances else f"{max(distances, key=abs):+.2f} mm"
        station = case.label if case.label.startswith(case.number) else f"{case.number} {case.label}"
        label(f"{station}   /   {case.store}", x + .25, y - .22, .16, title_color)
        label(worst, x + 3.87, y - .22, .15, (.50, .68, .78, 1))

    camera = bpy.data.cameras.new("Contact sheet")
    camera.type = "ORTHO"
    camera.ortho_scale = max(width * cols, height * rows + .95)
    obj = bpy.data.objects.new("Contact sheet", camera)
    scene.collection.objects.link(obj)
    obj.location = (width * cols / 2, (.95 - height * rows) / 2, 10)
    scene.camera = obj
    scene.render.resolution_x = round(width * cols * 156)
    scene.render.resolution_y = round((height * rows + .95) * 156)
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(CORE / "tools/preview" / f"missile_mount_{name.lower().replace('-', '')}.png")
    bpy.ops.render.render(write_still=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tolerance-mm", type=float, default=2)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--aircraft", nargs="+", choices=AIRCRAFT, default=list(AIRCRAFT))
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    arsenal = read(CORE / "Configs/Weapons/ISA_FC_Weapons.conf")
    weapons = {entry["m_sId"]: entry for entry in entries(arsenal, "ISA_FC_WeaponData")}
    stores = {entry["m_sId"]: entry for entry in entries(arsenal, "ISA_FC_StoreData")}
    failures = 0
    for name, conf in AIRCRAFT.items():
        if name not in args.aircraft:
            continue
        measured = []
        body_hits = 0
        for case in cases(name, conf, weapons, stores):
            values = [list(contact.distances()) for contact in case.contacts]
            measured.append((case, values))
            bad = any(value is None or abs(value) >= args.tolerance_mm for group in values for value in group)
            hits = 0
            if name in TWIN_BODY:
                airframe = case.contacts[0].mount
                hits = sum(airframe.intersections(contact.store) for contact in case.contacts
                           if not contact.mount.integrated)
            body_hits += hits
            failures += bad or hits > 0
            rendered = " / ".join(", ".join("MISS" if value is None else f"{value:+.2f}" for value in group)
                                  for group in values)
            detail = f"  BODY INTERSECTIONS {hits}" if hits else ""
            print(f"{name} {case.number:>2} {case.label:<12} {case.store:<9} "
                  f"{rendered}{detail}{'  FAIL' if bad or hits else ''}", flush=True)
        distances = [value for _, groups in measured for group in groups for value in group if value is not None]
        missing = sum(value is None for _, groups in measured for group in groups for value in group)
        print(f"{name}: {len(measured)} combinations, gap {max(0, max(distances)):.3f} mm, "
              f"penetration {max(0, -min(distances)):.3f} mm, {missing} missing samples, "
              f"{body_hits} store/airframe triangle intersections")
        if args.preview:
            preview(name, measured)
    print(f"Failures: {failures}")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
