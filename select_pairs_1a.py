import csv

import pygame

import config1a

# 1. Find all images
big_objects = sorted(config1a.BIG_OBJECTS_DIR.glob("*.jpg"))
small_objects = sorted(config1a.SMALL_OBJECTS_DIR.glob("*.jpg"))

# 2. Compute aspect ratio (width / height) for each image
b_image_and_ratio = []
s_image_and_ratio = []

for big_object in big_objects:
    big_image = pygame.image.load(str(big_object))
    b_width, b_height = big_image.get_size()
    b_ratio = b_width / b_height
    b_image_and_ratio.append([big_object, b_ratio])

for small_object in small_objects:
    small_image = pygame.image.load(str(small_object))
    s_width, s_height = small_image.get_size()
    s_ratio = s_width / s_height
    s_image_and_ratio.append([small_object, s_ratio])

# 3. Match big and small objects with similar aspect ratio
#    (ratio > 1: wide, ratio < 1: tall; both objects in a pair on the same side of 1)
wide_pairs = []
tall_pairs = []

for big_obj, big_ratio in b_image_and_ratio:
    for small_obj, small_ratio in s_image_and_ratio:
        similar = abs(big_ratio - small_ratio) <= config1a.ASPECT_RATIO_TOLERANCE
        if similar and big_ratio > 1 and small_ratio > 1:
            wide_pairs.append([big_obj, small_obj, big_ratio, small_ratio, "wide"])
            s_image_and_ratio.remove([small_obj, small_ratio])
            break
        elif similar and big_ratio < 1 and small_ratio < 1:
            tall_pairs.append([big_obj, small_obj, big_ratio, small_ratio, "tall"])
            s_image_and_ratio.remove([small_obj, small_ratio])
            break

print(len(wide_pairs), "wide pairs found")
print(len(tall_pairs), "tall pairs found")

n = config1a.N_PAIRS_PER_TYPE
if len(wide_pairs) < n or len(tall_pairs) < n:
    raise ValueError(f"Not enough pairs: need at least {n} wide and {n} tall pairs.")

selected_objects = wide_pairs[:n] + tall_pairs[:n]

# 4. Save the selected pairs to a CSV file (file names only, not full paths)
with open(config1a.MATCHED_PAIRS_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["pair_id", "big_object", "small_object", "pair_type", "big_ratio", "small_ratio"])
    for pair_id, (big_obj, small_obj, big_ratio, small_ratio, pair_type) in enumerate(selected_objects, start=1):
        writer.writerow([pair_id, big_obj.name, small_obj.name, pair_type, round(big_ratio, 3), round(small_ratio, 3)])

print("Saved", len(selected_objects), "pairs to", config1a.MATCHED_PAIRS_FILE)


