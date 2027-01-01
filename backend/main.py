from core.image_operation_directory import ImageOperationDirectory
from core.workflow import WorkFlow
from core.frontend_operations import FrontendTypeDescription, create_frontend_node_description, create_image
from core.constants import DataPolicy, log_file
from core.metadata import ParameterMetadata
from core.node import Node
from core.connection import Connection
from fastapi import FastAPI, Request, BackgroundTasks, Depends
from fastapi.responses import StreamingResponse
from core.error_handling import log, GraphError, ExportError
from PIL import Image
from core.shape import transpose, Shape
import io
import base64
import copy
import uvicorn
import os
import asyncio
import json

# set up logger
logger = []

# check for log file and clear or create
if os.path.exists(log_file):
    with open(log_file, "r+") as f:
        f.seek(0)
        f.truncate()
else:
    with open(log_file, 'w') as f:
        pass

# set up image operation directory
image_operation_directory = ImageOperationDirectory(logger=logger)

# import ImageOperations
image_operation_directory.import_operations_dict()

# set up workflow
workflow = WorkFlow(image_operation_directory=image_operation_directory, 
                    logger=logger)

# get data from all ImageOperations in format to present to frontend
# note - In the API, a permitted/warned conversion is an attribute of a policy that defines what it can be converted into
# in node_program_editor in the UI, compatibleWith is an attribute of a type that defines what can be converted into it
# therefore, to get compatibleWith for a policy "x", need to loop through other policies
# and find ones that have "x" in permitted/warned conversion
all_data_types = []
for policy in DataPolicy.policies():
    compatibleWith = []
    for source_policy in DataPolicy.policies():
        if policy in source_policy.permitted_conversions or policy in source_policy.warned_conversions:
            compatibleWith.append(source_policy.name)
    all_data_types.append(FrontendTypeDescription(
        name=policy.target_class.__name__,
        color=policy.colour,
        compatibleWith=compatibleWith
    )) 

# get data about all types to present to frontend
types_dict = {}
for item in all_data_types:
    types_dict[item.name] = item.__dict__

# set up map to hold canvas locked status
locked_canvas_map = {}

# set up FastAPI
app = FastAPI()
# set up SSE error queue
update_response_queue = asyncio.Queue()
main_loop = None

# set up aysncio lock to debounce repeated update_graph calls and update_pending to make sure the last update_graph call isn't blocked by a lock
update_graph_lock = asyncio.Lock()
update_graph_pending = False

# get_workflow function to return workflow for overriding durign unit testing
def get_workflow() -> WorkFlow:
    return workflow

def get_locked_canvas_map():
    return locked_canvas_map
# get data from all ImageOperations in format to present to frontend
all_image_operations = []
for id, ImageOperation in image_operation_directory.image_operation_list.items():
    try:
        all_image_operations.append(create_frontend_node_description(ImageOperation))
    except Exception as e:
        log(logger, Exception, f"failed to generate ImageOperation description for frontend for '{id}: {e}", "main","","")

    
@app.get("/check_ready")
async def check_ready():
    # sets up SSE queue for error messages
    global main_loop
    if main_loop is None:
        main_loop = asyncio.get_running_loop()
    return {"status": "ready"}

@app.get("/operations")
async def get_operations():
    operations_dict = {}
    for image_operation in all_image_operations:
        operations_dict[image_operation.name] = image_operation.__dict__
    return operations_dict

@app.get("/types")
async def get_types():
    types_dict = {}
    for item in all_data_types:
        types_dict[item.name] = item.__dict__
    return types_dict

