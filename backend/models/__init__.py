"""Dataclass models + tiny repository helpers over sqlite3 rows."""

from ..database import row_to_dict, rows_to_dicts


class Repository:
    """Generic CRUD for one table; subclasses pin table + columns."""

    table = ""
    columns = []

    @classmethod
    def all(cls, conn):
        return rows_to_dicts(conn.execute(f"SELECT * FROM {cls.table} ORDER BY id"))

    @classmethod
    def get(cls, conn, row_id):
        return row_to_dict(
            conn.execute(f"SELECT * FROM {cls.table} WHERE id = ?", (row_id,)).fetchone()
        )

    @classmethod
    def create(cls, conn, data):
        cols = [c for c in cls.columns if c in data]
        sql = f"INSERT INTO {cls.table} ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})"
        cur = conn.execute(sql, [data[c] for c in cols])
        conn.commit()
        return cls.get(conn, cur.lastrowid)

    @classmethod
    def update(cls, conn, row_id, data):
        cols = [c for c in cls.columns if c in data]
        if cols:
            sql = f"UPDATE {cls.table} SET {', '.join(c + ' = ?' for c in cols)} WHERE id = ?"
            conn.execute(sql, [data[c] for c in cols] + [row_id])
            conn.commit()
        return cls.get(conn, row_id)

    @classmethod
    def delete(cls, conn, row_id):
        cur = conn.execute(f"DELETE FROM {cls.table} WHERE id = ?", (row_id,))
        conn.commit()
        return cur.rowcount > 0

    @classmethod
    def count(cls, conn):
        return conn.execute(f"SELECT COUNT(*) FROM {cls.table}").fetchone()[0]
