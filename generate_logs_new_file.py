#!/usr/bin/env python3
from datetime import datetime, timedelta
import random
import traceback, threading
from threading import Lock
from collections import deque
import time
import os
class MSTLogMaker():
    
    def __init__(self):
        self.menu_name_dict ={
            1 : "펩시콜라",
            2 : "칠성사이다",
            3 : "펩시제로",
            4 : "펩시콜라",
            5 : "칠성사이다",
            6 : "펩시제로"
        }
        self.menu_code_dict ={
            "펩시콜라":"DR43",
            "칠성사이다":"DR44",
            "펩시제로":"DR45"
        }
        self.cup_data ={
            1 : 80,
            2 : 80,
        }
        m = 12
        d = 18
        self.date_lock = Lock()
        self.q_lock = Lock()
        self.file_lock = Lock()
        self.start_date = datetime(2025, m, d, 0, 0, 0)
        self.now_date = self.start_date
        self.now_day = self.now_date.day
        self.run_time = datetime(2025, m, d, 9, 0, 0)
        self.stop_time = datetime(2025, m, d, 17, 0, 0)
        self.change_date = datetime(2025, m, d, 23, 59, 59)

        self.end_date = datetime(2025, 12, 20, 23, 59, 59)


        print(str(self.now_date))
        print(str(self.run_time))
        print(str(self.stop_time))
        # time.sleep(5)
        end_flag = True
        self.base_order = 1
        self.cmd_queue = deque()
        
        
        self.log_path = r"c:\Users\XYZ\Desktop\code\Logger-Auto-Maker\logs"  # 디렉터리만 지정
        date = self.now_date.strftime("%Y-%m-%d")
        self.purchase_count = {
            "11.18" : [1,1,2],
            "11.19" : [2,2,1],
            "11.20" : [1,1,4,1],
            "11.21" : [1,2,1],
            "11.22" : [0],
            "11.23" : [0],
            "11.24" : [1,4,4,2,1,3,4,1,1,1,2,1],
            "11.25" : [2,1,1,1,1,3,2,1],
            "11.26" : [2,5,6],
            "11.27" : [2,1,1,1,4,2,3,1,1,2],
            "11.28" : [1,2,2,3,1,1],
            "11.29" : [0],
            "11.30" : [0],
            "12.01" : [1,4,2,2,1,1,2,4,1,1],
            "12.02" : [1,2,1,1,1,2,3,1,1,1],
            "12.03" : [1,2,2,2,1,1,2,1,1,2,1,2,2],
            "12.04" : [2,2,1,1,1,1,1,1,1,2,4,4],
            "12.05" : [1,2,3,3],
            "12.06" : [0],
            "12.07" : [0],
            "12.08" : [1,2,1,1],
            "12.09" : [1,4,1,2],
            "12.10" : [1,1,2,2,1],
            "12.11" : [1,1,1,1,1],
            "12.12" : [1,1,2,1],
            "12.13" : [0],
            "12.14" : [0],
            "12.15" : [1,2,2,2,1],
            "12.16" : [3,3,3,1,1],
            "12.17" : [1,1,1,2],
            "12.18" : [1,2,2,3],
            "12.19" : [1,2,2,2,2,2],
            "12.20" : [0]
            # 238 + 16 = 254 잔

            # 27, 25, 3, 15, 9, 1, 18
            # -> 에러 발생 -> 3% -> 7잔
        }
        self.day_list = list(self.purchase_count.keys())
        self.sorted_times = self.generate_sorted_times(self.purchase_count)
        self.hb_thread = threading.Thread(target=self.hb_loop, name= "HeartBeat_T")
        self.t_thread = threading.Thread(target=self._timer_loop, name= "Clock_T")
        self.q_thread = threading.Thread(target=self.q_loop, name= "Queue_T")
        self.file = None
        self.second_cnt = 0
        self.stop_flag = True

        self.total_cnt = self.cal(self.purchase_count)
        print(self.total_cnt)
        self.start_thread()

    def cal(self, purchase_dict: dict):
        total_cnt = 0
        for day, li in purchase_dict.items():
            for cnt in li:
                total_cnt += cnt
        return total_cnt

    def start_thread(self):
        try:
            print(f"Thread Starting")
            outfile = os.path.join(self.log_path, f"MST_barisbrew_{self.now_date.strftime('%Y-%m-%d')}.txt")
            self.file = outfile
            with self.file_lock:
                with open(outfile, "a",encoding='utf-8' ) as file:
                    ms = random.randint(0, 999)
                    timestamp = self.now_date.strftime("%Y-%m-%d %H:%M:%S") + f",{ms:03d}"
                    file.write(f"{timestamp} [library.logger.Logger|INFO] Start New Day\n")
                    file.write(f'\n')
            
            self.q_thread.start()
            self.t_thread.start()
            self.hb_thread.start()

        except Exception as error :
            print(f"Thread Start : {traceback.format_exc()} , {error}")

    def stop_thread(self):
        try:
            self.stop_flag = False
            # self.t_thread.join()
            self.hb_thread.join()
            self.q_thread.join()
        except Exception as error :
            print(f"Thread STop : {traceback.format_exc()} , {error}")

    def check_queue(self):
        ## Cmd queue -> {cmd : num}
        try:
            if len(self.cmd_queue) != 0:
                input = self.cmd_queue.popleft()                
                cmd = input.keys()
                data = input.values()
                print(f' Queue Check : {cmd}')
                print(f' Queue Check Data : {data}')
                with self.date_lock:
                    with self.file_lock:
                        ms = random.randint(0, 999)
                        timestamp = self.now_date.strftime("%Y-%m-%d %H:%M:%S") + f",{ms:03d}"
                        with open(self.file, "a",encoding='utf-8' ) as file:
                            if 'RUN' in cmd:
                                file.write(f'{timestamp} ### add_interface_queue size : 1\n')
                                file.write(f'\n{timestamp} TO Interface send data {'{'}"seq": seq, "cmd": "EVENT", "opt": {'{'}"id": "FINISHED", "value": "RUN"{'}'}{'}'}\n\n')
                                self.now_date+=timedelta(seconds=1)
                                timestamp = self.now_date.strftime("%Y-%m-%d %H:%M:%S") + f",{ms:03d}"
                                file.write(f'{timestamp} ### add_interface_queue size : 0\n')
                                
                            elif 'STOP' in cmd:
                                file.write(f'{timestamp} ### add_interface_queue size : 1\n')
                                file.write(f'\n{timestamp} TO Interface send data {'{'}"seq": seq, "cmd": "EVENT", "opt": {'{'}"id": "FINISHED", "value": "STOP"{'}'}{'}'}\n\n')
                                self.now_date+=timedelta(seconds=1)
                                timestamp = self.now_date.strftime("%Y-%m-%d %H:%M:%S") + f",{ms:03d}"
                                file.write(f'{timestamp} ### add_interface_queue size : 0\n')
                                
                            elif 'ORDER' in cmd:
                                order_data = input['ORDER']
                                o_time, cnt = order_data
                                for cnt in range(1,cnt+1):
                                    self.make_process_order(f=file,timestamp=self.now_date, order_cnt= cnt,base_order=self.base_order)
                                    self.base_order+=1

                            elif cmd == 'FILL':
                                file.write(f'{timestamp} ### add_interface_queue size : 1\n')
                                file.write(f'{timestamp} ### Fill Cup All Channel! ###\n')
                                self.now_date+=timedelta(seconds=1)
                                timestamp = self.now_date.strftime("%Y-%m-%d %H:%M:%S") + f",{ms:03d}"
                                file.write(f'{timestamp} ### add_interface_queue size : 0\n')
                            
        except Exception as error:
            print(f"error : {error}")
            print(f"Check Queue : {traceback.format_exc()}, {error}")
    def q_loop(self):
        while True:
            if not self.stop_flag:
                break 
            self.check_queue()
            time.sleep(0.00000001)

    def make_heartbeat(self):
        ## 5s 마다 호출
        day = 0
        try:
            # print("Making HB")
            with self.date_lock:
                outfile = os.path.join(self.log_path, f"MST_barisbrew_{self.now_date.strftime('%Y-%m-%d')}.txt")

                with self.file_lock:
                    with open(outfile, "a",encoding='utf-8' ) as file:
                        ms = random.randint(0, 999)
                        timestamp = self.now_date.strftime("%Y-%m-%d %H:%M:%S") + f",{ms:03d}"
                        file.write(f"{timestamp} [library.logger.Logger|INFO] get_manufacture_data json_data={'{'}'code': 200, 'payload': []{'}'}")
                        file.write(f'\n')
            # print("END")
        except Exception as error:
            print(f"error : {error}")
            print(traceback.format_exc())

    def hb_loop(self):
       while True:
            if not self.stop_flag:
                break 
            if self.second_cnt >= 5 :
                self.second_cnt = 0
                self.make_heartbeat()
            time.sleep(0.00000001)


    def update_time(self, date: datetime):
        self.start_date = self.start_date.replace(day=date.day, month=date.month)
        
        if(self.run_time.month != date.month):
            self.fill_cup()
        if self.cup_data[1] <= 1 or self.cup_data[2] <= 1:
            self.fill_cup()
                    
    
        self.run_time = self.run_time.replace(day=date.day, month=date.month)
        
        self.stop_time = self.stop_time.replace(day=date.day, month=date.month)

        self.now_day = date.day
        self.base_order = 1
    
        if date.day == self.end_date.day and date.month == self.end_date.month :
            self.stop_thread()


   
    def _timer(self):
        try:
            # Recent_order queue 는 Deque()
            day_key = str(self.now_date.month) + '.' +str(self.now_date.day)
            recent_order_q = self.sorted_times[day_key]
            # order_diff = self.now_date - recent_order_time
            run_diff = self.now_date - self.run_time
            stop_diff = self.now_date - self.stop_time
            
            if recent_order_q :
                recent_order_time, order_cnt = recent_order_q[0]
                if order_cnt != 0:  # 비어있지 않을 때만 처리
                    # print(f"Time : {recent_order_time}")
                    
                    order_diff = self.now_date - recent_order_time
                    if order_diff.total_seconds() <= 1.0 and order_diff.total_seconds() > 0.0:
                        print("Has Order")
                        # 주문 처리
                        self.sorted_times[day_key].popleft()
                        print(f'Order List Left {len(self.sorted_times[day_key])}')
                        self.cmd_queue.append({"ORDER": (recent_order_time, order_cnt)})
                        self.now_date +=timedelta(seconds=1.0)

            if run_diff.total_seconds() <= 1.0 and run_diff.total_seconds() > 0.0:
                print('Queue Run')
                self.cmd_queue.append({"RUN": 0})
                print(f"Queue Left Length {len(self.cmd_queue)}")
                self.now_date+=timedelta(seconds=1)

            if stop_diff.total_seconds()  <= 1.0 and stop_diff.total_seconds()> 0.0 :
                print('Queue Stop')
                self.cmd_queue.append({"STOP": 0})
                print(f"Queue Left Length {len(self.cmd_queue)}")
                self.now_date+=timedelta(seconds=1)
                
            # 날짜 증가 처리
            with self.date_lock:
                self.now_date += timedelta(seconds=1)
                self.second_cnt+=1
                if self.now_day != self.now_date.day:
                    print(f'Date Changed {self.now_date.month}.{self.now_date.day}\n')
                    self.update_time(self.now_date)
                    outfile = os.path.join(self.log_path, f"MST_barisbrew_{self.now_date.strftime('%Y-%m-%d')}.txt")
                    self.file = outfile
                    with self.file_lock:
                        with open(outfile, "a",encoding='utf-8' ) as file:
                            ms = random.randint(0, 999)
                            timestamp = self.now_date.strftime("%Y-%m-%d %H:%M:%S") + f",{ms:03d}"
                            file.write(f"{timestamp} [library.logger.Logger|INFO] Start New Day\n")
                            file.write(f'\n')

        except Exception as error:
            print(f"error : {error}")
            print(traceback.format_exc())

    def _timer_loop(self):
        while True:
            if not self.stop_flag:
                break 
            self._timer()
            time.sleep(0.00000001)
    def generate_sorted_times(self, purchase_count):
        result = {}
        m_cnt = 0
        for day_str, orders in purchase_count.items():
            
            time_q = deque()
            times = []
            m, d = day_str.split(".")
            print(day_str, m, d)
            month = int(m)
            day = int(d)
            
            # continue
            for order in orders:
                # random.seed(datetime.now().second)
                hour = random.randint(9, 16)
                minute = random.randint(0, 59)
                seconds = random.randint(0, 59)

                # datetime 객체 생성 (연도는 필요에 맞게 지정)
                dt = datetime(2025, month, day, hour, minute, seconds)

                times.append((dt, order))

            # datetime 객체 기준 정렬
            times.sort(key=lambda x: x[0])
            if 0 in orders:
                times = []
            for t in times:
                print(f"Day : {t}, order_cnt : {len(times)}")
                time_q.append(t)
            
            result[day_str] = time_q

            # 11.18 -> 18일 주문 시각 Deque

        return result
    
    def fill_cup(self):
        self.cup_data[1] = 100
        self.cup_data[2] = 100
        # Count에 따른 구매 시간 랜덤 생성
        # 1 -> HH:MM:SS
        # 2 -> HH:MM:SS 

    # def make_loop(self):
    #     self.fill_flag = False
    #     try:
    #         while(True):
    #             base_order= 1
    #             order_str = f"{base_order:04d}" + "25322"
    #             log_prefix = "[library.logger.Logger|INFO]"
    #             date = str(self.start_1.date())
    #             outfile = f'c:\\Users\\XYZ\\Desktop\\code\\BXMST_log\\MST_barisbrew_{date}.txt'
    #             with open(outfile, "w+", encoding="utf-8") as f:
    #                     if self.start_1 == datetime(2025, 12, 20, 0, 0, 0):
    #                         break
    #                     else:
    #                         if(self.start_1 >= datetime(2025,12,1,8,0,0) and self.start_1 >= datetime(2025,12,1,8,0,0) and not self.fill_flag ):
    #                             f.write(f'{self.start_1} ### add_interface_queue size : 1\n')
    #                             f.write(f'{self.start_1} ### Fill Cup All Channel! ###\n')
    #                             self.fill_cup()
    #                             self.fill_flag = True
                            
    #                         dt = self.start_1
    #                         while dt <= self.end_1:
    #                             ms = random.randint(0, 999)
    #                             timestamp = dt.strftime("%Y-%m-%d %H:%M:%S") + f",{ms:03d}"
    #                             f.write(f"{timestamp} [library.logger.Logger|INFO] get_manufacture_data json_data={'{'}'code': 200, 'payload': []{'}'}")
    #                             f.write(f'\n')
    #                             dt += self.step
    #                         dt +=timedelta(seconds=3)
    #                         f.write(f'{timestamp} ### add_interface_queue size : 1\n')
    #                         seq = "BXMST" + str(dt.strftime("%Y%m%d%H%M%S"))
    #                         ## 운영 시작
    #                         dt = self.start_2

    #                         if dt.day in self.day_list:
    #                             order_data = self.sorted_times[dt.day]
    #                             print(f"{order_data}")
    #                             if order_data is not None:
    #                                 for order_time, order_cnt in order_data:
    #                                     self.make_process_order(log_prefix, order_time, f, order_cnt, base_order)

    #                         while dt <= self.end_2:
    #                             ms = random.randint(0, 999)
    #                             timestamp = dt.strftime("%Y-%m-%d %H:%M:%S") + f",{ms:03d}"
    #                             f.write(f"{timestamp} [library.logger.Logger|INFO] get_manufacture_data json_data={'{'}'code': 200, 'payload': []{'}'}")
    #                             f.write(f'\n')
    #                             dt += self.step
    #                         dt +=timedelta(seconds=3)
    #                         f.write(f'{timestamp} ### add_interface_queue size : 1\n')
    #                         seq = "BXMST" + str(dt.strftime("%Y%m%d%H%M%S"))
    #                         ## 운영 종료
    #                         f.write(f'\n{timestamp} TO Interface send data {'{'}"seq": seq, "cmd": "EVENT", "opt": {'{'}"id": "FINISHED", "value": "STOP"{'}'}{'}'}\n\n')
    #                         f.write(f'{timestamp} ### add_interface_queue size : 0\n')
    #                         self.start_1 +=self.d_step
    #                         self.start_2 +=self.d_step
    #                         self.end_1 +=self.d_step
    #                         self.end_2 +=self.d_step
    #                     print(f"Wrote {outfile}")

    # except Exception as error:
    #     print(f"{type(error)}, Error : {error}, {traceback.format_exc()}")

    def make_process_order(self, timestamp:datetime, f, order_cnt:int, base_order):
        """
        주문 처리 로그 생성 함수
        Args:
            timestamp (datetime): 주문 시작 시간
            f (file object): 로그 파일 객체
            order_cnt (int): 주문 수량
        """
        
        log_prefix = "[library.logger.Logger|INFO]"
        order_str = f"{base_order:04d}" + "253"+f"{(timestamp.day)}"
        order_start = timestamp
        print(f"Order Start : {timestamp}, Count : {order_cnt}")
        ms = random
        for num in range(order_cnt):
            ms = random.randint(0, 999)
            str_ms = "." + str(f"{ms:03d}")
