# 竞品情报监控与周报工作流 - 状态定义
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


# ============ 全局状态定义 ============
class GlobalState(BaseModel):
    """全局状态定义"""
    competitors_input: str = Field(default="", description="用户输入的竞品字符串，如'字节跳动,腾讯,阿里'")
    competitors: List[str] = Field(default=[], description="解析后的竞品名称列表")
    competitor_data_map: Dict[str, Dict] = Field(default={}, description="各竞品情报数据映射，key为竞品名，value为情报摘要")
    aggregated_report_md: str = Field(default="", description="聚合分析后的Markdown报告内容")
    report_url: str = Field(default="", description="生成的PDF报告URL")
    email_sent: bool = Field(default=False, description="邮件是否发送成功")


# ============ 图的输入输出定义 ============
class GraphInput(BaseModel):
    """工作流的输入"""
    competitors_input: str = Field(..., description="竞品名称列表，逗号分隔，如'字节跳动,腾讯,阿里'")


class GraphOutput(BaseModel):
    """工作流的输出"""
    report_url: str = Field(..., description="生成的PDF报告URL")
    email_sent: bool = Field(..., description="邮件是否发送成功")


# ============ 主图节点出入参定义 ============

# ① 输入解析节点
class InputParseInput(BaseModel):
    competitors_input: str = Field(..., description="用户输入的竞品字符串")


class InputParseOutput(BaseModel):
    competitors: List[str] = Field(..., description="解析后的竞品名称列表")


# ② 竞品循环节点（调用子图）
class CompetitorLoopInput(BaseModel):
    competitors: List[str] = Field(..., description="待处理的竞品名称列表")


class CompetitorLoopOutput(BaseModel):
    competitor_data_map: Dict[str, Dict] = Field(..., description="各竞品情报数据映射")


# ③ 聚合分析报告节点 (Agent)
class AnalysisReportInput(BaseModel):
    competitor_data_map: Dict[str, Dict] = Field(..., description="各竞品情报数据")


class AnalysisReportOutput(BaseModel):
    aggregated_report_md: str = Field(..., description="聚合分析后的Markdown报告")


# ④ 报告生成节点
class ReportGenInput(BaseModel):
    aggregated_report_md: str = Field(..., description="Markdown格式的报告内容")


class ReportGenOutput(BaseModel):
    report_url: str = Field(..., description="生成的PDF报告URL")


# ⑤ 邮件推送节点
class EmailPushInput(BaseModel):
    report_url: str = Field(..., description="PDF报告的URL")


class EmailPushOutput(BaseModel):
    email_sent: bool = Field(..., description="邮件是否发送成功")


# ============ 子图节点出入参定义 ============

# 子图全局状态（使用Annotated处理并行更新）
from typing import Annotated
from operator import add


class SubgraphState(BaseModel):
    """子图全局状态（处理单个竞品）"""
    competitor_name: str = Field(default="", description="当前处理的竞品名称")
    # 4路搜索结果，使用Optional避免并行更新冲突
    website_info: Optional[str] = Field(default="", description="官网搜索结果")
    social_info: Optional[str] = Field(default="", description="社交媒体搜索结果")
    reviews_info: Optional[str] = Field(default="", description="用户评论搜索结果")
    jobs_info: Optional[str] = Field(default="", description="招聘信息搜索结果")
    summary: Optional[Dict] = Field(default={}, description="汇总后的竞品情报摘要")


# 子图输入输出
class SubgraphInput(BaseModel):
    competitor_name: str = Field(..., description="待处理的竞品名称")


class SubgraphOutput(BaseModel):
    competitor_name: str = Field(..., description="处理的竞品名称")
    summary: Dict = Field(..., description="竞品情报摘要")


# ⑥ 搜索官网信息节点
class SearchWebsiteInput(BaseModel):
    competitor_name: str = Field(..., description="竞品名称")


class SearchWebsiteOutput(BaseModel):
    website_info: str = Field(..., description="官网搜索结果摘要")


# ⑦ 搜索社交媒体节点
class SearchSocialInput(BaseModel):
    competitor_name: str = Field(..., description="竞品名称")


class SearchSocialOutput(BaseModel):
    social_info: str = Field(..., description="社交媒体搜索结果摘要")


# ⑧ 搜索用户评论节点
class SearchReviewsInput(BaseModel):
    competitor_name: str = Field(..., description="竞品名称")


class SearchReviewsOutput(BaseModel):
    reviews_info: str = Field(..., description="用户评论搜索结果摘要")


# ⑨ 搜索招聘信息节点
class SearchJobsInput(BaseModel):
    competitor_name: str = Field(..., description="竞品名称")


class SearchJobsOutput(BaseModel):
    jobs_info: str = Field(..., description="招聘信息搜索结果摘要")


# ⑩ 竞品情报汇总节点 (Agent)
class CompetitorSummaryInput(BaseModel):
    competitor_name: str = Field(..., description="竞品名称")
    website_info: str = Field(..., description="官网搜索结果")
    social_info: str = Field(..., description="社交媒体搜索结果")
    reviews_info: str = Field(..., description="用户评论搜索结果")
    jobs_info: str = Field(..., description="招聘信息搜索结果")


class CompetitorSummaryOutput(BaseModel):
    summary: Dict = Field(..., description="汇总后的竞品情报摘要")