# where a change results in update_graph being called, return all nodes that might be affected by that change
@app.post("/new_node")
async def get_new_node(request: Request, 
                       background_tasks: BackgroundTasks,
                       wf: WorkFlow = Depends(get_workflow)):

    # get data
    data = await request.json()
    image_operation_id = data.get('image_operation')
    id = data.get('id')

    # get log length
    log_length = len(wf.workflow_logger)

    # add node
    wf.add_node(image_operation_id, id)

    # get any new error messages
    error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]

    # check node added
    if id in wf.nodes.keys() and wf.nodes[id].image_operation.id == image_operation_id:
        try:
            background_tasks.add_task(update_graph_locker, wf)
        except Exception as e:
            print(f"failed to create background task: {e}")
        output = {"status": "completed",
               "downstream_nodes": wf.get_downstream_nodes(id)}

        # if there's an alert associated with the node, pass it to the UI
        if wf.image_operation_directory.image_operation_list[wf.nodes[id].image_operation.id].alerts:
            output["warning"] = wf.image_operation_directory.image_operation_list[wf.nodes[id].image_operation.id].alerts
        return output
    else:
        return{"status": "failed", "node": id, "error": error_list}

@app.post("/remove")
async def get_remove(request: Request,
                     wf: WorkFlow = Depends(get_workflow)):

    # get data
    data = await request.json()
    nodes = data.get('nodes')
    edges = data.get('edges')

    # get log length
    log_length = len(wf.workflow_logger)

    # remove
    output = wf.remove(node_ids=nodes, connection_ids=[".".join(["connection",str(connection)]) for connection in edges])

    # get any new error messages   
    error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]

    if output:
        return{"status": "completed"}
    else:
        return{"status": "failed", "error": error_list}

@app.post("/clear")
async def get_clear(request: Request,
                     wf: WorkFlow = Depends(get_workflow)):
    
    data = await request.json()
    global locked_canvas_map
    # sets force_fail for unit testing
    force_fail = True if data == "force_fail" else False
    log_length = len(wf.workflow_logger)

    # get snapshot in case of failure
    snapshot = {
        "nodes": copy.copy(wf.nodes),
        "connections": copy.copy(wf.connections),
        "lock_map": copy.copy(locked_canvas_map),
        "max_id": copy.copy(wf.max_id)
        }
    
    # clear nodes
    try:
        wf.nodes = {}
    except Exception as e:
        log(wf.workflow_logger,GraphError,f"error clearing graph nodes:{e}","main.py","get_clear","")

    # clear connections
    try:
        wf.connections = {}
    except Exception as e:
        log(wf.workflow_logger,GraphError,f"error clearing graph connections:{e}","main.py","get_clear","")

    # clear lock_map
    
    try:
        locked_canvas_map = {}
    except Exception as e:
        log(wf.workflow_logger,GraphError,f"error clearing graph locked_canvas_map:{e}","main.py","get_clear","")

    # reset wf ids
    try:
        wf.max_id = 0
    except Exception as e:
        log(wf.workflow_logger,GraphError,f"error resetting graph max_id:{e}","main.py","get_clear","")

    error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]

    # if any errors, or anything not cleared, revert and return failed
    if error_list or force_fail or wf.nodes != {} or wf.connections != {} or wf.max_id != 0 or locked_canvas_map != {}:
        # revert to snapshot
        wf.nodes = snapshot["nodes"]
        wf.connections = snapshot["connections"]
        locked_canvas_map = snapshot["lock_map"]
        wf.max_id = snapshot["max_id"]

        # return error
        return{"status": "failed", "error": error_list}
    else:
        return{"status": "completed"}

