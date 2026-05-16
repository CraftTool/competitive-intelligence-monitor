# 子图：处理单个竞品的情报收集与汇总
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from graphs.state import (
    SubgraphState,
    SubgraphInput,
    SubgraphOutput,
    SearchWebsiteInput,
    SearchSocialInput,
    SearchReviewsInput,
    SearchJobsInput,
    CompetitorSummaryInput
)
from graphs.nodes.search_website_node import search_website_node
from graphs.nodes.search_social_node import search_social_node
from graphs.nodes.search_reviews_node import search_reviews_node
from graphs.nodes.search_jobs_node import search_jobs_node
from graphs.nodes.competitor_summary_node import competitor_summary_node


# ============ 子图节点包装函数 ============
# 注意：并行节点必须返回dict，而不是BaseModel对象，以避免并行更新冲突

def sub_start(state: SubgraphState) -> Dict[str, Any]:
    """启动节点（不做任何操作，仅用于触发并行搜索）"""
    return {}


def sub_search_website(state: SubgraphState) -> Dict[str, Any]:
    """包装搜索官网节点"""
    input_data = SearchWebsiteInput(competitor_name=state.competitor_name)
    from langchain_core.runnables import RunnableConfig
    from langgraph.runtime import Runtime
    from coze_coding_utils.runtime_ctx.context import new_context
    dummy_config = RunnableConfig(configurable={})
    dummy_runtime = Runtime(context=new_context(method="subgraph"))
    result = search_website_node(input_data, dummy_config, dummy_runtime)
    return {"website_info": result.website_info}


def sub_search_social(state: SubgraphState) -> Dict[str, Any]:
    """包装搜索社交媒体节点"""
    input_data = SearchSocialInput(competitor_name=state.competitor_name)
    from langchain_core.runnables import RunnableConfig
    from langgraph.runtime import Runtime
    from coze_coding_utils.runtime_ctx.context import new_context
    dummy_config = RunnableConfig(configurable={})
    dummy_runtime = Runtime(context=new_context(method="subgraph"))
    result = search_social_node(input_data, dummy_config, dummy_runtime)
    return {"social_info": result.social_info}


def sub_search_reviews(state: SubgraphState) -> Dict[str, Any]:
    """包装搜索用户评论节点"""
    input_data = SearchReviewsInput(competitor_name=state.competitor_name)
    from langchain_core.runnables import RunnableConfig
    from langgraph.runtime import Runtime
    from coze_coding_utils.runtime_ctx.context import new_context
    dummy_config = RunnableConfig(configurable={})
    dummy_runtime = Runtime(context=new_context(method="subgraph"))
    result = search_reviews_node(input_data, dummy_config, dummy_runtime)
    return {"reviews_info": result.reviews_info}


def sub_search_jobs(state: SubgraphState) -> Dict[str, Any]:
    """包装搜索招聘信息节点"""
    input_data = SearchJobsInput(competitor_name=state.competitor_name)
    from langchain_core.runnables import RunnableConfig
    from langgraph.runtime import Runtime
    from coze_coding_utils.runtime_ctx.context import new_context
    dummy_config = RunnableConfig(configurable={})
    dummy_runtime = Runtime(context=new_context(method="subgraph"))
    result = search_jobs_node(input_data, dummy_config, dummy_runtime)
    return {"jobs_info": result.jobs_info}


def sub_competitor_summary(state: SubgraphState) -> Dict[str, Any]:
    """包装竞品汇总节点"""
    input_data = CompetitorSummaryInput(
        competitor_name=state.competitor_name,
        website_info=state.website_info or "",
        social_info=state.social_info or "",
        reviews_info=state.reviews_info or "",
        jobs_info=state.jobs_info or ""
    )
    from langchain_core.runnables import RunnableConfig
    from langgraph.runtime import Runtime
    from coze_coding_utils.runtime_ctx.context import new_context
    dummy_config = RunnableConfig(configurable={"llm_cfg": "config/competitor_summary_llm_cfg.json"})
    dummy_runtime = Runtime(context=new_context(method="subgraph"))
    result = competitor_summary_node(input_data, dummy_config, dummy_runtime)
    return {"summary": result.summary}


# ============ 子图编排 ============

# 创建子图：处理单个竞品
subgraph_builder = StateGraph(
    SubgraphState,
    input_schema=SubgraphInput,
    output_schema=SubgraphOutput
)

# 添加节点
subgraph_builder.add_node("start", sub_start)
subgraph_builder.add_node("search_website", sub_search_website)
subgraph_builder.add_node("search_social", sub_search_social)
subgraph_builder.add_node("search_reviews", sub_search_reviews)
subgraph_builder.add_node("search_jobs", sub_search_jobs)
subgraph_builder.add_node("competitor_summary", sub_competitor_summary)

# 设置入口点
subgraph_builder.set_entry_point("start")

# 并行边：从start同时触发4路搜索
subgraph_builder.add_edge("start", "search_website")
subgraph_builder.add_edge("start", "search_social")
subgraph_builder.add_edge("start", "search_reviews")
subgraph_builder.add_edge("start", "search_jobs")

# 汇聚：所有搜索完成后汇总
# 注意：LangGraph的并行汇聚需要等待所有分支完成
subgraph_builder.add_edge(["search_website", "search_social", "search_reviews", "search_jobs"], "competitor_summary")

# 汇总后结束
subgraph_builder.add_edge("competitor_summary", END)

# 编译子图
competitor_subgraph = subgraph_builder.compile()
