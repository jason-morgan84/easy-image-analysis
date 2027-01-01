from main import app, get_workflow, get_locked_canvas_map, update_graph
from core.frontend_operations import FrontendNodeDescription
from fastapi.testclient import TestClient
import pytest
from core.workflow import WorkFlow
from core.metadata import ImageMetadata, ParameterMetadata
from core.image_operation_directory import ImageOperationDirectory
from core.data_policies import DataPolicy
from core.generate_test_data import sample_data
import numpy as np
import base64
import io
import copy
import json
from PIL import Image
import main
import asyncio
from httpx import AsyncClient, ASGITransport
import pandas as pd

client = TestClient(app)

def test_get_operations():
    response = client.get("/operations")

    logger = []

    # set up image operation directory
    image_operation_directory = ImageOperationDirectory(logger=logger)

    # import ImageOperations
    image_operation_directory.import_operations_dict()

    # set up workflow
    workflow = WorkFlow(image_operation_directory=image_operation_directory, 
                        logger=logger)
    
    # check 200 status code
    assert response.status_code == 200

    # check response is dictionary
    assert isinstance(response.json(), dict)

    # check response is right length
    assert len(response.json().keys()) == len(image_operation_directory.image_operation_list.keys())

    # check each item in image_operation_list is in 
    for item in image_operation_directory.image_operation_list.values():
        assert item.name in response.json().keys()

def test_get_types():
    response = client.get("/types")
  
    # check 200 status code
    assert response.status_code == 200

    # check response is dictionary
    assert isinstance(response.json(), dict)

    # check response is right length
    assert len(response.json().keys()) == len(DataPolicy.policies())

    # check each item in DataPolicy.policies() is in 
    for item in DataPolicy.policies():
        assert item.name in response.json().keys()

@pytest.fixture
# test workflow for majority of main functions with standard ImageOperations
def test_workflow():
    log = []
    directory = ImageOperationDirectory(logger = log, testing = False)
    directory.import_operations_dict()
    test_wf = WorkFlow(logger = log, image_operation_directory = directory)

    # create the following structure:
    # node0
    #   |
    #   v
    # node1 ------> node2
    #   |             
    #   V             
    # node3         node4 ------> node5
    #   |             |
    #   V             V
    # node6         node7

    test_wf.add_node("select_channel") # node0: node.select_channel.0
    test_wf.add_node("select_channel") # node1: node.select_channel.1
    test_wf.add_node("select_channel") # node2: node.select_channel.2
    test_wf.add_node("select_channel") # node3: node.select_channel.3
    test_wf.add_node("select_channel") # node4: node.select_channel.4
    test_wf.add_node("select_channel") # node5: node.select_channel.5
    test_wf.add_node("select_channel") # node6: node.select_channel.6
    test_wf.add_node("select_channel") # node7: node.select_channel.7
    test_wf.add_node("measure_morphology") # node8: node.measure_morphology.8
    test_wf.add_node("calculate_auto_threshold") # node9: node.calculate_auto_threshold.9

    # connection.10
    test_wf.add_connection(source_port = test_wf.nodes["node.select_channel.0"].output_ports["image.output"],
                            target_port = test_wf.nodes["node.select_channel.1"].input_ports["image.input"])
    # connection.1
    test_wf.add_connection(source_port = test_wf.nodes["node.select_channel.1"].output_ports["image.output"],
                            target_port = test_wf.nodes["node.select_channel.2"].input_ports["image.input"])
    # connection.12
    test_wf.add_connection(source_port = test_wf.nodes["node.select_channel.1"].output_ports["image.output"],
                            target_port = test_wf.nodes["node.select_channel.3"].input_ports["image.input"])
    # connection.13
    #test_wf.add_connection(source_port = test_wf.nodes["node.select_channel.2"].output_ports["image.output"],
                           # target_port = test_wf.nodes["node.select_channel.4"].input_ports["image.input"])
    
    test_wf.add_connection(source_port = test_wf.nodes["node.select_channel.3"].output_ports["image.output"],
                            target_port = test_wf.nodes["node.select_channel.6"].input_ports["image.input"])
    
    test_wf.add_connection(source_port = test_wf.nodes["node.select_channel.4"].output_ports["image.output"],
                            target_port = test_wf.nodes["node.select_channel.5"].input_ports["image.input"])

    test_wf.add_connection(source_port = test_wf.nodes["node.select_channel.4"].output_ports["image.output"],
                            target_port = test_wf.nodes["node.select_channel.7"].input_ports["image.input"])


    app.dependency_overrides[get_workflow] = lambda: test_wf
    yield test_wf
    app.dependency_overrides.clear()

@pytest.fixture
# test workflow for main functions which require testing ImageOperations
def extended_test_workflow():
    log = []
    directory = ImageOperationDirectory(logger = log, testing = True)
    directory.import_operations_dict()
    test_wf = WorkFlow(logger = log, image_operation_directory = directory)

    test_wf.add_node("data_output_value_string") # node0: node.data_output_value_string.0
    test_wf.add_node("data_output_array_int") # node1: node.data_output_array_int.1

    app.dependency_overrides[get_workflow] = lambda: test_wf
    yield test_wf
    app.dependency_overrides.clear()

@pytest.fixture
def test_lockmap():
    lockmap = {}
    app.dependency_overrides[get_locked_canvas_map] = lambda: lockmap
    yield lockmap
    app.dependency_overrides.clear()

def test_get_new_node_valid_node(test_workflow):
    payload = {"id": "new_node", 
               "image_operation": "select_channel"}

    response = client.post("/new_node", json=payload)

    # test it returns a sucessful response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"

    # test that nodes in workflow
    assert "new_node" in test_workflow.nodes.keys()

def test_get_new_node_valid_node_with_warning(test_workflow):
    payload = {"id": "new_node", 
               "image_operation": "background_subtract"}

    response = client.post("/new_node", json=payload)

    # test it returns a sucessful response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"
    assert data["warning"]
    assert data["warning"] == test_workflow.image_operation_directory.image_operation_list["background_subtract"].alerts

    # test that nodes in workflow
    assert "new_node" in test_workflow.nodes.keys()

