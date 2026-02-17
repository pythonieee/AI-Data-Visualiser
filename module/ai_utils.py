from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from typing import List, Dict
from typing import List, Dict
import pandas as pd 
import warnings
import json
import re
import os

warnings.filterwarnings("ignore")


model = "gemini-3-flash-preview"


def EDA_agent(data_path) :

    df = pd.read_csv(data_path)

    prefix_prompt = (
        "Role: Expert Data Scientist. Goal: Accessible data narrative for all. "
        "1. Integrity: Check missing, duplicates, types. "
        "2. Insights: Find hidden patterns. "
        "3. Relationships: Correlate with target. "
        "4. Anomalies: IQR detection. "
        "5. Output: JSON ONLY schema: {{'summary': 'str', 'key_insights': ['str'], 'correlations': {{'feat': 0.0}}, 'anomalies': 'str'}}. "
        "MUST start with 'Final Answer: ' followed by raw JSON. No markdown."
    )

    agent = create_pandas_dataframe_agent(
        ChatGoogleGenerativeAI(model=model), # Note: ensure model name is correct
        df, 
        verbose=True,
        allow_dangerous_code=True,
        prefix=prefix_prompt , 
        
    )

    human_message = "Analyze the given  dataset. Generate the EDA report."
    response = agent.invoke({"input": human_message})

    return response["output"]

def dashboard_designer(data_path, EDA_analysis=None):
    if EDA_analysis is None:
        EDA_analysis = EDA_agent(data_path)
    
    df = pd.read_csv(data_path)
    # Take a small sample to help the LLM visualize the data content
    sample_head = df.head(3).to_markdown(index=False)
    
    messages = [
        (
            "system",
            (
                "Role: Lead Data Visualization Architect & Critic.\n"
                "Objective: Design the perfect dashboard by running a virtual tournament of visualization ideas.\n\n"
                "Process (Internal Monologue - strictly follow this logic):\n"
                "1. **Brainstorming (Generation Phase)**: \n"
                "   - Conceive 15 distinct, specific matplotlib/seaborn graph ideas based on the findings.\n"
                "   - Mix of Distributions (Hist/Box), Relations (Scatter/Heatmap), Compositions (Pie/Stack), and Trends (Line).\n"
                "2. **Strict Analysis (Testing Phase)**:\n"
                "   - For EACH of the 15 ideas, perform a 'virtual test':\n"
                "     - *Cardinality Check*: Does the categorical column have >15 unique values? If yes, reject Pie/Bar (or suggest Top N).\n"
                "     - *Null Check*: key columns have >50% nulls? Reject.\n"
                "     - *Variance Check*: Is the column constant? Reject.\n"
                "     - *Readability Check*: Will there be overplotting?\n"
                "3. **Ranking**:\n"
                "   - Score remaining charts 1-10 on 'Insightfulness'.\n"
                "   - Rank them to find the absolute best options.\n"
                "4. **Final Selection**:\n"
                "   - Select the Top 6 Winners.\n\n"
                "Final Output Format:\n"
                "Return valid JSON ONLY. No markdown, no mental scratchpad in output.\n"
                "JSON Schema: \n"
                "{{'dashboard_title': 'Descriptive_Title_Analysis', 'charts': [{{'chart_id': 'c1', 'chart_type': 'str (Bar/Line/Scatter/Pie/Histogram/Box)', 'title': 'str', 'x_column': 'str', 'y_column': 'str', 'color_dimension': 'str (optional)', 'processing_note': 'str (e.g. Group by X and sum Y)', 'rank_score': 'int', 'description': 'Why this won the ranking'}}]}}"
            )
        ),
        (
            "human",
            f"""
            Here is the Dataset Data:
            - Columns: {df.columns.tolist()}
            - Sample Rows:
            {sample_head}
            
            - EDA Report: {EDA_analysis}
            
            GOAL: Run the 15-Graph Simulation, Analyze, Rank, and returning the JSON for the Top 6 Best Suitied Charts.
            """
        )
    ]
    
    agent = ChatGoogleGenerativeAI(model=model, temperature=0.2) 
    agent = agent.bind_tools([{"code_execution": {}}])# Lower temp for more rigorous logical adherence
    output = agent.invoke(messages)
    
    return [output.content, EDA_analysis]


def Programmer(data_path) :
    dashboard_plan_json , eda_response_json = dashboard_designer(data_path)
    agent = ChatGoogleGenerativeAI(model = model)
    # The Data Path, Schema, EDA results, and Plan should be passed as variables
    df = pd.read_csv(data_path)
    messages = [
    (
        "system",
        (
            "Role: Sr. Python/Streamlit Dev. Task: Create 'app.py'. "
            "1. Data: Load data_path. Handle non-numeric/nulls (e.g., pd.to_numeric). "
            "2. Visuals: Plotly Express charts from Plan. "
            "3. UI: st.set_page_config, st.sidebar (insights), st.columns (grid). "
            "4. Output: ASCII-only Python code. No text/preamble."
        )
    ),
    (
        "human",
        f"""Build a Streamlit dashboard using these technical specs:
        - CSV Path: r"{data_path}" (IMPORTANT: Use this EXACT absolute path. Do not use a relative path like 'temp_data'.)
        - Schema: {df.columns.tolist()}
        - EDA Insights: {eda_response_json}
        - Dashboard Structure: {dashboard_plan_json}
        
        Ensure the dashboard is interactive and displays the 'Key Insights' section prominently."""
    ),
    ]
    mesasge = agent.invoke(messages)
    
    dashboard_title = "dashboard"
    try:
        # Attempt to clean potential markdown wrappers
        clean_plan = dashboard_plan_json.replace("```json", "").replace("```", "").strip()
        if "{" in clean_plan:
             # Find start/end of json object in case of preamble
             start = clean_plan.find("{")
             end = clean_plan.rfind("}") + 1
             clean_plan = clean_plan[start:end]
             
        plan_data = json.loads(clean_plan)
        dashboard_title = plan_data.get("dashboard_title", "dashboard")
    except Exception as e:
        pass

    # Fallback: If title is generic or empty, use the CSV filename
    filename_base = os.path.basename(data_path).split('.')[0]
    if not dashboard_title or dashboard_title.strip().lower() in ["dashboard", "streamlit_dashboard", "my_dashboard", "title", "executive_dashboard"]:
        dashboard_title = f"{filename_base}_Dashboard"

    # Sanitize title for filename
    safe_title = re.sub(r'[^\w\s-]', '', str(dashboard_title)).strip().lower()
    safe_title = re.sub(r'[-\s]+', '_', safe_title)
    
    return mesasge.text, safe_title

if __name__ == "__main__":
    # Define your data_path here, e.g., data_path = "your_data.csv"
    data_path = "your_data.csv" # Placeholder, replace with actual path
    Programmer(data_path)
