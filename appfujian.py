# app.py - Fujian Snacks Dubai Compliance Dashboard
import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime, date, timedelta
import os
import config
import database
from PIL import Image
import io

# ============================================================================
# PAGE CONFIGURATION (Mobile Optimized)
# ============================================================================
st.set_page_config(
    page_title=f"{config.RESTAURANT_INFO['name']} - Compliance Dashboard",
    page_icon="🍜",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================================================
# CUSTOM CSS FOR DUBAI COMPLIANCE STYLING
# ============================================================================
st.markdown(f"""
<style>
    /* Main container */
    .main .block-container {{
        padding-top: 1rem;
        padding-bottom: 1rem;
        max-width: 100%;
    }}
    
    /* Critical items (RED for Dubai violations) */
    .critical-item {{
        background-color: #ffe6e6;
        padding: 12px;
        border-radius: 8px;
        border-left: 5px solid #dc3545;
        margin-bottom: 10px;
        font-weight: bold;
    }}
    
    /* Passed items (GREEN for compliance) */
    .passed-item {{
        background-color: #e6ffe6;
        padding: 10px;
        border-radius: 6px;
        border-left: 5px solid #28a745;
        margin-bottom: 8px;
    }}
    
    /* Warning items (YELLOW for attention needed) */
    .warning-item {{
        background-color: #fff3cd;
        padding: 10px;
        border-radius: 6px;
        border-left: 5px solid #ffc107;
        margin-bottom: 8px;
    }}
    
    /* Dubai Municipality header */
    .dubai-header {{
        background: linear-gradient(90deg, #ce1126 0%, #ffffff 50%, #009739 100%);
        color: black;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 20px;
        font-weight: bold;
        font-size: 1.2em;
    }}
    
    /* Mobile-friendly buttons */
    .stButton > button {{
        width: 100%;
        margin-top: 5px;
        margin-bottom: 5px;
        height: 50px;
        font-size: 16px;
    }}
    
    /* Larger text for mobile */
    .stTextInput > div > div > input {{
        font-size: 18px !important;
        height: 50px;
    }}
    
    /* Temperature display */
    .temperature-good {{
        color: #28a745;
        font-weight: bold;
        font-size: 1.2em;
    }}
    
    .temperature-bad {{
        color: #dc3545;
        font-weight: bold;
        font-size: 1.2em;
    }}
</style>
""", unsafe_allow_html=True)

# ============================================================================
# DATABASE FUNCTIONS
# ============================================================================
def get_db_connection():
    """Get database connection"""
    return sqlite3.connect('fujian_compliance.db')

def get_checklists():
    """Get all checklists from database"""
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM checklists WHERE is_active = 1", conn)
    conn.close()
    return df

def get_checklist_items(checklist_id):
    """Get items for a specific checklist"""
    conn = get_db_connection()
    df = pd.read_sql_query(
        "SELECT * FROM checklist_items WHERE checklist_id = ? ORDER BY id",
        conn, params=(checklist_id,)
    )
    conn.close()
    return df

def save_daily_log(log_data, items_data):
    """Save daily log and all items"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Insert daily log
    c.execute('''
        INSERT INTO daily_logs 
        (log_date, shift, supervisor_name, checklist_id, start_time, 
         end_time, total_items, completed_items, failed_critical_items, inspection_ready)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        log_data['log_date'],
        log_data['shift'],
        log_data['supervisor_name'],
        log_data['checklist_id'],
        log_data['start_time'],
        datetime.now(),
        log_data['total_items'],
        log_data['completed_items'],
        log_data['failed_critical_items'],
        log_data['inspection_ready']
    ))
    
    daily_log_id = c.lastrowid
    
    # Insert all items
    for item in items_data:
        c.execute('''
            INSERT INTO item_logs 
            (daily_log_id, checklist_item_id, status, notes, temperature_value, photo_path, corrective_action)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            daily_log_id,
            item['item_id'],
            item['status'],
            item.get('notes', ''),
            item.get('temperature_value'),
            item.get('photo_path', ''),
            item.get('corrective_action', '')
        ))
    
    conn.commit()
    conn.close()
    return daily_log_id

def save_temperature_log(equipment_name, actual_temp, checked_by, notes=""):
    """Save temperature reading with Dubai standards validation"""
    conn = get_db_connection()
    c = conn.cursor()
    
    # Find equipment in config
    equipment = next((e for e in config.TEMPERATURE_MONITORING_POINTS 
                     if e['id'] == equipment_name or e['name'] == equipment_name), None)
    
    if equipment:
        required_min = equipment['min']
        required_max = equipment['max']
        
        # Determine status based on Dubai standards
        if equipment['type'] == 'CHILLER':
            status = 'WITHIN_RANGE' if required_min <= actual_temp <= required_max else 'OUT_OF_RANGE'
        elif equipment['type'] == 'FREEZER':
            status = 'WITHIN_RANGE' if actual_temp <= required_max else 'OUT_OF_RANGE'
        elif equipment['type'] == 'HOT_HOLDING':
            status = 'WITHIN_RANGE' if actual_temp >= required_min else 'OUT_OF_RANGE'
        else:
            status = 'RECORDED'
    else:
        required_min = None
        required_max = None
        status = 'RECORDED'
    
    c.execute('''
        INSERT INTO temperature_logs 
        (equipment_name, temperature_type, actual_temperature, required_min, required_max, 
         status, checked_by, check_time, corrective_action)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        equipment_name,
        equipment['type'] if equipment else 'UNKNOWN',
        actual_temp,
        required_min,
        required_max,
        status,
        checked_by,
        datetime.now(),
        notes
    ))
    
    conn.commit()
    conn.close()
    return status

# ============================================================================
# CHECKLIST RENDERING FUNCTIONS
# ============================================================================
def render_checklist_item(item, index):
    """Render a single checklist item based on its type"""
    st.write(f"**{index + 1}. {item['item_text']}**")
    
    if item['is_critical']:
        st.markdown('<div class="critical-item">⚠️ CRITICAL FOR DUBAI INSPECTION</div>', 
                   unsafe_allow_html=True)
    
    # Display legal reference if exists
    if item['legal_reference']:
        st.caption(f"📜 Dubai Reference: {item['legal_reference']}")
    
    response = {}
    
    # Different input types
    if item['item_type'] == 'yes_no':
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button(f"✅ Pass", key=f"pass_{item['id']}", use_container_width=True):
                response['status'] = 'PASS'
        with col2:
            if st.button(f"❌ Fail", key=f"fail_{item['id']}", use_container_width=True):
                response['status'] = 'FAIL'
        with col3:
            if st.button(f"➖ N/A", key=f"na_{item['id']}", use_container_width=True):
                response['status'] = 'N/A'
    
    elif item['item_type'] == 'temperature':
        col1, col2 = st.columns([2, 1])
        with col1:
            temp = st.number_input(
                f"Temperature (°C)",
                min_value=-50.0,
                max_value=200.0,
                value=0.0,
                step=0.1,
                key=f"temp_{item['id']}"
            )
            response['temperature_value'] = temp
            
            # Check against Dubai standards
            if 'cold' in item['item_text'].lower():
                if 0 <= temp <= 5:
                    st.markdown(f'<p class="temperature-good">✓ Within Dubai range (0-5°C)</p>', 
                               unsafe_allow_html=True)
                    response['status'] = 'PASS'
                else:
                    st.markdown(f'<p class="temperature-bad">✗ OUT OF RANGE! Dubai requires 0-5°C</p>', 
                               unsafe_allow_html=True)
                    response['status'] = 'FAIL'
            elif 'freezer' in item['item_text'].lower():
                if temp <= -18:
                    st.markdown(f'<p class="temperature-good">✓ Within Dubai range (≤-18°C)</p>', 
                               unsafe_allow_html=True)
                    response['status'] = 'PASS'
                else:
                    st.markdown(f'<p class="temperature-bad">✗ OUT OF RANGE! Dubai requires ≤-18°C</p>', 
                               unsafe_allow_html=True)
                    response['status'] = 'FAIL'
            elif 'hot' in item['item_text'].lower():
                if temp >= 60:
                    st.markdown(f'<p class="temperature-good">✓ Within Dubai range (≥60°C)</p>', 
                               unsafe_allow_html=True)
                    response['status'] = 'PASS'
                else:
                    st.markdown(f'<p class="temperature-bad">✗ OUT OF RANGE! Dubai requires ≥60°C</p>', 
                               unsafe_allow_html=True)
                    response['status'] = 'FAIL'
        
        with col2:
            if st.button("Record", key=f"record_temp_{item['id']}", use_container_width=True):
                st.session_state[f'temp_recorded_{item["id"]}'] = True
    
    # Photo upload if required
    if item['requires_photo'] == 1:
        st.write("**Photo Evidence Required:**")
        photo = st.camera_input(f"Take photo for evidence", key=f"photo_{item['id']}")
        if photo:
            response['photo_path'] = f"uploads/{item['id']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            with open(response['photo_path'], "wb") as f:
                f.write(photo.getvalue())
            st.success("✓ Photo saved for inspection records")
    
    # Notes field
    response['notes'] = st.text_area(
        "Notes / Comments",
        key=f"notes_{item['id']}",
        height=50,
        placeholder="Add any observations or corrective actions..."
    )
    
    response['item_id'] = item['id']
    return response

# ============================================================================
# MAIN APPLICATION STARTS HERE
# ============================================================================
def main():
    # Dubai Municipality Header
    st.markdown('<div class="dubai-header">🍜 FUJIAN SNACKS - DUBAI COMPLIANCE DASHBOARD</div>', 
               unsafe_allow_html=True)
    
    # Initialize session state
    if 'current_checklist' not in st.session_state:
        st.session_state.current_checklist = None
    if 'checklist_responses' not in st.session_state:
        st.session_state.checklist_responses = []
    if 'supervisor_name' not in st.session_state:
        st.session_state.supervisor_name = ""
    
    # Sidebar for navigation
    with st.sidebar:
        st.title("🔧 Navigation")
        menu = st.radio(
            "Select Module:",
            ["📋 Daily Checklists", "🌡️ Temperature Logs", "📊 Reports", "⚙️ Settings"]
        )
        
        st.divider()
        
        # Supervisor login
        st.write("**Supervisor Login**")
        supervisor = st.selectbox(
            "Select Supervisor",
            [s["name"] for s in config.DEFAULT_SUPERVISORS]
        )
        st.session_state.supervisor_name = supervisor
        
        st.divider()
        st.write(f"**Restaurant:** {config.RESTAURANT_INFO['name']}")
        st.write(f"**Today:** {date.today().strftime('%d/%m/%Y')}")

# ============================================================================
# MAIN APPLICATION CONTINUED (Add this to the end of your appfujian.py)
# ============================================================================

    # Main content area based on menu selection
    if menu == "📋 Daily Checklists":
        render_checklists_module()
    elif menu == "🌡️ Temperature Logs":
        render_temperature_module()
    elif menu == "📊 Reports":
        render_reports_module()
    else:
        render_settings_module()

# ============================================================================
# MODULE 1: DAILY CHECKLISTS
# ============================================================================
def render_checklists_module():
    st.header("📋 Daily Compliance Checklists")
    
    # Get available checklists
    checklists_df = get_checklists()
    
    if checklists_df.empty:
        st.warning("No checklists found in database. Run database.py first.")
        return
    
    # Checklist selection
    checklist_options = list(zip(checklists_df['id'], checklists_df['name'], checklists_df['category']))
    selected = st.selectbox(
        "Select Checklist to Complete:",
        checklist_options,
        format_func=lambda x: f"{x[1]} ({x[2]})"
    )
    
    if selected:
        checklist_id, checklist_name, category = selected
        
        st.subheader(f"{checklist_name}")
        st.info(f"Category: {category} | Supervisor: {st.session_state.supervisor_name}")
        
        # Start checklist button
        if st.button("🚀 Start This Checklist", use_container_width=True):
            st.session_state.current_checklist = checklist_id
            st.session_state.checklist_responses = []
            st.rerun()
        
        # If checklist is in progress
        if st.session_state.current_checklist == checklist_id:
            render_active_checklist(checklist_id)
        
        # Show recent completions
        st.divider()
        st.subheader("📅 Recent Completions")
        show_recent_completions(checklist_id)

def render_active_checklist(checklist_id):
    """Render an active checklist for completion"""
    st.divider()
    st.subheader("🔍 Complete Each Item Below:")
    
    # Get checklist items
    items_df = get_checklist_items(checklist_id)
    
    if items_df.empty:
        st.error("No items found for this checklist.")
        return
    
    # Track responses
    responses = []
    critical_failures = 0
    completed_items = 0
    
    # Render each item
    for index, item in items_df.iterrows():
        st.divider()
        response = render_checklist_item(item, index)
        responses.append(response)
        
        # Count status
        if 'status' in response:
            completed_items += 1
            if item['is_critical'] and response['status'] == 'FAIL':
                critical_failures += 1
    
    # Summary and submit
    st.divider()
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Items", len(items_df))
    with col2:
        st.metric("Completed", completed_items)
    with col3:
        st.metric("Critical Failures", critical_failures)
    
    # Submit button
    if st.button("✅ SUBMIT CHECKLIST", type="primary", use_container_width=True):
        if completed_items < len(items_df):
            st.warning(f"Please complete all items! ({completed_items}/{len(items_df)})")
        else:
            # Prepare log data
            log_data = {
                'log_date': date.today(),
                'shift': 'MORNING',  # Could be dynamic based on time
                'supervisor_name': st.session_state.supervisor_name,
                'checklist_id': checklist_id,
                'start_time': datetime.now(),
                'total_items': len(items_df),
                'completed_items': completed_items,
                'failed_critical_items': critical_failures,
                'inspection_ready': critical_failures == 0
            }
            
            # Save to database
            log_id = save_daily_log(log_data, responses)
            
            # Success message
            st.success(f"✅ Checklist submitted successfully! Log ID: #{log_id}")
            
            if critical_failures > 0:
                st.error(f"⚠️ {critical_failures} CRITICAL FAILURES! Immediate action required for Dubai compliance.")
            
            # Reset session state
            st.session_state.current_checklist = None
            st.session_state.checklist_responses = []
            st.rerun()

def show_recent_completions(checklist_id):
    """Show recent checklist completions"""
    conn = get_db_connection()
    df = pd.read_sql_query('''
        SELECT log_date, supervisor_name, completed_items, failed_critical_items, inspection_ready
        FROM daily_logs 
        WHERE checklist_id = ? 
        ORDER BY log_date DESC 
        LIMIT 5
    ''', conn, params=(checklist_id,))
    conn.close()
    
    if not df.empty:
        for _, row in df.iterrows():
            status = "✅ READY" if row['inspection_ready'] else "❌ NEEDS ACTION"
            color = "green" if row['inspection_ready'] else "red"
            st.write(f"{row['log_date']} - {row['supervisor_name']} - {status}")
    else:
        st.write("No completions yet")

# ============================================================================
# MODULE 2: TEMPERATURE LOGS
# ============================================================================
def render_temperature_module():
    st.header("🌡️ Temperature Monitoring")
    
    st.info("Dubai Municipality requires temperature logs every 4 hours")
    
    col1, col2 = st.columns(2)
    
    with col1:
        equipment = st.selectbox(
            "Select Equipment:",
            [e['name'] for e in config.TEMPERATURE_MONITORING_POINTS]
        )
        
        # Find selected equipment details
        selected_eq = next(e for e in config.TEMPERATURE_MONITORING_POINTS if e['name'] == equipment)
        
        st.write(f"**Type:** {selected_eq['type']}")
        st.write(f"**Required Range:** {selected_eq['min']}°C to {selected_eq['max']}°C")
    
    with col2:
        actual_temp = st.number_input(
            "Actual Temperature (°C)",
            min_value=-50.0,
            max_value=200.0,
            value=0.0,
            step=0.1
        )
        
        notes = st.text_input("Notes (if out of range)")
    
    if st.button("📝 Record Temperature", use_container_width=True):
        status = save_temperature_log(equipment, actual_temp, st.session_state.supervisor_name, notes)
        
        if status == 'WITHIN_RANGE':
            st.success(f"✅ Temperature recorded: {actual_temp}°C (Within Dubai range)")
        else:
            st.error(f"⚠️ Temperature recorded: {actual_temp}°C (OUT OF RANGE - Immediate action required!)")
    
    # Show recent temperature logs
    st.divider()
    st.subheader("Recent Temperature Records")
    
    conn = get_db_connection()
    df = pd.read_sql_query('''
        SELECT equipment_name, actual_temperature, required_min, required_max, status, 
               checked_by, check_time
        FROM temperature_logs 
        ORDER BY check_time DESC 
        LIMIT 10
    ''', conn)
    conn.close()
    
    if not df.empty:
        st.dataframe(df, use_container_width=True)
    else:
        st.write("No temperature records yet")

# ============================================================================
# MODULE 3: REPORTS
# ============================================================================
def render_reports_module():
    st.header("📊 Compliance Reports")
    
    report_type = st.radio(
        "Select Report Type:",
        ["Daily Summary", "Critical Failures", "Temperature History", "Inspection Readiness"]
    )
    
    if report_type == "Daily Summary":
        st.subheader("Today's Compliance Status")
        # Add report generation logic here
        
    elif report_type == "Critical Failures":
        st.subheader("Critical Failures Requiring Action")
        # Add critical failures report
        
    st.info("Report generation feature will be implemented in next version")

# ============================================================================
# MODULE 4: SETTINGS
# ============================================================================
def render_settings_module():
    st.header("⚙️ Settings")
    
    st.subheader("Restaurant Information")
    st.write(f"**Name:** {config.RESTAURANT_INFO['name']}")
    st.write(f"**Location:** {config.RESTAURANT_INFO['location']}")
    
    st.subheader("Dubai Compliance Standards")
    with st.expander("View Temperature Standards"):
        st.json(config.DUBAI_FOOD_SAFETY_RULES['TEMPERATURE_STANDARDS'])
    
    with st.expander("View Required Documents"):
        for doc in config.DUBAI_FOOD_SAFETY_RULES['REQUIRED_DOCUMENTS']:
            st.write(f"• {doc}")
    
    st.subheader("Database Management")
    if st.button("🔄 Initialize/Reset Database", type="secondary"):
        database.init_database()
        st.success("Database re-initialized!")

# ============================================================================
# RUN THE APPLICATION
# ============================================================================
if __name__ == "__main__":
    main()