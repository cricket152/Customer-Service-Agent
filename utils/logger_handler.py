"""
创建工具：“记录运行日志工具”
"""
import logging
import os
from datetime import datetime
from utils.get_path import get_abs_path

#获取日志文件绝对路径
LOG_PATH=get_abs_path("logs")

#若无，创建目录
os.makedirs(LOG_PATH,exist_ok=True)

#创建格式器对象
LOG_FORMAT=logging.Formatter(
    "%(asctime)s - %(levelname)-8s - %(module)s:%(lineno)d - %(message)s"
)

#创建Logger实例对象，内置控制台处理器和文件处理器
def get_logger(
        name:str="agent",
        console_level:int=logging.INFO,
        file_level:int=logging.DEBUG,
        log_file=None
)->logging.Logger:
    #创建Logger实例
    logger=logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    #防止logger已经有处理器了导致反复添加
    if logger.handlers:
        return logger

    #控制台Handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(console_level)
    console_handler.setFormatter(LOG_FORMAT)

    logger.addHandler(console_handler)

    #文件Handler
    if not log_file:
        log_file=os.path.join(LOG_PATH,f"{name}_{datetime.now().strftime('%Y%m%d %H%M%S')}.log")

    file_handler=logging.FileHandler(log_file,encoding="utf-8")
    file_handler.setLevel(file_level)
    file_handler.setFormatter(LOG_FORMAT)

    logger.addHandler(file_handler)

    return logger

logger=get_logger()

if __name__=="__main__":
    logger.info("信息日志")
    logger.error("错误日志")
    logger.warning("警告日志")
    logger.debug("调试日志")