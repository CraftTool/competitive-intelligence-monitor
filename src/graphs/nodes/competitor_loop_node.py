# 竞品循环节点（调用子图处理每个竞品）
import logging
from typing import Dict
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import CompetitorLoopInput, CompetitorLoopOutput, SubgraphInput
from graphs.loop_graph import competitor_subgraph

logger = logging.getLogger(__name__)


def competitor_loop_node(
    state: CompetitorLoopInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> CompetitorLoopOutput:
    """
    title: 竞品循环处理
    desc: 遍历竞品列表，调用子图收集每个竞品的情报
    integrations: 
    """
    ctx = runtime.context
    competitors = state.competitors
    
    # 竞品情报数据映射
    competitor_data_map: Dict[str, Dict] = {}
    
    # 串行处理每个竞品（避免搜索频率过高）
    for competitor_name in competitors:
        logger.info(f"开始处理竞品: {competitor_name}")
        
        # 调用子图处理单个竞品
        subgraph_input = SubgraphInput(competitor_name=competitor_name)
        subgraph_result = competitor_subgraph.invoke(subgraph_input)
        
        # 保存结果
        competitor_data_map[competitor_name] = subgraph_result.get("summary", {})
        logger.info(f"竞品 {competitor_name} 处理完成")
    
    return CompetitorLoopOutput(competitor_data_map=competitor_data_map)
