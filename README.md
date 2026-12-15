# Experimental Approach Final Project

Implementation of Experiments 1a and 1b of Konkle & Oliva (2012),
*A familiar-size Stroop effect: Real-world size is an automatic property of object representation*,
using [expyriment](https://www.expyriment.org/) (Python).

**Group members:** Théo Ben Sadoun, Xiaoxiao Lu, Yueying Pan, Alice Perez, Daria Utesheva

---

## Requirements

- **Python 3.13 or lower.** Expyriment depends on pygame, which has no ready-made build for Python 3.14 yet (installing it there fails with `'SDL.h' file not found`).
- Packages:
  - `expyriment`: needed to run the experiments
  - `numpy`, `pillow`, `scipy`: only needed to re-run the stimulus selection script of Experiment 1b

### Installation

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install expyriment numpy pillow scipy
```

The image folders `Images/Big` and `Images/Small` must be present (see [Sources](#sources)).

---

## Repository structure

| File | Purpose |
|---|---|
| `experiment_1a.py`, `config1a.py` | Script for Experiment 1a and configuration file associated, containing all the settings for Experiment 1a (timing, sizes, file paths, etc.) |
| `select_pairs_1a.py`, `matched_pairs_1a.csv` | Stimulus selection for 1a: the script matches the big and small objects with similar aspect ratio to create the pairs of stimuli. Stores the pairs in `matched_pairs_1a.csv`, which is read by `experiment_1a.py` at run time.|
| `experiment_1b.py` | Experiment 1b |
| `config1b.py` | All settings of Experiment 1b (timing, sizes, file paths, selection thresholds) |
| `select_pairs_1b.py` | Measures every image and writes `candidates_1b.csv` |
| `candidates_1b.csv` | One row per image: object pixel area, aspect ratio, fill ratio, exclusion criteria. **Read by `experiment_1b.py` at run time.** |
| `matched_pairs_1b.csv` | The 20 object pairs of Experiment 1b (first pairing set) |
| `Images/Big`, `Images/Small` | Object images |
| `data/` | Data files written by expyriment, one per participant |

---
## Experiment 1a

### Running the experiment

```bash
python experiment_1a.py
```

- Enter the **participant code** (a number) when prompted. The participant code determines the order of the two tasks:
  - Even codes: *bigger* task first, followed by *smaller*.
  - Odd codes: *smaller* task first, followed by *bigger*.
- Keys: **C** = left object, **M** = right object, **SPACE** to continue between instructions and blocks.
- The experiment consists of four blocks, with 144 trials per block (576 trials in total).
- Data are saved in `data/` as one `.xpd` file per participant. An `.xpd` file is a CSV file whose header lines start with `#`.

### Design

- **Question:** Does the real-world size of familiar objects automatically influence visual size judgments, even when this information is irrelevant to the task?
- **Task:** Participants see two familiar objects side by side and must decide which object is visually bigger or smaller on the screen. They are instructed to respond as quickly and accurately as possible.
- **Main comparison:** reaction times on **congruent** trials (the real-world big object is shown big) vs. **incongruent** trials (the real-world big object is shown small).
  - Congruent: The object that is physically bigger in the real world is also displayed bigger on the screen.
  - Incongruent: The object that is physically bigger in the real world is displayed smaller on the screen.

If real-world size is automatically activated during visual size judgments, incongruent trials should produce slower responses than congruent trials.
- Visual size manipulation: object size is determined by the diagonal of its bounding box, rather than pixel area. The diagonal is scaled relative to the height of the participant's screen:
  - visually small: 35% of screen height;
  - Visually big: 60% of screen height.
- **Trial:** fixation cross (700 ms) → two objects until response → 900 ms after a correct response, or error feedback + 5 s after an error.
- **Trials and blocks:** 36 pairs x 2 congruency x 2 side x 2 task x 2 pairing sets = **576 trials** (288 congruent / 288 incongruent) (160 congruent / 160 incongruent). Each block contains 36 object pairs × 2 congruency conditions × 2 positions = 144 trials.
  1. Matched pairs – first task
  2. Matched pairs – second task
  3. Pseudo pairs – first task
  4. Pseudo pairs – second task

  The order of the bigger and smaller tasks is counterbalanced across participants using their participant code. Congruent and incongruent trials, as well as the position of the real-world bigger object, are randomized within each block.
- **Pairing conditions**:
  - Matched pairs: 36 fixed pairs consisting of one real-world big object and one real-world small object. Objects are matched according to their aspect ratios to minimize differences in shape within a pair.
  - Pseudo pairs: The same 72 objects are re-paired for each participant. These pairs are generated pseudo-randomly, ensuring that no pair is identical to one in the matched condition. Mixed-shape pairs are balanced so that tall-big/wide-small and wide-big/tall-small combinations occur equally often.

This second pairing condition helps ensure that the observed effect is not simply explained by the particular combination of shapes in the original matched pairs.

### Stimulus selection
The original stimulus set used in Konkle and Oliva (2012) was not publicly available in its entirety. We therefore selected our own stimuli from the publicly available Big and Small Objects image set.

Stimulus selection was performed using `select_pairs_1a.py`:
- **Image collection**: All `.jpg` images from `Images/Big` and `Images/Small` are collected.
- **Aspect-ratio calculation**: For each image, the script uses Pygame to retrieve its width and height and calculates its aspect ratio: `aspect ratio = image width / image height`
- **Pair matching**: Big and small objects are matched according to their aspect ratios, with a maximum permitted difference of 0.2 within a pair.
- **Shape balancing**: The final stimulus set contains 18 pairs of relatively wide objects and 18 pairs of relatively tall objects.
- **Output**: The resulting 36 matched pairs are saved in `matched_pairs_1a.csv`, which is loaded by `experiment_1a.py` when the experiment starts.

The pseudo-pairing procedure is implemented separately in `create_pseudo_pairs()` in `experiment_1a.py`. It uses the same objects as the matched condition while balancing the combinations of tall and wide objects.

### Data columns

| Column | Meaning |
|---|---|
| `subject_id` | Participant code (added by expyriment) |
| `half` | `matched` (first pairing set) or `pseudo` (second pairing set) |
| `task` | `bigger` or `smaller` |
| `trial` | Trial number within the block |
| `pair_id`, `pair_type` | Pair identifier; shape type of the pair (tall / wide / mixed) |
| `big_object`, `small_object` | filenames of the real-world big and small objects |
| `big_ratio` | Aspect ratio of the real-world big object |
| `small_ratio` | Aspect ratio of the real-world small object |
| `big_object_side` | Screen position of the real-world big object |
| `target_side` | target_side	Screen position of the correct response |
| `congruency` | `congruent` or `incongruent` |
| `response`, `key` | Participant's response (left or right) / Key pressed |
| `correct` | Whether the response was correct |
| `rt_ms` | Reaction time from stimulus onset (ms) |

### Adaptations relative to the paper

- **Stimulus selection**: we selected our own object pairs from the publicly available Big and Small Objects image set rather than using the complete original stimulus set.
- **Shape matching**: Objects were matched according to their aspect ratios, with a tolerance of 0.2. The pseudo-pairing condition further balances shape combinations to reduce potential shape-related confounds.
- **Visual size**: Unlike Experiment 1b, visual size is defined using the diagonal of the image's bounding box rather than the object's pixel area.
Screen dimensions: The experiment uses a 1200 × 600 px canvas configuration, with the objects positioned at -450 and +450 px horizontally. Their actual visual size is calculated dynamically from the detected screen height.
- **Task counterbalancing**: Task order is determined by participant code, ensuring that both task orders are represented across participants.
- **Reproducibility**: The random generator is seeded using the participant code. Consequently, the same participant code produces the same pseudo-pairing and trial randomization, allowing experimental runs to be reproduced.

---

## Experiment 1b

### Running the experiment

```bash
python experiment_1b.py
```

- Enter the **participant code** (a number) when asked. Even codes start with the "bigger" task, odd codes with the "smaller" task.
- Keys: **C** = left object, **M** = right object, **SPACE** to continue between screens.
- Duration: about 12 minutes (320 trials).
- Data are saved in `data/` as one `.xpd` file per participant. An `.xpd` file is a CSV file whose header lines start with `#`.

### Design

- **Question:** is the real-world size of a familiar object accessed automatically, even when it is irrelevant to the task?
- **Task:** two objects (one big and one small in the real world) are shown side by side. Participants judge which object is **bigger** (or **smaller**) **on the screen**.
- **Main comparison:** reaction times on **congruent** trials (the real-world big object is shown big) vs. **incongruent** trials (the real-world big object is shown small).
- **Visual size (what distinguishes 1b from 1a):** defined by the **object's pixel area**, not by its bounding box. The object fills 48% (visually big) or 20% (visually small) of a 440 × 440 px reference canvas, as in the paper. This controls for the fact that big objects tend to fill more of their bounding box than small objects.
- **Trial:** fixation cross (700 ms) → two objects until response → 900 ms after a correct response, or error feedback + 5 s after an error.
- **Trials and blocks:** 20 pairs × 2 congruency × 2 sides × 2 tasks × 2 pairing sets = **320 trials** (160 congruent / 160 incongruent), in 4 blocks of 80:
  1. first pairing set, task A
  2. first pairing set, task B
  3. second pairing set, task A
  4. second pairing set, task B

  Congruent and incongruent trials are mixed and randomized within each block. Task order is counterbalanced across participants.
- **Pairing sets:**
  - First set: fixed pairs from `matched_pairs_1b.csv`, the same for every participant.
  - Second set: the same 40 objects re-paired for each participant, with tall-big/wide-small and wide-big/tall-small pairs balanced, and no pair repeated from the first set.
- **Randomization:** seeded with the participant code, so a run can be reproduced.

### Data columns

| Column | Meaning |
|---|---|
| `subject_id` | Participant code (added by expyriment) |
| `block` | Block number (1–4) |
| `half` | `matched` (first pairing set) or `pseudo` (second pairing set) |
| `task` | `bigger` or `smaller` |
| `trial` | Trial number within the block |
| `pair_id`, `pair_type` | Pair identifier; shape type of the pair (tall / wide / mixed) |
| `big_object`, `small_object` | Image files of the real-world big and small objects |
| `congruency` | `congruent` or `incongruent` |
| `visually_large_object`, `visually_large_side` | Which object is shown big, and on which side |
| `big_object_proportion`, `small_object_proportion` | Target area of each object (proportion of the 440 × 440 canvas) |
| `response`, `key` | Key pressed |
| `correct` | Whether the response was correct |
| `rt_ms` | Reaction time from stimulus onset (ms) |

### Stimulus selection

The full stimulus set of the paper is not publicly available, so we selected our own objects from the authors' public *Big and Small Objects* set, following the criteria described in the paper for Experiment 1b.

1. **Automatic measurement** (`python select_pairs_1b.py`, requires `matched_pairs_1a.csv`):
   - a pixel is background if its R, G and B values are all ≥ 245;
   - for each image, the script computes the object's pixel area, bounding box, aspect ratio, fill ratio and enclosed holes;
   - results are saved in `candidates_1b.csv`.
2. **Automatic exclusion:**
   - objects already used in Experiment 1a;
   - objects that cannot fill 48% of a 440 × 440 frame (fill ratio × min(aspect ratio, 1 / aspect ratio) < 0.48), e.g. very elongated objects;
   - objects with enclosed holes (> 1% of the object area).
   - Result: 50 big and 56 small candidates.
3. **Manual selection** of 20 big and 20 small objects:
   - easy to recognize, with a clearly big or small real-world size;
   - no large white or transparent parts (these would be counted as background);
   - no grocery cart (explicitly excluded in the paper) or toy versions of big objects;
   - at most one or two objects per category;
   - 10 tall and 10 wide objects in each size class, so that the second pairing set can be balanced.
4. **Pairing:** big and small objects were each sorted by aspect ratio and paired in that order. The largest aspect-ratio difference within a pair is 0.18.

### Adaptations relative to the paper

- Our own stimulus selection (see above) instead of the original 1b images.
- The paper does not describe how 1b pairs were formed; we matched shapes in the first set and balanced shapes in the second set, as in Experiment 1a.
- Screen size and viewing distance are not controlled (paper: 1024 × 768 px, 57 cm). The 440 × 440 px reference canvas is kept, so the big/small area ratio (2.4) is the same as in the paper.
- Most images are about 256 px wide and are enlarged on screen, so they can look slightly blurred.
- Participants are the five group members, who know the hypothesis and have seen the stimuli before.

---

## Sources

- **Paper:** Konkle, T., & Oliva, A. (2012). A familiar-size Stroop effect: Real-world size is an automatic property of object representation. *Journal of Experimental Psychology: Human Perception and Performance, 38*(3), 561–569. https://doi.org/10.1037/a0028294
- **Images:** *Big and Small Objects* stimulus set (Konkle & Oliva, 2012, *Neuron*), downloaded from the Konkle lab website: https://visionlab.harvard.edu/shared/BigSmallObjects.zip
- **Software:** Krause, F., & Lindemann, O. (2014). Expyriment: A Python library for cognitive and neuroscientific experiments. *Behavior Research Methods, 46*(2), 416–428.
- **Reused code:** `create_pseudo_pairs()` in `experiment_1b.py` is copied from `experiment_1a.py` (written by the 1a team).
- **AI assistance:** TODO (describe how AI tools were used, following the course rules).
