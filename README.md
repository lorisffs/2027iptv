# 央视 + 卫视 直播源（每日自动更新）
- `live.m3u`：经过测速、能拉到视频数据的源（每频道保留最快 2 个）
- `candidates.m3u`：未测速的候选源（每频道最多 8 个）

## 播放地址（把 USER/REPO 换成你的）
https://raw.githubusercontent.com/USER/REPO/main/live.m3u
国内打不开 raw 时可试加代理前缀：https://gh-proxy.com/https://raw.githubusercontent.com/USER/REPO/main/live.m3u

## 重要说明
GitHub 云端机器在海外，测速结果反映的是“海外能不能播”，部分只限国内访问的源会被误删。
更准确的做法：
1. 自托管 Runner：在家里一台常开设备（NAS/软路由/电脑）上装 GitHub self-hosted runner，
   把 workflow 里 `runs-on` 改成 `self-hosted`，这样测速就在你的河北电信网络里进行。
2. 或者只用 `candidates.m3u`（云端每天刷新），在本地跑 `python3 update.py` 自测。
