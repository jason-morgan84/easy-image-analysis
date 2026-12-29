
"""standard imports required for all ImageOperation"""
from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy

"""specific imports required for this function"""
import numpy as np
import pandas as pd
import skimage as ski
import math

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
                                                                 ui_element_options={"default": True}),
                                      "perimeter": ParameterMetadata(data_policy=DataPolicy.ValueBool,
                                                                     user_input=True,
                                                                     ui_element="bool",
                                                                     ui_element_options={"default": False}),
                                      "circularity": ParameterMetadata(data_policy=DataPolicy.ValueBool,
                                                                     user_input=True,
                                                                     ui_element="bool",
                                                                     ui_element_options={"default": False}),
                                      "convex hull area": ParameterMetadata(data_policy=DataPolicy.ValueBool,
                                                                     user_input=True,
                                                                     ui_element="bool",
                                                                     ui_element_options={"default": False}),
                                      "solidity": ParameterMetadata(data_policy=DataPolicy.ValueBool,
                                                                     user_input=True,
                                                                     ui_element="bool",
                                                                     ui_element_options={"default": False})},

            output_parameter_metadata={"output_data": ParameterMetadata(data_policy=DataPolicy.DataFrame)},
            )
        
            
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image = self.input_image["segmented_input"]

        # gather morphologies to measure
        morphologies = []
        if self.input_parameter["area"] == True: morphologies.append("area")
        if self.input_parameter["perimeter"] == True: morphologies.append("perimeter")
        if self.input_parameter["circularity"] == True: morphologies.append("circularity")
        if self.input_parameter["convex hull area"] == True: morphologies.append("convex hull area")
        if self.input_parameter["solidity"] == True: morphologies.append("solidity")

        # check something has been chosen
        if morphologies == []:
            raise ValueError(f"No morphologies chosen for measurement")
        
        # set up empty DataFrame with space for each measured morphology
        output_data = pd.DataFrame(columns = ["z","segment",*morphologies])
        output_data = output_data.set_index(["z","segment"])

       
        for z, z_slice in enumerate(input_image[0]):
            properties = ski.measure.regionprops(z_slice)
            for segment in range(1,z_slice.max()):
                if "area" in morphologies:
                    output_data.loc[(z,segment),"area"] = properties[segment].area
                if "perimeter" in morphologies:
                    output_data.loc[(z,segment),"perimeter"] = properties[segment].perimeter
                if "circularity" in morphologies:
                    output_data.loc[(z,segment),"circularity"] = (4*math.pi*properties[segment].area)/(properties[segment].perimeter**2) if properties[segment].perimeter != 0 else np.nan
                if "convex hull" in morphologies:
                    output_data.loc[(z,segment),"convex hull area"] = properties[segment].area_convex
                if "solidity" in morphologies:
                    output_data.loc[(z,segment),"solidity"] = properties[segment].solidity


        self.output_parameter = {"output_data": output_data}











