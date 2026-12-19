from core.image_operation import ImageOperation
from core.metadata import ImageMetadata
from core.shape import Shape
from core.constants import DataPolicy

version = "2.0.0"
class SameImageReversedInputImageMap(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Same Image Reversed Input Image Map",
            id="same_image_reversed_input_image_map",
            category="",
            version="1.0.0",
            docs="Returns an identical image to that inserted, input image_map is reverse of output",
            alerts=None,
            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                  image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                  image_map=Shape(c=3, z=2, y=1, x=0))},
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageInt,
                                                     image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                     image_map=Shape(c=0, z=1, y=2, x=3))}, 
            )
    def execute(self):
        input_image_array = self.input_image["input"]
        output = input_image_array.copy()
        self.output_image={"output":output}

