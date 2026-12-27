
"""standard imports required for all ImageOperation"""
from core.image_operation import ImageOperation
from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy

"""specific imports required for this function"""
import numpy as np
import skimage as ski
import math

version = "2.0.0"


class ApplyThresholdValue(ImageOperation):
    
    def __init__(self):
        super().__init__(
            name="Apply Threshold Value",
            id="apply_threshold_value", 
            category="",
            version="",
            # An explanation to the user of what the function does and what its inputs are
            docs= "Applys a given threshold value to all channels and stacks in image, results in a binary output.",
            alerts=None, 

            input_image_metadata={ "input":  ImageMetadata(data_policy=DataPolicy.ImageInt, 
                                                  image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1), 
                                                  image_map=Shape(c=0, z=1, y=2, x=3))},
            input_parameter_metadata={"threshold": ParameterMetadata(data_policy=DataPolicy.DataFrame)},
            output_image_metadata={ "output": ImageMetadata(data_policy=DataPolicy.ImageBinary,
                                                     image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                                     image_map=Shape(c=0, z=1, y=2, x=3))},

            )
        
        self.test_input_parameters = {"threshold": np.uint8(10)} 
            
    def execute(self):
        """ get inputs from input dictionaries:"""
        input_image = self.input_image["input"]
        threshold = self.input_parameter["threshold"]

        """checks threshold in dataframe"""
        if not "threshold" in threshold.columns.values:
            raise ValueError(f"data input to Apply Threshold Value must have a 'treshold' column")
        
        """checks size of threshold parameter."""
        # if length == 1, threshold all image by same value
        if threshold.size == 1:
            threshold_value = threshold["threshold"].values[0]

            # check threshold_value is within range 0-255
            if threshold_value < 0 or threshold_value > 255:
                raise ValueError(f"invalid threshold value provided")

            # create output image as array of 0s of same shape as input image
            output_image = np.zeros_like(input_image, np.uint8)

            # binarise output image using threshold
            output_image = input_image > threshold
        # if c and z are in dataframe indices
        elif 'c' in threshold.index.names and 'z' in threshold.index.names:
            image_c_size = input_image.shape[0]
            image_z_size = input_image.shape[1]
            data_c_values = threshold.index.unique('c').values
            data_z_values = threshold.index.unique('z').values
            # and the values for c and z in dataframe match image size:
            if data_c_values == range(image_c_size) and data_z_values == range(image_z_size):
                # check threshold values are in range 0 - 255
                if threshold["threshold"].values.max() > 255 or threshold["threshold"].values.min() < 0:
                    raise ValueError(f"invalid threshold value provided")
                # loop through each slice and apply relevant threshold
                output_image = np.zeros_like(input_image, np.uint8)
                for c, channel in enumerate(input_image):
                    for z, slice in enumerate(channel):
                        output_image[c][z] = input_image[c][z] > threshold.loc[(c,z),"threshold"]

            # if c and z sizes dont match, return error
            else:
                raise ValueError("'c' and 'z' dimensions in input DataFrame don't match input image")
        # 
        else:
            raise ValueError("input DataFrame should include a single threshold value, or columns defining threshold 'c' and 'z' dimensions.")

        self.output_image = {"output": output_image.astype(np.uint8)}












