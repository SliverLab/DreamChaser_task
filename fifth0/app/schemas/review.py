from pydantic import BaseModel,Field
from typing import List
class Issue(BaseModel):
    file_path:str=Field(description="出错的文件路劲")
    line_number:int=Field(description="出错的行号,如果不确定填0")
    issue_type:str=Field(description="问题的类型：'安全','语法','逻辑'")
    description: str = Field(description="对问题的详细描述")
class ReviewReport(BaseModel):
    summary:str=Field(description="用一句话描述这次PR的质量")
    issues:List[Issue]=Field(description="在这次PR中发现的问题，如果没有问题，就返回空列表")
    test_required:bool=Field(description="评估这次改动是否需要在沙箱中运行测试")