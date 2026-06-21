"""
创建向量库&文本分割器
构造retriever检索项，把上传的文件传入向量库里
"""
import os.path

from langchain_core.documents import Document
from langchain_chroma import Chroma
from langchain_text_splitters import RecursiveCharacterTextSplitter

from utils.yaml_loader import chroma_conf
from model.factory import EmbedModel
from utils.get_path import get_abs_path
from utils.file_loader import pdf_loader,text_loader,get_filename_lists,get_file_md5
from utils.logger_handler import logger

class VectorStoreService:
    def __init__(self):
        self.vector_store=Chroma(
            collection_name=chroma_conf['collection_name'],
            embedding_function=EmbedModel,
            persist_directory=get_abs_path(chroma_conf['persist_directory'])
        )

        self.spliter=RecursiveCharacterTextSplitter(
            chunk_size=chroma_conf['chunk_size'],
            chunk_overlap=chroma_conf['overlap'],
            separators=chroma_conf['separators'],
            length_function=len
        )

    def get_retriever(self):
        return self.vector_store.as_retriever(search_kwargs={"k":chroma_conf["k"]})

    def load_documents(self):
        """
        先用md5做到去重，用加载器加载文件后用文本分割器分割，最后存进向量库内。
        """
        def check_md5(load_md5:str):
            if not os.path.exists(get_abs_path(chroma_conf['md5_path'])):
                open(get_abs_path(chroma_conf['md5_path']),"w",encoding="utf-8").close()
                return False

            with open(get_abs_path(chroma_conf['md5_path']),'r',encoding="utf-8") as f:
                for line in f.readlines():
                    line=line.strip()
                    if load_md5==line:
                        return True
                return False

        def save_md5(load_md5: str):
            with open(get_abs_path(chroma_conf['md5_path']),'a',encoding="utf-8") as f:
                f.write(load_md5)
        #文件加载判断函数
        def get_file_documents(read_path: str):
            if read_path.lower().endswith(".txt"):
                return text_loader(read_path)

            if read_path.lower().endswith(".pdf"):
                return pdf_loader(filepath=read_path)

            return []

        file_path_list=get_filename_lists(get_abs_path(chroma_conf["data_path"]),tuple(chroma_conf["allow_file_list"]))

        #遍历文件
        for path in file_path_list:
            file_md5=get_file_md5(path)

            if check_md5(file_md5):
                logger.info(f"[文件RAG添加]{path}文件已经被添加进知识库，请勿重复添加")
                continue
            try:
                document: list[Document]=get_file_documents(path)

                if not document:
                    logger.warning(f"[文件RAG添加]{path}文件没有有效内容，跳过")
                    continue

                split_document=self.spliter.split_documents(document)
                if not split_document:
                    logger.warning(f"[文件RAG添加]{path}文件切片后没有有效内容，跳过")
                    continue

                self.vector_store.add_documents(split_document)
                save_md5(get_file_md5(path)+'\n')

                logger.info(f"[文件RAG添加]{path}文件成功添加进向量库！")
            except Exception as e:
                logger.error(f"[文件RAG添加]{path}文件加载失败：{str(e)}",exc_info=True)
                continue

if __name__=="__main__":
    vs = VectorStoreService()

    vs.load_documents()
    #
    # retriever = vs.get_retriever()
    #
    # res = retriever.invoke("迷路")
    # for r in res:
    #     print(r.page_content)
    #     print("-"*20)
