# pip install langchain langchain-openai
'''
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate

# 1. Define Tools
@tool
def calculator(expression: str) -> str:
    """Evaluates a mathematical expression using Python syntax (e.g., '45 * 19')."""
    try:
        allowed_chars = set("0123456789+-*/(). ")
        if not set(expression).issubset(allowed_chars):
            return "Error: Invalid characters in expression."
        return str(eval(expression))
    except Exception as e:
        return f"Calculation error: {e}"

@tool
def text_search(query: str) -> str:
    """Searches internal company documents for policies, facts, and project details."""
    knowledge_base = {
        "refund policy": "Customers can request a full refund within 30 days of purchase.",
        "server uptime": "Our guaranteed SLA server uptime for enterprise tiers is 99.95%.",
        "office hours": "Support operates Monday through Friday, 9:00 AM to 6:00 PM IST.",
        "project apollo": "Project Apollo budget is $150,000 with a Q4 launch deadline.",
    }
    query_lower = query.lower()
    results = [val for key, val in knowledge_base.items() if key in query_lower or any(w in key for w in query_lower.split())]
    return " | ".join(results) if results else "No matching documents found."

# 2. Initialize Model & Tools
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
tools = [calculator, text_search]

# 3. Create Prompt & Agent
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an assistant with access to a calculator and internal text search. Use tools whenever needed."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# 4. Execute Multi-Tool Query
if __name__ == "__main__":
    query = (
        "Check our internal docs for Project Apollo's budget, "
        "then calculate what 18% of that budget would be for marketing."
    )
    print(f"Query: {query}\n")
    response = agent_executor.invoke({"input": query})
    print(f"\nFinal Answer:\n{response['output']}")
    '''