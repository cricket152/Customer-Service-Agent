"""
创建工具：“获取该项目根目录”和“将相对路径转化成绝对路径”
"""

import os

def get_root_path()->str:
    # 获取该文件的绝对路径
    current_path=os.path.abspath(__file__)

    current_dir=os.path.dirname(current_path)
    root_path=os.path.dirname(current_dir)

    return root_path

def get_abs_path(path:str)->str:
    if os.path.isabs(path):
        return path

    # 获取根目录
    root_path=get_root_path()
    # 拼接路径
    abs_path=os.path.join(root_path,path)

    return abs_path

if __name__=="__main__":
    print(get_abs_path("logs"))
