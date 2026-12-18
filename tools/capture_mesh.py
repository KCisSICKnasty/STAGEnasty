import argparse
import json
import os
import shutil
from pathlib import Path, PureWindowsPath
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asset_sources import AssetSources, profile_sources

import bpy
from mathutils import Vector


def asset_name(folder, value):
    relative = PureWindowsPath(value)
    if relative.anchor or ".." in relative.parts:
        raise ValueError(f"Invalid asset path: {value}")
    parts = relative.parts
    if parts and parts[0].lower() == folder:
        parts = parts[1:]
    return PureWindowsPath(folder, *parts).as_posix()


def texture_converter():
    override = os.environ.get("STAGENASTY_TEXCONV")
    if override:
        return override
    for path in (
        r"D:\Claude\_Tools\pkg\texconv\may2026\texconv.exe",
        r"D:\Modders Resources\VRAMr\VRAMr\tools\texconv.exe",
        r"D:\FO4Edit\Edit Scripts\Texconv.exe",
    ):
        if Path(path).is_file():
            return path
    raise FileNotFoundError("Set STAGENASTY_TEXCONV to the path of texconv.exe")


def stage_reference(sources, folder, name):
    relative = asset_name(folder, name)
    source, _ = sources.resolve(relative)
    if source is not None:
        target = sources.cache / relative.lower()
        if source != target:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
    return source


def bind_diffuse(meshes, shader_paths, sources, texture_cache, material_file):
    warnings = []
    loaded = []
    for obj in meshes:
        material = obj.active_material
        shader_path = shader_paths.get(obj.name)
        if not shader_path and obj.name.rpartition(".")[2].isdigit():
            shader_path = shader_paths.get(obj.name.rpartition(".")[0])
        if not shader_path and material is not None:
            shader_path = material.get("BSLSP_Shader_Name")
        if not shader_path:
            continue
        bgsm, material_source = sources.resolve(asset_name("materials", shader_path))
        if bgsm is None:
            warnings.append(f"Missing material: {material_source}")
            continue
        diffuse = material_file.Open(str(bgsm)).textures.get("Diffuse")
        if not diffuse:
            continue
        dds, diffuse_source = sources.resolve(asset_name("textures", diffuse))
        if dds is None:
            warnings.append(f"Missing diffuse: {diffuse_source}")
            continue
        texconv = texture_converter()
        folder = texture_cache / str(len(loaded))
        folder.mkdir()
        subprocess.run(
            [texconv, "-y", "-ft", "png", "-f", "R8G8B8A8_UNORM", "-o", str(folder), str(dds)],
            check=True, capture_output=True,
        )
        if material is None:
            material = bpy.data.materials.new(obj.name + ".Mat")
            obj.data.materials.append(material)
        material.use_nodes = True
        nodes = material.node_tree.nodes
        shader = next((n for n in nodes if n.type == "BSDF_PRINCIPLED"), None)
        if shader is None:
            shader = nodes.new("ShaderNodeBsdfPrincipled")
        image = nodes.new("ShaderNodeTexImage")
        image.image = bpy.data.images.load(str(folder / f"{dds.stem}.png"))
        image.image.pack()
        material.node_tree.links.new(image.outputs["Color"], shader.inputs["Base Color"])
        nodes.active = image
        loaded.append({"material": material_source, "diffuse": diffuse_source})
    return loaded, warnings


def open_mesh(nif, sources, mesh_source, texture_cache):
    if not nif.is_file():
        raise FileNotFoundError(f"Mesh missing: {nif}")
    package = Path(os.environ.get(
        "STAGENASTY_PYNIFLY", r"F:\Claude\Sources\Tools\PyNifly-V30.1.0\package"
    ))
    sys.path[:0] = [str(package), str(package / "io_scene_nifly")]
    from pyn.bgsmaterial import MaterialFile

    bpy.ops.preferences.addon_enable(module="io_scene_nifly")
    from io_scene_nifly.pyn.pynifly import NifFile

    shader_paths = {}
    for shape in NifFile(str(nif)).shapes:
        shader = shape.shader
        if shader and shader.name.lower().endswith((".bgsm", ".bgem")):
            shader_paths[shape.name] = shader.name
    if sources.archives or nif.is_relative_to(sources.cache):
        for name in set(shader_paths.values()):
            material = stage_reference(sources, "materials", name)
            if material:
                for texture in MaterialFile.Open(str(material)).textures.values():
                    if texture:
                        stage_reference(sources, "textures", texture)
    previous = set(bpy.context.scene.objects)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.preferences.filepaths.texture_directory = ""
    result = bpy.ops.import_scene.pynifly(filepath=str(nif))
    if "FINISHED" not in result:
        raise RuntimeError(f"NIF import failed: {nif}")
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH" and obj not in previous]
    if not meshes:
        raise ValueError(f"No meshes imported from {nif}")
    for obj in meshes:
        for modifier in list(obj.modifiers):
            if modifier.type == "ARMATURE":
                obj.modifiers.remove(modifier)

    loaded, warnings = bind_diffuse(meshes, shader_paths, sources, texture_cache, MaterialFile)
    return meshes, {
        "mesh": mesh_source, "asset_root": str(sources.root) if sources.root else None,
        "mesh_objects": len(meshes),
        "materials": loaded, "warnings": warnings, "pose": "static bind geometry",
    }


