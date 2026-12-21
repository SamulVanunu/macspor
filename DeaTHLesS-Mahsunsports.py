import requests
import re
import urllib3
import concurrent.futures

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
}

OUTPUT_FILE = "DeaTHLesS-Mahsunsports.m3u"

CHANNELS = [
    "androstreamlivebs1", "androstreamlivebs2", "androstreamlivebs3",
    "androstreamlivebs4", "androstreamlivebs5", "androstreamlivebsm1", "androstreamlivebsm2",
    "androstreamlivess1", "androstreamlivess2", "androstreamlivets", "androstreamlivets1",
    "androstreamlivets2", "androstreamlivets3", "androstreamlivets4", "androstreamlivesm1",
    "androstreamlivesm2", "androstreamlivees1", "androstreamlivees2", "androstreamlivetb",
    "androstreamlivetb1", "androstreamlivetb2", "androstreamlivetb3", "androstreamlivetb4",
    "androstreamlivetb5", "androstreamlivetb6", "androstreamlivetb7", "androstreamlivetb8",
    "androstreamlivessplus1"
]

def check_domain(index):
    url = f"https://mahsunsports{index}.xyz"
    try:
        response = requests.get(url, headers=HEADERS, timeout=5, verify=False)
        if response.status_code == 200 and "event.html" in response.text:
            return url
    except:
        return None
    return None

CHANNEL_NAMES = {
    "androstreamlivebs1": "beIN Sports 1",
    "androstreamlivebs2": "beIN Sports 2",
    "androstreamlivebs3": "beIN Sports 3",
    "androstreamlivebs4": "beIN Sports 4",
    "androstreamlivebs5": "beIN Sports 5",
    "androstreamlivebsm1": "beIN Sports Max 1",
    "androstreamlivebsm2": "beIN Sports Max 2",
    "androstreamlivess1": "S Sport 1",
    "androstreamlivess2": "S Sport 2",
    "androstreamlivessplus1": "S Sport Plus 1",
    "androstreamlivets": "Tivibu Spor",
    "androstreamlivets1": "Tivibu Spor 1",
    "androstreamlivets2": "Tivibu Spor 2",
    "androstreamlivets3": "Tivibu Spor 3",
    "androstreamlivets4": "Tivibu Spor 4",
    "androstreamlivesm1": "Smart Spor 1",
    "androstreamlivesm2": "Smart Spor 2",
    "androstreamlivees1": "Eurosport 1",
    "androstreamlivees2": "Eurosport 2",
    "androstreamlivetb": "Tabii Spor",
    "androstreamlivetb1": "Tabii Spor 1",
    "androstreamlivetb2": "Tabii Spor 2",
    "androstreamlivetb3": "Tabii Spor 3",
    "androstreamlivetb4": "Tabii Spor 4",
    "androstreamlivetb5": "Tabii Spor 5",
    "androstreamlivetb6": "Tabii Spor 6",
    "androstreamlivetb7": "Tabii Spor 7",
    "androstreamlivetb8": "Tabii Spor 8",
}

def main():
    active_site = None
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        futures = [executor.submit(check_domain, i) for i in range(65, 201)]
        for future in concurrent.futures.as_completed(futures):
            result = future.result()
            if result:
                active_site = result
                executor.shutdown(wait=False, cancel_futures=True)
                break

    if not active_site:
        print("ERR: domain")
        return

    event_url = f"{active_site}/event.html?id=androstreamlivebs1"
    try:
        r2 = requests.get(event_url, headers={**HEADERS, 'Referer': active_site + "/"}, verify=False, timeout=10)
        h2_text = r2.text
    except:
        print("ERR: event")
        return

    baseurl_match = re.search(r'baseurls\s*=\s*\[(.*?)\]', h2_text, re.DOTALL | re.IGNORECASE)
    if not baseurl_match:
        print("ERR: baseurls")
        return

    urls_text = baseurl_match.group(1).replace('"', '').replace("'", "").replace("\n", "").replace("\r", "")
    servers = list(set([url.strip() for url in urls_text.split(',') if url.strip().startswith("http")]))
    if not servers:
        print("ERR: servers")
        return

    working_server = None
    test_id = "androstreamlivebs1"
    for server in servers:
        server = server.rstrip('/')
        test_url = f"{server}/{test_id}.m3u8" if "checklist" in server else f"{server}/checklist/{test_id}.m3u8"
        test_url = test_url.replace("checklist//", "checklist/")
        try:
            temp_response = requests.get(test_url, headers={'Referer': active_site + "/"}, verify=False, timeout=5)
            if temp_response.status_code == 200:
                working_server = server
                break
        except:
            continue

    if not working_server:
        print("ERR: stream")
        return

    working_server = working_server.rstrip('/')
    referer_line = f"#EXTVLCOPT:http-referrer={active_site}/"

    lines = ["#EXTM3U"]
    for cid in CHANNELS:
        furl = f"{working_server}/{cid}.m3u8" if "checklist" in working_server else f"{working_server}/checklist/{cid}.m3u8"
        furl = furl.replace("checklist//", "checklist/")
        try:
            if requests.get(furl, headers={'Referer': active_site + "/"}, verify=False, timeout=4).status_code != 200:
                continue
        except Exception:
            continue
        cname = CHANNEL_NAMES.get(cid, cid)
        lines.append(f'#EXTINF:-1 group-title="Spor",{cname}')
        lines.append(referer_line)
        lines.append(furl)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"OK: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
