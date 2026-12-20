import json
import sys
import urllib.parse
import urllib.request

if len(sys.argv) < 2:
    sys.exit('usage: python tools/neodb.py "title" [book|movie|tv|music|game|podcast|performance]')

params = {"query": sys.argv[1], "page": 1}
if len(sys.argv) > 2:
    params["category"] = sys.argv[2]

url = "https://neodb.social/api/catalog/search?" + urllib.parse.urlencode(params)
req = urllib.request.Request(url, headers={"User-Agent": "mysite-neodb-search"})
with urllib.request.urlopen(req, timeout=20) as res:
    results = json.load(res).get("data", [])

if not results:
    sys.exit("no results")

for item in results[:8]:
    other = " / ".join(t["text"] for t in item.get("localized_title", [])[:3])
    path = item["id"].removeprefix("https://neodb.social/")
    print(f"# {item['type']}: {item.get('display_title') or item['title']}  ({other})")
    print("{")
    print(f'  name: {json.dumps(item.get("display_title") or item["title"], ensure_ascii=False)},')
    print(f'  neodb: "{path}",')
    print(f'  cover: "{item["cover_image_url"]}",')
    print("},\n")
