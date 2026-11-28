"""Read-only network diagnostic; no credentials or trading."""
import urllib.request
import json

urls = {
    'CSI official': 'https://www.csindex.com.cn/',
    'SZSE official': 'https://www.szse.cn/',
    'SSE official': 'https://www.sse.com.cn/',
}
for name, url in urls.items():
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'EducationalResearch/1.0'}), timeout=12) as response:
            print(json.dumps({'source': name, 'status': response.status, 'bytes_sampled': len(response.read(1024))}))
    except Exception as exc:
        print(json.dumps({'source': name, 'error': str(exc)}))
