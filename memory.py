# memory.py
import sqlite3
from datetime import datetime, timedelta  # <-- added import

CALL_CENTER_DB = "call_center.db"
SESSION_DB = "sessions.db"

def init_session_db():
    with sqlite3.connect(SESSION_DB) as conn:
        c = conn.cursor()
        c.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            session_id TEXT PRIMARY KEY,
            customer_id TEXT,
            start_time TEXT,
            end_time TEXT,
            duration_sec INTEGER,
            issue TEXT,
            summary TEXT,
            mood TEXT DEFAULT 'neutral',
            status TEXT DEFAULT 'unsolved',
            full_name TEXT,
            email TEXT,
            phone_number TEXT,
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
        conn.commit()

def get_customer_details(customer_id):
    with sqlite3.connect(CALL_CENTER_DB) as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM customers WHERE customer_id=?", (customer_id,))
        row = c.fetchone()
        if row:
            columns = [desc[0] for desc in c.description]
            return dict(zip(columns, row))
        return {}

def add_or_update_session(session_id, customer_id, start_time=None, end_time=None,
                          duration_sec=None, issue=None, summary=None,
                          mood='neutral', status='unsolved'):
    init_session_db()
    customer_details = get_customer_details(customer_id)

    if not start_time:
        start_time = datetime.now()
    elif isinstance(start_time, str):
        start_time = datetime.fromisoformat(start_time)

    if end_time:
        if isinstance(end_time, str):
            end_time = datetime.fromisoformat(end_time)
    else:
        # If end_time not given, use now
        end_time = datetime.now()

    if duration_sec is None:
        duration_sec = int((end_time - start_time).total_seconds())

    start_time_str = start_time.isoformat()
    end_time_str = end_time.isoformat()

    with sqlite3.connect(SESSION_DB) as conn:
        c = conn.cursor()
        c.execute("SELECT session_id FROM sessions WHERE session_id=?", (session_id,))
        exists = c.fetchone()

        fields = ['session_id', 'customer_id', 'start_time', 'end_time', 'duration_sec', 'issue', 'summary', 'mood', 'status']
        values = [session_id, customer_id, start_time_str, end_time_str, duration_sec, issue, summary, mood, status]

        for k in ['full_name','email','phone_number','city','plan_type','plan_code','data_balance_gb','network_type',
                  'sim_status','kyc_status','device_type','total_calls_made','total_call_duration','data_usage_gb',
                  'sms_sent','signal_strength','tower_location','balance_amount','last_recharge_amount','last_recharge_date',
                  'complaint_text','complaint_category','previous_complaints_count','last_complaint_date','customer_status',
                  'priority_level','created_at']:
            fields.append(k)
            values.append(customer_details.get(k))

        if exists:
            update_str = ",".join([f"{f}=?" for f in fields[1:]])  # exclude session_id
            c.execute(f"UPDATE sessions SET {update_str} WHERE session_id=?", (*values[1:], session_id))
        else:
            placeholders = ",".join(["?"]*len(fields))
            c.execute(f"INSERT INTO sessions ({','.join(fields)}) VALUES ({placeholders})", values)
        conn.commit()
    return session_id

def get_all_sessions():
    init_session_db()
    with sqlite3.connect(SESSION_DB) as conn:
        c = conn.cursor()
        c.execute("SELECT * FROM sessions ORDER BY start_time DESC")
        rows = c.fetchall()
        columns = [desc[0] for desc in c.description]
        return [dict(zip(columns,row)) for row in rows]