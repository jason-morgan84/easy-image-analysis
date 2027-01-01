
"""standard imports required for all ImageOperation"""
from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy

"""specific imports required for this function"""

from scipy import ndimage
import numpy as np

version = "2.7.0"


class SelectAll(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Select All",
            id="select_all", 
            category="",
            version="",
            # An explanation to the user of what the function does and what its inputs are
            docs= "Selects whole image",
            alerts=None, 
            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageInt, 
                                                  image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=0, z=1, y=2, x=3))},
        
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageBinary,
                                                     image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                     image_map=Shape(c=0, z=1, y=2, x=3))},

            )
            
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image = self.input_image["input"]

        # create an image of the same size as input image that's all 1s
        output_image = np.ones_like(input_image, np.uint8)

        self.output_image={"output": output_image}







