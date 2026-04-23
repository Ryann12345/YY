from datetime import datetime, date, time, timedelta
from typing import Dict, List, Optional, Tuple

from config.settings import STATES, RESERVATION_STATES, CHECKIN_TIMEOUT_MINUTES
from database.db_manager import db_manager


class SeatService:
    @staticmethod
    def get_seat_current_status(seat_id: int, check_time: datetime = None) -> Tuple[str, Optional[Dict]]:
        if check_time is None:
            check_time = datetime.now()
        
        today = check_time.date()
        current_time = check_time.time()
        
        seat = db_manager.get_seat_by_id(seat_id)
        if not seat:
            return STATES["AVAILABLE"], None
        
        if seat.get('is_locked', 0):
            return STATES["LOCKED"], None
        
        active_reservations = db_manager.get_reservations_by_seat(seat_id, today)
        
        for res in active_reservations:
            if res['status'] == RESERVATION_STATES["CANCELLED"]:
                continue
            if res['status'] == RESERVATION_STATES["TIMEOUT"]:
                continue
            if res['status'] == RESERVATION_STATES["COMPLETED"]:
                continue
            
            start_time = SeatService._parse_time(res['start_time'])
            end_time = SeatService._parse_time(res['end_time'])
            
            if res['status'] == RESERVATION_STATES["CHECKED_IN"]:
                if start_time <= current_time <= end_time:
                    return STATES["IN_USE"], res
                elif current_time > end_time:
                    db_manager.update_reservation_status(res['id'], RESERVATION_STATES["COMPLETED"])
            
            if res['status'] == RESERVATION_STATES["PENDING"]:
                timeout_threshold = (datetime.combine(today, start_time) + 
                                   timedelta(minutes=CHECKIN_TIMEOUT_MINUTES)).time()
                
                if start_time <= current_time <= timeout_threshold:
                    return STATES["RESERVED"], res
                elif current_time > timeout_threshold:
                    db_manager.update_reservation_status(res['id'], RESERVATION_STATES["TIMEOUT"])
                    return STATES["TIMEOUT"], res
                elif current_time < start_time:
                    return STATES["RESERVED"], res
        
        return STATES["AVAILABLE"], None
    
    @staticmethod
    def get_all_seats_with_status(check_time: datetime = None) -> List[Dict]:
        if check_time is None:
            check_time = datetime.now()
        
        seats = db_manager.get_all_seats()
        result = []
        
        for seat in seats:
            status, reservation = SeatService.get_seat_current_status(seat['id'], check_time)
            seat_data = {
                **seat,
                'current_status': status,
                'current_reservation': reservation
            }
            result.append(seat_data)
        
        return result
    
    @staticmethod
    def get_seats_by_zone(check_time: datetime = None) -> Dict[str, List[Dict]]:
        seats = SeatService.get_all_seats_with_status(check_time)
        zones = {}
        
        for seat in seats:
            zone = seat.get('zone', 'A区')
            if zone not in zones:
                zones[zone] = []
            zones[zone].append(seat)
        
        for zone in zones:
            zones[zone].sort(key=lambda x: (x['row_num'], x['col_num']))
        
        return zones
    
    @staticmethod
    def can_reserve_seat(seat_id: int, reservation_date: date, 
                        start_time: time, end_time: time,
                        exclude_reservation_id: int = None) -> Tuple[bool, str]:
        seat = db_manager.get_seat_by_id(seat_id)
        if not seat:
            return False, "座位不存在"
        
        if seat.get('is_locked', 0):
            return False, "该座位已被锁定"
        
        now = datetime.now()
        reservation_dt_start = datetime.combine(reservation_date, start_time)
        reservation_dt_end = datetime.combine(reservation_date, end_time)
        
        if reservation_dt_end <= reservation_dt_start:
            return False, "结束时间必须晚于开始时间"
        
        if reservation_dt_end < now:
            return False, "不能预约过去的时间段"
        
        existing_reservations = db_manager.get_reservations_by_seat(seat_id, reservation_date)
        
        for res in existing_reservations:
            if res['status'] in [RESERVATION_STATES["CANCELLED"], 
                                 RESERVATION_STATES["TIMEOUT"],
                                 RESERVATION_STATES["COMPLETED"]]:
                continue
            
            if exclude_reservation_id and res['id'] == exclude_reservation_id:
                continue
            
            res_start = SeatService._parse_time(res['start_time'])
            res_end = SeatService._parse_time(res['end_time'])
            
            if not (end_time <= res_start or start_time >= res_end):
                existing_user = res.get('user_name', '未知用户')
                existing_time = f"{res_start.strftime('%H:%M')}-{res_end.strftime('%H:%M')}"
                return False, f"该时间段已被 {existing_user} 预约（{existing_time}）"
        
        return True, ""
    
    @staticmethod
    def can_user_reserve(user_name: str, user_contact: str,
                        reservation_date: date, start_time: time, end_time: time,
                        exclude_reservation_id: int = None) -> Tuple[bool, str]:
        all_reservations = db_manager.get_all_reservations({
            'date_from': reservation_date.isoformat(),
            'date_to': reservation_date.isoformat(),
        })
        
        for res in all_reservations:
            if res['status'] in [RESERVATION_STATES["CANCELLED"], 
                                 RESERVATION_STATES["TIMEOUT"],
                                 RESERVATION_STATES["COMPLETED"]]:
                continue
            
            if exclude_reservation_id and res['id'] == exclude_reservation_id:
                continue
            
            if res['user_name'] != user_name:
                continue
            
            res_start = SeatService._parse_time(res['start_time'])
            res_end = SeatService._parse_time(res['end_time'])
            
            if not (end_time <= res_start or start_time >= res_end):
                seat_info = f"座位 {res.get('seat_number', '未知')}"
                existing_time = f"{res_start.strftime('%H:%M')}-{res_end.strftime('%H:%M')}"
                return False, f"您在同一时间段已预约 {seat_info}（{existing_time}）"
        
        return True, ""
    
    @staticmethod
    def checkin_available(reservation_id: int) -> Tuple[bool, str]:
        res = db_manager.get_reservation_by_id(reservation_id)
        if not res:
            return False, "预约记录不存在"
        
        if res['status'] == RESERVATION_STATES["CHECKED_IN"]:
            return False, "您已经签到了"
        
        if res['status'] != RESERVATION_STATES["PENDING"]:
            status_text = ReservationService.get_status_display(res['status'])
            return False, f"该预约已{status_text}，无法签到"
        
        now = datetime.now()
        reservation_date = date.fromisoformat(res['reservation_date'])
        start_time = SeatService._parse_time(res['start_time'])
        
        check_window_start = datetime.combine(reservation_date, start_time)
        check_window_end = check_window_start + timedelta(minutes=CHECKIN_TIMEOUT_MINUTES)
        
        if now < check_window_start:
            time_left = (check_window_start - now).total_seconds() // 60
            return False, f"还未到签到时间，请在预约开始前{int(time_left)}分钟后再试"
        
        if now > check_window_end:
            return False, "签到时间已过，预约已超时"
        
        return True, ""
    
    @staticmethod
    def perform_checkin(reservation_id: int) -> Tuple[bool, str]:
        available, message = SeatService.checkin_available(reservation_id)
        if not available:
            return False, message
        
        success = db_manager.checkin_reservation(reservation_id)
        if success:
            return True, "签到成功"
        return False, "签到失败，请重试"
    
    @staticmethod
    def process_timeouts() -> int:
        now = datetime.now()
        today = now.date()
        
        active_reservations = db_manager.get_active_reservations_by_date(today)
        timeout_count = 0
        
        for res in active_reservations:
            if res['status'] != RESERVATION_STATES["PENDING"]:
                continue
            
            start_time = SeatService._parse_time(res['start_time'])
            timeout_threshold = datetime.combine(today, start_time) + timedelta(minutes=CHECKIN_TIMEOUT_MINUTES)
            
            if now > timeout_threshold:
                db_manager.update_reservation_status(res['id'], RESERVATION_STATES["TIMEOUT"])
                timeout_count += 1
        
        return timeout_count
    
    @staticmethod
    def process_completed() -> int:
        now = datetime.now()
        today = now.date()
        current_time = now.time()
        
        active_reservations = db_manager.get_active_reservations_by_date(today)
        completed_count = 0
        
        for res in active_reservations:
            if res['status'] != RESERVATION_STATES["CHECKED_IN"]:
                continue
            
            end_time = SeatService._parse_time(res['end_time'])
            
            if current_time > end_time:
                db_manager.update_reservation_status(res['id'], RESERVATION_STATES["COMPLETED"])
                completed_count += 1
        
        return completed_count
    
    @staticmethod
    def _parse_time(time_str: str) -> time:
        if isinstance(time_str, time):
            return time_str
        if ':' in time_str:
            parts = time_str.split(':')
            if len(parts) >= 2:
                hour = int(parts[0])
                minute = int(parts[1])
                return time(hour, minute)
        return time(0, 0)


