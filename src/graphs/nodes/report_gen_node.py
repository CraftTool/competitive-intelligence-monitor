# 报告生成节点
import logging
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import DocumentGenerationClient
from graphs.state import ReportGenInput, ReportGenOutput

logger = logging.getLogger(__name__)


def report_gen_node(
    state: ReportGenInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ReportGenOutput:
    """
    title: 生成周报PDF
    desc: 将Markdown报告转换为PDF文档并上传至对象存储
    integrations: 文档生成
    """
    ctx = runtime.context
    
    # 使用文档生成客户端
    client = DocumentGenerationClient()
    
    # 生成PDF（文件名必须为英文）
    report_url = client.create_pdf_from_markdown(
        markdown_content=state.aggregated_report_md,
        title="competitive_weekly_report"
    )
    
    logger.info(f"PDF报告已生成: {report_url}")
    
    return ReportGenOutput(report_url=report_url)
