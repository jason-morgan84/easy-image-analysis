import 'package:http/http.dart' as http;
import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/app_http.dart';
import 'package:frontend/graph_canvas.dart';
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

  group('getTypeList',(){
    test('getTypeList returns expected values', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/types') 
        {
          return http.Response(
            json.encode(
              {"ImageSegmented":{"name":"ImageSegmented","color":"#6f8a91","compatibleWith":["ImageBinary"]},"ValueBool":{"name":"ValueBool","color":"#d4aa00","compatibleWith":[]}}
            ),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
      errorController.visible=false;

      final List<TypeListItem> typeList = await getTypeList();

      // check returned ImageData class is as expected
      expect(typeList.length,2);
      expect(typeList[0].name,("ImageSegmented"));
      expect(typeList[1].name,("ValueBool"));


      expect(errorController.visible, false);

    });
    test('getTypeList returns exception on connection failure', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/types') 
        {
          return http.Response(
            json.encode(
              {"ImageSegmented":{"name":"ImageSegmented","color":"#6f8a91","compatibleWith":["ImageBinary"]},"ValueBool":{"name":"ValueBool","color":"#d4aa00","compatibleWith":[]}}
            ),
            404,
          );
        }
        return http.Response('Not Found', 404);
      };
      errorController.visible=false;

        await expectLater(
          () => getTypeList(),
          throwsA(
            isA<Exception>().having(
              (e) => e.toString(),
              'message',
              contains('Failed to load TypeListItem'),
            ),
          ),
        );

    });
  });
    group('getNodeDefinitionsList',(){
    test('getNodeDefinitionsList returns expected values', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/operations') 
        {
          return http.Response(
            json.encode(
              {'Close': {'id': 'close', 'name': 'Close', 'category': 'Binary', 'ports': [], 'parameters': [], 'docs': 'Applies close to a binary image a set number of times. Erode applies an dilation followed by a erosion, removing small holes and strengthening thin connections in the foreground while keeping the overall size roughly the same.', 'alerts': 'None'}, 'Dilate': {'id': 'dilate', 'name': 'Dilate', 'category': 'Binary', 'ports': [], 'parameters': [], 'docs': 'Applies dilate to a binary image a set number of times. Erode expands the foreground region by making any background pixel with a foreground neighbour a foreground pixel.', 'alerts': 'None'}}
            ),
            200,
          );
        }
        return http.Response('Not Found', 404);
      };
      errorController.visible=false;

      final Map<String,NodeDescription> nodeList = await getNodeDefinitionsList();

      // check returned ImageData class is as expected
      expect(nodeList.length,2);
      expect(nodeList.keys.contains('close'),true);
      expect(nodeList.keys.contains('dilate'),true);
      expect(nodeList['close']!.category,"Binary");
     // expect(typeList[0].name,("ImageSegmented"));
     // expect(typeList[1].name,("ValueBool"));


      expect(errorController.visible, false);

    });
    test('getNodeDefinitionsList returns exception on connection failure', () async 
    {
      mockHandler = (request) async {
        if (request.url.path == '/types') 
        {
          return http.Response(
            json.encode(
              {"ImageSegmented":{"name":"ImageSegmented","color":"#6f8a91","compatibleWith":["ImageBinary"]},"ValueBool":{"name":"ValueBool","color":"#d4aa00","compatibleWith":[]}}
            ),
            404,
          );
        }
        return http.Response('Not Found', 404);
      };
      errorController.visible=false;

        await expectLater(
          () => getNodeDefinitionsList(),
          throwsA(
            isA<Exception>().having(
              (e) => e.toString(),
              'message',
              contains('Failed to load ImageOperationListItem'),
            ),
          ),
        );

    });
  });
}