import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))

import os
import json
import logging
from dotenv import load_dotenv
from app.services.github_client import get_pr_diff
from app.schemas.review import ReviewReport
from openai import OpenAI
import requests
from app.core.prompts import PROMPT
load_dotenv()
GITHUB_TOKEN=os.getenv("GITHUB_TOKEN")
MAX_RETRIES=int(os.getenv("MAX_RETRIES","3"))
LLM_API_KEY=os.getenv("LLM_API_KEY")
LLM_BASE_URL=os.getenv("LLM_BASE_URL")
LLM_MODEL_NAME=os.getenv("LLM_MODEL_NAME")
LLM_TEMPERATURE=os.getenv("LLM_TEMPERATURE")
PROXIES=os.getenv("PROXIES")
logger=logging.getLogger(__name__)
client=OpenAI(
    api_key=LLM_API_KEY,
    base_url=LLM_BASE_URL
)
def analyze_diff_with_llm(diff_text:str)->ReviewReport:
    schema_json=json.dumps(ReviewReport.model_json_schema(),ensure_ascii=False)
    messages=[
        {"role":"system","content":PROMPT},
        {"role":"system","content":f"你必须严格按照以下 JSON Schema 输出：\n{schema_json}"},
        {"role":"user","content":f"请审查以下代码{diff_text}"}
    ]
    try:
        response=client.chat.completions.create(
            model=LLM_MODEL_NAME,
            messages=messages,
            response_format={"type":"json_object"},
            temperature=LLM_TEMPERATURE
        )
        content=response.choices[0].message.content
        logger.info("大模型审查完成已经成功返回json字段")
        report=ReviewReport.model_validate_json(content)
        return report
    except Exception as e:
        logger.error("大模型调用或者解析失败")
        return ReviewReport(
            summary="大模型调用或者解析失败",
            issues=[],
            test_required=False
        )

def process_pr_review(repo_full_name:str,pr_number:int):
    logger.info(f"====启动PR审查流程：{repo_full_name} #{pr_number}====")
    diff_text=get_pr_diff(repo_full_name,pr_number)
    if not diff_text:
        logger.error("拉取Diff失败，终止流程")
        return 
    try:
        report=analyze_diff_with_llm(diff_text)
    except Exception as e:
        logger.error(f"大模型调用异常：{e}")
        return
    markdown_body=f"## AI 智能审查报告\n\n**总结**: {report.summary}\n\n"
    if report.issues:
        markdown_body+="### 发现的问题：\n"
        for issue in report.issues:
            markdown_body+=f"- **[{issue.issue_type}]** `{issue.file_path}`(行号：{issue.line_number})::{issue.description}\n"
    else:
        markdown_body+="### 未发现明显的语法或安全漏洞\n"
    post_pr_comment(repo_full_name,pr_number,markdown_body)

def post_pr_comment(repo_full_name:str,pr_number:int,comment_body:str):
    url=f"https://api.github.com/repos/{repo_full_name}/issues/{pr_number}/comments"
    headers={
        "Authorization":f"Bearer {GITHUB_TOKEN}",
        "Accept":"application/vnd.github.v3+json"
    }
    payload={
        "body":comment_body
    }
    try:
        response=requests.post(url=url,headers=headers,json=payload,timeout=60)
        if response.status_code==201:
            logger.info(f"成功在PR #{pr_number}留下评论")
        else:
            logger.error(f"发送评论失败，状态码：{response.status_code},详情：{response.text}")
    except Exception as e:
        logger.error(f"发送评论异常{e}")