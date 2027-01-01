
"""standard imports required for all ImageOperation"""
from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy

"""specific imports required for this function"""
import numpy as np
import skimage as ski

version = "2.7.0"


class LogicalNot(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Logical Not",
            id="logical_not", 
            category="",
            version="",
            # An explanation to the user of what the function does and what its inputs are
            docs= "Applies a logical 'Not' function to a binary image. Any pixel that is 1 will become 0, and vice versa. Each channel/slice is treated as a separate image.",
            alerts=None, 

            input_image_metadata={ "input_image_1":  ImageMetadata(data_policy=DataPolicy.ImageBinary, 
                                                  image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=0, z=1, y=2, x=3))},
            
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageBinary,
                                                            image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                            image_map=Shape(c=0, z=1, y=2, x=3))},

            )
                   
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image_1 = self.input_image["input_image_1"]

        output_image = np.zeros_like(input_image_1, np.uint8)

        # for each slice/channel, perform logical and
        for c, channel in enumerate(input_image_1):
            for z, z_slice in enumerate(channel):
                output_image[c][z] = np.logical_not(z_slice)
                

        self.output_image = {"output": output_image}












