# 输入与运行说明

## JSON 配置字段

Agent 观察原图后直接构造 JSON 对象传入 `--config-json`，不要求用户手写 JSON，也不另开命令写配置文件或临时脚本。

| 字段 | 要求 | 类型与说明 |
| :--- | :--- | :--- |
| `source` | **必填** | 原图在沙箱中的真实相对路径（如 `"work_xmas/source.jpg"`）；脚本自动按 EXIF 校正方向并限制长边不超过 `2400px`。 |
| `theme` | 可选 | 圣诞背景主题，默认 `"auto"`（自动在两套主打浅底间智能选配：高饱和/潮酷图选 `"cream"` 北欧奶油雪纸画报，柔和人像选 `"tartan"` 英伦圣诞格纹礼盒）；另可选深色冬夜主题 `"bokeh"`（暖灯散景虚化）、`"midnight"`（午夜星空 3D 网格）、`"aurora"`（极夜极光棱镜）。 |
| `mode` | 可选 | 视觉版式，默认 `"xmas"`（圣诞数字网格画报）；可选 `"polaroid"`（暖白圣诞拍立得相纸）。 |
| `audio` | 可选 | 音轨模式，默认 `"xmas"`（内置实录《Jingle Bells》+ 纯无音高物理交互动效：风声/鼠标点击/打字机/单反快门，无多余电子旋律）；可选 `"trendy"`（实录《Christmas Rap》+ 纯物理动效）、`"sfx"`（仅纯物理动效，适合自配 BGM）或 `"mute"`（静音）。 |
| `aspect` | 可选 | 目标画幅，默认 `"auto"`（竖图自动 `1080×1920`，方图 `1080×1080`，横图 `1920×1080`）；可选 `"9:16"`、`"1:1"`、`"16:9"`。 |
| `density` | 可选 | 拼图细化密度，默认 `"balanced"`；可选 `"fast"` 或 `"cinema"`。 |
| `focal_point` | 可选（推荐） | 核心视觉焦点归一化坐标，格式 `{"nx": 0.5, "ny": 0.36}`（范围 `0.1`～`0.9`）。人物面部或主视觉偏离居中时填入，让 `NOEL · 2.4× · CORE` 特写卡精准锁定。 |
| `title` | 可选 | 终帧圣诞画报主标题（最长 40 字符，如 `"MERRY & BRIGHT // DEC 25"`）；省略时自动使用 `"MERRY & BRIGHT // DEC 25"`。 |
| `subtitle` | 可选 | 可选副标题（最长 60 字符）；省略时自动生成分辨率与 `NOEL EDITION` 日期印章。 |
| `motion` | 可选 | 运镜动感模式，默认 `"3d"`（裸眼 3D 立体卡片翻转弹入 + 前景贴纸反向视差 + 中段丝滑微距推拉 + 90 BPM 重拍微弹与 3D 礼花扫光）；可选 `"flat"`（经典固定机位）。 |
| `fps` | 可选 | 帧率，范围 `24`～`60`，默认 `60`。 |
| `duration` | 可选 | 视频总时长（秒），范围 `13.0`～`24.0`，默认 `16.0`（精准匹配内置实录圣诞音乐 6 个完整 90 BPM 乐句）。 |
| `renderer` | 可选 | 渲染路径，默认 `"auto"`（优先单命令本地直出 `outputs/final.mp4`，缺本地编码器时回退离线工程包）；可选 `"python"` 或 `"hyperframes"`。 |
| `seed` | 可选 | 确定性随机种子，默认 `20261225`。 |

---

## 宿主工具与路径

严格按宿主真实提供的 Tool Schema 传参，不猜测未声明字段，不在沙箱内编写命令适配器。

| 步骤 | 宿主工具与调用准则 |
| :--- | :--- |
| **1. 投放原图** | `sandbox_upload_files`：将用户原图投放到 `/workspace`（如 `"work_xmas/source.jpg"`），后续一律使用返回确认的沙箱相对路径。无需调用抠图工具。 |
| **2. 投放 Skill 包** | `sandbox_upload_skills`：将已确认的完整 Skill 包投放到当前沙箱，取得真实包路径（包含 `scripts/` 与 `assets/`）。 |
| **3. 单命令合成** | `sandbox_exec_command`：`cwd` 设为 `"."`（即 `/workspace`），执行下方固定 `python3` 命令，直接产出 `outputs/final.mp4`、`work/qa_keyframes.png` 与离线 `bundle/`。 |
| **4. 私下看图质检** | `sandbox_download_files`：**仅传 `file_paths`**（填入 `qa.keyframes_relative_path`），**省略 `publish_file_paths`**，在内部检查 6 帧关键画面。 |
| **5. 备选云渲染** | `render_hyperframes_video`：仅当 stdout 返回 `status: "needs_hyperframes_render"` 时调用，使用 `bundle.relative_path` 与 `render_params` 提交并等待最终 MP4 完成。 |
| **6. 发布成片卡片** | `sandbox_download_files`：将最终 MP4 的工作区相对路径（`artifact.relative_path`）**同时填入 `file_paths` 和 `publish_file_paths`**，等待异步终态成功；禁止使用 `send_markdown_card` 发布视频成片。 |

---

## 固定命令与 Shell 转义

```text
python3 '<包路径>/scripts/render.py' --out '<工作区内本次输出目录>' --config-json '<本次任务的 JSON 对象>'
```

示例：

```text
python3 '<包路径>/scripts/render.py' --out 'xmas_run_01' --config-json '{"source":"work_xmas/source.jpg","theme":"auto","audio":"xmas","aspect":"auto","focal_point":{"nx":0.52,"ny":0.35},"title":"MERRY & BRIGHT // DEC 25"}'
```

- 工作目录固定为 `/workspace`（`cwd: "."`）；`source` 与 `--out` 均使用相对于 `/workspace` 的路径，不使用绝对路径或 `..`。
- 整个 JSON 对象作为单个命令行参数传递；Bash 外层用单引号包裹，JSON 字符串统一用双引号；若英文文案中含撇号 `'`，在 Shell 单引号内必须写为 `'\''`。
