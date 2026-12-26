import numpy as np
import math
import pandas
from core.constants import DataPolicy

class BasePolicy:
    """ Create new DataTypes based on this framework.
    Each new DataType must have policy_reference and type set.
    min_value, max_value and is_array can be set based on requirements.
    
    For conversions between classes, permitted_conversions or warned_conversions must be set, then override the default '_convert' function.
    Attempts to convert between classes where type conversions have not been explicitly coded will result in an error message."""

    formats = ["value", "array", "table", "image"]

    policy_reference = None         # reference to this data type in DataType enum in constant.py
    dtype = None                    # default numpy equivalent data_type
    dcontainer = None   
    description = None              # text description of class and what its for
    min_value = None                # minimum allowed value, if defined
    max_value = None                # maximum allowed value, if defined
    format = None
    permitted_conversions = []      # list of other DataType classes this can be converted to automatically
    warned_conversions = []         # list of other DataType classes this can be converted to, with a prompt to user
    default_lut_id = None           # the name of a default LUT for displaying this policy
    id = ""                         # id for UI
    json = None                     # jsonable type for transfer to UI if np datatype

    @classmethod
    def validate(cls, val):
        # if format is an array
        if cls.dcontainer:
            # if input value is not a np array, raise TypeError
            if not isinstance(val, cls.dcontainer):
                raise TypeError(f"expected {cls.dcontainer} for {cls.policy_reference}, got {type(val)}")
            # if input array elements are not of expected type, raise TypeError
            if cls.dtype:
                if val.dtype != cls.dtype:
                    raise TypeError(f"expected {cls.dcontainer} of {cls.dtype} for {cls.policy_reference}, got {val.dtype}")
            # if a max_value is set, raise ValueError if this is exceeded
            if cls.max_value is not None and val.max() > cls.max_value:
                raise ValueError(f"array exceeds maximum value: {cls.policy_reference} has max_value of {cls.max_value}, not {val.max()}") 
            # if a min_value is set, raise ValueError if this is exceeded
            if cls.min_value is not None and val.min() < cls.min_value:
                raise ValueError(f"array below minimum value: {cls.policy_reference} has min_value of {cls.min_value}, not {val.min()}") 
        # if format is a value:
        elif cls.dtype:
            # if value is not of expected type, raise TypeError
            if not isinstance(val, cls.dtype):
                raise TypeError(f"expected data type of {cls.dtype} for {cls.policy_reference}, got {type(val)}")
            # if a max_value is set, raise ValueError if this is exceeded
            if cls.max_value is not None and val > cls.max_value:
                raise ValueError(f"value exceeds maximum value: {cls.policy_reference} has max_value of {cls.max_value}, not {val}") 
            # if a min_value is set, raise ValueError if this is exceeded
            if cls.min_value is not None and val < cls.min_value:
                raise ValueError(f"value below minimum value: {cls.policy_reference} has min_value of {cls.min_value}, not {val}") 
    @classmethod
    def to(cls, value, data_policy):
        # if to is called with no data_policy, return input value
        if data_policy == None:
            return value.copy()
               
        # check value meets definition of self.data_type
        try: 
            cls.validate(value)
        except Exception as e:
            raise ValueError(f"data for conversion from {cls.policy_reference} to {data_policy} does not meet constraints: {e}")

        # check data_policy is permitted type to convert self.data_type to
        cls.permitted_conversions = [] if cls.permitted_conversions == None else cls.permitted_conversions
        cls.warned_conversions = [] if cls.warned_conversions == None else cls.warned_conversions
        if data_policy in cls.permitted_conversions or data_policy in cls.warned_conversions or data_policy == cls.policy_reference:
            # if acceptable data_policy, carry out conversion
            try:
                output = cls._convert(value, data_policy)
            except Exception as e:
                raise ValueError(f"error in conversion from {cls.policy_reference} to {data_policy}: {e}")
        else:
            raise ValueError(f"conversion from {cls.policy_reference} to {data_policy} not permitted")

        # validate conversion is correct format for data_policy
        try:
            data_policy.validate(output)
        except Exception as e:
            raise ValueError(f"converted data does not validate as {data_policy}: {e}")
        return output
    
    @classmethod
    def _convert(cls, value, data_policy):
        raise NotImplementedError(f"type conversions not yet implemented for data type {cls.policy_reference} to {data_policy}")

class ImageInt(BasePolicy):
    policy_reference = DataPolicy.ImageInt
    description = "Describes multi-dimensional arrays for images as integers in the range 0 - 255 (inclusive)"
    dtype = np.uint8
    dcontainer = np.ndarray
    format = "image"
    min_value = 0
    max_value = 255
    permitted_conversions = [DataPolicy.ImageFloat]
    colour = "#0055d4"
    id = "8-bit image (integer)"

    @classmethod
    def _convert(cls, value, data_policy):
        if data_policy == DataPolicy.ImageFloat:
            return data_policy.dtype(value/255).copy()
        elif data_policy == DataPolicy.ImageBinary:
            return data_policy.dtype(np.round((value/255))).copy()
        elif data_policy == DataPolicy.ImageInt and data_policy == cls.policy_reference:
            return value.copy()
        else:
            raise TypeError(f"ImageInt cannot be converted to type {data_policy}")

class ImageFloat(BasePolicy):
    policy_reference = DataPolicy.ImageFloat
    description = "Data type to hold multi-dimensional arrays for images as floats in the range 0 - 1 (inclusive)"
    dtype = np.float64
    dcontainer = np.ndarray
    format = "image"
    min_value = 0.0
    max_value = 1.0
    permitted_conversions = [DataPolicy.ImageInt]
    colour = "#0055d4"
    id = "8-bit image (float)"
    @classmethod
    def _convert(cls, value, data_policy):
        if data_policy == DataPolicy.ImageInt:
            return data_policy.dtype(np.round(value * 255)).copy()
        elif data_policy == DataPolicy.ImageBinary:
            return data_policy.dtype(np.round(value)).copy()
        elif data_policy == DataPolicy.ImageFloat:
            return value.copy()
        else:
            raise TypeError(f"ImageFloat cannot be converted to type {data_policy}")

