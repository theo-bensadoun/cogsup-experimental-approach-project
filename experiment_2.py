"""
Experiment 2 : Single-item familiar-size Stroop (Konkle & Oliva, 2012).

blocks:
  1) init_alt      : 24 black rectangles, alternating visual size
  2) init_practice : 48 black rectangles, randomized
  3) main          : 288 object images

Task: is this item visually big or small on the screen?
Keys c/m mapped to big/small, counterbalanced by subject number.
"""

import expyriment as xpy
import math
import random

import config2


def initialize_experiment():
    xpy.control.set_develop_mode(True)
    exp = xpy.design.Experiment(
        name=config2.EXPERIMENT_NAME,
        background_colour=config2.BACKGROUND_COLOUR,
        foreground_colour=config2.FOREGROUND_COLOUR)
    exp.data_variable_names = ["trial", "block", "visual_size", "real_world_size", "congruency", "response", "correct", "rt_ms"]
    xpy.control.initialize(exp)
    return exp


def build_rectangle(image_path, visual_size, screen_h):
    picture = xpy.stimuli.Picture(str(image_path))
    picture_w, picture_h = picture.surface_size
    picture_diag = math.sqrt(picture_w**2 + picture_h**2)
    target_diag = config2.BIG_DIAG * screen_h if visual_size == "big" else config2.SMALL_DIAG * screen_h
    rect_size = int(round(picture_w * target_diag / picture_diag)), int(round(picture_h * target_diag / picture_diag))
    rect = xpy.stimuli.Rectangle(size=rect_size, colour=config2.RECT_COLOUR)
    return rect


def build_object(image_path, visual_size, screen_h):
    picture = xpy.stimuli.Picture(str(image_path))
    picture_w, picture_h = picture.surface_size
    picture_diag = math.sqrt(picture_w**2 + picture_h**2)
    target_diag = config2.BIG_DIAG * screen_h if visual_size == "big" else config2.SMALL_DIAG * screen_h
    picture.scale((target_diag / picture_diag))
    return picture


def build_alternative_trials():
    """24 rectangle trials: 6 big + 6 small objects, each at both visual sizes,
    ordered so visual size alternates (big, small, big, small, etc.)
    """
    samples = ([(p, "big") for p in config2.SAMPLE_BIG_IMAGES] + [(p, "small") for p in config2.SAMPLE_SMALL_IMAGES])
    trials = []
    for image_path, real_world_size in samples:
        for visual_size in ("big", "small"):
            trials.append({
                "image_path": image_path,
                "visual_size": visual_size,
                "real_world_size": real_world_size,
                "congruency": "congruent" if real_world_size == visual_size else "incongruent",
                "stimulus_type": "rectangle",
            })
    vis_big = [t for t in trials if t["visual_size"] == "big"]
    vis_small = [t for t in trials if t["visual_size"] == "small"]
    alternating = []
    for i in range(12):
        alternating.append(vis_big[i])
        alternating.append(vis_small[i])
    return alternating


def build_shuffled_trials():
    """Same 24(*2) rectangle trials as build_alternative_trials, but in random order."""
    trials = build_alternative_trials() + build_alternative_trials()
    random.shuffle(trials)
    return trials


def build_object_trials():
    """288 trials: 36 big + 36 small * 2 visual sizes * 2 repetitions."""
    images = (
        [(p, "big") for p in config2.MAIN_BIG_IMAGES]
        + [(p, "small") for p in config2.MAIN_SMALL_IMAGES]
    )
    trials = []
    for _ in range(2):
        for image_path, real_world_size in images:
            for visual_size in ("big", "small"):
                trials.append({
                    "image_path": image_path,
                    "visual_size": visual_size,
                    "real_world_size": real_world_size,
                    "congruency": "congruent" if real_world_size == visual_size else "incongruent",
                    "stimulus_type": "object",
                })
    random.shuffle(trials)
    return trials

