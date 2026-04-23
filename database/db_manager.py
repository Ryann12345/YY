import sqlite3
import os
from pathlib import Path
from datetime import datetime, date, time
from typing import Optional, List, Dict, Any, Tuple

from config.settings import DB_PATH, STATES, RESERVATION_STATES


class DatabaseManager:
    _instance = None
    _connection = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def _get_connection(self) -> sqlite3.Connection:
        if self._connection is None:
            db_dir = DB_PATH.parent
            if not db_dir.exists():
                db_dir.mkdir(parents=True, exist_ok=True)
            
            self._connection = sqlite3.connect(str(DB_PATH), detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES)
            self._connection.row_factory = sqlite3.Row
        return self._connection
    
    def close_connection(self):
        if self._connection is not None:
            self._connection.close()
            self._connection = None
    
    def init_database(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS seats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                seat_number TEXT NOT NULL UNIQUE,
                zone TEXT DEFAULT 'A区',
                row_num INTEGER NOT NULL,
                col_num INTEGER NOT NULL,
                is_locked INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                seat_id INTEGER NOT NULL,
                user_name TEXT NOT NULL,
                user_contact TEXT,
                reservation_date DATE NOT NULL,
                start_time TIME NOT NULL,
                end_time TIME NOT NULL,
                status TEXT DEFAULT 'pending',
                checkin_time TIMESTAMP,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (seat_id) REFERENCES seats (id)
            )
        """)
        
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_reservations_seat ON reservations(seat_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_reservations_date ON reservations(reservation_date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_reservations_status ON reservations(status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_seats_number ON seats(seat_number)")
        
        conn.commit()
    
    def _execute_query(self, query: str, params: Tuple = None, fetch: str = None) -> Any:
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            if fetch == 'one':
                result = cursor.fetchone()
                return dict(result) if result else None
            elif fetch == 'all':
                results = cursor.fetchall()
                return [dict(row) for row in results] if results else []
            else:
                conn.commit()
                return cursor.lastrowid
        except sqlite3.Error as e:
            conn.rollback()
            raise e
    
    def create_seat(self, seat_number: str, zone: str, row_num: int, col_num: int) -> int:
        query = """
            INSERT INTO seats (seat_number, zone, row_num, col_num, is_locked)
            VALUES (?, ?, ?, ?, 0)
        """
        return self._execute_query(query, (seat_number, zone, row_num, col_num))
    
    def get_all_seats(self) -> List[Dict]:
        query = "SELECT * FROM seats ORDER BY zone, row_num, col_num"
        return self._execute_query(query, fetch='all')
    
    def get_seat_by_id(self, seat_id: int) -> Optional[Dict]:
        query = "SELECT * FROM seats WHERE id = ?"
        return self._execute_query(query, (seat_id,), fetch='one')
    
    def get_seat_by_number(self, seat_number: str) -> Optional[Dict]:
        query = "SELECT * FROM seats WHERE seat_number = ?"
        return self._execute_query(query, (seat_number,), fetch='one')
    
    def update_seat(self, seat_id: int, **kwargs) -> bool:
        allowed_fields = ['seat_number', 'zone', 'row_num', 'col_num', 'is_locked']
        update_fields = []
        update_values = []
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                update_fields.append(f"{key} = ?")
                update_values.append(value)
        
        if not update_fields:
            return False
        
        update_fields.append("updated_at = CURRENT_TIMESTAMP")
        update_values.append(seat_id)
        
        query = f"UPDATE seats SET {', '.join(update_fields)} WHERE id = ?"
        self._execute_query(query, tuple(update_values))
        return True
    
    def delete_seat(self, seat_id: int) -> bool:
        check_query = "SELECT COUNT(*) as count FROM reservations WHERE seat_id = ?"
        result = self._execute_query(check_query, (seat_id,), fetch='one')
        if result and result['count'] > 0:
            raise ValueError("该座位存在预约记录，无法删除")
        
        query = "DELETE FROM seats WHERE id = ?"
        self._execute_query(query, (seat_id,))
        return True
    
    def lock_seat(self, seat_id: int, lock: bool = True) -> bool:
        return self.update_seat(seat_id, is_locked=1 if lock else 0)
    
    def create_reservation(self, seat_id: int, user_name: str, user_contact: str,
                           reservation_date: date, start_time: time, end_time: time,
                           notes: str = None) -> int:
        query = """
            INSERT INTO reservations 
            (seat_id, user_name, user_contact, reservation_date, start_time, end_time, status, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        return self._execute_query(query, (
            seat_id, user_name, user_contact, reservation_date.isoformat(),
            start_time.isoformat(), end_time.isoformat(), RESERVATION_STATES["PENDING"], notes
        ))
    
    def get_reservation_by_id(self, reservation_id: int) -> Optional[Dict]:
        query = """
            SELECT r.*, s.seat_number, s.zone
            FROM reservations r
            JOIN seats s ON r.seat_id = s.id
            WHERE r.id = ?
        """
        return self._execute_query(query, (reservation_id,), fetch='one')
    
    def get_reservations_by_seat(self, seat_id: int, date_val: date = None) -> List[Dict]:
        if date_val:
            query = """
                SELECT * FROM reservations 
                WHERE seat_id = ? AND reservation_date = ?
                ORDER BY start_time
            """
            return self._execute_query(query, (seat_id, date_val.isoformat()), fetch='all')
        else:
            query = """
                SELECT * FROM reservations 
                WHERE seat_id = ?
                ORDER BY reservation_date DESC, start_time
            """
            return self._execute_query(query, (seat_id,), fetch='all')
    
    def get_active_reservations_by_date(self, date_val: date) -> List[Dict]:
        query = """
            SELECT r.*, s.seat_number, s.zone, s.is_locked
            FROM reservations r
            JOIN seats s ON r.seat_id = s.id
            WHERE r.reservation_date = ? 
            AND r.status IN ('pending', 'checked_in')
            ORDER BY r.start_time
        """
        return self._execute_query(query, (date_val.isoformat(),), fetch='all')
    
    def get_all_reservations(self, filters: Dict = None) -> List[Dict]:
        base_query = """
            SELECT r.*, s.seat_number, s.zone
            FROM reservations r
            JOIN seats s ON r.seat_id = s.id
        """
        conditions = []
        params = []
        
        if filters:
            if filters.get('date_from'):
                conditions.append("r.reservation_date >= ?")
                params.append(filters['date_from'])
            if filters.get('date_to'):
                conditions.append("r.reservation_date <= ?")
                params.append(filters['date_to'])
            if filters.get('seat_number'):
                conditions.append("s.seat_number LIKE ?")
                params.append(f"%{filters['seat_number']}%")
            if filters.get('user_name'):
                conditions.append("r.user_name LIKE ?")
                params.append(f"%{filters['user_name']}%")
            if filters.get('status'):
                conditions.append("r.status = ?")
                params.append(filters['status'])
        
        if conditions:
            base_query += " WHERE " + " AND ".join(conditions)
        
        base_query += " ORDER BY r.reservation_date DESC, r.start_time DESC"
        
        return self._execute_query(base_query, tuple(params), fetch='all')
    
    def update_reservation_status(self, reservation_id: int, status: str) -> bool:
        query = """
            UPDATE reservations 
            SET status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """
        self._execute_query(query, (status, reservation_id))
        return True
    
    def checkin_reservation(self, reservation_id: int) -> bool:
        query = """
            UPDATE reservations 
            SET status = ?, checkin_time = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """
        self._execute_query(query, (RESERVATION_STATES["CHECKED_IN"], reservation_id))
        return True
    
    def cancel_reservation(self, reservation_id: int) -> bool:
        return self.update_reservation_status(reservation_id, RESERVATION_STATES["CANCELLED"])
    
    def delete_reservation(self, reservation_id: int) -> bool:
        query = "DELETE FROM reservations WHERE id = ?"
        self._execute_query(query, (reservation_id,))
        return True
    
    def get_today_statistics(self) -> Dict[str, int]:
        today = date.today().isoformat()
        
        total_query = "SELECT COUNT(*) as count FROM reservations WHERE reservation_date = ?"
        total = self._execute_query(total_query, (today,), fetch='one')['count']
        
        checked_in_query = """
            SELECT COUNT(*) as count FROM reservations 
            WHERE reservation_date = ? AND status = 'checked_in'
        """
        checked_in = self._execute_query(checked_in_query, (today,), fetch='one')['count']
        
        timeout_query = """
            SELECT COUNT(*) as count FROM reservations 
            WHERE reservation_date = ? AND status = 'timeout'
        """
        timeout = self._execute_query(timeout_query, (today,), fetch='one')['count']
        
        in_use_query = """
            SELECT COUNT(DISTINCT r.seat_id) as count
            FROM reservations r
            JOIN seats s ON r.seat_id = s.id
            WHERE r.reservation_date = ? 
            AND r.status = 'checked_in'
            AND ? BETWEEN r.start_time AND r.end_time
        """
        current_time = datetime.now().time().isoformat()
        in_use = self._execute_query(in_use_query, (today, current_time), fetch='one')['count']
        
        total_seats_query = "SELECT COUNT(*) as count FROM seats"
        total_seats = self._execute_query(total_seats_query, fetch='one')['count']
        
        locked_query = "SELECT COUNT(*) as count FROM seats WHERE is_locked = 1"
        locked = self._execute_query(locked_query, fetch='one')['count']
        
        return {
            "today_total": total,
            "today_checked_in": checked_in,
            "today_timeout": timeout,
            "current_in_use": in_use,
            "total_seats": total_seats,
            "locked_seats": locked,
        }
    
    def get_popular_seats(self, limit: int = 5) -> List[Dict]:
        query = """
            SELECT s.id, s.seat_number, s.zone, COUNT(r.id) as reservation_count
            FROM seats s
            LEFT JOIN reservations r ON s.id = r.seat_id
            GROUP BY s.id, s.seat_number, s.zone
            ORDER BY reservation_count DESC
            LIMIT ?
        """
        return self._execute_query(query, (limit,), fetch='all')
    
    def get_time_distribution(self, date_val: date = None) -> List[Dict]:
        if date_val is None:
            date_val = date.today()
        
        query = """
            SELECT 
                strftime('%H', start_time) as hour,
                COUNT(*) as count
            FROM reservations
            WHERE reservation_date = ?
            GROUP BY strftime('%H', start_time)
            ORDER BY hour
        """
        return self._execute_query(query, (date_val.isoformat(),), fetch='all')


db_manager = DatabaseManager()