@app.post("/load")
async def get_load(request: Request,
                   background_tasks: BackgroundTasks,
                   wf: WorkFlow = Depends(get_workflow)):
    global locked_canvas_map
    
    # gets data from request
    data = await request.json()
    nodes = data.get("nodes")
    edges = data.get("edges")

    # sets force_fail for unit testing
    force_fail = True if data.get("force_fail") else False

    log_length = len(wf.workflow_logger)

    # get snapshot in case of failure
    snapshot = {
        "nodes": copy.copy(wf.nodes),
        "connections": copy.copy(wf.connections),
        "lock_map": copy.copy(locked_canvas_map),
        "max_id": copy.copy(wf.max_id)
        }

    # clear nodes dictionary
    wf.nodes = {}
    # adds new nodes
    for node in nodes:
        # create node
        wf.add_node(image_operation_id=node["type"],id=node["id"])

        # get node parameter values as dictionary
        parameters = {}
        for key, value in node["params"].items():
            parameters[key] = value

        # set node input parameter values
        wf.edit_node(node["id"], parameters)

    # clear connections dictionary
    wf.connections = {}

    # add connection to dictionary
    for connection in edges:
        new_connection_id = ".".join(["connection", str(connection["id"])])
        wf.add_connection(source_port=wf.nodes[connection["source"]["node"]].output_ports[connection["source"]["port"]],
                            target_port=wf.nodes[connection["target"]["node"]].input_ports[connection["target"]["port"]],
                            id=new_connection_id)

    wf.max_id = len(wf.nodes) + len(wf.connections)

    locked_canvas_map = {}
    
    error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]

    # if any errors, or anything not cleared, revert and return failed
    if error_list or force_fail:
        # revert to snapshot
        wf.nodes = snapshot["nodes"]
        wf.connections = snapshot["connections"]
        locked_canvas_map = snapshot["lock_map"]
        wf.max_id = snapshot["max_id"]

        # return error
        return{"status": "failed", "error": error_list}
    else:
        # update graph
        try:
            background_tasks.add_task(update_graph_locker, wf)
        except Exception as e:
            print(f"failed to create background task: {e}")
        return{"status": "completed"}
    
# get data for adding a connection
@app.post("/add_connection")
async def get_add_connection(request: Request, 
                             background_tasks: BackgroundTasks, 
                             wf: WorkFlow = Depends(get_workflow)):

    # get data
    data = await request.json()
    id = data.get('id')
    source_node = data.get('source_node')
    source_port = data.get('source_port')
    target_node = data.get('target_node')
    target_port = data.get('target_port')

    # get log length
    log_length = len(wf.workflow_logger)

    new_connection_id = ".".join(["connection", str(id)])
    wf.add_connection(source_port=wf.nodes[source_node].output_ports[source_port],
                            target_port=wf.nodes[target_node].input_ports[target_port],
                            id=new_connection_id)

    # get any new error messages   
    error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]

    if new_connection_id in wf.connections.keys():
        try:
            background_tasks.add_task(update_graph_locker, wf)
        except Exception as e:
            print(f"failed to create background task: {e}")

        output = {"status": "completed", "downstream_nodes": wf.get_downstream_nodes(source_node)}

        # check if a data conversion warning is required
        if wf.connections[new_connection_id].target_port.metadata.data_policy in wf.connections[new_connection_id].source_port.metadata.data_policy.warned_conversions:
            output["warning"] = f"{wf.connections[new_connection_id].source_port.metadata.data_policy.id.capitalize()} has been converted to {wf.connections[new_connection_id].target_port.metadata.data_policy.id}. This conversion is permitted but may affect the properties of the data."
        
        return output
    else:
        return{"status": "failed", "error": error_list}

@app.post("/set_params")
async def get_set_params(request: Request, 
                         background_tasks: BackgroundTasks,
                         wf: WorkFlow = Depends(get_workflow)):

    # get data
    data = await request.json()
    node_id = data.get('node_id')
    values = data.get('values')

    # get log length
    log_length = len(wf.workflow_logger)

    # edit node
    wf.edit_node(node_id, values)

    # validates that port that should have been changed has a value matching what it should have been changed to
    validated = True
    for key, value in values.items():
        try:
            if wf.nodes[node_id].input_ports[key].data != wf.nodes[node_id].input_ports[key].metadata.data_policy.dtype(value): 
                validated = False
        except Exception as e:
            validated = False
            log(logger,GraphError,f"error updating node parameter: {e}","main.py","get_set_params",".".join([node_id]))

    error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
    if validated:
        try:
            background_tasks.add_task(update_graph_locker, wf)
        except Exception as e:
            print(f"failed to create background task: {e}")
        return{"status": "completed", "node": node_id, "downstream_nodes": wf.get_downstream_nodes(node_id)}
    else:
        return{"status": "failed", "node": node_id, "error": error_list}
        
