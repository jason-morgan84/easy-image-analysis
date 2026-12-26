from core.metadata import ImageMetadata, ParameterMetadata
from core.shape import Shape
from core.constants import DataPolicy
import numpy as np
"""
Includes functions for checking data and metadata at various points in the workflow:
    - check_metadata: checks that metadata is a dictionary with values of either ImageMetadata or ParameteMetadata types
    - check_data_dictionaries: calls check_metadata, then also checks that data is a dictionary that have associated metadata with a matching key
    - check_data: calls check_data_dictionarys, then also checks that data dictionary items match constraints of metadata
"""

# checks metadata dictionaries are dictionaries and values are of ImageMetadata or ParameterMetadata types
def check_metadata_dictionary(metadata, metadata_type, identifier):
    if metadata is not None:
        # check dictionary is a dictionary
        if not isinstance(metadata, dict):
            raise TypeError(f"expected metadata '{identifier}' to be dictionary, not {type(metadata)}")
        
        for value in metadata.values():
            # check values are of correct type
            if not isinstance(value, metadata_type):
                raise TypeError(f"for metadata dictionary '{identifier}', expected values of type {metadata_type}, got {type(value)}")


# checks data dictionaries are dictionaries, have associated metadata and match a metadata key
def check_data_dictionary(data, metadata, metadata_type, identifier):
    check_metadata_dictionary(metadata, metadata_type, identifier)
    # if data exists, check its a dictionary
    if data is not None and not isinstance(data, dict):
        raise TypeError(f"expected data '{identifier}' to be dictionary, not {type(data)}") 
    # if data exists, check metadata exists
    if data and not metadata:
        raise ValueError(f"data present with no metadata: '{identifier}'")
    # if metadata exists, check data exists
    if metadata and not data:
        raise ValueError(f"metadata present with no data: '{identifier}'")   
    
    # check key is present in relevant metadata
    for key in data.keys():
        if key not in metadata.keys():
            raise ValueError(f"key present in data dictionary '{identifier}' but not in metadata: '{key}'")

def check_data_dictionary_value(data, metadata, metadata_type, identifier):
    # check data dictionary is in correct format
    check_data_dictionary(data, metadata, metadata_type, identifier)

    # check that a metadata key exists for all data
    for key in data.keys():
        if key not in metadata.keys():
            raise ValueError(f"data present with no metadata: '{identifier}.{key}'")

    if metadata_type == ImageMetadata:
        for key, value in metadata.items():
            try:
                check_data_type(data=data[key], metadata=value, identifier=key)
            except Exception as e:
                raise TypeError(f"data dictionary value for '{identifier}' does not pass data_policy validation:{e}")
            try:
                check_image_shape(data=data[key], metadata=value, identifier=key)
            except Exception as e:
                raise ValueError(f"image shape for '{identifier}' does not match metadata: {e}")

    elif metadata_type == ParameterMetadata:
        for key, value in metadata.items():
            try:
                check_data_type(data=data[key], metadata=value, identifier=key)
            except Exception as e:
                raise TypeError(f"data dictionary value for '{identifier}' does not pass data_policy validation:{e}")
    else:
        raise NotImplementedError(f"data checking not implemented for metadata type {metadata_type}")


def check_data_type(data, metadata, identifier):
    # go through each value in metadata, check that the respective data is of the correct data_policy
    try:
        metadata.data_policy.validate(data)
    except Exception as e:
        raise TypeError(f"unexpected data_policy for '{identifier}': {e}")
       

def check_image_shape(data, metadata, identifier):
    # go through each value in metadata, check that the respective image matches shape constraints
    for dimension in Shape.dimensions:
        if metadata.image_shape_constraints[dimension] != -1:
            if data.shape[metadata.image_map[dimension]] != metadata.image_shape_constraints[dimension]:
                raise ValueError(f"for '{identifier}', expected {dimension}={metadata.image_shape_constraints[dimension]}, got {dimension}={data.shape[metadata.image_map[dimension]]}")


def sample_data(data_policy, shape = None, zero = False):
    if data_policy not in DataPolicy:
        raise TypeError(f"sample_data data_policy must be member of DataPolicy (see constants.py)")
    #dtype_policy = getattr(dtype, "policy_reference", None)
    #if dtype_policy == None or dtype_policy not in DataPolicy.policies():
    #    raise TypeError (f"Expected Image data type (see constants.py) got {dtype}")
    # used for generating sample data sets of given type

        
    if data_policy.dcontainer:
        if shape == None:
            raise TypeError (f"{data_policy.format} data type ({data_policy}) supplied without shape")
        if type(shape) not in [list,tuple]:
            raise TypeError (f"Expected shape as list or tuple, got {type(shape)}")
        if not isinstance(shape[0],(int,np.integer)):
            raise TypeError (f"Shape should be array of integers, not {type(shape[0])}")
        if zero:
            output = data_policy.dtype(np.zeros(shape))
            return output
        else:
            max = 255 if data_policy.max_value == None else data_policy.max_value
            if data_policy == DataPolicy.ImageSegmented: max = 5
            min = 0 if data_policy.min_value == None else data_policy.min_value
            range = max - min
            random_array = np.random.random(size = shape) # gives random array between 0 and 1 of desired shape
            random_array = (random_array * range) + min # gets array between min and max values
            output = data_policy.dtype(random_array)
            return output
    else:
        if zero:
            return data_policy.dtype(0)
        else:
            max = 255 if data_policy.max_value == None else data_policy.max_value
            min = 0 if data_policy.min_value == None else data_policy.min_value
            range = max - min
            output = data_policy.dtype(np.random.random() * range + min)
            return output