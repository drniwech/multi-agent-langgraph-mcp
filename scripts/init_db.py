import sqlite3


def init_database():
    conn = sqlite3.connect("mock_enterprise.db")
    cursor = conn.cursor()

    # Create a mock audit table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id TEXT PRIMARY KEY,
            amount REAL,
            merchant TEXT,
            flagged_account BOOLEAN,
            timestamp TEXT
        )
    """)

    # Insert dummy data with intentional compliance anomalies
    cursor.executemany("""
        INSERT OR IGNORE INTO transactions VALUES (?, ?, ?, ?, ?)
    """, [
        ("TX_9081", 15000.0, "Global Shell Corp", True, "2026-06-25 10:00:00"),
        ("TX_9082", 4200.0, "Cloud Services Inc", False, "2026-06-25 11:15:00"),
        ("TX_9083", 85000.0, "Unverified Vendor Ltd", True, "2026-06-25 14:30:00")
    ])

    conn.commit()
    conn.close()
    print("✅ mock_enterprise.db initialized successfully.")


if __name__ == "__main__":
    init_database()

