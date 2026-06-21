"""
接收用户输入，利用RAG检索把参考资料和用户输入发给大模型，大模型返回总结内容。
"""
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser

from rag.vector_stores import VectorStoreService
from utils.prompts_loader import load_rag_prompt
from langchain_core.prompts import PromptTemplate
from model.factory import ChatModelFactory

class RagSummarize:
    def __init__(self):
        self.rag=VectorStoreService()
        self.retriever=self.rag.get_retriever()
        self.prompt_text=load_rag_prompt()
        self.prompt_template=PromptTemplate.from_template(self.prompt_text)
        self.model=ChatModelFactory().generator()
        self.chain=self.__init__chain()

    def __init__chain(self):
        chain=self.prompt_template | self.model | StrOutputParser()
        return chain

    def retriever_docs(self,query: str)-> list[Document]:
        return self.retriever.invoke(query)

    def rag_summarize(self,query: str):

        docs=self.retriever_docs(query)

        num=0
        context=""

        for doc in docs:
            num+=1
            context+=f"[参考资料{num}]具体内容：{doc.page_content} | 元数据：{doc.metadata}\n"

        return self.chain.invoke(
            {
                "input":query,
                "context":context
            }
        )

if __name__ == '__main__':

    r1=RagSummarize()

    print(r1.rag_summarize("小户型适合哪些扫地机器人"))
