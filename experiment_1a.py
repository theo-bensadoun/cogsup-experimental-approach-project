import expyriment as xpy
import os
import csv
import random
import math

import config1a

###### Functions to scale the pictures 
def scale_picture(picture, target_diagonal):
    width, height = picture.surface_size
    current_diagonal = math.sqrt(width**2 + height**2)
    scale_factor = target_diagonal / current_diagonal
    picture.scale(scale_factor)
    return picture

#xpy.control.set_develop_mode()

exp = xpy.design.Experiment(
    name=config1a.EXPERIMENT_NAME,
    background_colour=config1a.BACKGROUND_COLOUR,
    foreground_colour=config1a.TEXT_COLOUR,
)

exp.data_variable_names = [
    "pair_id",
    "run_type",
    "response",
    "key",
    "correct?",
    "rt_ms",
]

########## Reading the csv file
matched_pairs = []

with open(config1a.MATCHED_PAIRS_CSV_FILE, "r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)

    for row in reader:
        matched_pairs.append(row)

random.shuffle(matched_pairs)

print(matched_pairs) #checking the dictionary containing pairs
print(len(matched_pairs)) #checking how many pairs we loaded (should be 36)

############# Initializing the experiment

xpy.control.initialize(exp)

###### Scaling the pictures so the diagonal of their bounding box is 35% (small, ~11 deg) or 60% (big, ~18 deg) of screen height
window_width, window_height = exp.screen.size

small_diagonal = 0.35 * window_height
big_diagonal = 0.60 * window_height
##########################

fixation_cross = xpy.stimuli.FixCross(size=config1a.CROSS_SIZE, line_width=config1a.LINE_WIDTH_CROSS, colour=config1a.TEXT_COLOUR)
fixation_cross_screen = xpy.stimuli.BlankScreen(colour=config1a.BACKGROUND_COLOUR)
fixation_cross.plot(fixation_cross_screen)

instructions = xpy.stimuli.TextScreen(
    heading="Experiment 1a",
    text="Press SPACE to start.",
)

response_screen_task1 = xpy.stimuli.TextScreen(
    heading="Task 1: which of the two items is bigger on the screen?",
    text="C = left item\nM = right item.\n Press SPACE to proceed.",
)

response_screen_task2 = xpy.stimuli.TextScreen(
    heading="Task 2: which of the two items is smaller on the screen?",
    text="C = left item\nM = right item.\n Press SPACE to proceed.",
)

end_screen = xpy.stimuli.TextScreen(
    heading="Thank you!",
    text="Press SPACE to finish experiment.",
)

error_feedback_screen = xpy.stimuli.TextScreen(
    heading="Incorrect!",
    text="Which item is bigger ON THE SCREEN?\nC = left item\nM = right item."
    )

for stimulus in (instructions, fixation_cross_screen, response_screen_task1, response_screen_task2, error_feedback_screen, end_screen):
    stimulus.preload()

xpy.control.start(skip_ready_screen=True)

instructions.present()
exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

response_screen_task1.present()
exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

fixation_cross_screen.present()
exp.clock.wait(config1a.FIXATION_CROSS_MS)

# TODO: displaying images + resizing them?

########### Loading the images: retrieving them thanks to the names of the image files in the csv file
for pair in matched_pairs:

    pair_id = pair["pair_id"]

    # getting the image filenames
    big_filename = pair["big_object"]
    small_filename = pair["small_object"]

    # retrieving the ratios
    big_ratio = float(pair["big_ratio"])
    small_ratio = float(pair["small_ratio"])

    # retrieving image paths
    big_path = os.path.join(config1a.BIG_OBJECTS_DIR, big_filename)
    small_path = os.path.join(config1a.SMALL_OBJECTS_DIR, small_filename)
    
    # loading images
    big_image = xpy.stimuli.Picture(big_path)
    scale_picture(big_image, big_diagonal)
    small_image = xpy.stimuli.Picture(small_path)
    scale_picture(small_image, small_diagonal)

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

    #####################

    # making sure the biggest image does not always appear on the same side
    if random.choice([True, False]):

        left_image = big_image
        right_image = small_image

        correct_key = xpy.misc.constants.K_c

    else:

        left_image = small_image
        right_image = big_image

        correct_key = xpy.misc.constants.K_m

    print(big_path)
    print(small_path)

    #Displaying the images
    
    frame = xpy.stimuli.Canvas(size=(window_width, window_height), colour=config1a.BACKGROUND_COLOUR)
    left_image.position = config1a.LEFT_POSITION
    right_image.position = config1a.RIGHT_POSITION
    left_image.plot(frame)
    right_image.plot(frame)
    frame.present()


########## Recording the response of the participant

    #response_screen.present()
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
        error_feedback_screen.present()
        exp.clock.wait(config1a.WRONG_ANSWER_PAUSE_MS)
    exp.screen.clear()

    exp.data.add([pair_id, "VOID (will be congruent or incongruent later)", response, key, correct, rt])
    exp.data.save()

end_screen.present()
exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

xpy.control.end()
