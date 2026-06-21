"""
加载提示词文件(.yml)
"""

from utils.logger_handler import logger
from utils.get_path import get_abs_path
from utils.yaml_loader import prompts_conf

def load_main_prompt():
    try:
        load_file_path=get_abs_path(prompts_conf['main_prompts'])
    except KeyError as e:
        logger.error("[load_main_prompt]prompts_conf.yml中没有找到main_prompts项")
        raise e
    try:
        return open(load_file_path,'r',encoding="utf-8").read()
    except Exception as e:
        logger.error(f"[load_main_prompt]解析文件出现错误：{e}")

def load_rag_prompt():
    try:
        load_file_path=get_abs_path(prompts_conf['rag_prompts'])
    except KeyError as e:
        logger.error("[load_main_prompt]prompts_conf.yml中没有找到rag_prompt项")
        raise e
    try:
        return open(load_file_path,'r',encoding="utf-8").read()
    except Exception as e:
        logger.error(f"[load_main_prompt]解析文件出现错误：{e}")

def load_report_prompt():
    try:
        load_file_path=get_abs_path(prompts_conf['report_prompts'])
    except KeyError as e:
        logger.error("[load_main_prompt]prompts_conf.yml中没有找到report_prompt项")
        raise e
    try:
        return open(load_file_path,'r',encoding="utf-8").read()
    except Exception as e:
        logger.error(f"[load_main_prompt]解析文件出现错误：{e}")

if __name__=="__main__":
    print(load_main_prompt())