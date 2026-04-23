try:
    import tkinter as tk
    from PIL import Image, ImageDraw, ImageFont, ImageTk
    import math
    import random
except ImportError:
    pass

class ModernPieChart(tk.Canvas):
    def __init__(self, parent, data, width=300, height=220, title="Chart", bg_color="white", text_color="#333333"):
        """
        data: dict {"Label": value, "Label2": value}
        """
        super().__init__(parent, width=width, height=height, bg=bg_color, highlightthickness=0)
        self.data = data
        self.chart_width = width
        self.chart_height = height
        self.title = title
        self.bg_color = bg_color
        self.text_color = text_color
        # Palette: Professional (Vinotinto, Blue, Green, Yellow, etc.)
        self.colors = ["#7A0026", "#2E86DE", "#2ECC71", "#F1C40F", "#9B59B6", "#E67E22", "#34495E", "#E74C3C"]
        
        self.draw_chart()

    def draw_chart(self):
        self.delete("all")
        
        if not self.data or sum(self.data.values()) == 0:
            self.create_text(self.chart_width/2, self.chart_height/2, text="Sin datos", font=('Segoe UI', 10), fill="gray")
            return

        # Title
        self.create_text(self.chart_width/2, 25, text=self.title, font=('Arial', 12, 'bold'), fill="#7A0026")

        # Prep data: limit to top 7, group rest as "Otros"
        sorted_data = sorted(self.data.items(), key=lambda x: x[1], reverse=True)
        plot_data = []
        if len(sorted_data) > 7:
            plot_data = sorted_data[:7]
            others_val = sum(x[1] for x in sorted_data[7:])
            plot_data.append(("Otros", others_val))
        else:
            plot_data = sorted_data

        total = sum(d[1] for d in plot_data)
        start_angle = 90
        
        radius = min(self.chart_width, self.chart_height) * 0.35
        center_x = self.chart_width * 0.32 
        center_y = self.chart_height * 0.58
        
        legend_x = self.chart_width * 0.60
        legend_y = self.chart_height * 0.25
        
        for i, (label, value) in enumerate(plot_data):
            if value == 0: continue
            
            extent = (value / total) * 360
            color = self.colors[i % len(self.colors)]
            percentage = (value / total) * 100
            
            # Draw Slice
            self.create_arc(center_x-radius, center_y-radius, center_x+radius, center_y+radius,
                            start=start_angle, extent=extent, fill=color, outline=self.bg_color, width=1)
            
            # Draw Percentage Label inside or near slice if significant
            if extent > 20:
                mid_angle = math.radians(start_angle + extent/2)
                label_x = center_x + (radius * 0.65) * math.cos(mid_angle)
                label_y = center_y - (radius * 0.65) * math.sin(mid_angle)
                self.create_text(label_x, label_y, text=f"{percentage:.0f}%", fill="white", font=('Arial', 8, 'bold'))

            # Draw Legend
            self.create_rectangle(legend_x, legend_y, legend_x+10, legend_y+10, fill=color, outline="")
            
            display_label = str(label)
            if len(display_label) > 22: display_label = display_label[:20] + ".."
                
            text = f"{display_label}: {int(value)} ({percentage:.1f}%)"
            self.create_text(legend_x+15, legend_y+5, text=text, anchor="w", font=('Arial', 8), fill="#333333")
            
            legend_y += 18
            start_angle += extent

