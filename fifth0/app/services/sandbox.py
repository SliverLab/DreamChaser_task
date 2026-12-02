import subprocess
import logging
import sys
from pathlib import Path
logger=logging.getLogger(__name__)

BASE_DIR=Path(__file__).resolve().parents[2]

def run_command(args:list[str]|None=None,cwd:str|None=None)->dict:
    """用当前解释器执行 pytest，参数以列表传入，不经 shell。

    args 只放 pytest 的附加参数（如 ["-q","tests/"]），不解析任意命令。
    """
    ##cwd参数是指定在沙箱中执行命令的工作目录，默认是项目根目录
    ##tests/的意思是只在/tests文件夹下找测试用例，-q的作用是告诉pytest精简输出，别打印很多废话
    command=[sys.executable,"-m","pytest",*(args or [])]
    logger.info(f"沙箱中开始执行命令:{command}")
    try:
        result=subprocess.run(
            command,
            shell=False,
            cwd=cwd or str(BASE_DIR),
            capture_output=True,
            text=True,#以字符串格式返回结果
            timeout=30
        )
        logger.info("沙箱执行完毕")
        return {
            "returncode":result.returncode,
            "stdout":result.stdout.strip(),
            "stderr":result.stderr.strip()
        }
    except subprocess.TimeoutExpired as e:
        logger.error("沙箱执行超时")
        partial_out=e.stdout if e.stdout else ""
        return {
            "returncode":-1,
            "stdout":partial_out,
            "stderr":"执行超过30s，已被系统强制停止，可能存在死循环"
        }
    except Exception as e:
        logger.error(f"沙箱执行发生异常：{e}")
        return{
            "returncode":-2,
            "stdout":"",
            "stderr":f"沙箱内部执行异常:{e}"
        }
