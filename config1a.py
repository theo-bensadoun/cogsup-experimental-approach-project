from pathlib import Path

EXPERIMENT_NAME = "Experiment 1a"
EXPERIMENTS_NAMES = ["Experiment 1a", "Experiment 1b", "Experiment 2"]

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)

BACKGROUND_COLOUR = WHITE
TEXT_COLOUR = BLACK

FIXATION_CROSS_MS = 700

C_KEY = "left item"
M_KEY = "right item"

CROSS_SIZE = (20, 20)
LINE_WIDTH_CROSS = 4

RIGHT_ANSWER_PAUSE_MS = 900
WRONG_ANSWER_PAUSE_MS = 5000

SMALL_DIAGONAL_PROP  = 0.35
BIG_DIAGONAL_PROP = 0.6

PROJECT_DIR = Path(__file__).resolve().parent
IMAGES_DIR = PROJECT_DIR/'Images'
BIG_OBJECTS_DIR = IMAGES_DIR/'Big'
SMALL_OBJECTS_DIR = IMAGES_DIR/'Small'

# Matching of big and small objects by aspect ratio
ASPECT_RATIO_TOLERANCE = 0.2   # max difference in width/height within a pair
N_PAIRS_PER_TYPE = 18          # 18 wide pairs + 18 tall pairs = 36 pairs

# File with the matched pairs (created by select_pairs_1a.py)
MATCHED_PAIRS_FILE = PROJECT_DIR / "matched_pairs_1a.csv"

CSV_FILE = PROJECT_DIR/'matched_pairs_1a.csv'

LEFT_POSITION = (-250, 0)
RIGHT_POSITION = (250, 0)
CANVAS_SIZE = (600, 300)