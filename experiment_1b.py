# my coding logic is:
# first group: "big_object" = 48% of the screen, "small_object" = 20%; 
# - balanced and randomized 1) left-large/right-small and 
#                           2) "pair_type" = "wide"/"tall"; 
# - ask which one is large first, then ask which one is small.
# second group: "big_object" = 20% of the screen, "small_object" = 48%; 
# - balanced and randomized 1) left-large/right-small and 
#                           2) "pair_type" = "wide"/"tall"; 
# - ask which one is large first, then ask which one is small.

import expyriment as xpy
import csv
import random
import math
from pathlib import Path
from PIL import Image

import config1b


def load_pairs():
    """Load the CSV rows without validating the file contents."""
    pairs = []

    with open(config1b.MATCHED_PAIRS_CSV_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            pairs.append({
                "pair_id": row["pair_id"],
                "big_image": row["big_object"],
                "small_image": row["small_object"],
                "pair_type": row["pair_type"]
            })

    return pairs


def get_foreground_pixel_area(image_path):
    """
    Count non-white, non-transparent pixels in the original image.
    The image is NOT cropped; its original canvas is preserved.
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
    Resize the complete image so that its non-white pixel area is the
    requested proportion of the complete screen area.
    No background cropping is performed.
    """
    image = Image.open(image_path).convert("RGBA")
    foreground_area = get_foreground_pixel_area(image_path)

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
    Create two trials per CSV pair:
    - visual-large object on the left
    - visual-large object on the right

    Wide and tall trials are shuffled separately and then interleaved
    to distribute the two pair types throughout the group.
    """
    if group_number in (1, 2):
        big_object_proportion = config1b.BIG_SCREEN_PROPORTION
        small_object_proportion = config1b.SMALL_SCREEN_PROPORTION
        visual_large_object = "big_image"
    else:
        big_object_proportion = config1b.SMALL_SCREEN_PROPORTION
        small_object_proportion = config1b.BIG_SCREEN_PROPORTION
        visual_large_object = "small_image"

    task = "bigger" if group_number in (1, 3) else "smaller"

    wide_trials = []
    tall_trials = []

    for pair in pairs:
        for visual_large_side in ("left", "right"):
            trial = {
                "group": group_number,
                "pair_id": pair["pair_id"],
                "big_image": pair["big_image"],
                "small_image": pair["small_image"],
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

    # Interleave wide and tall trials. If their counts differ, append the remaining trials from the longer list.
    trials = []
    while wide_trials or tall_trials:
        if wide_trials:
            trials.append(wide_trials.pop())
        if tall_trials:
            trials.append(tall_trials.pop())

    random.shuffle(trials) if not wide_trials and not tall_trials else None
    return trials


def get_correct_response(trial):
    """Return the correct key based on the visual size and task."""
    if trial["task"] == "bigger":
        correct_side = trial["visual_large_side"]
    else:
        correct_side = (
            "right" if trial["visual_large_side"] == "left" else "left"
        )

    if correct_side == "left":
        return xpy.misc.constants.K_c
    return xpy.misc.constants.K_m


def show_instruction(exp, text):
    instruction = xpy.stimuli.TextScreen(
        "Instructions",
        text,
        text_size=28,
        text_colour=config1b.TEXT_COLOUR,
        background_colour=config1b.BACKGROUND_COLOUR
    )
    instruction.present()
    exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])


def run_trials(exp, trials, group_number, screen_size, data_file):
    for trial in trials:
        exp.clock.wait(config1b.FIXATION_CROSS_MS)
        fixation = xpy.stimuli.FixCross(
            size=config1b.CROSS_SIZE,
            line_width=config1b.LINE_WIDTH_CROSS,
            colour=config1b.TEXT_COLOUR
        )
        fixation.present()
        exp.clock.wait(config1b.FIXATION_CROSS_MS)

        big_path = config1b.BIG_OBJECTS_DIR / trial["big_image"]
        small_path = config1b.SMALL_OBJECTS_DIR / trial["small_image"]

        big_output = config1b.PROJECT_DIR / "temp_big_1b.png"
        small_output = config1b.PROJECT_DIR / "temp_small_1b.png"

        make_scaled_image(
            big_path,
            trial["big_object_proportion"],
            screen_size,
            big_output
        )
        make_scaled_image(
            small_path,
            trial["small_object_proportion"],
            screen_size,
            small_output
        )

        big_picture = xpy.stimuli.Picture(str(big_output))
        small_picture = xpy.stimuli.Picture(str(small_output))

        # Determine which object is visually larger in this group.
        if trial["visual_large_object"] == "big_image":
            large_picture = big_picture
            small_visual_picture = small_picture
        else:
            large_picture = small_picture
            small_visual_picture = big_picture

        if trial["visual_large_side"] == "left":
            left_picture = large_picture
            right_picture = small_visual_picture
        else:
            left_picture = small_visual_picture
            right_picture = large_picture

        left_picture.present(position=config1b.LEFT_POSITION)
        right_picture.present(position=config1b.RIGHT_POSITION)

        correct_key = get_correct_response(trial)
        key, reaction_time = exp.keyboard.wait(
            keys=[xpy.misc.constants.K_c, xpy.misc.constants.K_m],
            duration=None
        )

        correct = key == correct_key

        if correct:
            exp.clock.wait(config1b.RIGHT_ANSWER_PAUSE_MS)
        else:
            feedback_text = (
                "Incorrect. Which item is "
                + ("bigger" if trial["task"] == "bigger" else "smaller")
                + " on the screen?"
            )
            feedback = xpy.stimuli.TextScreen(
                "Incorrect",
                feedback_text,
                text_size=28,
                text_colour=config1b.TEXT_COLOUR,
                background_colour=config1b.BACKGROUND_COLOUR
            )
            feedback.present()
            exp.clock.wait(config1b.WRONG_ANSWER_PAUSE_MS)

        data_file.write(
            f'{trial["group"]},'
            f'{trial["pair_id"]},'
            f'{trial["pair_type"]},'
            f'{trial["big_image"]},'
            f'{trial["small_image"]},'
            f'{trial["task"]},'
            f'{trial["visual_large_side"]},'
            f'{key},'
            f'{reaction_time},'
            f'{correct}\n'
        )
        data_file.flush()


def main():
    xpy.control.defaults.initialise_delay = 0
    exp = xpy.design.Experiment(config1b.EXPERIMENT_NAME)
    xpy.control.initialize(exp)

    screen_size = exp.screen.surface.get_size()

    pairs = load_pairs()

    data_path = config1b.PROJECT_DIR / "data_1b.csv"
    with open(data_path, "w", newline="", encoding="utf-8") as data_file:
        data_file.write(
            "group,pair_id,pair_type,big_object,small_object,task,"
            "visual_large_side,response,reaction_time,correct\n"
        )

        show_instruction(
            exp,
            "In this experiment, two objects will appear on the screen.\n\n"
            "Press C for the left object and M for the right object.\n\n"
            "Press SPACE to begin."
        )

        group_instructions = {
            1: "Which object is BIGGER on the screen?",
            2: "Which object is SMALLER on the screen?",
            3: "Which object is BIGGER on the screen?",
            4: "Which object is SMALLER on the screen?"
        }

        for group_number in range(1, 5):
            show_instruction(
                exp,
                group_instructions[group_number]
                + "\n\nPress SPACE to start this block."
            )

            trials = create_trials(pairs, group_number)
            run_trials(
                exp,
                trials,
                group_number,
                screen_size,
                data_file
            )

        show_instruction(exp, "The experiment is finished. Thank you!")

    exp.end()


if __name__ == "__main__":
    main()