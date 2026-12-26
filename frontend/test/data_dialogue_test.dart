import 'package:http/http.dart' as http;
import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/app_http.dart';
import 'package:frontend/data_dialogue.dart';
import 'package:frontend/notifiers.dart';
import 'package:http/testing.dart';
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

  group('getDataData',(){
    test('getDataData returns expected values for table data', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/data') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
              "data": {"output":"z,segment,area\r\n0,0,5\r\n0,1,12\r\n1,0,7\r\n1,1,15\r\n"},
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
      expect(data!.id,"output");
      expect(data.headers, ["z","segment","area"]);
      expect(data.data, [[0,0,5],[0,1,12],[1,0,7],[1,1,15]]); 

      expect(errorController.visible, false);

    });
    test('getDataData returns expected values for value data', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/data') 
        {
          return http.Response(
            json.encode({
              "status": "completed",
              "data": {'output': 5},
              "error":[],
              "format": "value"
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
      expect(data!.id,"output");
      expect(data.data, 5); 
      expect(data.format, "value"); 

      expect(errorController.visible, false);
    });
    test('getDataData returns expected values for array data', () async 
    {
      // leave for now - array data may be removed in favour of table data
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

}