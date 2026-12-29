"""Direct vs associative cache mapping simulator. Run: python cache_simulator.py"""
import random
import tkinter as tk
from tkinter import ttk, messagebox


class Cache:
    def __init__(self, lines, block_size, associative, policy="LRU"):
        self.block_size, self.associative, self.policy = block_size, associative, policy
        self.lines = [None] * lines          # each entry holds a block number
        self.loaded = [0] * lines            # time of loading (FIFO)
        self.used = [0] * lines              # time of last use (LRU)
        self.time = self.hits = self.misses = 0

    def access(self, address):
        """Return (hit, line_index, evicted_block)."""
        self.time += 1
        block = address // self.block_size
        if self.associative:
            if block in self.lines:
                i = self.lines.index(block)
            elif None in self.lines:
                i = self.lines.index(None)
            elif self.policy == "Random":
                i = random.randrange(len(self.lines))
            else:
                ages = self.used if self.policy == "LRU" else self.loaded
                i = ages.index(min(ages))
        else:
            i = block % len(self.lines)

        hit = self.lines[i] == block
        evicted = None if hit else self.lines[i]
        if hit:
            self.hits += 1
        else:
            self.misses += 1
            self.lines[i] = block
            self.loaded[i] = self.time
        self.used[i] = self.time
        return hit, i, evicted

    def tag(self, block):
        return block if self.associative else block // len(self.lines)

    def hit_ratio(self):
        total = self.hits + self.misses
        return 100 * self.hits / total if total else 0


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cache mapping simulator")
        self.geometry("900x560")
        self.lines = tk.StringVar(value="4")
        self.block = tk.StringVar(value="1")
        self.policy = tk.StringVar(value="LRU")
        self.sequence = tk.StringVar(value="0, 4, 0, 4, 1, 2, 0, 4")

        top = ttk.Frame(self, padding=10)
        top.pack(fill="x")
        for label, var, values in (("Cache lines", self.lines, (2, 4, 8, 16)),
                                   ("Block size (bytes)", self.block, (1, 2, 4, 8, 16)),
                                   ("Replacement", self.policy, ("LRU", "FIFO", "Random"))):
            ttk.Label(top, text=label).pack(side="left", padx=(8, 4))
            box = ttk.Combobox(top, textvariable=var, values=values, width=7, state="readonly")
            box.pack(side="left")
            box.bind("<<ComboboxSelected>>", lambda e: self.reset())

        row = ttk.Frame(self, padding=(10, 0))
        row.pack(fill="x")
        ttk.Label(row, text="Addresses").pack(side="left", padx=(8, 4))
        entry = ttk.Entry(row, textvariable=self.sequence)
        entry.pack(side="left", fill="x", expand=True)
        entry.bind("<KeyRelease>", lambda e: self.reset())
        for text, command in (("Step", self.step), ("Run all", self.run_all), ("Reset", self.reset)):
            ttk.Button(row, text=text, command=command).pack(side="left", padx=4)

        self.status = ttk.Label(self, padding=10)
        self.status.pack()

        middle = ttk.Frame(self, padding=10)
        middle.pack(fill="both", expand=True)
        self.views = []
        for column, title in enumerate(("Direct mapping", "Associative mapping")):
            frame = ttk.LabelFrame(middle, text=title, padding=8)
            frame.grid(row=0, column=column, sticky="nsew", padx=5)
            middle.columnconfigure(column, weight=1)
            table = ttk.Treeview(frame, columns=("line", "tag", "data"), show="headings", height=16)
            for name, heading in (("line", "Line"), ("tag", "Tag"), ("data", "Addresses stored")):
                table.heading(name, text=heading)
                table.column(name, width=80 if name != "data" else 180, anchor="center")
            table.tag_configure("hit", background="#b7e4c7", foreground="black")
            table.tag_configure("miss", background="#ffc9c9", foreground="black")
            table.pack(fill="both", expand=True)
            stats = ttk.Label(frame, padding=(0, 8))
            stats.pack()
            self.views.append((table, stats))
        middle.rowconfigure(0, weight=1)
        self.reset()

    def reset(self):
        n, b = int(self.lines.get()), int(self.block.get())
        self.caches = [Cache(n, b, False), Cache(n, b, True, self.policy.get())]
        self.position = 0
        self.status.config(text="Press Step to access the first address.")
        for cache, view in zip(self.caches, self.views):
            self.draw(cache, view)

    def addresses(self):
        try:
            values = [int(x, 0) for x in self.sequence.get().replace(",", " ").split()]
            if not values or min(values) < 0:
                raise ValueError
            return values
        except ValueError:
            messagebox.showerror("Check addresses", "Enter whole numbers of 0 or more, e.g. 0, 4, 0x1F")
            return None

    def step(self):
        values = self.addresses()
        if values is None or self.position >= len(values):
            return False
        address = values[self.position]
        self.position += 1
        messages = []
        for name, cache, view in zip(("Direct", "Associative"), self.caches, self.views):
            hit, line, evicted = cache.access(address)
            note = "HIT" if hit else "MISS"
            if evicted is not None:
                note += f" (replaced block {evicted})"
            messages.append(f"{name}: {note}")
            self.draw(cache, view, line, "hit" if hit else "miss")
        self.status.config(text=f"Access {self.position}/{len(values)}, address {address}.   "
                                + "   |   ".join(messages))
        return True

    def run_all(self):
        while self.step():
            pass

    def draw(self, cache, view, active=None, colour=""):
        table, stats = view
        table.delete(*table.get_children())
        for i, block in enumerate(cache.lines):
            if block is None:
                row = (i, "-", "empty")
            else:
                first = block * cache.block_size
                last = first + cache.block_size - 1
                row = (i, cache.tag(block), first if first == last else f"{first} to {last}")
            table.insert("", "end", values=row, tags=(colour,) if i == active else ())
        stats.config(text=f"Hits: {cache.hits}    Misses: {cache.misses}    "
                          f"Hit ratio: {cache.hit_ratio():.1f}%")


if __name__ == "__main__":
    App().mainloop()