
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


class BackgroundSubtract(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Background Subtract",
            id="background_subtract", 
            category="",
            version="",
            # An explanation to the user of what the function does and what its inputs are
            docs= "Applies an auto threshold method to an entire image (including all present channels and z-slices) based on one of a number of auto thresholding methods.",
            alerts= "Background subtract can be slow for large images or images with multiple slices or channels, particular when the radius is high.", 

            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageInt, 
                                                  image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=0, z=1, y=2, x=3))},
            input_parameter_metadata={"radius": ParameterMetadata(data_policy=DataPolicy.ValueInt, 
                                                                 user_input=True,
                                                                 ui_element="integer",
                                                                 ui_element_options={"slider": True, "min": 0, "max": 10, "step": 1, "default": 3})},
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                            image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                            image_map=Shape(c=0, z=1, y=2, x=3))},

            )
        
            
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image = self.input_image["input"]
        background_radius = self.input_parameter["radius"]

        output_image = np.zeros_like(input_image, np.uint8)

        # for each slice/channel, calculate background and subtract from image
        for c, channel in enumerate(input_image):
            for z, slice in enumerate(channel):
                background = ski.restoration.rolling_ball(slice, radius = background_radius)
                output_image[c][z] = (input_image[c][z] - background)

        self.output_image = {"output": output_image.astype(np.uint8)}











