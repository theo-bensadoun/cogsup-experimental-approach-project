
from pathlib import Path

EXPERIMENT_NAME = "Experiment 1b"

# Colours
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

BACKGROUND_COLOUR = WHITE
TEXT_COLOUR = BLACK

# Timing
FIXATION_CROSS_MS = 700
RIGHT_ANSWER_PAUSE_MS = 900
WRONG_ANSWER_PAUSE_MS = 5000

# Response keys
C_KEY = "left item"
M_KEY = "right item"

# Fixation cross
CROSS_SIZE = (20, 20)
LINE_WIDTH_CROSS = 4

# Experiment 1b: pixel area
IMAGE_FRAME_SIZE = (440, 440)

SMALL_PIXEL_AREA_PROP = 0.20
BIG_PIXEL_AREA_PROP = 0.48

# Project paths
PROJECT_DIR = Path(__file__).resolve().parent

IMAGES_DIR = PROJECT_DIR / "Images"

BIG_OBJECTS_DIR = IMAGES_DIR / "Big"
SMALL_OBJECTS_DIR = IMAGES_DIR / "Small"

MATCHED_PAIRS_CSV_FILE = (
    PROJECT_DIR / "matched_pairs_1b.csv"
)

# Stimulus positions
LEFT_POSITION = (-450, 0)
RIGHT_POSITION = (450, 0)