#           timestamp = dt.strftime("%Y-%m-%d %H:%M:%S") + f",{ms:03d}"
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} Processing request from waiting queue: <library.network.ProtocolData.RequestData object at 0x7cbea431f490>\n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} VISION add_order_board {order_str},{num},{order_cnt}\n")
            f.write(f"[1] ReadyState Start\n") 
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} ========================================\n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} [1] ReadyState Start \n")
            menu_idx = random.randint(1,3)
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} [1] ReadyState context.extra={{'order_no': '{order_str[:7]}-{order_str[7:]}', 'menu_name': {self.menu_name_dict[menu_idx]}, 'opt_name': 'ICED', 'message_1st': '오늘 하루는', 'message_2nd': '여유있게 보내볼까요?', 'delivery': 1, 'language': 'KO'}}\n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix}  ### add_interface_queue size : 1\n")
            ms = random.randint(0, 999)
            str_ms = "." + str(f"{ms:03d}")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} use_brewing COFFEE_BREWING number 7, {order_str[:3]}{order_str[3:]}\n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} [1] (7) ReadyState End Select Port \n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} [1] ReadyState Start \n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} [2] (7) StartState Cup Dispenser Start\n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} [2] (7) StartState CUP Stock {[self.cup_data[1], self.cup_data[2], 0]}\n")
            timestamp +=timedelta(microseconds=100)
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix}  TO Interface send data {{'seq': '{order_start}', 'cmd': 'EVENT', 'opt': {{'id': 'PROGRESS', 'value': {{'num': '{order_str}', 'value': 'PRODUCT_STARTED'}}}}}}\n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} [2] (7) StartState DISPENSE_CUP : index :{num%2}, 0\n")
            
            # 컵 재고 차감
            self.cup_data[(num%2)+1]-=1
            ms = random.randint(0, 999)
            str_ms = "." + str(f"{ms:03d}")
            timestamp +=timedelta(seconds=3)
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} [2] (7) StartState MOVE_ICE_DISPENSER ice_dispenser index {num%2}\n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} [2] (7) StartState EXTRACT ICE Request Data seq_no : {order_start}\n")
            ms = random.randint(0, 999)
            str_ms = "." + str(f"{ms:03d}")
            timestamp +=timedelta(seconds=4)
            
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} =**** StartSoftDrinkState\n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} =****** HOLD Soft soft_drink_channel : {menu_idx + 3}\n")
            timestamp +=timedelta(seconds=13)
            ms = random.randint(0, 999)
            str_ms = "." + str(f"{ms:03d}")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} =****** HOLD Soft Drink : 0\n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} =****** LandingState\n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} =******* VISION vision_state: True \n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} =******* VISION Service Request : {order_str[:7]}-{order_str[7:]}, 1, 9\n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} =******* VISION INDEX: {num%3 +1} \n")
            timestamp +=timedelta(seconds=1)
            ms = random.randint(0, 999)
            str_ms = "." + str(f"{ms:03d}")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} =****** lid_dispenser_action\n")
            timestamp +=timedelta(seconds=2)
            ms = random.randint(0, 999)
            str_ms = "." + str(f"{ms:03d}")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} =******* HOME : 0 \n")
            timestamp +=timedelta(seconds=23)
            ms = random.randint(0, 999)
            str_ms = "." + str(f"{ms:03d}")   
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} =****** CLOSE_CUP : 0\n")
            timestamp +=timedelta(seconds=1)
            ms = random.randint(0, 999)
            str_ms = "." + str(f"{ms:03d}")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} =******* HOME : 0 \n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix}  TO Interface send data {{'seq': '{order_start}', 'cmd': 'EVENT', 'opt': {{'id': 'PROGRESS', 'value': {{'num': '{order_str}', 'value': 'PRODUCT_ENDED'}}}}}}\n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix}  ### ack_interface_queue size : 0\n")
            # f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")} {log_prefix} handle_service Request {{'seq':'BXMST-{order_str}','cmd':'ORDER','opt':{{'order_no':'{order_str}','branch_id':'BXMST','seat_no':'','customer_id':'','nickname':'K{base_order:03d}','timestamp.strftime("%Y-%m-%d %H:%M:%S")':'{order_start.strftime('%Y%m%d%H%M%S')}','order_qty':1,'top_priority':'','use_lid':1,'menu':{{'1':{{'menu_type':'DRINK','menu_id':{self.menu_code_dict[self.menu_name_dict[menu_idx]]},'opt':'HC02','set_tf':'FALSE','add':{{'shot':'','ice':'','bean':'','syr':''}},'extra':{{'order_no':'{order_str[:7]}-{order_str[7:]}','menu_name':'{self.menu_name_dict[menu_idx]}','opt_name':'ICED','message_1st':'오늘은 어제보다','message_2nd':'더 행복한 하루로!','delivery':1,'language':'KO'}}}}}}}}}}\n")
            ms = random.randint(0, 999)
            str_ms = "." + str(f"{ms:03d}")
            f.write(
                f"{timestamp.strftime('%Y-%m-%d %H:%M:%S'+ str_ms)} {log_prefix} handle_service Request "
                f"{{'seq':'BXMST-{order_str}','cmd':'ORDER','opt':{{"
                f"'order_no':'{order_str}','branch_id':'BXMST','seat_no':'','customer_id':'',"
                f"'nickname':'K{base_order:03d}',"
                f"'timestamp':'{order_start.strftime('%Y%m%d%H%M%S')+ str_ms}',"
                f"'order_qty':1,'top_priority':'','use_lid':1,"
                f"'menu':{{'1':{{'menu_type':'DRINK','menu_id':{self.menu_code_dict[self.menu_name_dict[menu_idx]]},"
                f"'opt':'HC02','set_tf':'FALSE','add':{{'shot':'','ice':'','bean':'','syr':''}},"
                f"'extra':{{'order_no':'{order_str[:7]}-{order_str[7:]}','menu_name':'{self.menu_name_dict[menu_idx]}',"
                f"'opt_name':'ICED','message_1st':'오늘은 어제보다','message_2nd':'더 행복한 하루로!',"
                f"'delivery':1,'language':'KO'}}}}}}}}}}\n"
            )
            ms = random.randint(0, 999)
            str_ms = "." + str(f"{ms:03d}")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} get_system_node_status response.node_status='STANDBY', response.component=[message.msg.ComponentStatus(status='STANDBY', stock=0, status_code=0)] \n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} insert_order_data set order_no {order_str}\n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix}  ### add_interface_queue size : 1\n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix}  TO Interface send data {{'seq': 'BXMST-{order_str}', 'cmd': 'ORDER', 'opt': {{'opt': 'SUCCESS', 'value': 50}}, 'err': {{'dev': '', 'num': '', 'code': '', 'msg': ''}}}}\n")
            timestamp +=timedelta(seconds=1)
            ms = random.randint(0, 999)
            str_ms = "." + str(f"{ms:03d}")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} =******* PLACE_ORDER : 0 \n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} [6] (7) ServedState Start\n")
            timestamp +=timedelta(seconds=1)
            ms = random.randint(0, 999)
            str_ms = "." + str(f"{ms:03d}")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} [6] (7) ServedState HOME RAIL : 0 \n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} [6] (7) ServedState End \n")
            f.write(f"{timestamp.strftime("%Y-%m-%d %H:%M:%S")+ str_ms} {log_prefix} BXMST-{order_str} Status : FINISHED, Code : 4]\n")
            f.write('\n')
            base_order += 1

#################### 빈 로그 생성 #####################


#################### 빈 로그 생성 #####################


def main():
    maker = MSTLogMaker()

if __name__ == '__main__':
    main()
