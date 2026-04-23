import random
from datetime import datetime, date, time, timedelta
from typing import List, Dict

from database.db_manager import db_manager
from config.settings import RESERVATION_STATES
from services.seat_service import seat_service, reservation_service


class SampleDataGenerator:
    ZONES = ["A区", "B区", "C区"]
    
    NAMES = [
        "张三", "李四", "王五", "赵六", "陈七", "周八", "吴九", "郑十",
        "孙明", "钱华", "林小燕", "黄志强", "何伟", "高敏", "马超", "朱婷",
        "郭靖", "黄蓉", "杨过", "小龙女", "张无忌", "赵敏", "周芷若", "萧峰",
        "段誉", "虚竹", "王语嫣", "令狐冲", "任盈盈", "岳不群", "林平之"
    ]
    
    @classmethod
    def generate_all(cls):
        cls._clear_all_without_foreign_key()
        
        seat_ids = cls._generate_seats()
        cls._generate_reservations(seat_ids)
        
        seat_service.process_timeouts()
        seat_service.process_completed()
    
    @classmethod
    def _clear_all_without_foreign_key(cls):
        conn = db_manager._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM reservations")
        cursor.execute("DELETE FROM seats")
        
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='reservations'")
        cursor.execute("DELETE FROM sqlite_sequence WHERE name='seats'")
        
        conn.commit()
    
    @classmethod
    def clear_all(cls):
        cls._clear_all_without_foreign_key()
    
    @classmethod
    def _generate_seats(cls) -> List[int]:
        seat_ids = []
        
        seat_configs = [
            {"zone": "A区", "rows": 4, "cols": 5, "prefix": "A"},
            {"zone": "B区", "rows": 4, "cols": 5, "prefix": "B"},
            {"zone": "C区", "rows": 3, "cols": 4, "prefix": "C"},
        ]
        
        for config in seat_configs:
            zone = config["zone"]
            prefix = config["prefix"]
            
            for row in range(1, config["rows"] + 1):
                for col in range(1, config["cols"] + 1):
                    seat_number = f"{prefix}-{row:02d}{col:01d}"
                    
                    try:
                        seat_id = db_manager.create_seat(
                            seat_number=seat_number,
                            zone=zone,
                            row_num=row,
                            col_num=col
                        )
                        seat_ids.append(seat_id)
                    except Exception as e:
                        print(f"创建座位失败: {seat_number}, {e}")
                        continue
        
        locked_index = random.randint(0, len(seat_ids) - 1) if seat_ids else -1
        if locked_index >= 0:
            db_manager.lock_seat(seat_ids[locked_index], True)
        
        return seat_ids
    
    @classmethod
    def _generate_reservations(cls, seat_ids: List[int]):
        if not seat_ids:
            return
        
        today = date.today()
        yesterday = today - timedelta(days=1)
        tomorrow = today + timedelta(days=1)
        
        time_slots = [
            (time(8, 0), time(10, 0)),
            (time(9, 0), time(11, 0)),
            (time(10, 0), time(12, 0)),
            (time(13, 0), time(15, 0)),
            (time(14, 0), time(16, 0)),
            (time(15, 0), time(17, 0)),
            (time(16, 0), time(18, 0)),
            (time(18, 0), time(20, 0)),
            (time(19, 0), time(21, 0)),
            (time(20, 0), time(22, 0)),
        ]
        
        used_combinations = set()
        
        yesterday_count = random.randint(5, 10)
        for _ in range(yesterday_count):
            seat_id = random.choice(seat_ids)
            start_t, end_t = random.choice(time_slots)
            
            key = (yesterday, seat_id, start_t, end_t)
            if key in used_combinations:
                continue
            used_combinations.add(key)
            
            name = random.choice(cls.NAMES)
            contact = cls._generate_contact()
            
            rand = random.random()
            if rand < 0.7:
                status = RESERVATION_STATES["COMPLETED"]
                checkin_time = datetime.combine(yesterday, start_t) + timedelta(minutes=random.randint(-5, 15))
            elif rand < 0.85:
                status = RESERVATION_STATES["CHECKED_IN"]
                checkin_time = datetime.combine(yesterday, start_t) + timedelta(minutes=random.randint(-5, 10))
            else:
                status = RESERVATION_STATES["TIMEOUT"]
                checkin_time = None
            
            try:
                res_id = db_manager.create_reservation(
                    seat_id=seat_id,
                    user_name=name,
                    user_contact=contact,
                    reservation_date=yesterday,
                    start_time=start_t,
                    end_time=end_t,
                    notes=""
                )
                db_manager.update_reservation_status(res_id, status)
                if checkin_time:
                    db_manager.checkin_reservation(res_id)
            except Exception as e:
                continue
        
        now = datetime.now()
        today_count = random.randint(8, 15)
        
        for _ in range(today_count):
            seat_id = random.choice(seat_ids)
            start_t, end_t = random.choice(time_slots)
            
            start_dt = datetime.combine(today, start_t)
            end_dt = datetime.combine(today, end_t)
            
            key = (today, seat_id, start_t, end_t)
            if key in used_combinations:
                continue
            used_combinations.add(key)
            
            name = random.choice(cls.NAMES)
            contact = cls._generate_contact()
            
            try:
                res_id = db_manager.create_reservation(
                    seat_id=seat_id,
                    user_name=name,
                    user_contact=contact,
                    reservation_date=today,
                    start_time=start_t,
                    end_time=end_t,
                    notes=""
                )
                
                if now >= start_dt + timedelta(minutes=20):
                    rand = random.random()
                    if rand < 0.7:
                        db_manager.checkin_reservation(res_id)
                        if now > end_dt:
                            db_manager.update_reservation_status(res_id, RESERVATION_STATES["COMPLETED"])
                    else:
                        db_manager.update_reservation_status(res_id, RESERVATION_STATES["TIMEOUT"])
                elif now >= start_dt:
                    rand = random.random()
                    if rand < 0.5:
                        db_manager.checkin_reservation(res_id)
                
            except Exception as e:
                continue
        
        tomorrow_count = random.randint(3, 8)
        for _ in range(tomorrow_count):
            seat_id = random.choice(seat_ids)
            start_t, end_t = random.choice(time_slots)
            
            key = (tomorrow, seat_id, start_t, end_t)
            if key in used_combinations:
                continue
            used_combinations.add(key)
            
            name = random.choice(cls.NAMES)
            contact = cls._generate_contact()
            
            try:
                db_manager.create_reservation(
                    seat_id=seat_id,
                    user_name=name,
                    user_contact=contact,
                    reservation_date=tomorrow,
                    start_time=start_t,
                    end_time=end_t,
                    notes=""
                )
            except Exception as e:
                continue
    
    @classmethod
    def _generate_contact(cls) -> str:
        if random.random() < 0.8:
            prefixes = ["138", "139", "150", "151", "152", "186", "187", "188", "135", "136"]
            prefix = random.choice(prefixes)
            suffix = random.randint(10000000, 99999999)
            return f"{prefix}{suffix}"
        else:
            return f"2024{random.randint(10000, 99999)}"
