# 竞品情报汇总节点 (Agent)
import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from graphs.state import CompetitorSummaryInput, CompetitorSummaryOutput


def competitor_summary_node(
    state: CompetitorSummaryInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> CompetitorSummaryOutput:
    """
    title: 竞品情报汇总
    desc: 将4路搜索结果整合为结构化的竞品情报摘要
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件（从config的metadata或configurable中获取路径）
    llm_cfg_path = config.get("configurable", {}).get("llm_cfg") or config.get("metadata", {}).get("llm_cfg")
    if not llm_cfg_path:
        llm_cfg_path = "config/competitor_summary_llm_cfg.json"
    
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), llm_cfg_path)
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 使用jinja2渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render({
        "competitor_name": state.competitor_name,
        "website_info": state.website_info,
        "social_info": state.social_info,
        "reviews_info": state.reviews_info,
        "jobs_info": state.jobs_info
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
        model=llm_config.get("model", "doubao-seed-2-0-lite-260215"),
        temperature=llm_config.get("temperature", 0.3),
        top_p=llm_config.get("top_p", 0.0),
        max_completion_tokens=llm_config.get("max_completion_tokens", 4096)
    )
    
    # 解析响应内容
    content = response.content
    if isinstance(content, str):
        result_text = content.strip()
    elif isinstance(content, list):
        text_parts = []
        for item in content:
            if isinstance(item, str):
                text_parts.append(item)
            elif isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
        result_text = " ".join(text_parts).strip()
    else:
        result_text = str(content)
    
    # 尝试解析JSON
    try:
        summary = json.loads(result_text)
    except json.JSONDecodeError:
        # 如果不是有效JSON，构建默认结构
        summary = {
            "company": state.competitor_name,
            "product_updates": result_text,
            "market_activity": "",
            "user_sentiment": "",
            "talent_direction": "",
            "key_insights": ""
        }
    
    return CompetitorSummaryOutput(summary=summary)
