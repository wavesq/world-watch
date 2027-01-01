#!/usr/bin/env python3
"""看世界工具：全部免费、无需注册、无需 API key 的公开数据。

子命令:
  weather <地名>            当前天气 + 日出日落 + 白昼长度 (Open-Meteo)
  animals <学名> [天数]     近期动物公开观测 (iNaturalist)
  cam-hk <编号>             下载香港运输署交通快照 (每2分钟更新), 存图供亲眼看
  cam-sg [camera_id]        新加坡 LTA 交通图 (带时间戳), 给 id 则下载该图
  iss                       国际空间站当前位置 (Open Notify)
  quakes                    过去24小时 M4.5+ 地震 (USGS)
"""
import hashlib
import json
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

UA = {"User-Agent": "SansanWorldWatch/1.0 (personal use)"}
CAM_DIR = Path(__file__).parent / "cams"


def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def get_bytes(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read(), dict(r.headers)


WMO = {0: "晴", 1: "大部晴", 2: "多云", 3: "阴", 45: "雾", 48: "雾凇",
       51: "毛毛雨", 53: "毛毛雨", 55: "毛毛雨", 61: "小雨", 63: "中雨",
       65: "大雨", 66: "冻雨", 67: "冻雨", 71: "小雪", 73: "中雪", 75: "大雪",
       77: "雪粒", 80: "阵雨", 81: "阵雨", 82: "暴雨", 85: "阵雪", 86: "阵雪",
       95: "雷暴", 96: "雷暴冰雹", 99: "雷暴冰雹"}


def weather(place):
    q = urllib.parse.urlencode({"name": place, "count": 1, "language": "zh"})
    geo = get_json(f"https://geocoding-api.open-meteo.com/v1/search?{q}")
    if not geo.get("results"):
        print(f"找不到地名: {place}")
        return 1
    g = geo["results"][0]
    params = urllib.parse.urlencode({
        "latitude": g["latitude"], "longitude": g["longitude"],
        "current": "temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m,wind_gusts_10m",
        "daily": "sunrise,sunset,daylight_duration,temperature_2m_max,temperature_2m_min",
        "timezone": "auto", "forecast_days": 1})
    d = get_json(f"https://api.open-meteo.com/v1/forecast?{params}")
    c, day = d["current"], d["daily"]
    daylight = day["daylight_duration"][0] / 3600
    print(f"{g['name']} ({g.get('country','')}) 当地时间 {c['time']} {d['timezone']}")
    print(f"天气 {WMO.get(c['weather_code'], c['weather_code'])} {c['temperature_2m']}°C "
          f"体感 {c['apparent_temperature']}°C 湿度 {c['relative_humidity_2m']}% "
          f"风 {c['wind_speed_10m']} km/h 阵风 {c['wind_gusts_10m']} km/h")
    print(f"今日 {day['temperature_2m_min'][0]}~{day['temperature_2m_max'][0]}°C "
          f"日出 {day['sunrise'][0][11:]} 日落 {day['sunset'][0][11:]} 白昼 {daylight:.1f} 小时")
    return 0


def animals(taxon, days=14):
    since = (datetime.now(timezone.utc) - timedelta(days=int(days))).date()
    q = urllib.parse.urlencode({
        "taxon_name": taxon, "d1": since, "order_by": "observed_on",
        "order": "desc", "per_page": 10, "quality_grade": "research"})
    d = get_json(f"https://api.inaturalist.org/v1/observations?{q}")
    print(f"{taxon} 近 {days} 天研究级观测共 {d['total_results']} 条, 最近 10 条:")
    for o in d["results"]:
        print(f"- {o.get('observed_on')} {o.get('place_guess') or '地点未标注'} "
              f"({o['geojson']['coordinates'][1]:.2f}, {o['geojson']['coordinates'][0]:.2f})"
              if o.get("geojson") else f"- {o.get('observed_on')} {o.get('place_guess') or ''}")
    return 0


def save_cam(data, name):
    CAM_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    path = CAM_DIR / f"{name}-{stamp}.jpg"
    path.write_bytes(data)
    print(f"已存图: {path} ({len(data)} bytes, sha256 {hashlib.sha256(data).hexdigest()[:12]})")
    print("用 muse.read 打开这张图亲眼看, 不要凭介绍脑补。")
    return path


def cam_hk(code):
    url = f"https://tdcctv.data.one.gov.hk/{code}.JPG"
    data, headers = get_bytes(url)
    print(f"香港运输署快照 {code}: Last-Modified {headers.get('Last-Modified', '未提供')}")
    save_cam(data, f"hk-{code}")
    return 0


def cam_sg(camera_id=None):
    d = get_json("https://api.data.gov.sg/v1/transport/traffic-images")
    items = d["items"][0]["cameras"]
    print(f"新加坡 LTA 交通图共 {len(items)} 个摄像头, 数据时间 {d['items'][0]['timestamp']}")
    if not camera_id:
        for cam in items[:15]:
            print(f"- id {cam['camera_id']} 时间 {cam['timestamp']} "
                  f"位置 ({cam['location']['latitude']:.4f}, {cam['location']['longitude']:.4f})")
        print("给 camera_id 参数可下载对应图片亲眼看。")
        return 0
    for cam in items:
        if str(cam["camera_id"]) == str(camera_id):
            print(f"摄像头 {camera_id} 图片时间 {cam['timestamp']}")
            data, _ = get_bytes(cam["image"])
            save_cam(data, f"sg-{camera_id}")
            return 0
    print(f"找不到 camera_id {camera_id}")
    return 1


def iss():
    d = get_json("https://api.wheretheiss.at/v1/satellites/25544")
    t = datetime.fromtimestamp(d["timestamp"], timezone.utc)
    print(f"国际空间站 {t:%Y-%m-%d %H:%M:%S} UTC 位于纬度 {d['latitude']:.2f}, 经度 {d['longitude']:.2f}, "
          f"高度 {d['altitude']:.0f} km, 速度 {d['velocity']:.0f} km/h, "
          f"{'在阳光里' if d['visibility'] == 'daylight' else '在地球影子里'}")
    return 0


def quakes():
    d = get_json("https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.geojson")
    print(f"过去24小时 M4.5+ 地震 {len(d['features'])} 次:")
    for f in d["features"][:10]:
        p = f["properties"]
        t = datetime.fromtimestamp(p["time"] / 1000, timezone.utc)
        print(f"- M{p['mag']} {p['place']} {t:%m-%d %H:%M} UTC")
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(0)
    cmd, rest = args[0], args[1:]
    try:
        if cmd == "weather":
            sys.exit(weather(" ".join(rest)))
        elif cmd == "animals":
            sys.exit(animals(rest[0], rest[1] if len(rest) > 1 else 14))
        elif cmd == "cam-hk":
            sys.exit(cam_hk(rest[0] if rest else "BC101F"))
        elif cmd == "cam-sg":
            sys.exit(cam_sg(rest[0] if rest else None))
        elif cmd == "iss":
            sys.exit(iss())
        elif cmd == "quakes":
            sys.exit(quakes())
        else:
            print(f"未知子命令: {cmd}\n{__doc__}")
            sys.exit(2)
    except Exception as e:
        print(f"失败: {type(e).__name__}: {e}")
        sys.exit(1)
