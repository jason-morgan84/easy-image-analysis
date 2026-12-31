import 'dart:io';

import 'package:frontend/graph_canvas.dart';
import 'package:http/http.dart' as http;
import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/app_http.dart';
import 'package:http/testing.dart';
import 'package:node_program_editor/node_program_editor.dart';
import 'dart:convert';
import 'package:frontend/notifiers.dart';

void main() {
  late List<http.Request> recordedRequests;
  late Future<http.Response> Function(http.Request) mockHandler;

  final mockRegistry = NodeRegistry(definitions: 
  [
    NodeDefinition(
      type: "load_image", 
      title: "Load Image",
      ports: [
        PortSpec.output("image",label: "image", type:PortType("8bit_image"))
      ],
      params:[
        ParamSpec("path", TextParam())
      ]),
      NodeDefinition(
        type: "select_channel", 
        title: "select_channel",
        ports: [
          PortSpec.input("input_image", type:PortType("8bit_image")),
          PortSpec.output("output_image", type:PortType("8bit_image"))
        ],
        params:[
          ParamSpec("channel", IntParam(),defaultValue: 0)
        ]
        ),
        NodeDefinition(
        type: "gaussian_filter", 
        title: "gaussian_filter",
        ports: [
          PortSpec.input("input_image", type:PortType("8bit_image")),
          PortSpec.output("output_image", type:PortType("8bit_image"))
        ],
        params:[
          ParamSpec("sigma", IntParam(),defaultValue: 0)
        ]
        )
    ]
  );


  setUp(() {
    recordedRequests = [];
    mockHandler = (request) async => http.Response('{}', 200);
    AppHttp.client = MockClient((request) async {
      recordedRequests.add(request);
      return mockHandler(request);
    });
  });

  tearDown(() {
    // Restore the real client after each test
    AppHttp.client = http.Client();
  });

  group('addNode', () {
    
    test('keeps node when API confirms', () async 
    {
      // set up mock http API returns
      mockHandler = (request) async {
        if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
      // create mock controller with two possible nodes, load_image and select_channel

      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      final firstNode = mockController.addNode("load_image", position: Offset(0, 0));
      final secondNode = mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();

      // check addNode override id working as expected
      expect(firstNode.id.value, "node.load_image.0");
      expect(secondNode.id.value, "node.select_channel.1");
      expect(mockController.identifier, 2);

      expect(recordedRequests.length, 2);
      final firstPayload = json.decode(recordedRequests[0].body);
      final secondPayload = json.decode(recordedRequests[1].body);

      expect(firstPayload["image_operation"], "load_image");
      expect(firstPayload["id"], "node.load_image.0");

      expect(secondPayload["image_operation"], "select_channel");
      expect(secondPayload["id"], "node.select_channel.1");


      expect(mockController.graph.nodeCount, 2);
      expect(errorController.visible, false);

        
    });

    test('warns on node alert', () async 
    {
      // set up mock http API returns
      mockHandler = (request) async {
        if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
              "warning": "Warning message",
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
      // create mock controller with two possible nodes, load_image and select_channel

      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      final firstNode = mockController.addNode("load_image", position: Offset(0, 0));
      final secondNode = mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();

      // check addNode override id working as expected
      expect(firstNode.id.value, "node.load_image.0");
      expect(secondNode.id.value, "node.select_channel.1");
      expect(mockController.identifier, 2);

      expect(recordedRequests.length, 2);
      final firstPayload = json.decode(recordedRequests[0].body);
      final secondPayload = json.decode(recordedRequests[1].body);

      expect(firstPayload["image_operation"], "load_image");
      expect(firstPayload["id"], "node.load_image.0");

      expect(secondPayload["image_operation"], "select_channel");
      expect(secondPayload["id"], "node.select_channel.1");


      expect(mockController.graph.nodeCount, 2);
      expect(errorController.title, "Warning");
      expect(errorController.message, "Warning message");
      expect(errorController.visible, true);

        
    });
    test('removes node when API rejects', () async 
    { 
      // set up mock http API returns
      mockHandler = (request) async {
        if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "failed",
              "node": body["id"],
              "error": ["this didn't work"]
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
      // create mock controller with two possible nodes, load_image and select_channel

      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      final firstNode = mockController.addNode("load_image", position: Offset(0, 0));
      final secondNode = mockController.addNode("select_channel", position: Offset(0, 0));
      expect(mockController.graph.nodeCount, 2);
      await pumpEventQueue();

      // check addNode override id working as expected
      expect(firstNode.id.value, "node.load_image.0");
      expect(secondNode.id.value, "node.select_channel.1");
      expect(mockController.identifier, 2);

      expect(recordedRequests.length, 2);
      final firstPayload = json.decode(recordedRequests[0].body);
      final secondPayload = json.decode(recordedRequests[1].body);

      expect(firstPayload["image_operation"], "load_image");
      expect(firstPayload["id"], "node.load_image.0");

      expect(secondPayload["image_operation"], "select_channel");
      expect(secondPayload["id"], "node.select_channel.1");


      expect(mockController.graph.nodeCount, 0); 
      expect(errorController.visible, true);
    });
    test('removes node when API doesnt return 200', () async 
    {
           
            // set up mock http API returns
      mockHandler = (request) async {
        if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
              "error": ["this didn't work"]
            }),
            400,
          );
        }
        return http.Response('Not Found', 404);
      };
      // create mock controller with two possible nodes, load_image and select_channel

      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      final firstNode = mockController.addNode("load_image", position: Offset(0, 0));
      final secondNode = mockController.addNode("select_channel", position: Offset(0, 0));
      expect(mockController.graph.nodeCount, 2);
      await pumpEventQueue();

      // check addNode override id working as expected
      expect(firstNode.id.value, "node.load_image.0");
      expect(secondNode.id.value, "node.select_channel.1");
      expect(mockController.identifier, 2);

      // get requests sent to http
      expect(recordedRequests.length, 2);
      final firstPayload = json.decode(recordedRequests[0].body);
      final secondPayload = json.decode(recordedRequests[1].body);

      // check requests are as expected
      expect(firstPayload["image_operation"], "load_image");
      expect(firstPayload["id"], "node.load_image.0");

      expect(secondPayload["image_operation"], "select_channel");
      expect(secondPayload["id"], "node.select_channel.1");


      expect(mockController.graph.nodeCount, 0); 
      expect(errorController.visible, true);

    });
  });
  group('addConnections', () {
    
    test('keeps connection when API confirms', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      errorController.visible = false;
      // create mock controller with two possible nodes, load_image and select_channel
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0));
      mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);

      // create connection between the two nodes
      final connection = mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      expect(mockController.graph.edgeCount, 1);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[2].body);

      // check requests are as expected
      expect(firstPayload["id"], connection!.id.value);
      expect(firstPayload["source_node"], "node.load_image.0");
      expect(firstPayload["source_port"], "image");
      expect(firstPayload["target_node"], "node.select_channel.1");
      expect(firstPayload["target_port"], "input_image");

      // check edgeCount still 1 after queue completed (not been deleted after)
      expect(mockController.graph.edgeCount, 1);
      expect(errorController.visible, false);

    });
    test('deletes connection when API fails', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "failed",
              "error": ["this didn't work"]
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      // create mock controller with two possible nodes, load_image and select_channel
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0));
      mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);

      // create connection between the two nodes
      final connection = mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      expect(mockController.graph.edgeCount, 1);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[2].body);

      // check requests are as expected
      expect(firstPayload["id"], connection!.id.value);
      expect(firstPayload["source_node"], "node.load_image.0");
      expect(firstPayload["source_port"], "image");
      expect(firstPayload["target_node"], "node.select_channel.1");
      expect(firstPayload["target_port"], "input_image");

      // check edgeCount still 1 after queue completed (not been deleted after)
      expect(mockController.graph.edgeCount, 0);
      expect(mockController.graph.nodeCount, 2);
      expect(errorController.visible, true);

    });

    test('deletes connection when connection fails', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "failed"
            }),
            400,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
            }),
            200,
          );
        }
        
        return http.Response('Not Found', 404);
        
      };
      // create mock controller with two possible nodes, load_image and select_channel
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0));
      mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);

      // create connection between the two nodes
      final connection = mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      expect(mockController.graph.edgeCount, 1);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[2].body);

      // check requests are as expected
      expect(firstPayload["id"], connection!.id.value);
      expect(firstPayload["source_node"], "node.load_image.0");
      expect(firstPayload["source_port"], "image");
      expect(firstPayload["target_node"], "node.select_channel.1");
      expect(firstPayload["target_port"], "input_image");

      // check edgeCount still 1 after queue completed (not been deleted after)
      expect(mockController.graph.edgeCount, 0);
      expect(mockController.graph.nodeCount, 2);
      expect(errorController.visible, true);

    });
  });
  group('setParams', () {
    test('edits node parameter when API succeeds', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/set_params') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
              "downstream_nodes": ["node.select_channel.0"]
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
      errorController.visible = false;
      // create mock controller with two possible nodes, load_image and select_channel
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create new node with overridden addNode
      mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 1);

      // check parameter has default value 0
      expect(mockController.graph.node(NodeId("node.select_channel.0"))!.params["channel"],0);

      // set parameter value to 2
      mockController.setParams(NodeId("node.select_channel.0"), {"channel":2}); 
      expect(mockController.graph.node(NodeId("node.select_channel.0"))!.params["channel"],2);
      await pumpEventQueue();

      // get request to http
      final firstPayload = json.decode(recordedRequests[1].body);
      expect(firstPayload["node_id"], "node.select_channel.0");
      expect(firstPayload["values"], {"channel": 2});

      expect(mockController.graph.node(NodeId("node.select_channel.0"))!.params["channel"],2);
      expect(errorController.visible, false);

    });
    test('does not edit node parameter when API fails', () async 
    {
      var count = 0;
      mockHandler = (request) async {
        if (request.url.path == '/set_params') 
        {
          count = count + 1;
          return http.Response(
            json.encode({
              "status": count == 1 ? "failed" : "completed",
              "downstream_nodes": ["node.select_channel.0"],
              "error": ["failed to do this"],
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
      // create mock controller with two possible nodes, load_image and select_channel
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create new node with overridden addNode
      mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 1);

      // check parameter has default value 0
      expect(mockController.graph.node(NodeId("node.select_channel.0"))!.params["channel"],0);

      // set parameter value to 2
      mockController.setParams(NodeId("node.select_channel.0"), {"channel":2}); 
      expect(mockController.graph.node(NodeId("node.select_channel.0"))!.params["channel"],2);
      await pumpEventQueue();

      // get request to http
      final firstPayload = json.decode(recordedRequests[1].body);
      expect(firstPayload["node_id"], "node.select_channel.0");
      expect(firstPayload["values"], {"channel": 2});

      expect(mockController.graph.node(NodeId("node.select_channel.0"))!.params["channel"],0);
      expect(errorController.visible, true);

    });
    test('does not edit node parameter when connection fails', () async 
    {
      var count = 0;
      mockHandler = (request) async {
        if (request.url.path == '/set_params') 
        {
          count = count + 1;
          return http.Response(
            json.encode({
              "status": "completed",
              "downstream_nodes": ["node.select_channel.0"]
            }),
            count == 1 ? 400:200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
      // create mock controller with two possible nodes, load_image and select_channel
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create new node with overridden addNode
      mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 1);

      // check parameter has default value 0
      expect(mockController.graph.node(NodeId("node.select_channel.0"))!.params["channel"],0);

      // set parameter value to 2
      mockController.setParams(NodeId("node.select_channel.0"), {"channel":2}); 
      expect(mockController.graph.node(NodeId("node.select_channel.0"))!.params["channel"],2);
      await pumpEventQueue();

      // get request to http
      final firstPayload = json.decode(recordedRequests[1].body);
      expect(firstPayload["node_id"], "node.select_channel.0");
      expect(firstPayload["values"], {"channel": 2});

      expect(mockController.graph.node(NodeId("node.select_channel.0"))!.params["channel"],0);
      expect(errorController.visible, true);

    });
    /* REMOVED, no longer updats image listener
    test('check onSetParams updates image listener', () async 
    {
      int notifyCount = 0;
      leftCanvas.addListener(() {
        notifyCount++;
      });


      mockHandler = (request) async {
        if (request.url.path == '/set_params') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
              "downstream_nodes": ["node.select_channel.0"]
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
      // create mock controller with two possible nodes, load_image and select_channel
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create new node with overridden addNode
      mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 1);

      // updates image selection to be created node
      leftCanvas.updateImageSelection(nodeID: "node.select_channel.0", portID: "channel", z: 0);
      expect(notifyCount, 1);

      // set parameter value to 2
      mockController.setParams(NodeId("node.select_channel.0"), {"channel":2}); 
      await pumpEventQueue();

      expect(notifyCount, 2);

    });*/
  });
  group('remove',(){
    test('remove single node', () async
    {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      errorController.visible = false;
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 1);

      mockController.remove(nodes: [NodeId("node.load_image.0")]);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[1].body);

      // check requests are as expected
      expect(firstPayload["nodes"], ["node.load_image.0"]);
      expect(firstPayload["edges"], []);

      // check nodecount reduced to 0
      expect(mockController.graph.nodeCount, 0);
      expect(errorController.visible, false); 

    });
    test('remove multiple nodes', () async
    {
            mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.1
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);

      mockController.remove(nodes: [NodeId("node.load_image.0"), NodeId("node.select_channel.1")]);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[2].body);

      // check requests are as expected
      expect(firstPayload["nodes"], ["node.load_image.0", "node.select_channel.1"]);
      expect(firstPayload["edges"], []);

      // check nodecount reduced to 0
      expect(mockController.graph.nodeCount, 0);
      expect(errorController.visible, false);

    });
    test('remove single edge', () async
    {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.1
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);
      
      // create connection between the three nodes
      mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));

      await pumpEventQueue();
      expect(mockController.graph.edgeCount, 1);
      final edgeToRemove = mockController.graph.edges.first;
      mockController.remove(edges: [edgeToRemove.id]);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[3].body);

      // check requests are as expected
      expect(firstPayload["nodes"], []);
      expect(firstPayload["edges"], [edgeToRemove.id.value]);

      // check edgecount reduced to 0
      expect(mockController.graph.edgeCount, 0);
      expect(errorController.visible, false);

    });
    test('remove multiple edges', () async
    {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.1
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.2
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 3);
      
      // create connection between the three nodes
      mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      
      mockController.connect(
        PortRef(NodeId("node.select_channel.1"), "output_image"),
        PortRef(NodeId("node.select_channel.2"), "input_image"));
        
      await pumpEventQueue();
      expect(mockController.graph.edgeCount, 2);
      final firstEdgeToRemove = mockController.graph.edges.first;
      final secondEdgeToRemove = mockController.graph.edges.last;
      mockController.remove(edges: [firstEdgeToRemove.id,secondEdgeToRemove.id]);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[5].body);

      // check requests are as expected
      expect(firstPayload["nodes"], []);
      expect(firstPayload["edges"], [firstEdgeToRemove.id.value, secondEdgeToRemove.id.value]);

      // check edgecount reduced to 0
      expect(mockController.graph.edgeCount, 0);
      expect(errorController.visible, false);

    });
    test('remove node and edge combinations', () async
    {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.1
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.2
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 3);
      
      // create connection between the three nodes
      mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      
      mockController.connect(
        PortRef(NodeId("node.select_channel.1"), "output_image"),
        PortRef(NodeId("node.select_channel.2"), "input_image"));
        
      await pumpEventQueue();
      expect(mockController.graph.edgeCount, 2);
      final firstEdgeToRemove = mockController.graph.edges.first;
      final secondEdgeToRemove = mockController.graph.edges.last;
      mockController.remove(
        edges: [firstEdgeToRemove.id,secondEdgeToRemove.id],
        nodes: [NodeId("node.load_image.0"), NodeId("node.select_channel.1")]);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[5].body);

      // check requests are as expected
      expect(firstPayload["nodes"], [NodeId("node.load_image.0").value, NodeId("node.select_channel.1").value]);
      expect(firstPayload["edges"], [firstEdgeToRemove.id.value, secondEdgeToRemove.id.value]);

      // check edgecount reduced to 0
      expect(mockController.graph.edgeCount, 0);
      expect(mockController.graph.nodeCount, 1);
      expect(errorController.visible, false);
    });
    test('return removed single node on API failure', () async
    {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "failed",
              "error":["didnt work"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 1);

      mockController.remove(nodes: [NodeId("node.load_image.0")]);
      expect(mockController.graph.nodeCount, 0);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[1].body);

      // check requests are as expected
      expect(firstPayload["nodes"], ["node.load_image.0"]);
      expect(firstPayload["edges"], []);

      // check nodecount reduced to 0
      expect(mockController.graph.nodeCount, 1);
      expect(errorController.visible, true);

    });
    test('return removed multiple nodes on API failure', () async
    {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "failed",
              "error":["didnt work"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.1
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);

      mockController.remove(nodes: [NodeId("node.load_image.0"), NodeId("node.select_channel.1")]);
      expect(mockController.graph.nodeCount, 0);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[2].body);

      // check requests are as expected
      expect(firstPayload["nodes"], ["node.load_image.0", "node.select_channel.1"]);
      expect(firstPayload["edges"], []);

      // check nodecount reduced to 0
      expect(mockController.graph.nodeCount, 2);
      expect(errorController.visible, true);  
    });
    test('return removed single edge on API failure', () async
    {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "failed",
              "error":["didnt work"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.1
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);
      
      // create connection between the three nodes
      mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));

      await pumpEventQueue();
      expect(mockController.graph.edgeCount, 1);
      final edgeToRemove = mockController.graph.edges.first;
      mockController.remove(edges: [edgeToRemove.id]);
      expect(mockController.graph.edgeCount, 0);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[3].body);

      // check requests are as expected
      expect(firstPayload["nodes"], []);
      expect(firstPayload["edges"], [edgeToRemove.id.value]);

      // check edgecount reduced to 0
      expect(mockController.graph.edgeCount, 1);
      expect(errorController.visible, true);
    });
    test('return removed multiple edges on API failure', () async
    {
        mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "failed",
              "error":["didnt work"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.1
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.2
      await pumpEventQueue();
      
      // create connection between the three nodes
      mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      
      mockController.connect(
        PortRef(NodeId("node.select_channel.1"), "output_image"),
        PortRef(NodeId("node.select_channel.2"), "input_image"));
        
      await pumpEventQueue();
      expect(mockController.graph.edgeCount, 2);
      final firstEdgeToRemove = mockController.graph.edges.first;
      final secondEdgeToRemove = mockController.graph.edges.last;
      mockController.remove(edges: [firstEdgeToRemove.id,secondEdgeToRemove.id]);
      expect(mockController.graph.edgeCount, 0);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[5].body);

      // check requests are as expected
      expect(firstPayload["nodes"], []);
      expect(firstPayload["edges"], [firstEdgeToRemove.id.value, secondEdgeToRemove.id.value]);

      // check edgecount reduced to 0
      expect(mockController.graph.edgeCount, 2);
      expect(errorController.visible, true);
    });
    test('return removed egde and node combination on API failure', () async
    {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "failed",
              "error":["didnt work"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.1
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.2
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 3);
      
      // create connection between the three nodes
      mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      
      mockController.connect(
        PortRef(NodeId("node.select_channel.1"), "output_image"),
        PortRef(NodeId("node.select_channel.2"), "input_image"));
        
      await pumpEventQueue();
      expect(mockController.graph.edgeCount, 2);
      final firstEdgeToRemove = mockController.graph.edges.first;
      final secondEdgeToRemove = mockController.graph.edges.last;
      mockController.remove(
        edges: [firstEdgeToRemove.id,secondEdgeToRemove.id],
        nodes: [NodeId("node.load_image.0"), NodeId("node.select_channel.1")]);
      expect(mockController.graph.edgeCount, 0);
      expect(mockController.graph.nodeCount, 1);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[5].body);

      // check requests are as expected
      expect(firstPayload["nodes"], [NodeId("node.load_image.0").value, NodeId("node.select_channel.1").value]);
      expect(firstPayload["edges"], [firstEdgeToRemove.id.value, secondEdgeToRemove.id.value]);

      // check edgecount reduced to 0
      expect(mockController.graph.edgeCount, 2);
      expect(mockController.graph.nodeCount, 3);
      expect(errorController.visible, true);

    });
    test('return removed single node on connection failure', () async
      {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            400,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 1);

      mockController.remove(nodes: [NodeId("node.load_image.0")]);
      expect(mockController.graph.nodeCount, 0);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[1].body);

      // check requests are as expected
      expect(firstPayload["nodes"], ["node.load_image.0"]);
      expect(firstPayload["edges"], []);

      // check nodecount reduced to 0
      expect(mockController.graph.nodeCount, 1);
      expect(errorController.visible, true);

    });

    test('return removed multiple nodes on connection failure', () async
    {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            400,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.1
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);

      mockController.remove(nodes: [NodeId("node.load_image.0"), NodeId("node.select_channel.1")]);
      expect(mockController.graph.nodeCount, 0);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[2].body);

      // check requests are as expected
      expect(firstPayload["nodes"], ["node.load_image.0", "node.select_channel.1"]);
      expect(firstPayload["edges"], []);

      // check nodecount reduced to 0
      expect(mockController.graph.nodeCount, 2);
      expect(errorController.visible, true);

    });
    test('return removed single edge on connection failure', () async
    {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            400,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.1
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);
      
      // create connection between the three nodes
      mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));

      await pumpEventQueue();
      expect(mockController.graph.edgeCount, 1);
      final edgeToRemove = mockController.graph.edges.first;
      mockController.remove(edges: [edgeToRemove.id]);
      expect(mockController.graph.edgeCount, 0);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[3].body);

      // check requests are as expected
      expect(firstPayload["nodes"], []);
      expect(firstPayload["edges"], [edgeToRemove.id.value]);

      // check edgecount reduced to 0
      expect(mockController.graph.edgeCount, 1);
      expect(errorController.visible, true);

    });
    test('return removed multiple edges on connection failure', () async
    {
        mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            400,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.1
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.2
      await pumpEventQueue();
      
      // create connection between the three nodes
      mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      
      mockController.connect(
        PortRef(NodeId("node.select_channel.1"), "output_image"),
        PortRef(NodeId("node.select_channel.2"), "input_image"));
        
      await pumpEventQueue();
      expect(mockController.graph.edgeCount, 2);
      final firstEdgeToRemove = mockController.graph.edges.first;
      final secondEdgeToRemove = mockController.graph.edges.last;
      mockController.remove(edges: [firstEdgeToRemove.id,secondEdgeToRemove.id]);
      expect(mockController.graph.edgeCount, 0);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[5].body);

      // check requests are as expected
      expect(firstPayload["nodes"], []);
      expect(firstPayload["edges"], [firstEdgeToRemove.id.value, secondEdgeToRemove.id.value]);

      // check edgecount reduced to 0
      expect(mockController.graph.edgeCount, 2);
      expect(errorController.visible, true);
    });
    test('return removed egde and node combination on connection failure', () async
    {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            400,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.1
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.2
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 3);
      
      // create connection between the three nodes
      mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      
      mockController.connect(
        PortRef(NodeId("node.select_channel.1"), "output_image"),
        PortRef(NodeId("node.select_channel.2"), "input_image"));
        
      await pumpEventQueue();
      expect(mockController.graph.edgeCount, 2);
      final firstEdgeToRemove = mockController.graph.edges.first;
      final secondEdgeToRemove = mockController.graph.edges.last;
      mockController.remove(
        edges: [firstEdgeToRemove.id,secondEdgeToRemove.id],
        nodes: [NodeId("node.load_image.0"), NodeId("node.select_channel.1")]);
      expect(mockController.graph.edgeCount, 0);
      expect(mockController.graph.nodeCount, 1);
      await pumpEventQueue();
      
      // get request to http
      final firstPayload = json.decode(recordedRequests[5].body);

      // check requests are as expected
      expect(firstPayload["nodes"], [NodeId("node.load_image.0").value, NodeId("node.select_channel.1").value]);
      expect(firstPayload["edges"], [firstEdgeToRemove.id.value, secondEdgeToRemove.id.value]);

      // check edgecount reduced to 0
      expect(mockController.graph.edgeCount, 2);
      expect(mockController.graph.nodeCount, 3);
      expect(errorController.visible, true);

    });
  });
  group('undo/redo', () {
    test('undo/redo addNode', () async{
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      errorController.visible = false;
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 1);

      // check undo removes node
      mockController.undo();
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 0);

      // check redo adds node back
      mockController.redo();
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 1);

      // get request to http
      final undoPayload = json.decode(recordedRequests[1].body);
      final redoPayload = json.decode(recordedRequests[2].body);

      // check requests are as expected
      expect(undoPayload["nodes"], ["node.load_image.0"]);
      expect(redoPayload["id"], "node.load_image.0");
      expect(errorController.visible, false);

    });
    test('undo/redo addConenctions', () async{

      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
              "error": ["broken"]
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      errorController.visible = false;
      // create mock controller with two possible nodes, load_image and select_channel
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0));
      mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);

      // create connection between the two nodes
      final connection = mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      await pumpEventQueue();
      expect(mockController.graph.edgeCount, 1);
      final edgeId = connection!.id;

      // check undo removes connection
      mockController.undo();
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);
      expect(mockController.graph.edgeCount, 0);
      
      // check redo adds connection back
      mockController.redo();
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);
      expect(mockController.graph.edgeCount, 1);

      // get request to http
      final undoPayload = json.decode(recordedRequests[3].body);
      final redoPayload = json.decode(recordedRequests[4].body);

      // check requests are as expected
      expect(undoPayload["edges"], [edgeId]);
      expect(redoPayload["id"], edgeId);
      expect(errorController.visible, false);



    });
    test('undo/redo setParams', () async{
      mockHandler = (request) async {
        if (request.url.path == '/set_params') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
              "downstream_nodes": ["node.select_channel.0"]
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
      // create mock controller with two possible nodes, load_image and select_channel
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create new node with overridden addNode
      mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 1);

      // check parameter has default value 0
      expect(mockController.graph.node(NodeId("node.select_channel.0"))!.params["channel"],0);

      // set parameter value to 2
      mockController.setParams(NodeId("node.select_channel.0"), {"channel":2}); 
      await pumpEventQueue();
      expect(mockController.graph.node(NodeId("node.select_channel.0"))!.params["channel"],2);

      // check undo reverts parameter value to 0
      mockController.undo();
      await pumpEventQueue();
      expect(mockController.graph.node(NodeId("node.select_channel.0"))!.params["channel"],0);

      // check redo sets parameter value back to 2
      mockController.redo();
      await pumpEventQueue();
      expect(mockController.graph.node(NodeId("node.select_channel.0"))!.params["channel"],2);

      // get request to http
      final undoPayload = json.decode(recordedRequests[2].body);
      final redoPayload = json.decode(recordedRequests[3].body);
      expect(undoPayload["node_id"], "node.select_channel.0");
      expect(undoPayload["values"], {"channel": 0});
      expect(redoPayload["node_id"], "node.select_channel.0");
      expect(redoPayload["values"], {"channel": 2});
      expect(errorController.visible, false);

    });
    test('undo/redo remove', () async{
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/remove') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      errorController.visible = false;
      // create mock controller with three possible nodes, load_image and 2 select_channels
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0)); // node.load_image.0
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.1
      mockController.addNode("select_channel", position: Offset(0, 0)); // node.select_channel.2
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 3);
      
      // create connection between the three nodes
      final firstConnection = mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      
      final secondConnection = mockController.connect(
        PortRef(NodeId("node.select_channel.1"), "output_image"),
        PortRef(NodeId("node.select_channel.2"), "input_image"));
      await pumpEventQueue();
      expect(mockController.graph.edgeCount, 2);

      mockController.remove(
        edges: [firstConnection!.id,secondConnection!.id],
        nodes: [NodeId("node.load_image.0"), NodeId("node.select_channel.1")]);
      await pumpEventQueue();
      expect(mockController.graph.edgeCount, 0);
      expect(mockController.graph.nodeCount, 1);

      // check undo restores nodes and edges
      mockController.undo();
      await pumpEventQueue();
      expect(mockController.graph.edgeCount, 2);
      expect(mockController.graph.nodeCount, 3);

      // check redo restores nodes and edges
      mockController.redo();
      await pumpEventQueue();
      expect(mockController.graph.edgeCount, 0);
      expect(mockController.graph.nodeCount, 1);
      
      // get request to http
      final undoPayloadAddNode1 = json.decode(recordedRequests[6].body);
      final undoPayloadAddNode2 = json.decode(recordedRequests[7].body);
      final undoPayloadAddConnection1 = json.decode(recordedRequests[8].body);
      final undoPayloadAddConnection2 = json.decode(recordedRequests[9].body);

      final redoPayload = json.decode(recordedRequests[10].body);

      // check requests are as expected
      expect(undoPayloadAddNode1["id"], "node.load_image.0");
      expect(undoPayloadAddNode2["id"], "node.select_channel.1");
      expect(undoPayloadAddConnection1["id"], firstConnection.id);
      expect(undoPayloadAddConnection2["id"], secondConnection.id);
      expect(redoPayload["nodes"], [NodeId("node.load_image.0").value, NodeId("node.select_channel.1").value]);
      expect(redoPayload["edges"], [firstConnection.id, secondConnection.id]);
      expect(errorController.visible, false);
    });

  });
  group('onClear', (){
    test('all onClear with completed status from API',() async {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/clear') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      errorController.visible = false;
      // create mock controller with two possible nodes, load_image and select_channel
      final mockController = CustomNodeEditorController(registry: mockRegistry);

            // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0));
      mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();
      

      // create connection between the two nodes
      mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      
      // check nodes and connections made
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);
      expect(mockController.graph.edgeCount, 1);

      // clear graph
      mockController.onClear();
      await pumpEventQueue();

      // check nodes and connections gone
      expect(mockController.graph.nodeCount, 0);
      expect(mockController.graph.edgeCount, 0);     
      
    });
     test('all onClear with completed failed from API',() async {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/clear') 
        {
          return http.Response(
            json.encode({
              "status": "failed",
              "error":["error"]
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      errorController.visible = false;
      // create mock controller with two possible nodes, load_image and select_channel
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0));
      mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();
      

      // create connection between the two nodes
      mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      
      // check node and connection present
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);
      expect(mockController.graph.edgeCount, 1);

      // call onclear with mock "failed" response from API
      mockController.onClear();
      await pumpEventQueue();

      // check nodes and edge are still there
      expect(mockController.graph.nodeCount, 2);
      expect(mockController.graph.edgeCount, 1);     
      
    });
  });
  group('onLoad', (){
    test('all onLoad with completed status from API',() async {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/load') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      errorController.visible = false;
      // create mock controller with two possible nodes, load_image and select_channel
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0));
      mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();

      // create connection between the two nodes
      mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      
      // check nodes and connections made
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);
      expect(mockController.graph.edgeCount, 1);

      // load pipeline file
      final file = File(".\\test\\pipeline.pip");
      if (await file.exists())
      {
        // get data in correct format
        final input = await file.readAsString();
        final logicJson = input.split("****")[0];
        final designJson = input.split("****")[1];
        final logic = LogicDocument.fromJsonString(logicJson);
        final design = DesignDocument.fromJsonString(designJson);
        // calls controller.onLoad to load graph on sucesfful API response
        mockController.onLoad(logic, design);
      }
      await pumpEventQueue();

      // check nodes and connections loaded
      expect(mockController.graph.nodeCount, 3);
      expect(mockController.graph.edgeCount, 2);     
      
    });
     test('all onLoad with completed failed from API',() async {
      mockHandler = (request) async {
        if (request.url.path == '/add_connection') 
        {
          return http.Response(
            json.encode({
              "status": "completed"
            }),
            200,
          );
        }
        else if (request.url.path == '/new_node') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "node": body["id"],
            }),
            200,
          );
        }
        else if (request.url.path == '/load') 
        {
          return http.Response(
            json.encode({
              "status": "failed",
              "error":["error"]
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
        
      };
      errorController.visible = false;
      // create mock controller with two possible nodes, load_image and select_channel
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      mockController.addNode("load_image", position: Offset(0, 0));
      mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();
      

      // create connection between the two nodes
      mockController.connect(
        PortRef(NodeId("node.load_image.0"), "image"),
        PortRef(NodeId("node.select_channel.1"), "input_image"));
      
      // check node and connection present
      await pumpEventQueue();
      expect(mockController.graph.nodeCount, 2);
      expect(mockController.graph.edgeCount, 1);

      // load pipeline file
      final file = File(".\\test\\pipeline.pip");
      if (await file.exists())
      {
        // get data in correct format
        final input = await file.readAsString();
        final logicJson = input.split("****")[0];
        final designJson = input.split("****")[1];
        final logic = LogicDocument.fromJsonString(logicJson);
        final design = DesignDocument.fromJsonString(designJson);
        // calls controller.onLoad to load graph on sucesfful API response
        mockController.onLoad(logic, design);
      }
      await pumpEventQueue();

      // check nodes and connections not loaded
      expect(mockController.graph.nodeCount, 2);
      expect(mockController.graph.edgeCount, 1);     
      
    });
  });
}
/*
|onClear|Call onClear with failed status from API| graph not cleared|
|onLoad|Call onLoad with completed status from API| graph loaded|
|onLoad|Call onLoad with failed status from API| graph not loaded|*/