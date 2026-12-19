import numpy as np
from core.constants import DataPolicy
from core.shape import Shape


class ImageMetadata:
    allowed_formats = ["image"]
    def __init__(self, data_policy, image_shape_constraints, image_map):
        self.data_policy = data_policy
        self.image_shape_constraints = image_shape_constraints
        self.image_map = image_map
        self.user_input = False  # always false for ImageMetadata, kept to allow searching for user_input flag in code that handles both ImageMetadata and ParameterMetadata

    @property
    def data_policy(self):
        return self._data_policy
    @data_policy.setter
    def data_policy(self, typ):
        # check that data_policy is a member of DataType.types and that data_policy of "image" format
        if typ not in DataPolicy.policies():
            raise TypeError(f"expected ImageMetadata data_policy from DataPolicy.types: {typ} ")
        if typ.format not in self.allowed_formats:
            raise TypeError(f"expected ImageMetadata data_policy to have format as '{self.allowed_formats}' not '{typ.format}'")
        self._data_policy = typ

    # check that image_shape_constraints is of type Shape
    @property 
    def image_shape_constraints(self):
        return self._image_shape_constraints
    @image_shape_constraints.setter
    def image_shape_constraints(self, shp):
        if not isinstance(shp, Shape):
            raise TypeError(f"expected ImageMetadata image_shape_constraints to be of class Shape, got {type(shp)}")
        self._image_shape_constraints = shp.copy()
        
    # check that image_map is of type Shape
    @property
    def image_map(self):
        return self._image_map
    @image_map.setter
    def image_map(self, map):
        if not isinstance(map, Shape):
            raise TypeError(f"expected ImageMetadata image_map to be of class Shape, got {type(map)}")
        self._image_map = map.copy()


# simple class to hold parameter inputs and outputs
class ParameterMetadata:
    allowed_formats = ["value", "array", "table"]
    def __init__(self, data_policy, user_input = False, ui_element = None, ui_element_options = None):
        self.data_policy = data_policy
        self.user_input = user_input                    # flag for user input - if True, expect parameter via UI not through graph input
        self.ui_element = ui_element                    # definition of UI element required for user input, if relevant
        self.ui_element_options = ui_element_options    # any options associated with that UI element (such as min/max values for sliders, list options for lists)        

    @property
    def data_policy(self):
        return self._data_policy
    @data_policy.setter
    def data_policy(self, typ):
        # check that data_policy is a member of DataType.types and data_policy format is a table, value or array
        if typ not in DataPolicy.policies():
            raise TypeError(f"expected ParameterMetadata data_policy from DataPolicy.types, got: {typ} ")
        if typ.format not in self.allowed_formats:
            raise TypeError(f"expected ParameterMetadata data_policy to have format of '{self.allowed_formats}', not {typ.format}")
        self._data_policy = typ

    @property
    def user_input(self):
        return self._user_input
    @user_input.setter
    def user_input(self, flag):
        # check that flag is boolean
        if not isinstance(flag, bool):
            raise TypeError(f"user_input flag expected to be boolean, not {type(flag)}")
        self._user_input = flag

    @property
    def ui_element(self):
        return self._ui_element
    @ui_element.setter
    def ui_element(self, element):
        # check if user_input flag is set, check ui_element exists
        if self.user_input:
            if element == None:
                raise ValueError(f"defined UI element required where user_input flag is True")
        self._ui_element = element

    @property
    def ui_element_options(self):
        return self._ui_element_options
    @ui_element_options.setter
    def ui_element_options(self, options):
        # check if user_input flag is set, check ui_element exists
        if self.user_input:
            if options == None or "default" not in options.keys():
                raise ValueError(f"ui_element_options missing 'default' dictionary item for user_input")
            else:
                try: 
                    self.data_policy.dtype(options["default"])
                except:
                    raise ValueError(f"ui_element_options default value of incompatible type")
        self._ui_element_options = options