"""Export a STAGEnasty scene spec v0 (subset) to a FO4 Lightbox 1.1.0 capture spec/CLI.

Pure-Python, no game launch, no GUI. Validates only the subset that maps to Lightbox.
Asset paths/permissions are NOT validated here; provenance must be tracked separately.

Examples:
  python stageright/tools/export_lightbox_capture.py --scene SCHEMA/stagenasty-scene-v0.example.json --format json
  python stageright/tools/export_lightbox_capture.py --scene scene.json --format cli --capture-py "F:/.../tools/capture.py" --out ./shots
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any


SUPPORTED_REF = {"m", "f", "none"}
SUPPORTED_OUTFITS = {"", "vault", "leathers", "radstag"}
SUPPORTED_FRAMES = {"item", "body"}
SUPPORTED_CAMERAS = {
    "front", "back", "left", "right", "three", "threefront", "top", "below", "belowfront",
}


def _warn(warnings: list[str], msg: str) -> None:
    warnings.append(msg)


def _find_asset(scene: dict[str, Any], asset_id: str | None) -> dict[str, Any] | None:
    if not asset_id:
        return None
    for a in scene.get("assets") or []:
        if a.get("assetId") == asset_id:
            return a
    return None


def _camera_name(cam: dict[str, Any]) -> str | None:
    preset = cam.get("lightboxPreset")
    if isinstance(preset, str) and preset in SUPPORTED_CAMERAS:
        return preset
    label = (cam.get("label") or cam.get("cameraId") or "").lower()
    for name in sorted(SUPPORTED_CAMERAS, key=len, reverse=True):
        if name in label:
            return name
    return None


def _lighting(scene: dict[str, Any]) -> list[str]:
    env = scene.get("environment") or {}
    lit = env.get("lightboxLighting")
    if isinstance(lit, str) and lit.strip():
        return [lit.strip()]
    # Light hints are not 1:1; collect explicit hints, else default.
    hints = []
    for light in scene.get("lights") or []:
        h = light.get("lightboxWeather")
        if isinstance(h, str) and h.strip() and h not in hints:
            hints.append(h.strip())
    return hints or ["noon"]


def export_scene(scene: dict[str, Any], *, name: str | None = None, strict: bool = False) -> tuple[dict[str, Any] | None, list[str]]:
    warnings: list[str] = []
    if scene.get("specVersion") != "stagenasty.scene.v0":
        _warn(warnings, f"unsupported specVersion: {scene.get('specVersion')!r} (expected stagenasty.scene.v0)")

    actors = scene.get("actors") or []
    props = scene.get("props") or []
    cameras = [c for c in (scene.get("cameras") or []) if c.get("active", True) or c.get("lightboxPreset")]
    if not cameras:
        cameras = list(scene.get("cameras") or [])
    lights = scene.get("lights") or []

    if len(actors) > 1:
        _warn(warnings, "multiple actors are not directly representable in one Lightbox capture; using first actor only")
    if props:
        _warn(warnings, f"{len(props)} prop(s) cannot be placed as authored scene objects in Lightbox capture; ignored")
    if len(cameras) > 1:
        _warn(warnings, "multiple authored cameras map partially; using active/first camera as one Lightbox camera preset where possible")
    custom_lights = [l for l in lights if not l.get("lightboxWeather") and l.get("type") in {"omni", "spot", "directional"}]
    if custom_lights:
        _warn(warnings, f"{len(custom_lights)} custom light(s) have no direct Lightbox preset mapping; environment.lightboxLighting/hints used instead")

    if strict and warnings:
        return None, warnings
    if not actors:
        return None, warnings + ["no actor found"]

    actor = actors[0]
    pose = actor.get("pose") or {}
    if pose.get("mode") in {"bone-overrides"} or pose.get("boneOverrides") or pose.get("morphs"):
        _warn(warnings, "bone overrides/morphs are not supported by Lightbox capture export")

    ref = actor.get("referenceBody")
    if ref not in SUPPORTED_REF:
        # Infer: armor sex or default male for body-based capture.
        ref = (actor.get("armorRecord") or {}).get("sex") or "m"
        if ref not in SUPPORTED_REF:
            ref = "m"
        _warn(warnings, f"referenceBody missing/unsupported; inferred ref={ref}")

    outfit = actor.get("outfitPreset") or ""
    if outfit not in SUPPORTED_OUTFITS:
        _warn(warnings, f"outfitPreset {outfit!r} not a known Lightbox preset; omitting outfit")
        outfit = ""

    pose_id = "auto"
    if pose.get("mode") in {"lightbox-clip", "hkx-clip"} and pose.get("clipId"):
        pose_id = str(pose["clipId"])
    elif pose.get("mode") == "bind":
        pose_id = "bind"

    cam_name = _camera_name(cameras[0]) if cameras else "three"
    if not cam_name:
        cam_name = "three"
        _warn(warnings, "active camera has no Lightbox preset mapping; using 'three'")

    rt = scene.get("renderTarget") or {}
    frame = rt.get("frame") or "body"
    if frame not in SUPPORTED_FRAMES:
        frame = "body"
        _warn(warnings, f"renderTarget.frame {rt.get('frame')!r} unsupported for Lightbox; using 'body'")
    width = int(rt.get("width") or 1600)
    height = int(rt.get("height") or 1200)
    ss = float(rt.get("supersampling") or 1)
    fov = float((cameras[0] or {}).get("fovYDeg") or 55)

    spec: dict[str, Any] = {
        "name": name or scene.get("id") or scene.get("name") or "stagenasty",
        "ref": ref,
        "outfit": outfit,
        "pose": pose_id,
        "worn": True,
        "nifs": [],
        "files": [],
        "lighting": _lighting(scene),
        "cameras": [cam_name],
        "frame": frame,
        "size": [width, height],
        "ss": ss,
        "fov": fov,
        "sheet": len(_lighting(scene)) * 1 > 1,
    }

    armor = actor.get("armorRecord")
    if isinstance(armor, dict) and armor.get("id"):
        spec["armor"] = {
            "id": armor["id"],
            "variant": armor.get("variant") or "default",
            "sex": armor.get("sex") or (ref if ref in {"m", "f"} else "m"),
            "ground": bool(armor.get("ground")),
        }
    else:
        # Pick first weapon/body mesh asset as a capture target.
        for aid in (actor.get("weaponAssetIds") or []) + (actor.get("bodyAssetIds") or []) + (actor.get("outfitAssetIds") or []):
            asset = _find_asset(scene, aid)
            if not asset:
                continue
            if asset.get("filePath"):
                spec["files"].append(os.path.abspath(asset["filePath"]))
                break
            if asset.get("dataPath"):
                spec["nifs"].append(str(asset["dataPath"]).replace("/", "\\"))
                break
        if not spec["nifs"] and not spec["files"]:
            _warn(warnings, "no armorRecord and no exportable nif/filePath asset found for actor")

    if strict and warnings:
        return None, warnings
    return spec, warnings


def to_capture_cli(spec: dict[str, Any], *, capture_py: str, out_dir: str) -> list[str]:
    cmd = [sys.executable, capture_py, "--out", out_dir, "--name", spec["name"], "--ref", spec["ref"]]
    if spec.get("outfit"):
        cmd += ["--outfit", spec["outfit"]]
    if spec.get("pose"):
        cmd += ["--pose", spec["pose"]]
    if spec.get("worn") is False:
        cmd += ["--worn", "no"]
    for p in spec.get("nifs") or []:
        cmd += ["--nif", p]
    for p in spec.get("files") or []:
        cmd += ["--file", p]
    if spec.get("armor"):
        a = spec["armor"]
        cmd += ["--armor", str(a["id"]), "--variant", str(a.get("variant") or "default"), "--sex", str(a.get("sex") or "m")]
        if a.get("ground"):
            cmd += ["--ground"]
    if spec.get("lighting"):
        cmd += ["--lighting", ",".join(spec["lighting"])]
    if spec.get("cameras"):
        cmd += ["--cameras", ",".join(spec["cameras"])]
    if spec.get("frame"):
        cmd += ["--frame", spec["frame"]]
    size = spec.get("size") or [1600, 1200]
    cmd += ["--size", f"{size[0]}x{size[1]}", "--ss", str(spec.get("ss") or 1), "--fov", str(spec.get("fov") or 55)]
    if spec.get("sheet") is False:
        cmd += ["--no-sheet"]
    return cmd


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Export STAGEnasty scene v0 subset to FO4 Lightbox capture")
    ap.add_argument("--scene", required=True, help="Path to stagenasty.scene.v0 JSON")
    ap.add_argument("--format", choices=["json", "cli"], default="json")
    ap.add_argument("--name", help="Override capture name")
    ap.add_argument("--out", default="./stagenasty-capture", help="Output directory for capture.py CLI")
    ap.add_argument("--capture-py", help="Path to FO4 Lightbox tools/capture.py (required for --format cli)")
    ap.add_argument("--strict", action="store_true", help="Fail if any mapping warning occurs")
    args = ap.parse_args(argv)

    scene = json.loads(Path(args.scene).read_text(encoding="utf-8-sig"))
    spec, warnings = export_scene(scene, name=args.name, strict=args.strict)
    result = {"ok": spec is not None, "warnings": warnings, "captureSpec": spec}
    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        if not args.capture_py:
            print("--capture-py is required for --format cli", file=sys.stderr)
            return 2
        if not spec:
            print(json.dumps(result, indent=2), file=sys.stderr)
            return 1
        cmd = to_capture_cli(spec, capture_py=args.capture_py, out_dir=args.out)
        print(json.dumps({"warnings": warnings, "command": cmd}, indent=2))
    return 0 if spec else 1


if __name__ == "__main__":
    raise SystemExit(main())
