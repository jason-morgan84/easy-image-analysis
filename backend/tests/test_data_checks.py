import pytest
from core.shape import Shape
from core.constants import DataPolicy
from core.generate_test_data import sample_data
from core.data_checks import *
from core.metadata import ImageMetadata, ParameterMetadata

test_image_metadata = ImageMetadata(data_policy=DataPolicy.ImageInt,
                                    image_shape_constraints=Shape(c=-1, z=-1, y=-1, x=-1),
                                    image_map=Shape(c=0, z=1, y=2, x=3))

test_parameter_metadata = ParameterMetadata(data_policy = DataPolicy.ValueInt)

sample_image = sample_data(data_policy=DataPolicy.ImageInt,
                           shape=(1,2,3,4))

sample_image_float = sample_data(data_policy=DataPolicy.ImageFloat,
                           shape=(1,2,3,4))

sample_parameter = DataPolicy.ValueInt.dtype(2)
sample_parameter_float = DataPolicy.ValueFloat.dtype(2)
"""check_metadata"""
# send metadata not as dictionary
@pytest.mark.parametrize("metadata, metadata_type, identifier, message", 
                         [(test_image_metadata,ImageMetadata,"image","expected metadata 'image' to be dictionary"),
                          (test_parameter_metadata,ParameterMetadata,"parameter","expected metadata 'parameter' to be dictionary"),
                         ])
def test_check_metadata_not_dictionary(metadata, metadata_type, identifier, message):
    with pytest.raises(TypeError, match = message):
        check_metadata_dictionary(metadata=metadata, metadata_type=metadata_type, identifier=identifier)



# send metadata as dictionary but not of ImageMetadata/ParameterMetadata classes
@pytest.mark.parametrize("metadata, metadata_type, identifier, message", 
                         [({"input1":"not"},ImageMetadata,"image","for metadata dictionary 'image', expected values of type"),
                          ({"input2": "right"},ParameterMetadata,"parameter","for metadata dictionary 'parameter', expected values of type"),
                         ])
def test_check_metadata_not_dictionary_of_metadata_class(metadata, metadata_type, identifier, message):
    with pytest.raises(TypeError, match = message):
        check_metadata_dictionary(metadata=metadata, metadata_type=metadata_type, identifier=identifier)


"""check_data_dictionaries"""
# data set to function exists
@pytest.mark.parametrize("data, metadata, metadata_type, identifier, message", 
                         [(None,{"input1":test_image_metadata},ImageMetadata,"image","metadata present with no data: 'image'"),
                          (None,{"input2": test_parameter_metadata},ParameterMetadata,"parameter","metadata present with no data: 'parameter'"),
                         ])
def test_check_data_no_data(data, metadata, metadata_type, identifier, message):
    with pytest.raises(ValueError, match = message):
        check_data_dictionary(data=data, metadata=metadata, metadata_type=metadata_type, identifier=identifier)

# data sent to function is a dictionary 
@pytest.mark.parametrize("data, metadata, metadata_type, identifier, message", 
                         [(sample_image,{"input1":test_image_metadata},ImageMetadata,"image","expected data 'image' to be dictionary, not"),
                          (sample_parameter,{"input2": test_parameter_metadata},ParameterMetadata,"parameter","expected data 'parameter' to be dictionary, not"),
                         ])
def test_check_data_dictionaries_not_dictionary(data, metadata, metadata_type, identifier, message):
    with pytest.raises(TypeError, match = message):
        check_data_dictionary(data=data, metadata=metadata, metadata_type=metadata_type, identifier=identifier)

# set data where resepective metadata not present
@pytest.mark.parametrize("data, metadata, metadata_type, identifier, message", 
                         [({"image_input":sample_image},None,ImageMetadata,"image","data present with no metadata: 'image'"),
                          ({"parameter_input":sample_parameter},None,ParameterMetadata,"parameter","data present with no metadata: 'parameter'"),
                         ])
def test_check_data_dictionaries_no_metadata(data, metadata, metadata_type, identifier, message):
    with pytest.raises(ValueError, match = message):
        check_data_dictionary(data=data, metadata=metadata, metadata_type=metadata_type, identifier=identifier)

# set data where the key in data dictionary is not present in the dictionary of metadata
@pytest.mark.parametrize("data, metadata, metadata_type, identifier, message", 
                         [({"image_input":sample_image},{"image":test_image_metadata},ImageMetadata,"image","key present in data dictionary 'image' but not in metadata"),
                          ({"parameter_input":sample_parameter},{"parameter":test_parameter_metadata},ParameterMetadata,"parameter","key present in data dictionary 'parameter' but not in metadata"),
                         ])
def test_check_data_dictionaries_no_matching_metadata(data, metadata, metadata_type, identifier, message):
    with pytest.raises(ValueError, match = message):
        check_data_dictionary(data=data, metadata=metadata, metadata_type=metadata_type, identifier=identifier)

"""check_data"""

"""check_type"""
# set data where the data_policy does not match data_policy defined in metadata
@pytest.mark.parametrize("data, metadata, identifier, message", 
                         [({"image":sample_image_float},{"image":test_image_metadata},"image","unexpected data_policy for"),
                          ({"parameter":sample_parameter_float},{"parameter":test_parameter_metadata},"parameter","unexpected data_policy for"),
                         ])
def test_check_data_type_wrong_type(data, metadata, identifier, message):
    with pytest.raises(TypeError, match = message):
        check_data_type(data=data, metadata=metadata, identifier=identifier)

    with pytest.raises(TypeError, match = message):
        check_data_type(data=data, metadata=metadata, identifier=identifier)

"""check_image_shape"""
# set image where the shape does not match shape defined in metadata
test_image_metadata_shape = ImageMetadata(data_policy=DataPolicy.ImageInt,
                                    image_shape_constraints=Shape(c=4, z=4, y=4, x=4),
                                    image_map=Shape(c=0, z=1, y=2, x=3))

sample_image_shape_c= sample_data(data_policy=DataPolicy.ImageInt,
                           shape=(1,4,4,4))
sample_image_shape_z= sample_data(data_policy=DataPolicy.ImageInt,
                           shape=(4,1,4,4))
sample_image_shape_y= sample_data(data_policy=DataPolicy.ImageInt,
                           shape=(4,4,1,4))
sample_image_shape_x= sample_data(data_policy=DataPolicy.ImageInt,
                           shape=(4,4,4,1))
@pytest.mark.parametrize("data, metadata, metadata_type, identifier, message", 
                         [(sample_image_shape_c,test_image_metadata_shape,ImageMetadata,"imagec","for 'imagec', expected c=4, got c=1"),
                          (sample_image_shape_z,test_image_metadata_shape,ImageMetadata,"imagez","for 'imagez', expected z=4, got z=1"),
                          (sample_image_shape_y,test_image_metadata_shape,ImageMetadata,"imagey","for 'imagey', expected y=4, got y=1"),
                          (sample_image_shape_x,test_image_metadata_shape,ImageMetadata,"imagex","for 'imagex', expected x=4, got x=1"),
                         ])
def test_check_data_image_shape(data, metadata, metadata_type, identifier, message):
    with pytest.raises(ValueError, match = message):
        check_image_shape(data=data, metadata=metadata, identifier=identifier)

 