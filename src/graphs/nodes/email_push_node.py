# 邮件推送节点
import json
import logging
import smtplib
import ssl
import time
from email.mime.text import MIMEText
from email.header import Header
from email.utils import formataddr, formatdate, make_msgid
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_workload_identity import Client as IdentityClient
from cozeloop.decorator import observe
from graphs.state import EmailPushInput, EmailPushOutput

logger = logging.getLogger(__name__)


def email_push_node(
    state: EmailPushInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> EmailPushOutput:
    """
    title: 邮件推送
    desc: 将PDF报告链接通过邮件发送给团队
    integrations: 邮件
    """
    ctx = runtime.context
    report_url = state.report_url
    
    @observe
    def send_report_email(subject: str, content: str, to_addrs: list) -> dict:
        """发送报告邮件"""
        try:
            # 获取邮件配置
            identity_client = IdentityClient()
            email_credential = identity_client.get_integration_credential("integration-email-imap-smtp")
            email_config = json.loads(email_credential)
            
            # 构建HTML邮件内容
            html_content = f"""
            <h2>📊 竞品情报周报</h2>
            <p>您好！</p>
            <p>本周的竞品情报分析报告已生成，请点击下方链接查看：</p>
            <p><a href="{report_url}">📥 下载PDF报告</a></p>
            <p>报告链接有效期为24小时。</p>
            <hr>
            <p style="color: #888; font-size: 12px;">此邮件由竞品情报监控系统自动发送</p>
            """
            
            msg = MIMEText(html_content, "html", "utf-8")
            msg["From"] = formataddr(("竞品情报系统", email_config["account"]))
            msg["To"] = ", ".join(to_addrs)
            msg["Subject"] = Header(subject, "utf-8")
            msg["Date"] = formatdate(localtime=True)
            msg["Message-ID"] = make_msgid()
            
            # 发送邮件
            ctx_ssl = ssl.create_default_context()
            ctx_ssl.minimum_version = ssl.TLSVersion.TLSv1_2
            
            with smtplib.SMTP_SSL(
                email_config["smtp_server"],
                email_config["smtp_port"],
                context=ctx_ssl,
                timeout=30
            ) as server:
                server.ehlo()
                server.login(email_config["account"], email_config["auth_code"])
                server.sendmail(email_config["account"], to_addrs, msg.as_string())
                server.quit()
            
            return {"status": "success", "message": f"邮件已发送至 {len(to_addrs)} 位收件人"}
        
        except Exception as e:
            logger.error(f"邮件发送失败: {str(e)}")
            return {"status": "error", "message": str(e)}
    
    # 发送邮件（收件人从配置或环境变量获取，这里使用默认配置）
    # 实际使用时需要配置收件人列表
    to_addrs = config.get("configurable", {}).get("recipients", [])
    
    if not to_addrs:
        logger.warning("未配置邮件收件人，跳过邮件发送")
        return EmailPushOutput(email_sent=False)
    
    result = send_report_email(
        subject="📊 竞品情报周报",
        content=f"报告链接: {report_url}",
        to_addrs=to_addrs
    )
    
    email_sent = result.get("status") == "success"
    logger.info(f"邮件发送结果: {result}")
    
    return EmailPushOutput(email_sent=email_sent)
