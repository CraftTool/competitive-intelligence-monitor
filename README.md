# 竞品情报监控与周报系统

自动收集竞品情报，生成PDF周报并通过邮件推送。

## 功能特性

- **多竞品情报收集**：自动搜索每个竞品的官网动态、社交媒体、用户口碑、招聘信息
- **智能汇总分析**：
  - 单竞品汇总：整合4路搜索结果为结构化摘要
  - 多竞品聚合：横向对比、差异分析、趋势洞察
- **自动化报告生成**：Markdown → PDF，自动上传对象存储
- **邮件推送**：将PDF链接发送给团队

## 系统架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        主图 (Main Graph)                        │
│                                                                 │
│  输入: "字节跳动,腾讯,阿里"                                       │
│        │                                                        │
│        ▼                                                        │
│  ┌──────────┐                                                   │
│  │①输入解析  │  → competitors: ["字节跳动","腾讯","阿里"]         │
│  └─────┬────┘                                                   │
│        │                                                        │
│  ┌─────▼────────────────────┐                                   │
│  │  ②竞品循环处理 [looparray]  │  ← 子图(每个竞品调一次)           │
│  │  ┌──────────────────────┐ │                                   │
│  │  │  Subgraph (每次一个) │ │                                   │
│  │  │                      │ │                                   │
│  │  │  搜索官网 ──┐        │ │                                   │
│  │  │  搜索社交 ──┼─并行    │ │                                   │
│  │  │  搜索评论 ──┤        │ │                                   │
│  │  │  搜索招聘 ──┘        │ │                                   │
│  │  │        │             │ │                                   │
│  │  │        ▼             │ │                                   │
│  │  │  竞品汇总(LLM)       │ │                                   │
│  │  └────────┬─────────────┘ │                                   │
│  └───────────┼───────────────┘                                   │
│              │                                                  │
│              ▼                                                  │
│  ┌──────────────────────────┐                                   │
│  │  ③聚合分析报告 [Agent]   │  ← LLM (pro)                     │
│  └────────────┬─────────────┘                                   │
│               │                                                  │
│               ▼                                                  │
│  ┌──────────────────────────┐                                   │
│  │  ④生成周报PDF [Task]     │                                   │
│  └────────────┬─────────────┘                                   │
│               │                                                  │
│               ▼                                                  │
│  ┌──────────────────────────┐                                   │
│  │  ⑤邮件推送 [Task]        │                                   │
│  └────────────┬─────────────┘                                   │
│               │                                                  │
│               ▼                                                  │
│  输出: { report_url, email_sent }                                │
└─────────────────────────────────────────────────────────────────┘
```

## 快速开始

### 环境要求

- Python 3.11+
- uv 包管理器

### 安装依赖

```bash
uv sync
```

### 本地运行

```bash
# 运行完整工作流
bash scripts/local_run.sh -m flow

# 运行单个节点
bash scripts/local_run.sh -m node -n node_name

# 启动HTTP服务
bash scripts/http_run.sh -m http -p 5000
```

### API调用示例

```bash
curl -X POST http://localhost:5000/run \
  -H "Content-Type: application/json" \
  -d '{"competitors_input": "字节跳动,腾讯,阿里"}'
```

## 输入输出

### 输入

```json
{
  "competitors_input": "字节跳动,腾讯,阿里"
}
```

### 输出

```json
{
  "report_url": "https://oss.xxx/competitive_weekly_report.pdf",
  "email_sent": true
}
```

## PDF报告内容

生成的周报包含以下章节：

1. **📊 竞品概览** - 表格形式展示各竞品核心信息
2. **🚀 产品动态** - 各竞品最新产品/功能更新
3. **📣 营销活动** - 社交媒体表现和营销动作
4. **💬 用户口碑** - 正负面评价分析
5. **👥 人才动向** - 招聘方向判断战略重点
6. **⚡ 差异化分析** - 优势/劣势/机会/威胁
7. **📈 趋势总结与建议** - 行业趋势和行动建议

## 项目结构

```
├── config/                          # LLM配置文件
│   ├── competitor_summary_llm_cfg.json
│   └── analysis_report_llm_cfg.json
├── src/
│   ├── graphs/                      # 工作流编排
│   │   ├── state.py                 # 状态定义
│   │   ├── graph.py                 # 主图编排
│   │   ├── loop_graph.py            # 子图编排
│   │   └── nodes/                   # 节点实现
│   │       ├── input_parse_node.py
│   │       ├── competitor_loop_node.py
│   │       ├── analysis_report_node.py
│   │       ├── report_gen_node.py
│   │       ├── email_push_node.py
│   │       ├── search_website_node.py
│   │       ├── search_social_node.py
│   │       ├── search_reviews_node.py
│   │       ├── search_jobs_node.py
│   │       └── competitor_summary_node.py
│   └── main.py                      # 主入口
├── AGENTS.md                        # 项目结构索引
└── README.md                        # 本文件
```

## 技术栈

- **LangGraph** - 工作流编排框架
- **coze-coding-dev-sdk** - 技能调用SDK
  - Web Search - 网络搜索
  - LLM - 大语言模型 (doubao-seed-2-0-lite/pro)
  - Document Generation - PDF生成
  - Email - 邮件推送

## 配置说明

### 邮件推送配置

在 `src/graphs/graph.py` 中配置收件人列表：

```python
config = RunnableConfig(configurable={"recipients": ["your-email@example.com"]})
```

### 搜索时间范围

默认搜索近一周的信息，可在各搜索节点中修改 `time_range` 参数：

```python
response = client.search(
    query=query,
    time_range="1w"  # 可选: "1d", "1w", "1m"
)
```

## License

MIT
