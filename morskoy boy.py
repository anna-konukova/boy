import tkinter as tk
from tkinter import messagebox
import random
from typing import List, Tuple, Set


class Ship:
    def __init__(self, size: int):
        self.size = size
        self.positions = []  # координаты корабля
        self.hits = set()  # попадания по кораблю

    def is_sunk(self) -> bool:
        return len(self.hits) == self.size


class BattleShipGame:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Морской бой")
        self.root.geometry("1100x700")

        # Игровые поля
        self.player_board = [[0 for _ in range(10)] for _ in range(10)]
        self.bot_board = [[0 for _ in range(10)] for _ in range(10)]

        # Корабли игрока и бота
        self.player_ships = []
        self.bot_ships = []

        # Выстрелы
        self.player_shots = set()
        self.bot_shots = set()

        # Текущий игрок (True - игрок, False - бот)
        self.player_turn = True

        self.setup_ui()
        self.place_ships(self.player_board, self.player_ships)
        self.place_ships(self.bot_board, self.bot_ships)
        self.draw_boards()

    def setup_ui(self):
        # Фреймы для игровых полей
        self.player_frame = tk.Frame(self.root)
        self.player_frame.pack(side=tk.LEFT, padx=50)

        self.bot_frame = tk.Frame(self.root)
        self.bot_frame.pack(side=tk.RIGHT, padx=50)

        # Заголовки
        tk.Label(self.player_frame, text="Ваше поле", font=("Arial", 14)).pack()
        tk.Label(self.bot_frame, text="Поле противника", font=("Arial", 14)).pack()

        # Канвасы для отрисовки полей
        self.player_canvas = tk.Canvas(self.player_frame, width=320, height=320, bg="white")
        self.player_canvas.pack(pady=10)

        self.bot_canvas = tk.Canvas(self.bot_frame, width=320, height=320, bg="white")
        self.bot_canvas.pack(pady=10)

        # Информационное поле
        self.info_label = tk.Label(self.root, text="Ваш ход! Выберите клетку на поле противника",
                                   font=("Arial", 12))
        self.info_label.pack(pady=10)

        # Фрейм для кнопок
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        # Кнопка изменения расстановки
        tk.Button(button_frame, text="Новая расстановка кораблей",
                  command=self.new_ship_arrangement, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

        # Кнопка новой игры
        tk.Button(button_frame, text="Новая игра",
                  command=self.restart_game, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

        # Привязка событий для поля бота
        self.bot_canvas.bind("<Button-1>", self.on_bot_board_click)

    def draw_boards(self):
        """Отрисовка обоих игровых полей"""
        self.draw_board(self.player_canvas, self.player_board, False)
        self.draw_board(self.bot_canvas, self.bot_board, True)

    def draw_board(self, canvas, board, is_bot_board: bool):
        canvas.delete("all")

        # Рисуем сетку
        for i in range(11):
            # Горизонтальные линии
            canvas.create_line(30, 30 + i * 24, 270, 30 + i * 24)
            # Вертикальные линии
            canvas.create_line(30 + i * 24, 30, 30 + i * 24, 270)

        # Буквы и цифры для координат
        letters = "АБВГДЕЖЗИК"
        for i in range(10):
            # Буквы сверху
            canvas.create_text(42 + i * 24, 15, text=letters[i])
            # Цифры слева
            canvas.create_text(15, 42 + i * 24, text=str(i + 1))

        # Отображаем корабли и выстрелы
        for row in range(10):
            for col in range(10):
                x = 30 + col * 24 + 12
                y = 30 + row * 24 + 12

                # Отображаем корабли игрока (всегда видимы)
                if not is_bot_board and board[row][col] == 1:
                    canvas.create_rectangle(x - 8, y - 8, x + 8, y + 8, fill="gray", outline="black")

                # Отображаем выстрелы игрока по полю бота
                if is_bot_board and (row, col) in self.player_shots:
                    if board[row][col] == 1:  # Попадание
                        canvas.create_oval(x - 8, y - 8, x + 8, y + 8, fill="red", outline="darkred")
                        canvas.create_line(x - 8, y - 8, x + 8, y + 8, width=2, fill="darkred")
                        canvas.create_line(x - 8, y + 8, x + 8, y - 8, width=2, fill="darkred")
                    else:  # Промах
                        canvas.create_oval(x - 6, y - 6, x + 6, y + 6, fill="lightblue", outline="blue")

                # Отображаем выстрелы бота по полю игрока
                if not is_bot_board and (row, col) in self.bot_shots:
                    if board[row][col] == 1:  # Попадание
                        canvas.create_oval(x - 8, y - 8, x + 8, y + 8, fill="red", outline="darkred")
                        canvas.create_line(x - 8, y - 8, x + 8, y + 8, width=2, fill="darkred")
                        canvas.create_line(x - 8, y + 8, x + 8, y - 8, width=2, fill="darkred")
                    else:  # Промах
                        canvas.create_oval(x - 6, y - 6, x + 6, y + 6, fill="lightblue", outline="blue")

    def place_ships(self, board, ships_list):
        """Расстановка кораблей на поле"""
        ship_sizes = [4, 3, 3, 2, 2, 2, 1, 1, 1, 1]  # Размеры кораблей

        # Очищаем предыдущие корабли
        for i in range(10):
            for j in range(10):
                board[i][j] = 0
        ships_list.clear()

        for size in ship_sizes:
            placed = False
            attempts = 0
            while not placed and attempts < 100:
                attempts += 1
                horizontal = random.choice([True, False])

                if horizontal:
                    max_col = 10 - size
                    max_row = 9
                else:
                    max_col = 9
                    max_row = 10 - size

                row = random.randint(0, max_row)
                col = random.randint(0, max_col)

                if self.can_place_ship(board, row, col, size, horizontal):
                    ship = Ship(size)
                    for i in range(size):
                        if horizontal:
                            board[row][col + i] = 1
                            ship.positions.append((row, col + i))
                        else:
                            board[row + i][col] = 1
                            ship.positions.append((row + i, col))

                    ships_list.append(ship)
                    placed = True

    def can_place_ship(self, board, row, col, size, horizontal) -> bool:
        """Проверка возможности размещения корабля"""
        for i in range(size):
            r = row if horizontal else row + i
            c = col + i if horizontal else col

            # Проверка выхода за границы
            if r < 0 or r >= 10 or c < 0 or c >= 10:
                return False

            # Проверка самой клетки
            if board[r][c] == 1:
                return False

            # Проверка соседних клеток
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < 10 and 0 <= nc < 10 and board[nr][nc] == 1:
                        return False

        return True

    def new_ship_arrangement(self):
        """Создание новой случайной расстановки кораблей для игрока"""
        self.place_ships(self.player_board, self.player_ships)
        self.bot_shots.clear()  # Сбрасываем выстрелы бота
        self.player_turn = True  # Возвращаем ход игроку
        self.info_label.config(text="Новая расстановка создана! Ваш ход!")
        self.draw_boards()

    def on_bot_board_click(self, event):
        """Обработка клика по полю бота"""
        if not self.player_turn:
            return

        # Преобразование координат клика в координаты поля
        col = (event.x - 30) // 24
        row = (event.y - 30) // 24

        if 0 <= row < 10 and 0 <= col < 10:
            if (row, col) not in self.player_shots:
                self.player_shots.add((row, col))
                self.process_player_shot(row, col)

    def process_player_shot(self, row: int, col: int):
        """Обработка выстрела игрока"""
        hit = self.bot_board[row][col] == 1

        if hit:
            # Находим корабль, в который попали
            for ship in self.bot_ships:
                if (row, col) in ship.positions:
                    ship.hits.add((row, col))
                    if ship.is_sunk():
                        self.info_label.config(text=f"Вы потопили корабль! Ходите еще!")
                        self.mark_around_sunken_ship(ship, self.player_shots)
                    else:
                        self.info_label.config(text=f"Попадание! Ходите еще!")
                    break
        else:
            self.info_label.config(text="Промах! Ход противника")
            self.player_turn = False
            self.root.after(1000, self.bot_turn)

        self.draw_boards()

        # Проверка конца игры
        if self.check_game_over():
            return

    def mark_around_sunken_ship(self, ship, shots_set):
        """Помечаем клетки вокруг потопленного корабля"""
        for row, col in ship.positions:
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    nr, nc = row + dr, col + dc
                    if 0 <= nr < 10 and 0 <= nc < 10:
                        shots_set.add((nr, nc))

    def bot_turn(self):
        """Ход бота"""
        shot_pos = self.get_bot_shot_position()

        if shot_pos:
            row, col = shot_pos
            self.bot_shots.add((row, col))

            hit = self.player_board[row][col] == 1

            if hit:
                # Находим корабль, в который попали
                for ship in self.player_ships:
                    if (row, col) in ship.positions:
                        ship.hits.add((row, col))
                        if ship.is_sunk():
                            self.info_label.config(text="Противник потопил ваш корабль!")
                            self.mark_around_sunken_ship(ship, self.bot_shots)
                        else:
                            self.info_label.config(text="Противник попал в ваш корабль!")
                        break

                # Если попал, ходит еще раз
                self.root.after(1000, self.bot_turn)
            else:
                self.info_label.config(text="Противник промахнулся! Ваш ход")
                self.player_turn = True

            self.draw_boards()

            # Проверка конца игры
            if self.check_game_over():
                return

    def get_bot_shot_position(self):
        """Получение позиции для выстрела бота"""
        # Сначала ищем раненые корабли
        wounded_positions = []
        for ship in self.player_ships:
            if 0 < len(ship.hits) < ship.size:
                wounded_positions.extend(ship.hits)

        if wounded_positions:
            possible_shots = set()
            for row, col in wounded_positions:
                for dr, dc in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                    nr, nc = row + dr, col + dc
                    if 0 <= nr < 10 and 0 <= nc < 10 and (nr, nc) not in self.bot_shots:
                        possible_shots.add((nr, nc))

            if possible_shots:
                return random.choice(list(possible_shots))

        # Стратегия поиска по вероятностям
        best_shots = []
        for row in range(10):
            for col in range(10):
                if (row, col) not in self.bot_shots:
                    score = self.evaluate_position(row, col)
                    best_shots.append((score, (row, col)))

        if best_shots:
            best_shots.sort(reverse=True)
            top_shots = [shot for score, shot in best_shots if score > 0]
            if top_shots:
                return random.choice(top_shots[:min(3, len(top_shots))])

        # Случайный выстрел
        available_shots = [(r, c) for r in range(10) for c in range(10)
                           if (r, c) not in self.bot_shots]
        return random.choice(available_shots) if available_shots else None

    def evaluate_position(self, row: int, col: int) -> int:
        """Оценка позиции для выстрела бота"""
        score = 0

        for size in [4, 3, 2, 1]:
            # Горизонтальное размещение
            if col <= 10 - size:
                valid = True
                for i in range(size):
                    if (row, col + i) in self.bot_shots:
                        valid = False
                        break
                if valid:
                    score += size

            # Вертикальное размещение
            if row <= 10 - size:
                valid = True
                for i in range(size):
                    if (row + i, col) in self.bot_shots:
                        valid = False
                        break
                if valid:
                    score += size

        return score

    def check_game_over(self) -> bool:
        """Проверка окончания игры"""
        player_won = all(ship.is_sunk() for ship in self.bot_ships)
        bot_won = all(ship.is_sunk() for ship in self.player_ships)

        if player_won:
            messagebox.showinfo("Игра окончена", "Поздравляем! Вы выиграли!")
            return True
        elif bot_won:
            messagebox.showinfo("Игра окончена", "К сожалению, вы проиграли!")
            return True

        return False

    def restart_game(self):
        """Перезапуск игры"""
        self.root.destroy()
        BattleShipGame().root.mainloop()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    game = BattleShipGame()
    game.run()