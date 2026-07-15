from langchain_ollama import OllamaEmbeddings,ChatOllama
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate,ChatPromptTemplate
from langchain_core.documents import Document
from langchain_core.runnables import RunnableLambda,RunnableParallel,RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import HumanMessage
import re
import requests
from bs4 import BeautifulSoup
import sqlite3


from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, MessagesState
from typing import List

def clean_response(text: str):
    """Remove markdown formatting and special characters from LLM response"""
 
    text = re.sub(r'#{1,6}\s+', '', text)
    
 
    text = re.sub(r'\*\*([^*]+)\*\*', r'\1', text)  
    text = re.sub(r'__([^_]+)__', r'\1', text)      
    text = re.sub(r'\*([^*]+)\*', r'\1', text)      
    text = re.sub(r'_([^_]+)_', r'\1', text)        
    
    text = re.sub(r'^\s*[-*+]\s+', '', text, flags=re.MULTILINE)  
    text = re.sub(r'^\s*\d+\.\s+', '', text, flags=re.MULTILINE)
    
   
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = text.strip()
    
    return text


def translator(text,target='ja'):
    url = "https://translate.googleapis.com/translate_a/single"
    params = {
        "client": "gtx",
        "sl": "auto",
        "tl": target,
        "dt": "t",
        "q": text,
    }
    res=requests.get(url,params=params)
    return res.json()[0][0][0]

def summaryData(tag:str,target='ja'):
    url=f"https://asia.nikkei.com/business/{tag}"
    headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }
    
 
    response=requests.get(url=url,headers=headers)
    soup=BeautifulSoup(response.text,'html.parser')
      
   
    cardHeadLine=soup.find_all('h4',class_='StreamArticleCard_streamArticleCardHeadline__ukq5Q')
    cardHeadLineText=[line.text for line in cardHeadLine]
    cardSubhead=soup.find_all('p',class_='StreamArticleCard_streamArticleCardSubhead__izQvq')
    cardSubheadText=[subhead.text for subhead in cardSubhead]



    embeddings=OllamaEmbeddings(model='nomic-embed-text')
    combined_texts = cardHeadLineText + cardSubheadText
    documents_to_add = [Document(page_content=text) for text in combined_texts]

    vector_store_web_scraped = FAISS.from_documents(documents_to_add, embeddings)
    prompt = PromptTemplate(
    template='''You are an expert business analyst tasked with summarizing key information.

    **Your Task:**
    Analyze the context provided below and create exactly 35 concise summary points that capture the most important information.

    **Context:**
    {context}

    **Requirements:**
    - Create exactly 35 bullet points
    - Each point should be clear, specific, and actionable
    - Focus on the most critical business insights
    - Base your summary ONLY on the information provided in the context above
    - Do not add external knowledge or assumptions
    - Keep each point concise (1-2 sentences maximum)
    
    **Output Format:**
    Provide your response as a numbered list of 35 summary points.''',
        input_variables=['context']
    )

    llm=ChatOllama(model='deepseek-r1:1.5b')

    formatted_prompt = prompt.format(context=combined_texts)
    human_message = HumanMessage(content=formatted_prompt)
    parser=StrOutputParser()
    main_chain=llm | parser
    
    answer=main_chain.invoke(human_message.content)
    
    pattern = r'^\d+\.\s+.+$'
    data=[translator(clean_response(value),target) for value in re.findall(pattern, answer, re.MULTILINE)]



    
    return data




# Initialize SQLite connection (stays open)
conn = sqlite3.connect("conversations.db", check_same_thread=False)
memory = SqliteSaver(conn)

# Initialize LLM
llm = ChatOllama(model='deepseek-r1:1.5b')

# Prompt template that includes context
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a helpful assistant. Use the following context to answer questions.
    
Context: {context}

If the context is relevant, use it in your answer. If not, answer based on your knowledge."""),
    ("placeholder", "{messages}")
])

def format_docs(docs):
    """Format retrieved documents into a string"""
    return "\n\n".join(doc.page_content for doc in docs)

def chat_with_context(state: MessagesState):
    """Chat function that includes retriever context"""
    # Get context string from state (not retriever object)
    context = state.get("context", "")
    messages = state["messages"]
    
    if context:
        # Create prompt with context
        messages_with_context = [
            ("system", f"""You are a helpful assistant. Use the following context to answer questions.

Context: {context}

If the context is relevant, use it in your answer. If not, answer based on your knowledge."""),
        ] + list(messages)
        

        response = llm.invoke(messages_with_context)
    else:
        # No context, just use LLM
        response = llm.invoke(messages)
    
    return {"messages": [response]}

# Build the graph
graph = StateGraph(MessagesState)
graph.add_node("chatbot", chat_with_context)
graph.set_entry_point("chatbot")
graph.set_finish_point("chatbot")
bot = graph.compile(checkpointer=memory)  # Using memory here

def check_user_exists(user_id: str) -> bool:
    """Check if a user has any conversation history"""
    config = {"configurable": {"thread_id": user_id}}
    checkpoint = memory.get(config)  # Using memory here
    return checkpoint is not None

def scrape_and_create_vectorstore(tags: List[str]):
    """Scrape web data and create vector store"""
    text_data = []
    
    for tag in tags:
        url = f"https://asia.nikkei.com/business/{tag}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }
        
        try:
            response = requests.get(url=url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            cardHeadLine = soup.find_all('h4', class_='StreamArticleCard_streamArticleCardHeadline__ukq5Q')
            cardHeadLineText = [line.text.strip() for line in cardHeadLine]
            
            cardSubhead = soup.find_all('p', class_='StreamArticleCard_streamArticleCardSubhead__izQvq')
            cardSubheadText = [subhead.text.strip() for subhead in cardSubhead]
            
            combined_text = cardHeadLineText + cardSubheadText
            text_data.extend(combined_text)
        except Exception as e:
            print(f"Error scraping {url}: {e}")
    
    if not text_data:
        print("No data scraped, using default context")
        text_data = ["No recent automobile news available."]
    
    # Create embeddings and vector store
    embeddings = OllamaEmbeddings(model='nomic-embed-text')
    documents_to_add = [Document(page_content=text) for text in text_data]
    vector_store = FAISS.from_documents(documents_to_add, embeddings)
    
    return vector_store

def chatbot(user_id: str, question: str, tags: List[str] = None):
    """Main chatbot function"""
    config = {"configurable": {"thread_id": user_id}}
    
    # Check if user exists
    if check_user_exists(user_id):
        print(f"Returning user: {user_id}")
        # Existing user - just chat normally without context
        response = bot.invoke(
            {"messages": [("user", question)]},
            config=config
        )
    else:
        print(f"New user: {user_id} - Building context from web scraping")
        
        # New user - scrape web and create vector store
        if tags:
            vector_store = scrape_and_create_vectorstore(tags)
            retriever = vector_store.as_retriever(
                search_type='mmr',
                search_kwargs={'k': 10}
            )
            
            # Retrieve relevant documents
            docs = retriever.invoke(question)
            context = "\n\n".join([doc.page_content for doc in docs])
            
            # First interaction with context (pass context string, not retriever)
            response = bot.invoke(
                {
                    "messages": [("user", question)],
                    "context": context
                },
                config=config
            )
        else:
            # No tags provided, just chat normally
            response = bot.invoke(
                {"messages": [("user", question)]},
                config=config
            )
    
    return {
        "response": clean_response(response["messages"][-1].content),
        "full_history": [
            {"role": msg.type, "content": clean_response(msg.content)}
            for msg in response["messages"]
        ]
    }