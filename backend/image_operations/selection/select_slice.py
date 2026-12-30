
"""standard imports required for all ImageOperation"""
from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy

"""specific imports required for this function"""

from scipy import ndimage
import numpy as np

version = "2.0.0"


class SelectSlice(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Select Slice",
            id="select_slice", 
            category="",
            version="",
            # An explanation to the user of what the function does and what its inputs are
            docs= "Selects a single slice from a z-stack image input",
            alerts=None, 
           
           
            
           
            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageInt, 
                                                  image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=1, z=0, y=2, x=3))},
            input_parameter_metadata={"slice": ParameterMetadata(data_policy=DataPolicy.ValueInt, 
                                                                 user_input=True,
                                                                 ui_element="integer", 
                                                                 ui_element_options={"type": "slider", "min": 0, "max": 10, "step": 1, "slider": False, "default": 0, "show_in_node": True})},
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                     image_shape_constraints=Shape(c=-1, z=1, y=-1, x=-1),
                                                     image_map=Shape(c=1, z=0, y=2, x=3))},

            )
        
        self.test_input_parameters = {"slice": np.uint8(3)} 
            
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image = self.input_image["input"]
        slice = self.input_parameter["slice"]
        """check channel parameter is valid"""
        if slice < 0:
            raise ValueError(f"slice selected must have index greater than 0")
        input_z,_,_,_ = input_image.shape
        if slice >= input_z:
            raise ValueError(f"slice selected not present in input image")
        
        single_slice = input_image[slice]
        output_image = np.expand_dims(single_slice, axis=0)
        self.output_image={"output": output_image}







