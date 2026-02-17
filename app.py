import streamlit as st
import pandas as pd
import os
import time
import ast
from module.ai_utils import Programmer

# Set page configuration
st.set_page_config(
    page_title="AI Dashboard Generator",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        background-color: #4CAF50;
        color: white;
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: bold;
        border: none;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #45a049;
        transform: scale(1.02);
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .upload-box {
        border: 2px dashed #ccc;
        border-radius: 10px;
        padding: 2rem;
        text-align: center;
        background-color: white;
    }
</style>
""", unsafe_allow_html=True)

def run_generated_code(code_content):
    """Executes the generated code string within the current Streamlit app context."""
    try:
        # Robustly remove st.set_page_config using AST
        tree = ast.parse(code_content)
        lines = code_content.splitlines()
        
        # Identify lines to comment out
        lines_to_exclude = set()
        for node in tree.body:
             if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call) and \
                isinstance(node.value.func, ast.Attribute) and \
                getattr(node.value.func, 'attr', '') == 'set_page_config':
                    
                    # Supports Python 3.8+ for lineno/end_lineno
                    start = getattr(node, 'lineno', 0)
                    end = getattr(node, 'end_lineno', start)
                    
                    if start > 0:
                        for i in range(start - 1, end):
                            lines_to_exclude.add(i)

        # Reconstruct code with commented out config lines
        safe_lines = []
        for i, line in enumerate(lines):
            if i in lines_to_exclude:
                safe_lines.append(f"# {line}")
            else:
                safe_lines.append(line)
                
        safe_code = '\n'.join(safe_lines)
        
        # Execute the code
        exec(safe_code, globals())
    except Exception as e:
        st.error(f"❌ Error running dashboard code: {e}")
        st.error("Traceback details might be in the terminal.")

def main():
    # Helper to get query params safely across versions
    query_params = st.query_params if hasattr(st, "query_params") else st.experimental_get_query_params()
    
    # Check if a specific dashboard is requested via query param
    # st.query_params behaves like a dict in newer versions, but experimental returns a list
    dashboard_param = query_params.get("dashboard", None)
    if isinstance(dashboard_param, list):
         dashboard_param = dashboard_param[0] if dashboard_param else None

    # Directories
    output_dir = "generated_dashboards"
    data_dir = os.path.join(output_dir, "data")
    
    for d in [output_dir, data_dir]:
        if not os.path.exists(d):
            os.makedirs(d)

    # --- MODE: VIEW DASHBOARD ---
    if dashboard_param:
        try:
            dashboard_path = os.path.join(output_dir, dashboard_param)
            
            # Navigation removed as per user request
            pass

            if os.path.exists(dashboard_path):
                with open(dashboard_path, 'r') as f:
                    code_content = f.read()
                
                # Execute the dashboard code
                run_generated_code(code_content)
            else:
                st.error(f"Dashboard file '{dashboard_param}' not found.")
                st.markdown(f"[Back to Home](/)")
        except Exception as e:
            st.error(f"Error loading dashboard: {e}")

    # --- MODE: GENERATOR (Default) ---
    else:
        st.title("✨ AI Dashboard Generator")

        # Sidebar with Custom HTML Links
        with st.sidebar:
            st.header("Dashboards")
            
            # Refresh file list
            files = [f for f in os.listdir(output_dir) if f.endswith('.py')]
            files.sort(reverse=True) # Show newest first
            
            if files:
                # Custom CSS for sidebar links - Clean & Modern
                st.markdown("""
                <style>
                    a.dashboard-link {
                        display: block;
                        padding: 8px 12px;
                        margin: 4px 0;
                        text-decoration: none;
                        color: inherit;
                        border-radius: 4px;
                        border-left: 3px solid transparent;
                        transition: all 0.2s ease;
                    }
                    a.dashboard-link:hover {
                        background-color: rgba(128, 128, 128, 0.1);
                        border-left: 3px solid #4CAF50;
                        padding-left: 15px;
                    }
                    .dashboard-link-title {
                        font-size: 0.9rem;
                        font-weight: 500;
                        display: block;
                        white-space: nowrap;
                        overflow: hidden;
                        text-overflow: ellipsis;
                    }
                    .dashboard-link-meta {
                        font-size: 0.75rem;
                        opacity: 0.6;
                        display: block;
                        margin-top: 2px;
                    }
                </style>
                """, unsafe_allow_html=True)

                # Generate regular HTML links
                links_html = ""
                for filename in files:
                    clean_name = filename.replace(".py", "")
                    title = clean_name
                    timestamp_str = ""
                    
                    if "_" in clean_name:
                         parts = clean_name.rsplit("_", 1)
                         if len(parts) == 2 and any(c.isdigit() for c in parts[1]):
                             title = parts[0].replace("_", " ")
                             timestamp_str = parts[1]
                    
                    # Target="_blank" forces new tab
                    links_html += f"""
                    <a href="?dashboard={filename}" target="_blank" class="dashboard-link">
                        <span class="dashboard-link-title">{title}</span>
                        {f'<span class="dashboard-link-meta">{timestamp_str}</span>' if timestamp_str else ''}
                    </a>
                    """
                
                st.markdown(links_html, unsafe_allow_html=True)
                
            else:
                st.caption("No dashboards yet.")
            
            st.divider()
            

        # Generator UI (Main Area)
        st.markdown("### Turn your CSV into a fully functional dashboard in seconds")
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.markdown("#### 1. Upload Data")
            uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
            
        if uploaded_file is not None:
            save_name = f"{int(time.time())}_{uploaded_file.name}"
            file_path = os.path.join(data_dir, save_name)

            if not os.path.exists(file_path):
                 with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
            with col2:
                st.markdown("#### 2. Data Preview")
                try:
                    df = pd.read_csv(file_path)
                    st.dataframe(df.head(), use_container_width=True)
                except Exception as e:
                    st.error(f"Error reading CSV: {e}")
                    st.stop()
                
            st.divider()
            
            if st.button("🚀 Generate & View Dashboard", type="primary"):
                with st.status("Building your Dashboard...", expanded=True) as status:
                    st.write("🧠 Analyzing data patterns...")
                    time.sleep(1)
                    st.write("🎨 Designing visualizations...")
                    
                    try:
                        abs_file_path = os.path.abspath(file_path)
                        dashboard_code, dashboard_title = Programmer(abs_file_path)
                        
                        timestamp = time.strftime("%Y%m%d-%H%M%S")
                        new_filename = f"{dashboard_title}_{timestamp}.py"
                        save_path = os.path.join(output_dir, new_filename)
                        
                        with open(save_path, "w") as f:
                            f.write(dashboard_code)
                            
                        status.update(label="Done!", state="complete", expanded=False)
                        
                        st.success(f"Dashboard '{dashboard_title}' generated!")
                        st.markdown(f"""
                            <a href="?dashboard={new_filename}" target="_blank" style="
                                display: inline-block;
                                padding: 12px 24px;
                                background-color: #2e7d32;
                                color: white;
                                text-decoration: none;
                                border-radius: 8px;
                                font-weight: bold;
                                margin-top: 10px;
                                box-shadow: 0 2px 5px rgba(0,0,0,0.2);
                            ">
                                Open Dashboard in New Tab ↗️
                            </a>
                        """, unsafe_allow_html=True)
                            
                    except Exception as e:
                        status.update(label="Generation Failed", state="error")
                        st.error(f"An error occurred: {str(e)}")

        else:
            st.info("👈 Upload a CSV file to get started, or select a saved dashboard from the sidebar.")

if __name__ == "__main__":
    main()
