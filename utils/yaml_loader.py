"""
加载.yml配置文件
"""

import yaml
from utils.get_path import get_abs_path

def load_rag_yaml(filepath: str=get_abs_path("config/rag_config.yml"),encoding: str="utf-8"):
    with open(filepath,"r",encoding=encoding) as f:
        return yaml.load(f,Loader=yaml.FullLoader) or {}

def load_chroma_yaml(filepath: str=get_abs_path("config/chroma_config.yml"),encoding: str="utf-8"):
    with open(filepath,"r",encoding=encoding) as f:
        return yaml.load(f,Loader=yaml.FullLoader) or {}

def load_prompts_yaml(filepath: str=get_abs_path("config/prompts_config.yml"),encoding: str="utf-8"):
    with open(filepath,"r",encoding=encoding) as f:
        return yaml.load(f,Loader=yaml.FullLoader) or {}

def load_agent_yaml(filepath: str=get_abs_path("config/agent_config.yml"),encoding: str="utf-8"):
    with open(filepath,"r",encoding=encoding) as f:
        return yaml.load(f,Loader=yaml.FullLoader) or {}

rag_conf=load_rag_yaml()
chroma_conf=load_chroma_yaml()
prompts_conf=load_prompts_yaml()
agent_conf=load_agent_yaml()

if __name__=="__main__":
    print(rag_conf)
