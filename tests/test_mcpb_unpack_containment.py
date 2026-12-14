"""unpack_bundle must keep every member inside output_dir (CVE-2007-4559)."""

import io
import json
import tarfile
from pathlib import Path

import pytest

from godot_mcp.mcpb.format import unpack_bundle


def _bundle(path: Path, extra: list[tarfile.TarInfo | tuple[str, bytes]]) -> Path:
    manifest = json.dumps({"name": "t"}).encode()
    with tarfile.open(path, "w:gz") as tf:
        info = tarfile.TarInfo("manifest.json")
        info.size = len(manifest)
        tf.addfile(info, io.BytesIO(manifest))
        for item in extra:
            if isinstance(item, tarfile.TarInfo):
                tf.addfile(item)
            else:
                name, data = item
                info = tarfile.TarInfo(name)
                info.size = len(data)
                tf.addfile(info, io.BytesIO(data))
    return path


def test_normal_bundle_unpacks(tmp_path):
    bundle = _bundle(tmp_path / "ok.mcpb", [("assets/a.txt", b"a")])
    out = tmp_path / "out"
    assert unpack_bundle(bundle, out) == {"name": "t"}
    assert (out / "assets" / "a.txt").read_bytes() == b"a"


def test_traversal_member_is_refused(tmp_path):
    bundle = _bundle(tmp_path / "evil.mcpb", [("../escaped.txt", b"x")])
    with pytest.raises(tarfile.FilterError):
        unpack_bundle(bundle, tmp_path / "out")
    assert not (tmp_path / "escaped.txt").exists()


def test_link_leaving_output_dir_is_refused(tmp_path):
    # The old hand-written filter only looked for ".." and a leading "/" in the
    # member name; a symlink to an absolute target passed it.
    link = tarfile.TarInfo("assets/link")
    link.type = tarfile.SYMTYPE
    link.linkname = str(tmp_path / "outside")
    bundle = _bundle(tmp_path / "link.mcpb", [link])
    with pytest.raises(tarfile.FilterError):
        unpack_bundle(bundle, tmp_path / "out")
