from core.data_checks import check_data_dictionary_value
from core.metadata import ParameterMetadata, ImageMetadata
from core.shape import Shape, transpose
from core.io_image_operations import LoadImage
from core.constants import DataPolicy, backend_path
import os
import numpy as np
import copy

test_image_location = os.path.join(backend_path, "images")
test_image_output_location = os.path.join(backend_path, "image_operations", "image_operation_test_output")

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
            output = data_policy.dtype(random_array) if data_policy.dtype != np.uint8 else data_policy.dtype(np.round(random_array,0))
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

def generate_test_data(imported_function, randomised_images = True):
    # map of sample data definitions {DataPolicy: {"file": "...", "shape": ...}
    sample_data_definitions = {DataPolicy.ImageFloat: {"function": LoadImage().load_image_float, "file":os.path.join(test_image_location, "test_image_8bit.tif"),"file_shape":"ZCYX","randomised_shape":Shape(c=3,z=5,y=50,x=50)},
                               DataPolicy.ImageInt:{"function": LoadImage().load_image, "file":os.path.join(test_image_location, "test_image_8bit.tif"),"file_shape":"ZCYX","randomised_shape":Shape(c=3,z=5,y=50,x=50)},
                               DataPolicy.ImageBinary:{"function": LoadImage().load_image_binary, "file":os.path.join(test_image_location, "test_image_binary.tif"),"file_shape":"ZYX","randomised_shape":Shape(c=1,z=5,y=50,x=50)},
                               DataPolicy.ImageSegmented:{"function": LoadImage().load_image_segmented,"file":os.path.join(test_image_location, "test_image_binary.tif"),"file_shape":"ZYX","randomised_shape":Shape(c=1,z=5,y=50,x=50)}}
    
    # check if ImageOperation has test_data attribute that defines it as not randomly testable
    # if so, test on defined testing data
    if hasattr(imported_function, "no_random_tests") and imported_function.no_random_tests == True:
        randomised_images = False
    
    """generate sample images"""
    # loop through each input image
    input_images = {}
    for key, value in imported_function.input_image_metadata.items():
        # load input image(s) that matches image_type (binarised or non-binarised) and adjust to image data_policy
        file_location = sample_data_definitions[value.data_policy]["file"]
        file_shape = sample_data_definitions[value.data_policy]["file_shape"]
        import_function = sample_data_definitions[value.data_policy]["function"]
        randomised_shape = sample_data_definitions[value.data_policy]["randomised_shape"] 

        # if randomised_image is true, create image
        if randomised_images:
            image = sample_data(value.data_policy, randomised_shape.to_list())
        # if randomised_image is false, load image
        else:
            image = import_function(file_location, file_shape)

        # get shape dimensions based on loaded image shape and metadata.image_shape_constraints
        # note - LoadImage outputs arrays in dimension order CZYX
        shape = {}        
        for d, dimension in enumerate(Shape.dimensions):
            shape[dimension] = image.shape[d] if value.image_shape_constraints[dimension] == -1 else value.image_shape_constraints[dimension] 

        # ensure image dimensions of correct size and transpose to correct shape
        image = image[0:shape["c"], 0:shape["z"], 0:shape["y"], 0:shape["x"]]
        image = transpose(value=image,
                            current_shape=Shape(c=0,z=1,y=2,x=3),
                            new_shape=value.image_map)

        # add to image dictionary
        input_images[key] = image.copy()

    # then checks input image
    try:
        check_data_dictionary_value(data = input_images,
                                    metadata=imported_function.input_image_metadata,
                                    metadata_type=ImageMetadata,
                                    identifier = "input_image")
    except Exception as e:
        raise RuntimeError(f"error in test image data for function: {e}")

    """generate sample parameters"""
    input_parameters = {}
    if imported_function.input_parameter_metadata is not None:
        # loop through each input parameter
        for key, value in imported_function.input_parameter_metadata.items():
            # if a test value is defined, used that
            if hasattr(imported_function, "test_data") and key in imported_function.test_data.keys():
                input_parameters[key] = copy.copy(imported_function.test_data[key])
            # else if its a user_input and a default value is defined, use that
            elif value.user_input:
                input_parameters[key] = copy.copy(value.data_policy.dtype(value.ui_element_options["default"]))
            # else if its described by a value DataPolicy, try to create a random value
            elif value.data_policy.format == "value":
                try:
                    input_parameters[key] = copy.copy(sample_data(data_policy=value.data_policy))
                except Exception as e:
                    TypeError(f"random data could not be created for parameter '{key}': {e}")
            # otherwise, return error
            else:
                raise ValueError(f"test data could not be created for parameter '{key}'")
        # check if generated input parameters are valid
        try:
            check_data_dictionary_value(data = input_parameters, 
                                        metadata=imported_function.input_parameter_metadata,
                                        metadata_type=ParameterMetadata,
                                        identifier = "input_parameter")
        except Exception as e:
            raise RuntimeError(f"error in test parameter data for function: {e}")

    return {"images": input_images, "parameters": input_parameters}