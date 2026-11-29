import 'package:http/http.dart' as http;


// defines http client in one place for easier swapping for a mock client in unit tests
class AppHttp {
  static http.Client client = http.Client();
  static const String baseUrl = 'http://127.0.0.1:8000';
}