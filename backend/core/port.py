from core.metadata import ImageMetadata, ParameterMetadata
from core.data_checks import check_image_shape
  
class Port:
    """
    The port class acts as a buffer between a Node and an ImageOperation. 
    Its role is to hold metadata requirements of the ImageOperation and cache input or output data.
    """
    def __init__(self, port_id, port_name, node_id, metadata, is_input, data = None):
        self.port_id = port_id                          # own ID value, set during instatiation
        self.node_id = node_id                          # Nodes identifier, set during instantiation
        self.port_name = port_name                      # Port name, set during instantiation, used for UI
        self.metadata = metadata
        self.data = data
        self.is_input = is_input

    @property
    def port_id(self):
        return self._port_id

    @port_id.setter
    def port_id(self, id):
        # check that port_id exists
        if not id:
            raise ValueError(f"port_id required for port instantiation")
        self._port_id = id

    @property
    def node_id(self):
        return self._node_id

    @node_id.setter
    def node_id(self, id):
        # check that node_id exists
        if not id:
            raise ValueError(f"node_id required for port instantiation")
        self._node_id = id

    @property
    def is_input(self):
        return self._is_input

    @is_input.setter
    def is_input(self, flag):
        # check that flag is boolean
        if flag is None:
            raise ValueError(f"is_input flag not set for port '{self.port_id}'")
        if not isinstance(flag, bool):
            raise TypeError(f"is_input flag expected boolean, got {type(flag)}")
        self._is_input = flag

    @property
    def metadata(self):
        return self._metadata

    @metadata.setter
    def metadata(self, meta):
        # check that metadata is set as valid class (ImageMetadata or ParameterMetadata)
        # Metadata class checks its own arguements are valid.
        if not isinstance(meta, ImageMetadata) and not isinstance(meta, ParameterMetadata):
            raise TypeError(f"meta data expected as ImageMetadata or ParameterMetadata class for {self.port_id}, got: {type(meta)}")
        self._metadata = meta

    @property
    def data(self):
        return self._data

    @data.setter
    def data(self, value):
        if value is not None:
            # check value passes validation for data_policy defined in metadata
            try: 
                self.metadata.data_policy.validate(value)
            except Exception as e:
                raise TypeError(f"port '{self.node_id}.{self._port_id}' set to value that does not pass validation as {self.metadata.data_policy.policy_reference}: {e}")
            if isinstance(self.metadata, ImageMetadata):
                # check image matches shape constraints for metadata
                try: 
                    check_image_shape(data=value, metadata=self.metadata, identifier=".".join([self.node_id,self.port_id]))
                except Exception as e:
                    raise ValueError(f"port '{self.node_id}.{self._port_id}' set to image that does not match metadata shape constraints: {e}")

        self._data = value