@app.post("/image")
async def get_image(request: Request,
                    wf: WorkFlow = Depends(get_workflow),
                    lock_map: dict = Depends(get_locked_canvas_map)):
    try:
        # get data
        data = await request.json()
        node_id = data.get('node')
        port_id = data.get('port')
        z = data.get('z')
        c = data.get('c')
        zoom = data.get('zoom')
        centre_x = data.get('centre_x')
        centre_y = data.get('centre_y')
        canvas_x = data.get('canvas_x')
        canvas_y = data.get('canvas_y')
        canvas_id = data.get('canvas_id')
        overlay_flag = data.get('overlay')
        overlay_node_id = data.get('overlay_node_id')
        overlay_port_id = data.get('overlay_port_id')

        # get log length
        log_length = len(wf.workflow_logger)
        status = "completed"
        locked = False

        # check valid inputs
        if node_id not in wf.nodes.keys():
            log(wf.workflow_logger,ExportError,f"error creating image: invalid node_id","main.py","get_image",node_id)
            error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
            return {"status": "failed", "error":error_list}
        elif port_id not in wf.nodes[node_id].output_ports.keys():
            log(wf.workflow_logger,ExportError,f"error creating image: invalid port_id","main.py","get_image",".".join([node_id,port_id]))
            error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
            return {"status": "failed", "error":error_list}
        elif overlay_flag and overlay_node_id not in wf.nodes.keys():
            log(wf.workflow_logger,ExportError,f"overlay not added: invalid node_id","main.py","get_image",overlay_node_id)
            overlay_flag = False
            status = "overlay_failed"
        elif overlay_flag and overlay_port_id not in wf.nodes[overlay_node_id].output_ports.keys():
            log(wf.workflow_logger,ExportError,f"overlay not added: invalid port_id","main.py","get_image",".".join([overlay_node_id,overlay_port_id]))
            overlay_flag = False
            status = "overlay_failed"

        """get image data"""
        # check if the canvas with canvas_id is currently locked, if so, used saved data
        if canvas_id in lock_map.keys():
            locked = True
            image_metadata = lock_map[canvas_id]["metadata"]
            image_data = lock_map[canvas_id]["data"]
            if lock_map[canvas_id]["overlay_flag"]:
                overlay_metadata = lock_map[canvas_id]["overlay_metadata"]
                overlay_data = lock_map[canvas_id]["overlay_data"]

        # otherwise, use node_id.port_id and (if overlay_flag is true) overlay_node_id.overlay_port_id data
        else:
            image_port = wf.nodes[node_id].output_ports[port_id]
            image_metadata = image_port.metadata
            image_data = image_port.data
            if overlay_flag:
                overlay_port = wf.nodes[overlay_node_id].output_ports[overlay_port_id]
                overlay_metadata = overlay_port.metadata
                overlay_data = overlay_port.data

        """ transpose and convert data to correct shape/type"""
        # transpose data to CZYX and convert to ImageInt
        try:
            image = image_metadata.data_policy.to(
                value=transpose(image_data, image_metadata.image_map, Shape(c=0, z=1, y=2, x=3)),
                data_policy=DataPolicy.ImageInt)
        except Exception as e:
            status = "failed"
            log(wf.workflow_logger,ExportError,f"error converting image: {e}","main.py","get_image",".".join([node_id,port_id]))
            error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
            return {"status": status, "error":error_list}
        
        if (overlay_flag and not locked) or (locked and lock_map[canvas_id]["overlay_flag"]):
            # check overlay is a segmented image
            if (overlay_metadata.data_policy not in [DataPolicy.ImageSegmented, DataPolicy.ImageBinary]):
                overlay_flag = False
                log(wf.workflow_logger,ExportError,f"error creating overlay: overlay image not binary or segmented","main.py","get_image",".".join([overlay_node_id,overlay_port_id]))
                status = "overlay_failed"

            # convert whatever data type data is held in to ImageInt for create_overlay
            if status != "overlay_failed":
                try:
                    overlay_data = transpose(overlay_data, overlay_metadata.image_map, Shape(c=0, z=1, y=2, x=3))
                except Exception as e:
                    overlay_flag = None
                    status = "overlay_failed"
                    log(wf.workflow_logger,ExportError,f"error converting overlay: {e}","main.py","get_image",".".join([overlay_node_id,overlay_port_id]))
        else:
            overlay_data = None

        """generate image"""
        try:
            return_image, image_size, overlay_error_status = create_image(input_image=image,
                                                                            overlay_image = overlay_data,
                                                                            overlay_lut = "Red",
                                                                            z = z,
                                                                            #c = c,
                                                                            luts_input=image_metadata.data_policy.default_lut_id,
                                                                            centre_x=centre_x,
                                                                            centre_y=centre_y,
                                                                            zoom=zoom,
                                                                            canvas_x=canvas_x,
                                                                            canvas_y=canvas_y)
        except Exception as e:
            status = "failed"
            log(wf.workflow_logger,ExportError,f"error creating image: {e}","main.py","get_image",".".join([node_id,port_id]))
            error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
            return {"status": status, "error":error_list}

        # if an overlay_error_status was returned, log it
        if overlay_error_status != "":
            status = "overlay_failed"
            log(wf.workflow_logger,ExportError,f"error adding overlay: {overlay_error_status}","main.py","get_image",".".join([overlay_node_id,overlay_port_id]))
        

        error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
        return {"status":status,
                "z_max": image_size["z"], 
                "c_max": image_size["c"], 
                "y_max": image_size["y"],
                "x_max": image_size["x"],
                "error": error_list,
                "image_bytes": convert_image_for_return(return_image)}
    except Exception as e:
        log(wf.workflow_logger,ExportError,f"Uncaught error creating image: {e}","main.py","get_image","")
        error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
        return {"status": "failed", "error":error_list}

