## 项目概述
- **名称**: 竞品情报监控与周报系统
- **功能**: 自动收集竞品情报，生成PDF周报并通过邮件推送

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| input_parse | `nodes/input_parse_node.py` | task | 解析用户输入的竞品名称列表 | - | - |
| competitor_loop | `nodes/competitor_loop_node.py` | looparray | 遍历竞品列表，调用子图处理每个竞品 | - | - |
| analysis_report | `nodes/analysis_report_node.py` | agent | 聚合分析所有竞品情报，生成Markdown报告 | - | `config/analysis_report_llm_cfg.json` |
| report_gen | `nodes/report_gen_node.py` | task | 将Markdown报告转换为PDF | - | - |
| email_push | `nodes/email_push_node.py` | task | 通过邮件发送PDF报告链接 | - | - |
| search_website | `nodes/search_website_node.py` | task | 搜索竞品官网产品动态 | - | - |
| search_social | `nodes/search_social_node.py` | task | 搜索竞品社交媒体动态 | - | - |
| search_reviews | `nodes/search_reviews_node.py` | task | 搜索竞品用户评论口碑 | - | - |
| search_jobs | `nodes/search_jobs_node.py` | task | 搜索竞品招聘信息 | - | - |
| competitor_summary | `nodes/competitor_summary_node.py` | agent | 整合4路搜索结果为结构化摘要 | - | `config/competitor_summary_llm_cfg.json` |

**类型说明**: task(普通任务节点) / agent(大模型节点) / looparray(列表循环)

## 子图清单
| 子图名 | 文件位置 | 功能描述 | 被调用节点 |
|-------|---------|------|---------|
| competitor_subgraph | `graphs/loop_graph.py` | 处理单个竞品：并行搜索4路信息并汇总 | competitor_loop |

## 技能使用
- 节点`search_website/search_social/search_reviews/search_jobs`使用Web Search技能
- 节点`competitor_summary`使用大语言模型技能 (doubao-seed-2-0-lite-260215)
- 节点`analysis_report`使用大语言模型技能 (doubao-seed-2-0-pro-260215)
- 节点`report_gen`使用文档生成技能
- 节点`email_push`使用邮件技能

## 工作流说明
1. **输入**: 竞品名称列表，逗号分隔（如"字节跳动,腾讯,阿里"）
2. **子图执行**: 每个竞品并行搜索4路信息（官网、社交、评论、招聘），然后LLM汇总
3. **聚合分析**: 对所有竞品情报进行横向对比、差异分析、趋势洞察
4. **报告生成**: Markdown转PDF，上传对象存储
5. **邮件推送**: 发送PDF链接给指定收件人

## 配置文件说明
- `config/competitor_summary_llm_cfg.json`: 单竞品情报汇总模型配置
- `config/analysis_report_llm_cfg.json`: 多竞品聚合分析模型配置
