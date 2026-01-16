# config.py - Dubai Municipality Compliance Settings for Fujian Snacks

# ============================================================================
# DUBAI MUNICIPALITY FOOD SAFETY STANDARDS (NON-NEGOTIABLE)
# ============================================================================

DUBAI_FOOD_SAFETY_RULES = {
    # Critical Temperature Standards (°C) - LEGAL REQUIREMENTS
    "TEMPERATURE_STANDARDS": {
        "hot_holding_min": 60,      # Minimum for hot food display/bain-marie
        "cold_holding_max": 5,      # Maximum for refrigerated food (chillers)
        "freezing_max": -18,        # Maximum for frozen storage
        "cooking_core_temp": 74,    # Minimum core temperature for cooked food
        "reheating_temp": 74,       # Minimum for reheating previously cooked food
    },
    
    # Mandatory Documents & Certificates (Must be available for inspection)
    "REQUIRED_DOCUMENTS": [
        "VALID_TRADE_LICENSE",
        "FOOD_ESTABLISHMENT_PERMIT_DMC",
        "STAFF_HEALTH_CERTIFICATES_ALL",
        "HACCP_PLAN_DOCUMENT",
        "PEST_CONTROL_CONTRACT_VALID",
        "WASTE_DISPOSAL_CONTRACT_DM",
        "SUPPLIER_APPROVAL_RECORDS",
        "FOOD_HANDLER_TRAINING_RECORDS",
    ],
    
    # Critical Inspection Focus Areas (Dubai Municipality Checklist)
    "INSPECTION_FOCUS_POINTS": [
        "FOOD_TEMPERATURE_CONTROL_LOGS",
        "CROSS_CONTAMINATION_PREVENTION",
        "PERSONAL_HYGIENE_AND_UNIFORMS",
        "CLEANING_AND_SANITIZATION_SCHEDULE",
        "PEST_CONTROL_EVIDENCE_TRAPS",
        "PROPER_FOOD_LABELING_DATING_FIFO",
        "CHEMICAL_STORAGE_SEPARATION_LOCKED",
        "WASTE_MANAGEMENT_SEGREGATION",
    ],
    
    # Color-Coding Standards (Mandatory in Dubai Commercial Kitchens)
    "COLOR_CODING_SYSTEM": {
        "RED": "Raw Red Meat",
        "BLUE": "Raw Fish & Seafood",
        "GREEN": "Fruits & Fresh Vegetables",
        "YELLOW": "Cooked Foods & Ready-to-eat",
        "WHITE": "Dairy & Bakery Products",
        "BROWN": "Root Vegetables",
        "PURPLE": "Allergen-Specific Equipment",
    },
    
    # Maximum Allowable Times (Food Safety)
    "TIME_CONTROLS": {
        "max_food_display_time_hot": 4,     # Hours for hot display
        "max_food_display_time_cold": 6,    # Hours for cold display
        "max_cooling_time": 6,              # Hours to cool from 60°C to 5°C
        "thawing_methods_allowed": ["Refrigerator", "Running Water", "Microwave"],
    },
}

# ============================================================================
# CHECKLIST CATEGORIES (Operational Structure)
# ============================================================================

CHECKLIST_CATEGORIES = {
    "OPENING": {
        "name": "Pre-Service Opening Audit",
        "time": "Before 11:00 AM",
        "required_by": "Dubai Food Code Section 3.1"
    },
    "FOOD_SAFETY": {
        "name": "Shift Food Safety Inspection", 
        "time": "Every 4 hours during service",
        "required_by": "Dubai Food Code Section 4.5"
    },
    "CLOSING": {
        "name": "End-of-Day Closing Audit",
        "time": "After last customer departure",
        "required_by": "DMC Regulation No. 11 of 2013"
    },
    "WEEKLY": {
        "name": "Weekly Deep Cleaning & Maintenance",
        "time": "Every Sunday morning",
        "required_by": "Food Establishment Guidelines"
    }
}

# ============================================================================
# DUBAI-SPECIFIC PENALTIES & FINES REFERENCE
# ============================================================================

DUBAI_FINES_REFERENCE = {
    "critical_violations": {
        "expired_food_served": {"fine_aed": 5000, "points": 6},
        "temperature_violation": {"fine_aed": 3000, "points": 4},
        "pest_infestation": {"fine_aed": 10000, "points": 8},
        "no_health_certificates": {"fine_aed": 2000, "points": 3},
        "cross_contamination": {"fine_aed": 4000, "points": 5},
    },
    "non_critical_violations": {
        "poor_cleanliness": {"fine_aed": 1000, "points": 2},
        "improper_storage": {"fine_aed": 1500, "points": 2},
        "missing_documentation": {"fine_aed": 1000, "points": 1},
    }
}

# ============================================================================
# RESTAURANT SPECIFIC SETTINGS (Customize for Fujian Snacks)
# ============================================================================

RESTAURANT_INFO = {
    "name": "Fujian Snacks",
    "license_number": "TO_BE_UPDATED",  # Update with your DED license number
    "location": "Dubai, UAE",
    "cuisine_type": "Chinese/Fujian",
    "seating_capacity": 50,  # Update with actual capacity
    "food_safety_supervisor": "TO_BE_UPDATED",  # Assign staff name
    "municipality_inspector_contact": "+971-800-900",
}

# ============================================================================
# TEMPERATURE MONITORING POINTS (Customize for your equipment)
# ============================================================================

TEMPERATURE_MONITORING_POINTS = [
    {"id": "CHILLER_1", "name": "Main Walk-in Chiller", "type": "CHILLER", "min": 0, "max": 5},
    {"id": "CHILLER_2", "name": "Display Chiller", "type": "CHILLER", "min": 0, "max": 5},
    {"id": "FREEZER_1", "name": "Main Freezer", "type": "FREEZER", "min": -25, "max": -18},
    {"id": "HOT_HOLD_1", "name": "Bain-Marie Station 1", "type": "HOT_HOLDING", "min": 60, "max": 80},
    {"id": "HOT_HOLD_2", "name": "Soup Warmer", "type": "HOT_HOLDING", "min": 60, "max": 75},
]

# ============================================================================
# DEFAULT SUPERVISORS (Update with actual staff)
# ============================================================================

DEFAULT_SUPERVISORS = [
    {"id": 1, "name": "Manager Ali", "role": "General Manager", "pin": "1234"},
    {"id": 2, "name": "Chef Wang", "role": "Head Chef", "pin": "5678"},
    {"id": 3, "name": "Supervisor Li", "role": "Floor Supervisor", "pin": "9012"},
]