from unittest import TestCase
from unittest.mock import Mock
from urllib.error import HTTPError
from public_http_probe_v1 import fetch
class PublicProbe(TestCase):
 def test_transient_cdn_failure_is_bounded_and_never_treated_as_success(self):
  error=lambda code:HTTPError('https://example.com',code,'CDN',{},None)
  response=Mock(status=200);response.read.return_value=b'verified';response.__enter__=Mock(return_value=response);response.__exit__=Mock(return_value=False)
  opener=Mock(side_effect=[error(503),response]);pause=Mock()
  self.assertEqual(fetch('https://example.com',opener=opener,pause=pause),'verified')
  self.assertEqual(opener.call_count,2);pause.assert_called_once_with(2)
  opener=Mock(side_effect=error(404))
  with self.assertRaises(HTTPError):fetch('https://example.com',opener=opener,pause=pause)
  self.assertEqual(opener.call_count,1)
  opener=Mock(side_effect=error(503));pause=Mock()
  with self.assertRaises(HTTPError):fetch('https://example.com',opener=opener,pause=pause)
  self.assertEqual(opener.call_count,4);self.assertEqual(pause.call_count,3)
