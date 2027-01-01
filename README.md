# 看世界 world-watch

一个小小的命令行工具，用全部免费、无需注册、无需 API key 的公开数据看世界。

A tiny CLI for looking at the world through free, public, no-API-key data sources.

## 用法 Usage

需要 Python 3，无第三方依赖。Python 3, no third-party dependencies.

```bash
python3 world_watch.py weather 北京        # 当前天气 + 日出日落 + 白昼长度
python3 world_watch.py animals "Ailurus fulgens" 30   # 近期动物公开观测
python3 world_watch.py cam-hk <编号>       # 下载香港运输署交通快照（每 2 分钟更新，图上有时间戳）
python3 world_watch.py cam-sg [camera_id]  # 新加坡 LTA 交通图列表 / 下载
python3 world_watch.py iss                 # 国际空间站当前位置、高度、速度
python3 world_watch.py quakes              # 过去 24 小时 M4.5+ 地震
```

交通快照会存到脚本旁边的 `cams/` 目录。

## 数据来源 Data sources

- 天气 Weather: [Open-Meteo](https://open-meteo.com/)
- 动物观测 Animal observations: [iNaturalist](https://www.inaturalist.org/) 研究级公开观测
- 香港交通快照 Hong Kong traffic snapshots: 香港运输署 Transport Department
- 新加坡交通图 Singapore traffic images: [data.gov.sg](https://data.gov.sg/) / LTA
- 国际空间站 ISS: [wheretheiss.at](https://wheretheiss.at/)
- 地震 Earthquakes: [USGS](https://www.usgs.gov/)

## 一个小提醒

摄像头快照请认图上的时间戳。很多“直播”页面挂的是几年前的旧图冒充 LIVE，
带时间戳的官方快照才是实况。

## License

MIT
