#
# app.py - The user-facing Streamlit web application for FloatChat
#
import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# --- CONFIGURATION ---
# This is the address of your running FastAPI backend. It's crucial that this is correct.
BACKEND_URL = "http://127.0.0.1:8000/api/v1/chat"
ANALYSIS_URL = "http://127.0.0.1:8000/api/v1/analyze"

# --- PAGE SETUP ---
# Configure the browser tab's title, icon, and the layout of the page.
st.set_page_config(
    page_title="FloatChat 🌊",
    page_icon="🤖",
    layout="wide"  # Use the full width of the screen for more space
)

# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.header("🎛️ Visualization Controls")
    
    # Interactive Plot Variable Selection
    plot_variable = st.selectbox(
        "Select variable to plot:",
        ("Temperature (°C)", "Salinity (PSU)", "Both"),
        help="Choose which oceanographic variable to visualize in profile plots"
    )
    
    # Depth/Pressure Range Control
    depth_range = st.slider(
        "Select pressure range (dbar):",
        min_value=0, max_value=2000, value=(0, 1000),
        help="Focus on specific depths in the water column"
    )
    
    # Performance Display
    if "last_query_time" in st.session_state:
        st.metric(
            "⚡ Last Query Time", 
            f"{st.session_state.last_query_time:.2f}s"
        )
    
    st.divider()
    
    # Quick Actions
    st.subheader("🚀 Quick Actions")
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🗺️ Show All Floats", use_container_width=True):
            st.session_state.quick_query = "Show me all floats with their locations"
    with col2:
        if st.button("📊 Latest Data", use_container_width=True):
            st.session_state.quick_query = "Show me the most recent measurements"
    
    if st.button("🌡️ Temperature Profiles", use_container_width=True):
        st.session_state.quick_query = "Show me temperature profiles for float 1902673"
    
    if st.button("🧂 Salinity Analysis", use_container_width=True):
        st.session_state.quick_query = "Show me salinity data for the latest cycle"

# --- HEADER ---
st.title("FloatChat 🌊🤖")
st.caption("Your AI-powered conversational interface for ARGO ocean data. Ask me anything!")

# --- SESSION STATE INITIALIZATION ---
# 'st.session_state' is a special Streamlit feature that acts like a memory.
# It remembers the values of variables as a user interacts with the app.
# We use it here to store the chat history so it doesn't get erased on every interaction.
if "messages" not in st.session_state:
    st.session_state.messages = []
if "last_query_time" not in st.session_state:
    st.session_state.last_query_time = 0
if "last_df" not in st.session_state:
    st.session_state.last_df = None

# --- HELPER FUNCTION TO CALL THE BACKEND ---
# This function is the bridge between your frontend and your backend.
@st.cache_data(show_spinner=False) # Caches responses to avoid re-querying for the same question
def get_ai_response(question: str):
    """
    Sends the user's question to the FastAPI backend and returns the JSON response.
    """
    try:
        # Makes a POST request to your backend's /chat endpoint
        response = requests.post(BACKEND_URL, json={"question": question})
        response.raise_for_status()  # This will raise an exception for HTTP errors (like 404 or 500)
        return response.json()
    except requests.exceptions.RequestException as e:
        # Handle connection errors if the backend is not running or unreachable
        return {"error": f"Could not connect to the AI backend. Is it running? Details: {e}"}

# --- AI ANALYSIS HELPER FUNCTION ---
@st.cache_data(show_spinner=False)
def get_ai_analysis(data_type: str, platform_number: str, cycle_number: int, data_csv: str):
    """
    Sends oceanographic data to the AI analysis endpoint for expert interpretation.
    """
    try:
        response = requests.post(ANALYSIS_URL, json={
            "data_type": data_type,
            "platform_number": platform_number,
            "cycle_number": cycle_number,
            "data_csv": data_csv
        })
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": f"Analysis service unavailable: {e}"}

