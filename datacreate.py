import sqlite3
import random
import string
from datetime import datetime, timedelta
from faker import Faker

fake = Faker("en_IN")

TOTAL_RECORDS = 2000

conn = sqlite3.connect("call_center.db")
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS customers")

cursor.execute("""
CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    full_name TEXT,
    email TEXT UNIQUE,
    phone_number TEXT UNIQUE,
    city TEXT,
    plan_type TEXT,
    plan_code TEXT,
    data_balance_gb REAL,
    network_type TEXT,

    sim_status TEXT,
    kyc_status TEXT,
    device_type TEXT,

    total_calls_made INTEGER,
    total_call_duration INTEGER,
    data_usage_gb REAL,
    sms_sent INTEGER,

    signal_strength INTEGER,
    tower_location TEXT,

    balance_amount REAL,
    last_recharge_amount REAL,
    last_recharge_date TEXT,

    complaint_text TEXT,
    complaint_category TEXT,
    previous_complaints_count INTEGER,
    last_complaint_date TEXT,

    customer_status TEXT,
    priority_level TEXT,
    created_at TEXT
)
""")

# -----------------------------
# TRACKERS
# -----------------------------
used_ids = set()
used_phones = set()
used_emails = set()

def generate_id():
    while True:
        cid = ''.join(random.choices(string.ascii_lowercase + string.digits, k=random.randint(6,7)))
        if cid not in used_ids:
            used_ids.add(cid)
            return cid

def generate_phone():
    while True:
        phone = "+91" + str(random.randint(6000000000, 9999999999))
        if phone not in used_phones:
            used_phones.add(phone)
            return phone

def generate_email():
    while True:
        email = fake.email()
        if email not in used_emails:
            used_emails.add(email)
            return email

# -----------------------------
# DATA OPTIONS
# -----------------------------
plans = ["Prepaid", "Postpaid"]
plan_codes = ["P499", "P699", "U5G", "D1.5", "D2"]
network_types = ["4G", "5G"]

sim_status_list = ["active", "blocked", "inactive"]
kyc_status_list = ["verified", "pending"]
device_types = ["Android", "iPhone", "Feature Phone"]

complaint_categories = ["Network", "Billing", "Recharge", "Data", "Call Drop"]

def generate_complaint(category):
    data = {
        "Network": "Network is very weak in my area and calls are unstable.",
        "Billing": "My bill shows incorrect charges this month.",
        "Recharge": "Recharge done but not activated.",
        "Data": "Data is getting exhausted quickly.",
        "Call Drop": "Calls are dropping frequently."
    }
    return data[category]

def get_priority(cat):
    if cat in ["Network", "Call Drop"]:
        return "high"
    elif cat == "Billing":
        return "medium"
    return "low"

def get_status(cat):
    if cat in ["Network", "Billing"]:
        return "unsatisfied"
    return "in-progress"

# -----------------------------
# GENERATE DATA
# -----------------------------
for _ in range(TOTAL_RECORDS):

    cid = generate_id()
    category = random.choice(complaint_categories)

    cursor.execute("""
INSERT INTO customers (
    customer_id,
    full_name,
    email,
    phone_number,
    city,
    plan_type,
    plan_code,
    data_balance_gb,
    network_type,
    sim_status,
    kyc_status,
    device_type,
    total_calls_made,
    total_call_duration,
    data_usage_gb,
    sms_sent,
    signal_strength,
    tower_location,
    balance_amount,
    last_recharge_amount,
    last_recharge_date,
    complaint_text,
    complaint_category,
    previous_complaints_count,
    last_complaint_date,
    customer_status,
    priority_level,
    created_at
)
VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
""", (
    cid,
    fake.name(),
    generate_email(),
    generate_phone(),
    fake.city(),
    random.choice(plans),
    random.choice(plan_codes),
    round(random.uniform(0.5, 5.0), 2),
    random.choice(network_types),

    random.choice(sim_status_list),
    random.choice(kyc_status_list),
    random.choice(device_types),

    random.randint(50, 500),
    random.randint(100, 2000),
    round(random.uniform(1, 50), 2),
    random.randint(10, 200),

    random.randint(1, 5),
    fake.city(),

    round(random.uniform(10, 500), 2),
    round(random.uniform(50, 500), 2),
    datetime.now() - timedelta(days=random.randint(1, 30)),

    generate_complaint(category),
    category,
    random.randint(0, 5),
    datetime.now() - timedelta(days=random.randint(1, 60)),

    get_status(category),
    get_priority(category),
    datetime.now()
))
conn.commit()
conn.close()

print("✅ Advanced telecom dataset with real-world fields generated")