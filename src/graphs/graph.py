# 主图编排：竞品情报监控与周报工作流
from langgraph.graph import StateGraph, END
from graphs.state import GlobalState, GraphInput, GraphOutput
from graphs.nodes.input_parse_node import input_parse_node
from graphs.nodes.competitor_loop_node import competitor_loop_node
from graphs.nodes.analysis_report_node import analysis_report_node
from graphs.nodes.report_gen_node import report_gen_node
from graphs.nodes.email_push_node import email_push_node


# ============ 主图编排 ============

# 创建主图
builder = StateGraph(
    GlobalState,
    input_schema=GraphInput,
    output_schema=GraphOutput
)

# 添加节点（直接使用原始节点函数，LangGraph会自动处理状态转换）
builder.add_node("input_parse", input_parse_node)
builder.add_node("competitor_loop", competitor_loop_node, metadata={"type": "looparray"})
builder.add_node("analysis_report", analysis_report_node, metadata={"type": "agent", "llm_cfg": "config/analysis_report_llm_cfg.json"})
builder.add_node("report_gen", report_gen_node)
builder.add_node("email_push", email_push_node)

# 设置入口点
builder.set_entry_point("input_parse")

# 添加边（线性流程）
builder.add_edge("input_parse", "competitor_loop")
builder.add_edge("competitor_loop", "analysis_report")
builder.add_edge("analysis_report", "report_gen")
builder.add_edge("report_gen", "email_push")
builder.add_edge("email_push", END)

# 编译主图
main_graph = builder.compile()
