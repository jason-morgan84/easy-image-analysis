from core.image_operation import ImageOperation
from core.metadata import ImageMetadata
from core.shape import Shape
from core.constants import DataPolicy

version = "8.0.0"

class UnexpectedVersion(ImageOperation):
    def __init__(self):
        super().__init__(
            name="Unexpected Version",
            id="unexpected_version",
            category="Testing",
            docs="Version number in correct format but not present in import map (future version)",
            version="2.0.0",
            alerts=None,
            input_image = { "input":  ImageMetadata(data_policy = DataPolicy.ImageInt,
                                                    image_shape_constraints = Shape(c=-1, z=-1, y=-1, x=-1),
                                                    image_map = Shape(c=0, z=1, y=2, x=3))},
            input_parameter = None,
            output_image = { "output": ImageMetadata(data_policy = DataPolicy.ImageInt,
                                                     image_shape_constraints = Shape(c=-1, z=-1, y=-1, x=-1),
                                                     image_map = Shape(c=0, z=1, y=2, x=3))}, 
            output_parameter = None
            )
    def execute(self):
        input_image_array = self.input_image["input"]
        
        output = input_image_array.copy()

        self.output_image={"output":output}