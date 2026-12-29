import 'dart:async';
import 'dart:convert';
import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:frontend/app_http.dart';
import 'package:frontend/image_canvas.dart';
import 'package:frontend/notifiers.dart';
import 'package:frontend/graph_canvas.dart';
import 'package:node_program_editor/node_program_editor.dart';
import 'package:flutter/gestures.dart';
void main() {
  late Future<http.Response> Function(http.Request) mockHandler;
  late List<http.Request> recordedRequests;
  const String valid1x1PngBase64 ='iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGP4z8DwHwAFAAH/iZk9HQAAAABJRU5ErkJggg==';

  setUp(() {
    // Auto-confirm /new_node so dragging a node from NodePalette keeps it on the canvas
    recordedRequests = [];
    mockHandler = (request) async => http.Response('{}', 200);
    AppHttp.client = MockClient((request) async {
      recordedRequests.add(request);
      return mockHandler(request);
    });
  });

  tearDown(() {
    AppHttp.client = http.Client();
  });

  testWidgets('ImageCanvas loads z-stack image data and renders the image',
      (WidgetTester tester) async 
  {
    tester.view.physicalSize = const Size(1920, 1080);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);
    mockHandler = (request) async {
        if (request.url.path == '/image') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
              "z_max": 5,
              "c_max": 3,
              "image_bytes": valid1x1PngBase64,
            }),
            200,
          );
        }
        else if (request.url.path == '/set_params') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
              "downstream_nodes": ["node.select_channel.0"]
            }),
            200,
          );
        }
        else if (request.url.path == '/add_connection') 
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
        else if (request.url.path == '/image') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
              "z_max": 4,
              "c_max": 3,
              "image_bytes": valid1x1PngBase64,
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
    // set up canvas values
    leftCanvas.isMock = false;
    leftCanvas.nodeID = "test";
    leftCanvas.portID = "test";
    
    final mockNodeDefs = {
      'select_channel': NodeDescription.fromDict({
        'id': 'select_channel',
        'name': 'Select channel',
        'category': 'Selection',
        'docs': '',
        'alerts': '',
        'ports': [{
          'name': 'output_image',
          'id': 'port.output_image',
          'dtype': 'ImageInt',
          'is_input': false,
          'user_input_method': "",
          'user_input_options':{}}],
        'parameters': [{
          'id': 'parameter.channel',
          'name': 'Channel',
          'user_input_method': 'integer',
          'user_input_options': {'default': 0}}],
      })
    };

    final mockTypes = <TypeListItem>[TypeListItem.fromDict({"color":"#FFFFFF", "name": "ImageInt", "compatibleWith": []})];



    final completer = Completer<List<dynamic>>();
    await tester.pumpWidget(
      MaterialApp(
        theme: ThemeData(colorScheme: .fromSeed(seedColor: Colors.grey),),
        builder: (BuildContext context, Widget? child) {
          // ignore: deprecated_member_use
          return MaterialUiCompatibilityBridge(child: child!);},
        home: Scaffold(
          body: Row(
            children: [
              ListenableBuilder(
                listenable: leftCanvas,
                builder: (context, _) => ImageCanvas(imageController: leftCanvas),
              ),
              SizedBox(
                width: 600,
                height: 512,
                child: WorkflowCanvas(initDataFuture: completer.future)
              ),
            ],
          ),
        ),
      ),
    );
    completer.complete([mockNodeDefs, mockTypes]);
    await tester.pumpAndSettle();

    // add node to graph canvas
    final paletteItem = find.descendant(
      of: find.byType(NodePalette),
      matching: find.text('Select channel'),
    );
    await tester.drag(paletteItem, const Offset(-400, 0));
    await tester.pumpAndSettle();

    // right click canvas node to open context menu
    final canvasNode = find.descendant(
      of: find.byType(NodeCanvas),
      matching: find.text('Select channel'),
    );
    expect(canvasNode, findsOneWidget);
    await tester.tap(canvasNode, buttons: kSecondaryButton);
    await tester.pumpAndSettle();

    // click "View Left" to trigger showNode(node.id, "left")
    expect(find.text('View Left'), findsOneWidget);
    await tester.tap(find.text('View Left'));
    await tester.pumpAndSettle();

    // open edit menu (double click) then change channel paramter to 2 then apply
    await tester.tap(canvasNode, buttons: kSecondaryButton);
    await tester.pumpAndSettle();
    expect(find.text('Edit'), findsOneWidget);
    await tester.tap(find.text('Edit'));
    await tester.pumpAndSettle();

    await tester.enterText(find.text('0'), '2');
    await tester.testTextInput.receiveAction(TextInputAction.done);
    await tester.pump();

    await tester.tap(find.text('Apply'));
    await tester.pumpAndSettle();



    // check that the most recent request was to set_params on parameter change
    final payload = json.decode(recordedRequests[3].body);
    expect(payload["node_id"],"node.select_channel.0");
    expect(payload["values"]["parameter.channel"],2);
  });
}




