import expyriment as xpy
import os
import csv
import random
import math

import config1a

def create_matched_pairs():
    matched_pairs = []

    #Reading the csv file
    with open(config1a.MATCHED_PAIRS_CSV_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            matched_pairs.append(row)

    print(matched_pairs) #checking the dictionary containing pairs
    print(len(matched_pairs)) #checking how many pairs we loaded (should be 36)

    return matched_pairs

def create_trials(pairs, task, half, big_diagonal, small_diagonal):
    """144 trials per task: 36 pairs x 2 congruency x 2 sides of the big object."""
    trials = []

    for pair in pairs:
        for congruency in ("congruent", "incongruent"):
            for side in ("left", "right"):

                # Congruent: real-world big object shown big; incongruent: shown small
                if congruency == "congruent":
                    big_image_size = big_diagonal
                    small_image_size = small_diagonal
                else:
                    big_image_size = small_diagonal
                    small_image_size = big_diagonal

                trials.append({
                    "pair_id": pair["pair_id"],
                    "big_object": pair["big_object"],
                    "small_object": pair["small_object"],
                    "pair_type": pair["pair_type"],
                    "big_ratio": float(pair["big_ratio"]),
                    "small_ratio": float(pair["small_ratio"]),
                    "task": task,
                    "half": half,
                    "congruency": congruency,
                    "big_image_size": big_image_size,
                    "small_image_size": small_image_size,
                    "side": side,  # side of the real-world BIG object
                })

    random.shuffle(trials)

    ###### Debugging: checking the number of congruent and incongruent trials
    congruent_count = sum(1 for t in trials if t["congruency"] == "congruent")
    incongruent_count = sum(1 for t in trials if t["congruency"] == "incongruent")
    print(half, task, "- congruent:", congruent_count, "incongruent:", incongruent_count, "total:", len(trials))
    ########### End of debugging

    return trials

def create_pseudo_pairs(matched_pairs):
    """Second half of Exp. 1a: the same 72 objects re-paired pseudo-randomly.

    Mixed-shape pairs are balanced: as many tall-big + wide-small pairs as
    wide-big + tall-small pairs, so aspect ratio cannot drive the Stroop effect.
    No pseudo pair is identical to a matched pair.
    """
    original_pairs = {(p["big_object"], p["small_object"]) for p in matched_pairs}

    # Split the objects into four groups (ratio < 1: tall, ratio > 1: wide)
    tall_big = [(p["big_object"], p["big_ratio"]) for p in matched_pairs if p["pair_type"] == "tall"]
    wide_big = [(p["big_object"], p["big_ratio"]) for p in matched_pairs if p["pair_type"] == "wide"]
    tall_small = [(p["small_object"], p["small_ratio"]) for p in matched_pairs if p["pair_type"] == "tall"]
    wide_small = [(p["small_object"], p["small_ratio"]) for p in matched_pairs if p["pair_type"] == "wide"]

    n_mixed = len(tall_big) // 2  # 9 pairs of each mixed type, 9 tall-tall, 9 wide-wide

    while True:
        for group in (tall_big, wide_big, tall_small, wide_small):
            random.shuffle(group)

        combinations = (
            [(b, s, "tall_big_wide_small") for b, s in zip(tall_big[:n_mixed], wide_small[:n_mixed])]
            + [(b, s, "wide_big_tall_small") for b, s in zip(wide_big[:n_mixed], tall_small[:n_mixed])]
            + [(b, s, "tall") for b, s in zip(tall_big[n_mixed:], tall_small[n_mixed:])]
            + [(b, s, "wide") for b, s in zip(wide_big[n_mixed:], wide_small[n_mixed:])]
        )

        # Reshuffle if any pseudo pair is identical to a matched pair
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

def scale_picture(picture, target_diagonal):
    """scaling the pictures so the diagonal of their bounding box is 35% or 60% of screen height"""
    width, height = picture.surface_size
    current_diagonal = math.sqrt(width**2 + height**2)
    scale_factor = target_diagonal / current_diagonal
    picture.scale(scale_factor)
    return picture

def run(trials, exp, fixation_cross_screen, error_feedback_screen_bigger, error_feedback_screen_smaller, window_width, window_height):
    for trial_number, trial in enumerate(trials, start=1):
        pair_id = trial["pair_id"]

        # getting the image filenames
        big_filename = trial["big_object"]
        small_filename = trial["small_object"]

        # retrieving the ratios
        big_ratio = trial["big_ratio"]
        small_ratio = trial["small_ratio"]

        # retrieving the congruency and side where the big image should appear
        congruency = trial["congruency"]
        side = trial["side"]
        task = trial["task"]

        # retrieving image paths
        big_path = os.path.join(config1a.BIG_OBJECTS_DIR, big_filename)
        small_path = os.path.join(config1a.SMALL_OBJECTS_DIR, small_filename)
        
        # loading images
        big_image = xpy.stimuli.Picture(big_path)
        scale_picture(big_image, trial["big_image_size"])
        small_image = xpy.stimuli.Picture(small_path)
        scale_picture(small_image, trial["small_image_size"])

        ###################### Debugging: checking that the pictures are rescaled properly
        for name, picture in [("Big", big_image), ("Small", small_image)]:

            width, height = picture.surface_size

            diagonal = math.sqrt(width**2 + height**2)

            print(
                name,
                "Width:", width,
                "Height:", height,
                "Diagonal:", round(diagonal, 2),
                "Proportion:", round(diagonal / window_height, 3)
            )

        print("Pair:", pair_id)
        print("Congruency:", congruency)
        ##################### end of debugging

        # Determining the position of the physically bigger object on the screen
        if side == "left":
            left_image = big_image
            right_image = small_image
        elif side == "right":
            left_image = small_image
            right_image = big_image

        # Determining where the visually bigger object will be on the screen
        if task == "bigger":
            if congruency == "congruent":
                if left_image == big_image: #as it is a congruent trial, the big_image (physically bigger object) is also the biggest object on the screen (visually)
                    target_picture_position = "left"
                else:
                    target_picture_position = "right"
            else:
                if left_image == small_image: #in case of an incongruent trial, the physically smallest object is the biggest object on the screen
                    target_picture_position = "left"
                else:
                    target_picture_position = "right"
        elif task == "smaller":
            if congruency == "congruent":
                if left_image == small_image: 
                    target_picture_position = "left"
                else:
                    target_picture_position = "right"
            else:
                if left_image == big_image: #in case of an incongruent trial, the physically smallest object is the biggest object on the screen
                    target_picture_position = "left"
                else:
                    target_picture_position = "right"

        # Determining the correct response
        if target_picture_position == "left":
            correct_key = xpy.misc.constants.K_c
        else:
            correct_key = xpy.misc.constants.K_m

        print(big_path)
        print(small_path)

        # Each trial starts with a fixation cross (700 ms), then the two images
        fixation_cross_screen.present()
        exp.clock.wait(config1a.FIXATION_CROSS_MS)

        # Displaying the images
        frame = xpy.stimuli.Canvas(size=(window_width, window_height), colour=config1a.BACKGROUND_COLOUR)
        left_image.position = config1a.LEFT_POSITION
        right_image.position = config1a.RIGHT_POSITION
        left_image.plot(frame)
        right_image.plot(frame)
        frame.present()

    ########## Recording the response of the participant
        key, rt = exp.keyboard.wait(
            keys=[xpy.misc.constants.K_c, xpy.misc.constants.K_m]
        )

        if key == xpy.misc.constants.K_c:
            response = config1a.C_KEY
        else:
            response = config1a.M_KEY

        correct = (correct_key == key)

        if key == correct_key:
            fixation_cross_screen.present()
            exp.clock.wait(config1a.RIGHT_ANSWER_PAUSE_MS)

        else:
            if task == "bigger":
                error_feedback_screen_bigger.present()
            else:
                error_feedback_screen_smaller.present()
            exp.clock.wait(config1a.WRONG_ANSWER_PAUSE_MS)
        exp.screen.clear()

        exp.data.add([
            trial["half"], task, trial_number, pair_id, trial["pair_type"],
            big_filename, small_filename, big_ratio, small_ratio,
            congruency, side, target_picture_position,
            response, key, correct, rt,
        ])        
        exp.data.save()

def initialize_experiment():
    exp = xpy.design.Experiment(
        name=config1a.EXPERIMENT_NAME,
        background_colour=config1a.BACKGROUND_COLOUR,
        foreground_colour=config1a.TEXT_COLOUR,
    )   
    exp.data_variable_names = [
        "half", "task", "trial", "pair_id", "pair_type",
        "big_object", "small_object", "big_ratio", "small_ratio",
        "congruency", "big_object_side", "target_side",
        "response", "key", "correct", "rt_ms",
    ]    
    xpy.control.initialize(exp)

    return exp


def main():
    exp = initialize_experiment()

    ###### Scaling the pictures so the diagonal of their bounding box is 35% (small, ~11 deg) or 60% (big, ~18 deg) of screen height
    window_width, window_height = exp.screen.size
    small_diagonal = 0.35 * window_height
    big_diagonal = 0.60 * window_height

    xpy.control.start(skip_ready_screen=True)

    fixation_cross = xpy.stimuli.FixCross(size=config1a.CROSS_SIZE, line_width=config1a.LINE_WIDTH_CROSS, colour=config1a.TEXT_COLOUR)
    fixation_cross_screen = xpy.stimuli.BlankScreen(colour=config1a.BACKGROUND_COLOUR)
    fixation_cross.plot(fixation_cross_screen)

    instructions = xpy.stimuli.TextScreen(
        heading="Experiment 1a",
        text=(
            "You will see two objects side by side.\n\n"
            "Judge which one is bigger or smaller on the screen.\n\n"
            "Respond as fast as possible while staying accurate.\n\n"
            "C = left item\n"
            "M = right item\n\n"
            "Press SPACE to start."
        ),
    )

    response_screen_task1 = xpy.stimuli.TextScreen(
        heading="Which of the two items is BIGGER on the screen?",
        text="C = left item\nM = right item\n\nPress SPACE to proceed.",
    )

    response_screen_task2 = xpy.stimuli.TextScreen(
        heading="Which of the two items is SMALLER on the screen?",
        text="C = left item\nM = right item\n\nPress SPACE to proceed.",
    )
    end_screen = xpy.stimuli.TextScreen(
        heading="Thank you!",
        text="Press SPACE to finish experiment.",
    )

    error_feedback_screen_bigger = xpy.stimuli.TextScreen(
        heading="Incorrect!",
        text="Which item is bigger ON THE SCREEN?\nC = left item\nM = right item."
    )

    error_feedback_screen_smaller = xpy.stimuli.TextScreen(
        heading="Incorrect!",
        text="Which item is smaller ON THE SCREEN?\nC = left item\nM = right item."
    )

    for stimulus in (instructions, fixation_cross_screen, response_screen_task1, response_screen_task2, error_feedback_screen_bigger, error_feedback_screen_smaller, end_screen):
        stimulus.preload()

    ############## Task order (counterbalanced across subjects, same in both halves)
    subject_id = int(exp.subject)
    random.seed(subject_id)  # same subject number -> same pseudo pairs and trial order

    if subject_id % 2 == 0:
        task_order = [("bigger", response_screen_task1), ("smaller", response_screen_task2)]
    else:
        task_order = [("smaller", response_screen_task2), ("bigger", response_screen_task1)]

    ############## Creation of the trials
    matched_pairs = create_matched_pairs()
    pseudo_pairs = create_pseudo_pairs(matched_pairs)

    # Blocks: matched pairs (both tasks), then pseudo pairs (both tasks)
    blocks = []
    for half, pairs in (("matched", matched_pairs), ("pseudo", pseudo_pairs)):
        for task, cue_screen in task_order:
            trials = create_trials(pairs, task, half, big_diagonal, small_diagonal)
            blocks.append((cue_screen, trials))

    print("Block order:", [(trials[0]["half"], trials[0]["task"]) for _, trials in blocks])  # Debugging

    instructions.present()
    exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

    for cue_screen, trials in blocks:
        cue_screen.present()
        exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

        run(trials, exp, fixation_cross_screen, error_feedback_screen_bigger, error_feedback_screen_smaller, window_width, window_height)

    end_screen.present()
    exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

    xpy.control.end()

if __name__ == "__main__":
    main()
