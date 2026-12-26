from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy
import numpy as np

version = "2.0.0"
class DataOutputArrayInt(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Data Output Array Int",
            id="data_output_array_int",
            category="",
            version="1.0.1",
            docs="Returns an output with ValueString DataPolicy",
            alerts=None,
            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                  image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                  image_map=Shape(c=0, z=1, y=2, x=3))},
            output_parameter_metadata={ "output": ParameterMetadata(data_policy=DataPolicy.ArrayInt)}, 
            )
    def execute(self):
        input_image_array = self.input_image["input"]
        output = np.array([1,2,3,4], np.int64)
        self.output_parameter={"output":output}

