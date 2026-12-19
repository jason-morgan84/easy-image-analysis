
"""standard imports required for all ImageOperation"""
from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy

"""specific imports required for this function"""
import numpy as np
import skimage as ski
import math

version = "2.0.0"


class RemoveHoles(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Remove Holes",
            id="remove_holes", 
            category="",
            version="",
            # An explanation to the user of what the function does and what its inputs are
            docs= "Removes small holes in the foreground of a binary image, less than the specified size (default value is 64 pixels).",
            alerts=None, 

            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageBinary, 
                                                  image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=0, z=1, y=2, x=3))},
            input_parameter_metadata={"Max Size": ParameterMetadata(data_policy=DataPolicy.ValueInt, 
                                                                 user_input=True,
                                                                 ui_element="integer",
                                                                 ui_element_options={"default": 64, "min":0, "max":1000})},
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageBinary,
                                                            image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                            image_map=Shape(c=0, z=1, y=2, x=3))},

            )
                   
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image = self.input_image["input"]
        max_size = self.input_parameter["Max Size"]

        output_image = np.zeros_like(input_image, np.uint8)

        # for each slice/channel, remove holes smaller than max_size
        for c, channel in enumerate(input_image):
            for z, slice in enumerate(channel):
                output_image[c][z] = ski.morphology.remove_small_holes(slice.astype(bool), max_size=max_size)

        self.output_image = {"output": output_image}












