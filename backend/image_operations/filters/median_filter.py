from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy

from scipy import ndimage
import numpy as np

version = "2.1.0"


class MedianFilter(ImageOperation):
    def __init__(self):
        super().__init__(
            name="Median filter", 
            id="median_filter", 
            category="", 
            version="", 
            docs= "Applies a median filter to the image, smoothing it and reducing noise. Size controls the area over which the filter is applied. Within a kernel of that size, all pixels will be set to the median value.",
            alerts=None, 
           
            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageInt, 
                                                  image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=0, z=1, y=2, x=3))}, 
            input_parameter_metadata={"size": ParameterMetadata(data_policy=DataPolicy.ValueInt,
                                                                 user_input=True, 
                                                                 ui_element="integer",
                                                                 ui_element_options={"type": "slider", "min": 0, "max": 10, "step": 1, "slider": True, "default": 3, "show_in_node": True})},
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                     image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                     image_map=Shape(c=0, z=1, y=2, x=3))},
            input_image=None, 
            input_parameter=None,

            )
                   

    def execute(self):
        """ get inputs from input dictionaries:"""

        input_image = self.input_image["input"]
        size = self.input_parameter["size"]

        """ apply function to image """
        blurred_image = []

        for channel in input_image:
            new_channel = []
            for slice in channel:
                new_channel.append(ndimage.median_filter(slice, size).copy())
            blurred_image.append(new_channel)

        self.output_image={"output": np.array(blurred_image,np.uint8)}







