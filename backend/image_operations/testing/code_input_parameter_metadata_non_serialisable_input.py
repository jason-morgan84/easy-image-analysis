from core.image_operation import ImageOperation
from core.metadata import ImageMetadata,ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy
import numpy as np

version = "2.0.0"
class CodeInputParameterNonSerialisableInput(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Code input_parameter_metadata with non serialisable input",
            id="code_input_parameter_metadata_non_serialisable_input",
            category="",
            version="1.0.0",
            docs="Code where a function is in a dictionary rather than a string (min not 'min')",
            alerts=None,
            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                          image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                          image_map=Shape(c=0, z=1, y=2, x=3))},
            input_parameter_metadata={"input": ParameterMetadata(data_policy=DataPolicy.ValueInt,
                                                                 user_input=True,
                                                                 ui_element="integer",
                                                                 ui_element_options={"default": 0, min: 5})},
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                              image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                              image_map=Shape(c=0, z=1, y=2, x=3))},
            )
    def execute(self):
        input_image_array = self.input_image["input"]
        self.output_image = {"output": input_image_array.copy()}
