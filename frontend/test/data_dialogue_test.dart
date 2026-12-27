import 'dart:ui';

import 'package:material_ui/material_ui.dart';
import 'package:http/http.dart' as http;
import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/app_http.dart';
import 'package:frontend/data_dialogue.dart';
import 'package:frontend/notifiers.dart';
import 'package:http/testing.dart';
import 'dart:convert';
import 'package:flutter/src/widgets/_window.dart';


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

  group('getDataData',(){
    test('getDataData returns expected values for dataframe data', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/data') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
              "data": "z,segment,area\r\n0,0,5\r\n0,1,12\r\n1,0,7\r\n1,1,15\r\n",
              "error":[],
              "format": "table"
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
      errorController.visible=false;

      final DataData? data = await getDataData(
        nodeID: "test.node",
        portID: "test.port");

      // check payload is as expected
      final payload = json.decode(recordedRequests[0].body);
      expect(payload["node"],"test.node");
      expect(payload["port"],"test.port");

      // check returned ImageData class is as expected
      expect(data!.headers, ["z","segment","area"]);
      expect(data.data, [[0,0,5],[0,1,12],[1,0,7],[1,1,15]]); 

      expect(errorController.visible, false);

    });
    
    test('getDataData shows error dialogue when API fails to return data', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/data') 
        {
          return http.Response(
            json.encode({
              "status": "failed",
              "error":["Error happened"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
      errorController.visible=false;

      await getDataData(
        nodeID: "test.node",
        portID: "test.port");

      // check payload is as expected
      final payload = json.decode(recordedRequests[0].body);
      expect(payload["node"],"test.node");
      expect(payload["port"],"test.port");

      // check returned ImageData class is as expected
      expect(errorController.visible, true);
    });
    test('getImageData shows error dialogue when connection fails', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/data') 
        {
          return http.Response(
            json.encode({
              "status": "failed",
              "error":["Error happened"],
            }),
            404,
          );
        }
        return http.Response('Not Found', 404);
      };
      errorController.visible=false;

      await getDataData(
        nodeID: "test.node",
        portID: "test.port");

      // check payload is as expected
      final payload = json.decode(recordedRequests[0].body);
      expect(payload["node"],"test.node");
      expect(payload["port"],"test.port");

      // check returned ImageData class is as expected
      expect(errorController.visible, true);
    });
  });
  group('DataWindowContent widget tests',(){
    testWidgets('DataWindowContent widget works as expected with sample data',(WidgetTester tester) async 
    {
      // set up sample DataData class and DialogWindowController
      final sampleData = DataData.sample();
      final mockController = DialogWindowController(size: const Size(100, 100));

      // create the widget
      await tester.pumpWidget(
        DataWindowContent(
          dataWindowController: mockController,
          title: 'Test Window',
          content: sampleData,
        ),
      );

      // check the DataTable exists
      final dataTableFinder = find.byType(DataTable);
      expect(dataTableFinder, findsOneWidget);

      // check the right number of columns/rows are present
      final DataTable table = tester.widget(dataTableFinder);
      expect(table.columns.length, 3);
      expect(table.rows.length, 4);

      // check the header row is correct
      expect(find.text('c'), findsOneWidget);
      expect(find.text('z'), findsOneWidget);
      expect(find.text('threshold'), findsOneWidget);
      // check the right cell values are present
      expect(find.text('0'), findsExactly(4));
      expect(find.text('1'), findsExactly(4));
      expect(find.text('2'), findsOneWidget);
      expect(find.text('3'), findsOneWidget);
      expect(find.text('4'), findsOneWidget);
      expect(find.text('5'), findsOneWidget);

    }
    );
  }
  );
}

