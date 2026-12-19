
"""standard imports required for all ImageOperation"""
from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy

"""specific imports required for this function"""
import numpy as np
import skimage as ski

version = "2.1.0"


class SobelFilter(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Sobel Filter",
            id="sobel_filter", 
            category="",
            version="",
            docs= "Carries out edge detection by convolving the image with two 3x3 sobel kernels, one to find horizontal edges and the other to find vertical edges.",
            alerts=None, 

            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageInt, 
                                                  image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=0, z=1, y=2, x=3))},
            input_parameter_metadata={"Options": ParameterMetadata(data_policy=DataPolicy.ValueString, 
                                                                 user_input=True,
                                                                 ui_element="dropdown",
                                                                 ui_element_options={"values":["All edges", "Horizontal edges", "Vertical edges"], "default": "All edges"})},
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                            image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                            image_map=Shape(c=0, z=1, y=2, x=3))},

            )
            
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image = self.input_image["input"]
        options = self.input_parameter["Options"]

        """threshold method names and functions"""
        filter_options = {"All edges": ski.filters.sobel, 
                   "Horizontal edges": ski.filters.sobel_h,
                   "Vertical edges": ski.filters.sobel_v}
        
        """check method parameter is valid"""
        if options not in filter_options.keys():
            raise ValueError(f"invalid option entered")

        output_image = np.zeros_like(input_image, np.float64)

        # for each slice/channel, calculate threshold and apply to image
        for c, channel in enumerate(input_image):
            for z, slice in enumerate(channel):
                output_image[c][z] = filter_options[options](slice)

        self.output_image = {"output": (output_image*255).astype(np.uint8)}

   