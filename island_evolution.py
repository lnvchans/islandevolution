import tkinter as tk
import random
import math

# необходимая теплоизоляция, доступность еды, цвет острова
seasons = {
    'весна': (0.45, 0.90, '#42784c'),
    'лето': (0.15, 0.80, '#7b914a'),
    'осень': (0.55, 0.65, '#997044'),
    'зима': (0.90, 0.48, '#adcbd3'),
    'засуха': (0.20, 0.20, '#a18a55')
}

limit = 100


def start_population():
    return [[random.random(), random.random()] for i in range(60)]


def mutate(value):
    return min(1, max(0, value + random.uniform(-0.15, 0.15)))


def evolve(population, cold, food):
    new = []
    born = 0
    for fur, energy in population:
        fit = 1 - abs(fur - cold)
        chance = 0.4 + 0.5 * fit + 0.15 * energy * (1 - food)
        chance -= 0.1 * energy * food
        if random.random() < min(1, chance):
            new.append([fur, energy])
            birth = food * (0.5 + 0.5 * fit) * (1 - 0.3 * energy)
            if random.random() < birth:
                new.append([mutate(fur), mutate(energy)])
                born += 1

    if len(new) > limit:
        new = random.sample(new, limit)
    lost = len(population) + born - len(new)
    return new, born, lost


def average(population, index):
    if not population:
        return 0
    return sum(p[index] for p in population) / len(population)


