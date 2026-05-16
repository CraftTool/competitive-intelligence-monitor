# 输入解析节点
import logging
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import InputParseInput, InputParseOutput

logger = logging.getLogger(__name__)


def input_parse_node(
    state: InputParseInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> InputParseOutput:
    """
    title: 输入解析
    desc: 解析用户输入的竞品名称字符串，分割成列表
    integrations: 
    """
    ctx = runtime.context
    competitors_input = state.competitors_input
    
    # 分割字符串，去除空白，过滤空项
    competitors = [
        name.strip()
        for name in competitors_input.split(",")
        if name.strip()
    ]
    
    # 记录日志
    logger.info(f"解析竞品列表: {competitors}")
    
    return InputParseOutput(competitors=competitors)
