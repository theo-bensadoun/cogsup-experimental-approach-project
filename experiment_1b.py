
import expyriment as xpy

import os
import csv
import random
import math

from PIL import Image, ImageChops

import config1b


# Load matched pairs

def create_matched_pairs():

    matched_pairs = []

    with open(
        config1b.MATCHED_PAIRS_CSV_FILE,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:
            matched_pairs.append(row)

    return matched_pairs


# Calculate object pixel area

def get_object_area(image_path):

    image = Image.open(image_path).convert("RGBA")

    background = Image.new(
        "RGBA",
        image.size,
        (255, 255, 255, 255)
    )

    difference = ImageChops.difference(
        image,
        background
    )

    bbox = difference.getbbox()

    if bbox is None:
        raise ValueError(
            f"No object detected in {image_path}"
        )

    object_image = image.crop(bbox)

    pixels = object_image.load()

    object_area = 0

    for x in range(object_image.width):
        for y in range(object_image.height):

            r, g, b, a = pixels[x, y]

            if a > 0 and not (
                r > 245 and
                g > 245 and
                b > 245
            ):
                object_area += 1

    return object_area, object_image



# Scale image according to pixel area

def scale_picture(image_path, target_proportion):

    object_area, object_image = get_object_area(
        image_path
    )

    frame_width, frame_height = (
        config1b.IMAGE_FRAME_SIZE
    )

    frame_area = frame_width * frame_height

    target_area = frame_area * target_proportion

    scale_factor = math.sqrt(
        target_area / object_area
    )

    new_width = int(
        object_image.width * scale_factor
    )

    new_height = int(
        object_image.height * scale_factor
    )

    object_image = object_image.resize(
        (new_width, new_height),
        Image.Resampling.LANCZOS
    )

    canvas = Image.new(
        "RGBA",
        config1b.IMAGE_FRAME_SIZE,
        (255, 255, 255, 255)
    )

    x = (frame_width - new_width) // 2
    y = (frame_height - new_height) // 2

    canvas.alpha_composite(
        object_image,
        (x, y)
    )

    return canvas



# Create trials

def create_trials(matched_pairs, task):

    trials = []

    for pair in matched_pairs:

        for repetition in range(2):

            for congruency in [
                "congruent",
                "incongruent"
            ]:

                for big_side in [
                    "left",
                    "right"
                ]:

                    trial = {
                        "pair_id": pair["pair_id"],

                        "big_image": pair["big_image"],
                        "small_image": pair["small_image"],

                        "congruency": congruency,

                        "big_side": big_side,

                        "task": task,

                        "repetition": repetition + 1
                    }

                    trials.append(trial)

    random.shuffle(trials)

    return trials



# Determine correct response

def get_correct_response(trial):

    if trial["task"] == "bigger":

        target_side = trial["big_side"]

    else:

        target_side = (
            "right"
            if trial["big_side"] == "left"
            else "left"
        )

    if target_side == "left":

        return xpy.misc.constants.K_c

    return xpy.misc.constants.K_m



# Run trials

def run_trials(
    exp,
    trials,
    fixation_screen,
    error_feedback_screen,
    data_file
):

    for trial in trials:

        # Fixation cross
        fixation_screen.present()

        exp.clock.wait(
            config1b.FIXATION_CROSS_MS
        )

        # Determine image sizes
        if trial["congruency"] == "congruent":

            big_proportion = (
                config1b.BIG_PIXEL_AREA_PROP
            )

            small_proportion = (
                config1b.SMALL_PIXEL_AREA_PROP
            )

        else:

            # The physical pixel areas remain
            # big vs small in both conditions.
            big_proportion = (
                config1b.BIG_PIXEL_AREA_PROP
            )

            small_proportion = (
                config1b.SMALL_PIXEL_AREA_PROP
            )

        big_path = (
            config1b.BIG_OBJECTS_DIR /
            trial["big_image"]
        )

        small_path = (
            config1b.SMALL_OBJECTS_DIR /
            trial["small_image"]
        )

        big_image = scale_picture(
            big_path,
            big_proportion
        )

        small_image = scale_picture(
            small_path,
            small_proportion
        )

        # Convert PIL images to temporary files
        big_temp = (
            config1b.PROJECT_DIR /
            "temp_big.png"
        )

        small_temp = (
            config1b.PROJECT_DIR /
            "temp_small.png"
        )

        big_image.save(big_temp)
        small_image.save(small_temp)

        big_picture = xpy.stimuli.Picture(
            str(big_temp)
        )

        small_picture = xpy.stimuli.Picture(
            str(small_temp)
        )

        # Determine positions
        if trial["big_side"] == "left":

            big_picture.position = (
                config1b.LEFT_POSITION
            )

            small_picture.position = (
                config1b.RIGHT_POSITION
            )

        else:

            big_picture.position = (
                config1b.RIGHT_POSITION
            )

            small_picture.position = (
                config1b.LEFT_POSITION
            )

        # Present both pictures
        big_picture.present(clear=True)

        small_picture.present(clear=False)

        # Wait for response
        key, reaction_time = exp.keyboard.wait(
            keys=[
                xpy.misc.constants.K_c,
                xpy.misc.constants.K_m
            ],
            duration=-1,
            wait_for_keydown=True
        )

        # Determine correctness
        correct_key = get_correct_response(
            trial
        )

        correct = key == correct_key

        # Feedback
        if correct:

            fixation_screen.present()

            exp.clock.wait(
                config1b.RIGHT_ANSWER_PAUSE_MS
            )

        else:

            error_feedback_screen.present()

            exp.clock.wait(
                config1b.WRONG_ANSWER_PAUSE_MS
            )

        # Save data
        data_file.write([
            trial["pair_id"],
            trial["task"],
            trial["congruency"],
            trial["big_side"],
            trial["repetition"],
            key,
            reaction_time,
            correct
        ])

        data_file.write(
            ["", "", "", "", "", "", "", ""]
        )

        # Clear screen
        exp.screen.clear()



# Main experiment

def main():

    xpy.control.set_develop_mode(True)

    exp = xpy.design.Experiment(
        name=config1b.EXPERIMENT_NAME
    )

    xpy.control.initialize(exp)

    exp.screen.clear()

    # Fixation cross
    fixation_screen = xpy.stimuli.BlankScreen()

    fixation_cross = xpy.stimuli.FixCross(
        size=config1b.CROSS_SIZE,
        line_width=config1b.LINE_WIDTH_CROSS,
        colour=config1b.TEXT_COLOUR
    )

    fixation_cross.plot(fixation_screen)

    # Error feedback
    error_feedback_screen = (
        xpy.stimuli.BlankScreen()
    )

    error_text = xpy.stimuli.TextLine(
        "Incorrect! Please try to answer correctly.",
        text_colour=config1b.TEXT_COLOUR
    )

    error_text.plot(error_feedback_screen)

    # Instructions
    bigger_instruction = xpy.stimuli.TextScreen(
        "Task 1",
        "Which item is bigger on the screen?\n\n"
        "Press C for the left item.\n"
        "Press M for the right item."
    )

    smaller_instruction = xpy.stimuli.TextScreen(
        "Task 2",
        "Which item is smaller on the screen?\n\n"
        "Press C for the left item.\n"
        "Press M for the right item."
    )

    end_screen = xpy.stimuli.TextScreen(
        "Finished",
        "Thank you for participating!"
    )

    # Load CSV
    matched_pairs = create_matched_pairs()

    print(
        "Number of matched pairs:",
        len(matched_pairs)
    )

    # Create trials
    bigger_trials = create_trials(
        matched_pairs,
        "bigger"
    )

    smaller_trials = create_trials(
        matched_pairs,
        "smaller"
    )

    print(
        "Bigger trials:",
        len(bigger_trials)
    )

    print(
        "Smaller trials:",
        len(smaller_trials)
    )

    # Data file
    data_file = exp.data

    data_file.add_variable_names([
        "pair_id",
        "task",
        "congruency",
        "big_side",
        "repetition",
        "response",
        "reaction_time",
        "correct"
    ])

    # Task 1: Bigger
    bigger_instruction.present()

    exp.keyboard.wait()

    run_trials(
        exp,
        bigger_trials,
        fixation_screen,
        error_feedback_screen,
        data_file
    )

    # Task 2: Smaller
    smaller_instruction.present()

    exp.keyboard.wait()

    run_trials(
        exp,
        smaller_trials,
        fixation_screen,
        error_feedback_screen,
        data_file
    )

    end_screen.present()

    exp.keyboard.wait()

    xpy.control.end()


if __name__ == "__main__":
    main()
