from pathlib import Path

EXPERIMENT_NAME = "Experiment 1b"

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

BACKGROUND_COLOUR = WHITE
TEXT_COLOUR = BLACK

FIXATION_CROSS_MS = 700
RIGHT_ANSWER_PAUSE_MS = 900
WRONG_ANSWER_PAUSE_MS = 5000

C_KEY = "left item"
M_KEY = "right item"

CROSS_SIZE = (20, 20)
LINE_WIDTH_CROSS = 4

# Target foreground pixel area as a proportion of the whole screen area.
BIG_SCREEN_PROPORTION = 0.48
SMALL_SCREEN_PROPORTION = 0.20

PROJECT_DIR = Path(__file__).resolve().parent
IMAGES_DIR = PROJECT_DIR / "Images"

BIG_OBJECTS_DIR = IMAGES_DIR / "Big"
SMALL_OBJECTS_DIR = IMAGES_DIR / "Small"

MATCHED_PAIRS_CSV_FILE = PROJECT_DIR / "matched_pairs_1b.csv"

# Expyriment screen coordinates: origin is at the centre of the screen.
# These positions put one image to the left and one to the right.
LEFT_POSITION = (-450, 0)
RIGHT_POSITION = (450, 0)


# ---------- stimulus selection for Experiment 1b ----------
MATCHED_PAIRS_1A_CSV_FILE = PROJECT_DIR / "matched_pairs_1a.csv"
CANDIDATES_1B_CSV_FILE = PROJECT_DIR / "candidates_1b.csv"
WHITE_THRESHOLD = 245          # a pixel is background if R, G and B are all >= this value
FRAME_MAX_PROPORTION = 0.48    # the big version must fill 48% of a 440 x 440 frame (paper)
HOLE_TOLERANCE = 0.01          # enclosed white regions above 1% of the object = "has holes"