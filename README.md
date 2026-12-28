# 奶蛙小游戏合集（mikefrog_minigame）

以「奶蛙」表情包形象为主题的一系列小游戏、桌面宠物与相关素材合集。
仓库内既保留了各项目的源码和制作脚本，也一并上传了打包好的 Windows 可执行程序（`.exe`）、宣传片和依赖目录，下载即可直接运行。

> 奶蛙是奶龙（Nailong）的民间 AI 二创形象，并非官方 IP。本仓库所有内容均为个人学习与粉丝娱乐向二创，不作商业用途。

---

## 项目一览

| 目录 | 项目 | 技术栈 | 直接运行入口 | 简介 |
| --- | --- | --- | --- | --- |
| [`别点/`](./别点) | **别点！** | Vue 3 + Vite + 7.css + Electron | `别点/release/别点-Windows便携版-v1.0.0.exe`（源码可用 `npm run dev` 在浏览器运行） | 还原 Windows 7 桌面与窗口系统的「办公防广告生存模拟」游戏壳，附 1080p 宣传片 |
| [`合成大奶蛙/`](./合成大奶蛙) | **合成大奶蛙** | Python + pygame-ce（PyInstaller 打包） | `合成大奶蛙/合成大奶蛙.exe` | 奶蛙版「合成大西瓜」，9 级奶蛙两两合成、冲击最高分 |
| [`祖奶/`](./祖奶) | **奶蛙祖玛** | Python + pygame-ce（PyInstaller 打包） | `祖奶/祖奶.exe` | 奶蛙版「祖玛」，发射染色奶蛙珠、三消连击、守护咕噜洞 |
| [`奶蛙桌宠/`](./奶蛙桌宠) | **奶蛙桌宠** | Python 3.13 + PySide6 + pygame-ce（PyInstaller 打包） | `奶蛙桌宠/奶蛙桌宠.exe` | 住在桌面上的养成系桌宠，兼具番茄钟、待办提醒、聊天和表情图鉴 |

> 运行环境：上述 `.exe` 均为 **Windows 10/11（x64）** 可执行程序，无需安装 Python 或配置环境。

---

## 各项目详情

### 1. 别点！（Win7 桌面生存游戏）

一个还原 Windows 7 桌面体验的游戏项目，长期目标是做成「上一天班，但别点中任何广告」的躲避生存游戏。目前已完成：

- 开机 → 欢迎 → 桌面 → 关机 → 重新开机的完整流程
- Win7 风格窗口管理（拖动、八向缩放、最小化动画、贴边分屏等）与任务栏、开始菜单、托盘
- 内置资源管理器、记事本、Internet Explorer、任务管理器
- Electron 桌面端打包（含 `node_modules` 与构建产物，便携版 exe 在 `release/` 下）
- 官方宣传视频：`别点/release/别点-官方宣传片-1080p.mp4`（约 95 MB，Git LFS 托管）

在浏览器中开发运行（加 `?fast` 可跳过开机画面）：

```bash
cd 别点
npm run dev      # 默认 http://127.0.0.1:5178/
npm run build    # 构建前端到 dist/
npm run build:exe # 打包 Windows 便携版 exe 到 release/
```

更多架构与素材说明见 [`别点/README.md`](./别点/README.md)。

---

### 2. 合成大奶蛙

![合成大奶蛙截图](合成大奶蛙/preview.png)

- **玩法**：左右移动鼠标瞄准，左键或空格丢下奶蛙；相同大小的奶蛙相撞合成下一级，共 9 级（最小奶蛙 → 粉色奶蛙 → 圣诞奶蛙 → 抱红心奶蛙）。
- **计分**：合成得分为 `(原尺寸序号 + 1) × 10`，合出最大奶蛙额外 +200；越过顶部危险线即结束。
- **快捷键**：`R` 重新开始，`Esc` 退出。最高分自动保存在 `%APPDATA%\NaivaMerge\highscore.json`。
- **重新打包 / 自检**：依赖 `pygame-ce`、`pyinstaller`，打包配置在 `tools/build.spec`，详见 [`合成大奶蛙/README.md`](./合成大奶蛙/README.md)。

---

### 3. 奶蛙祖玛（目录名：祖奶）

![奶蛙祖玛截图](祖奶/preview.png)

- **玩法**：轨道上的彩色奶蛙珠不断滚向咕噜洞，鼠标瞄准、左键或空格发射奶珠，同色凑够 3 颗以上即消除。
- **特色**：连击分数倍率最高 ×8；共 5 颗心，通关回血，关卡越高珠速越快、颜色从 4 种增至 6 种；音效由程序实时合成。
- **快捷键**：右键或 `Q` 交换当前与下一颗奶珠，`P`/`Esc` 暂停，`R` 重开，`M` 静音，`F11` 全屏。
- **说明**：目录中的可执行文件名为 `祖奶.exe`。最高分保存在 `%APPDATA%\NaivaZuma\highscore.json`，详见 [`祖奶/README.md`](./祖奶/README.md)。

---

### 4. 奶蛙桌宠

