# 🎧 Apple Music → Clawd 桌宠联动桥

听 Apple Music 时，让 [Clawd on Desk](https://github.com/nicepkg/clawd) 桌宠自动戴上耳机一起摇摆 🦀🎵

## 效果

| Apple Music 状态 | 桌宠反应 |
|-----------------|----------|
| 🎵 播放中 | 戴耳机摇头 (`headphones-groove` 动画) |
| ⏸ 暂停/停止 | 恢复普通 idle 状态 |
| 🤖 Claude 工作中 | 工作动画（优先级更高，不冲突） |
| 🤖 Claude 结束 | 2 秒内自动切回耳机动画 |

## 环境要求

- **Windows 10/11**
- **Python 3.9+**（系统已装或从 python.org 下载）
- **Clawd on Desk** 桌面宠物已安装运行
- **Apple Music** (Windows 版，Microsoft Store 安装)

## 安装

```bash
# 1. 安装依赖
pip install winrt-Windows.Media.Control winrt-Windows.Foundation psutil

# 2. 把 clawd-music-bridge 文件夹复制到任意位置
```

## 使用

### 前台运行（测试用）
```bash
python music_monitor.py
```
`Ctrl + C` 停止。

### 后台静默运行（日常用）
双击 `run_background.vbs`，无窗口后台运行。

### 开机自动启动
1. `Win + R` → 输入 `shell:startup`
2. 右键 → 新建快捷方式
3. 位置填：`pythonw.exe "你的路径\music_monitor.py"`
4. 确认

## 工作原理

```
Apple Music ──(SMTC)──> media_detector.py ──> music_monitor.py ──(HTTP:23333)──> Clawd 桌宠
```

- **每 2 秒**轮询 Windows 系统媒体传输控件 (SMTC)，检查 Apple Music 是否播放
- 用 `is_pause_enabled` 判断播放状态（Apple Music 的 PlaybackStatus 在 Windows 上有 bug）
- 通过 Clawd 本地 HTTP API (`127.0.0.1:23333`) 发送 `juggling` 状态
- Clawd 主题将 `juggling` 映射到 `headphones-groove` 动画（戴耳机）
- 持续重发保证 Claude 工作结束后自动恢复

## 文件说明

| 文件 | 作用 |
|------|------|
| `music_monitor.py` | 主程序，轮询 + 状态同步 |
| `media_detector.py` | Apple Music 播放检测 (WinRT API) |
| `clawd_client.py` | Clawd HTTP API 封装 |
| `run_background.vbs` | Windows 后台启动脚本 |
| `requirements.txt` | Python 依赖列表 |

## 常见问题

**Q: 提示 "Clawd pet not reachable"？**
A: 确保 Clawd on Desk 正在运行。你会在桌面上看到螃蟹桌宠。

**Q: 播放音乐但桌宠没反应？**
A: Apple Music 必须是当前"活跃的媒体会话"。试试暂停再播放，或重启 Apple Music。

**Q: 想改成其他播放器（Spotify、网易云等）？**
A: 编辑 `media_detector.py`，把 `APPLE_MUSIC_PREFIX` 改成对应 App 的 SMTC 标识。

**Q: 想换其他动画？**
A: 把 `music_monitor.py` 里的 `HEADPHONES_SVG` 改成 Clawd 的其他 SVG 动画文件名。

## 许可

随便用，随便改，随便分享 ✌️

## 🙏 致谢 (Acknowledgements)

本项目离不开以下优秀的开源项目：

- **[Clawd on Desk](https://github.com/rullerzhou-afk/clawd-on-desk)** - 由 [rullerzhou-afk](https://github.com/rullerzhou-afk) 创建的可爱又强大的桌面宠物，是本项目的核心依赖。