def format_profile_data_for_analysis(pres_data, temp_data=None, sal_data=None):
    """
    Convert profile arrays into CSV format for AI analysis.
    """
    headers = ["depth_dbar"]
    data_columns = [pres_data]
    formats = ["{:.1f}"]

    if temp_data is not None:
        headers.append("temperature_celsius")
        data_columns.append(temp_data)
        formats.append("{:.2f}")
    if sal_data is not None:
        headers.append("salinity_psu")
        data_columns.append(sal_data)
        formats.append("{:.2f}")

    header_str = ",".join(headers)
    rows = []
    # Use zip to iterate through all data columns simultaneously
    for values in zip(*data_columns):
        if any(v is None for v in values):  # Skip rows with any missing data
            continue
        formatted_values = [fmt.format(val) for fmt, val in zip(formats, values)]
        rows.append(",".join(formatted_values))

    return header_str + "\n" + "\n".join(rows)

# --- MAIN CHAT INTERFACE ---

# 1. Display the existing chat history from session state on every rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        # This logic handles rendering different types of content (text, tables, maps, plots)
        content = message["content"]
        if isinstance(content, pd.DataFrame):
            st.dataframe(content)
        elif isinstance(content, dict) and content.get("type") == "map":
            st.map(content["data"])
        elif isinstance(content, dict) and content.get("type") == "plot":
            st.plotly_chart(content["data"], use_container_width=True)
        else:
            st.markdown(content)

# 2. Get new user input using the chat_input box at the bottom of the page
# Handle quick actions from sidebar
if "quick_query" in st.session_state:
    prompt = st.session_state.quick_query
    del st.session_state.quick_query
elif "follow_up_query" in st.session_state:
    prompt = st.session_state.follow_up_query
    del st.session_state.follow_up_query
else:
    prompt = st.chat_input("e.g., Show me all floats and their launch dates")

