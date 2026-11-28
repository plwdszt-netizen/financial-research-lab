"""Read-only public endpoint diagnostics."""
import urllib.request
import json
import time
urls = {
    'CSI official': 'https://www.csindex.com.cn/',
    'SZSE official': 'https://www.szse.cn/',
    'SZSE market portal': 'https://www.szse.cn/market/',
    'SSE official': 'https://www.sse.com.cn/',
}
for name, url in urls.items():
    for attempt in range(1, 3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'EducationalResearch/1.0'})
            with urllib.request.urlopen(req, timeout=8) as response:
                print(json.dumps({'source': name, 'attempt': attempt, 'status': response.status, 'final_url': response.geturl(), 'bytes_sampled': len(response.read(1024))}))
            break
        except Exception as exc:
            print(json.dumps({'source': name, 'attempt': attempt, 'error': str(exc)}))
            if attempt == 1:
                time.sleep(2)
