# 合成大奶蛙

一个用奶蛙表情做的「合成大西瓜」小游戏：从顶上往下丢奶蛙，两只一样的碰到一起就合成更大的一只，合到最大的粉色奶蛙，看能拿多少分。

双击 `合成大奶蛙.exe` 即可开玩，不需要安装 Python 或任何依赖。

![游戏截图](preview.png)

## 操作

| 操作 | 效果 |
| --- | --- |
| 移动鼠标 | 左右瞄准 |
| 鼠标左键 / 空格 | 丢下一只 |
| R | 重新开始 |
| Esc | 退出 |

## 规则

- 一共 9 个尺寸（`t0` 最小，`t6` 是粉色奶蛙，`t7` 是红色圣诞奶蛙，`t8` 抱红心奶蛙是终点）。
  两只同尺寸相撞立刻合成下一级，并播放合成音。
- 合成得分：`(原尺寸序号 + 1) × 10`，合出最大奶蛙额外 +200。
- 顶部红色虚线是危险线。只要有奶蛙越过线就立刻结束（刚丢下或刚合成的 0.5 秒内不算，避免下落/合体瞬间误判）。
- 最高分会自动保存，下次启动显示在左上角。
- 最高分文件：`%APPDATA%\NaivaMerge\highscore.json`。

## 文件说明

```
合成大奶蛙.exe    直接双击运行的单文件程序（Windows，约 6.2 MB）
assets/          奶蛙图（t0–t8）、图标、音效、预渲染文字（ui/）
src/game.py      源码
tools/build.spec     精简打包配置
tools/make_audio.py  从一段音频生成音效的脚本
tools/make_ui.py     把界面文字预渲染成 PNG 的脚本
tools/assets_original/  改尺寸前的原始素材备份
preview.png      截图
README.md        本文件
```

## 重新打包

如果改了 `src/game.py` 或换了 `assets/` 里的图，在本目录执行（需要 Python + pygame-ce + PyInstaller）：

```bat
pip install pygame-ce pyinstaller numpy
python -m PyInstaller --noconfirm --clean tools/build.spec
```

（`numpy` 只有换音效的 `tools/make_audio.py` 会用到，打包本身不需要它。）

生成的程序在 `dist\合成大奶蛙.exe`。

`tools/build.spec` 做了这些精简：

- 排除 numpy（pygame 的 `sndarray` 会拖进来，但游戏不用）、ssl、多媒体以外的标准库等；
- 去掉 SDL2_ttf / FreeType，界面文字由 `tools/make_ui.py` 预渲染成 `assets/ui/*.png`；
- 删掉用不到的编解码 DLL（jpeg/webp/tiff/opus/xmp/wavpack）、重复的 pygame DLL、Win10 自带的 UCRT 桩文件；
- 开启 Python `-OO` 字节码优化。

改了界面文字、字号或颜色时，先重新生成文字图：

```bat
python tools/make_ui.py
```

自检（无窗口跑 N 帧并输出统计）：

```bat
python src/game.py --selftest 600
```

## 说明

- 奶蛙是奶龙（Nailong）的民间 AI 二创形象，不是官方 IP；图片来自 <https://github.com/Orliss/nailong/tree/main/emotes>，已抠成透明背景。
- 合成音取自语音素材的 1–3 秒（2 秒长），原速播放，所有等级共用这一段。连续合成时新的一次会接替上一次，不会叠在一起；
  往下丢奶蛙没有声音。游戏结束音是素材后段放慢了一点。
- 换成别的音频时重跑 `python tools/make_audio.py "音频文件路径"`（会重新生成 `assets/merge.wav`、`over.wav`），然后重新打包。
- 程序没有数字签名，Windows SmartScreen 可能提示「未知发布者」，点「更多信息 → 仍要运行」即可；个别杀软对 PyInstaller 打包的程序会误报，添加信任即可。