def run_trial(exp, trial, fixation, error_feedback, screen_h, key_big, key_small):
    fixation.present()
    exp.clock.wait(config2.FIXATION_CROSS_MS)

    if trial.get("stimulus_type", "rectangle") == "object":
        item = build_object(trial["image_path"], trial["visual_size"], screen_h)
    else:
        item = build_rectangle(trial["image_path"], trial["visual_size"], screen_h)

    display = xpy.stimuli.BlankScreen(colour=config2.BACKGROUND_COLOUR)
    item.plot(display)
    display.present()

    key, rt = exp.keyboard.wait(keys=[key_big, key_small])
    response = "big" if key == key_big else "small"
    correct = int(response == trial["visual_size"])

    if correct:
        exp.screen.clear()
        exp.screen.update()
        exp.clock.wait(config2.RIGHT_ANSWER_PAUSE_MS)
    else:
        error_feedback.present()
        exp.clock.wait(config2.WRONG_ANSWER_PAUSE_MS)

    return response, correct, rt


def main():
    exp = initialize_experiment()

    screen_h = exp.screen.size[1]

    fixation = xpy.stimuli.FixCross(size=config2.FIXATION_CROSS_SIZE, line_width=config2.FIXATION_CROSS_LINE_WIDTH, colour=config2.FOREGROUND_COLOUR)
    error_feedback = xpy.stimuli.TextLine(text="Incorrect", text_colour=config2.WRONG_ANSWER_COLOUR)
    end_screen = xpy.stimuli.TextScreen(heading="Done", text="Press SPACE to quit.")

    xpy.control.start(skip_ready_screen=True)

    # Determine key mapping based on subject id
    subject_id = int(exp.subject)
    if subject_id % 2 == 0:
        key_big, key_small = xpy.misc.constants.K_c, xpy.misc.constants.K_m
        label_big, label_small = "c", "m"
    else:
        key_big, key_small = xpy.misc.constants.K_m, xpy.misc.constants.K_c
        label_big, label_small = "m", "c"

    instructions = xpy.stimuli.TextScreen(
        heading="Is the single-item BIG or SMALL on the screen?",
        text=f"'{label_big}' = big\n'{label_small}' = small\n\nPress SPACE to start.",
    )

    # Instructions screen
    instructions.present()
    exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

    # Block 1 : Alternative rectangles
    alternative_trials = build_alternative_trials()
    for i, trial in enumerate(alternative_trials):
        response, correct, rt = run_trial(exp, trial, fixation, error_feedback, screen_h, key_big, key_small)
        exp.data.add([i, "alternative_trials", trial["visual_size"], trial["real_world_size"], trial["congruency"], response, correct, rt])

    # Transition screen
    transition_screen = xpy.stimuli.TextScreen(heading="Block 2", text="Press SPACE to continue.")
    transition_screen.present()
    exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

    # Block 2 : Suffled rectangles
    shuffled_trials = build_shuffled_trials()
    for i, trial in enumerate(shuffled_trials):
        response, correct, rt = run_trial(exp, trial, fixation, error_feedback, screen_h, key_big, key_small)
        exp.data.add([i, "shuffled_trials", trial["visual_size"], trial["real_world_size"], trial["congruency"], response, correct, rt])

    # Transition screen
    transition_screen = xpy.stimuli.TextScreen(heading="Block 3", text="Now real objects will appear.\nSame judgment: BIG or SMALL on the screen.\n\nPress SPACE to continue.")
    transition_screen.present()
    exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

    # Block 3 : Real objects
    object_trials = build_object_trials()
    for i, trial in enumerate(object_trials):
        response, correct, rt = run_trial(exp, trial, fixation, error_feedback, screen_h, key_big, key_small)
        exp.data.add([i, "object_trials", trial["visual_size"], trial["real_world_size"], trial["congruency"], response, correct, rt])

    # End screen
    end_screen.present()
    exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

    xpy.control.end()


if __name__ == "__main__":
    main()