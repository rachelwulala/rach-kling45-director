# 可灵 4.5 导演工作流

**RACH Kling 4.5 Director**　·　中文 Agent Skill　·　v1.0.0

两个人隔着车窗对视。镜头从车外切到车内，怎么让红围巾还在原来那个人身上？怎么让她的视线仍然对着站台上的人？

这套 Skill 把一场戏拆成角色参考图、编号拼板和逐镜提示词。你可以先用 8 秒试一组正反打，检查脸、视线和动作，再决定要不要接着拍。

[下载 ZIP](https://github.com/rachelwulala/rach-kling45-director/archive/refs/heads/main.zip) · [安装](#安装) · [试拍一场戏](#试拍一场戏) · [分享交流许可](LICENSE)

> **可以用它接单、做商业视频。** 免费分享原版或改编版请保留署名、来源和许可。转卖 Skill、放进付费课或集成到收费工具，需事先取得作者书面授权。

## 安装

1. 点击上方「下载 ZIP」并解压。打开外层文件夹，找到里面的 `rach-kling45-director`。
2. 打开这个内层文件夹，确认能直接看到 `SKILL.md`、`references` 和 `scripts`。将这整个内层文件夹复制到下表中对应的目录。目录不存在时可先创建。
3. 打开一个新对话，粘贴下方试拍需求。若未识别，检查 `skills/rach-kling45-director/SKILL.md` 中间是否多套了一层文件夹。

| 使用工具 | 个人安装目录 | 调用方式 |
| --- | --- | --- |
| [Antigravity](https://antigravity.google/docs/skills/) | `~/.gemini/config/skills/` | 在对话中写「使用 rach-kling45-director」 |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/` | `$rach-kling45-director` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | `/rach-kling45-director` |

`~` 表示你的用户主目录。Mac 可在访达按 **⌘ Shift G** 输入路径。Windows 可在资源管理器地址栏输入 `%USERPROFILE%`，再进入相应目录。

## 试拍一场戏

把这段话发给安装好 Skill 的助手。

```text
使用 rach-kling45-director，帮我设计一条 8 秒、16:9 的双人试镜。
末班车就要开了。车窗内的女孩戴红围巾，站台上的父亲提着一袋橘子。
她隔着玻璃说「到了给你打电话」。父亲听不清，还是点了点头。
只要雨声、车门提示音和这句对白。表演克制，不加字幕和配乐。
先给我 6 格参考图清单和生图提示词，等我确认，再写可复制的分镜提示词。
```

**第一轮先检查人物和空间。** 下面是一种可用的拼板，按行从左到右编号。

| 左列 · 全身 | 中列 · 面部 | 右列 · 空镜 |
| --- | --- | --- |
| 1　女孩，红围巾 | 2　女孩，侧脸 | 3　车内朝站台看，玻璃挂雨 |
| 4　父亲，左手提橘子 | 5　父亲，正侧脸 | 6　站台朝车窗看，玻璃有反光 |

**第二轮确认后再写镜头。** 例如女孩在画面左侧向右看，手掌贴窗说完台词。切到父亲，他在画面右侧向左看，先微微侧耳，再点头。检查切镜后围巾有没有换人、橘子有没有换手。

| 手里有什么 | 适合怎么拍 |
| --- | --- |
| 多个角色、道具和场景图 | A · 编号拼板作首帧，按镜头指定格号 |
| 起始和结束两张完整画面 | B · 用首尾帧设计连续运镜，跳过拼板 |
| 一张起始画面 | C · 从单帧出发，探索动作和机位 |

## 自动拼板（可选）

只写提示词无需安装 Python。需要自动排版时，安装 [uv](https://docs.astral.sh/uv/)，进入含 `SKILL.md` 的文件夹，将上表的六张图依次命名为 `1.png` 到 `6.png` 放在这里，执行以下命令。

```bash
uv run scripts/make_sheet.py --aspect 16:9 --cols 3 --fit contain -o sheet.png 1.png 2.png 3.png 4.png 5.png 6.png
```

输出的 `sheet.png` 为 2560 × 1440。首次运行可能需要联网下载依赖。已有 Python 3.10+ 和 Pillow 10+ 时也可用 `python3` 替换 `uv run`。规则网格 `--cols` 按行编号，自定义布局 `--layout` 按列编号。

将拼板作为首帧，在可灵中粘贴确认后的提示词并试生成。逐帧找到正片开始的位置，裁掉开头的拼板。模板里的「前 6 帧」是拍摄指令，实际切点请以成片为准。

## 继续查阅

- [拼板规范与不规则布局](rach-kling45-director/references/start-sheet-spec.md)
- [三种中文提示词模板](rach-kling45-director/references/chinese-prompt-templates.md)
- [修复变脸、越轴和画风漂移](rach-kling45-director/references/director-craft-and-repair.md)

这是独立创作工作流，提供提示词和本地拼板脚本。视频生成需自行在平台完成，可用模式、时长和分辨率以你的账号界面为准。

作者 [rachelwulala](https://github.com/rachelwulala) · [反馈问题或咨询授权](https://github.com/rachelwulala/rach-kling45-director/issues) · [完整许可](LICENSE)
