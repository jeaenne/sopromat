import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json

class RodSystemPreprocessor:
    def __init__(self, root):
        self.root = root
        self.root.title("Препроцессор: Стержневая система (Растяжение-Сжатие)")
        self.root.geometry("1000x700")
        
        # Данные модели
        self.nodes = []
        self.elements = []
        self.boundary_conditions = []
        self.nodal_loads = []
        self.distributed_loads = []
        
        # Переменные для управления визуализацией
        self.scale_factor = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self.last_x = 0
        self.last_y = 0
        self.is_dragging = False
        
        self.setup_ui()
        
    def setup_ui(self):
        # Основные фреймы
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Левая панель - ввод данных
        left_frame = ttk.LabelFrame(main_frame, text="Ввод данных", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 10))
        
        # Правая панель - визуализация и информация
        right_frame = ttk.LabelFrame(main_frame, text="Конструкция и нагрузки", padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.setup_input_panel(left_frame)
        self.setup_visualization_panel(right_frame)
        
    def setup_input_panel(self, parent):
        # Узлы
        node_frame = ttk.LabelFrame(parent, text="Узлы", padding=5)
        node_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(node_frame, text="ID узла:").grid(row=0, column=0, padx=2)
        ttk.Label(node_frame, text="X координата (м):").grid(row=0, column=1, padx=2)
        
        self.node_id_entry = ttk.Entry(node_frame, width=8)
        self.node_x_entry = ttk.Entry(node_frame, width=10)
        
        self.node_id_entry.grid(row=1, column=0, padx=2)
        self.node_x_entry.grid(row=1, column=1, padx=2)
        
        ttk.Button(node_frame, text="Добавить узел", 
                  command=self.add_node).grid(row=1, column=2, padx=5)
        
        # Стержни
        element_frame = ttk.LabelFrame(parent, text="Стержни", padding=5)
        element_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(element_frame, text="ID стержня:").grid(row=0, column=0, padx=2)
        ttk.Label(element_frame, text="Нач. узел:").grid(row=0, column=1, padx=2)
        ttk.Label(element_frame, text="Кон. узел:").grid(row=0, column=2, padx=2)
        
        self.element_id_entry = ttk.Entry(element_frame, width=6)
        self.element_start_node_entry = ttk.Entry(element_frame, width=6)
        self.element_end_node_entry = ttk.Entry(element_frame, width=6)
        
        self.element_id_entry.grid(row=1, column=0, padx=2)
        self.element_start_node_entry.grid(row=1, column=1, padx=2)
        self.element_end_node_entry.grid(row=1, column=2, padx=2)
        
        ttk.Label(element_frame, text="Площадь (м²):").grid(row=2, column=0, padx=2, pady=(5,0))
        ttk.Label(element_frame, text="Модуль Юнга (Па):").grid(row=2, column=1, padx=2, pady=(5,0))
        ttk.Label(element_frame, text="Доп. напряжение (Па):").grid(row=2, column=2, padx=2, pady=(5,0))
        
        self.element_area_entry = ttk.Entry(element_frame, width=8)
        self.element_youngs_entry = ttk.Entry(element_frame, width=10)
        self.element_stress_entry = ttk.Entry(element_frame, width=10)
        
        self.element_area_entry.grid(row=3, column=0, padx=2)
        self.element_youngs_entry.grid(row=3, column=1, padx=2)
        self.element_stress_entry.grid(row=3, column=2, padx=2)
        
        ttk.Button(element_frame, text="Добавить стержень", 
                  command=self.add_element).grid(row=3, column=3, padx=5)
        
        # Граничные условия
        bc_frame = ttk.LabelFrame(parent, text="Граничные условия", padding=5)
        bc_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(bc_frame, text="ID узла для закрепления:").grid(row=0, column=0, padx=2)
        self.bc_node_entry = ttk.Entry(bc_frame, width=8)
        self.bc_node_entry.grid(row=0, column=1, padx=2)
        ttk.Button(bc_frame, text="Добавить опору", 
                  command=self.add_boundary_condition).grid(row=0, column=2, padx=5)
        
        # Нагрузки
        load_frame = ttk.LabelFrame(parent, text="Нагрузки", padding=5)
        load_frame.pack(fill=tk.X, pady=5)
        
        # Сосредоточенные нагрузки
        ttk.Label(load_frame, text="Сосредоточенные:").grid(row=0, column=0, padx=2)
        ttk.Label(load_frame, text="Узел:").grid(row=0, column=1, padx=2)
        ttk.Label(load_frame, text="Сила (Н):").grid(row=0, column=2, padx=2)
        
        self.load_node_entry = ttk.Entry(load_frame, width=6)
        self.load_force_entry = ttk.Entry(load_frame, width=8)
        self.load_node_entry.grid(row=1, column=1, padx=2)
        self.load_force_entry.grid(row=1, column=2, padx=2)
        ttk.Button(load_frame, text="Добавить силу", 
                  command=self.add_nodal_load).grid(row=1, column=3, padx=5)
        
        # Распределенные нагрузки
        ttk.Label(load_frame, text="Распределенные:").grid(row=2, column=0, padx=2, pady=(10,0))
        ttk.Label(load_frame, text="Стержень:").grid(row=2, column=1, padx=2, pady=(10,0))
        ttk.Label(load_frame, text="Нагрузка (Н/м):").grid(row=2, column=2, padx=2, pady=(10,0))
        
        self.dist_load_element_entry = ttk.Entry(load_frame, width=6)
        self.dist_load_value_entry = ttk.Entry(load_frame, width=8)
        self.dist_load_element_entry.grid(row=3, column=1, padx=2)
        self.dist_load_value_entry.grid(row=3, column=2, padx=2)
        ttk.Button(load_frame, text="Добавить нагрузку", 
                  command=self.add_distributed_load).grid(row=3, column=3, padx=5)
        
        # Кнопки управления
        control_frame = ttk.Frame(parent)
        control_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(control_frame, text="Проверить данные", 
                  command=self.validate_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Сохранить проект", 
                  command=self.save_project).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Загрузить проект", 
                  command=self.load_project).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="Очистить всё", 
                  command=self.clear_all).pack(side=tk.LEFT, padx=5)
        
        # Кнопки удаления 
        remove_frame = ttk.LabelFrame(parent, text="Удаление элементов", padding=5)
        remove_frame.pack(fill=tk.X, pady=5)

        ttk.Button(remove_frame, text="Убрать опору", 
                command=self.remove_boundary_condition).pack(side=tk.LEFT, padx=2)
        ttk.Button(remove_frame, text="Убрать сосредоточенную нагрузку", 
                command=self.remove_nodal_load).pack(side=tk.LEFT, padx=2)
        ttk.Button(remove_frame, text="Убрать распределенную нагрузку", 
                command=self.remove_distributed_load).pack(side=tk.LEFT, padx=2)
        
    def setup_visualization_panel(self, parent):
        # Основной фрейм для визуализации
        vis_frame = ttk.Frame(parent)
        vis_frame.pack(fill=tk.BOTH, expand=True)
        
        # Фрейм для кнопок управления
        control_frame = ttk.Frame(vis_frame)
        control_frame.pack(fill=tk.X, pady=(0, 5))
        
        # Кнопки масштабирования
        ttk.Button(control_frame, text="+ Увеличить", 
                  command=lambda: self.zoom(1.2)).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="- Уменьшить", 
                  command=lambda: self.zoom(0.8)).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="Сбросить вид", 
                  command=self.reset_view).pack(side=tk.LEFT, padx=2)
        
        ttk.Label(control_frame, text="|").pack(side=tk.LEFT, padx=5)
        ttk.Label(control_frame, text="Захватите правой кнопкой для перемещения").pack(side=tk.LEFT)
        
        # Фрейм для Canvas с прокруткой
        canvas_frame = ttk.Frame(vis_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        # Canvas с прокруткой
        self.canvas = tk.Canvas(canvas_frame, bg='white', scrollregion=(0, 0, 1000, 1000))
        
        # Полосы прокрутки
        v_scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=self.canvas.yview)
        h_scrollbar = ttk.Scrollbar(canvas_frame, orient="horizontal", command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Размещение элементов
        self.canvas.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        canvas_frame.grid_rowconfigure(0, weight=1)
        canvas_frame.grid_columnconfigure(0, weight=1)
        
        # Привязка события мыши
        self.canvas.bind("<ButtonPress-3>", self.start_drag)
        self.canvas.bind("<B3-Motion>", self.drag)
        self.canvas.bind("<ButtonRelease-3>", self.end_drag)
        self.canvas.bind("<MouseWheel>", self.on_mousewheel)
        
        # Фрейм для информации о стержнях
        info_frame = ttk.LabelFrame(vis_frame, text="Информация о стержнях", padding=10)
        info_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        # Текстовое поле для вывода информации
        self.info_text = tk.Text(info_frame, height=10, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(info_frame, orient="vertical", command=self.info_text.yview)
        self.info_text.configure(yscrollcommand=scrollbar.set)
        
        self.info_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Обновление отображение
        self.update_visualization()

    def zoom(self, factor):
        """Масштабирование"""
        self.scale_factor *= factor
        self.update_visualization()

    def reset_view(self):
        """Сброс масштаба и положения"""
        self.scale_factor = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self.update_visualization()

    def start_drag(self, event):
        """Начало перемещения"""
        self.last_x = event.x
        self.last_y = event.y
        self.is_dragging = True
        self.canvas.config(cursor="fleur")

    def drag(self, event):
        """Перемещение"""
        if self.is_dragging:
            dx = event.x - self.last_x
            dy = event.y - self.last_y
            self.offset_x += dx
            self.offset_y += dy
            self.last_x = event.x
            self.last_y = event.y
            self.update_visualization()

    def end_drag(self, event):
        """Конец перемещения"""
        self.is_dragging = False
        self.canvas.config(cursor="")

    def on_mousewheel(self, event):
        """Масштабирование колесиком мыши"""
        if event.delta > 0:
            self.zoom(1.1)
        else:
            self.zoom(0.9)
    
    def add_node(self):
        try:
            node_id = int(self.node_id_entry.get())
            x = float(self.node_x_entry.get())
            
            # Проверка на отрицательные числа
            if node_id <= 0:
                messagebox.showerror("Ошибка", "ID узла должен быть положительным числом")
                return
                
            # Проверка на уникальность ID
            if any(node['id'] == node_id for node in self.nodes):
                messagebox.showerror("Ошибка", f"Узел с ID {node_id} уже существует")
                return
            
            # Проверка что узел не в той же точке, что существующие узлы
            if any(abs(node['x'] - x) < 1e-6 for node in self.nodes):  # Учет погрешности вычислений
                existing_node = next(node for node in self.nodes if abs(node['x'] - x) < 1e-6)
                messagebox.showerror(
                    "Ошибка", 
                    f"Узел не может быть создан в точке x={x}!\n"
                    f"В этой точке уже существует узел {existing_node['id']}.\n"
                    f"Используйте другое значение координаты X."
                )
                return
            
            self.nodes.append({"id": node_id, "x": x})
            
            self.node_id_entry.delete(0, tk.END)
            self.node_x_entry.delete(0, tk.END)
            
            self.update_visualization()
            
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректные данные узла")
    
    def add_element(self):
        try:
            element_id = int(self.element_id_entry.get())
            start_node = int(self.element_start_node_entry.get())
            end_node = int(self.element_end_node_entry.get())
            area = float(self.element_area_entry.get())
            youngs = float(self.element_youngs_entry.get())
            stress = float(self.element_stress_entry.get())
            
            # Проверка на отрицательные числа
            if element_id <= 0:
                messagebox.showerror("Ошибка", "ID стержня должен быть положительным числом")
                return
            if start_node <= 0 or end_node <= 0:
                messagebox.showerror("Ошибка", "ID узлов должны быть положительными числами")
                return
            if area <= 0:
                messagebox.showerror("Ошибка", "Площадь должна быть положительным числом")
                return
            if youngs <= 0:
                messagebox.showerror("Ошибка", "Модуль Юнга должен быть положительным числом")
                return
            if stress <= 0:
                messagebox.showerror("Ошибка", "Допускаемое напряжение должно быть положительным числом")
                return
            
            # Проверка существования узлов
            start_node_exists = any(node['id'] == start_node for node in self.nodes)
            end_node_exists = any(node['id'] == end_node for node in self.nodes)
            
            if not start_node_exists or not end_node_exists:
                messagebox.showerror("Ошибка", "Указанные узлы не существуют")
                return
            
            # Проверка на уникальность ID
            if any(element['id'] == element_id for element in self.elements):
                messagebox.showerror("Ошибка", f"Стержень с ID {element_id} уже существует")
                return
            
            # Проверка что узлы разные
            if start_node == end_node:
                messagebox.showerror("Ошибка", "Начальный и конечный узлы должны быть разными")
                return
            
            # координаты узлов
            node1 = next(node for node in self.nodes if node['id'] == start_node)
            node2 = next(node for node in self.nodes if node['id'] == end_node)
            
            # Проверка последовательности узлов 
            if node1['x'] >= node2['x']:
                messagebox.showerror(
                    "Ошибка последовательности",
                    f"Узлы должны быть введены в порядке возрастания координат!\n\n"
                    f"Узел {start_node} (x={node1['x']}) должен быть ЛЕВЕЕ узла {end_node} (x={node2['x']}).\n"
                    f"Поменяйте узлы местами: начальный узел должен иметь меньшую координату X."
                )
                return
            
            # Проверка что узлы не в одной точке
            if abs(node1['x'] - node2['x']) < 1e-6:
                messagebox.showerror(
                    "Ошибка",
                    f"Узлы {start_node} и {end_node} находятся в одной точке!\n"
                    f"Координата X: {node1['x']}\n"
                    f"Создайте узлы в разных точках."
                )
                return
            
            x1, x2 = node1['x'], node2['x']
            
            # Проверка что между узлами нет других узлов
            for node in self.nodes:
                if node['id'] != start_node and node['id'] != end_node:
                    if x1 < node['x'] < x2:
                        messagebox.showerror(
                            "Ошибка",
                            f"Между узлами {start_node} и {end_node} находится узел {node['id']}!\n"
                            f"Создайте стержни между соседними узлами."
                        )
                        return
            
            # Проверка наложения на существующие стержни
            for existing_element in self.elements:
                existing_node1 = next(node for node in self.nodes if node['id'] == existing_element['node_ids'][0])
                existing_node2 = next(node for node in self.nodes if node['id'] == existing_element['node_ids'][1])
                ex1, ex2 = sorted([existing_node1['x'], existing_node2['x']])
                
                # Проверка пересечения интервалов
                if max(x1, ex1) < min(x2, ex2):
                    messagebox.showerror(
                        "Ошибка", 
                        f"Стержень пересекается с существующим стержнем {existing_element['id']}!\n"
                        f"Стержни могут быть только между соседними узлами без пересечений."
                    )
                    return
            
            # Вычисление длины
            length = abs(node2['x'] - node1['x'])
            
            # Проверка что длина не нулевая
            if length <= 0:
                messagebox.showerror("Ошибка", "Длина стержня должна быть положительной")
                return
            
            element_data = {
                "id": element_id,
                "node_ids": [start_node, end_node],  
                "length": length,
                "area": area,
                "youngs_modulus": youngs,
                "allowable_stress": stress
            }
            
            self.elements.append(element_data)
            
            # Очистка полей ввода
            for entry in [self.element_id_entry, self.element_start_node_entry, 
                        self.element_end_node_entry, self.element_area_entry,
                        self.element_youngs_entry, self.element_stress_entry]:
                entry.delete(0, tk.END)
            
            self.update_visualization()
            
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректные данные стержня")
    
    def add_boundary_condition(self):
        try:
            node_id = int(self.bc_node_entry.get())
            
            # Проверка на отрицательные числа
            if node_id <= 0:
                messagebox.showerror("Ошибка", "ID узла должен быть положительным числом")
                return
            
            # Проверка существования узла
            if not any(node['id'] == node_id for node in self.nodes):
                messagebox.showerror("Ошибка", f"Узел {node_id} не существует")
                return
            
            if node_id not in self.boundary_conditions:
                self.boundary_conditions.append(node_id)
                self.bc_node_entry.delete(0, tk.END)
                self.update_visualization()
            else:
                messagebox.showwarning("Предупреждение", f"Узел {node_id} уже закреплен")
                
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректный ID узла")
    
    def add_nodal_load(self):
        try:
            node_id = int(self.load_node_entry.get())
            force = float(self.load_force_entry.get())
            
            # Проверка на отрицательные числа для ID
            if node_id <= 0:
                messagebox.showerror("Ошибка", "ID узла должен быть положительным числом")
                return
            
            # Проверка существования узла
            if not any(node['id'] == node_id for node in self.nodes):
                messagebox.showerror("Ошибка", f"Узел {node_id} не существует")
                return
            
            # Проверка на дублирование нагрузки в узле
            if any(load['node_id'] == node_id for load in self.nodal_loads):
                messagebox.showerror("Ошибка", f"Узел {node_id} уже нагружен!\nУдалите существующую нагрузку перед добавлением новой.")
                return
            
            self.nodal_loads.append({"node_id": node_id, "force": force})
            
            self.load_node_entry.delete(0, tk.END)
            self.load_force_entry.delete(0, tk.END)
            
            self.update_visualization()
            
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректные данные нагрузки")
    
    def add_distributed_load(self):
        try:
            element_id = int(self.dist_load_element_entry.get())
            load_value = float(self.dist_load_value_entry.get())
            
            # Проверка на отрицательные числа для ID
            if element_id <= 0:
                messagebox.showerror("Ошибка", "ID стержня должен быть положительным числом")
                return
            
            # Проверка существования стержня
            if not any(element['id'] == element_id for element in self.elements):
                messagebox.showerror("Ошибка", f"Стержень {element_id} не существует")
                return
            
            # Проверка на дублирование нагрузки на стержне
            if any(load['element_id'] == element_id for load in self.distributed_loads):
                messagebox.showerror("Ошибка", f"Стержень {element_id} уже имеет распределенную нагрузку!\nУдалите существующую нагрузку перед добавлением новой.")
                return
            
            self.distributed_loads.append({"element_id": element_id, "q": load_value})
            
            self.dist_load_element_entry.delete(0, tk.END)
            self.dist_load_value_entry.delete(0, tk.END)
            
            self.update_visualization()
            
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректные данные распределенной нагрузки")
    
    def remove_boundary_condition(self):
        """Удаление граничного условия"""
        if not self.boundary_conditions:
            messagebox.showinfo("Информация", "Нет закрепленных опор для удаления")
            return
        
        # окно выбора опоры для удаления
        select_window = tk.Toplevel(self.root)
        select_window.title("Удаление опоры")
        select_window.geometry("300x150")
        select_window.transient(self.root)
        select_window.grab_set()
        
        ttk.Label(select_window, text="Выберите опору для удаления:").pack(pady=10)
        
        # Выпадающий список с опорами
        bc_var = tk.StringVar()
        bc_combo = ttk.Combobox(select_window, textvariable=bc_var, state="readonly")
        bc_combo['values'] = self.boundary_conditions
        if self.boundary_conditions:
            bc_combo.set(self.boundary_conditions[0])
        bc_combo.pack(pady=5)
        
        def confirm_remove():
            try:
                node_id = int(bc_var.get())
                self.boundary_conditions.remove(node_id)
                self.update_visualization()
                select_window.destroy()
                messagebox.showinfo("Успех", f"Опора в узле {node_id} удалена")
            except (ValueError, AttributeError):
                messagebox.showerror("Ошибка", "Выберите опору для удаления")
        
        ttk.Button(select_window, text="Удалить", command=confirm_remove).pack(pady=5)
        ttk.Button(select_window, text="Отмена", command=select_window.destroy).pack(pady=5)

    def remove_nodal_load(self):
        """Удаление сосредоточенной нагрузки"""
        if not self.nodal_loads:
            messagebox.showinfo("Информация", "Нет сосредоточенных нагрузок для удаления")
            return
        
        select_window = tk.Toplevel(self.root)
        select_window.title("Удаление сосредоточенной нагрузки")
        select_window.geometry("350x200")
        select_window.transient(self.root)
        select_window.grab_set()
        
        ttk.Label(select_window, text="Выберите нагрузку для удаления:").pack(pady=10)
        
        # список нагрузок для выбора
        load_options = []
        for load in self.nodal_loads:
            direction = "→" if load['force'] > 0 else "←"
            load_options.append(f"Узел {load['node_id']}: F={load['force']}Н {direction}")
        
        load_var = tk.StringVar()
        load_combo = ttk.Combobox(select_window, textvariable=load_var, state="readonly", width=30)
        load_combo['values'] = load_options
        if load_options:
            load_combo.set(load_options[0])
        load_combo.pack(pady=5)
        
        def confirm_remove():
            selected_index = load_combo.current()
            if selected_index >= 0:
                removed_load = self.nodal_loads.pop(selected_index)
                self.update_visualization()
                select_window.destroy()
                messagebox.showinfo("Успех", f"Нагрузка F={removed_load['force']}Н в узле {removed_load['node_id']} удалена")
            else:
                messagebox.showerror("Ошибка", "Выберите нагрузку для удаления")
        
        ttk.Button(select_window, text="Удалить", command=confirm_remove).pack(pady=5)
        ttk.Button(select_window, text="Отмена", command=select_window.destroy).pack(pady=5)

    def remove_distributed_load(self):
        """Удаление распределенной нагрузки"""
        if not self.distributed_loads:
            messagebox.showinfo("Информация", "Нет распределенных нагрузок для удаления")
            return
        
        select_window = tk.Toplevel(self.root)
        select_window.title("Удаление распределенной нагрузки")
        select_window.geometry("350x200")
        select_window.transient(self.root)
        select_window.grab_set()
        
        ttk.Label(select_window, text="Выберите нагрузку для удаления:").pack(pady=10)
        
        # список распределенных нагрузок для выбора
        load_options = []
        for load in self.distributed_loads:
            direction = "↑" if load['q'] > 0 else "↓"
            load_options.append(f"Стержень {load['element_id']}: q={load['q']}Н/м {direction}")
        
        load_var = tk.StringVar()
        load_combo = ttk.Combobox(select_window, textvariable=load_var, state="readonly", width=30)
        load_combo['values'] = load_options
        if load_options:
            load_combo.set(load_options[0])
        load_combo.pack(pady=5)
        
        def confirm_remove():
            selected_index = load_combo.current()
            if selected_index >= 0:
                removed_load = self.distributed_loads.pop(selected_index)
                self.update_visualization()
                select_window.destroy()
                messagebox.showinfo("Успех", f"Нагрузка q={removed_load['q']}Н/м на стержне {removed_load['element_id']} удалена")
            else:
                messagebox.showerror("Ошибка", "Выберите нагрузку для удаления")
        
        ttk.Button(select_window, text="Удалить", command=confirm_remove).pack(pady=5)
        ttk.Button(select_window, text="Отмена", command=select_window.destroy).pack(pady=5)

    def validate_data(self):
        errors = []
        warnings = []
        
        # Проверка узлов
        if not self.nodes:
            errors.append("Не добавлено ни одного узла")
        
        # Проверка что узлы в разных точках
        x_coords = [node['x'] for node in self.nodes]
        if len(x_coords) != len(set(x_coords)):
            # дублирующиеся координаты
            from collections import Counter
            coord_count = Counter(x_coords)
            duplicates = [coord for coord, count in coord_count.items() if count > 1]
            errors.append(f"Обнаружены узлы в одинаковых точках: {duplicates}")
        
        # Проверка стержней
        if not self.elements:
            errors.append("Не добавлено ни одного стержня")
        
        # Проверка геометрических параметров стержней
        for element in self.elements:
            if element['length'] <= 0:
                errors.append(f"Стержень {element['id']} имеет нулевую или отрицательную длину")
            if element['area'] <= 0:
                errors.append(f"Стержень {element['id']} имеет нулевую или отрицательную площадь")
            if element['youngs_modulus'] <= 0:
                errors.append(f"Стержень {element['id']} имеет нулевой или отрицательный модуль Юнга")
            if element['allowable_stress'] <= 0:
                errors.append(f"Стержень {element['id']} имеет нулевое или отрицательное допускаемое напряжение")
        
        # Проверка координат узлов
        x_coords = [node['x'] for node in self.nodes]
        if len(x_coords) > 1 and max(x_coords) - min(x_coords) <= 0:
            warnings.append("Все узлы имеют одинаковые координаты")
        
        # Проверка граничных условий
        if not self.boundary_conditions:
            warnings.append("Не заданы граничные условия (система может быть неустойчивой)")
        
        # Проверка связности
        node_ids = {node['id'] for node in self.nodes}
        used_nodes = set()
        for element in self.elements:
            used_nodes.update(element['node_ids'])
        
        isolated_nodes = node_ids - used_nodes
        if isolated_nodes:
            warnings.append(f"Обнаружены изолированные узлы: {isolated_nodes}")
        
        # Проверка нагрузок
        for load in self.nodal_loads:
            if load['node_id'] not in node_ids:
                errors.append(f"Нагрузка приложена к несуществующему узлу {load['node_id']}")
        
        for load in self.distributed_loads:
            if not any(element['id'] == load['element_id'] for element in self.elements):
                errors.append(f"Распределенная нагрузка приложена к несуществующему стержню {load['element_id']}")
        
        # Вывод результатов проверки
        if errors:
            messagebox.showerror("Ошибки валидации", "\n".join(errors))
        elif warnings:
            messagebox.showwarning("Предупреждения", "\n".join(warnings))
        else:
            messagebox.showinfo("Проверка пройдена", "Все данные корректны!")
    
    def save_project(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            project_data = {
                "nodes": self.nodes,
                "elements": self.elements,
                "boundary_conditions": self.boundary_conditions,
                "nodal_loads": self.nodal_loads,
                "distributed_loads": self.distributed_loads
            }
            
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(project_data, f, indent=2, ensure_ascii=False)
                messagebox.showinfo("Успех", f"Проект сохранен в {filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить файл: {str(e)}")
    
    def load_project(self):
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    project_data = json.load(f)
                
                # Очистка текущих данных
                self.nodes.clear()
                self.elements.clear()
                self.boundary_conditions.clear()
                self.nodal_loads.clear()
                self.distributed_loads.clear()
                
                # Загрузка новых данных
                self.nodes = project_data.get("nodes", [])
                self.elements = project_data.get("elements", [])
                self.boundary_conditions = project_data.get("boundary_conditions", [])
                self.nodal_loads = project_data.get("nodal_loads", [])
                self.distributed_loads = project_data.get("distributed_loads", [])
                
                self.update_visualization()
                
                messagebox.showinfo("Успех", f"Проект загружен из {filename}")
                
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить файл: {str(e)}")
    
    def clear_all(self):
        """Очистка всех данных с подтверждением"""
        result = messagebox.askyesno(
            "Подтверждение очистки",
            "Вы точно хотите очистить все данные?\n\n"
            "Это действие удалит:\n"
            "• Все узлы\n"
            "• Все стержни\n"
            "• Все опоры\n"
            "• Все нагрузки\n\n"
            "Отменить это действие будет невозможно.",
            icon='warning'
        )
        
        if result:
            self.nodes.clear()
            self.elements.clear()
            self.boundary_conditions.clear()
            self.nodal_loads.clear()
            self.distributed_loads.clear()
            self.update_visualization()
            messagebox.showinfo("Успех", "Все данные очищены!")
    
    def update_visualization(self):
        
        self.canvas.delete("all")
        
        self.info_text.delete(1.0, tk.END)
        
        if not self.nodes:
            # Если нет узлов
            self.canvas.create_text(300, 150, text="Добавьте узлы и стержни для визуализации", 
                                font=("Arial", 12), fill="gray")
            self.info_text.insert(tk.END, "Нет данных о стержнях")
            return
        
        # диапазон координат для масштабирования
        x_coords = [node['x'] for node in self.nodes]
        min_x, max_x = min(x_coords), max(x_coords)
        
        # Параметры отрисовки с учетом масштаба
        canvas_width = self.canvas.winfo_width() or 800
        canvas_height = self.canvas.winfo_height() or 400
        
        
        if max_x - min_x > 0:
            base_scale = min(canvas_width * 0.8 / (max_x - min_x), 100)
        else:
            base_scale = 50  
        
        scale = base_scale * self.scale_factor
        
        # изображение с учетом смещения
        content_width = (max_x - min_x) * scale if max_x - min_x > 0 else 100
        content_height = 200 * self.scale_factor

        center_x = canvas_width / 2 + self.offset_x
        center_y = canvas_height / 2 + self.offset_y
        
        # Функция для преобразования координат
        def to_canvas_x(x):
            if max_x - min_x > 0:
                return center_x + (x - (min_x + max_x) / 2) * scale
            else:
                
                node_index = x_coords.index(x)
                return center_x + (node_index - len(x_coords)/2) * 50 * self.scale_factor
        
        def to_canvas_y(y_offset=0):
            return center_y + y_offset * scale
        
        y_position = to_canvas_y()
        
        # стержни 
        for element in self.elements:
            try:
                node1 = next(node for node in self.nodes if node['id'] == element['node_ids'][0])
                node2 = next(node for node in self.nodes if node['id'] == element['node_ids'][1])
                
                x1 = to_canvas_x(node1['x'])
                x2 = to_canvas_x(node2['x'])
                
                line_width = max(1, int(3 * self.scale_factor))
                self.canvas.create_line(x1, y_position, x2, y_position, 
                                    width=line_width, fill="blue")
                
                mid_x = (x1 + x2) / 2
                font_size = max(8, int(10 * self.scale_factor))
                self.canvas.create_text(mid_x, y_position - 20 * self.scale_factor, 
                                    text=f"Стержень {element['id']}", 
                                    font=("Arial", font_size), fill="blue")
                
            except StopIteration:
                continue
        
        # узлы 
        node_size = max(3, int(5 * self.scale_factor))
        for node in self.nodes:
            x = to_canvas_x(node['x'])
            
            if node['id'] in self.boundary_conditions:
                # Опора - треугольник
                triangle_size = 10 * self.scale_factor
                self.canvas.create_polygon(
                    x, y_position,
                    x - triangle_size, y_position + triangle_size * 2,
                    x + triangle_size, y_position + triangle_size * 2,
                    fill="red", outline="black"
                )
               
                self.canvas.create_text(x, y_position - 35 * self.scale_factor, 
                                    text=f"Узел {node['id']}", 
                                    font=("Arial", max(8, int(9 * self.scale_factor))), 
                                    fill="red")
            else:
               
                self.canvas.create_oval(x-node_size, y_position-node_size, 
                                    x+node_size, y_position+node_size, 
                                    fill="black")
                
                self.canvas.create_text(x, y_position - 20 * self.scale_factor, 
                                    text=f"Узел {node['id']}", 
                                    font=("Arial", max(8, int(9 * self.scale_factor))), 
                                    fill="black")
        
        # сосредоточенные нагрузки
        for load in self.nodal_loads:
            try:
                node = next(node for node in self.nodes if node['id'] == load['node_id'])
                x = to_canvas_x(node['x'])
                force = load['force']
                
                if force != 0:
                    arrow_length = 30 * self.scale_factor
                    if force > 0:
                        self.canvas.create_line(x, y_position, x+arrow_length, y_position, 
                                            arrow=tk.LAST, width=2, fill="red")
                        self.canvas.create_text(x+arrow_length+15*self.scale_factor, 
                                            y_position-10*self.scale_factor, 
                                            text=f"F={force}H", 
                                            font=("Arial", max(6, int(8 * self.scale_factor))), 
                                            fill="red")
                    else:
                        self.canvas.create_line(x, y_position, x-arrow_length, y_position, 
                                            arrow=tk.LAST, width=2, fill="red")
                        self.canvas.create_text(x-arrow_length-15*self.scale_factor, 
                                            y_position-10*self.scale_factor, 
                                            text=f"F={force}H", 
                                            font=("Arial", max(6, int(8 * self.scale_factor))), 
                                            fill="red")
                        
            except StopIteration:
                continue
        
        # распределенные нагрузки
        for load in self.distributed_loads:
            try:
                element = next(element for element in self.elements if element['id'] == load['element_id'])
                node1 = next(node for node in self.nodes if node['id'] == element['node_ids'][0])
                node2 = next(node for node in self.nodes if node['id'] == element['node_ids'][1])
                
                x1 = to_canvas_x(node1['x'])
                x2 = to_canvas_x(node2['x'])
                
                q_value = load['q']
                arrow_count = max(3, int(5 * self.scale_factor))
                arrow_spacing = 25 * self.scale_factor
                
                # направление нагрузки
                direction = 1 if q_value > 0 else -1
                direction_symbol = "→" if q_value > 0 else "←"
                
                for i in range(arrow_count):
                    
                    t = 0.1 + 0.8 * (i / (arrow_count - 1)) if arrow_count > 1 else 0.5
                    x = x1 + t * (x2 - x1)
                    
                    start_x = x
                    start_y = y_position + arrow_spacing
                    end_x = x + direction * 20 * self.scale_factor
                    end_y = y_position + arrow_spacing
                    
                    self.canvas.create_line(start_x, start_y, end_x, end_y, 
                                        arrow=tk.LAST, width=1, fill="green")
                
                # распределенная нагрузка
                mid_x = (x1 + x2) / 2
                label_y = y_position + arrow_spacing + 15 * self.scale_factor
                    
                self.canvas.create_text(mid_x, label_y, text=f"q={q_value} Н/м {direction_symbol}", 
                                    font=("Arial", max(6, int(8 * self.scale_factor))), fill="green")
                
            except StopIteration:
                continue
        
        # информация о стержнях
        self.info_text.insert(tk.END, "Структура модели:\n\n")
        
        if self.elements:
            for element in self.elements:
                self.info_text.insert(tk.END, f"Стержень № {element['id']}\n")
                self.info_text.insert(tk.END, f"L = {element['length']:.2f} м\n")
                self.info_text.insert(tk.END, f"A = {element['area']} м²\n")
                self.info_text.insert(tk.END, f"E = {element['youngs_modulus']:.2e} Па\n")
                self.info_text.insert(tk.END, f"[σ] = {element['allowable_stress']:.2e} Па\n")
                self.info_text.insert(tk.END, "─" * 30 + "\n\n")
        else:
            self.info_text.insert(tk.END, "Нет данных о стержнях\n")
        
        # область прокрутки
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

def main():
    root = tk.Tk()
    app = RodSystemPreprocessor(root)
    root.mainloop()

if __name__ == "__main__":
    main()
    