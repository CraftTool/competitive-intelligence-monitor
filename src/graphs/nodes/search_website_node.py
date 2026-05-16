# 搜索官网信息节点
import os
import json
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import SearchClient
from graphs.state import SearchWebsiteInput, SearchWebsiteOutput


def search_website_node(
    state: SearchWebsiteInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> SearchWebsiteOutput:
    """
    title: 搜索官网信息
    desc: 搜索竞品官网最新产品动态信息
    integrations: Web Search
    """
    ctx = runtime.context
    competitor_name = state.competitor_name
    
    # 构建搜索查询
    query = f"{competitor_name} 官网 最新产品动态 2025"
    
    # 执行Web搜索
    client = SearchClient(ctx=ctx)
    response = client.search(
        query=query,
        search_type="web",
        count=5,
        need_summary=True,
        time_range="1w"  # 近一周
    )
    
    # 整合搜索结果
    result_parts = []
    if response.web_items:
        for item in response.web_items:
            if item.title:
                result_parts.append(f"【{item.title}】")
            if item.snippet:
                result_parts.append(item.snippet)
            if item.summary:
                result_parts.append(f"摘要：{item.summary}")
            result_parts.append("")
    
    if response.summary:
        result_parts.insert(0, f"综合摘要：{response.summary}\n")
    
    website_info = "\n".join(result_parts) if result_parts else f"未找到{competitor_name}官网相关信息"
    
    return SearchWebsiteOutput(website_info=website_info)
