# -*- coding: utf-8 -*-

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import json
import os
import math
from datetime import datetime

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(APP_DIR, "lifepilot_data.json")

# 自訂粉黃配色，不使用櫻花元素
PINK = "#F7C9DA"
DEEP_PINK = "#D95F91"
LIGHT_PINK = "#FFF1F6"
YELLOW = "#FFE79A"
DEEP_YELLOW = "#C69B2D"
CREAM = "#FFFAE9"
TEXT = "#38232D"  # 深色文字，提高對比
WHITE = "#FFFFFF"
SOFT_PINK = "#FCE3EC"


def default_data():
    return {
        "schedule": [],
        "todos": [],
        "meals": {
            "早餐": ["蛋餅", "吐司", "飯糰", "優格", "三明治"],
            "午餐": ["便當", "滷肉飯", "拉麵", "水餃", "義大利麵"],
            "晚餐": ["火鍋", "咖哩飯", "炒飯", "壽司", "健康餐"]
        }
    }


def load_data():
    if not os.path.exists(DATA_FILE):
        return default_data()
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            saved = json.load(file)
        base = default_data()
        if isinstance(saved, dict):
            base["schedule"] = saved.get("schedule", [])
            base["todos"] = saved.get("todos", [])
            saved_meals = saved.get("meals", {})
            for meal_type in ("早餐", "午餐", "晚餐"):
                if isinstance(saved_meals.get(meal_type), list):
                    base["meals"][meal_type] = saved_meals[meal_type]
        return base
    except (json.JSONDecodeError, OSError):
        messagebox.showwarning(
            "資料讀取提醒",
            "無法讀取原本的資料檔，已載入預設資料。原始檔案未被刪除。"
        )
        return default_data()


def save_data():
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
    except OSError as error:
        messagebox.showerror("儲存失敗", f"資料無法儲存：\n{error}")


data = load_data()