class ModernBarChart(tk.Canvas):
    def __init__(self, parent, data, width=400, height=220, title="Gestión de Memos", bg_color="white", text_color="#7A0026", colors=None, prefix=""):
        """
        data: list of dicts [{"month": "Ene", "total": 10, "answered": 7}, ...]
        """
        super().__init__(parent, width=width, height=height, bg=bg_color, highlightthickness=0)
        self.data = data
        self.width = width
        self.height = height
        self.title = title
        self.bg_color = bg_color
        self.text_color = text_color
        self.bar_colors = colors or ["#7A0026"]
        self.prefix = prefix
        self.draw_chart()

    def draw_chart(self):
        self.delete("all")
        if not self.data:
            self.create_text(self.width/2, self.height/2, text="Sin datos disponibles", fill="gray")
            return

        # Title with accent line
        self.create_text(self.width/2, 25, text=self.title, font=('Arial', 12, 'bold'), fill=self.text_color)
        self.create_line(self.width/2-50, 40, self.width/2+50, 40, fill=self.text_color, width=1)

        margin_left = 60
        margin_bottom = 45
        margin_top = 70
        chart_h = self.height - margin_top - margin_bottom
        chart_w = self.width - margin_left - 30
        
        max_val = max([d['total'] for d in self.data]) if self.data else 1
        if max_val == 0: max_val = 1
        
        # Grid lines
        for i in range(4):
            y_grid = margin_top + (i * chart_h / 3)
            self.create_line(margin_left, y_grid, margin_left + chart_w, y_grid, fill="#EEEEEE", dash=(4, 4))

        n_groups = len(self.data)
        group_width = chart_w / n_groups
        is_grouped = any(d.get('answered', 0) > 0 for d in self.data)
        
        bar_width = group_width * (0.35 if is_grouped else 0.5)
        
        color_total = "#BDC3C7" if is_grouped else self.bar_colors[0]
        color_ans = "#7A0026"   # Vinotinto for answered

        def format_thousands(n):
            return f"{int(n):,}".replace(",", ".")

        for i, d in enumerate(self.data):
            group_x = margin_left + i * group_width
            
            if is_grouped:
                x_total = group_x + (group_width - bar_width*2 - 5) / 2
                x_ans = x_total + bar_width + 5
            else:
                x_total = group_x + (group_width - bar_width) / 2
                x_ans = -100 # Hide

            # 1. Total Bar
            h_total = (d['total'] / max_val) * chart_h
            if h_total > 2:
                # Use individual colors if single bar
                fill_color = color_total if is_grouped else self.bar_colors[i % len(self.bar_colors)]
                self.create_rectangle(x_total, self.height - margin_bottom - h_total, x_total + bar_width, self.height - margin_bottom, 
                                      fill=fill_color, outline="")
                # Value label
                v_tot = f"{self.prefix}{format_thousands(d['total'])}"
                self.create_text(x_total + bar_width/2, self.height - margin_bottom - h_total - 10, text=v_tot, fill="#555", font=('Arial', 8, 'bold'))

            # 2. Answered Bar
            if is_grouped:
                h_ans = (d['answered'] / max_val) * chart_h
                if h_ans > 2:
                    self.create_rectangle(x_ans, self.height - margin_bottom - h_ans, x_ans + bar_width, self.height - margin_bottom, 
                                          fill=color_ans, outline="")
                    # Value label
                    v_ans = f"{self.prefix}{format_thousands(d['answered'])}"
                    self.create_text(x_ans + bar_width/2, self.height - margin_bottom - h_ans - 10, text=v_ans, fill=color_ans, font=('Arial', 8, 'bold'))

            # Month/Category label
            display_text = d['month']
            if len(display_text) > 15: display_text = display_text[:13] + ".."
            self.create_text(group_x + group_width/2, self.height - 20, text=display_text, fill="#333", font=('Arial', 8, 'bold'))

        # Legend at top right
        if is_grouped:
             leg_x = self.width - 120
             leg_y = 50
             self.create_rectangle(leg_x, leg_y, leg_x+10, leg_y+10, fill=color_total, outline="")
             self.create_text(leg_x+15, leg_y+5, text="Total", anchor="w", font=('Arial', 8), fill="#555")
             self.create_rectangle(leg_x+50, leg_y, leg_x+60, leg_y+10, fill=color_ans, outline="")
             self.create_text(leg_x+65, leg_y+5, text="Resp.", anchor="w", font=('Arial', 8), fill="#555")