def convert_image_for_return(image):
    img = Image.fromarray(image)
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    base64_str = base64.b64encode(buffer.getvalue()).decode("utf-8")

    return base64_str

@app.post("/data")
async def get_data(request: Request,
                    wf: WorkFlow = Depends(get_workflow)):

        data = await request.json()
        node_id = data.get('node')
        port_id = data.get('port')

        # get log length
        log_length = len(wf.workflow_logger)

        # check required inputs present
        if not node_id or not port_id:
            log(wf.workflow_logger,ExportError,f"error getting data: missing port or node id","main.py","get_data","")
            error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
            return {"status": "failed", "error":error_list}
        
        # check valid inputs (node and port both dictionary keys, point to a Parameter output)
        elif node_id not in wf.nodes.keys():
            log(wf.workflow_logger,ExportError,f"error getting data: invalid node_id","main.py","get_data",node_id)
            error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
            return {"status": "failed", "error":error_list}
        elif port_id not in wf.nodes[node_id].output_ports.keys():
            log(wf.workflow_logger,ExportError,f"error getting data: invalid port_id","main.py","get_data",".".join([node_id,port_id]))
            error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
            return {"status": "failed", "error":error_list}
        elif not isinstance(wf.nodes[node_id].output_ports[port_id].metadata, ParameterMetadata):
            log(wf.workflow_logger,ExportError,f"error getting data: port does not have a data output","main.py","get_data",".".join([node_id,port_id]))
            error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
            return {"status": "failed", "error":error_list}

        data_policy = wf.nodes[node_id].output_ports[port_id].metadata.data_policy
        # get output data:
        try:
            # if data described by DataPolicy.DataFrame, its a pandas DataFrame so convert to_json
            if data_policy.format == "dataframe":
                output_data = wf.nodes[node_id].output_ports[port_id].data.to_csv()
            # if datas described by a 'value' format data policy,
            # return data as DataFrame with column heading of port_id with 'parameter.' removed
            elif data_policy.format == "value":
                output_data = DataPolicy.DataFrame.dcontainer({port_id[10:]:[wf.nodes[node_id].output_ports[port_id].data]}).to_csv()
            # otherwise, its an unexpected dtype so return error
            else:
                log(wf.workflow_logger,ExportError,f"error getting data: data described by unexpected data policy","main.py","get_data",".".join([node_id,port_id]))
                error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
                return {"status": "failed", "error":error_list}
        except Exception as e:
            log(wf.workflow_logger,ExportError,f"error getting data: can't fetch data from port: {e}","main.py","get_data",".".join([node_id,port_id]))
            error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
            return {"status": "failed", "error":error_list}

        error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
        return {"status": "completed", "data": output_data, "error": error_list}

