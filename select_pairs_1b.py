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

used = load_used_in_1a()
print(len(used))