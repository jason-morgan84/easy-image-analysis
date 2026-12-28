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


