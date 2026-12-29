import 'dart:async';
import 'dart:convert';
import 'package:flutter/gestures.dart';
import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:frontend/app_http.dart';
import 'package:frontend/graph_canvas.dart';
import 'package:frontend/notifiers.dart';
import 'package:node_program_editor/node_program_editor.dart';

// Import WorkflowCanvas, leftCanvas, rightCanvas, AppHttp, and your node/type models

void main() {
  setUp(() {
    // Auto-confirm /new_node so dragging a node from NodePalette keeps it on the canvas
    AppHttp.client = MockClient((request) async {
      if (request.url.path == '/new_node') {
        final body = json.decode(request.body);
        return http.Response(
          json.encode({"status": "completed", "node": body["id"]}),
          200,
        );
      }
      return http.Response('{}', 200);
    });
  });

  tearDown(() {
    AppHttp.client = http.Client();
  });

  testWidgets('WorkflowCanvas loads _initDataFuture and renders NodeCanvas + NodePalette',
      (WidgetTester tester) async 
  {
    tester.view.physicalSize = const Size(1920, 1080);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);

    // Use a Completer for _initDataFuture
    final completer = Completer<List<dynamic>>();

    await tester.pumpWidget(
      MaterialApp(
        theme: ThemeData(colorScheme: .fromSeed(seedColor: Colors.grey),),
        builder: (BuildContext context, Widget? child) {
          // ignore: deprecated_member_use
          return MaterialUiCompatibilityBridge(child: child!);},
        home: WorkflowCanvas(initDataFuture: completer.future),
      ),
    );

    // check loading spinner shows while waiting and no other widgets
    expect(find.byType(CircularProgressIndicator), findsOneWidget);
    expect(find.byType(NodeCanvas), findsNothing);
    expect(find.byType(NodePalette), findsNothing);

    // create data to complete initDataFuture
    final mockNodeDefs = {
      'select_channel': NodeDescription.setup(
        id: 'select_channel',
        name: 'Select channel',
        category: 'Selection',
        tags: ['imageOutput'],
        docs: '',
        alerts: '',
        ports: {},
        parameters: {},
      ),
    };
    final mockTypes = <TypeListItem>[TypeListItem.fromDict({"color":"#FFFFFF", "name": "ImageInt", "compatibleWith": []})];


    completer.complete([mockNodeDefs, mockTypes]);
    await tester.pumpAndSettle();

    // check  NodeCanvas & NodePalette are present and the loading indicator are not
    expect(find.byType(CircularProgressIndicator), findsNothing);
    expect(find.byType(NodeCanvas), findsOneWidget);
    expect(find.byType(NodePalette), findsOneWidget);

    // check select channel node is in palette and not the canvas
    expect(find.descendant(of: find.byType(NodePalette),matching: find.text('Select channel'),), findsOneWidget);
    expect(find.descendant(of: find.byType(NodeCanvas),matching: find.text('Select channel'),),findsNothing,);
  });
  testWidgets('showNode updates leftCanvas when View Left is clicked in node menu',
      (WidgetTester tester) async {

    // set up fake node definition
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

    // set up canvas and palette with mock nodes
    await tester.pumpWidget(
      MaterialApp(
        theme: ThemeData(colorScheme: .fromSeed(seedColor: Colors.grey),),
        builder: (BuildContext context, Widget? child) {
          // ignore: deprecated_member_use
          return MaterialUiCompatibilityBridge(child: child!);},
        home: WorkflowCanvas(
          initDataFuture: Future.value([mockNodeDefs, mockTypes]), // Replace <dynamic> with your PortType model class
        ),
      ),
    );
    await tester.pumpAndSettle();

    // drag "Select channel" node from NodePalette to NodeCanvas
    final paletteItem = find.descendant(
      of: find.byType(NodePalette),
      matching: find.text('Select channel'),
    );
    await tester.drag(paletteItem, const Offset(-400, 0));
    await tester.pumpAndSettle();

    // right-click the node on NodeCanvas to open its context menu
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

    // check that leftCanvas updated
    expect(leftCanvas.nodeID, 'node.select_channel.0');
    expect(leftCanvas.portID, 'port.output_image');
    expect(leftCanvas.z, 0);
  });

}