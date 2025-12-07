"""
Chain Builder - creates LangChain chains with prompts and memory
"""

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables.history import RunnableWithMessageHistory


def create_chain(llm, system_prompt="You are a helpful assistant."):
    """
    Create a basic chain with system prompt
    
    Args:
        llm: language model instance
        system_prompt: the personality/instructions
    
    Returns:
        runnable chain
    """
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{input}")
    ])
    
    chain = prompt | llm | StrOutputParser()
    return chain


def create_chain_with_memory(llm, system_prompt, memory_manager, session_id):
    """
    Create chain that automatically uses conversation history
    
    Args:
        llm: language model
        system_prompt: system message
        memory_manager: MemoryManager instance
        session_id: current session
    
    Returns:
        chain with memory attached
    """
    # Base chain
    chain = create_chain(llm, system_prompt)
    
    # Wrap with memory
    chain_with_memory = RunnableWithMessageHistory(
        chain,
        lambda sid: memory_manager.get_session_history(sid),
        input_messages_key="input",
        history_messages_key="history"
    )
    
    return chain_with_memory


def invoke_chain(chain, user_input, session_id):
    """
    Invoke chain with proper config
    
    Args:
        chain: the runnable chain
        user_input: user's message
        session_id: session identifier
    
    Returns:
        AI response string
    """
    response = chain.invoke(
        {"input": user_input},
        config={"configurable": {"session_id": session_id}}
    )
    return response
