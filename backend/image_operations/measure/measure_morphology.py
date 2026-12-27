
"""standard imports required for all ImageOperation"""
from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy

"""specific imports required for this function"""
import numpy as np
import pandas as pd

version = "2.3.0"


class MeasureMorphology(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Measure Morphology",
            id="measure_morphology", 
            category="",
            version="",
            # An explanation to the user of what the function does and what its inputs are
            docs= "Measures chosen morphological characteristics of all segments. If the input image has multiple z-slices, measures segments independently in each.",
            alerts= None, 

            input_image_metadata={ "segmented_input":  ImageMetadata(data_policy=DataPolicy.ImageSegmented, 
                                                                     image_shape_constraints=Shape(c=1, z=-1, y=-1, x=-1), 
                                                                     image_map=Shape(c=0, z=1, y=2, x=3))},
            input_parameter_metadata={"area": ParameterMetadata(data_policy=DataPolicy.ValueBool, 
                                                                 user_input=True,
                                                                 ui_element="bool",
                                                                 ui_element_options={"default": True})},
            output_parameter_metadata={"output_data": ParameterMetadata(data_policy=DataPolicy.DataFrame)},
            )
        
            
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image = self.input_image["segmented_input"]

        # gather morphologies to measure
        morphologies = []
        if self.input_parameter["area"] == True: morphologies.append("area")

        # check something has been chosen
        if morphologies == []:
            raise ValueError(f"No morphologies chosen for measurement")
        
        # set up empty DataFrame with space for each measured morphology
        output_data = pd.DataFrame(columns = ["z","segment",*morphologies])
        output_data = output_data.set_index(["z","segment"])

        # measure area if required
        if "area" in morphologies:
            for z, slice in enumerate(input_image[0]):
                # get number of pixels in each segment (including 0)
                histogram = np.bincount(slice.flatten())
                # loop through each segment, adding to output_data DataFrame
                for segment, area in enumerate(histogram[1:]):
                    output_data.loc[(z,segment+1),"area"] = area

        self.output_parameter = {"output_data": output_data}











