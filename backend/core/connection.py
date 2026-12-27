from core.error_handling import ConnectionError
from core.constants import DataPolicy
from core.shape import Shape
from core.port import Port

class Connection:
    """Connection is an extremely simple class that exists only to point an output Port from one Node to the input Port of the next.
    It has an input (expected Node class), an output (expected Node class) and an ID (defined by the WorkFlow class on the Connection's instantiation)"""
    
    def __init__(self, connection_id, source_port, target_port, transpose = None, convert = None):
        self.connection_id = connection_id
        self.source_port = source_port
        self.target_port = target_port
        self.transpose = transpose # Shape class member describing any transpositions required on input to produce output
        self.convert = convert # Target DataType member for any conversions required on input to produce output

    @property
    def source_port(self):
        return self._source_port

    @source_port.setter
    def source_port(self, port):
        if not isinstance(port, Port):
            raise ConnectionError(f"port class expected as source for connection {self.connection_id}, not {type(port)}")

        self._source_port = port

    @property
    def target_port(self):
        return self._target_port

    @target_port.setter
    def target_port(self, port):
        if not isinstance(port, Port):
            raise ConnectionError(f"port class expected as target for connection {self.connection_id}, not {type(port)}")

        self._target_port = port

    @property
    def transpose(self):
        return self._transpose

    @transpose.setter
    def transpose(self,shape):
        if shape and not isinstance(shape, Shape):
            raise TypeError(f"shape class expected for transpose, not {type(shape)}")
        self._transpose = shape

    @property
    def convert(self):
        return self._convert

    @convert.setter
    def convert(self, convert_type):
        
        if convert_type and convert_type not in DataPolicy.policies():
            raise TypeError(f"datatype class expected for convert, not {type(convert_type)}")
        self._convert = convert_type