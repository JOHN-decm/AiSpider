import tkinter as tk
from tkinter import ttk, messagebox
import random

# ============== 随机中文名生成 ==============
surnames = ["赵", "钱", "孙", "李", "周", "吴", "郑", "王",
            "冯", "陈", "褚", "卫", "蒋", "沈", "韩", "杨",
            "朱", "秦", "许", "何", "吕", "张", "刘", "胡"]
given_names = ["伟", "芳", "娜", "强", "磊", "军", "杰", "静",
               "敏", "娟", "涛", "明", "超", "霞", "平", "刚",
               "琳", "峰", "辉", "燕", "婷", "勇", "宁", "倩"]


def random_name():
    return random.choice(surnames) + random.choice(given_names)


# ============== 花色与牌值 ==============
SUITS = ["♠", "♥", "♦", "♣"]
RANKS = list(range(1, 14))
COLOR = {"♠": "black", "♥": "red", "♦": "red", "♣": "black"}


# ============== 主游戏 ==============
class SpiderFourSides(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("蜘蛛纸牌四人对战")
        self.geometry("1350x850")
        self.configure(bg="#00703C")
        self.resizable(False, False)

        # 玩家
        self.player = "我"
        self.ai1 = random_name()
        self.ai2 = random_name()
        self.ai3 = random_name()
        self.all_players = [self.player, self.ai1, self.ai2, self.ai3]

        # 游戏数据
        self.HAND_SIZE = 11
        self.MAX_PLAY_PER_TURN = 3
        self.deck = []
        self.hands = {p: [] for p in self.all_players}
        self.stacks = {p: [] for p in self.all_players}
        self.scores = {p: 0 for p in self.all_players}

        # 状态
        self.phase = "swap"
        self.swap_used = 0
        self.MAX_SWAP = 3
        self.selected_indices = []
        self.turn = 0

        self.init_deck()
        self.reset_hands()
        self.build_layout()
        self.refresh_all()

    def init_deck(self):
        self.deck = [(r, s) for s in SUITS for r in RANKS] * 2
        random.shuffle(self.deck)

    def reset_hands(self):
        self.hands = {p: [] for p in self.all_players}
        self.stacks = {p: [] for p in self.all_players}
        self.scores = {p: 0 for p in self.all_players}
        self.selected_indices = []
        self.init_deck()
        for p in self.all_players:
            self.hands[p] = [self.deck.pop() for _ in range(self.HAND_SIZE)]

    def build_layout(self):
        # ---------- 顶部：手牌数量选择 + 分数栏 ----------
        self.score_bar = tk.Frame(self, bg="#004D2A")
        self.score_bar.pack(fill=tk.X, padx=20, pady=8)

        tk.Label(self.score_bar, text="手牌数量：", font=("微软雅黑", 11, "bold"),
                 bg="#004D2A", fg="white").grid(row=0, column=0, padx=5)
        self.hand_size_var = tk.StringVar(value="11")
        self.hand_size_combo = ttk.Combobox(self.score_bar, textvariable=self.hand_size_var,
                                            values=["7", "9", "11", "13"], width=4, state="readonly")
        self.hand_size_combo.grid(row=0, column=1, padx=5)
        self.hand_size_combo.bind("<<ComboboxSelected>>", self.change_hand_size)

        ttk.Separator(self.score_bar, orient=tk.VERTICAL).grid(row=0, column=2, padx=15, sticky="ns")

        self.score_labels = {}
        for i, p in enumerate(self.all_players):
            lbl = tk.Label(self.score_bar, text=f"{p}: 0分", font=("微软雅黑", 12, "bold"),
                           bg="#004D2A", fg="white")
            lbl.grid(row=0, column=i + 3, padx=22)
            self.score_labels[p] = lbl

        # ---------- 四边布局：自适应大小（关键修复） ----------
        # 顶部AI1（水平排列，自适应宽度）
        self.top_frame = tk.LabelFrame(self, text=f"【{self.ai1}】",
                                       font=("微软雅黑", 11), bg="#00703C", fg="white")
        self.top_frame.pack(side=tk.TOP, padx=40, pady=10)
        # 允许自适应收缩
        self.top_frame.pack_propagate(True)

        # 左侧AI2（垂直排列，自适应高度）
        self.left_frame = tk.LabelFrame(self, text=f"【{self.ai2}】",
                                        font=("微软雅黑", 11), bg="#00703C", fg="white")
        self.left_frame.pack(side=tk.LEFT, padx=15, pady=40)
        self.left_frame.pack_propagate(True)

        # 右侧AI3（垂直排列，自适应高度）
        self.right_frame = tk.LabelFrame(self, text=f"【{self.ai3}】",
                                         font=("微软雅黑", 11), bg="#00703C", fg="white")
        self.right_frame.pack(side=tk.RIGHT, padx=15, pady=40)
        self.right_frame.pack_propagate(True)

        # ---------- 底部：玩家区域（自适应宽度） ----------
        self.player_container = tk.Frame(self, bg="#00703C")
        self.player_container.pack(side=tk.BOTTOM, fill=tk.X, padx=30, pady=20)

        self.bottom_frame = tk.LabelFrame(self.player_container, text="【我的手牌】",
                                          font=("微软雅黑", 13, "bold"), bg="#00703C", fg="white")
        self.bottom_frame.pack()
        self.bottom_frame.pack_propagate(True)

        self.btn_frame = tk.Frame(self.player_container, bg="#00703C")
        self.btn_frame.pack(pady=12)
        button_style = {
            "font": ("微软雅黑", 10, "bold"), "width": 14, "height": 1,
            "relief": tk.RAISED, "bd": 2
        }

        self.swap_btn = tk.Button(self.btn_frame, text="批量交换选中牌", **button_style,
                                  bg="#FFB74D", fg="black", command=self.swap_selected_cards)
        self.swap_btn.grid(row=0, column=0, padx=6)

        self.start_btn = tk.Button(self.btn_frame, text="开始游戏", **button_style,
                                   bg="#FFC107", fg="black", command=self.start_game)
        self.start_btn.grid(row=0, column=1, padx=6)

        self.play_btn = tk.Button(self.btn_frame, text="打出选中牌", **button_style,
                                  bg="#66BB6A", fg="white", command=self.play_selected_cards)
        self.play_btn.grid(row=0, column=2, padx=6)

        self.ai_help_btn = tk.Button(self.btn_frame, text="AI强制出牌", **button_style,
                                     bg="#42A5F5", fg="white", command=self.ai_play_for_player_now)
        self.ai_help_btn.grid(row=0, column=3, padx=6)

        # 中央提示
        self.info_label = tk.Label(self, text="开局交换阶段\n可批量交换最多3张牌",
                                   font=("微软雅黑", 14, "bold"), bg="#00703C", fg="white")
        self.info_label.place(relx=0.5, rely=0.45, anchor=tk.CENTER)

    def change_hand_size(self, event):
        if self.phase != "swap":
            return
        self.HAND_SIZE = int(self.hand_size_var.get())
        self.reset_hands()
        self.refresh_all()

    # ========== 刷新界面 ==========
    def refresh_all(self):
        self.refresh_scores()
        self.refresh_top()
        self.refresh_bottom()
        self.refresh_left()
        self.refresh_right()
        self.refresh_info()

    def refresh_scores(self):
        for p in self.all_players:
            self.score_labels[p].config(text=f"{p}: {self.scores[p]}分")

    def refresh_top(self):
        for w in self.top_frame.winfo_children():
            w.destroy()
        # 水平排列，自适应宽度
        for _ in self.hands[self.ai1]:
            tk.Label(self.top_frame, text="🂠", width=2, font=("Arial", 16),
                     bg="white", relief="ridge").pack(side=tk.LEFT, padx=2)

    def refresh_bottom(self):
        for w in self.bottom_frame.winfo_children():
            w.destroy()
        # 自适应宽度
        for i, (r, s) in enumerate(self.hands[self.player]):
            btn = tk.Button(self.bottom_frame, text=f"{r}{s}", font=("Arial", 16),
                            fg=COLOR[s], bg="white", width=3, relief="groove",
                            command=lambda i=i: self.toggle_select(i))
            btn.pack(side=tk.LEFT, padx=3, pady=4)
            if i in self.selected_indices:
                btn.config(bg="#FFF176")

    def refresh_left(self):
        for w in self.left_frame.winfo_children():
            w.destroy()
        # 垂直排列，自适应高度
        for _ in self.hands[self.ai2]:
            tk.Label(self.left_frame, text="🂠", width=2, font=("Arial", 16),
                     bg="white", relief="ridge").pack(side=tk.TOP, padx=2, pady=2)

    def refresh_right(self):
        for w in self.right_frame.winfo_children():
            w.destroy()
        # 垂直排列，自适应高度
        for _ in self.hands[self.ai3]:
            tk.Label(self.right_frame, text="🂠", width=2, font=("Arial", 16),
                     bg="white", relief="ridge").pack(side=tk.TOP, padx=2, pady=2)

    def refresh_info(self):
        if self.phase == "swap":
            self.info_label.config(text=f"交换阶段\n已换 {self.swap_used}/{self.MAX_SWAP}")
        else:
            current = self.all_players[self.turn]
            self.info_label.config(text=f"游戏中\n当前回合：{current}")

    # ========== 多选卡牌 ==========
    def toggle_select(self, idx):
        if idx in self.selected_indices:
            self.selected_indices.remove(idx)
        else:
            if self.phase == "play" and len(self.selected_indices) >= self.MAX_PLAY_PER_TURN:
                messagebox.showwarning("提示", "一回合最多只能选3张！")
                return
            if self.phase == "swap" and len(self.selected_indices) >= 3:
                messagebox.showwarning("提示", "最多只能选3张交换！")
                return
            self.selected_indices.append(idx)
        self.refresh_bottom()

    # ========== 批量交换 ==========
    def swap_selected_cards(self):
        if self.phase != "swap":
            return
        if not self.selected_indices:
            messagebox.showwarning("提示", "请先选择要交换的牌")
            return

        hand = self.hands[self.player]
        for idx in sorted(self.selected_indices, reverse=True):
            hand.pop(idx)
            hand.append(self.deck.pop())

        self.swap_used += len(self.selected_indices)
        self.selected_indices.clear()
        self.refresh_all()

    # ========== 开始游戏 ==========
    def start_game(self):
        self.phase = "play"
        self.hand_size_combo.config(state="disabled")
        self.swap_btn.config(state=tk.DISABLED)
        self.start_btn.config(state=tk.DISABLED)
        self.turn = 0
        self.selected_indices.clear()
        self.refresh_all()
        self.process_turn()

    # ========== 手动出牌（最多3张） ==========
    def play_selected_cards(self):
        if self.phase != "play" or self.turn != 0:
            messagebox.showwarning("提示", "还没到你的回合！")
            return
        if not self.selected_indices:
            messagebox.showwarning("提示", "请选择要打出的牌")
            return

        hand = self.hands[self.player]
        for idx in sorted(self.selected_indices, reverse=True):
            card = hand.pop(idx)
            r, s = card
            placed = False
            for seq in self.stacks[self.player]:
                if seq and seq[-1][0] == r + 1:
                    seq.append(card)
                    self.scores[self.player] += 10
                    placed = True
                    break
            if not placed:
                self.stacks[self.player].append([card])
                self.scores[self.player] += 2

        self.selected_indices.clear()
        self.refresh_all()
        self.next_turn()

    # ========== 核心：玩家AI强制出牌 → 直接调用NPC完全相同代码 ==========
    def ai_play_for_player_now(self):
        if self.phase != "play" or self.turn != 0:
            messagebox.showwarning("提示", "只有你的回合才能使用！")
            return
        # 完全和NPC共用同一个函数，无任何区别
        self.ai_turn(self.player)

    # ========== 统一AI逻辑（所有人通用） ==========
    def ai_turn_logic(self, name):
        hand = self.hands[name]
        if not hand:
            return

        temp = sorted(hand.copy(), key=lambda x: x[0], reverse=True)
        played = []

        for card in temp:
            if len(played) >= self.MAX_PLAY_PER_TURN:
                break
            r, s = card
            placed = False
            for seq in self.stacks[name]:
                if seq and seq[-1][0] == r + 1:
                    seq.append(card)
                    self.scores[name] += 10
                    played.append(card)
                    placed = True
                    break
            if not placed and len(played) == 0:
                self.stacks[name].append([card])
                self.scores[name] += 2
                played.append(card)

        for c in played:
            if c in hand:
                hand.remove(c)

    # ========== NPC/玩家AI 共用的回合函数 ==========
    def ai_turn(self, name):
        if len(self.hands[name]) == 0:
            self.next_turn()
            return

        self.ai_turn_logic(name)
        self.refresh_all()

        if name == self.player:
            messagebox.showinfo("AI出牌", "已按照AI策略完成最优出牌")

        self.next_turn()

    # ========== 回合流程 ==========
    def process_turn(self):
        if all(len(self.hands[p]) == 0 for p in self.all_players):
            self.game_over()
            return

        current = self.all_players[self.turn]
        if len(self.hands[current]) == 0:
            self.next_turn()
            return

        if self.turn != 0:
            self.after(800, lambda: self.ai_turn(current))

    def next_turn(self):
        self.turn = (self.turn + 1) % 4
        self.selected_indices.clear()
        self.refresh_all()
        self.process_turn()

    # ========== 游戏结束 ==========
    def game_over(self):
        max_s = max(self.scores.values())
        winners = [p for p, s in self.scores.items() if s == max_s]
        msg = "🏆 游戏结束 🏆\n\n"
        for p in self.all_players:
            msg += f"{p}：{self.scores[p]} 分\n"
        msg += f"\n获胜者：{'、'.join(winners)}"
        messagebox.showinfo("结算", msg)
        self.destroy()


if __name__ == "__main__":
    app = SpiderFourSides()
    app.mainloop()