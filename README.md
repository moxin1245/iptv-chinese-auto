# iptv-org 中文直播源（自动更新）

iptv-org 9 个精选小片的中文版：频道名和分组名翻成中文，格式为 `中文名 (原英文名)`，播放地址、台标、EPG 等原样不动。无法准确翻译的地方小台保留英文原名。

## 每天自动更新

GitHub Actions 每天北京时间 08:00 自动重新下载 iptv-org 原站、重翻并推送。本文件最后更新时间见 [last-update.txt](last-update.txt)。

## 订阅链接（在播放器里添加为播放列表即可）

| # | 小片 | 频道数 | 订阅链接 |
|---|---|---|---|
| 19 | 新闻 News | 1066 | https://raw.githubusercontent.com/moxin1245/iptv-chinese-auto/main/playlists/news-chinese.m3u |
| 27 | 体育 Sports | 519 | https://raw.githubusercontent.com/moxin1245/iptv-chinese-auto/main/playlists/sports-chinese.m3u |
| 17 | 电影 Movies | 743 | https://raw.githubusercontent.com/moxin1245/iptv-chinese-auto/main/playlists/movies-chinese.m3u |
| 43 | 中文 Chinese | 233 | https://raw.githubusercontent.com/moxin1245/iptv-chinese-auto/main/playlists/zho-chinese.m3u |
| 68 | 中国 China | 158 | https://raw.githubusercontent.com/moxin1245/iptv-chinese-auto/main/playlists/cn-chinese.m3u |
| 72 | 国际 International | 1044 | https://raw.githubusercontent.com/moxin1245/iptv-chinese-auto/main/playlists/int-chinese.m3u |
| 1 | 动画 Animation | 172 | https://raw.githubusercontent.com/moxin1245/iptv-chinese-auto/main/playlists/animation-chinese.m3u |
| 8 | 纪录片 Documentary | 245 | https://raw.githubusercontent.com/moxin1245/iptv-chinese-auto/main/playlists/documentary-chinese.m3u |
| 14 | 少儿 Kids | 456 | https://raw.githubusercontent.com/moxin1245/iptv-chinese-auto/main/playlists/kids-chinese.m3u |

合计 4636 个频道（各小片有重叠）。

## 来源

- 原站：[iptv-org/iptv](https://github.com/iptv-org/iptv)（每天更新）
- 翻译脚本：`scripts/update.py`（下载原站小片并翻译），词典：`scripts/translate.py`
- 定时任务：`.github/workflows/update.yml`

## 注意

- 部分流有地域限制，国内直连播不了是正常的，需要代理。
- 央视卫视主力仍建议用中文源 lilei6900s，iptv-org 的中国片（158 台）只当补充。
