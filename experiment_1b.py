import expyriment as xpy
import os
import csv
import random
import math
from pathlib import Path
from PIL import Image

import config1b


def load_pairs():
    """Load the 36 matched object pairs from the CSV file."""
    pairs = []

    with open(config1b.MATCHED_PAIRS_CSV_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            pairs.append({
                "pair_id": row["pair_id"],
                "big_object": row["big_object"],
                "small_object": row["small_object"],
                "pair_type": row["pair_type"]
            })

    print("Number of matched pairs:", len(pairs))
    return pairs


def resize_object(image_path, target_ratio, canvas_size,
                  max_width, max_height):
    """
    Calculate the scale factor of the original image
    according to its foreground pixel area.
    """

    image = Image.open(image_path).convert("RGBA")
    pixels = image.load()

    foreground_area = 0

    for y in range(image.height):
        for x in range(image.width):

            red, green, blue, alpha = pixels[x, y]

            if alpha > 0 and not (
                red >= 245 and
                green >= 245 and
                blue >= 245
            ):
                foreground_area += 1

    if foreground_area == 0:
        raise ValueError(f"No foreground pixels: {image_path}")

    # Calculate target foreground pixel area
    screen_area = canvas_size[0] * canvas_size[1]
    target_area = screen_area * target_ratio

    # Calculate scale based on target pixel area
    area_scale = math.sqrt(target_area / foreground_area)

    # Calculate maximum scale allowed by the display region
    width_scale = max_width / image.width
    height_scale = max_height / image.height

    # Prevent the image from exceeding its display region
    final_scale = min(
        area_scale,
        width_scale,
        height_scale
    )

    if final_scale < area_scale:
        print(
            f"Warning: {image_path.name} cannot reach "
            f"the target proportion without exceeding its display region."
        )

    return final_scale


def create_trials(pairs, task, group_number):
    """
    Create four trials per pair.

    Each pair appears under all four conditions:

    1. big_object = 48%, visually larger object on the left.
    2. big_object = 48%, visually larger object on the right.
    3. small_object = 48%, visually larger object on the left.
    4. small_object = 48%, visually larger object on the right.

    All trials are fully randomized.
    """

    trials = []

    for pair in pairs:

        # Define the four experimental conditions
        conditions = [
            {
                "visual_large_object": "big_object",
                "visual_large_side": "left"
            },
            {
                "visual_large_object": "big_object",
                "visual_large_side": "right"
            },
            {
                "visual_large_object": "small_object",
                "visual_large_side": "left"
            },
            {
                "visual_large_object": "small_object",
                "visual_large_side": "right"
            }
        ]

        # Randomize the order of the four conditions
        random.shuffle(conditions)

        for condition in conditions:

            visual_large_object = condition["visual_large_object"]

            # Assign screen proportions
            if visual_large_object == "big_object":
                big_object_proportion = config1b.BIG_SCREEN_PROPORTION
                small_object_proportion = config1b.SMALL_SCREEN_PROPORTION

            else:
                big_object_proportion = config1b.SMALL_SCREEN_PROPORTION
                small_object_proportion = config1b.BIG_SCREEN_PROPORTION

            trial = {
                "group": group_number,
                "pair_id": pair["pair_id"],
                "big_object": pair["big_object"],
                "small_object": pair["small_object"],
                "pair_type": pair["pair_type"],
                "task": task,

                "visual_large_object": visual_large_object,
                "visual_large_side": condition["visual_large_side"],

                "big_object_proportion": big_object_proportion,
                "small_object_proportion": small_object_proportion
            }

            trials.append(trial)

    # Shuffle all trials together
    # Wide and tall trials can appear in any order
    random.shuffle(trials)

    # Check whether every pair has all four conditions
    for pair in pairs:

        pair_trials = [
            trial for trial in trials
            if trial["pair_id"] == pair["pair_id"]
        ]

        conditions = [
            (
                trial["visual_large_object"],
                trial["visual_large_side"]
            )
            for trial in pair_trials
        ]

        if len(pair_trials) != 4 or len(set(conditions)) != 4:
            raise ValueError(
                f"Pair {pair['pair_id']} does not have all four conditions!"
            )

    print(f"All {len(pairs)} pairs have completed all four conditions.")
    print(f"Total trials: {len(trials)}")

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


def run(trials, exp, fixation_cross_screen,
        error_feedback_screen_bigger, error_feedback_screen_smaller,
        window_width, window_height):
    for trial_number, trial in enumerate(trials, start=1):
        # Retrieve image filenames and paths.
        big_filename = trial["big_object"]
        small_filename = trial["small_object"]

        big_path = Path(config1b.BIG_OBJECTS_DIR) / big_filename
        small_path = Path(config1b.SMALL_OBJECTS_DIR) / small_filename

        # Use the original images directly
        big_image = xpy.stimuli.Picture(str(big_path))
        small_image = xpy.stimuli.Picture(str(small_path))

        # Define the available display region
        canvas_width, canvas_height = config1b.CANVAS_SIZE

        gap = 40
        margin = 40

        max_image_width = canvas_width / 2 - gap
        max_image_height = canvas_height - 2 * margin

        # Calculate scale factors
        big_scale = resize_object(
            big_path,
            trial["big_object_proportion"],
            config1b.CANVAS_SIZE,
            max_image_width,
            max_image_height
        )

        small_scale = resize_object(
            small_path,
            trial["small_object_proportion"],
            config1b.CANVAS_SIZE,
            max_image_width,
            max_image_height
        )

        # Resize the original images directly
        big_image.scale(big_scale)
        small_image.scale(small_scale)

        # Determine which object should appear visually larger
        if trial["visual_large_object"] == "big_object":
            large_image = big_image
            small_image_display = small_image
        else:
            large_image = small_image
            small_image_display = big_image

        # Determine left and right positions
        if trial["visual_large_side"] == "left":
            left_image = large_image
            right_image = small_image_display
        else:
            left_image = small_image_display
            right_image = large_image

        # Place images
        left_image.position = (-canvas_width / 4, 0)
        right_image.position = (canvas_width / 4, 0)

        # Determine the correct response.
        correct_key = get_correct_response(trial)

        # Each trial starts with a fixation cross.
        fixation_cross_screen.present()
        exp.clock.wait(config1b.FIXATION_CROSS_MS)

        frame = xpy.stimuli.Canvas(
            size=config1b.CANVAS_SIZE,
            colour=config1b.BACKGROUND_COLOUR
        )

        left_image.plot(frame)
        right_image.plot(frame)

        frame.present()

        # Record the participant's response.
        key, reaction_time = exp.keyboard.wait(
            keys=[xpy.misc.constants.K_c, xpy.misc.constants.K_m]
        )

        if key == xpy.misc.constants.K_c:
            response = config1b.C_KEY
        else:
            response = config1b.M_KEY

        correct = (key == correct_key)

        # Feedback and pause after the response.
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

        # Save trial information in the Expyriment data file.
        exp.data.add([
            trial["group"],
            trial["task"],
            trial_number,
            trial["pair_id"],
            trial["pair_type"],
            big_filename,
            small_filename,
            trial["visual_large_object"],
            trial["visual_large_side"],
            trial["big_object_proportion"],
            trial["small_object_proportion"],
            response,
            key,
            correct,
            reaction_time
        ])
        exp.data.save()


def initialize_experiment():
    exp = xpy.design.Experiment(
        name=config1b.EXPERIMENT_NAME,
        background_colour=config1b.BACKGROUND_COLOUR,
        foreground_colour=config1b.TEXT_COLOUR
    )

    exp.data_variable_names = [
        "group",
        "task",
        "trial",
        "pair_id",
        "pair_type",
        "big_object",
        "small_object",
        "visually_large_object",
        "visually_large_side",
        "big_object_proportion",
        "small_object_proportion",
        "response",
        "key",
        "correct",
        "rt_ms"
    ]

    xpy.control.initialize(exp)
    return exp


def main():
    exp = initialize_experiment()

    window_width, window_height = exp.screen.size

    # Start the experiment.
    xpy.control.start(skip_ready_screen=True)

    # Prepare the fixation cross screen.
    fixation_cross = xpy.stimuli.FixCross(
        size=config1b.CROSS_SIZE,
        line_width=config1b.LINE_WIDTH_CROSS,
        colour=config1b.TEXT_COLOUR
    )
    fixation_cross_screen = xpy.stimuli.BlankScreen(
        colour=config1b.BACKGROUND_COLOUR
    )
    fixation_cross.plot(fixation_cross_screen)

    # Instruction and task screens.
    instructions = xpy.stimuli.TextScreen(
        heading="Experiment 1b",
        text=(
            "You will see two objects side by side.\n\n"
            "Press C for the left object and M for the right object.\n\n"
            "Respond as fast as possible while staying accurate.\n\n"
            "Press SPACE to start."
        )
    )

    response_screen_task_bigger = xpy.stimuli.TextScreen(
        heading="Which of the two items is BIGGER on the screen?",
        text="C = left item\nM = right item\n\nPress SPACE to proceed."
    )

    response_screen_task_smaller = xpy.stimuli.TextScreen(
        heading="Which of the two items is SMALLER on the screen?",
        text="C = left item\nM = right item\n\nPress SPACE to proceed."
    )

    end_screen = xpy.stimuli.TextScreen(
        heading="Thank you!",
        text="Press SPACE to finish experiment."
    )

    error_feedback_screen_bigger = xpy.stimuli.TextScreen(
        heading="Incorrect!",
        text="Which item is bigger ON THE SCREEN?\nC = left item\nM = right item."
    )

    error_feedback_screen_smaller = xpy.stimuli.TextScreen(
        heading="Incorrect!",
        text="Which item is smaller ON THE SCREEN?\nC = left item\nM = right item."
    )

    for stimulus in (
        instructions,
        fixation_cross_screen,
        response_screen_task_bigger,
        response_screen_task_smaller,
        error_feedback_screen_bigger,
        error_feedback_screen_smaller,
        end_screen
    ):
        stimulus.preload()

    # Use the participant number to make the randomization reproducible.
    subject_id = int(exp.subject)
    random.seed(subject_id)

    pairs = load_pairs()

    # Two blocks in a fixed order:
    # 1. Judge which object is BIGGER.
    # 2. Judge which object is SMALLER.

    blocks = [
        (1, "bigger", response_screen_task_bigger),
        (2, "smaller", response_screen_task_smaller)
    ]

    print("Block order:", [task for _, task, _ in blocks])

    instructions.present()
    exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

    for group_number, task, cue_screen in blocks:

        # Show the instruction screen for the current task
        cue_screen.present()
        exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

        # Generate trials for the current task
        trials = create_trials(
            pairs,
            task,
            group_number
        )

        # Run all trials in the current block
        run(
            trials,
            exp,
            fixation_cross_screen,
            error_feedback_screen_bigger,
            error_feedback_screen_smaller,
            window_width,
            window_height
        )

    end_screen.present()
    exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

    xpy.control.end()


if __name__ == "__main__":
    main()
