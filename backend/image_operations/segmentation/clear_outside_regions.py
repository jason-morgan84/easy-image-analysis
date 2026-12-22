
"""standard imports required for all ImageOperation"""
from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy

"""specific imports required for this function"""
import numpy as np
import skimage as ski

version = "2.3.0"


class ClearOutsideRegions(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Clear Outside Regions",
            id="clear_outside_regions", 
            category="",
            version="",
            docs= "For an input image, clears all pixels outside of input segmented/binarised image (by setting values to 0). To avoid ambiguity, expects single channel images.",
            alerts=None, 

            input_image_metadata={ "input_image":  ImageMetadata(data_policy=DataPolicy.ImageInt, 
                                                  image_shape_constraints=Shape(c=1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=0, z=1, y=2, x=3)),
                                    "input_regions":  ImageMetadata(data_policy=DataPolicy.ImageSegmented, 
                                                  image_shape_constraints=Shape(c=1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=0, z=1, y=2, x=3))},
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                            image_shape_constraints=Shape(c=1, z=-1, y=-1, x=-1),
                                                            image_map=Shape(c=0, z=1, y=2, x=3))},

            )
                   
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image = self.input_image["input_image"]
        input_regions = self.input_image["input_regions"]

        output_image = np.zeros_like(input_image, np.uint8)

        for z, z_slice in enumerate(input_image[0]):
            output_image[0][z] = np.logical_and(input_regions[0][z],1)*z_slice              

        self.output_image = {"output": output_image}












