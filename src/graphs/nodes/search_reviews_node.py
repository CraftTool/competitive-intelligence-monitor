# 搜索用户评论节点
import os
import json
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import SearchClient
from graphs.state import SearchReviewsInput, SearchReviewsOutput


def search_reviews_node(
    state: SearchReviewsInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> SearchReviewsOutput:
    """
    title: 搜索用户评论
    desc: 搜索竞品的用户评价和口碑信息
    integrations: Web Search
    """
    ctx = runtime.context
    competitor_name = state.competitor_name
    
    # 构建搜索查询
    query = f"{competitor_name} 员工评价 用户口碑 体验"
    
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
    
    reviews_info = "\n".join(result_parts) if result_parts else f"未找到{competitor_name}用户评论相关信息"
    
    return SearchReviewsOutput(reviews_info=reviews_info)
