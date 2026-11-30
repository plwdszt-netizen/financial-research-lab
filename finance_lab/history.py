"""Collect and verify the frozen 2024 educational index sample."""
import hashlib
import json
import time
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

START = "2023-12-29"
END = "2024-12-31"
INDEXES = {
    "sh000001": ("上证综指", "1.000001", "2974.93", "3351.76"),
    "sz399001": ("深证成指", "0.399001", "9524.69", "10414.61"),
    "sh000300": ("沪深300", "1.000300", "3431.11", "3934.91"),
}
CALENDAR = [
    "https://www.sse.com.cn/disclosure/announcement/general/c/c_20231226_5733939.shtml",
    "https://www.szse.cn/disclosure/notice/t20231226_605108.html",
]
ANCHORS = [
    "https://www.nbd.com.cn/articles/2024-12-31/3706155.html",
    "https://www.cnfin.com/gs-lb/detail/20241231/4167005_1.html",
]
HOLIDAYS = {
    "01-01", "02-09", "02-12", "02-13", "02-14", "02-15", "02-16", "04-04", "04-05",
    "05-01", "05-02", "05-03", "06-10", "09-16", "09-17", "10-01", "10-02",
    "10-03", "10-04", "10-07",
}


def sessions():
    day = date(2024, 1, 1)
    days = {START}
    while day.year == 2024:
        iso = day.isoformat()
        if day.weekday() < 5 and iso[5:] not in HOLIDAYS:
            days.add(iso)
        day += timedelta(days=1)
    return days


def download(url):
    request = Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    for attempt in range(2):
        try:
            with urlopen(request, timeout=12) as response:
                body = response.read(1024 * 1024 + 1)
                if len(body) > 1024 * 1024:
                    raise ValueError("Response exceeds 1 MiB")
                return json.loads(body), {
                    "url": url,
                    "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "sha256": hashlib.sha256(body).hexdigest(),
                }
        except (URLError, TimeoutError):
            if attempt:
                raise
            time.sleep(1)


def clean(rows):
    values = {}
    for day, raw in rows:
        close = Decimal(raw)
        if day in values or not close.is_finite() or close <= 0:
            raise ValueError(f"Duplicate date or invalid close: {day}")
        values[day] = close
    expected = sessions()
    if values.keys() != expected:
        raise ValueError(f"Missing: {sorted(expected - values.keys())}; extra: {sorted(values.keys() - expected)}")
    return values


def acquire(symbol):
    name, secid, first, last = INDEXES[symbol]
    tencent_query = urlencode({"param": f"{symbol},day,{START},{END},640,qfq"})
    tencent_doc, primary = download(f"https://web.ifzq.gtimg.cn/appstock/app/fqkline/get?{tencent_query}")
    tencent_data = tencent_doc["data"][symbol]
    raw = tencent_data.get("day")
    if tencent_doc["code"] != 0 or not raw:
        raise ValueError(f"Tencent did not return the unadjusted series: {symbol}")
    prices = clean((row[0], row[2]) for row in raw)

    eastmoney_query = urlencode({
        "secid": secid, "fields1": "f1,f2,f3,f4,f5,f6", "fields2": "f51,f52,f53",
        "klt": 101, "fqt": 0, "beg": START.replace("-", ""), "end": END.replace("-", ""),
    }, safe=",")
    eastmoney_doc, secondary = download(f"https://push2his.eastmoney.com/api/qt/stock/kline/get?{eastmoney_query}")
    if eastmoney_doc["rc"] != 0 or eastmoney_doc["data"]["code"] != symbol[2:]:
        raise ValueError(f"Eastmoney returned an unexpected series: {symbol}")
    comparison = clean((fields[0], fields[2]) for fields in
                       (line.split(",") for line in eastmoney_doc["data"]["klines"]))
    differences = [day for day in prices if abs(prices[day] - comparison[day]) > Decimal("0.01")]
    if differences:
        raise ValueError(f"{symbol} provider disagreement on {differences[:10]}")
    if prices[START] != Decimal(first) or prices[END] != Decimal(last):
        raise ValueError(f"{symbol} baseline or closing anchor mismatch")
    return {
        "symbol": symbol, "name": name,
        "prices": [[day, float(prices[day])] for day in sorted(prices)],
        "primary": primary, "comparison": secondary, "calendar": CALENDAR, "anchor_refs": ANCHORS,
        "tolerance_points": 0.01,
    }
