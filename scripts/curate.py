#!/usr/bin/env python3
"""Curate tpl-NKI10AndUnder from the official ANTs/ANTsR Figshare deposit.

Upstream archive:
    Avants B, Tustison N (2018). ANTs/ANTsR Brain Templates (v2). Figshare.
    https://doi.org/10.6084/m9.figshare.915436.v2
    File: NKI10andUnder.zip (https://ndownloader.figshare.com/files/3133838)
    MD5: 9e6444231b23861ab86755e0f82986df
"""

from __future__ import annotations

import argparse
import hashlib
import pathlib
import urllib.request
import zipfile

import nibabel as nb
import numpy as np

FIGSHARE_URL = "https://ndownloader.figshare.com/files/3133838"
EXPECTED_MD5 = "9e6444231b23861ab86755e0f82986df"
EXPECTED_SHAPE = (192, 256, 256)
EXPECTED_ZOOMS = (1.0, 1.0, 1.0)
EXPECTED_ORIGIN = (-95.5, -102.0, -127.0)


def md5sum(path: pathlib.Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_unpacked(cache_dir: pathlib.Path) -> pathlib.Path:
    unpacked = cache_dir / "unpacked" / "nki10" / "NKI10AndUnder"
    if (unpacked / "T_template0.nii.gz").exists():
        return unpacked
    zip_path = cache_dir / "NKI10andUnder.zip"
    if not zip_path.exists():
        zip_path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(FIGSHARE_URL, zip_path)
    actual_md5 = md5sum(zip_path)
    assert actual_md5 == EXPECTED_MD5, f"MD5 mismatch: {actual_md5} != {EXPECTED_MD5}"
    extract_root = cache_dir / "unpacked" / "nki10"
    extract_root.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(extract_root)
    return unpacked


def load_canonical(path: pathlib.Path) -> tuple[nb.Nifti1Image, np.ndarray]:
    img = nb.load(str(path))
    can = nb.as_closest_canonical(img)
    aff = can.affine.astype(np.float64)
    assert can.shape == EXPECTED_SHAPE, f"Shape mismatch on {path.name}: {can.shape}"
    assert np.allclose(can.header.get_zooms()[:3], EXPECTED_ZOOMS, atol=1e-4), can.header.get_zooms()
    assert np.allclose(aff[:3, 3], EXPECTED_ORIGIN, atol=1e-3), aff[:3, 3]
    assert nb.aff2axcodes(aff) == ("R", "A", "S"), nb.aff2axcodes(aff)
    return can, aff


def save_float32(data: np.ndarray, aff: np.ndarray, out_path: pathlib.Path) -> None:
    arr = np.nan_to_num(data.astype(np.float32), nan=0.0, posinf=0.0, neginf=0.0)
    hdr = nb.Nifti1Header()
    hdr.set_data_dtype(np.float32)
    hdr.set_xyzt_units("mm")
    img = nb.Nifti1Image(arr, aff, hdr)
    img.header.set_slope_inter(1.0, 0.0)
    img.set_sform(aff, code=5)
    img.set_qform(aff, code=5)
    nb.save(img, str(out_path))


def save_unscaled_uint8(data: np.ndarray, aff: np.ndarray, out_path: pathlib.Path) -> None:
    rounded = np.rint(data)
    assert np.allclose(data, rounded, atol=1e-5), f"Non-integer values in {out_path.name}"
    assert set(np.unique(rounded).astype(int).tolist()).issubset({0, 1}), out_path.name
    arr = rounded.astype(np.uint8)
    hdr = nb.Nifti1Header()
    hdr.set_data_dtype(np.uint8)
    hdr.set_xyzt_units("mm")
    img = nb.Nifti1Image(arr, aff, hdr)
    img.header.set_slope_inter(1.0, 0.0)
    img.set_sform(aff, code=5)
    img.set_qform(aff, code=5)
    nb.save(img, str(out_path))


def save_scaled_int16(
    data: np.ndarray, aff: np.ndarray, out_path: pathlib.Path, clip_unit: bool = False
) -> None:
    arr = np.nan_to_num(data.astype(np.float64), nan=0.0, posinf=0.0, neginf=0.0)
    if clip_unit:
        arr = np.clip(arr, 0.0, 1.0)
    else:
        arr = np.maximum(arr, 0.0)
    vmax = float(arr.max())
    assert vmax > 0.0, f"Invalid max {vmax} in {out_path.name}"
    if clip_unit:
        assert vmax <= 1.0, f"Invalid probability max {vmax} in {out_path.name}"
    slope = vmax / 32767.0
    stored = np.clip(np.rint(arr / slope), 0, 32767).astype(np.int16)
    img = nb.Nifti1Image(stored, aff)
    img.set_data_dtype(np.int16)
    img.header.set_slope_inter(slope, 0.0)
    img.header.set_xyzt_units("mm")
    img.set_sform(aff, code=5)
    img.set_qform(aff, code=5)
    nb.save(img, str(out_path))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--cache-dir",
        type=pathlib.Path,
        default=pathlib.Path("."),
        help="Directory holding NKI10andUnder.zip or unpacked/nki10/NKI10AndUnder",
    )
    parser.add_argument(
        "--out-dir",
        type=pathlib.Path,
        default=pathlib.Path(__file__).resolve().parent.parent,
        help="Target tpl-NKI10AndUnder directory",
    )
    args = parser.parse_args()
    src = ensure_unpacked(args.cache_dir)
    out = args.out_dir
    out.mkdir(parents=True, exist_ok=True)

    # Structural averages (scaled int16)
    for src_name, dst_name in [
        ("T_template0.nii.gz", "tpl-NKI10AndUnder_res-1_T1w.nii.gz"),
        ("T_template0_BrainCerebellum.nii.gz", "tpl-NKI10AndUnder_res-1_desc-brain_T1w.nii.gz"),
    ]:
        can, aff = load_canonical(src / src_name)
        save_scaled_int16(np.asanyarray(can.dataobj), aff, out / dst_name, clip_unit=False)

    # Binary masks (uint8, unscaled)
    for src_name, dst_name in [
        ("T_template0_BrainCerebellumMask.nii.gz", "tpl-NKI10AndUnder_res-1_desc-brain_mask.nii.gz"),
        (
            "T_template0_BrainExtractionMask.nii.gz",
            "tpl-NKI10AndUnder_res-1_desc-brainNoCerebellum_mask.nii.gz",
        ),
        (
            "T_template0_BrainCerebellumExtractionMask.nii.gz",
            "tpl-NKI10AndUnder_res-1_desc-BrainCerebellumExtraction_mask.nii.gz",
        ),
        (
            "T_template0ExtractionMask.nii.gz",
            "tpl-NKI10AndUnder_res-1_desc-BrainCerebellumRegistration_mask.nii.gz",
        ),
    ]:
        can, aff = load_canonical(src / src_name)
        save_unscaled_uint8(np.asanyarray(can.dataobj), aff, out / dst_name)

    # Brain probability maps (float32, clamped [0, 1])
    for src_name, dst_name in [
        (
            "T_template0_BrainCerebellumProbabilityMask.nii.gz",
            "tpl-NKI10AndUnder_res-1_label-brain_probseg.nii.gz",
        ),
        (
            "T_template0ProbabilityMask.nii.gz",
            "tpl-NKI10AndUnder_res-1_label-brainNoCerebellum_probseg.nii.gz",
        ),
    ]:
        can, aff = load_canonical(src / src_name)
        arr = np.clip(np.asanyarray(can.dataobj).astype(np.float32), 0.0, 1.0)
        save_float32(arr, aff, out / dst_name)

    # Six tissue priors (int16 scaled [0, 1])
    for src_name, label in [
        ("priors1.nii.gz", "CSF"),
        ("priors2.nii.gz", "CGM"),
        ("priors3.nii.gz", "WM"),
        ("priors4.nii.gz", "SGM"),
        ("priors5.nii.gz", "BS"),
        ("priors6.nii.gz", "CBM"),
    ]:
        can, aff = load_canonical(src / "Priors" / src_name)
        save_scaled_int16(
            np.asanyarray(can.dataobj),
            aff,
            out / f"tpl-NKI10AndUnder_res-1_label-{label}_probseg.nii.gz",
            clip_unit=True,
        )

    print("Curated tpl-NKI10AndUnder successfully.")


if __name__ == "__main__":
    main()