@app.post("/lock_image")
async def get_lock_image(request: Request,
                         wf: WorkFlow = Depends(get_workflow),
                         lock_map: dict = Depends(get_locked_canvas_map)):

    status = ""

    # get data
    data = await request.json()
    node_id = data.get('node_id')
    port_id = data.get('port_id')
    is_locked = data.get('is_locked')
    canvas_id = data.get('canvas_id')
    overlay_flag = data.get('overlay')
    overlay_node_id = data.get('overlay_node_id')
    overlay_port_id = data.get('overlay_port_id')

    # get log length
    log_length = len(wf.workflow_logger)

    # if missing data
    if not isinstance(canvas_id, str):
        log(wf.workflow_logger,ExportError,f"get_lock_image failed: no canvas_id","main.py","get_lock_image")
        status = "failed"
    elif not isinstance(node_id, str):
        log(wf.workflow_logger,ExportError,f"get_lock_image failed: no node_id","main.py","get_lock_image",canvas_id)
        status = "failed"
    elif not isinstance(port_id, str):
        log(wf.workflow_logger,ExportError,f"get_lock_image failed: no port_id","main.py","get_lock_image",".".join([canvas_id,node_id]))
        status = "failed"
    elif overlay_flag and (not isinstance(overlay_node_id, str) or not isinstance(overlay_port_id,str)):
        log(wf.workflow_logger,ExportError,f"get_lock_image failed: missing overlay_port_id or overlay_node_id","get_lock_image",canvas_id)
        status = "failed"
    elif node_id not in wf.nodes.keys():
        log(wf.workflow_logger,ExportError,f"get_lock_image failed: unrecognised node_id '{node_id}'","get_lock_image",canvas_id)
        status = "failed"
    elif port_id not in wf.nodes[node_id].output_ports.keys():
        log(wf.workflow_logger,ExportError,f"get_lock_image failed: unrecognised port_id '{port_id}'","get_lock_image",canvas_id)
        status = "failed"
    elif overlay_flag and overlay_node_id not in wf.nodes.keys():
        log(wf.workflow_logger,ExportError,f"get_lock_image failed: unrecognised overlay_node_id '{overlay_node_id}'","get_lock_image",canvas_id)
        status = "failed"
    elif overlay_flag and overlay_port_id not in wf.nodes[overlay_node_id].output_ports.keys():
        log(wf.workflow_logger,ExportError,f"get_lock_image failed: unrecognised overlay_port_id '{overlay_port_id}'","get_lock_image",canvas_id)
        status = "failed"
    
 
    # if canvas is being locked
    elif is_locked:
        try:
            # copy data and metadata from node_id.port_id to lock_map
            lock_map[canvas_id] = {"metadata": copy.copy(wf.nodes[node_id].output_ports[port_id].metadata),
                                            "data": copy.copy(wf.nodes[node_id].output_ports[port_id].data)}
            if not overlay_flag:
                lock_map[canvas_id]["overlay_flag"] = False
                error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
                return {"status": "completed", "error": error_list}
        except Exception as e:
            status = "failed"
            log(wf.workflow_logger,ExportError,f"error locking canvas: {e}","main.py","get_lock_image",".".join([canvas_id,node_id,port_id]))

        if overlay_flag and status != "failed":
            try:
            # copy data and metadata from overlay_node_id.overlay_port_id to lock_map
                lock_map[canvas_id]["overlay_flag"] = True
                lock_map[canvas_id]["overlay_metadata"] = copy.copy(wf.nodes[overlay_node_id].output_ports[overlay_port_id].metadata)
                lock_map[canvas_id]["overlay_data"] = copy.copy(wf.nodes[overlay_node_id].output_ports[overlay_port_id].data)
                error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
                return {"status": "completed", "error": error_list}
            except Exception as e:
                status = "overlay_failed"
                lock_map[canvas_id]["overlay_flag"] = False
                log(logger,ExportError,f"error locking overlay: {e}","main.py","get_lock_image",".".join([canvas_id,node_id,port_id]))

    # if canvas is being unlocked
    else:
        try:
            # delete canvas_id key value pair from lock_map
            if canvas_id in lock_map:
                del lock_map[canvas_id]
            error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
            return {"status": "completed", "error": error_list}
        except Exception as e:
            status = "failed"
            log(logger,ExportError,f"error unlocking canvas: {e}","main.py","get_lock_image",".".join([canvas_id,node_id,port_id]))

    # if its failed, return error
    error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]
    return {"status": status, "error": error_list}

