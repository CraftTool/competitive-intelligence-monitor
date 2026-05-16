# 聚合分析报告节点 (Agent)
import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from graphs.state import AnalysisReportInput, AnalysisReportOutput


def analysis_report_node(
    state: AnalysisReportInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AnalysisReportOutput:
    """
    title: 聚合分析报告
    desc: 对所有竞品情报进行横向对比、差异分析、趋势洞察，生成Markdown报告
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件（从config的metadata中获取路径）
    llm_cfg_path = config.get("configurable", {}).get("llm_cfg") or config.get("metadata", {}).get("llm_cfg")
    if not llm_cfg_path:
        llm_cfg_path = "config/analysis_report_llm_cfg.json"
    
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), llm_cfg_path)
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 将竞品数据转为JSON字符串
    competitor_data_json = json.dumps(state.competitor_data_map, ensure_ascii=False, indent=2)
    
    # 使用jinja2渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({
        "competitor_data": competitor_data_json
    })
    
    # 构建消息
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    # 调用LLM
    client = LLMClient(ctx=ctx)
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-2-0-pro-260215"),
        temperature=llm_config.get("temperature", 0.5),
        top_p=llm_config.get("top_p", 0.0),
        max_completion_tokens=llm_config.get("max_completion_tokens", 8192)
    )
    
    # 解析响应内容
    content = response.content
    if isinstance(content, str):
        report_md = content.strip()
    elif isinstance(content, list):
        text_parts = []
        for item in content:
            if isinstance(item, str):
                text_parts.append(item)
            elif isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
        report_md = "\n".join(text_parts).strip()
    else:
        report_md = str(content)
    
    return AnalysisReportOutput(aggregated_report_md=report_md)