if prompt:
    # Add the user's new message to the history and display it on the screen
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Now, get the AI's response and display it
    with st.chat_message("assistant"):
        # Show a "Thinking..." spinner while waiting for the backend to respond
        with st.spinner("Thinking..."):
            ai_response = get_ai_response(prompt)

        # This is the core logic for deciding HOW to display the AI's answer
        if "error" in ai_response:
            error_message = f"An error occurred: {ai_response['error']}"
            st.error(error_message)
            st.session_state.messages.append({"role": "assistant", "content": error_message})

        elif "data" in ai_response and ai_response["data"]:
            # Convert the successful data response into a Pandas DataFrame for easier handling
            df = pd.DataFrame(ai_response["data"], columns=ai_response["columns"])

            # --- DYNAMIC VISUALIZATION LOGIC ---

            # Priority 1: If the data has coordinates, show a map.
            if 'latitude' in df.columns and 'longitude' in df.columns:
                st.success("Data with geographic coordinates found! Displaying map.")
                map_data = df[['latitude', 'longitude']].copy().dropna()
                st.map(map_data)
                # Save the map data to history for re-rendering
                st.session_state.messages.append({"role": "assistant", "content": {"type": "map", "data": map_data}})

            # Priority 2: If the data contains profile arrays, create a vertical plot.
            elif ('temp' in df.columns or 'psal' in df.columns) and 'pres' in df.columns:
                st.success("Profile data found! Generating interactive plot...")
                
                # We'll plot the data from the first row returned
                first_profile = df.iloc[0]
                pres_data = [p for p in first_profile.get('pres', []) if p is not None]
                
                # Extract data arrays for analysis
                temp_data = [t for t in first_profile.get('temp', [])] if 'temp' in df.columns else None
                sal_data = [s for s in first_profile.get('psal', [])] if 'psal' in df.columns else None
                
                # Filter pressure data based on sidebar controls
                filtered_indices = [i for i, p in enumerate(pres_data) 
                                  if depth_range[0] <= p <= depth_range[1]]
                
                fig = go.Figure()
                
                # Plot based on sidebar selection
                if plot_variable == "Temperature (°C)" and 'temp' in df.columns:
                    filtered_temp = [temp_data[i] for i in filtered_indices if i < len(temp_data)]
                    filtered_pres = [pres_data[i] for i in filtered_indices]
                    
                    fig.add_trace(go.Scatter(
                        x=filtered_temp, y=filtered_pres,
                        mode='lines+markers',
                        name='Temperature',
                        line=dict(color='red', width=2),
                        marker=dict(size=4)
                    ))
                    fig.update_xaxes(title="Temperature (°C)")
                    
                elif plot_variable == "Salinity (PSU)" and 'psal' in df.columns:
                    filtered_sal = [sal_data[i] for i in filtered_indices if i < len(sal_data)]
                    filtered_pres = [pres_data[i] for i in filtered_indices]
                    
                    fig.add_trace(go.Scatter(
                        x=filtered_sal, y=filtered_pres,
                        mode='lines+markers',
                        name='Salinity',
                        line=dict(color='blue', width=2),
                        marker=dict(size=4)
                    ))
                    fig.update_xaxes(title="Salinity (PSU)")
                    
                elif plot_variable == "Both" and 'temp' in df.columns and 'psal' in df.columns:
                    # Create subplot with dual y-axis
                    filtered_temp = [temp_data[i] for i in filtered_indices if i < len(temp_data)]
                    filtered_sal = [sal_data[i] for i in filtered_indices if i < len(sal_data)]
                    filtered_pres = [pres_data[i] for i in filtered_indices]
                    
                    fig.add_trace(go.Scatter(
                        x=filtered_temp, y=filtered_pres,
                        mode='lines+markers',
                        name='Temperature',
                        line=dict(color='red', width=2),
                        marker=dict(size=4),
                        xaxis='x'
                    ))
                    
                    fig.add_trace(go.Scatter(
                        x=filtered_sal, y=filtered_pres,
                        mode='lines+markers',
                        name='Salinity',
                        line=dict(color='blue', width=2),
                        marker=dict(size=4),
                        xaxis='x2'
                    ))
                    
                    fig.update_layout(
                        xaxis=dict(title="Temperature (°C)", side="bottom"),
                        xaxis2=dict(title="Salinity (PSU)", side="top", overlaying="x")
                    )
                
                # Common plot formatting
                fig.update_layout(
                    title=f"Profile for Float {first_profile.get('platform_number', 'N/A')}, Cycle {first_profile.get('cycle_number', 'N/A')}",
                    yaxis_title="Pressure (dbar) ~ Depth",
                    yaxis=dict(autorange="reversed"),
                    height=600,
                    hovermode='x unified'
                )
                
                # Display the chart immediately (Step 1)
                st.plotly_chart(fig, use_container_width=True)
                
                # AI ANALYSIS SECTION (Step 2 - Parallel AI Analysis)
                st.markdown("---")
                st.subheader("🧠 AI Oceanographer Analysis")
                
                # Create placeholder for analysis
                analysis_placeholder = st.empty()
                
                # Show loading state while analysis is being generated
                with analysis_placeholder.container():
                    with st.spinner("🔍 Generating expert oceanographic analysis..."):
                        
                        # Prepare data for analysis
                        if plot_variable == "Both" and temp_data and sal_data:
                            data_csv = format_profile_data_for_analysis(pres_data, temp_data, sal_data)
                            data_type = "temperature_and_salinity_profile"
                        elif plot_variable == "Temperature (°C)" and temp_data:
                            data_csv = format_profile_data_for_analysis(pres_data, temp_data=temp_data)
                            data_type = "temperature_profile"
                        elif plot_variable == "Salinity (PSU)" and sal_data:
                            data_csv = format_profile_data_for_analysis(pres_data, sal_data=sal_data)
                            data_type = "salinity_profile"
                        else:
                            # Default to temperature if available
                            if temp_data:
                                data_csv = format_profile_data_for_analysis(pres_data, temp_data=temp_data)
                                data_type = "temperature_profile"
                            else:
                                data_csv = format_profile_data_for_analysis(pres_data, sal_data=sal_data)
                                data_type = "salinity_profile"
                        
                        # Call AI analysis endpoint
                        analysis_result = get_ai_analysis(
                            data_type=data_type,
                            platform_number=str(first_profile.get('platform_number', 'N/A')),
                            cycle_number=int(first_profile.get('cycle_number', 0)),
                            data_csv=data_csv
                        )
                
                # Replace loading state with analysis result
                analysis_placeholder.empty()
                
                if "error" in analysis_result:
                    st.warning("🤖 AI analysis is currently unavailable. Please try again later.")
                    st.caption(f"Error: {analysis_result['error']}")
                else:
                    # Display the AI analysis in an attractive format
                    st.info(f"🌊 **Expert Analysis**: {analysis_result['analysis']}")
                    
                    # Show analysis performance
                    if "performance" in analysis_result:
                        analysis_time = analysis_result["performance"].get("ai_analysis_seconds", 0)
                        st.caption(f"⚡ Analysis generated in {analysis_time:.2f} seconds")
                
                # Interactive follow-up buttons
                st.markdown("---")
                col1, col2, col3 = st.columns(3)
                with col1:
                    if st.button("🔄 Compare with another float"):
                        st.session_state.follow_up_query = f"Compare this with another float's profile data"
                with col2:
                    if st.button("📊 Explain this chart"):
                        st.session_state.follow_up_query = f"Explain what this oceanographic profile tells us about the water column"
                with col3:
                    if st.button("📈 Show trend analysis"):
                        st.session_state.follow_up_query = f"Show me the trend analysis for float {first_profile.get('platform_number', 'N/A')}"
                
                # Save the plot figure to history
                st.session_state.messages.append({"role": "assistant", "content": {"type": "plot", "data": fig}})

            # Priority 3 (Default): If no special data is found, show a standard table.
            else:
                # Create tabs for better organization
                tab1, tab2, tab3 = st.tabs(["📊 Data Table", "📥 Export Options", "🔍 SQL Query"])
                
                with tab1:
                    st.dataframe(df, use_container_width=True)
                    
                    # Show summary statistics if numeric data is present
                    numeric_cols = df.select_dtypes(include=['number']).columns
                    if len(numeric_cols) > 0:
                        st.subheader("📈 Summary Statistics")
                        st.dataframe(df[numeric_cols].describe())
                
                with tab2:
                    st.subheader("📥 Download Options")
                    
                    # CSV Export
                    df_csv = df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Download data as CSV",
                        data=df_csv,
                        file_name=f"floatchat_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        help="Download the current data as a CSV file for use in Excel or other tools"
                    )
                    
                    # JSON Export
                    df_json = df.to_json(orient='records', indent=2).encode('utf-8')
                    st.download_button(
                        label="📥 Download data as JSON", 
                        data=df_json,
                        file_name=f"floatchat_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json",
                        help="Download the current data as JSON for programming applications"
                    )
                    
                    # Show data info
                    st.info(f"📊 Dataset contains {len(df)} rows and {len(df.columns)} columns")
                
                with tab3:
                    st.code(ai_response["query"], language="sql")
                    
                    # Performance metrics if available
                    if "performance" in ai_response:
                        perf = ai_response["performance"]
                        st.metric("⚡ Database Query Time", f"{perf.get('db_query_seconds', 0):.2f}s")
                        st.session_state.last_query_time = perf.get('db_query_seconds', 0)
                
                st.session_state.messages.append({"role": "assistant", "content": df})
                st.session_state.last_df = df  # Store for potential follow-up actions
            
            # Store performance data if available
            if "performance" in ai_response:
                st.session_state.last_query_time = ai_response["performance"].get('db_query_seconds', 0)

            # Show the generated SQL in an expander for transparency and debugging (legacy support)
            if not ('temp' in df.columns or 'psal' in df.columns) and not ('latitude' in df.columns and 'longitude' in df.columns):
                pass  # Already handled in tabs above
            else:
                with st.expander("🔍 Show Generated SQL Query"):
                    st.code(ai_response["query"], language="sql")
                    if "performance" in ai_response:
                        st.metric("⚡ Query Performance", f"{ai_response['performance'].get('db_query_seconds', 0):.2f}s")
        else:
            # Handle cases where the query runs but returns no data
            no_data_message = "I found no data for that question. Please try rephrasing it."
            st.markdown(no_data_message)
            st.session_state.messages.append({"role": "assistant", "content": no_data_message})
