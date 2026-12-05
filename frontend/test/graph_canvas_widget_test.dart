import 'dart:async';
import 'dart:convert';
import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:frontend/app_http.dart';
import 'package:frontend/graph_canvas.dart';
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
        docs: '',
        alerts: '',
        ports: {},
        parameters: {},
      ),
    };
    final mockTypes = <TypeListItem>[];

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
  });

}