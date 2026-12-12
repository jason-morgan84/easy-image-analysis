import time
import os
from core.constants import backend_path

class LogItem():
    def __init__(self, time, error, message, class_name, function_name, identifier = None):
        self.time = time
        self.error = error
        self.message = message
        self.class_name = class_name
        self.function_name = function_name
        self.identifier = identifier

    def __str__(self):
        message = f"{self.time}: {self.error} in {self.class_name}.{self.function_name}" + \
            (f" (id: {self.identifier})" if self.identifier else "") + \
            self.message
        return message

def log(log, error, message, class_name, function_name, identifier = None):
    new_log_item = LogItem(time.time(),error,message,class_name,function_name,identifier)
    log.append(new_log_item)

    with open(os.path.join(backend_path,"log.txt"), "a") as f:
        f.write(f"\n{new_log_item}")


def warn(message):
    print("\n******WARNING********\n",message)

class ConnectionError(Exception):
    """Exception raised when errors are found in WorkFlow connectivity"""

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)

class ActivationError(Exception):
    """Exception raised when nodes are unable to activate"""

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)

class MissingDataError(Exception):
    """Exception raised when nodes required data is missing"""

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)

class VersionError(Exception):
    """Exception raised when incorrect version ImageOperations are imported"""

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)


class GraphError(Exception):
    """Exception raised when error in updating graph"""

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)

class ExportError(Exception):
    """Exception raised when error saving an image to file"""

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)

class ShapeError(Exception):
    """Exception raised when incompatible image shapes"""

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)