def save_scene(meshes, records, scene_path):
    scene = bpy.context.scene
    scene["stagenasty_capture"] = json.dumps(records[0] if len(records) == 1 else {"objects": records})
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 4
    scene.render.resolution_x = 1600
    scene.render.resolution_y = 1200
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.display.render_aa = "8"
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "TEXTURE"
    shading.show_shadows = True
    shading.show_cavity = True
    shading.cavity_type = "WORLD"
    shading.background_type = "WORLD"
    bpy.context.view_layer.update()

    points = [obj.matrix_world @ Vector(corner) for obj in meshes for corner in obj.bound_box]
    lo = Vector(tuple(min(v[i] for v in points) for i in range(3)))
    hi = Vector(tuple(max(v[i] for v in points) for i in range(3)))
    center = (lo + hi) / 2
    radius = max((hi - lo).length / 2, 0.001)
    camera = bpy.data.objects.new("STAGEnasty Camera", bpy.data.cameras.new("STAGEnasty Camera"))
    scene.collection.objects.link(camera)
    camera.location = center + Vector((0.95, -0.75, 0.4)).normalized() * radius * 3
    camera.rotation_euler = (center - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = radius * 2.5
    camera.data.clip_end = max(radius * 10, 100)
    scene.camera = camera
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(scene_path))


def main():
    parser = argparse.ArgumentParser()
    modes = parser.add_subparsers(dest="mode", required=True)
    new = modes.add_parser("new")
    new.add_argument("nif", type=Path)
    new.add_argument("asset_root", type=Path)
    archived = modes.add_parser("archive")
    archived.add_argument("mesh")
    archived.add_argument("--ba2", type=Path, action="append", required=True)
    archived.add_argument("--loose", type=Path)
    profile = modes.add_parser("profile")
    profile.add_argument("mesh")
    profile.add_argument("--instance", type=Path, default=Path(r"D:\SICKnasty Suite"))
    profile.add_argument("--profile", default="Default")
    profile.add_argument("--mod", action="append", required=True)
    profile.add_argument("--add", action="append", default=[])
    recapture = modes.add_parser("render")
    for mode in (new, archived, profile, recapture):
        mode.add_argument("scene", type=Path)
        mode.add_argument("png", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    scene_path = args.scene.resolve()
    png = args.png.resolve()
    protected = [Path(r"D:\SICKnasty Suite").resolve()]
    if args.mode == "profile":
        protected.append(args.instance.resolve())
    outputs = [png] if args.mode == "render" else [scene_path, png]
    if any(path.is_relative_to(root) for path in outputs for root in protected):
        parser.error("Save captures outside the MO2 instance")
    if scene_path.suffix.lower() != ".blend" or png.suffix.lower() != ".png":
        parser.error("Scene must be .blend and capture must be .png")
    if png.exists() or (args.mode != "render" and scene_path.exists()):
        parser.error("Choose unused paths for new output files")
    with tempfile.TemporaryDirectory(prefix="stagenasty-") as cache:
        cache = Path(cache)
        if args.mode == "render":
            bpy.ops.wm.open_mainfile(filepath=str(scene_path), load_ui=False, use_scripts=False)
        else:
            root = args.asset_root.resolve() if args.mode == "new" else getattr(args, "loose", None)
            if root is not None and not root.is_dir():
                raise FileNotFoundError(f"Asset root missing: {root}")
            archives = args.ba2 if args.mode == "archive" else []
            if args.mode == "profile":
                roots, archives = profile_sources(args.instance.resolve(), args.profile, args.mod)
            with AssetSources(root, archives, cache / "assets") as sources:
                if args.mode == "profile":
                    sources.roots = roots
                for obj in list(bpy.data.objects):
                    bpy.data.objects.remove(obj, do_unlink=True)
                paths = [args.nif] if args.mode == "new" else [args.mesh, *getattr(args, "add", [])]
                meshes, records = [], []
                cursor = 0
                for index, path in enumerate(paths):
                    if args.mode == "new":
                        nif = path.resolve()
                        mesh_source = str(nif)
                    else:
                        nif, mesh_source = sources.resolve(path)
                        if nif is None:
                            raise FileNotFoundError(f"Mesh missing: {mesh_source}")
                        if not nif.is_relative_to(sources.cache):
                            staged = sources.cache / PureWindowsPath(path)
                            staged.parent.mkdir(parents=True, exist_ok=True)
                            shutil.copyfile(nif, staged)
                            nif = staged
                    folder = cache / f"item-{index}"
                    folder.mkdir()
                    parts, record = open_mesh(nif, sources, mesh_source, folder)
                    if len(paths) > 1:
                        bpy.context.view_layer.update()
                        axis = Vector((0.75, 0.95, 0)).normalized()
                        points = [obj.matrix_world @ Vector(c) for obj in parts for c in obj.bound_box]
                        left = min(axis.dot(p) for p in points)
                        width = max(axis.dot(p) for p in points) - left
                        pivot = bpy.data.objects.new(nif.stem, None)
                        bpy.context.scene.collection.objects.link(pivot)
                        pivot.location = axis * (left + width / 2)
                        pivot.location.z = min(p.z for p in points)
                        bpy.context.view_layer.update()
                        for obj in parts:
                            world = obj.matrix_world.copy()
                            obj.parent = pivot
                            obj.matrix_world = world
                        pivot.location = axis * (cursor + width / 2)
                        cursor += width * 1.15
                        record["pivot"] = pivot.name
                    meshes.extend(parts)
                    records.append(record)
                save_scene(meshes, records, scene_path)
        scene = bpy.context.scene
        if "stagenasty_capture" not in scene:
            raise ValueError("The scene has no STAGEnasty capture data")
        scene.render.filepath = str(png)
        bpy.ops.render.render(write_still=True)
        print(scene["stagenasty_capture"], flush=True)


main()
