import 'package:http/http.dart' as http;
import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/app_http.dart';
import 'package:frontend/image_canvas.dart';
import 'package:http/testing.dart';
import 'dart:convert';
import 'dart:typed_data';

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
  test('getImageData returns expected values', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/image') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "z_max": 5,
              "c_max": 3,
              "image_bytes": base64Encode(Uint8List.fromList(List.generate(512 * 512, (index) => index % 256))),
              "node": body["id"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
      final ImageData image = await getImageData("test_node", "test_port","left_canvas",0,0,256,256,1.0);

      // check payload is as expected
      final payload = json.decode(recordedRequests[0].body);
      expect(payload["node"],"test_node");
      expect(payload["port"],"test_port");
      expect(payload["z"],0);
      expect(payload["c"],0);
      expect(payload["centre_x"],256);
      expect(payload["centre_y"],256);
      expect(payload["zoom"],1.0);

      // check returned ImageData class is as expected
      expect(image.zMax, 5); 
      expect(image.cMax, 3); 
      expect(image.imageBytes.length, 512 * 512);

    });
    test('getImageData throws exception when API fails to generate image', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/image') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "failed",
              "z_max": 5,
              "c_max": 3,
              "image_bytes": base64Encode(Uint8List.fromList(List.generate(512 * 512, (index) => index % 256))),
              "node": body["id"],
            }),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };

      expect(getImageData("test_node", "test_port", "left_canvas", 0, 0, 256, 256, 1.0), throwsException,);


    });
    test('getImageData throws exception when connection fails', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/image') 
        {
          final body = json.decode(request.body);
          return http.Response(
            json.encode({
              "status": "completed",
              "z_max": 5,
              "c_max": 3,
              "image_bytes": base64Encode(Uint8List.fromList(List.generate(512 * 512, (index) => index % 256))),
              "node": body["id"],
            }),
            500,
          );
        }
        return http.Response('Not Found', 404);
      };

      expect(getImageData("test_node", "test_port", "left_canvas", 0, 0, 256, 256, 1.0), throwsException,);


    });
}