def test_get_new_node_invalid_node(test_workflow):
    payload = {"id": "new_node", 
               "image_operation": "i_dont_exist"}

    response = client.post("/new_node", json=payload)

    # test it returns a sucessful response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"

    # test node not in workflow
    assert "new_node" not in test_workflow.nodes.keys()

def test_get_add_connection_valid_connection(test_workflow):
    payload = {"id": "25", 
               "source_node": "node.select_channel.2",
               "source_port": "image.output",
               "target_node": "node.select_channel.4",
               "target_port": "image.input"}
    
    response = client.post("/add_connection", json=payload)

    # test it returns a sucessful response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"

    # check connection has been added
    assert "connection.25" in test_workflow.connections.keys()

    # check correct downstream nodes returned
    assert "node.select_channel.4" in data["downstream_nodes"]
    assert "node.select_channel.5" in data["downstream_nodes"]
    assert "node.select_channel.7" in data["downstream_nodes"]

def test_get_add_connection_invalid_connection(test_workflow):
    payload = {"id": "25", 
               "source_node": "node.select_channel.1",
               "source_port": "image.output",
               "target_node": "node.select_channel.6",
               "target_port": "image.input"}
    
    response = client.post("/add_connection", json=payload)

    # test it returns a sucessful response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"

    # check connection has not been added
    assert "connection.25" not in test_workflow.connections.keys()

def test_remove_valid_node_only(test_workflow):
    payload = {"nodes": ["node.select_channel.0"], 
               "edges": []}

    # check nodes exist
    assert "node.select_channel.0" in test_workflow.nodes.keys()

    response = client.post("/remove", json=payload)

    # test it returns a sucessful response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"

    # test that nodes in workflow
    assert "node.select_channel.0" not in test_workflow.nodes.keys()

def test_remove_valid_multiple_nodes_only(test_workflow):
    payload = {"nodes": ["node.select_channel.0", "node.select_channel.1"], 
               "edges": []}

    # check nodes exist
    assert "node.select_channel.0" in test_workflow.nodes.keys()
    assert "node.select_channel.1" in test_workflow.nodes.keys()
    
    response = client.post("/remove", json=payload)

    # test it returns a sucessful response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"

    # test nodes removed
    assert "node.select_channel.0" not in test_workflow.nodes.keys()
    assert "node.select_channel.1" not in test_workflow.nodes.keys()

def test_remove_valid_single_edge_only(test_workflow):
    payload = {"nodes": [], 
               "edges": ["10"]}

    # check connections exist
    assert "connection.10" in test_workflow.connections.keys()
    
    response = client.post("/remove", json=payload)

    # test it returns a sucessful response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"

    # test connections removed
    assert "connection.10" not in test_workflow.connections.keys()

def test_remove_valid_multiple_edges_only(test_workflow):
    payload = {"nodes": [], 
               "edges": ["10","12"]}

    # check connections exist
    assert "connection.10" in test_workflow.connections.keys()
    assert "connection.12" in test_workflow.connections.keys()
    
    response = client.post("/remove", json=payload)

    # test it returns a sucessful response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"

    # test connections removed
    assert "connection.10" not in test_workflow.connections.keys()
    assert "connection.12" not in test_workflow.connections.keys()

def test_remove_valid_node_and_edges_only(test_workflow):
    payload = {"nodes": ["node.select_channel.3"], 
               "edges": ["10","12"]}

    # check elements exist
    assert "node.select_channel.3" in test_workflow.nodes.keys()
    assert "connection.10" in test_workflow.connections.keys()
    assert "connection.12" in test_workflow.connections.keys()
    
    response = client.post("/remove", json=payload)

    # test it returns a sucessful response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"

    # test elements removed
    assert "node.select_channel.3" not in test_workflow.nodes.keys()
    assert "connection.10" not in test_workflow.connections.keys()
    assert "connection.12" not in test_workflow.connections.keys()

def test_remove_invalid_node_only(test_workflow):
    payload = {"nodes": ["i_dont_exist"], 
               "edges": []}

    # check elements don't exist
    assert "i_dont_exist" not in test_workflow.nodes.keys()
    
    response = client.post("/remove", json=payload)

    # test it returns a sucessful response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"

    assert "i_dont_exist" not in test_workflow.nodes.keys()

def test_remove_invalid_edges_only(test_workflow):
    payload = {"nodes": [], 
               "edges": ["555", "12"]}

    # check elements exist
    assert "connection.555" not in test_workflow.connections.keys()
    assert "connection.12" in test_workflow.connections.keys()
    
    response = client.post("/remove", json=payload)

    # test it returns a sucessful response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"

    # test elements removed
    assert "connection.555" not in test_workflow.connections.keys()
    assert "connection.12" not in test_workflow.connections.keys()

