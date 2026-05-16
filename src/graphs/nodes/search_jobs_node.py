# 搜索招聘信息节点
import os
import json
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import SearchClient
from graphs.state import SearchJobsInput, SearchJobsOutput


def search_jobs_node(
    state: SearchJobsInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> SearchJobsOutput:
    """
    title: 搜索招聘信息
    desc: 搜索竞品的招聘动态，分析人才战略方向
    integrations: Web Search
    """
    ctx = runtime.context
    competitor_name = state.competitor_name
    
    # 构建搜索查询
    query = f"{competitor_name} 招聘 扩编 人才需求"
    
    # 执行Web搜索
    client = SearchClient(ctx=ctx)
    response = client.search(
        query=query,
        search_type="web",
        count=5,
        need_summary=True,
        time_range="1w"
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
    
    jobs_info = "\n".join(result_parts) if result_parts else f"未找到{competitor_name}招聘相关信息"
    
    return SearchJobsOutput(jobs_info=jobs_info)
