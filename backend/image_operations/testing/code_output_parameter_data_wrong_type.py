from core.image_operation import ImageOperation
from core.metadata import ImageMetadata,ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy
import numpy as np

version = "2.0.0"
class CodeOutputParameterDataWrongType(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="code output parameter data wrong type",
            id="code_output_parameter_data_wrong_type",
            category="",
            version="1.0.1",
            docs="Has an output parameter with wrong data_policy",
            alerts=None,
            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                  image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                  image_map=Shape(c=0, z=1, y=2, x=3))},
            output_parameter_metadata={ "output": ParameterMetadata(data_policy=DataPolicy.ValueInt)}
            )
    def execute(self):
        self.output_parameter = {"output": 2.5}

        

