from core.image_operation import ImageOperation
from core.metadata import ImageMetadata
from core.shape import Shape
from core.constants import DataPolicy

version = "2.0.0"
class MissingArguements(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name = "Missing Arguements",
            id = "missing_arguements",
            category = "",
            docs = "Missing an arguement (input_image['input'].data_policy)",
            alerts = None,
            input_image = { "input":  ImageMetadata(data_policy = None, # this is required
                                                   shape = Shape(-1,-1,-1,-1),
                                                   image_map = Shape(0,1,2,3))},
            output_image = { "output": ImageMetadata(data_policy = DataPolicy.ImageInt,
                                                     image_shape_constraints = Shape(c=-1, z=-1, y=-1, x=-1),
                                                     image_map = Shape(c=0, z=1, y=2, x=3))}, 
            )
    def execute(self):
        input_image_array = self.input_image["input"]
        
        output = input_image_array.copy()

        self.output_image={"output":output}