class LifePilot(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("LifePilot ✦ 生活領航員")
        self.geometry("1000x720")
        self.minsize(850, 620)
        self.configure(fg_color=LIGHT_PINK)

        header = ctk.CTkFrame(self, fg_color=PINK, corner_radius=20)
        header.pack(fill="x", padx=18, pady=(18, 10))

        ctk.CTkLabel(
            header,
            text="✦ LifePilot ♡ 生活領航員 ✦",
            font=("Microsoft JhengHei UI", 26, "bold"),
            text_color=DEEP_PINK
        ).pack(pady=(12, 2))

        ctk.CTkLabel(
            header,
            text="Schedule  •  To-Do  •  Meal Roulette  •  Yes / No",
            font=("Microsoft JhengHei UI", 15),
            text_color=TEXT
        ).pack(pady=(0, 12))

        # blue 是 CustomTkinter 內建主題；介面實際顏色由下方自訂色碼控制
        self.tabs = ctk.CTkTabview(
            self,
            fg_color=CREAM,
            segmented_button_selected_color=DEEP_PINK,
            segmented_button_selected_hover_color="#C94D80",
            segmented_button_unselected_color=YELLOW,
            segmented_button_unselected_hover_color="#F5D879",
            text_color=TEXT
        )
        self.tabs.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        self.schedule_tab = self.tabs.add("📅 Schedule")
        self.todo_tab = self.tabs.add("♡ To-Do")
        self.meal_tab = self.tabs.add("🍴 餐點轉盤")
        self.coin_tab = self.tabs.add("✦ Yes / No")

        self.wheel_rotation = 0
        self.wheel_spinning = False
        self.coin_animating = False
        self.build_schedule()
        self.build_todo()
        self.build_meal()
        self.build_coin()

    def make_label(self, parent, text, size=18, color=TEXT, bold=False):
        return ctk.CTkLabel(
            parent,
            text=text,
            font=("Microsoft JhengHei UI", size, "bold" if bold else "normal"),
            text_color=color
        )

    # ---------------- Schedule ----------------
    def build_schedule(self):
        tab = self.schedule_tab
        self.make_label(tab, "我的每日行程 ✦", 20, DEEP_PINK, True).pack(pady=(12, 8))

        form = ctk.CTkFrame(tab, fg_color=LIGHT_PINK, corner_radius=15)
        form.pack(fill="x", padx=12, pady=8)

        self.s_date = ctk.CTkEntry(form, placeholder_text="日期 YYYY-MM-DD",
                                   width=150, fg_color=WHITE, text_color=TEXT, placeholder_text_color="#65515A", font=("Microsoft JhengHei UI", 16))
        self.s_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.s_date.grid(row=0, column=0, padx=7, pady=10)

        self.s_time = ctk.CTkEntry(form, placeholder_text="時間 HH:MM",
                                   width=120, fg_color=WHITE, text_color=TEXT, placeholder_text_color="#65515A", font=("Microsoft JhengHei UI", 16))
        self.s_time.grid(row=0, column=1, padx=7, pady=10)

        self.s_title = ctk.CTkEntry(form, placeholder_text="行程內容（例如：午餐、上課、讀書）",
                                    width=300, fg_color=WHITE, text_color=TEXT, placeholder_text_color="#65515A", font=("Microsoft JhengHei UI", 16))
        self.s_title.grid(row=0, column=2, padx=7, pady=10)

        ctk.CTkButton(
            form, text="＋ 新增行程",
            fg_color=DEEP_PINK, hover_color="#C94D80",
            command=self.add_schedule
        ).grid(row=0, column=3, padx=7, pady=10)

        self.schedule_list = ctk.CTkScrollableFrame(tab, fg_color=WHITE, corner_radius=15)
        self.schedule_list.pack(fill="both", expand=True, padx=12, pady=(5, 10))
        self.refresh_schedule()

        ctk.CTkButton(
            tab, text="♡ 檢查今天的用餐安排",
            fg_color=DEEP_YELLOW, hover_color="#B88C20", text_color=TEXT,
            command=self.meal_check
        ).pack(pady=(0, 12))

    def add_schedule(self):
        date = self.s_date.get().strip()
        time = self.s_time.get().strip()
        title = self.s_title.get().strip()

        if not date or not time or not title:
            messagebox.showwarning("資料不完整", "請填寫日期、時間和行程內容喔！")
            return

        try:
            datetime.strptime(date, "%Y-%m-%d")
            datetime.strptime(time, "%H:%M")
        except ValueError:
            messagebox.showwarning("格式提醒", "日期請用 YYYY-MM-DD，時間請用 HH:MM。")
            return

        data["schedule"].append({"date": date, "time": time, "title": title})
        data["schedule"].sort(key=lambda item: (item["date"], item["time"]))
        save_data()
        self.s_title.delete(0, "end")
        self.refresh_schedule()

    def refresh_schedule(self):
        for widget in self.schedule_list.winfo_children():
            widget.destroy()

        if not data["schedule"]:
            self.make_label(
                self.schedule_list, "還沒有行程，新增一筆開始規劃吧！ ♡"
            ).pack(pady=18)
            return

        for index, item in enumerate(data["schedule"]):
            row_color = LIGHT_PINK if index % 2 == 0 else CREAM
            row = ctk.CTkFrame(self.schedule_list, fg_color=row_color, corner_radius=10)
            row.pack(fill="x", padx=5, pady=4)

            self.make_label(
                row, f"{item['date']}  {item['time']}  ✦  {item['title']}", 14
            ).pack(side="left", padx=12, pady=10)

            ctk.CTkButton(
                row, text="刪除", width=60,
                fg_color="#E89AB8", hover_color=DEEP_PINK,
                command=lambda i=index: self.delete_schedule(i)
            ).pack(side="right", padx=8, pady=6)

    def delete_schedule(self, index):
        del data["schedule"][index]
        save_data()
        self.refresh_schedule()

    def meal_check(self):
        today = datetime.now().strftime("%Y-%m-%d")
        today_items = [item for item in data["schedule"] if item["date"] == today]

        # 若行程名稱有早餐/午餐/晚餐字樣，詢問該餐；若沒有，則逐餐檢查
        found_meals = []
        for meal in ("早餐", "午餐", "晚餐"):
            if any(meal in item["title"] for item in today_items):
                found_meals.append(meal)

        if not found_meals:
            found_meals = ["早餐", "午餐", "晚餐"]

        for meal in found_meals:
            answer = messagebox.askyesno(
                "♡ 飲食小提醒",
                f"來看看今天的「{meal}」！\n\n你知道要吃什麼了嗎？\n\n"
                "選「是」代表已經決定；選「否」會帶你到餐點轉盤。"
            )
            if not answer:
                self.tabs.set("🍴 餐點轉盤")
                self.meal_type.set(meal)
                self.draw_wheel()
                self.spin_meal(show_popup=True)
                break

    # ---------------- To-Do ----------------
    def build_todo(self):
        tab = self.todo_tab
        self.make_label(tab, "今日待辦清單 ♡", 20, DEEP_PINK, True).pack(pady=(12, 8))

        form = ctk.CTkFrame(tab, fg_color=LIGHT_PINK, corner_radius=15)
        form.pack(fill="x", padx=12, pady=8)

        self.todo_entry = ctk.CTkEntry(
            form, placeholder_text="輸入要完成的小任務…", width=320, fg_color=WHITE,
            text_color=TEXT, placeholder_text_color="#65515A", font=("Microsoft JhengHei UI", 16)
        )
        self.todo_entry.pack(side="left", padx=8, pady=10, expand=True, fill="x")

        self.todo_deadline = ctk.CTkEntry(
            form, placeholder_text="截止日期 YYYY-MM-DD", width=190, fg_color=WHITE,
            text_color=TEXT, placeholder_text_color="#65515A", font=("Microsoft JhengHei UI", 16)
        )
        self.todo_deadline.pack(side="left", padx=8, pady=10)
        self.todo_entry.bind("<Return>", lambda event: self.add_todo())

        ctk.CTkButton(
            form, text="＋ 新增", fg_color=DEEP_PINK, hover_color="#C94D80",
            command=self.add_todo
        ).pack(side="right", padx=10, pady=10)

        self.todo_list = ctk.CTkScrollableFrame(tab, fg_color=WHITE, corner_radius=15)
        self.todo_list.pack(fill="both", expand=True, padx=12, pady=8)

        self.progress = self.make_label(tab, "完成進度：0 / 0", 14, DEEP_YELLOW, True)
        self.progress.pack(pady=8)
        self.refresh_todo()

    def add_todo(self):
        task_text = self.todo_entry.get().strip()
        if not task_text:
            messagebox.showwarning("小提醒", "請先輸入待辦事項！")
            return

        deadline = self.todo_deadline.get().strip()
        if deadline:
            try:
                datetime.strptime(deadline, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning("日期格式錯誤", "截止日期請輸入 YYYY-MM-DD，例如 2026-12-31")
                return
        data["todos"].append({"text": task_text, "done": False, "deadline": deadline})
        save_data()
        self.todo_entry.delete(0, "end")
        self.todo_deadline.delete(0, "end")
        self.refresh_todo()

    def toggle_todo(self, index):
        data["todos"][index]["done"] = not data["todos"][index]["done"]
        save_data()
        self.refresh_todo()

    def delete_todo(self, index):
        del data["todos"][index]
        save_data()
        self.refresh_todo()

    def refresh_todo(self):
        for widget in self.todo_list.winfo_children():
            widget.destroy()

        done_count = sum(1 for item in data["todos"] if item.get("done", False))
        total = len(data["todos"])

        today = datetime.now().strftime("%Y-%m-%d")
        indexed_items = list(enumerate(data["todos"]))
        indexed_items.sort(key=lambda pair: (pair[1].get("done", False),
            0 if pair[1].get("deadline") and pair[1].get("deadline") < today else 1,
            pair[1].get("deadline") or "9999-12-31", pair[0]))
        for display_index, (index, item) in enumerate(indexed_items):
            row_color = CREAM if display_index % 2 == 0 else LIGHT_PINK
            row = ctk.CTkFrame(self.todo_list, fg_color=row_color, corner_radius=10)
            row.pack(fill="x", padx=5, pady=4)

            checkbox = ctk.CTkCheckBox(
                row, text=item["text"] + (f"   ⏰ 截止：{item.get('deadline')}" if item.get("deadline") else "   （無截止日）"), text_color=TEXT,
                fg_color=DEEP_PINK, hover_color="#C94D80",
                font=("Microsoft JhengHei UI", 16),
                command=lambda i=index: self.toggle_todo(i)
            )
            checkbox.pack(side="left", padx=12, pady=10)

            if item.get("done", False):
                checkbox.select()

            ctk.CTkButton(
                row, text="刪除", width=60,
                fg_color="#E89AB8", hover_color=DEEP_PINK,
                command=lambda i=index: self.delete_todo(i)
            ).pack(side="right", padx=8, pady=6)

        self.progress.configure(text=f"完成進度：{done_count} / {total}  ✦")

    # ---------------- Meal Roulette ----------------
    def build_meal(self):
        tab = self.meal_tab
        self.make_label(tab, "今天吃什麼？交給轉盤決定！", 20, DEEP_PINK, True).pack(pady=(12, 6))

        self.meal_type = tk.StringVar(value="午餐")
        ctk.CTkSegmentedButton(
            tab, values=["早餐", "午餐", "晚餐"],
            variable=self.meal_type,
            selected_color=DEEP_PINK,
            selected_hover_color="#C94D80",
            unselected_color=YELLOW,
            text_color=TEXT,
            command=lambda value: (self.draw_wheel(), self.refresh_meal_options())
        ).pack(pady=8)

        self.wheel_canvas = tk.Canvas(
            tab, width=300, height=300, bg=CREAM, highlightthickness=0
        )
        self.wheel_canvas.pack(pady=8)
        self.draw_wheel()

        self.meal_result = self.make_label(
            tab, "按下旋轉，抽出今日幸運餐點 ♡", 17, DEEP_PINK, True
        )
        self.meal_result.pack(pady=6)

        ctk.CTkButton(
            tab, text="✦ 旋轉餐點轉盤 ✦",
            fg_color=DEEP_PINK, hover_color="#C94D80",
            command=lambda: self.spin_meal(show_popup=True), width=220
        ).pack(pady=8)

        custom = ctk.CTkFrame(tab, fg_color=LIGHT_PINK, corner_radius=12)
        custom.pack(fill="x", padx=18, pady=8)

        self.custom_meal = ctk.CTkEntry(
            custom, placeholder_text="加入自訂餐點，例如：牛肉麵", fg_color=WHITE,
            text_color=TEXT, placeholder_text_color="#65515A", font=("Microsoft JhengHei UI", 16)
        )
        self.custom_meal.pack(side="left", padx=8, pady=8, expand=True, fill="x")

        ctk.CTkButton(
            custom, text="加入", width=70,
            fg_color=DEEP_YELLOW, text_color=TEXT, hover_color="#B88C20",
            command=self.add_meal
        ).pack(side="right", padx=8, pady=8)

        self.meal_options_frame = ctk.CTkScrollableFrame(
            tab, fg_color=WHITE, corner_radius=12, height=125
        )
        self.meal_options_frame.pack(fill="x", padx=18, pady=(2, 10))
        self.refresh_meal_options()

    def draw_wheel(self, rotation=0):
        self.wheel_canvas.delete("all")
        meals = data["meals"].get(self.meal_type.get(), [])
        if not meals:
            meals = ["請新增餐點"]

        cx, cy, radius = 150, 150, 125
        colors = [PINK, YELLOW, "#FCE6B5", "#F5BFD2", "#FFF2C6", "#EFB1C9"]
        count = len(meals)
        slice_angle = 360 / count

        # 使用「正上方為 0 度、順時針增加」的統一座標系畫扇形。
        for index, meal in enumerate(meals):
            start_angle = index * slice_angle + rotation
            points = [cx, cy]
            for step in range(25):
                angle_deg = start_angle + slice_angle * step / 24
                angle = math.radians(angle_deg)
                points.extend([
                    cx + radius * math.sin(angle),
                    cy - radius * math.cos(angle)
                ])
            self.wheel_canvas.create_polygon(
                *points, fill=colors[index % len(colors)],
                outline=WHITE, width=2
            )

            center_angle = math.radians(start_angle + slice_angle / 2)
            text_x = cx + radius * 0.58 * math.sin(center_angle)
            text_y = cy - radius * 0.58 * math.cos(center_angle)
            self.wheel_canvas.create_text(
                text_x, text_y, text=meal[:9], fill=TEXT,
                font=("Microsoft JhengHei UI", 12, "bold"), width=78
            )

        # 固定在上方的指針
        self.wheel_canvas.create_polygon(
            140, 8, 160, 8, 150, 30, fill=DEEP_PINK, outline=WHITE
        )
        self.wheel_canvas.create_oval(
            135, 135, 165, 165, fill=WHITE, outline=DEEP_PINK, width=2
        )

    def spin_meal(self, show_popup=False):
        meals = data["meals"].get(self.meal_type.get(), [])
        if not meals:
            messagebox.showinfo("餐點轉盤", "這個餐別還沒有餐點，先新增幾個選項吧！")
            return
        if self.wheel_spinning:
            return

        self.wheel_spinning = True
        chosen_index = random.randrange(len(meals))
        chosen = meals[chosen_index]
        total_frames = 48
        slice_angle = 360 / len(meals)
        # 將抽中的扇區中心精準轉到上方指針位置
        target_rotation = (-(chosen_index * slice_angle + slice_angle / 2)) % 360
        start_rotation = self.wheel_rotation % 360
        extra_turns = random.randint(5, 8) * 360
        correction = (target_rotation - start_rotation) % 360
        total_rotation = extra_turns + correction

        def animate(frame=0):
            progress = frame / total_frames
            eased = 1 - (1 - progress) ** 3
            rotation = start_rotation + total_rotation * eased
            self.wheel_rotation = rotation % 360
            self.draw_wheel(rotation=self.wheel_rotation)

            if frame < total_frames:
                self.after(30, lambda: animate(frame + 1))
            else:
                self.wheel_spinning = False
                self.meal_result.configure(text=f"♡ 今日{self.meal_type.get()}推薦：{chosen}！")
                if show_popup:
                    messagebox.showinfo(
                        "轉盤結果 ✦",
                        f"今天的幸運餐點是：\n\n{chosen}\n\n祝你用餐愉快！"
                    )

        animate()

    def refresh_meal_options(self):
        if not hasattr(self, "meal_options_frame"):
            return
        for widget in self.meal_options_frame.winfo_children():
            widget.destroy()
        category = self.meal_type.get()
        meals = data["meals"].get(category, [])
        if not meals:
            self.make_label(self.meal_options_frame, "目前沒有選項，請新增餐點。", 15).pack(pady=8)
        for index, meal in enumerate(meals):
            row = ctk.CTkFrame(self.meal_options_frame, fg_color=LIGHT_PINK, corner_radius=8)
            row.pack(fill="x", padx=5, pady=3)
            self.make_label(row, meal, 15, TEXT, True).pack(side="left", padx=10, pady=5, expand=True, anchor="w")
            ctk.CTkButton(row, text="編輯", width=55, fg_color=DEEP_YELLOW, text_color=TEXT,
                          hover_color="#B88C20", command=lambda i=index: self.edit_meal(i)).pack(side="right", padx=4, pady=4)
            ctk.CTkButton(row, text="刪除", width=55, fg_color="#E89AB8", hover_color=DEEP_PINK,
                          command=lambda i=index: self.delete_meal(i)).pack(side="right", padx=4, pady=4)

    def edit_meal(self, index):
        category = self.meal_type.get()
        current = data["meals"][category][index]
        revised = simpledialog.askstring("編輯餐點", "修改餐點名稱：", initialvalue=current, parent=self)
        if revised is None:
            return
        revised = revised.strip()
        if not revised:
            messagebox.showwarning("小提醒", "餐點名稱不能是空白！")
            return
        data["meals"][category][index] = revised
        save_data()
        self.refresh_meal_options()
        self.draw_wheel()

    def delete_meal(self, index):
        category = self.meal_type.get()
        meal = data["meals"][category][index]
        if not messagebox.askyesno("刪除餐點", f"確定要刪除「{meal}」嗎？"):
            return
        del data["meals"][category][index]
        save_data()
        self.refresh_meal_options()
        self.draw_wheel()
        self.meal_result.configure(text="選項已更新，重新旋轉看看 ♡")

    def add_meal(self):
        meal_name = self.custom_meal.get().strip()
        category = self.meal_type.get()

        if not meal_name:
            messagebox.showwarning("小提醒", "請輸入餐點名稱！")
            return

        data["meals"].setdefault(category, []).append(meal_name)
        save_data()
        self.custom_meal.delete(0, "end")
        self.draw_wheel()
        self.refresh_meal_options()
        messagebox.showinfo("新增成功 ♡", f"已把「{meal_name}」加入{category}選項！")

    # ---------------- Yes / No Coin ----------------
    def build_coin(self):
        tab = self.coin_tab
        self.make_label(
            tab, "Yes or No？讓硬幣幫你做小決定 ✦", 20, DEEP_PINK, True
        ).pack(pady=(25, 12))

        self.coin_canvas = tk.Canvas(
            tab, width=260, height=260, bg=CREAM, highlightthickness=0
        )
        self.coin_canvas.pack(pady=10)
        self.draw_coin("♡")

        self.coin_result = self.make_label(tab, "準備好就按下翻硬幣！", 18, DEEP_PINK, True)
        self.coin_result.pack(pady=10)

        ctk.CTkButton(
            tab, text="✦ 翻轉硬幣 ✦",
            fg_color=DEEP_YELLOW, hover_color="#B88C20",
            text_color=TEXT, width=220, command=self.flip_coin
        ).pack(pady=10)

        self.make_label(
            tab, "小提示：硬幣適合輕鬆的小選擇，重要決定還是要自己思考喔。", 12
        ).pack(pady=8)

    def draw_coin(self, face):
        self.coin_canvas.delete("all")
        self.coin_canvas.create_oval(
            25, 25, 235, 235, fill=YELLOW, outline=DEEP_YELLOW, width=6
        )
        self.coin_canvas.create_oval(
            40, 40, 220, 220, fill="#FFF3C5", outline="#E8C85B", width=3
        )
        self.coin_canvas.create_text(
            130, 130, text=face, fill=DEEP_PINK, font=("Arial", 72, "bold")
        )

    def flip_coin(self):
        if self.coin_animating:
            return
        self.coin_animating = True
        result = random.choice(["Yes", "No"])
        face = "♡" if result == "Yes" else "✦"
        frames = 16

        def animate(frame=0):
            if frame < frames:
                width = max(12, int(210 * abs(math.cos(frame * math.pi / 2))))
                self.coin_canvas.delete("all")
                center_x, center_y = 130, 130
                self.coin_canvas.create_oval(
                    center_x - width / 2, 25, center_x + width / 2, 235,
                    fill=YELLOW if frame % 2 == 0 else PINK,
                    outline=DEEP_YELLOW, width=5
                )
                if width > 75:
                    shown_face = "♡" if frame % 2 == 0 else "✦"
                    self.coin_canvas.create_text(
                        center_x, center_y, text=shown_face,
                        fill=DEEP_PINK, font=("Arial", 54, "bold")
                    )
                self.after(55, lambda: animate(frame + 1))
            else:
                self.draw_coin(face)
                self.coin_animating = False
                self.coin_result.configure(text=f"結果是：{result}！")
                messagebox.showinfo("硬幣結果", f"{face}\n\n{result}！")

        animate()


if __name__ == "__main__":
    app = LifePilot()
    app.mainloop()
