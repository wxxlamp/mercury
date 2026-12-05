# Mercury

在仓库根目录打开 Codex 或 Antigravity 即可开始。聊选题或讨论文章时，内容留在对话里；说“开始写口播稿”时才创建影片项目。续作时给出已有项目名或路径。

[完整制作流程与目录](AGENTS.md) · [视频需求](requirements.md) · [参考与剪辑索引](explore/index.md)

参考片、预演和成片的 MP4，以及样音、旁白、音效和混音文件，都保存在本机。新克隆重渲染前，先恢复本片的录音和所用声音素材，或按工程记录重新生成。开源技能的固定版本、参考片发布页、单片来源说明和本地存放路径都在[参考资料来源](explore/参考资料来源.md)。

## 本项目的 Agent 和技能

| 用途 | 公共文件 | Codex 项目入口 | agy 项目入口 |
|---|---|---|---|
| 会话规则 | `AGENTS.md` | `AGENTS.md` | `AGENTS.md` |
| 小帅动画与封面技能 | `agents/skills/` | `.codex/skills` 软链接 | `.agents/skills` 软链接 |
| 导演、编剧、制作、审阅 | `agents/roles/*.md` | `.codex/agents/*.toml` 引用对应职责文件 | `.agents/agents` 软链接 |

新增项目技能时，在 `agents/skills/<技能名>/SKILL.md` 维护一份即可。Antigravity 通过 `.agents/skills/` 发现它，在 agy 中用 `/skills` 查看。项目也提供 `.gemini/skills` 软链接供 Gemini CLI 使用，三个入口共用同一份文件。[Antigravity 技能发现机制](https://antigravity.google/docs/customization-discovery/) · [Gemini CLI 技能目录](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/skills.md)

在 agy 用 `/agents` 查看项目角色。两端使用相同的角色名 `video-director`、`video-writer`、`video-maker`、`video-reviewer`。维护角色时编辑公共 Markdown；运行权限、登录与模型选择由各客户端管理。[agy 项目角色规范](https://antigravity.google/docs/subagents/)

## 建片与续作

有 UTF-8 原稿文件时，在根目录运行 `npm run project:new -- "片名" "./原稿.md"`。只有已定选题时省略原稿路径。小帅动画可以在已有片目录安装模板，具体命令见[小帅制作手册](agents/skills/xiaoshuai-motion-film/references/制作与交付.md)。新片目录与状态字段由[项目模板](src/project-layout.json)定义。

每个项目的 `project.json` 记录当前阶段和版本路径，候选稿件与预演随片保存。[交审与导出](src/film-review.md) · [配音](src/film-voice.md) · [动态预演](src/film-media.md)
