from pathlib import Path
import csv

EXPERIMENT_NAME = "Experiment 2"

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)

# Settings colors
BACKGROUND_COLOUR = WHITE
FOREGROUND_COLOUR = BLACK
RECT_COLOUR = BLACK
WRONG_ANSWER_COLOUR = RED

# Fixation cross settings
FIXATION_CROSS_MS = 700
FIXATION_CROSS_SIZE = (20, 20)
FIXATION_CROSS_LINE_WIDTH = 4

# Rectangle sizes
SMALL_DIAG = 0.35
BIG_DIAG = 0.60

# Timing settings
RIGHT_ANSWER_PAUSE_MS = 900
WRONG_ANSWER_PAUSE_MS = 5000

# Object images
PROJECT_DIR = Path(__file__).resolve().parent
IMAGES_DIR = PROJECT_DIR / "Images"
BIG_OBJECTS_DIR = IMAGES_DIR / "Big"
SMALL_OBJECTS_DIR = IMAGES_DIR / "Small"

SAMPLE_BIG_IMAGES = sorted(BIG_OBJECTS_DIR.glob("*.jpg"))[:6]
SAMPLE_SMALL_IMAGES = sorted(SMALL_OBJECTS_DIR.glob("*.jpg"))[:6]

with open(PROJECT_DIR / "matched_pairs_1a.csv", newline="", encoding="utf-8") as pairs_file:
    pairs = list(csv.DictReader(pairs_file))
MAIN_BIG_IMAGES = [BIG_OBJECTS_DIR / row["big_object"] for row in pairs] 
MAIN_SMALL_IMAGES = [SMALL_OBJECTS_DIR / row["small_object"] for row in pairs]