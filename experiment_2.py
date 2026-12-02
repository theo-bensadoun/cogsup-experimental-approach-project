"""
Experiment 2 : Single-item familiar-size Stroop (Konkle & Oliva, 2012).

Phases:
  1) init_alt      : 24 black rectangles, alternating visual size
  2) init_practice : 48 black rectangles, randomized
  3) main          : 288 object images

Task: is this item visually big or small on the screen?
Keys c/m mapped to big/small, counterbalanced by subject number.
"""

import expyriment as xpy
import math

import config2


xpy.control.set_develop_mode(True)

exp = xpy.design.Experiment(name=config2.EXPERIMENT_NAME, background_colour=config2.BACKGROUND_COLOUR, foreground_colour=config2.FOREGROUND_COLOUR)
xpy.control.initialize(exp)

sample_picture = xpy.stimuli.Picture(str(config2.SAMPLE_IMAGE))
picture_w, picture_h = sample_picture.surface_size
picture_diag = math.sqrt(picture_w**2 + picture_h**2)
screen_h = exp.screen.size[1]
target_diag = config2.BIG_DIAG * screen_h  # 60% of screen height
rect_size = int(round(picture_w * target_diag / picture_diag)), int(round(picture_h * target_diag / picture_diag))
rect = xpy.stimuli.Rectangle(size=rect_size, colour=config2.RECT_COLOUR)
display = xpy.stimuli.BlankScreen(colour=config2.BACKGROUND_COLOUR)
rect.plot(display)

instructions = xpy.stimuli.TextScreen(heading="Single-item size judgment", text="This checks the experiment window.\n\nPress SPACE to continue.")
fixation = xpy.stimuli.FixCross(size=config2.FIXATION_CROSS_SIZE, line_width=config2.FIXATION_CROSS_LINE_WIDTH, colour=config2.FOREGROUND_COLOUR)
end_screen = xpy.stimuli.TextScreen(heading="Done", text="Press SPACE to quit.")

for stimulus in (instructions, fixation, display, end_screen):
    stimulus.preload()

xpy.control.start(skip_ready_screen=True)

instructions.present()
exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

fixation.present()
exp.clock.wait(config2.FIXATION_CROSS_MS)

display.present()
exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

end_screen.present()
exp.keyboard.wait(keys=[xpy.misc.constants.K_SPACE])

xpy.control.end()