# uses FastAPI StreamingResponse to send error data collected from workflow.update_graph run in background to the UI
@app.get("/update_response")
async def stream_update_response(request: Request):
    async def event_generator():
        while True:
            if await request.is_disconnected():
                break
            try:
                # Wait briefly so the loop periodically checks for disconnects
                response = await asyncio.wait_for(update_response_queue.get(), timeout=0.5)
                if response is None:  # to break the loop in testing
                    break
                yield f"data: {json.dumps(response)}\n\n"
            except asyncio.TimeoutError:
                continue

    return StreamingResponse(event_generator(), media_type="text/event-stream")

# small helper function to make sure update_graph isn't called concurrently, which can result in unexpected errors running ImageOperations
async def update_graph_locker(wf):
    global update_graph_pending

    # if update_graph is currently locked, set update_graph_pending as True but don't actually add an update to the queue
    if update_graph_lock.locked(): 
        update_graph_pending = True

    # if the graph isn't locked
    else:
        async with update_graph_lock:
            while True:
                # set update_graph_pending to false before updating
                update_graph_pending = False 
                await asyncio.to_thread(update_graph, wf)

                # if update_graph_pending is still true (ie, function hasn't been called again while running), break, else continue in loop
                if not update_graph_pending:
                    break

# used in background_tasks to run update_graph while catching error messages and sending to error queue to send to UI
def update_graph(wf):
    # get log length
    log_length = len(wf.workflow_logger)

    updated_nodes = wf.update_graph()

    # get any new error messages
    error_list = [str(item.message).capitalize() for item in wf.workflow_logger[log_length:]]

    if main_loop is not None:
        pass
        # if error list exists and main SSI loop exists, push error_list to queue if it exists, else push completed and updated nodes
        main_loop.call_soon_threadsafe(update_response_queue.put_nowait, 
                                    {"status": "failed", "errors": error_list, "downstream_nodes": updated_nodes} if error_list 
                                    else {"status": "completed", "downstream_nodes": updated_nodes})

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000, log_config=None)