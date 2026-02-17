# AI Data Visualizer

An intelligent, interactive dashboard generator that transforms your CSV data into insightful Streamlit dashboards using Google's Gemini AI.

## Features

- **Automated EDA**: Upload a CSV and get an instant Exploratory Data Analysis report.
- **AI-Powered Dashboard Design**: Uses Gemini AI to analyze data patterns and design a comprehensive dashboard layout.
- **Automatic Code Generation**: Generates full Python/Streamlit code for the designed dashboard.
- **Interactive Visualizations**: Creates interactive charts using Plotly Express.
- **Persistent Dashboard Library**: Access and view previously generated dashboards from the sidebar.

## Prerequisites

- Python 3.8+
- A Google Cloud Project with Gemini API access.

## Installation

1. **Clone the repository:**
   ```bash
   git clone <repository_url>
   cd "Ai Data Visulaizer"
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Environment Variables:**
   You need a Google API key for Gemini.
   - Create a `.env` file in the root directory (optional, or set it in your system environment).
   - Add your API key:
     ```
     GOOGLE_API_KEY=your_api_key_here
     ```
   *(Note: The application expects `GOOGLE_API_KEY` to be available in the environment).*

## Usage

1. **Run the Streamlit application:**
   ```bash
   streamlit run app.py
   ```

2. **Generate a Dashboard:**
   - Open the app in your browser (usually `http://localhost:8501`).
   - Use the file uploader to select a CSV file.
   - Click "🚀 Generate & View Dashboard".
   - Wait for the AI to analyze the data and generate the dashboard code.
   - The new dashboard will open in a new tab.

3. **View Past Dashboards:**
   - Previous dashboards are listed in the sidebar. Click any link to open it.

## Project Structure

- `app.py`: The main entry point for the application.
- `module/ai_utils.py`: Contains the AI logic for EDA and code generation.
- `generated_dashboards/`: Directory where generated dashboard scripts and data are stored. (Note: Data files are not tracked in git).
