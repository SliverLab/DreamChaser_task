import logging
import sys
from mcp.server.mcpserver import MCPServer
from  mcp.server.mcpserver.exceptions import ToolError
from app.services.sandbox import run_command
logger=logging.getLogger(__name__)
mcp=MCPServer("review_pr_service")
@mcp.tool()
def run_tests_in_sandbox(args:str="")->str:
    """在当前项目里用本进程的解释器运行 pytest。
    args 传 pytest 的附加参数，例如 "-q tests/"；留空则跑全部用例。
    """
    result=run_command(args.split() if args.strip() else [])
    if result["returncode"]==0:
        return f"测试通过，标准输出：{result['stdout'] or '无'}"
    else:
        error_msg=(
            f"测试未通过，退出码：{result['returncode']}\n"
            f"标准输出：{result['stdout']}\n"
            f"标准错误：{result['stderr']}"
        )
        logger.error(f"MCP工具执行失败{error_msg}")
        raise ToolError(error_msg)
if __name__=="__main__":
    mcp.run(transport="stdio")