class ImageBinary(BasePolicy):
    policy_reference = DataPolicy.ImageBinary
    description = "Data type to hold multi-dimensional arrays for images as either 1 or 0"
    dtype = np.uint8
    dcontainer = np.ndarray
    format = "image"
    min_value = 0
    max_value = 1
    warned_conversions = [DataPolicy.ImageInt, DataPolicy.ImageFloat]
    permitted_conversions = [DataPolicy.ImageSegmented]
    colour = "#6f8a91"
    id = "binary image"
    default_lut_id = "Binary"

    @classmethod
    def _convert(cls, value, data_policy):
        if data_policy == DataPolicy.ImageFloat:
            return data_policy.dtype(value*255).copy()
        elif data_policy == DataPolicy.ImageInt:
            return data_policy.dtype(value*255).copy()
        elif data_policy == DataPolicy.ImageBinary:
            return value.copy()
        elif data_policy == DataPolicy.ImageSegmented:
            return value.copy()
        else:
            raise TypeError(f"ImageBinary cannot be converted to type {data_policy}")

class ImageSegmented(BasePolicy):
    policy_reference = DataPolicy.ImageSegmented
    description = "Data type to hold multi-dimensional arrays for segmented images as integer values"
    dtype = np.uint8
    dcontainer = np.ndarray
    format = "image"
    min_value = 0
    max_value = 255
    warned_conversions = [DataPolicy.ImageInt, DataPolicy.ImageFloat]
    colour = "#6f8a91"
    id = "segmented image image"
    default_lut_id = "Segmented"

    @classmethod
    def _convert(cls, value, data_policy):
        if data_policy == DataPolicy.ImageFloat:
            return data_policy.dtype(value/255).copy()
        elif data_policy == DataPolicy.ImageInt:
            return data_policy.dtype(value).copy()
        elif data_policy == DataPolicy.ImageSegmented:
            return value.copy()
        else:
            raise TypeError(f"ImageSegmented cannot be converted to type {data_policy}")
        
class ValueInt(BasePolicy):
    policy_reference = DataPolicy.ValueInt
    description = "Data type to hold single variables as integers"
    format = "value"
    json = int
    dtype = np.int64
    permitted_conversions = [DataPolicy.ValueFloat]
    colour = "#8800aa"
    id = "integer value"

    @classmethod
    def _convert(cls, value, data_policy):
        if data_policy == DataPolicy.ValueFloat:
            return data_policy.dtype(value).copy()
        elif data_policy == DataPolicy.ValueInt:
            return data_policy.dtype(value).copy()
        else:
            raise TypeError(f"ValueInt cannot be converted to type {data_policy}")

class ValueFloat(BasePolicy):
    policy_reference = DataPolicy.ValueFloat
    description = "Data type to hold single variables as floats"
    dtype = np.float64
    json = float
    format = "value"
    permitted_conversions = [DataPolicy.ValueInt]
    colour = "#8800aa"
    id = "float value"
    @classmethod
    def _convert(cls, value, data_policy):
        if data_policy == DataPolicy.ValueInt:
            return data_policy.dtype(np.round(value)).copy()
        elif data_policy == DataPolicy.ValueFloat:
            return data_policy.dtype(value).copy()
        else:
            raise TypeError(f"ValueFloat cannot be converted to type {data_policy}")

class ArrayInt(BasePolicy):
    policy_reference = DataPolicy.ArrayInt
    description = "Data type to hold variables lists as ints"
    dtype = np.int64
    json = int
    dcontainer = np.ndarray
    format = "array"
    permitted_conversions = [DataPolicy.ArrayFloat]
    colour = "#44aa00"
    id = "integer array"

    @classmethod
    def _convert(cls, value, data_policy):
        if data_policy == DataPolicy.ArrayFloat:
            return data_policy.dtype(value).copy()
        elif data_policy == DataPolicy.ArrayInt:
            return value.copy()
        else:
            raise TypeError(f"ArrayInt cannot be converted to type {data_policy}")

class ArrayFloat(BasePolicy):
    policy_reference = DataPolicy.ArrayFloat
    description = "Data type to hold variables lists as floats"
    dtype = np.float64
    json = float
    dcontainer = np.ndarray
    format = "array"
    permitted_conversions = [DataPolicy.ArrayInt]
    colour = "#44aa00"
    id = "float array"
    @classmethod
    def _convert(cls, value, data_policy):
        if data_policy == DataPolicy.ArrayInt:
            return data_policy.dtype(np.round(value)).copy()
        elif data_policy == DataPolicy.ArrayFloat:
            return value.copy()
        else:
            raise TypeError(f"ArrayFloat cannot be converted to type {data_policy}")

class ValueString(BasePolicy):
    policy_reference = DataPolicy.ValueString
    description = "Data type to hold strings"
    dtype = str
    format = "value"
    colour = "#d4aa00"
    id = "string"

class ValueBool(BasePolicy):
    policy_reference = DataPolicy.ValueBool
    description = "Data type to hold boolean values"
    dtype = bool
    format = "value"
    colour = "#d4aa00"
    id = "bool"

class Table(BasePolicy):
    policy_reference = DataPolicy.Table
    description = "Pandas DataFrame to hold data tables"
    dcontainer = pandas.DataFrame
    dtype = None
    format = "table"
    colour = "#000000"
    id = "table"