def test_get_set_parameters_valid(test_workflow):
    payload = {"node_id": "node.select_channel.3", 
                "values": {"parameter.channel": 2}}

    assert "node.select_channel.3" in test_workflow.nodes.keys()
    assert "parameter.channel" in test_workflow.nodes["node.select_channel.3"].input_ports.keys()
    assert test_workflow.nodes["node.select_channel.3"].input_ports["parameter.channel"].data == 0

    response = client.post("/set_params", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"
    assert test_workflow.nodes["node.select_channel.3"].input_ports["parameter.channel"].data == 2
  
def test_get_set_parameters_invalid_node(test_workflow):
    payload = {"node_id": "i_dont_exist", 
                "values": {"parameter.channel": 2}}

    assert "i_dont_exist" not in test_workflow.nodes.keys()
   
    response = client.post("/set_params", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"

def test_get_set_parameters_invalid_port(test_workflow):
    payload = {"node_id": "node.select_channel.3", 
                "values": {"i_dont_exist": "two"}}

    assert "node.select_channel.3" in test_workflow.nodes.keys()
    assert "i_dont_exist" not in test_workflow.nodes["node.select_channel.3"].input_ports.keys()
    
    response = client.post("/set_params", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"

def test_get_set_parameters_invalid_value(test_workflow):
    payload = {"node_id": "node.select_channel.3", 
                "values": {"parameter.channel": "two"}}

    assert "node.select_channel.3" in test_workflow.nodes.keys()
    assert "parameter.channel" in test_workflow.nodes["node.select_channel.3"].input_ports.keys()
    assert test_workflow.nodes["node.select_channel.3"].input_ports["parameter.channel"].data == 0

    response = client.post("/set_params", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert test_workflow.nodes["node.select_channel.3"].input_ports["parameter.channel"].data == 0   

def test_get_image(test_workflow):
    payload = {"node": "node.select_channel.3", 
               "port": "image.output",
               "zoom": 1.0,
               "z":0,
               "c":0,
               "centre_x":5,
               "centre_y":5,
               "canvas_x": 512,
               "canvas_y": 512,
               "canvas_id": "left",
               "overlay_flag": False}

    assert "node.select_channel.3" in test_workflow.nodes.keys()
    assert "image.output" in test_workflow.nodes["node.select_channel.3"].output_ports.keys()
    test_port = test_workflow.nodes["node.select_channel.3"].output_ports["image.output"]
    test_port.data = sample_data(data_policy=test_port.metadata.data_policy,
                                 shape=[1,1,512,512],
                                 zero=False)

    # check response is correct
    response = client.post("/image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"
    assert len(data["error"]) == 0

    # check z_max and c_max are correct
    assert data["z_max"] == 1
    assert data["c_max"] == 1
    assert data["x_max"] == 512
    assert data["y_max"] == 512

    # undo conversion of numpy image to base64
    png_bytes = base64.b64decode(np.array(data["image_bytes"]))
    buffer = io.BytesIO(png_bytes)
    img = Image.open(buffer)
    np_image = np.array(img)

    # check output image is of the correct shape and not all 0s
    assert np_image.shape == (512,512,3)
    assert np_image.max() != 0

def test_get_image_lockmap(test_workflow, test_lockmap):
    payload = {"node": "node.select_channel.3", 
               "port": "image.output",
               "zoom": 1.0,
               "z":0,
               "c":0,
               "centre_x":5,
               "centre_y":5,
               "canvas_x": 512,
               "canvas_y": 512,
               "canvas_id": "left_canvas"}

    assert "node.select_channel.3" in test_workflow.nodes.keys()
    assert "image.output" in test_workflow.nodes["node.select_channel.3"].output_ports.keys()
    test_port = test_workflow.nodes["node.select_channel.3"].output_ports["image.output"]
    test_data = sample_data(data_policy=test_port.metadata.data_policy,
                                 shape=[1,1,512,512],
                                 zero=False)
    test_lockmap["left_canvas"] = {"data": test_data,
                                   "metadata": copy.copy(test_port.metadata),
                                   "overlay_flag": False}

    # check response is correct
    response = client.post("/image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert len(data["error"]) == 0
    assert data["status"] == "completed"


    # check z_max and c_max are correct
    assert data["z_max"] == 1
    assert data["c_max"] == 1

    # undo conversion of numpy image to base64
    png_bytes = base64.b64decode(np.array(data["image_bytes"]))
    buffer = io.BytesIO(png_bytes)
    img = Image.open(buffer)
    np_image = np.array(img)

    # check output image is of the correct shape and not all 0s
    assert np_image.shape == (512,512,3)
    assert np_image.max() != 0

# test sending an incorrect port value doesn't return an image
def test_get_image_incorrect_port(test_workflow):
    payload = {"node": "node.select_channel.3", 
               "port": "i_dont_exist",
               "zoom": 1.0,
               "z":0,
               "c":0,
               "canvas_x": 512,
               "canvas_y": 512,
               "canvas_id": "left",
               "centre_x":5,
               "centre_y":5}

    assert "node.select_channel.3" in test_workflow.nodes.keys()
    assert "i_dont_exist" not in test_workflow.nodes["node.select_channel.3"].output_ports.keys()

    # check response is correct
    response = client.post("/image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "invalid port_id" in data["error"][0] 

# test sendin an incorrect node value returns failed
def test_get_image_incorrect_node(test_workflow):
    payload = {"node": "i_dont_exist", 
               "port": "i_dont_exist",
               "zoom": 1.0,
               "z":0,
               "c":0,
               "centre_x":5,
               "centre_y":5}

    assert "i_dont_exist" not in test_workflow.nodes.keys()

    # check response is correct
    response = client.post("/image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "invalid node_id" in data["error"][0] 

def test_get_image_incorrect_value(test_workflow):
    payload = {"node": "node.select_channel.3", 
               "port": "image.output",
               "zoom": 1.0,
               "z":15, # incorrect value
               "c":0,
               "centre_x":5,
               "centre_y":5,
               "overlay_flag":False}

    assert "node.select_channel.3" in test_workflow.nodes.keys()
    assert "image.output" in test_workflow.nodes["node.select_channel.3"].output_ports.keys()
    test_port = test_workflow.nodes["node.select_channel.3"].output_ports["image.output"]
    test_port.data = sample_data(data_policy=test_port.metadata.data_policy,
                                 shape=[1,1,512,512],
                                 zero=False)

    # check response is correct
    response = client.post("/image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "z outside image dimensions" in data["error"][0] 

def test_get_image_incorrect_type(test_workflow):
    payload = {"node": "node.select_channel.3", 
               "port": "image.output",
               "zoom": 1.0,
               "z":"zero", # incorrect type
               "c":0,
               "centre_x":5,
               "centre_y":5}

    assert "node.select_channel.3" in test_workflow.nodes.keys()
    assert "image.output" in test_workflow.nodes["node.select_channel.3"].output_ports.keys()
    test_port = test_workflow.nodes["node.select_channel.3"].output_ports["image.output"]
    test_port.data = sample_data(data_policy=test_port.metadata.data_policy,
                                 shape=[1,1,512,512],
                                 zero=False)

    # check response is correct
    response = client.post("/image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "expected z as integer" in data["error"][0] 

#send in overlay with non-segmented data: get error but image still created
def test_get_image_overlay_non_segmented_data(test_workflow):
    payload = {"node": "node.select_channel.3", 
               "port": "image.output",
               "zoom": 1.0,
               "z":0,
               "c":0,
               "centre_x":5,
               "centre_y":5,
               "overlay": True,
               "canvas_x": 512,
               "canvas_y": 512,
               "overlay_node_id": "node.select_channel.3",
               "overlay_port_id": "image.output"}

    assert "node.select_channel.3" in test_workflow.nodes.keys()
    assert "image.output" in test_workflow.nodes["node.select_channel.3"].output_ports.keys()
    test_port = test_workflow.nodes["node.select_channel.3"].output_ports["image.output"]
    test_port.data = sample_data(data_policy=test_port.metadata.data_policy,
                                 shape=[1,1,512,512],
                                 zero=False)

    # check response is correct - expect overlay failed, error on segmented overlay image, image still provided
    response = client.post("/image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "overlay_failed"
    assert "overlay image not binary or segmented" in data["error"][0] 

    # check for image
    # undo conversion of numpy image to base64
    png_bytes = base64.b64decode(np.array(data["image_bytes"]))
    buffer = io.BytesIO(png_bytes)
    img = Image.open(buffer)
    np_image = np.array(img)

    # check output image is of the correct shape and not all 0s
    assert np_image.shape == (512,512,3)
    assert np_image.max() != 0

#send in overlay without node_id or port_id: get error but image still created
def test_get_image_overlay_no_node(test_workflow):
    payload = {"node": "node.select_channel.3", 
               "port": "image.output",
               "zoom": 1.0,
               "z":0,
               "c":0,
               "centre_x":5,
               "centre_y":5,
               "overlay": True,
               "canvas_x": 512,
               "canvas_y": 512,
               "overlay_node_id": "",
               "overlay_port_id": ""}

    assert "node.select_channel.3" in test_workflow.nodes.keys()
    assert "image.output" in test_workflow.nodes["node.select_channel.3"].output_ports.keys()
    test_port = test_workflow.nodes["node.select_channel.3"].output_ports["image.output"]
    test_port.data = sample_data(data_policy=test_port.metadata.data_policy,
                                 shape=[1,1,512,512],
                                 zero=False)

    # check response is correct - expect overlay failed, error on segmented overlay image, image still provided
    response = client.post("/image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "overlay_failed"
    assert "invalid node_id" in data["error"][0] 

    # check for image
    # undo conversion of numpy image to base64
    png_bytes = base64.b64decode(np.array(data["image_bytes"]))
    buffer = io.BytesIO(png_bytes)
    img = Image.open(buffer)
    np_image = np.array(img)

    # check output image is of the correct shape and not all 0s
    assert np_image.shape == (512,512,3)
    assert np_image.max() != 0

def test_get_image_overlay_no_port(test_workflow):
    payload = {"node": "node.select_channel.3", 
               "port": "image.output",
               "zoom": 1.0,
               "z":0,
               "c":0,
               "centre_x":5,
               "centre_y":5,
               "overlay": True,
               "canvas_x": 512,
               "canvas_y": 512,
               "overlay_node_id": "node.select_channel.3",
               "overlay_port_id": ""}

    assert "node.select_channel.3" in test_workflow.nodes.keys()
    assert "image.output" in test_workflow.nodes["node.select_channel.3"].output_ports.keys()
    test_port = test_workflow.nodes["node.select_channel.3"].output_ports["image.output"]
    test_port.data = sample_data(data_policy=test_port.metadata.data_policy,
                                 shape=[1,1,512,512],
                                 zero=False)

    # check response is correct - expect overlay failed, error on segmented overlay image, image still provided
    response = client.post("/image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "overlay_failed"
    assert "invalid port_id" in data["error"][0] 

    # check for image
    # undo conversion of numpy image to base64
    png_bytes = base64.b64decode(np.array(data["image_bytes"]))
    buffer = io.BytesIO(png_bytes)
    img = Image.open(buffer)
    np_image = np.array(img)

    # check output image is of the correct shape and not all 0s
    assert np_image.shape == (512,512,3)
    assert np_image.max() != 0

#send in overlay where create_image has error with overlay: get error but image still created
def test_get_image_overlay_create_image_error(test_workflow):
    payload = {"node": "node.select_channel.3", 
               "port": "image.output",
               "zoom": 1.0,
               "z":0,
               "c":0,
               "centre_x":5,
               "centre_y":5,
               "overlay": True,
               "canvas_x": 512,
               "canvas_y": 512,
               "overlay_node_id": "node.select_channel.4",
               "overlay_port_id": "image.output"}

    # create image data with z = 2
    assert "node.select_channel.3" in test_workflow.nodes.keys()
    assert "image.output" in test_workflow.nodes["node.select_channel.3"].output_ports.keys()
    test_port = test_workflow.nodes["node.select_channel.3"].output_ports["image.output"]
    test_port.data = sample_data(data_policy=test_port.metadata.data_policy,
                                 shape=[1,2,512,512],
                                 zero=False)

    # create overlay data with z = 1
    assert "node.select_channel.4" in test_workflow.nodes.keys()
    assert "image.output" in test_workflow.nodes["node.select_channel.3"].output_ports.keys()
    test_port = test_workflow.nodes["node.select_channel.4"].output_ports["image.output"]
    test_port.metadata.data_policy = DataPolicy.ImageSegmented
    test_port.data = sample_data(data_policy=DataPolicy.ImageBinary,
                                 shape=[1,1,512,512],
                                 zero=False)

    # check response is correct - expect overlay failed, error on segmented overlay image, image still provided
    response = client.post("/image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "overlay_failed"
    assert "does not match image z" in data["error"][0] 

    # check for image
    # undo conversion of numpy image to base64
    png_bytes = base64.b64decode(np.array(data["image_bytes"]))
    buffer = io.BytesIO(png_bytes)
    img = Image.open(buffer)
    np_image = np.array(img)

    # check output image is of the correct shape and not all 0s
    assert np_image.shape == (512,512,3)
    assert np_image.max() != 0

def test_get_lock_image_lock(test_workflow, test_lockmap):
    payload = {"canvas_id": "left_canvas",
               "node_id": "node.select_channel.1",
               "port_id": "image.output",
               "is_locked": True}

    assert "node.select_channel.1" in test_workflow.nodes.keys()
    assert "image.output" in test_workflow.nodes["node.select_channel.1"].output_ports.keys()
    test_port = test_workflow.nodes["node.select_channel.1"].output_ports["image.output"]
    test_port.data = sample_data(data_policy=test_port.metadata.data_policy,
                                 shape=[1,1,512,512],
                                 zero=False)

    # check response is correct
    response = client.post("/lock_image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"
    assert len(data["error"]) == 0

    # check locked_canvas_map has been updated
    assert "left_canvas" in test_lockmap.keys()

    # check lock_map metadata is correct
    lockmap_metadata = test_lockmap["left_canvas"]["metadata"]
    port_metadata = test_workflow.nodes[payload["node_id"]].output_ports[payload["port_id"]].metadata
    for key, value in lockmap_metadata.__dict__.items():
        assert value == port_metadata.__dict__[key]

    # check lock_map data is correct
    lockmap_data = test_lockmap["left_canvas"]["data"]
    port_metadata = test_workflow.nodes[payload["node_id"]].output_ports[payload["port_id"]].data

    for n, pixel in enumerate(lockmap_data.ravel()):
        assert port_metadata.ravel()[n] == pixel

def test_get_lock_image_unlock(test_workflow, test_lockmap):
    payload_lock = {"canvas_id": "left_canvas",
                "node_id": "node.select_channel.1",
                "port_id": "image.output",
                "is_locked": True}

    payload_unlock = {"canvas_id": "left_canvas",
                "node_id": "node.select_channel.1",
                "port_id": "image.output",
                "is_locked": False}

    assert "node.select_channel.1" in test_workflow.nodes.keys()
    assert "image.output" in test_workflow.nodes["node.select_channel.1"].output_ports.keys()
    test_port = test_workflow.nodes["node.select_channel.1"].output_ports["image.output"]
    test_port.data = sample_data(data_policy=test_port.metadata.data_policy,
                                shape=[1,1,512,512],
                                zero=False)
    """lock canvas"""
    # check response is correct
    response = client.post("/lock_image", json=payload_lock)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"
    assert len(data["error"]) == 0

    # check locked_canvas_map has been updated
    assert "left_canvas" in test_lockmap.keys()

    # check lock_map metadata is correct
    lockmap_metadata = test_lockmap["left_canvas"]["metadata"]
    port_metadata = test_workflow.nodes[payload_lock["node_id"]].output_ports[payload_lock["port_id"]].metadata
    for key, value in lockmap_metadata.__dict__.items():
        assert value == port_metadata.__dict__[key]

    # check lock_map data is correct
    lockmap_data = test_lockmap["left_canvas"]["data"]
    port_metadata = test_workflow.nodes[payload_lock["node_id"]].output_ports[payload_lock["port_id"]].data

    """unlock canvas"""
    # check response is correct
    response = client.post("/lock_image", json=payload_unlock)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"
    assert len(data["error"]) == 0

    # check locked_canvas_map has been updated
    assert "left_canvas" not in test_lockmap.keys()

def test_get_lock_image_invalid_node(test_workflow, test_lockmap):
    payload = {"canvas_id": "left_canvas",
               "node_id": "I'm not real",
               "port_id": "image.output",
               "is_locked": True}

    # check response is correct
    response = client.post("/lock_image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"

    assert "unrecognised node_id" in data["error"][0]

    assert "left_canvas" not in test_lockmap.keys()

def test_get_lock_image_no_node(test_workflow, test_lockmap):
    payload = {"canvas_id": "left_canvas",
               "port_id": "image.output",
               "is_locked": True}

    # check response is correct
    response = client.post("/lock_image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "no node_id" in data["error"][0]

    assert "left_canvas" not in test_lockmap.keys()

def test_get_lock_image_invalid_port(test_workflow, test_lockmap):
    payload = {"canvas_id": "left_canvas",
               "node_id": "node.select_channel.1",
               "port_id": "no_port_here",
               "is_locked": True}

    # check response is correct
    response = client.post("/lock_image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "unrecognised port_id" in data["error"][0]

    assert "left_canvas" not in test_lockmap.keys()

def test_get_lock_image_no_port(test_workflow, test_lockmap):
    payload = {"canvas_id": "left_canvas",
               "node_id": "node.select_channel.1",
               "is_locked": True}

    # check response is correct
    response = client.post("/lock_image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "no port_id" in data["error"][0]

    assert "left_canvas" not in test_lockmap.keys()

def test_get_lock_image_overlay_no_node(test_workflow, test_lockmap):
    payload = {"canvas_id": "left_canvas",
               "node_id": "node.select_channel.1",
               "port_id": "image.output",
               "is_locked": True,
               "overlay": True,
               "overlay_port_id": "image.output"}

    # check response is correct
    response = client.post("/lock_image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "missing overlay_port_id" in data["error"][0]

    assert "left_canvas" not in test_lockmap.keys()

def test_get_lock_image_overlay_no_port(test_workflow, test_lockmap):
    payload = {"canvas_id": "left_canvas",
               "node_id": "node.select_channel.1",
               "port_id": "image.output",
               "is_locked": True,
               "overlay": True,
               "overlay_node_id": "node.select_channel.1"}

    # check response is correct
    response = client.post("/lock_image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "missing overlay_port_id" in data["error"][0]

    assert "left_canvas" not in test_lockmap.keys()

def test_get_lock_image_overlay_invalid_node(test_workflow, test_lockmap):
    payload = {"canvas_id": "left_canvas",
               "node_id": "node.select_channel.1",
               "port_id": "image.output",
               "is_locked": True,
               "overlay": True,
               "overlay_node_id": "not real",
               "overlay_port_id": "image.output"}

    # check response is correct
    response = client.post("/lock_image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "unrecognised overlay_node_id" in data["error"][0]

    assert "left_canvas" not in test_lockmap.keys()

def test_get_lock_image_overlay_invalid_port(test_workflow, test_lockmap):
    payload = {"canvas_id": "left_canvas",
               "node_id": "node.select_channel.1",
               "port_id": "image.output",
               "is_locked": True,
               "overlay": True,
               "overlay_node_id": "node.select_channel.1",
               "overlay_port_id": "not real"}

    # check response is correct
    response = client.post("/lock_image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "unrecognised overlay_port_id" in data["error"][0]

    assert "left_canvas" not in test_lockmap.keys()

def test_get_lock_image_overlay_lock(test_workflow, test_lockmap):
    payload = {"canvas_id": "left_canvas",
               "node_id": "node.select_channel.1",
               "port_id": "image.output",
               "is_locked": True,
                "overlay": True,
               "overlay_node_id": "node.select_channel.1",
               "overlay_port_id": "image.output"}

    assert "node.select_channel.1" in test_workflow.nodes.keys()
    assert "image.output" in test_workflow.nodes["node.select_channel.1"].output_ports.keys()
    test_port = test_workflow.nodes["node.select_channel.1"].output_ports["image.output"]
    test_port.data = sample_data(data_policy=test_port.metadata.data_policy,
                                 shape=[1,1,512,512],
                                 zero=False)

    # check response is correct
    response = client.post("/lock_image", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"
    assert len(data["error"]) == 0

    # check locked_canvas_map has been updated
    assert "left_canvas" in test_lockmap.keys()

    # check lock_map metadata is correct
    lockmap_metadata = test_lockmap["left_canvas"]["metadata"]
    port_metadata = test_workflow.nodes[payload["node_id"]].output_ports[payload["port_id"]].metadata
    for key, value in lockmap_metadata.__dict__.items():
        assert value == port_metadata.__dict__[key]

    # check lock_map data is correct
    lockmap_data = test_lockmap["left_canvas"]["data"]
    port_data = test_workflow.nodes[payload["node_id"]].output_ports[payload["port_id"]].data

    for n, pixel in enumerate(lockmap_data.ravel()):
        assert port_data.ravel()[n] == pixel

    # check lock_map overlay_metadata is correct
    lockmap_overlay_metadata = test_lockmap["left_canvas"]["overlay_metadata"]
    for key, value in lockmap_overlay_metadata.__dict__.items():
        assert value == port_metadata.__dict__[key]

    # check lock_map data is correct
    lockmap_overlay_data = test_lockmap["left_canvas"]["data"]

    for n, pixel in enumerate(lockmap_overlay_data.ravel()):
        assert lockmap_overlay_data.ravel()[n] == pixel

def test_get_lock_image_unlock(test_workflow, test_lockmap):
    payload_lock = {"canvas_id": "left_canvas",
                "node_id": "node.select_channel.1",
                "port_id": "image.output",
                "is_locked": True}


# check update_graph generates errors
def test_update_graph(test_workflow):

    log_length = len(test_workflow.workflow_logger)
    assert(log_length == 0)
    update_graph(test_workflow)

    assert(len(test_workflow.workflow_logger)==1)
    assert("cannot update graph" in test_workflow.workflow_logger[0].message)

# test generated errors are passed to error_queue
@pytest.mark.asyncio
async def test_update_graph_pushes_to_queue(test_workflow, monkeypatch):
    # set up variables for main_loop and error_queue
    loop = asyncio.get_running_loop()
    test_queue = asyncio.Queue()

    # set variables to main_loop and error_queue
    monkeypatch.setattr(main, "main_loop", loop)
    monkeypatch.setattr(main, "update_response_queue", test_queue)

    # run update_graph
    main.update_graph(test_workflow)

    # pause
    await asyncio.sleep(0.01)

    # check the error is in the queue
    assert not test_queue.empty()
    queued_response = await test_queue.get()
    assert len(queued_response) == 3
    assert "status" in queued_response.keys()
    assert "downstream_nodes" in queued_response.keys()
    assert "errors" in queued_response.keys()
    assert queued_response["status"] == "failed"
    assert "Cannot update graph" in " ".join(queued_response["errors"])

@pytest.mark.asyncio
async def test_stream_errors(test_workflow, monkeypatch):
    # set up variables for main_loop and error_queue
    loop = asyncio.get_running_loop()
    test_queue = asyncio.Queue()

    # set variables to main_loop and error_queue
    monkeypatch.setattr(main, "main_loop", loop)
    monkeypatch.setattr(main, "update_response_queue", test_queue)

    # run update_graph
    main.update_graph(test_workflow)
    # pause
    await asyncio.sleep(0.01)

    # sends in none to break the while loop
    await test_queue.put(None)

    # Connect to the FastAPI app asynchronously
    transport = ASGITransport(app=main.app)

    async with AsyncClient(transport=transport, base_url="http://test") as test_client:
        # Open the streaming connection and get response
        async with test_client.stream("GET", "/update_response") as response:
            assert response.status_code == 200
            
            lines = [line async for line in response.aiter_lines() if line]

    # check formatting (starts with data: [...]") and payload
    assert len(lines) == 1
    assert lines[0].startswith("data: ")
    
    payload = json.loads(lines[0].removeprefix("data: "))
    assert len(payload) == 3
    assert payload["status"] == "failed"
    assert "Cannot update graph" in " ".join(payload["errors"])




#|get_data|present missing node|status_code = 200 <br> returned status is failed<br>Returns errors|
def test_get_data_missing_node(test_workflow):
    payload = {"node": "", 
               "port": "image.output"}

    response = client.post("/data", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "missing port or node id" in data["error"][0] 


#|get_data|present missing port|status_code = 200 <br> returned status is failed<br>Returns errors|
def test_get_data_missing_port(test_workflow):
    payload = {"node": "test"}


    response = client.post("/data", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "missing port or node id" in data["error"][0] 


#|get_data|present invalid node (wrong id)|status_code = 200 <br> returned status is failed<br>Returns errors|
def test_get_data_invalid_node(test_workflow):
    payload = {"node": "test",
               "port": "output"}


    assert "test" not in test_workflow.nodes.keys()
    #assert "image.output" in test_workflow.nodes["node.select_channel.3"].output_ports.keys()

    response = client.post("/data", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "invalid node_id" in data["error"][0] 

#|get_data|present invalid port (wrong id)|status_code = 200 <br> returned status is failed<br>Returns errors|
def test_get_data_invalid_port(test_workflow):
    payload = {"node": "node.select_channel.1",
               "port": "missing"}

    assert "node.select_channel.1" in test_workflow.nodes.keys()
    assert "missing" not in test_workflow.nodes["node.select_channel.3"].output_ports.keys()

    response = client.post("/data", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "invalid port_id" in data["error"][0] 

#|get_data|present invalid node/port(no data output)|status_code = 200 <br> returned status is failed<br>Returns errors|
def test_get_data_non_data_port(test_workflow):
    payload = {"node": "node.select_channel.1",
               "port": "image.output"}

    assert "node.select_channel.1" in test_workflow.nodes.keys()
    assert "image.output" in test_workflow.nodes["node.select_channel.3"].output_ports.keys()
    assert isinstance(test_workflow.nodes["node.select_channel.3"].output_ports["image.output"].metadata, ImageMetadata)

    response = client.post("/data", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"
    assert "port does not have a data output" in data["error"][0] 

#|get_data|present valid data with output described by Table DataPolicy|status_code = 200 <br> returned status is completed<br>Returns data|
def test_get_data_table_output(test_workflow):
    payload = {"node": "node.measure_morphology.8",
               "port": "parameter.output_data"}

    assert "node.measure_morphology.8" in test_workflow.nodes.keys()
    assert "parameter.output_data" in test_workflow.nodes["node.measure_morphology.8"].output_ports.keys()
    assert isinstance(test_workflow.nodes["node.measure_morphology.8"].output_ports["parameter.output_data"].metadata, ParameterMetadata)

    test_output_port = test_workflow.nodes["node.measure_morphology.8"].output_ports["parameter.output_data"] 


    output_data = pd.DataFrame(columns = ["z","segment","area"])
    output_data = output_data.set_index(["z","segment"])
    output_data.loc[(0,0),"area"] = 5
    output_data.loc[(0,1),"area"] = 12
    output_data.loc[(1,0),"area"] = 7
    output_data.loc[(1,1),"area"] = 15
    test_output_port.data = output_data

    response = client.post("/data", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"
    assert len(data["error"]) == 0 

#|get_data|present valid data with output described by value DataPolicy with standard python type and no json attribute|status_code = 200 <br> returned status is completed<br>Returns data|
def test_get_data_python_value_output(extended_test_workflow):
    payload = {"node": "node.data_output_value_string.0",
               "port": "parameter.output"}

    assert "node.data_output_value_string.0" in extended_test_workflow.nodes.keys()
    assert "parameter.output" in extended_test_workflow.nodes["node.data_output_value_string.0"].output_ports.keys()
    assert isinstance(extended_test_workflow.nodes["node.data_output_value_string.0"].output_ports["parameter.output"].metadata, ParameterMetadata)

    test_output_port = extended_test_workflow.nodes["node.data_output_value_string.0"].output_ports["parameter.output"] 


    output_data = "Hello There"
    test_output_port.data = output_data

    response = client.post("/data", json=payload)
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"
    assert len(data["error"]) == 0 
    assert "Hello There" in data["data"]

import asyncio
import threading
import pytest
from unittest.mock import patch
import main


def test_update_graph_locker():
    """
    Verifies that if multiple updates arrive while update_graph is running:
      1. update_graph never runs concurrently on two threads at once.
      2. Intermediate updates are coalesced into a single trailing execution
         that reads the final state.
    """
    run_1_started = threading.Event()
    allow_run_1_to_finish = threading.Event()

    recorded_values = []
    active_threads = 0
    overlap_detected = False
    state = {"sigma": 3}

    # create a mock update graph to be patched in
    # aims to count the number of times its running at once to test concurrency
    def fake_update_graph(wf):
        nonlocal active_threads, overlap_detected

        # increment active_threads, check its not more than 1
        active_threads += 1
        if active_threads > 1:
            overlap_detected = True

        # save the parameter value active when this run executes
        recorded_values.append(wf["sigma"])

        # pause on the first run to give time for overlapping updates
        if len(recorded_values) == 1:
            run_1_started.set()
            allow_run_1_to_finish.wait(timeout=2.0)

        # when the function finished, subtract 1 from active_threads again
        active_threads -= 1

    async def simulate_rapid_slider_drag():
        # replaces main.update_graph with main.fake_update_graph (so a whole workflow doesn't need to be created to test update_graph_locker)
        with patch.object(main, "update_graph", side_effect=fake_update_graph):
            # start the first graph update (sigma = 3)
            task1 = asyncio.create_task(main.update_graph_locker(state))

            # wait until Run 1 is actively running (when it hits run_1_started.set() line in fake_update_graph)
            await asyncio.to_thread(run_1_started.wait, 2.0)

            # quickly send in other tasks while Run 1 is active
            extra_tasks = []
            for new_sigma in [4, 5, 6, 8]:
                state["sigma"] = new_sigma
                extra_tasks.append(asyncio.create_task(main.update_graph_locker(state)))

            # let the event loop process the coalescing checks on extra_tasks
            await asyncio.sleep(0.01)

            # let run 1 finish (currently paused on allow_run_1_to_finish.wait(timeout=2.0) line)
            allow_run_1_to_finish.set()

            # wait for everything else to finish
            await asyncio.gather(task1, *extra_tasks)

    asyncio.run(simulate_rapid_slider_drag())

    # checks no concurrent tasks run (active_threads never greater than 1)
    assert overlap_detected is False

    # checks only two tasks were completed (first and last)
    assert recorded_values == [3,8] 

def test_get_clear_success(test_workflow):
    payload = "clear"

    log_length = len(test_workflow.workflow_logger)
    response = client.post("/clear", json=payload)
    error_list = [str(item.message).capitalize() for item in test_workflow.workflow_logger[log_length:]]

    # test it returns a sucessful response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"
    assert len(error_list) == 0

    # test that workflow is cleared
    assert len(test_workflow.nodes) == 0
    assert len(test_workflow.connections) == 0
    assert test_workflow.max_id == 0

def test_get_clear_failure(test_workflow):
    payload = "force_fail"

    # get initial workflow size
    n_nodes = len(test_workflow.nodes)
    n_connections = len(test_workflow.connections)
    start_max_id = copy.copy(test_workflow.max_id)

    response = client.post("/clear", json=payload)

    # test it returns a failed response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"

    # test that workflow is restored
    assert len(test_workflow.nodes) == n_nodes
    assert len(test_workflow.connections) == n_connections
    assert test_workflow.max_id == start_max_id

def test_get_load_success(test_workflow):
    payload = {"nodes": [{'id': 'node.load_image.0', 'type': 'load_image', 'params': {'parameter.path': 'C:\\Users\\jason\\Desktop\\easy-image-analysis\\backend\\images\\test_image_8bit.tif', 'parameter.shape': 'ZCYX'}, 'inputs': [], 'outputs': [{'id': 'image.output', 'type': 'ImageInt', 'label': 'output'}]}, {'id': 'node.select_channel.1', 'type': 'select_channel', 'params': {'parameter.channel': 2}, 'inputs': [{'id': 'image.input', 'type': 'ImageInt', 'label': 'input', 'maxLinks': 1}], 'outputs': [{'id': 'image.output', 'type': 'ImageInt', 'label': 'output'}]}, {'id': 'node.gaussian_filter.2', 'type': 'gaussian_filter', 'params': {'parameter.sigma': 8}, 'inputs': [{'id': 'image.input', 'type': 'ImageInt', 'label': 'input', 'maxLinks': 1}], 'outputs': [{'id': 'image.output', 'type': 'ImageInt', 'label': 'output'}]}] , 
               "edges": [{'id': 'eph6sux0001h63x', 'source': {'node': 'node.load_image.0', 'port': 'image.output'}, 'target': {'node': 'node.select_channel.1', 'port': 'image.input'}}, {'id': 'ephjtcf0002re6f', 'source': {'node': 'node.select_channel.1', 'port': 'image.output'}, 'target': {'node': 'node.gaussian_filter.2', 'port': 'image.input'}}]}

    # get initial workflow size
    n_nodes = len(test_workflow.nodes)
    n_connections = len(test_workflow.connections)

    log_length = len(test_workflow.workflow_logger)
    response = client.post("/load", json=payload)
    error_list = [str(item.message).capitalize() for item in test_workflow.workflow_logger[log_length:]]

    # test it returns a sucessful response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "completed"
    assert len(error_list) == 0

    # test that workflow is loaded
    assert len(test_workflow.nodes) == 3
    assert len(test_workflow.connections) == 2
    assert len(test_workflow.nodes) != n_nodes
    assert len(test_workflow.connections) != n_connections

def test_get_load_failure(test_workflow):
    payload = {"nodes": [{'id': 'node.load_image.0', 'type': 'load_image', 'params': {'parameter.path': 'C:\\Users\\jason\\Desktop\\easy-image-analysis\\backend\\images\\test_image_8bit.tif', 'parameter.shape': 'ZCYX'}, 'inputs': [], 'outputs': [{'id': 'image.output', 'type': 'ImageInt', 'label': 'output'}]}, {'id': 'node.select_channel.1', 'type': 'select_channel', 'params': {'parameter.channel': 2}, 'inputs': [{'id': 'image.input', 'type': 'ImageInt', 'label': 'input', 'maxLinks': 1}], 'outputs': [{'id': 'image.output', 'type': 'ImageInt', 'label': 'output'}]}, {'id': 'node.gaussian_filter.2', 'type': 'gaussian_filter', 'params': {'parameter.sigma': 8}, 'inputs': [{'id': 'image.input', 'type': 'ImageInt', 'label': 'input', 'maxLinks': 1}], 'outputs': [{'id': 'image.output', 'type': 'ImageInt', 'label': 'output'}]}] , 
               "edges": [{'id': 'eph6sux0001h63x', 'source': {'node': 'node.load_image.0', 'port': 'image.output'}, 'target': {'node': 'node.select_channel.1', 'port': 'image.input'}}, {'id': 'ephjtcf0002re6f', 'source': {'node': 'node.select_channel.1', 'port': 'image.output'}, 'target': {'node': 'node.gaussian_filter.2', 'port': 'image.input'}}],
               "force_fail": "true"}

    # get initial workflow size
    n_nodes = len(test_workflow.nodes)
    n_connections = len(test_workflow.connections)
    start_max_id = copy.copy(test_workflow.max_id)

    response = client.post("/load", json=payload)

    # test it returns a failed response
    assert response.status_code == 200 
    data = response.json()
    assert data["status"] == "failed"

    # test that workflow is restored
    assert len(test_workflow.nodes) == n_nodes
    assert len(test_workflow.connections) == n_connections
    assert len(test_workflow.nodes) != 3
    assert len(test_workflow.connections) != 2
    assert test_workflow.max_id == start_max_id