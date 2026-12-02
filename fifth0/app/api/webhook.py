import os
import hmac
import hashlib
from fastapi import APIRouter,Request,HTTPException,BackgroundTasks
from dotenv import load_dotenv
from app.core.agent import process_pr_review
load_dotenv()
import logging
logger=logging.getLogger(__name__)
GITHUB_TOKEN=os.getenv("GITHUB_TOKEN")
WEBHOOK_SECRET=os.getenv("WEBHOOK_SECRET")
router=APIRouter()
#签名校验
def verify_signature(payload_body:bytes,signature_header:str):
    if not signature_header:
        return False
    hash_object=hmac.new(WEBHOOK_SECRET.encode("utf-8"),msg=payload_body,digestmod=hashlib.sha256)
    expected_signature="sha256="+hash_object.hexdigest()
    return hmac.compare_digest(signature_header,expected_signature)

#消息路由
@router.post("/webhook")
async def github_webhook(request:Request,background_tasks:BackgroundTasks):
    body=await request.body()
    signature_header=request.headers.get("X-Hub-Signature-256")
    if not verify_signature(body,signature_header):
        logger.error("签名校验失败，请求被拒绝")
        raise HTTPException(status_code=401,detail="Invalid signature")
    event=request.headers.get("X-GitHub-event","")
    if event=="ping":
        logger.info("ping 收到，链路已打通")
        return {"message":"pong"}
    try:
        payload=await request.json()
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Body 不是 JSON：请把 GitHub Webhook 的 Content type 改成 application/json"
        )
    action=payload.get("action")
    if action in ["opened","synchronize"]:
        repo_full_name=payload["repository"]["full_name"]
        pr_number=payload["pull_request"]["number"]
        logger.info(f"收到事件{action}|仓库{repo_full_name}|PR:#{pr_number}")
        background_tasks.add_task(process_pr_review,repo_full_name,pr_number)
        return {"message":"Event received, processing in background"}
    return {"message":"Event ignored"}
