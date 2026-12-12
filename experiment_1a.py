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

def create_trials(matched_pairs, task,big_diagonal, small_diagonal):
    """288 trials: 36 big + 36 small * 2 visual sizes * 2 repetitions"""
    trials = []
    
    for pair in matched_pairs:
        for repetition in range(2):

            congruent_trial_left = {
                "pair_id": pair["pair_id"],
                "big_object": pair["big_object"],
                "small_object": pair["small_object"],
                "pair_type": pair["pair_type"],
                "big_ratio": float(pair["big_ratio"]),
                "small_ratio": float(pair["small_ratio"]),
                "task": task,
                "congruency": "congruent",
                "big_image_size": big_diagonal,
                "small_image_size": small_diagonal,
                "side": "left",
                "repetition": repetition + 1
            }

            congruent_trial_right = {
                        "pair_id": pair["pair_id"],
                        "big_object": pair["big_object"],
                        "small_object": pair["small_object"],
                        "pair_type": pair["pair_type"],
                        "big_ratio": float(pair["big_ratio"]),
                        "small_ratio": float(pair["small_ratio"]),
                        "task": task,
                        "congruency": "congruent",
                        "big_image_size": big_diagonal,
                        "small_image_size": small_diagonal,
                        "side": "right",
                        "repetition": repetition + 1
                    }

            incongruent_trial_left = {
                "pair_id": pair["pair_id"],
                "big_object": pair["big_object"],
                "small_object": pair["small_object"],
                "pair_type": pair["pair_type"],
                "big_ratio": float(pair["big_ratio"]),
                "small_ratio": float(pair["small_ratio"]),
                "task": task,
                "congruency": "incongruent",
                "big_image_size": small_diagonal,
                "small_image_size": big_diagonal,
                "side": "left",
                "repetition": repetition + 1
            }

            incongruent_trial_right = {
                "pair_id": pair["pair_id"],
                "big_object": pair["big_object"],
                "small_object": pair["small_object"],
                "pair_type": pair["pair_type"],
                "big_ratio": float(pair["big_ratio"]),
                "small_ratio": float(pair["small_ratio"]),
                "task": task,
                "congruency": "incongruent",
                "big_image_size": small_diagonal,
                "small_image_size": big_diagonal,
                "side": "right",
                "repetition": repetition + 1
            }

            trials.append(congruent_trial_left)
            trials.append(congruent_trial_right)
            trials.append(incongruent_trial_left)
            trials.append(incongruent_trial_right)

    random.shuffle(trials)

    ######Debuging: checking the number of congruent and incongruent trials
    congruent_count = 0
    incongruent_count = 0

    for trial in trials:

        if trial["congruency"] == "congruent":
            congruent_count += 1

        elif trial["congruency"] == "incongruent":
            incongruent_count += 1

    print("Congruent trials:", congruent_count)
    print("Incongruent trials:", incongruent_count)
    print("Total trials:", len(trials))
    ########### End of debugging
    return trials

def scale_picture(picture, target_diagonal):
    """scaling the pictures so the diagonal of their bounding box is 35% or 60% of screen height"""
    width, height = picture.surface_size
    current_diagonal = math.sqrt(width**2 + height**2)
    scale_factor = target_diagonal / current_diagonal
    picture.scale(scale_factor)
    return picture

def run(trials, exp, fixation_cross_screen, error_feedback_screen_bigger, error_feedback_screen_smaller, window_width, window_height):
    for trial in trials:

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
        repetition = trial["repetition"]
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

        exp.data.add([pair_id, task, congruency, response, key, correct, rt, repetition, side, big_ratio, small_ratio])
        exp.data.save()

def initialize_experiment():
    exp = xpy.design.Experiment(
        name=config1a.EXPERIMENT_NAME,
        background_colour=config1a.BACKGROUND_COLOUR,
        foreground_colour=config1a.TEXT_COLOUR,
    )   
    exp.data_variable_names = ["pair_id", "task", "congruency", "response", "key", "correct?", "rt_ms", "repetition", "side", "big_ratio", "small_ratio"]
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
        heading="Task 1: Which of the two items is BIGGER on the screen?",
        text="C = left item\nM = right item.\n Press SPACE to proceed.",
    )

    response_screen_task2 = xpy.stimuli.TextScreen(
        heading="Task 2: Which of the two items is SMALLER on the screen?",
        text="C = left item\nM = right item.\n Press SPACE to proceed.",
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

    ############## Creation of the trials
    matched_pairs = create_matched_pairs()
    bigger_trials = create_trials(matched_pairs, task="bigger", big_diagonal=big_diagonal, small_diagonal=small_diagonal)
    smaller_trials = create_trials(matched_pairs, task="smaller", big_diagonal=big_diagonal, small_diagonal=small_diagonal)

    print("Number of trials:", len(bigger_trials)) #Debugging: checking the number of trials (should be 288)
    print("Number of trials:", len(smaller_trials)) #Debugging: checking the number of trials (should be 288)

    # Counterbalance task order across subjects
    subject_id = int(exp.subject)
    if subject_id % 2 == 0:
        task_blocks = [
            ("bigger", bigger_trials, response_screen_task1),
            ("smaller", smaller_trials, response_screen_task2),
        ]
    else:
        task_blocks = [
            ("smaller", smaller_trials, response_screen_task2),
            ("bigger", bigger_trials, response_screen_task1),
        ]
    print("Task order:", [name for name, _, _ in task_blocks]) # Debugging: checking the order of the tasks (should be counterbalanced across subjects)

    instructions.present()
    exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

    # TODO: implementing pseudo-paired pairs

    for task_name, trials, cue_screen in task_blocks:
        cue_screen.present()
        exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

        run(trials, exp, fixation_cross_screen, error_feedback_screen_bigger, error_feedback_screen_smaller, window_width, window_height)

    end_screen.present()
    exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

    xpy.control.end()

if __name__ == "__main__":
    main()
