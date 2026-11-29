import 'package:frontend/graph_canvas.dart';
import 'package:http/http.dart' as http;
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/main.dart';
import 'package:frontend/app_http.dart';
import 'package:http/testing.dart';
import 'package:node_program_editor/node_program_editor.dart';
import 'dart:convert';

void main() {
  late List<http.Request> recordedRequests;
  late Future<http.Response> Function(http.Request) mockHandler;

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
      // create mock controller with two possible nodes, test_load_image and select_channel
      final mockRegistry = NodeRegistry(definitions: 
      [
        NodeDefinition(
          type: "test_load_image", 
          title: "Test Load Image",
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
              ParamSpec("channel", IntParam())
            ]
            )
        ]
      );
      final mockController = CustomNodeEditorController(registry: mockRegistry);

      // create two new nodes with overridden addNode
      final firstNode = mockController.addNode("test_load_image", position: Offset(0, 0));
      final secondNode = mockController.addNode("select_channel", position: Offset(0, 0));
      await pumpEventQueue();

      // check addNode override id working as expected
      expect(firstNode.id.value, "node.test_load_image.0");
      expect(secondNode.id.value, "node.select_channel.1");
      expect(mockController.identifier, 2);

      expect(recordedRequests.length, 2);
      final firstPayload = json.decode(recordedRequests[0].body);
      expect(firstPayload["image_operation"], "test_load_image");
      expect(firstPayload["id"], "node.test_load_image.0");


      expect(mockController.graph.nodeCount, 2);

        
    });
    test('removes node when API rejects', () async { print("Hello"); });
    test('removes node when API doesnt return 200', () async { print("Hello"); });
  });
  testWidgets('Your test here', (tester) async {
    // Any call from CustomNodeEditorController, graph_canvas.dart, 
    // or your ImageCanvas automatically hits your MockClient!
  });
}
