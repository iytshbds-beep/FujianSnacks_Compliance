# database.py - Dubai Compliance Database for Fujian Snacks
import sqlite3
import config
from datetime import datetime

def init_database():
    """Initialize the database with all tables for Dubai compliance"""
    conn = sqlite3.connect('fujian_compliance.db')
    c = conn.cursor()
    
    # ============================================================================
    # TABLE 1: CHECKLISTS - Master list of all required checks
    # ============================================================================
    c.execute('''
        CREATE TABLE IF NOT EXISTS checklists (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            is_active BOOLEAN DEFAULT 1,
            dubai_requirement_ref TEXT,
            created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # ============================================================================
    # TABLE 2: CHECKLIST_ITEMS - Individual compliance items
    # ============================================================================
    c.execute('''
        CREATE TABLE IF NOT EXISTS checklist_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            checklist_id INTEGER NOT NULL,
            item_text TEXT NOT NULL,
            item_type TEXT NOT NULL,
            
            -- Dubai Compliance Fields
            is_critical BOOLEAN DEFAULT 0,
            requires_photo BOOLEAN DEFAULT 0,
            requires_temperature BOOLEAN DEFAULT 0,
            legal_reference TEXT,
            
            -- Expected values for validation
            expected_value TEXT,
            min_value REAL,
            max_value REAL,
            
            FOREIGN KEY (checklist_id) REFERENCES checklists(id)
        )
    ''')
    
    # ============================================================================
    # TABLE 3: DAILY_LOGS - Main audit log (LEGAL RECORD)
    # ============================================================================
    c.execute('''
        CREATE TABLE IF NOT EXISTS daily_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            log_date DATE NOT NULL,
            shift TEXT NOT NULL,
            
            -- Supervisor Information
            supervisor_name TEXT NOT NULL,
            
            -- Audit Metadata
            checklist_id INTEGER NOT NULL,
            start_time TIMESTAMP,
            end_time TIMESTAMP,
            total_items INTEGER,
            completed_items INTEGER,
            failed_critical_items INTEGER,
            
            -- Dubai Inspection Status
            inspection_ready BOOLEAN DEFAULT 0,
            
            FOREIGN KEY (checklist_id) REFERENCES checklists(id)
        )
    ''')
    
    # ============================================================================
    # TABLE 4: ITEM_LOGS - Detailed record of EACH check
    # ============================================================================
    c.execute('''
        CREATE TABLE IF NOT EXISTS item_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            daily_log_id INTEGER NOT NULL,
            checklist_item_id INTEGER NOT NULL,
            
            -- Status
            status TEXT NOT NULL,
            notes TEXT,
            
            -- Evidence Fields
            temperature_value REAL,
            photo_path TEXT,
            corrective_action TEXT,
            
            -- Timestamps
            checked_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            
            FOREIGN KEY (daily_log_id) REFERENCES daily_logs(id),
            FOREIGN KEY (checklist_item_id) REFERENCES checklist_items(id)
        )
    ''')
    
    # ============================================================================
    # TABLE 5: TEMPERATURE_LOGS - Dedicated temperature tracking
    # ============================================================================
    c.execute('''
        CREATE TABLE IF NOT EXISTS temperature_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            equipment_name TEXT NOT NULL,
            temperature_type TEXT,
            actual_temperature REAL NOT NULL,
            required_min REAL,
            required_max REAL,
            status TEXT,
            checked_by TEXT NOT NULL,
            check_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            
            corrective_action TEXT,
            rechecked_temperature REAL
        )
    ''')
    
    # ============================================================================
    # INSERT DEFAULT CHECKLISTS FOR FUJIAN SNACKS
    # ============================================================================
    
    # 1. OPENING CHECKLIST
    c.execute('''INSERT OR IGNORE INTO checklists 
                 (name, category, dubai_requirement_ref) 
                 VALUES (?, ?, ?)''',
              ('Daily Opening Compliance Audit', 'OPENING', 'Dubai Food Code Section 3.1'))
    
    opening_id = c.lastrowid or 1
    
    # Opening Checklist Items
    opening_items = [
        # (checklist_id, item_text, item_type, is_critical, requires_photo, requires_temperature, legal_reference)
        (opening_id, 'All refrigerators at safe temperature (0-5°C)', 'temperature', 1, 1, 1, 'DMC Art. 12'),
        (opening_id, 'All freezers at ≤ -18°C', 'temperature', 1, 1, 1, 'DMC Art. 12'),
        (opening_id, 'Food Safety Supervisor present - health card valid', 'yes_no', 1, 1, 0, 'DMC Reg. 11/2013'),
        (opening_id, 'Handwashing stations: soap, towels, sanitizer available', 'yes_no', 1, 1, 0, 'Food Code 4.2.1'),
        (opening_id, 'No signs of pests (check traps)', 'yes_no', 1, 1, 0, 'DMC Pest Control'),
        (opening_id, 'All food containers labeled with contents and expiry', 'yes_no', 1, 1, 0, 'Labeling Law 2020'),
        (opening_id, 'Cleaning chemicals stored separately from food', 'yes_no', 1, 0, 0, 'Food Code 7.3'),
        (opening_id, 'Delivery area clean and organized', 'yes_no', 0, 0, 0, 'Basic Hygiene'),
    ]
    
    for item in opening_items:
        c.execute('''INSERT OR IGNORE INTO checklist_items 
                     (checklist_id, item_text, item_type, is_critical, requires_photo, requires_temperature, legal_reference)
                     VALUES (?, ?, ?, ?, ?, ?, ?)''', item)
    
    # 2. FOOD SAFETY CHECKLIST
    c.execute('''INSERT OR IGNORE INTO checklists 
                 (name, category, dubai_requirement_ref) 
                 VALUES (?, ?, ?)''',
              ('Shift Food Safety Inspection', 'FOOD_SAFETY', 'Dubai Food Code Section 4.5'))
    
    safety_id = opening_id + 1
    
    safety_items = [
        (safety_id, 'Food handlers: clean uniforms, hair restraints', 'yes_no', 1, 1, 0, 'Hygiene Reg. 5.1'),
        (safety_id, 'Color-coded cutting boards in use (check colors)', 'yes_no', 1, 1, 0, 'Cross-Contamination'),
        (safety_id, 'Hot holding equipment maintains ≥60°C', 'temperature', 1, 0, 1, 'Temp Control Reg.'),
        (safety_id, 'Raw and cooked foods stored separately', 'yes_no', 1, 1, 0, 'Food Storage Law'),
        (safety_id, 'Food thermometer calibrated and available', 'yes_no', 1, 1, 0, 'Measurement Standards'),
        (safety_id, 'Waste bins covered, not overflowing', 'yes_no', 0, 0, 0, 'Waste Management'),
    ]
    
    for item in safety_items:
        c.execute('''INSERT OR IGNORE INTO checklist_items 
                     (checklist_id, item_text, item_type, is_critical, requires_photo, requires_temperature, legal_reference)
                     VALUES (?, ?, ?, ?, ?, ?, ?)''', item)
    
    # 3. CLOSING CHECKLIST
    c.execute('''INSERT OR IGNORE INTO checklists 
                 (name, category, dubai_requirement_ref) 
                 VALUES (?, ?, ?)''',
              ('Closing Procedures Audit', 'CLOSING', 'DMC Regulation No. 11 of 2013'))
    
    closing_id = safety_id + 1
    
    closing_items = [
        (closing_id, 'All perishable food properly stored', 'yes_no', 1, 1, 0, 'Food Storage'),
        (closing_id, 'All kitchen equipment turned off (except refrigeration)', 'yes_no', 1, 0, 0, 'Safety'),
        (closing_id, 'Final cleanliness check - floors, surfaces', 'yes_no', 0, 1, 0, 'Cleanliness'),
        (closing_id, 'Cash secured and counted', 'yes_no', 1, 0, 0, 'Financial'),
        (closing_id, 'Security systems activated', 'yes_no', 1, 0, 0, 'Security'),
    ]
    
    for item in closing_items:
        c.execute('''INSERT OR IGNORE INTO checklist_items 
                     (checklist_id, item_text, item_type, is_critical, requires_photo, requires_temperature, legal_reference)
                     VALUES (?, ?, ?, ?, ?, ?, ?)''', item)
    
    conn.commit()
    
    # Create indexes for better performance
    c.execute("CREATE INDEX IF NOT EXISTS idx_logs_date ON daily_logs(log_date)")
    c.execute("CREATE INDEX IF NOT EXISTS idx_item_logs_daily ON item_logs(daily_log_id)")
    
    conn.commit()
    conn.close()
    
    print("✅ Dubai Compliance Database initialized successfully!")
    print(f"   Restaurant: {config.RESTAURANT_INFO['name']}")
    print(f"   Checklists created: Opening, Food Safety, Closing")
    print(f"   Total items: {len(opening_items) + len(safety_items) + len(closing_items)}")

# Test function
def test_connection():
    """Test database connection and tables"""
    try:
        conn = sqlite3.connect('fujian_compliance.db')
        c = conn.cursor()
        
        # Check tables exist
        c.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = c.fetchall()
        
        print(f"📊 Database tables: {[t[0] for t in tables]}")
        
        # Count checklist items
        c.execute("SELECT COUNT(*) FROM checklist_items")
        count = c.fetchone()[0]
        
        print(f"📝 Checklist items: {count}")
        
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

if __name__ == "__main__":
    init_database()
    test_connection()