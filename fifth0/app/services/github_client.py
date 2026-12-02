import os
import requests
import logging
from dotenv import load_dotenv
load_dotenv()
logger=logging.getLogger(__name__)
GITHUB_TOKEN=os.getenv("GITHUB_TOKEN")
PROXIES=os.getenv("PROXIES")
def get_pr_diff(repo_full_name:str,pr_number:int)->str:
    url=f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}/files"
    headers={
        "Authorization":f"Bearer {GITHUB_TOKEN}",
        "Accept":"application/vnd.github.v3+json"
    }
    try:
        response=requests.get(url,headers=headers,timeout=10)
        files_data=response.json()
        diff_texts=[]
        for file in files_data:
            filename=file["filename"]
            patch=file["patch"]
            if not patch:
                continue
            cleaned_lines=[]
            for line in patch.split("\n"):
                if line.startswith("---") or line.startswith("+++") or line.startswith("@@"):
                    continue
                if line.startswith("-"):
                    continue
                if line.startswith("+"):
                    cleaned_lines.append(f"[新增行]：{line[1:]}")
                elif line.startswith(" "):
                    cleaned_lines.append(f" {line[1:]}")
            if cleaned_lines:
                diff_texts.append(f"---文件{filename}---\n"+"\n".join(cleaned_lines))
        final_diff="\n".join(diff_texts)
        logger.info(f"成功拉取并清洗diff，总长度：{len(final_diff)}字符")
        return final_diff
    except Exception as e:
        logger.error(f"拉取或者清洗diff失败：{e}")
        return ""