import 'dart:async';
import 'dart:convert';
import 'package:material_ui/material_ui.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:frontend/app_http.dart';
import 'package:frontend/main.dart';
import 'package:frontend/notifiers.dart';

void main() {
  late http.Client originalClient;
  late StreamController<List<int>> sseStreamController;

  setUp(() {
    // reset errorController
    errorController.visible = false;
    errorController.title = null;
    errorController.message = null;
    errorController.details = [];

    // setup broadcast controller
    originalClient = AppHttp.client;
    sseStreamController = StreamController<List<int>>.broadcast();

    AppHttp.client = MockClient.streaming((request, bodyStream) async {
      if (request.url.path.endsWith('/update_response')) {
        return http.StreamedResponse(sseStreamController.stream, 200);
      }
      return http.StreamedResponse(const Stream.empty(), 200);
    });
  });

  tearDown(() async {
    await sseStreamController.close();
    AppHttp.client = originalClient;
  });

  testWidgets('MyHomePage stream listener calls popDialogue on incoming SSE error', (tester) async {
    // set up viewport
    tester.view.physicalSize = const Size(1920, 1080);
    tester.view.devicePixelRatio = 1.0;
    addTearDown(tester.view.resetPhysicalSize);
    addTearDown(tester.view.resetDevicePixelRatio);

    // sets up MyHomePage widget
    await tester.pumpWidget(const MaterialApp(home: MyHomePage(title: 'Test')));
    await tester.pump();

    // push data to sseStremController
    sseStreamController.add(utf8.encode('data: {"status": "failed", "errors": ["Invalid image format"], "downstream_nodes": []}\n\n'));
    await tester.pump();

    // check the errorController is visible
    expect(errorController.visible, isTrue);
    expect(errorController.title, 'Update Error');
    expect(errorController.details, ['Invalid image format']);
  });
}
