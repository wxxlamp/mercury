# 口播 V1 审稿备注

暂定受众为用过办公 Agent、好奇关机后任务能否继续的观众。听完应能说清谁在推进任务、谁在执行工具，以及沙箱回收后还能找回什么。

| 段号 | 相对原稿的改动及核对依据 |
| --- | --- |
| S01、S03 | 把原稿的手机派单与销售表合成开场，保留本地 Codex 作为例子。关机实验是设问，云端继续的前提是服务端已经接手并能读取输入。 |
| S02 | “华东”筛选失效是为解释反馈循环设计的假设例子。保留 ReAct 的原意。[ReAct 原论文](https://arxiv.org/abs/2210.03629) |
| S04 | 用同名网页说明为什么需要隔离写入范围。独立轻量虚拟机是一种实现；工作目录、网络和授权的配置另有作用。[Firecracker 项目说明](https://firecracker-microvm.github.io/) |
| S05 | 保留两种部署方式。将“手脑分离”准确归到 Anthropic 对自身 Managed Agents 架构的描述；文中也记录了早期组件共处一个容器的实现。[Anthropic 工程文章](https://www.anthropic.com/research/managed-agents) |
| S06 | 分开讲持久文件、浏览器进程和任务记录。能重启进程，也能在平台支持时恢复内存状态；给普通观众保留这两种选择。[Modal 沙箱快照](https://modal.com/docs/guide/sandbox-snapshots) · [Anthropic 对会话记录的说明](https://www.anthropic.com/research/managed-agents) |
| S07 | 让权限差别落在“读销量”和“改订单”这两个动作上。网关示例以目标服务和请求授权范围为前提。[Managed Agents 部署与凭证配置](https://platform.claude.com/docs/en/managed-agents/secure-deployment) |
| S08、S09 | 将预装、预热和恢复放在“第二天加一个地区”的场景里。具体休眠时间和价格随平台变化，正文只讲权衡。[Modal 对沙箱预热池的说明](https://modal.com/docs/guide/sandbox-snapshots) · [AWS 对预初始化资源及额外计费的说明](https://docs.aws.amazon.com/us_en/lambda/latest/dg/lambda-concurrency.html) |

## 待作者确认

原稿开头点名千问办公、WorkBuddy、Codex。V1 将入口改为销售表任务，只在解释本地运行时点名 Codex。“华东”筛选和两份同名看板均为示意剧情。请确认是否采用这一叙述角度；若要还原某款产品的真实操作，需明确产品和运行模式，再核对相应界面。
