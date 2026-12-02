"""Six capybaras of the Lagoa do Cochilo, and six letters in which the word bark means two things."""

import numpy as np

NAMES = ("Amora", "Bento", "Cacau", "Dalva", "Eusebio", "Farofa")
SUN = np.array([1.0, 2, 3, 4, 5, 6])  # hours in the sun
SLICES = np.array([3.0, 2, 3, 6, 6, 7])  # of watermelon, afterwards
NAP = np.array([0, 0, 0, 1, 0, 1])  # fell asleep in the wheelbarrow

X = SUN[:, None]
TABLE = np.column_stack([SUN, SLICES])

# Letters about dogs (1 to 3), about trees (4 and 5), and one about both (6).
LETTERS = (
    "tail bark walk tail",
    "walk tail bark",
    "bark tail walk walk",
    "leaf bark root leaf",
    "root leaf bark",
    "leaf root tail walk",
)
WORDS = ("tail", "walk", "bark", "leaf", "root")
COUNTS = np.array(
    [[letter.split().count(word) for word in WORDS] for letter in LETTERS]
)
