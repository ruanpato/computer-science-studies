"""A model of a five-stage RISC-V pipeline, with data and control hazards, branch predictors and caches.

from pipesim import MemorySystem, Pipeline, System, find, make_predictor, read_image

program = find("sort")
pipeline = Pipeline(
    MemorySystem(read_image(program.image)),
    System(program.input_text()),
    make_predictor("two-bit"),
)
pipeline.run()
pipeline.system.output, pipeline.stats.cycles, pipeline.stats.accuracy
"""

from pipesim.catalog import PROGRAMS, Program, find
from pipesim.image import Image, ImageError, format_image, parse_image, read_image
from pipesim.isa import Instruction, decode, disassemble
from pipesim.memory import MemorySystem, ProgramError
from pipesim.pipeline import CAUSES, Pipeline, Stats
from pipesim.predictors import PREDICTORS, TargetBuffer, make_predictor
from pipesim.sequential import Sequential
from pipesim.system import System

__all__ = [
    "CAUSES",
    "PREDICTORS",
    "PROGRAMS",
    "Image",
    "ImageError",
    "Instruction",
    "MemorySystem",
    "Pipeline",
    "Program",
    "ProgramError",
    "Sequential",
    "Stats",
    "System",
    "TargetBuffer",
    "decode",
    "disassemble",
    "find",
    "format_image",
    "make_predictor",
    "parse_image",
    "read_image",
]
