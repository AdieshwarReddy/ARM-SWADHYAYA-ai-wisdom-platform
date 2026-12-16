"""In-memory image preprocessing for handwritten & printed document OCR."""

from __future__ import annotations

import io
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageFilter, ImageOps


@dataclass(frozen=True)
class PreprocessedImageResult:
    """Processed grayscale/binarized image ready for OCR inspection."""

    processed_image: Image.Image
    width: int
    height: int
    backend_used: str  # "opencv" | "pillow_numpy"
    otsu_threshold: int


def _otsu_threshold_numpy(gray: np.ndarray) -> int:
    """Compute optimal global Otsu binarization threshold without external deps."""
    hist, _ = np.histogram(gray.ravel(), bins=256, range=(0, 256))
    total = gray.size
    if total == 0:
        return 127
    current_max, threshold = 0.0, 127
    sum_total = float(np.dot(np.arange(256), hist))
    sum_bg = 0.0
    weight_bg = 0
    for t in range(256):
        weight_bg += int(hist[t])
        if weight_bg == 0:
            continue
        weight_fg = total - weight_bg
        if weight_fg == 0:
            break
        sum_bg += t * int(hist[t])
        mean_bg = sum_bg / weight_bg
        mean_fg = (sum_total - sum_bg) / weight_fg
        var_between = weight_bg * weight_fg * (mean_bg - mean_fg) ** 2
        if var_between > current_max:
            current_max = var_between
            threshold = t
    return threshold


def preprocess_handwriting_bytes(
    image_bytes: bytes, max_side: int = 1600, rotate_degrees: int = 0
) -> PreprocessedImageResult:
    """Preprocess an uploaded photo (orientation/rotation, denoise, contrast, binarization) in memory."""
    with Image.open(io.BytesIO(image_bytes)) as img:
        oriented = ImageOps.exif_transpose(img).convert("RGB")

    rot = rotate_degrees % 360
    if rot in (90, 180, 270):
        # Clockwise user rotation maps cleanly to negative Pillow counter-clockwise angle.
        oriented = oriented.rotate(-rot, expand=True)

    # Aspect-preserving resize to prevent memory spikes on high-res mobile photos.
    w, h = oriented.size
    if max(w, h) > max_side:
        scale = max_side / float(max(w, h))
        oriented = oriented.resize(
            (max(1, int(w * scale)), max(1, int(h * scale))),
            Image.Resampling.LANCZOS,
        )

    try:
        import cv2  # type: ignore

        rgb = np.array(oriented)
        gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
        denoised = cv2.bilateralFilter(gray, d=7, sigmaColor=50, sigmaSpace=50)
        thresh_val, _ = cv2.threshold(
            denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
        )
        binary = cv2.adaptiveThreshold(
            denoised,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            25,
            10,
        )
        out_img = Image.fromarray(binary)
        return PreprocessedImageResult(
            processed_image=out_img,
            width=out_img.width,
            height=out_img.height,
            backend_used="opencv",
            otsu_threshold=int(thresh_val),
        )
    except ImportError:
        pass

    gray_img = ImageOps.autocontrast(oriented.convert("L")).filter(
        ImageFilter.MedianFilter(size=3)
    )
    arr = np.array(gray_img, dtype=np.uint8)
    thresh = _otsu_threshold_numpy(arr)
    binary_arr = np.where(arr > thresh, 255, 0).astype(np.uint8)
    out_img = Image.fromarray(binary_arr, mode="L")
    return PreprocessedImageResult(
        processed_image=out_img,
        width=out_img.width,
        height=out_img.height,
        backend_used="pillow_numpy",
        otsu_threshold=thresh,
    )

