
"""standard imports required for all ImageOperation"""
from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy

"""specific imports required for this function"""

import numpy as np

version = "2.0.0"


class DuplicateChannel(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Duplicate Channels",
            id="duplicate_channels", 
            category="",
            version="",
            # An explanation to the user of what the function does and what its inputs are
            docs= "Duplicates defined input channel",
            alerts=None, 
           
           
            
           
            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageInt, 
                                                  image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=0, z=1, y=2, x=3))},
            input_parameter_metadata={"channel": ParameterMetadata(data_policy=DataPolicy.ValueInt, 
                                                                 user_input=True,
                                                                 ui_element="text",
                                                                 ui_element_options={"default": 0})},
            output_image_metadata={ "Output 1": ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                     image_shape_constraints=Shape(c=1, z=-1, y=-1, x=-1),
                                                     image_map=Shape(c=0, z=1, y=2, x=3)),
                                    "Output 2": ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                     image_shape_constraints=Shape(c=1, z=-1, y=-1, x=-1),
                                                     image_map=Shape(c=0, z=1, y=2, x=3))},

            )
        
        self.test_input_parameters = {"channel": np.uint8(1)} 
            
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image = self.input_image["input"]
        channel = self.input_parameter["channel"]
        """check channel parameter is valid"""
        if channel < 0:
            raise ValueError(f"channel selected must have index greater than 0")
        input_c,_,_,_ = input_image.shape
        if channel >= input_c:
            raise ValueError(f"channel selected not present in input image")
        
        single_channel = input_image[channel]
        output_image = np.expand_dims(single_channel, axis=0)
        self.output_image={"Output 1": output_image, "Output 2": output_image}







