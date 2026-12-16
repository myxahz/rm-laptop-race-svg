# RoboMaster 步兵机器人 × 笔记本电脑 · 霓虹赛道竞速

12 秒循环的纯 SVG 矢量动画，1600×900，单文件自包含：**零脚本、零位图、零外链**，全部动效由 218 个 SMIL 动画节点（`<animate>` / `<animateTransform>`）驱动。

![预览](preview.png)

## 内容

霓虹落日与紫橙渐变夜空下，一台结构清晰的 RoboMaster 步兵机器人（麦克纳姆轮、装甲板、云台与灯条）和一台拟人化的笔记本电脑在同一条赛道上你追我赶，最终机器人率先冲过终点线，循环播放。

## 在线预览与本地查看

- 直接用浏览器打开 `index.html`（16:9 自适应展示页），或直接打开 `robomaster-race.svg`。
- 生成过程：DSH 实测对话直接产出动画，仓库同时保留可复现的 Python 构建脚本。

## 文件结构

| 路径 | 说明 |
| --- | --- |
| `robomaster-race.svg` | 最终动画成品（约 180 KB，单文件自包含） |
| `index.html` | 展示页 |
| `preview.png` | 成品截图 |
| `build.py` | 生成脚本：赛道、机器人、笔记本、镜头与全部 SMIL 时间轴 |
| `motion.json` | 轮速 / 腿部等关节运动关键帧数据 |
| `check_svg.py` | SVG 自包含与结构检查脚本 |
| `preview.py` | 生成冻结在指定时刻的内联 HTML 帧（用于截图） |
| `verify.mjs` / `shot.mjs` | Playwright 逐帧渲染与校验脚本（本机路径依赖，按需调整） |

## 重新生成

```bash
python build.py
```

脚本仅依赖 Python 标准库，运行后覆盖写出 `robomaster-race.svg`。
