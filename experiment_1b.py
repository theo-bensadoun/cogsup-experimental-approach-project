import expyriment as xpy
import csv
import random
import math
from pathlib import Path

import config1b

def load_object_areas():
    """return {file name: object pixel area} from the 1b candidate table"""
    areas = {}
    with open(config1b.CANDIDATES_1B_CSV_FILE, "r", newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            areas[row["file"]] = int(row["object_area"])
    return areas


def load_pairs():
    """Load the 20 matched object pairs from the CSV file."""
    pairs = []

    with open(config1b.MATCHED_PAIRS_CSV_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            big_ratio = float(row["big_ratio"])
            small_ratio = float(row["small_ratio"])
            pairs.append({
                "pair_id": row["pair_id"],
                "big_object": row["big_object"],
                "small_object": row["small_object"],
                "big_ratio": big_ratio,
                "small_ratio": small_ratio,
                # Both objects of a matched pair are on the same side of 1
                "pair_type": "tall" if big_ratio < 1 else "wide",
                })

    print("Number of matched pairs:", len(pairs))
    return pairs

def create_pseudo_pairs(matched_pairs):
    """Second pairing set: the same 40 objects re-paired pseudo-randomly.

    Copied from Exp. 1a. Mixed-shape pairs are balanced: as many tall-big +
    wide-small pairs as wide-big + tall-small pairs. No pseudo pair is
    identical to a matched pair.
    """
    original_pairs = {(p["big_object"], p["small_object"]) for p in matched_pairs}

    tall_big = [(p["big_object"], p["big_ratio"]) for p in matched_pairs if p["pair_type"] == "tall"]
    wide_big = [(p["big_object"], p["big_ratio"]) for p in matched_pairs if p["pair_type"] == "wide"]
    tall_small = [(p["small_object"], p["small_ratio"]) for p in matched_pairs if p["pair_type"] == "tall"]
    wide_small = [(p["small_object"], p["small_ratio"]) for p in matched_pairs if p["pair_type"] == "wide"]

    n_mixed = len(tall_big) // 2  # 5 pairs of each mixed type, 5 tall-tall, 5 wide-wide

    while True:
        for group in (tall_big, wide_big, tall_small, wide_small):
            random.shuffle(group)

        combinations = (
            [(b, s, "tall_big_wide_small") for b, s in zip(tall_big[:n_mixed], wide_small[:n_mixed])]
            + [(b, s, "wide_big_tall_small") for b, s in zip(wide_big[:n_mixed], tall_small[:n_mixed])]
            + [(b, s, "tall") for b, s in zip(tall_big[n_mixed:], tall_small[n_mixed:])]
            + [(b, s, "wide") for b, s in zip(wide_big[n_mixed:], wide_small[n_mixed:])]
        )

        if not any((b[0], s[0]) in original_pairs for b, s, _ in combinations):
            break

    pseudo_pairs = []
    for i, ((big_object, big_ratio), (small_object, small_ratio), pair_type) in enumerate(combinations, start=1):
        pseudo_pairs.append({
            "pair_id": f"pseudo_{i}",
            "big_object": big_object,
            "small_object": small_object,
            "pair_type": pair_type,
            "big_ratio": big_ratio,
            "small_ratio": small_ratio,
        })

    return pseudo_pairs

def get_scale(object_area, target_proportion):
    """Scale factor that makes the object's pixel area equal to
    target_proportion x the area of the reference canvas (440 x 440)."""
    canvas_width, canvas_height = config1b.CANVAS_SIZE
    target_area = canvas_width * canvas_height * target_proportion
    return math.sqrt(target_area / object_area)




def create_trials(pairs, task, half, block_number):
    """80 trials per block: 20 pairs x 2 congruency x 2 sides."""
    trials = []
    
    for pair in pairs:
        for visual_large_object in ("big_object", "small_object"):
            for visual_large_side in ("left", "right"):
    
                if visual_large_object == "big_object":
                    congruency = "congruent"
                    big_object_proportion = config1b.BIG_SCREEN_PROPORTION
                    small_object_proportion = config1b.SMALL_SCREEN_PROPORTION
                else:
                    congruency = "incongruent"
                    big_object_proportion = config1b.SMALL_SCREEN_PROPORTION
                    small_object_proportion = config1b.BIG_SCREEN_PROPORTION
    
                trials.append({
                    "block": block_number,
                    "half": half,
                    "task": task,
                    "pair_id": pair["pair_id"],
                    "pair_type": pair["pair_type"],
                    "big_object": pair["big_object"],
                    "small_object": pair["small_object"],
                    "congruency": congruency,
                    "visual_large_object": visual_large_object,
                    "visual_large_side": visual_large_side,
                    "big_object_proportion": big_object_proportion,
                    "small_object_proportion": small_object_proportion,
                })
    
    random.shuffle(trials)
    
    congruent_count = sum(1 for t in trials if t["congruency"] == "congruent")
    print(f"Block {block_number} ({half}, {task}): {len(trials)} trials, {congruent_count} congruent")
    
    return trials


def get_correct_response(trial):
    """Determine the correct key from the visual size and the task."""
    if trial["task"] == "bigger":
        correct_side = trial["visual_large_side"]
    else:
        correct_side = (
            "right" if trial["visual_large_side"] == "left" else "left"
        )

    if correct_side == "left":
        return xpy.misc.constants.K_c
    return xpy.misc.constants.K_m


def run(trials, exp, object_areas, fixation_cross_screen,
        error_feedback_screen_bigger, error_feedback_screen_smaller):
    screen_width, screen_height = exp.screen.size

    for trial_number, trial in enumerate(trials, start=1):
        big_filename = trial["big_object"]
        small_filename = trial["small_object"]

        big_image = xpy.stimuli.Picture(str(Path(config1b.BIG_OBJECTS_DIR) / big_filename))
        small_image = xpy.stimuli.Picture(str(Path(config1b.SMALL_OBJECTS_DIR) / small_filename))

        # Scale each picture so that its OBJECT pixel area reaches the target
        big_image.scale(get_scale(object_areas[big_filename], trial["big_object_proportion"]))
        small_image.scale(get_scale(object_areas[small_filename], trial["small_object_proportion"]))

        if trial["visual_large_object"] == "big_object":
            large_image, small_image_display = big_image, small_image
        else:
            large_image, small_image_display = small_image, big_image

        if trial["visual_large_side"] == "left":
            left_image, right_image = large_image, small_image_display
        else:
            left_image, right_image = small_image_display, large_image

        left_image.position = (-screen_width / 4, 0)
        right_image.position = (screen_width / 4, 0)

        correct_key = get_correct_response(trial)

        fixation_cross_screen.present()
        exp.clock.wait(config1b.FIXATION_CROSS_MS)

        frame = xpy.stimuli.Canvas(size=exp.screen.size, colour=config1b.BACKGROUND_COLOUR)
        left_image.plot(frame)
        right_image.plot(frame)
        frame.present()

        key, reaction_time = exp.keyboard.wait(
            keys=[xpy.misc.constants.K_c, xpy.misc.constants.K_m]
        )

        response = config1b.C_KEY if key == xpy.misc.constants.K_c else config1b.M_KEY
        correct = (key == correct_key)

        if correct:
            fixation_cross_screen.present()
            exp.clock.wait(config1b.RIGHT_ANSWER_PAUSE_MS)
        else:
            if trial["task"] == "bigger":
                error_feedback_screen_bigger.present()
            else:
                error_feedback_screen_smaller.present()
            exp.clock.wait(config1b.WRONG_ANSWER_PAUSE_MS)

        exp.screen.clear()

        exp.data.add([
            trial["block"], trial["half"], trial["task"], trial_number,
            trial["pair_id"], trial["pair_type"], big_filename, small_filename,
            trial["congruency"], trial["visual_large_object"], trial["visual_large_side"],
            trial["big_object_proportion"], trial["small_object_proportion"],
            response, key, correct, reaction_time,
        ])
        exp.data.save()


def initialize_experiment():
    exp = xpy.design.Experiment(
        name=config1b.EXPERIMENT_NAME,
        background_colour=config1b.BACKGROUND_COLOUR,
        foreground_colour=config1b.TEXT_COLOUR,
    )
    exp.data_variable_names = [
        "block", "half", "task", "trial", "pair_id", "pair_type",
        "big_object", "small_object", "congruency",
        "visually_large_object", "visually_large_side",
        "big_object_proportion", "small_object_proportion",
        "response", "key", "correct", "rt_ms",
    ]
    xpy.control.initialize(exp)
    return exp


def main():
    exp = initialize_experiment()
    xpy.control.start(skip_ready_screen=True)

    fixation_cross = xpy.stimuli.FixCross(
        size=config1b.CROSS_SIZE, line_width=config1b.LINE_WIDTH_CROSS, colour=config1b.TEXT_COLOUR
    )
    fixation_cross_screen = xpy.stimuli.BlankScreen(colour=config1b.BACKGROUND_COLOUR)
    fixation_cross.plot(fixation_cross_screen)

    instructions = xpy.stimuli.TextScreen(
        heading="Experiment 1b",
        text=("You will see two objects side by side.\n\n"
              "Press C for the left object and M for the right object.\n\n"
              "Respond as fast as possible while staying accurate.\n\n"
              "Press SPACE to start."),
    )
    response_screen_task_bigger = xpy.stimuli.TextScreen(
        heading="Which of the two items is BIGGER on the screen?",
        text="C = left item\nM = right item\n\nPress SPACE to proceed.",
    )
    response_screen_task_smaller = xpy.stimuli.TextScreen(
        heading="Which of the two items is SMALLER on the screen?",
        text="C = left item\nM = right item\n\nPress SPACE to proceed.",
    )
    end_screen = xpy.stimuli.TextScreen(heading="Thank you!", text="Press SPACE to finish experiment.")
    error_feedback_screen_bigger = xpy.stimuli.TextScreen(
        heading="Incorrect!", text="Which item is bigger ON THE SCREEN?\nC = left item\nM = right item."
    )
    error_feedback_screen_smaller = xpy.stimuli.TextScreen(
        heading="Incorrect!", text="Which item is smaller ON THE SCREEN?\nC = left item\nM = right item."
    )
    for stimulus in (instructions, fixation_cross_screen, response_screen_task_bigger,
                     response_screen_task_smaller, error_feedback_screen_bigger,
                     error_feedback_screen_smaller, end_screen):
        stimulus.preload()

    # Same subject number -> same pseudo pairs and trial order
    subject_id = int(exp.subject)
    random.seed(subject_id)

    # Task order counterbalanced across subjects (same in both halves), as in 1a
    if subject_id % 2 == 0:
        task_order = [("bigger", response_screen_task_bigger), ("smaller", response_screen_task_smaller)]
    else:
        task_order = [("smaller", response_screen_task_smaller), ("bigger", response_screen_task_bigger)]

    object_areas = load_object_areas()
    matched_pairs = load_pairs()
    pseudo_pairs = create_pseudo_pairs(matched_pairs)

    # 4 blocks: matched pairs (both tasks), then pseudo pairs (both tasks)
    blocks = []
    block_number = 1
    for half, pairs in (("matched", matched_pairs), ("pseudo", pseudo_pairs)):
        for task, cue_screen in task_order:
            trials = create_trials(pairs, task, half, block_number)
            blocks.append((cue_screen, trials))
            block_number += 1

    instructions.present()
    exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

    for cue_screen, trials in blocks:
        cue_screen.present()
        exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])
        run(trials, exp, object_areas, fixation_cross_screen,
            error_feedback_screen_bigger, error_feedback_screen_smaller)

    end_screen.present()
    exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])
    xpy.control.end()


if __name__ == "__main__":
    main()