def main():
    root = tk.Tk()
    root.title('island evolution')
    root.configure(bg='#14232d')
    root.resizable(False, False)
    population = start_population()
    history = []
    mode = tk.StringVar(value='сезоны')

    tk.Label(root, text='island evolution', font=('Arial', 24, 'bold'),
             bg='#14232d', fg='white').pack(anchor='w', padx=20, pady=(14, 0))
    tk.Label(root, text='меняй климат и наблюдай, какие существа выживают',
             bg='#14232d', fg='#b8cbd1', font=('Arial', 11)).pack(anchor='w', padx=20)

    body = tk.Frame(root, bg='#14232d')
    body.pack(padx=18, pady=14)
    left = tk.Frame(body, bg='#20343f', padx=12, pady=12)
    left.pack(side='left', fill='y')
    tk.Label(left, text='остров', bg='#20343f', fg='white',
             font=('Arial', 16, 'bold')).pack(anchor='w')
    habitat = tk.Label(left, bg='#20343f', fg='#c5dbe2', font=('Arial', 11))
    habitat.pack(anchor='w', pady=(3, 5))
    island = tk.Canvas(left, width=420, height=326, bg='#183d50', highlightthickness=0)
    island.pack()
    tk.Label(left, text='● тонкий мех', bg='#20343f', fg='#64bef1',
             font=('Arial', 11)).pack(anchor='w', pady=(8, 0))
    tk.Label(left, text='● густой мех', bg='#20343f', fg='#ffba60',
             font=('Arial', 11)).pack(anchor='w')
    tk.Label(left, text='размер существа — способность запасать энергию',
             bg='#20343f', fg='#b8cbd1').pack(anchor='w')

    right = tk.Frame(body, bg='#20343f', padx=14, pady=12)
    right.pack(side='left', fill='y', padx=(12, 0))
    stats = tk.Label(right, bg='#20343f', fg='white', font=('Arial', 16, 'bold'),
                     justify='left', anchor='w')
    stats.pack(fill='x')
    env = tk.Label(right, bg='#304650', fg='white', font=('Arial', 11),
                   padx=10, pady=8, justify='left', anchor='w')
    env.pack(fill='x', pady=8)
    genes = tk.Label(right, bg='#20343f', fg='#d9e8ed', font=('Arial', 11),
                     justify='left', anchor='w')
    genes.pack(fill='x')
    delta = tk.Label(right, text='родилось: 0   |   убыло: 0', bg='#20343f', fg='#b8cbd1')
    delta.pack(anchor='w', pady=(5, 12))

    tk.Label(right, text='адаптация к климату, %', bg='#20343f', fg='white',
             font=('Arial', 13, 'bold')).pack(anchor='w')
    graph = tk.Canvas(right, width=350, height=172, bg='#172b36', highlightthickness=0)
    graph.pack(pady=(6, 2))
    tk.Label(right, text='● средняя теплоизоляция', bg='#20343f', fg='#ffba60').pack(anchor='w')
    tk.Label(right, text='— оптимум для среды', bg='#20343f', fg='#a5d9ef').pack(anchor='w')
    tk.Label(right, text='чем ближе линии, тем лучше приспособлена популяция',
             bg='#20343f', fg='#b8cbd1', wraplength=350, justify='left').pack(anchor='w', pady=(5, 0))

    def environment():
        if mode.get() == 'сезоны':
            return list(seasons)[:4][(max(0, len(history)-1) // 4) % 4]
        return mode.get()

    def remember(cold):
        history.append([average(population, 0) * 100, cold * 100])

    def draw():
        name = environment()
        cold, food, ground = seasons[name]
        habitat.config(text=f'{name}   ·   доступность еды: {food:.0%}')
        island.delete('all')
        island.create_oval(9, 9, 411, 317, fill='#b6aa80', outline='')
        island.create_oval(17, 16, 403, 310, fill=ground, outline='')
        for i, (fur, energy) in enumerate(population):
            # расположение только для наглядности, не влияет на отбор
            angle = i * 2.4
            distance = math.sqrt((i + 0.5) / len(population))
            x = 210 + 174 * distance * math.cos(angle)
            y = 163 + 130 * distance * math.sin(angle)
            r = 5 + energy * 5
            color = '#%02x%02x%02x' % (int(100 + 155*fur), int(190 - 12*fur), int(241 - 145*fur))
            island.create_oval(x-r, y-r, x+r, y+r, fill=color, outline='#233746')
            island.create_oval(x-3, y-2, x-1, y, fill='#17313e', outline='')
            island.create_oval(x+1, y-2, x+3, y, fill='#17313e', outline='')

        if not population:
            island.create_text(210, 163, text='популяция вымерла', fill='#14232d', font=('Arial', 16, 'bold'))

        fur = average(population, 0)
        stats.config(text=f'поколение {len(history)-1}   |   {len(population)} / {limit}')
        env.config(text=f'следующая среда: {name}\nоптимальная теплоизоляция: {cold:.0%}')
        genes.config(text=f'средняя теплоизоляция: {fur:.0%}\nсредний запас энергии: {average(population, 1):.0%}')

        graph.delete('all')
        for value in [0, 25, 50, 75, 100]:
            y = 145 - value * 1.25
            graph.create_line(32, y, 335, y, fill='#36505b')
            graph.create_text(16, y, text=str(value), fill='#b8cbd1', font=('Arial', 9))
        recent = history[-25:]
        for index, color in [(1, '#a5d9ef'), (0, '#ffba60')]:
            points = []
            for i, row in enumerate(recent):
                x = 32 + i * 303 / max(1, len(recent)-1)
                y = 145 - row[index] * 1.25
                points.extend([x, y])
            if len(points) > 2:
                graph.create_line(*points, fill=color, width=2, dash=(4, 3) if index == 1 else ())
            else:
                x, y = points
                graph.create_oval(x-3, y-3, x+3, y+3, fill=color, outline='')
        graph.create_text(32, 159, text=str(len(history)-len(recent)), fill='#b8cbd1')
        graph.create_text(335, 159, text=str(len(history)-1), fill='#b8cbd1')

    def step(n):
        born = lost = 0
        for i in range(n):
            if not population:
                break
            cold, food, color = seasons[environment()]
            new, b, d = evolve(population, cold, food)
            population[:] = new
            born += b
            lost += d
            remember(cold)
        delta.config(text=f'родилось: +{born}   |   убыло: −{lost}')
        draw()

    def reset():
        population[:] = start_population()
        history.clear()
        remember(seasons[environment()][0])
        delta.config(text='родилось: 0   |   убыло: 0')
        draw()

    bar = tk.Frame(root, bg='#14232d')
    bar.pack(fill='x', padx=18, pady=(0, 16))
    tk.Label(bar, text='режим климата:', bg='#14232d', fg='white').pack(side='left')
    menu = tk.OptionMenu(bar, mode, 'сезоны', *seasons, command=lambda _: draw())
    menu.config(bg='#304650', fg='white', activebackground='#405b68', activeforeground='white',
                relief='flat', highlightthickness=0)
    menu.pack(side='left', padx=8)
    for title, action in [('1 поколение', lambda: step(1)), ('10 поколений', lambda: step(10)), ('сброс', reset)]:
        tk.Button(bar, text=title, command=action, bg='#69ed91' if title != 'сброс' else '#d2dcdf',
                  fg='#14232d', relief='flat', padx=12, pady=6).pack(side='left', padx=4)
    reset()
    root.mainloop()


if __name__ == '__main__':
    main()