![奶蛙桌宠总览](奶蛙桌宠/preview.png)

- **互动**：眼珠跟随鼠标、眨眼、弹舌抓苍蝇、舔鼠标；摸头会害羞，连点会气鼓鼓，拎起来会挣扎，甩出去会弹地。
- **养成**：包含饱食、心情、精力和 10 级亲密度系统，可喂食、逗蛙，解锁小旗、领结、粉色/红色皮肤及 32 格表情图鉴。
- **效率工具**：番茄钟专注陪读、待办清单、久坐/喝水/熬夜提醒、本地聊天气泡、开机自启与单实例运行，还能从菜单直接启动本仓库的「合成大奶蛙」和「奶蛙祖玛」。
- **退出方式**：右键系统托盘中的奶蛙图标 →「退出」。
- **源码运行与详细说明**：见 [`奶蛙桌宠/README.md`](./奶蛙桌宠/README.md)。

---

## 素材与未完工目录

| 路径 | 内容说明 |
| --- | --- |
| `奶蛙图片/` | 32 张原始奶蛙表情（`emotes/`）、对应抠好的透明背景 PNG（`抠图/`）、本地预览画廊 `index.html` 和 MediaPipe 抠图脚本（`_工具/`），详见 [`奶蛙图片/README.md`](./奶蛙图片/README.md) |
| `奶蛙.png`、`奶蛙-双V吐舌.png`、`奶蛙-红晕托颌.png` | 根目录下的三张常用奶蛙立绘/表情图片素材 |
| `奶龙音频/` | 语音音频素材（mp3），可用于游戏音效或二次剪辑 |
| `奶里奥/` | 横版跳跃/马里奥题材游戏的预备素材目录，目前包含主角立绘、欢呼和标题图（`assets/`），玩法代码尚未加入 |
| `奶吃蛇/` | 贪吃蛇题材游戏的预留目录（本地原为空目录；Git 不追踪空目录，远程仓库中暂不显示） |

---

## 克隆与下载注意事项

### 0. 只想直接玩游戏？推荐去 Releases 下载（免装 Git LFS）

不想克隆整个 1GB 仓库、也不想装 Git LFS 的话，直接打开 **[Releases v1.0.0](https://github.com/cjy802/mikefrog_minigame/releases/tag/v1.0.0)**，在 Assets 里点击对应文件即可下载（普通 HTTP 下载，不是 LFS 指针文件）：

- `NaivaMerge.exe` —— 合成大奶蛙
- `NaivaZuma.exe` —— 奶蛙祖玛
- `NaivaDesktopPet.exe` —— 奶蛙桌宠
- `BieDian-Portable-v1.0.0.exe` —— 别点！（Win7 桌面游戏）

### 1. 务必先安装 Git LFS 再克隆

仓库中的 `.exe`、`.mp4`、`.dll`、`.node` 文件通过 **Git LFS** 托管。如果直接点 GitHub 的 `Download ZIP` 或在没有 LFS 的环境下克隆，`exe` 等文件只会下载到一百多字节的指针文本，无法运行！

正确姿势：

```bash
# 先安装 Git LFS：https://git-lfs.com/
git lfs install

# 克隆仓库并自动拉取 LFS 文件
git clone https://github.com/cjy802/mikefrog_minigame.git
cd mikefrog_minigame
```

如果已经克隆但发现 exe 体积只有 1 KB 左右，在仓库目录执行：

```bash
git lfs pull
```

也可以直接进入 GitHub 网页对应文件夹，点开 LFS 文件后点 **Download** 单独下载某个 `.exe` 试玩。

### 2. Windows 安全提示

所有 `.exe` 均未购买代码签名证书。首次运行时如遇到 Windows SmartScreen 蓝色提示「Windows 已保护你的电脑」，点击 **「更多信息」→「仍要运行」** 即可；部分杀毒软件可能对 PyInstaller 打包的程序误报，添加信任即可。

### 3. 为什么仓库里有 `node_modules`

按作者要求，仓库完整保留了原始工作目录的所有文件（包括 `别点/node_modules` 和 `别点/release/win-unpacked`），因此首次克隆体积约 1 GB 出头。只想玩小游戏的用户，按需单独下载 `合成大奶蛙.exe`、`祖奶.exe`、`奶蛙桌宠.exe` 即可（各不到 50 MB）。

---

## 素材来源与版权声明

- 奶蛙表情原始素材来自民间素材仓库 [Orliss/nailong](https://github.com/Orliss/nailong)，抠图由 MediaPipe 与背景色差分割处理得到。
- 「别点！」中的 Windows 7 图标、壁纸与登录背景来自微软 Windows 7 系统素材（整理自 [visnalize/resources](https://github.com/visnalize/resources) 与 [nainemom/win7](https://github.com/nainemom/win7)），Win7 界面样式基于 [7.css](https://github.com/khang-nd/7.css)。**这些微软素材仅供个人学习使用，如需公开发布或商用请先替换为自有素材。**
- 所有奶蛙相关游戏与桌宠均为非官方粉丝二创，与奶龙官方无关。
