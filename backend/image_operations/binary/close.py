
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


class Close(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Close",
            id="close", 
            category="",
            version="",
            # An explanation to the user of what the function does and what its inputs are
            docs= "Applies close to a binary image a set number of times. Erode applies an dilation followed by a erosion, removing small holes and strengthening thin connections in the foreground while keeping the overall size roughly the same.",
            alerts=None, 

            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageBinary, 
                                                  image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=0, z=1, y=2, x=3))},
            input_parameter_metadata={"Iterations": ParameterMetadata(data_policy=DataPolicy.ValueInt, 
                                                                 user_input=True,
                                                                 ui_element="integer",
                                                                 ui_element_options={"slider": True, "min": 0, "max": 10, "step": 1, "default": 1, "show_in_node": True})},
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageBinary,
                                                            image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                            image_map=Shape(c=0, z=1, y=2, x=3))},

            )
                   
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image = self.input_image["input"]
        iterations = self.input_parameter["Iterations"]

        output_image = np.zeros_like(input_image, np.uint8)

        # for each slice/channel, close image n times
        for c, channel in enumerate(input_image):
            for z, slice in enumerate(channel):
                working_image = slice.copy()
                for n in range(iterations):
                    working_image = ski.morphology.closing(working_image)
                output_image[c][z] = working_image.copy()
                

        self.output_image = {"output": output_image}