class MatrixBackground(tk.Canvas):
    def __init__(self, parent, color="#7A0026", bg_color="#0D0004", font_size=16):
        super().__init__(parent, bg=bg_color, highlightthickness=0)
        self.font_size = font_size
        self.columns = 0
        self.drops = []
        self.particles = []
        self.running = False
        self.chars = "ｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ0123456789"
        
        # Paleta Neon Pro (25 niveles para estela ULTRA-tupida)
        self.trail_colors = [
            "#050001", "#080002", "#0B0003", "#0E0004", "#110005",
            "#140006", "#170007", "#1A0008", "#1D0009", "#20000A",
            "#25000C", "#2A000E", "#300010", "#3A0014", "#450018",
            "#55001D", "#6A0022", "#7A0026", "#9A0030", "#B00030",
            "#C40030", "#E6003B", "#FF003F", "#FF809F", "#FFEBEF"
        ]
        
        # Pre-renderización de sprites (DICCIONARIO DE MEMORIA)
        self.sprites = {} # { (char, color): PhotoImage }
        self.render_buffer = None
        self.buffer_photo = None
        self.bg_hex = bg_color
        
        self.bind("<Configure>", self.on_resize)

    def pre_render_sprites(self):
        """Genera sprites en memoria con fuentes que soportan Katakana."""
        try:
            # Lista de fuentes de Windows que SOPORTAN caracteres japoneses (Katakana)
            # msgothic.ttc (MS Gothic), yugothm.ttc (Yu Gothic), meiryo.ttc (Meiryo)
            font_paths = [
                "msgothic.ttc", "msmincho.ttc", "yugothm.ttc", "meiryo.ttc", 
                "simsun.ttc", "arial.ttf"
            ]
            font = None
            for p in font_paths:
                try:
                    # Intentar cargar la fuente. PIL maneja .ttc (colecciones)
                    font = ImageFont.truetype(p, self.font_size)
                    break
                except: continue
            
            if not font: 
                # Si fallan las japonesas, usar Arial pero advertir (o intentar buscar en carpetas comunes)
                try:
                    font = ImageFont.truetype("arial.ttf", self.font_size)
                except:
                    font = ImageFont.load_default()
            
            self.sprites = {}
            for char in self.chars:
                for color in self.trail_colors:
                    # Crear pequeña imagen transparente para el carácter con un poco de padding
                    img = Image.new('RGBA', (self.font_size + 2, self.font_size + 4), (0,0,0,0))
                    draw = ImageDraw.Draw(img)
                    draw.text((1, 0), char, fill=color, font=font)
                    self.sprites[(char, color)] = img
        except:
             pass

    def on_resize(self, event):
        self.width = event.width
        self.height = event.height
        # Aumentar densidad: reducir el divisor para que las columnas solapen ligeramente
        self.columns = (self.width // (self.font_size - 4)) + 1
        self.init_drops()
        # Crear buffer de imagen del tamaño de la pantalla
        self.render_buffer = Image.new('RGB', (self.width, self.height), self.bg_hex)
        self.pre_render_sprites()

    def init_drops(self):
        self.drops = []
        for _ in range(self.columns):
            self.drops.append(self.create_drop())

    def create_drop(self):
        return {
            'pos': random.randint(-120, 0), # Estelas más largas necesitan más margen
            'speed': random.randint(1, 8),   # Mucha más variedad
            'counter': 0,
            'is_dead': False
        }

    def start_animation(self):
        if not self.running:
            if not getattr(self, 'width', None):
                self.update()
                self.width = self.winfo_width()
                self.height = self.winfo_height()
                self.columns = (self.width // self.font_size) + 1
                self.render_buffer = Image.new('RGB', (self.width, self.height), self.bg_hex)
                self.pre_render_sprites()
                self.init_drops()
            self.running = True
            self.animate()

    def create_explosion(self, x, y):
        for _ in range(30): # 30 Partículas masivas
            self.particles.append({
                'x': x, 'y': y,
                'vx': random.uniform(-8, 8),
                'vy': random.uniform(-8, 8),
                'life': 1.0,
                'char': random.choice(self.chars)
            })

    def animate(self):
        if not self.running: return
        
        # Buffer de dibujo limpio para este frame
        draw_buffer = Image.new('RGB', (self.width, self.height), self.bg_hex)
        
        num_colors = len(self.trail_colors)
        spacing = self.font_size + 2 # Espaciado vertical para legibilidad

        for i in range(len(self.drops)):
            drop = self.drops[i]
            if drop['is_dead']: continue
            
            drop['counter'] += 1
            if drop['counter'] >= drop['speed']:
                drop['counter'] = 0
                drop['pos'] += 1
                
                # Explosión de cabecera dinámica
                if drop['pos'] > 15 and random.random() < 0.005:
                    self.create_explosion(i * self.font_size, drop['pos'] * spacing)
                    drop['is_dead'] = True
                    self.after(random.randint(600, 2500), lambda idx=i: self.reset_column(idx))

            if drop['pos'] < 0: continue
            
            x = i * self.font_size
            for j, color in enumerate(self.trail_colors):
                pos_y = drop['pos'] - (num_colors - 1 - j)
                if pos_y < 0: continue
                y = pos_y * spacing
                if y >= self.height: continue
                
                # Solo cambiamos el carácter de la cabecera con mucha frecuencia
                # El rastro es más estable para que sea legible
                char = random.choice(self.chars) if j == (num_colors-1) else self.chars[(i+pos_y)%len(self.chars)]
                
                sprite = self.sprites.get((char, color))
                if sprite:
                    draw_buffer.paste(sprite, (x, y), sprite)

            if (drop['pos'] * self.font_size) > self.height + (num_colors * self.font_size):
                self.drops[i] = self.create_drop()

        # Partículas
        new_particles = []
        for p in self.particles:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['life'] -= 0.04
            if p['life'] > 0:
                idx = int(p['life'] * (num_colors - 1))
                color = self.trail_colors[max(0, idx)]
                char = p['char']
                sprite = self.sprites.get((char, color))
                if sprite:
                    # Escalar sprite según vida
                    sz = int(self.font_size * (0.8 + p['life']))
                    if sz > 5:
                        s_img = sprite.resize((sz, sz), Image.Resampling.LANCZOS)
                        draw_buffer.paste(s_img, (int(p['x']), int(p['y'])), s_img)
                new_particles.append(p)
        self.particles = new_particles

        # Actualizar canvas con una sola operación de imagen
        self.buffer_photo = ImageTk.PhotoImage(draw_buffer)
        self.delete("all")
        self.create_image(0, 0, image=self.buffer_photo, anchor="nw")

        self.after(30, self.animate)

    def reset_column(self, idx):
        if idx < len(self.drops):
            self.drops[idx] = self.create_drop()
