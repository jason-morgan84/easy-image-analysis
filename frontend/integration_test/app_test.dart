import 'dart:io';

import 'package:flutter/gestures.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:node_program_editor/node_program_editor.dart'; // Use your actual import
import 'package:frontend/main.dart' as app;

void main() {
  // Initializes the real OS window & binding instead of the headless test binding
  HttpOverrides.global = null;
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();

  testWidgets('Smoke test: test basic functionality with active API and frontend',
      (WidgetTester tester) async {
    // 1. Launch your real app (which hits http://127.0.0.1:8000 for node/type definitions)
    app.main();
    await tester.pumpAndSettle();

    // 2. Verify initial node definitions loaded from the real Python API
    expect(find.byType(NodeCanvas), findsOneWidget);
    expect(find.byType(NodePalette), findsOneWidget);

    // Drag "Load Image" onto the canvas
    final paletteLoad = find.descendant(
      of: find.byType(NodePalette),
      matching: find.text('Load Image'),
    );
    await tester.drag(paletteLoad, const Offset(-300, -300));
    await tester.pumpAndSettle();

    // check for no error dialog
    expect(find.widgetWithText(AlertDialog, 'Error'), findsNothing);

    final loadNode = find.descendant(
      of: find.byType(NodeCanvas),
      matching: find.text('Load Image'),
    );
    expect(loadNode, findsOneWidget);

    // Drag "Select Channel Image" onto the canvas
    final paletteSelect = find.descendant(
      of: find.byType(NodePalette),
      matching: find.text('Select Channel'),
    );
    await tester.drag(paletteSelect, const Offset(-310, 100));
    await tester.pumpAndSettle();

    // check for no error dialog
    expect(find.widgetWithText(AlertDialog, 'Error'), findsNothing);

    final selectNode = find.descendant(
      of: find.byType(NodeCanvas),
      matching: find.text('Select Channel'),
    );
    expect(selectNode, findsOneWidget);

    // create connection between them
    // Get each nodes bounding box
    final loadImageRect = tester.getRect(loadNode);
    final selectChannelRect = tester.getRect(selectNode);

    // get port positions (horizontal centre, vertical top/bottom + slight offset to hit port and not drag whole node)
    final startPort = Offset(loadImageRect.center.dx, loadImageRect.bottom + 20);
    final endPort = Offset(selectChannelRect.center.dx, selectChannelRect.top);

    // drag from output port to input port
    await tester.timedDragFrom(
      startPort,
      endPort - startPort, // Drag delta vector (dx, dy)
      const Duration(milliseconds: 300),
    );
    await tester.pumpAndSettle();
    // check for no error dialog
    expect(find.widgetWithText(AlertDialog, 'Error'), findsNothing);

    // set load image as left canvas
    await tester.tap(loadNode, buttons: kSecondaryButton);
    await tester.pumpAndSettle();
    await tester.tap(find.text('View Left'));
    await tester.pumpAndSettle();

    // check for no error dialog
    expect(find.widgetWithText(AlertDialog, 'Error'), findsNothing);

    // set select channel as right canvas
    await tester.tap(selectNode, buttons: kSecondaryButton);
    await tester.pumpAndSettle();
    await tester.tap(find.text('View Right'));
    await tester.pumpAndSettle();
    
    // check for no error dialog
    expect(find.widgetWithText(AlertDialog, 'Error'), findsNothing);
    

    // change Select Channel parameter
    await tester.tap(selectNode);
    await tester.pump(const Duration(milliseconds: 50));
    await tester.tap(selectNode);
    await tester.pumpAndSettle();

    await tester.enterText(find.widgetWithText(TextField, '0'), '2');
    await tester.testTextInput.receiveAction(TextInputAction.done);
    await tester.pump();

    await tester.tap(find.text('Apply'));
    await tester.pumpAndSettle();

    // check for no error dialog
    expect(find.widgetWithText(AlertDialog, 'Error'), findsNothing);

    // click left canvas lock button
    await tester.tap(find.byKey(const Key('lock_button_left_canvas')));
    await tester.pumpAndSettle();

    // check for no error dialog
    expect(find.widgetWithText(AlertDialog, 'Error'), findsNothing);


  });
}