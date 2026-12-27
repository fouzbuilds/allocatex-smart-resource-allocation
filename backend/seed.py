"""Idempotent demo seed: 60 students, rooms, invigilators,
relief centers + villages + Layyah road graph."""

from .models.activity_log import log_activity

FIRST_NAMES = [
    "Muhammad", "Ali", "Ahmed", "Hassan", "Usman", "Bilal", "Hamza", "Talha",
    "Ayesha", "Fatima", "Maryam", "Zainab", "Noor", "Hira", "Iqra", "Amna",
    "Shahzaib", "Arslan", "Danish", "Faisal",
]
LAST_NAMES = [
    "Khan", "Raza", "Mahar", "Baloch", "Ahmad", "Shah", "Malik", "Chohan",
    "Sial", "Wattoo", "Jatoi", "Gurmani",
]


def _students():
    """60 students: BSAI-A (24), BSAI-B (20), BSCS-A (16)."""
    out = []
    plan = [("BSAI", "BSAI-A", "BSAIM-A-25-", 24),
            ("BSAI", "BSAI-B", "BSAIM-B-25-", 20),
            ("BSCS", "BSCS-A", "BSCSM-A-25-", 16)]
    n = 0
    for program, section, prefix, count in plan:
        for i in range(1, count + 1):
            name = f"{FIRST_NAMES[n % len(FIRST_NAMES)]} {LAST_NAMES[(n * 7) % len(LAST_NAMES)]}"
            out.append((name, f"{prefix}{i:02d}", section, program))
            n += 1
    # Project developer record, roll 48 in Section A (60 students in total).
    out[23] = ("Muhammad Fouz Khan", "BSAIM-A-25-48", "BSAI-A", "BSAI")
    return out


ROOMS = [
    ("Lec Room 6/7", 24, 4, 6, "Main Block"),
    ("Lec Room 8/9", 24, 4, 6, "Main Block"),
    ("Lec Room 4/5", 20, 4, 5, "Main Block"),
]

INVIGILATORS = [
    ("Dr. Muhammad Faheem Khalil Paracha", "Computer Science", 14),
    ("Muhammad Arshad", "Computer Science", 11),
    ("Abdul Qayoom", "Software Engineering", 9),
    ("Rida Najaf", "Business Administration", 8),
    ("Abbas Raza", "Islamic Studies", 7),
    ("Hafsa Pervaiz", "Mathematics", 6),
    ("Muhammad Athar Ali", "Pakistan Studies", 10),
    ("Sana Tariq", "Computer Science", 5),
]

# name, location, food, water, medicine, tents
CENTERS = [
    ("Layyah City", "Layyah City, Main Bazaar Road", 900, 1200, 220, 160),
    ("Kot Sultan", "Kot Sultan, Indus Highway", 520, 700, 130, 90),
    ("Chaubara", "Chaubara, Thal Road", 380, 460, 80, 55),
    ("Karor Lal Esan", "Karor Lal Esan, Karor Road", 460, 580, 95, 70),
    ("Fateh Pur", "Fateh Pur, Fateh Pur Road", 300, 350, 25, 15),  # low medicine/tents
]

# name, population, urgency, food, water, medicine, tents needed
VILLAGES = [
    ("Basti Ahmad Wala", 1450, 10, 220, 300, 60, 45),
    ("Basti Kotla Haji Shah", 980, 9, 160, 210, 45, 32),
    ("Basti Sher Garh", 760, 9, 130, 175, 38, 28),
    ("Basti Chak 135 TDA", 640, 8, 110, 150, 30, 22),
    ("Basti Jhok Uttra", 520, 8, 95, 130, 26, 18),
    ("Basti Laskani Wala", 430, 7, 80, 105, 20, 15),
    ("Basti Mahota", 610, 7, 100, 140, 24, 16),
    ("Basti Noor Shah", 380, 6, 65, 90, 16, 12),
    ("Basti Chak 112 TDA", 470, 6, 75, 100, 18, 13),
    ("Basti Dhapra", 300, 5, 50, 70, 12, 9),
]

# Road graph edges (km): centers interlinked + each village to 2 centers.
EDGES = [
    ("Layyah City", "Kot Sultan", 22), ("Layyah City", "Chaubara", 38),
    ("Layyah City", "Karor Lal Esan", 34), ("Layyah City", "Fateh Pur", 28),
    ("Kot Sultan", "Chaubara", 45), ("Kot Sultan", "Fateh Pur", 18),
    ("Chaubara", "Karor Lal Esan", 52), ("Karor Lal Esan", "Fateh Pur", 41),
    ("Basti Ahmad Wala", "Layyah City", 9), ("Basti Ahmad Wala", "Kot Sultan", 16),
    ("Basti Kotla Haji Shah", "Kot Sultan", 7), ("Basti Kotla Haji Shah", "Layyah City", 24),
    ("Basti Sher Garh", "Layyah City", 14), ("Basti Sher Garh", "Fateh Pur", 17),
    ("Basti Chak 135 TDA", "Chaubara", 11), ("Basti Chak 135 TDA", "Layyah City", 31),
    ("Basti Jhok Uttra", "Karor Lal Esan", 13), ("Basti Jhok Uttra", "Layyah City", 29),
    ("Basti Laskani Wala", "Fateh Pur", 10), ("Basti Laskani Wala", "Kot Sultan", 15),
    ("Basti Mahota", "Chaubara", 16), ("Basti Mahota", "Karor Lal Esan", 27),
    ("Basti Noor Shah", "Karor Lal Esan", 9), ("Basti Noor Shah", "Fateh Pur", 33),
    ("Basti Chak 112 TDA", "Chaubara", 8), ("Basti Chak 112 TDA", "Layyah City", 35),
    ("Basti Dhapra", "Fateh Pur", 12), ("Basti Dhapra", "Layyah City", 26),
]


def seed_if_empty(conn):
    if conn.execute("SELECT COUNT(*) FROM students").fetchone()[0] > 0:
        return False
    conn.executemany("INSERT INTO students (name, roll, section, program) VALUES (?, ?, ?, ?)",
                     _students())
    conn.executemany(
        "INSERT INTO rooms (name, capacity, rows, cols, building) VALUES (?, ?, ?, ?, ?)", ROOMS)
    conn.executemany(
        "INSERT INTO invigilators (name, department, experience, duties) VALUES (?, ?, ?, 0)",
        INVIGILATORS)
    conn.executemany(
        "INSERT INTO relief_centers (name, location, food, water, medicine, tents) "
        "VALUES (?, ?, ?, ?, ?, ?)", CENTERS)
    conn.executemany(
        "INSERT INTO villages (name, population, urgency, food_needed, water_needed, "
        "medicine_needed, tents_needed, status) VALUES (?, ?, ?, ?, ?, ?, ?, 'pending')",
        VILLAGES)
    conn.executemany("INSERT INTO road_edges (source, target, weight) VALUES (?, ?, ?)", EDGES)
    conn.commit()
    log_activity(conn, "seed", "Demo data seeded: 60 students, 3 rooms, 5 centers, 10 villages")
    return True
