import numpy as np
import math
from core.constants import DataPolicy




class BasePolicy:
    """ Create new DataTypes based on this framework.
    Each new DataType must have policy_reference and type set.
    min_value, max_value and is_array can be set based on requirements.
    
    For conversions between classes, permitted_conversions or warned_conversions must be set, then override the default '_convert' function.
    Attempts to convert between classes where type conversions have not been explicitly coded will result in an error message."""

    formats = ["value", "array", "table", "image"]

    policy_reference = None         # reference to this data type in DataType enum in constant.py
    type = None                     # default numpy equivalent data_type   
    description = None              # text description of class and what its for
    min_value = None                # minimum allowed value, if defined
    max_value = None                # maximum allowed value, if defined
    format = None
    #is_image = False                # does this type define an image? An image is assumed to be mutli-dimensional, is_array does not need to be set to True
    #is_array = False                # does this represent a multi-dimensional value?
    permitted_conversions = []      # list of other DataType classes this can be converted to automatically
    warned_conversions = []         # list of other DataType classes this can be converted to, with a prompt to user
    default_lut_id = None           # the name of a default LUT for displaying this policy
    id = ""                         # id for UI


    @classmethod
    def validate(cls, val):
        # if format is an array
        if cls.format in ["array", "image"]:
            # if input value is not a np array, raise TypeError
            if not isinstance(val, np.ndarray):
                raise TypeError(f"expected np.array for {cls.policy_reference}, got {type(val)}")
            # if input array elements are not of expected type, raise TypeError
            if val.dtype != cls.type:
                raise TypeError(f"expected np.array of {cls.type} for {cls.policy_reference}, got {val.dtype}")
            # if a max_value is set, raise ValueError if this is exceeded
            if cls.max_value is not None and val.max() > cls.max_value:
                raise ValueError(f"array exceeds maximum value: {cls.policy_reference} has max_value of {cls.max_value}, not {val.max()}") 
            # if a min_value is set, raise ValueError if this is exceeded
            if cls.min_value is not None and val.min() < cls.min_value:
                raise ValueError(f"array below minimum value: {cls.policy_reference} has min_value of {cls.min_value}, not {val.min()}") 
        # if format is a value:
        elif cls.format == "value":
            # if value is not of expected type, raise TypeError
            if not isinstance(val, cls.type):
                raise TypeError(f"expected data type of {cls.type} for {cls.policy_reference}, got {type(val)}")
            # if a max_value is set, raise ValueError if this is exceeded
            if cls.max_value is not None and val > cls.max_value:
                raise ValueError(f"value exceeds maximum value: {cls.policy_reference} has max_value of {cls.max_value}, not {val}") 
            # if a min_value is set, raise ValueError if this is exceeded
            if cls.min_value is not None and val < cls.min_value:
                raise ValueError(f"value below minimum value: {cls.policy_reference} has min_value of {cls.min_value}, not {val}") 
        elif cls.format == "table":
            pass
    @classmethod
    def to(cls, value, dtype):

        # if to is called with no dtype, return input value
        if dtype == None:
            return value.copy()
               
        # check value meets definition of self.data_type
        try: 
            cls.validate(value)
        except Exception as e:
            raise ValueError(f"data for conversion from {cls.policy_reference} to {dtype} does not meet constraints: {e}")

        # check dtype is permitted type to convert self.data_type to
        cls.permitted_conversions = [] if cls.permitted_conversions == None else cls.permitted_conversions
        cls.warned_conversions = [] if cls.warned_conversions == None else cls.warned_conversions
        if dtype in cls.permitted_conversions or dtype in cls.warned_conversions or dtype == cls.policy_reference:
            # if acceptable dtype, carry out conversion
            try:
                output = cls._convert(value, dtype)
            except Exception as e:
                raise ValueError(f"error in conversion from {cls.policy_reference} to {dtype}: {e}")
        else:
            raise ValueError(f"conversion from {cls.policy_reference} to {dtype} not permitted")

        # validate conversion is correct format for dtype
        try:
            dtype.validate(output)
        except Exception as e:
            raise ValueError(f"converted data does not validate as {dtype}: {e}")
        return output
    
    @classmethod
    def _convert(cls, value, dtype):
        raise NotImplementedError(f"type conversions not yet implemented for data type {cls.policy_reference} to {dtype}")

class ImageInt(BasePolicy):
    policy_reference = DataPolicy.ImageInt
    description = "Describes multi-dimensional arrays for images as integers in the range 0 - 255 (inclusive)"
    type = np.uint8
    format = "image"
    min_value = 0
    max_value = 255
    permitted_conversions = [DataPolicy.ImageFloat]
    colour = "#0055d4"
    id = "8-bit image (integer)"

    @classmethod
    def _convert(cls, value, dtype):
        if dtype == DataPolicy.ImageFloat:
            return dtype.type(value/255).copy()
        elif dtype == DataPolicy.ImageBinary:
            return dtype.type(np.round((value/255))).copy()
        elif dtype == DataPolicy.ImageInt and dtype == cls.policy_reference:
            return value.copy()
        else:
            raise TypeError(f"ImageInt cannot be converted to type {dtype}")

