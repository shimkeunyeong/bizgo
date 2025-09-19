import os
from dotenv import load_dotenv

# LangChain 관련 모듈 임포트
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_openai import ChatOpenAI
# ▼▼▼ [수정] 메모리 및 대화형 체인을 임포트합니다. ▼▼▼
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain

class BizGoRAG:
    """
    세션별 대화 메모리를 관리하는 RAG 서비스 클래스
    """
    def __init__(self):
        print("BizGoRAG 서비스 초기화 시작...")
        load_dotenv()

        # 공통으로 사용할 구성 요소 (LLM, 임베딩 모델 등)
        self.llm = None
        self.embeddings = None
        self.vector_store = None
        
        # ▼▼▼ [추가] 세션별 대화 체인을 저장할 딕셔너리 ▼▼▼
        self.conversational_chains = {}

        self.vector_store_path = "../Data/government_support_vectordb.faiss"

        self.embeddings = HuggingFaceEmbeddings(
            model_name="jhgan/ko-sbert-nli",
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )
        print("임베딩 모델 로드 완료.")

        # OpenAI API 키가 있을 때만 LLM 초기화
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.llm = ChatOpenAI(
                model_name="gpt-3.5-turbo",
                openai_api_key=api_key,
                temperature=0.1
            )
            print("LLM(OpenAI) 모델 로드 완료.")
        else:
            self.llm = None
            print("OpenAI API 키가 없어 LLM을 건너뜁니다. /support-programs/search는 여전히 작동합니다.")

    def setup(self):
        """
        서버 시작 시 벡터 DB를 로드합니다.
        """
        if os.path.exists(self.vector_store_path):
            full_path = os.path.abspath(self.vector_store_path)
            self.vector_store = FAISS.load_local(
                full_path, 
                self.embeddings,
                allow_dangerous_deserialization=True
            )
            print("벡터 DB 로드 완료.")
        else:
            raise FileNotFoundError(f"AI 모델 파일({self.vector_store_path})을 찾을 수 없습니다.")

    def get_conversational_chain(self, session_id: str):
        """
        세션 ID에 해당하는 대화 체인을 가져오거나 새로 생성합니다.
        """
        if session_id not in self.conversational_chains:
            print(f"새로운 세션({session_id})을 위한 대화 체인을 생성합니다.")
            
            # ▼▼▼ [핵심] 세션별 메모리 및 대화 체인 생성 ▼▼▼
            memory = ConversationBufferMemory(
                memory_key='chat_history',
                return_messages=True
            )
            
            chain = ConversationalRetrievalChain.from_llm(
                llm=self.llm,
                retriever=self.vector_store.as_retriever(),
                memory=memory
            )
            self.conversational_chains[session_id] = chain
        
        return self.conversational_chains[session_id]

    def ask(self, question: str, session_id: str) -> str:
        """
        세션 ID를 기반으로 대화를 이어가며 질문에 답변합니다.
        """
        if not self.vector_store:
            return "오류: 벡터 DB가 준비되지 않았습니다."

        # 해당 세션의 대화 체인을 가져옵니다.
        chain = self.get_conversational_chain(session_id)
        
        print(f"세션({session_id})에 질문 전달: {question}")
        result = chain.invoke({"question": question})
        print(f"세션({session_id})에서 답변 생성: {result['answer']}")
        
        return result['answer']
