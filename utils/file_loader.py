"""
文件加载工具
1.提取文件md5值(查重)
2.列出/data目录下的所有文件
3.pdf/text加载器
"""

import os
import hashlib
from utils.logger_handler import logger
from langchain_core.documents import Document
from langchain_community.document_loaders import TextLoader,PyPDFLoader
from utils.get_path import get_abs_path


def get_file_md5(filepath: str): # 获取文件的md5值
    # 判断目录是否存在
    if not os.path.exists(filepath):
        logger.error(f"[md5计算]文件{filepath}不存在")
        return

    # 判断是否为文件
    if not os.path.isfile(filepath):
        logger.error(f"[md5计算]文件{filepath}不存在")
        return

    md5_boj=hashlib.md5()
    chunk_size=4096 # 分块读取文件，4KB

    try:
        with open(filepath,"rb") as f:
            while chunk:=f.read(chunk_size):
                md5_boj.update(chunk)
            """
            python8后的语法，海象运算符
            等价于：
            chunk=f.read(chunk_size)
            while chunk:
                md5_boj.update(chunk)
                chunk=f.read(chunk_size)
            """
            return md5_boj.hexdigest()
    except Exception as e:
        logger.error(f"[md5计算]文件{filepath}加密失败：{str(e)}")

def get_filename_lists(dirpath: str,allowlist: tuple[str,...]): #获取data目录下添加的文件列表
    files=[]

    if not os.path.isdir(dirpath):
        logger.error(f"[get_filename_lists]{dirpath}路径错误")

    for f in os.listdir(dirpath):
        if f.endswith(allowlist):
            files.append(os.path.join(dirpath,f))

    return tuple(files)

def pdf_loader(filepath:str,passwd:str=None): # 读取pdf文件
    return PyPDFLoader(file_path=filepath,password=passwd).load()

def text_loader(filepath:str,encoding: str="utf-8"): # 读取text文件
    return TextLoader(file_path=filepath,encoding=encoding).load()

if __name__=="__main__":
    # print(get_filename_lists(get_abs_path("data"),allowlist=("txt","pdf")))

    print(text_loader(get_abs_path("data\\扫地机器人100问2.txt")))

