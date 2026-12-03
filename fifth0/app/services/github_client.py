import os
import requests
import logging
from dotenv import load_dotenv
load_dotenv()
logger=logging.getLogger(__name__)
GITHUB_TOKEN=os.getenv("GITHUB_TOKEN")
PROXIES=os.getenv("PROXIES")
def get_pr_files(repo_full_name:str,pr_number:int)->str:
    url=f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}/files"
    headers={
        "Authorization":f"Bearer {GITHUB_TOKEN}",
        "Accept":"application/vnd.github.v3+json"
    }
    try:
        response=requests.get(url,headers=headers,timeout=10)
        if response.status_code!=200:
            logger.error(
                f"拉取PR文件列表失败：status={response.status_code}",
                f"body={response.text[:200]}"
            )
            return []
        files=response.json()
        if not isinstance(files,list):
            logger.error(f"PR文件格式异常，实际类型是{type(files).__name__},期望类型是：list")
            return []
        return files
    except Exception as e:
        statue=getattr(response,"status_code","N/A")#getattr是读属性的意思
        logger.error(f"拉取PR文件异常，状态码：{statue}")
        return []



def build_llm_text(files:list[dict])->str:
        diff_texts=[]
        for file in files:
            filename=file.get("filename","<unknown>")
            patch=file.get("patch","None")
            if not patch:
                continue
            cleaned_lines=[]
            for line in patch.split("\n"):
                if line.startswith("---") or line.startswith("+++") or line.startswith("@@"):
                    continue
                if line.startswith("-"):
                    continue
                if line.startswith("+"):
                    cleaned_lines.append(f"新增文件：{line[1:]}")
                elif line.startswith(" "):
                    cleaned_lines.append(f"{line[1:]}")
            if cleaned_lines:
                diff_texts.append(f"---文件{filename}---\n"+"\n".join(cleaned_lines))
        final_diff="\n\n".join(diff_texts)
        logger.info(f"清洗diff完成，总长度：{len(final_diff)}字符")
        return final_diff
                


# response.json()的样子大概是这样的
# [
#     {
#         "filename": "main.py",
#         "status": "modified",
#         "patch": "@@ -10,3 +10,5 @@\n old line1\n old line2\n+new line A\n+new line B\n unchanged line\n",
#         "additions": 2,
#         "deletions": 0
#     },
#     {
#         "filename": "readme.md",
#         "status": "modified",
#         "patch": "@@ -2,2 +2,2 @@\n-原来的标题\n+更新后的标题\n 普通文本行\n",
#         "additions": 1,
#         "deletions": 1
#     },
#     {
#         "filename": "logo.png",
#         "status": "added",
#         "patch": None
#     }
# ]