class ReservationService:
    STATUS_DISPLAY = {
        RESERVATION_STATES["PENDING"]: "已预约",
        RESERVATION_STATES["CHECKED_IN"]: "已签到",
        RESERVATION_STATES["COMPLETED"]: "已完成",
        RESERVATION_STATES["TIMEOUT"]: "已超时",
        RESERVATION_STATES["CANCELLED"]: "已取消",
    }
    
    @staticmethod
    def get_status_display(status: str) -> str:
        return ReservationService.STATUS_DISPLAY.get(status, "未知")
    
    @staticmethod
    def create_reservation(seat_id: int, user_name: str, user_contact: str,
                          reservation_date: date, start_time: time, end_time: time,
                          notes: str = None) -> Tuple[bool, str, Optional[int]]:
        user_name = user_name.strip() if user_name else ""
        if not user_name:
            return False, "请输入预约人姓名", None
        
        seat_ok, seat_msg = SeatService.can_reserve_seat(
            seat_id, reservation_date, start_time, end_time
        )
        if not seat_ok:
            return False, seat_msg, None
        
        user_ok, user_msg = SeatService.can_user_reserve(
            user_name, user_contact, reservation_date, start_time, end_time
        )
        if not user_ok:
            return False, user_msg, None
        
        try:
            res_id = db_manager.create_reservation(
                seat_id, user_name, user_contact,
                reservation_date, start_time, end_time, notes
            )
            return True, "预约成功", res_id
        except Exception as e:
            return False, f"预约失败：{str(e)}", None
    
    @staticmethod
    def cancel_reservation(reservation_id: int) -> Tuple[bool, str]:
        res = db_manager.get_reservation_by_id(reservation_id)
        if not res:
            return False, "预约记录不存在"
        
        if res['status'] not in [RESERVATION_STATES["PENDING"], RESERVATION_STATES["CHECKED_IN"]]:
            return False, "该预约无法取消"
        
        success = db_manager.cancel_reservation(reservation_id)
        if success:
            return True, "取消成功"
        return False, "取消失败，请重试"


seat_service = SeatService()
reservation_service = ReservationService()
