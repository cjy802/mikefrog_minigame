# 奶蛙祖玛

一个用奶蛙表情做的「祖玛」小游戏：彩色奶蛙珠沿着轨道慢慢滚向咕噜洞，瞄准、发射、凑够三颗同色就能消掉。奶蛙珠全都由同一张奶蛙表情染色而成，中间发射奶珠的是一只举着「奶家人」小旗的奶蛙。

双击 `奶蛙祖玛.exe` 即可开玩，不需要安装 Python 或任何依赖。

![游戏截图](preview.png)

## 操作

| 操作 | 效果 |
| --- | --- |
| 移动鼠标 | 瞄准 |
| 鼠标左键 / 空格 | 发射奶珠 |
| 鼠标右键 / Q | 交换当前奶珠和下一颗 |
| P / Esc | 暂停 / 继续 |
| R | 重新开始整局 |
| M | 静音 / 取消静音 |
| F11 | 全屏 / 窗口切换 |
| 标题界面按 Esc | 退出 |

## 规则

- 轨道上是一串不同颜色的奶蛙珠。把当前奶珠射进珠串，同色连成 **3 颗以上** 就会一起消掉。
- 连续消珠会累积 **连击**，分数倍率最高 ×8；一次消掉的珠子越多，连击涨得越猛。
- 珠串会一直朝 **咕噜洞** 前进。只要有一颗珠子滚进洞里，就会掉一颗心，本关重新开始。
- 每关通关会奖励分数，并恢复一颗心；心心最多 5 颗，掉光就结束。
- 关卡越高，珠子越多、滚得越快，颜色也会从 4 种逐渐增加到 6 种。
- 最高分会自动保存，下次启动显示在标题和左上角。
- 最高分文件：`%APPDATA%\NaivaZuma\highscore.json`。

## 文件说明

```
奶蛙祖玛.exe          直接双击运行的单文件程序（Windows）
assets/              奶蛙球、发射奶蛙、标题/通关/失败表情、图标
src/game.py          源码
tools/make_balls.py  用一张奶蛙表情烘焙出六种颜色的奶蛙球
tools/clean_shooter.py  清理发射用奶蛙抠图的白色投影
tools/make_icon.py   生成 assets/icon.ico
tools/make_shots.py  无头渲染各界面截图
preview.png          游戏截图
README.md            本文件
```

`assets/ball_src.png` 和 `assets/flag_src.png` 是使用的两张原始表情素材；`assets/ball_0.png`～`ball_5.png`、`assets/frog_flag.png` 都是由脚本从它们生成的。

## 重新打包

如果改了 `src/game.py` 或换了 `assets/` 里的图，在本目录执行（需要 Python + pygame-ce + PyInstaller）：

```bat
python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name 奶蛙祖玛 --icon assets\icon.ico ^
  --add-data "assets;assets" src\game.py
```

生成的程序在 `dist\奶蛙祖玛.exe`，把它复制到项目根目录即可替换现有的 `奶蛙祖玛.exe`。

重新生成美术资源和截图：

```bat
python tools\make_balls.py
python tools\clean_shooter.py
python tools\make_icon.py
python tools\make_shots.py
```

## 关于奶蛙

奶蛙是网友创作的奶家人表情包形象，本游戏是粉丝二创，非官方作品，仅用于娱乐。游戏中的奶蛙球、发射奶蛙、音效均由代码或脚本生成/处理；点击音、消珠音等为程序实时合成，没有使用外部音频素材。
