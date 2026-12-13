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


def get_foreground_pixel_area(image_path):
    """
    Count non-white, non-transparent pixels.
    The original image canvas is preserved; the image is not cropped.
    """
    image = Image.open(image_path).convert("RGBA")
    pixels = image.load()
    foreground_area = 0

    for y in range(image.height):
        for x in range(image.width):
            red, green, blue, alpha = pixels[x, y]

            if alpha > 0 and not (red >= 245 and green >= 245 and blue >= 245):
                foreground_area += 1

    return foreground_area


def make_scaled_image(image_path, target_screen_proportion, screen_size, output_path):
    """
    Resize the complete image so its foreground pixel area corresponds
    to the requested proportion of the complete screen area.
    """
    image = Image.open(image_path).convert("RGBA")
    foreground_area = get_foreground_pixel_area(image_path)

    if foreground_area == 0:
        raise ValueError(f"No foreground pixels found in image: {image_path}")

    screen_area = screen_size[0] * screen_size[1]
    target_pixel_area = screen_area * target_screen_proportion
    scale_factor = math.sqrt(target_pixel_area / foreground_area)

    new_width = max(1, round(image.width * scale_factor))
    new_height = max(1, round(image.height * scale_factor))

    resized_image = image.resize(
        (new_width, new_height),
        Image.Resampling.LANCZOS
    )
    resized_image.save(output_path)

    return output_path


def create_trials(pairs, group_number):
    """
    Create two trials per pair:
    - the visually larger object appears on the left
    - the visually larger object appears on the right

    Groups 1 and 2:
        big_object = 48% of screen area
        small_object = 20% of screen area

    Groups 3 and 4:
        big_object = 20% of screen area
        small_object = 48% of screen area

    Wide and tall trials are interleaved to distribute pair types.
    """
    if group_number in (1, 2):
        big_object_proportion = config1b.BIG_SCREEN_PROPORTION
        small_object_proportion = config1b.SMALL_SCREEN_PROPORTION
        visual_large_object = "big_object"
    else:
        big_object_proportion = config1b.SMALL_SCREEN_PROPORTION
        small_object_proportion = config1b.BIG_SCREEN_PROPORTION
        visual_large_object = "small_object"

    task = "bigger" if group_number in (1, 3) else "smaller"

    wide_trials = []
    tall_trials = []

    for pair in pairs:
        for visual_large_side in ("left", "right"):
            trial = {
                "group": group_number,
                "pair_id": pair["pair_id"],
                "big_object": pair["big_object"],
                "small_object": pair["small_object"],
                "pair_type": pair["pair_type"],
                "task": task,
                "visual_large_object": visual_large_object,
                "visual_large_side": visual_large_side,
                "big_object_proportion": big_object_proportion,
                "small_object_proportion": small_object_proportion
            }

            if pair["pair_type"] == "wide":
                wide_trials.append(trial)
            else:
                tall_trials.append(trial)

    random.shuffle(wide_trials)
    random.shuffle(tall_trials)

    trials = []
    while wide_trials or tall_trials:
        if wide_trials:
            trials.append(wide_trials.pop())
        if tall_trials:
            trials.append(tall_trials.pop())

    print(
        f"Group {group_number}: task={task}, "
        f"trials={len(trials)}, "
        f"wide={sum(t['pair_type'] == 'wide' for t in trials)}, "
        f"tall={sum(t['pair_type'] == 'tall' for t in trials)}"
    )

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

        # Temporary files for the resized images.
        project_dir = Path(config1b.PROJECT_DIR)
        big_output = project_dir / "temp_big_1b.png"
        small_output = project_dir / "temp_small_1b.png"

        # Resize the complete images according to the current group.
        make_scaled_image(
            big_path,
            trial["big_object_proportion"],
            (window_width, window_height),
            big_output
        )
        make_scaled_image(
            small_path,
            trial["small_object_proportion"],
            (window_width, window_height),
            small_output
        )

        big_image = xpy.stimuli.Picture(str(big_output))
        small_image = xpy.stimuli.Picture(str(small_output))

        # Identify which source image is visually larger in this group.
        if trial["visual_large_object"] == "big_object":
            large_image = big_image
            small_visual_image = small_image
        else:
            large_image = small_image
            small_visual_image = big_image

        # Place the visually larger image on the required side.
        if trial["visual_large_side"] == "left":
            left_image = large_image
            right_image = small_visual_image
        else:
            left_image = small_visual_image
            right_image = large_image

        # Determine the correct response.
        correct_key = get_correct_response(trial)

        # Each trial starts with a fixation cross.
        fixation_cross_screen.present()
        exp.clock.wait(config1b.FIXATION_CROSS_MS)

        # Present both images using the same display structure as Experiment 1a.
        frame = xpy.stimuli.Canvas(
            size=(window_width, window_height),
            colour=config1b.BACKGROUND_COLOUR
        )
        left_image.position = config1b.LEFT_POSITION
        right_image.position = config1b.RIGHT_POSITION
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

    # Four blocks following the 1b coding logic:
    # 1. big_object visually larger; judge BIGGER
    # 2. big_object visually larger; judge SMALLER
    # 3. small_object visually larger; judge BIGGER
    # 4. small_object visually larger; judge SMALLER
    blocks = [
        (1, response_screen_task_bigger),
        (2, response_screen_task_smaller),
        (3, response_screen_task_bigger),
        (4, response_screen_task_smaller)
    ]

    print("Block order:", [group_number for group_number, _ in blocks])

    instructions.present()
    exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

    for group_number, cue_screen in blocks:
        cue_screen.present()
        exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

        trials = create_trials(pairs, group_number)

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
