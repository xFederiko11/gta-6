"""Bounded read-only CDN probes; failures never count as successful verification."""
import time
from urllib.error import HTTPError,URLError
from urllib.request import urlopen

def fetch(request,*,limit=1800000,timeout=20,opener=None,pause=None):
 opener=opener or urlopen;pause=pause or time.sleep
 for attempt in range(4):
  try:
   with opener(request,timeout=timeout) as response:
    if response.status!=200:raise ValueError('Public probe requires HTTP 200')
    return response.read(limit).decode('utf-8')
  except HTTPError as error:
   if error.code not in {429,500,502,503,504} or attempt==3:raise
  except (URLError,TimeoutError):
   if attempt==3:raise
  pause(2**(attempt+1))
