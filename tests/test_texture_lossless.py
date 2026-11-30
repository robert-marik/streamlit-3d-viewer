"""The texture of a converted GLB is the source file or one encoding of it."""
import io
import json
import struct
from pathlib import Path

import pytest
import trimesh
from PIL import Image

from streamlit_3d_viewer.converter import convert

DEMO = Path(__file__).parent.parent / "demo_assets" / "obj_texture_demo"


def _glb_image(path):
    blob = Path(path).read_bytes()
    json_len = struct.unpack_from("<I", blob, 12)[0]
    tree = json.loads(blob[20:20 + json_len])
    view = tree["bufferViews"][tree["images"][0]["bufferView"]]
    start = 20 + json_len + 8 + view.get("byteOffset", 0)
    return blob[start:start + view["byteLength"]]


@pytest.mark.parametrize("draco", [False, True])
def test_texture_kept(tmp_path, draco):
    report = convert(DEMO / "sphere.obj", tmp_path / "s.glb", texture_path=DEMO / "sphere.jpg",
                     use_draco=draco, max_texture_size=None)
    assert _glb_image(report.output_path) == (DEMO / "sphere.jpg").read_bytes()
    assert len(trimesh.load(report.output_path, force="mesh").faces) == report.faces_after


def test_texture_resized(tmp_path):
    report = convert(DEMO / "sphere.obj", tmp_path / "s.glb", texture_path=DEMO / "sphere.jpg",
                     use_draco=True, max_texture_size=64)
    assert max(Image.open(io.BytesIO(_glb_image(report.output_path))).size) == 64
    trimesh.load(report.output_path, force="mesh")
