
CREATE TABLE IF NOT EXISTS records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    date TEXT,
    mood INTEGER CHECK(mood BETWEEN 1 AND 5),
    work_hours REAL,
    sleep_hours REAL,
    comment TEXT
);

CREATE TABLE IF NOT EXISTS settings (
    user_id INTEGER PRIMARY KEY,
    reminder_hour INTEGER DEFAULT 20
);