class ImageFloat(BasePolicy):
    policy_reference = DataPolicy.ImageFloat
    description = "Data type to hold multi-dimensional arrays for images as floats in the range 0 - 1 (inclusive)"
    type = np.float64
    format = "image"
    min_value = 0.0
    max_value = 1.0
    permitted_conversions = [DataPolicy.ImageInt]
    colour = "#0055d4"
    id = "8-bit image (float)"
    @classmethod
    def _convert(cls, value, dtype):
        if dtype == DataPolicy.ImageInt:
            return dtype.type(np.round(value * 255)).copy()
        elif dtype == DataPolicy.ImageBinary:
            return dtype.type(np.round(value)).copy()
        elif dtype == DataPolicy.ImageFloat:
            return value.copy()
        else:
            raise TypeError(f"ImageFloat cannot be converted to type {dtype}")

class ImageBinary(BasePolicy):
    policy_reference = DataPolicy.ImageBinary
    description = "Data type to hold multi-dimensional arrays for images as either 1 or 0"
    type = np.uint8
    format = "image"
    min_value = 0
    max_value = 1
    warned_conversions = [DataPolicy.ImageInt, DataPolicy.ImageFloat]
    permitted_conversions = [DataPolicy.ImageSegmented]
    colour = "#6f8a91"
    id = "binary image"
    default_lut_id = "binary"

    @classmethod
    def _convert(cls, value, dtype):
        if dtype == DataPolicy.ImageFloat:
            return dtype.type(value*255).copy()
        elif dtype == DataPolicy.ImageInt:
            return dtype.type(value*255).copy()
        elif dtype == DataPolicy.ImageBinary:
            return value.copy()
        else:
            raise TypeError(f"ImageBinary cannot be converted to type {dtype}")

class ImageSegmented(BasePolicy):
    policy_reference = DataPolicy.ImageSegmented
    description = "Data type to hold multi-dimensional arrays for segmented images as integer values"
    type = np.uint8
    format = "image"
    min_value = 0
    max_value = 255
    warned_conversions = [DataPolicy.ImageInt, DataPolicy.ImageFloat]
    colour = "#6f8a91"
    id = "segmented image image"
    default_lut_id = "segmented"

    @classmethod
    def _convert(cls, value, dtype):
        if dtype == DataPolicy.ImageFloat:
            return dtype.type(value*255).copy()
        elif dtype == DataPolicy.ImageInt:
            return dtype.type(value*255).copy()
        elif dtype == DataPolicy.ImageSegmented:
            return value.copy()
        else:
            raise TypeError(f"ImageSegmented cannot be converted to type {dtype}")
        
class ValueInt(BasePolicy):
    policy_reference = DataPolicy.ValueInt
    description = "Data type to hold single variables as integers"
    format = "value"
    type = np.int64
    permitted_conversions = [DataPolicy.ValueFloat]
    colour = "#8800aa"
    id = "integer value"

    @classmethod
    def _convert(cls, value, dtype):
        if dtype == DataPolicy.ValueFloat:
            return dtype.type(value).copy()
        elif dtype == DataPolicy.ValueInt:
            return dtype.type(value).copy()
        else:
            raise TypeError(f"ValueInt cannot be converted to type {dtype}")

class ValueFloat(BasePolicy):
    policy_reference = DataPolicy.ValueFloat
    description = "Data type to hold single variables as floats"
    type = np.float64
    format = "value"
    permitted_conversions = [DataPolicy.ValueInt]
    colour = "#8800aa"
    id = "float value"
    @classmethod
    def _convert(cls, value, dtype):
        if dtype == DataPolicy.ValueInt:
            return dtype.type(np.round(value)).copy()
        elif dtype == DataPolicy.ValueFloat:
            return dtype.type(value).copy()
        else:
            raise TypeError(f"ValueFloat cannot be converted to type {dtype}")

class ArrayInt(BasePolicy):
    policy_reference = DataPolicy.ArrayInt
    description = "Data type to hold variables lists as ints"
    type = np.int64
    format = "array"
    permitted_conversions = [DataPolicy.ArrayFloat]
    colour = "#44aa00"
    id = "integer array"

    @classmethod
    def _convert(cls, value, dtype):
        if dtype == DataPolicy.ArrayFloat:
            return dtype.type(value).copy()
        elif dtype == DataPolicy.ArrayInt:
            return value.copy()
        else:
            raise TypeError(f"ArrayInt cannot be converted to type {dtype}")

class ArrayFloat(BasePolicy):
    policy_reference = DataPolicy.ArrayFloat
    description = "Data type to hold variables lists as floats"
    type = np.float64
    format = "array"
    permitted_conversions = [DataPolicy.ArrayInt]
    colour = "#44aa00"
    id = "float array"
    @classmethod
    def _convert(cls, value, dtype):
        if dtype == DataPolicy.ArrayInt:
            return dtype.type(np.round(value)).copy()
        elif dtype == DataPolicy.ArrayFloat:
            return value.copy()
        else:
            raise TypeError(f"ArrayFloat cannot be converted to type {dtype}")

class ValueString(BasePolicy):
    policy_reference = DataPolicy.ValueString
    description = "Data type to hold variables lists as floats"
    type = str
    format = "value"
    colour = "#d4aa00"
    id = "string"

