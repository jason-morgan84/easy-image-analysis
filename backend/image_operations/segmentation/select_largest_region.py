
"""standard imports required for all ImageOperation"""
from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy

"""specific imports required for this function"""
import numpy as np

version = "2.4.0"


class SelectLargestRegion(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Select Largest Region",
            id="select_largest_region", 
            category="",
            version="",
            docs= "For a segmented image, removes all regions except the largest (note - for z-stacks, will choose the region covering the most pixels across all slices combined)",
            alerts=None, 

            input_image_metadata={ "input_segments":  ImageMetadata(data_policy=DataPolicy.ImageSegmented, 
                                                  image_shape_constraints=Shape(c=1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=0, z=1, y=2, x=3))},

            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageSegmented,
                                                            image_shape_constraints=Shape(c=1, z=-1, y=-1, x=-1),
                                                            image_map=Shape(c=0, z=1, y=2, x=3))},

            )
                   
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image = self.input_image["input_segments"]
        output_image = np.zeros_like(input_image, np.uint8)

        # flatten input_image and list of all values and frequencies
        try:
            histogram = np.bincount(input_image.flatten())
            # if histogram contains a 0, get the most common value thats not 0
            if input_image.min()==0:
                largest_region = np.argmax(histogram[1:]) + 1

            # otherwise, get most common value
            else:
                largest_region = np.argmax(histogram)
            # loops through each slice, gets the region to keep and mutliplies it by input image
            for z, z_slice in enumerate(input_image[0]):
                keep_region_mask = z_slice==largest_region
                output_image[0][z] = keep_region_mask * z_slice   

        except Exception as e:
            print(f"{e}")
        self.output_image = {"output": output_image}












