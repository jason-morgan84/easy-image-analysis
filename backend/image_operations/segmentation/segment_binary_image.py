
"""standard imports required for all ImageOperation"""
from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy

"""specific imports required for this function"""
import numpy as np
import skimage as ski

version = "2.3.0"


class SegmentBinaryImage(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Segment Binary Image",
            id="segment_binary_image", 
            category="",
            version="",
            docs= "Segments a binary image by giving each non-adjacent region a different value",
            alerts=None, 

            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageBinary, 
                                                  image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=0, z=1, y=2, x=3))},
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageSegmented,
                                                            image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                            image_map=Shape(c=0, z=1, y=2, x=3))},

            )
                   
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image = self.input_image["input"]
        output_image = np.zeros_like(input_image, np.uint8)

        # for each slice/channel, close image n times
        for c, channel in enumerate(input_image):
            for z, slice in enumerate(channel):
                output_image[c][z] = ski.morphology.label(slice, connectivity = 1)
                

        self.output_image = {"output": output_image}












