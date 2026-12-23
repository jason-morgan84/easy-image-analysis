
"""standard imports required for all ImageOperation"""
from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy

"""specific imports required for this function"""
import numpy as np

version = "2.4.0"


class SelectRegion(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Select Region",
            id="select_region", 
            category="",
            version="",
            docs= "For a segmented image, removes all regions except the chosen region",
            alerts=None, 

            input_image_metadata={ "input_segments": ImageMetadata(data_policy=DataPolicy.ImageSegmented, 
                                                  image_shape_constraints=Shape(c=1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=0, z=1, y=2, x=3))},
            input_parameter_metadata={"Region": ParameterMetadata(data_policy=DataPolicy.ValueInt, 
                                                                 user_input=True,
                                                                 ui_element="integer",
                                                                 ui_element_options={"default": 1, "min":0, "max":256})},
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageSegmented,
                                                            image_shape_constraints=Shape(c=1, z=-1, y=-1, x=-1),
                                                            image_map=Shape(c=0, z=1, y=2, x=3))},

            )
                   
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image = self.input_image["input_segments"]
        selected_region = np.uint8(self.input_parameter["Region"])

        if selected_region not in input_image:
            raise ValueError(f"Can't select region '{selected_region}' that's not present in image.")

        output_image = np.zeros_like(input_image, np.uint8)

        for z, z_slice in enumerate(input_image[0]):
            removed_region = z_slice!=selected_region
            output_image[0][z] = removed_region*z_slice              

        self.output_image = {"output": output_image}












