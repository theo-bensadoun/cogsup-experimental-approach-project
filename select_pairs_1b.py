import csv

import numpy as np
from PIL import Image
from scipy import ndimage

import config1b
"""
Experiment 1b - stimulus selection, step 1: measure every candidate image.

For each image in Images/Big and Images/Small this script computes:
- the object mask (which pixels belong to the object, not to the white background)
- the object's bounding box, aspect ratio and fill ratio
- the largest proportion of a 440 x 440 frame the object can fill
- the proportion of enclosed white regions (holes)
and writes one row per image to candidates_1b.csv.
"""

def load_used_in_1a():
    """return the set of image file names already used in 1a"""
    used = set()
    with open(config1b.MATCHED_PAIRS_1A_CSV_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            used.add(row["big_object"])
            used.add(row["small_object"])
    return used

# used = load_used_in_1a()
# print(len(used))

def get_object_mask(image_path):
    """return a True/False array: True where the pixel belings to the object"""
    image = Image.open(image_path).convert("RGB")
    pixels = np.asarray(image)
    is_background = np.all(pixels >= config1b.WHITE_THRESHOLD, axis=2)
    return ~is_background

def measure_object(mask):
    """compute size and shape measures of the object described by the mask"""
    rows_with_object = np.any(mask, axis=1) # one True/False per row
    cols_with_object = np.any(mask, axis=0) # one True/False per column

    row_indices = np.where(rows_with_object)[0]
    col_indices = np.where(cols_with_object)[0]
    top, bottom = row_indices[0], row_indices[-1]
    left, right = col_indices[0], col_indices[-1]

    width = right - left + 1
    height = bottom - top + 1
    area = int(mask.sum())

    aspect_ratio = width / height
    fill_ratio = area / (width * height)
    max_frame_proportion = fill_ratio * min(aspect_ratio, 1 / aspect_ratio)

    filled_area = int(ndimage.binary_fill_holes(mask).sum())
    hole_proportion = (filled_area - area) / filled_area

    return {
        "bbox_width": int(width),
        "bbox_height": int(height),
        "object_area": area,
        "aspect_ratio": round(aspect_ratio, 3),
        "fill_ratio": round(fill_ratio, 3),
        "max_frame_proportion": round(max_frame_proportion, 3),
        "hole_proportion": round(hole_proportion, 4)
    }

# mask = get_object_mask(config1b.BIG_OBJECTS_DIR / "AAIRBALL2.jpg")
# print(mask.shape, mask.sum())
# print(measure_object(mask))