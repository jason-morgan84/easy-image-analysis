from core.image_operation import ImageOperation
from core.metadata import ImageMetadata,ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy
import numpy as np

version = "2.0.0"
class CodeCorrectImageParameter(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Code Correct Image Parameter",
            id="code_correct_image_parameter",
            category="",
            version="1.0.0",
            docs="Correct code that returns an image and a parameter",
            alerts=None,
            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                          image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                          image_map=Shape(c=0, z=1, y=2, x=3))},
            input_parameter_metadata=None,
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                              image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                              image_map=Shape(c=0, z=1, y=2, x=3))},
            output_parameter_metadata={"output2": ParameterMetadata(data_policy = DataPolicy.ValueInt)}
            )
    def execute(self):
        input_image_array = self.input_image["input"]
        self.output_image = {"output": input_image_array.copy()}
        self.output_parameter={"output2": np.int64(2)}