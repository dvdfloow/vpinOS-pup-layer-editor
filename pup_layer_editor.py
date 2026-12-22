#!/usr/bin/env python3
"""PuP Pack Layer Editor for VPinOS/Linux. Python 3 + Tkinter; FFmpeg for video and image previews."""
import base64, copy, csv, io, shutil, subprocess, time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

MODES = ["off", "show", "ForceBack", "ForcePop", "ForcePopBack", "ForceOn", "MusicOnly"]
COLORS = ["#2585d8", "#db8b25", "#35a36b", "#9b6bd3", "#d05b79", "#3babb0"]
VIDEO = {".mp4", ".m4v", ".mkv", ".avi", ".mov", ".wmv", ".webm", ".f4v", ".mpg"}
IMAGE = {".png", ".jpg", ".jpeg", ".bmp", ".gif"}
ASPECTS = {"16:9": 16/9, "16:10": 1.6, "4:3": 4/3, "5:4": 1.25, "32:9": 32/9, "9:16": 9/16}
HANDLE = 10

def num(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")

def parse_pos(text):
    p = text.strip().strip('"').split(",")
    try:
        return (p[0].strip(), *map(float, p[1:])) if len(p) == 5 else None
    except ValueError:
        return None

def thumbnail(path, w, h):
    """Create a preview-sized Tk image from an image or video file."""
    if shutil.which("ffmpeg"):
        for seek in (("1", "0") if path.suffix.lower() in VIDEO else ("0",)):
            r = subprocess.run(["ffmpeg", "-v", "error", "-ss", seek, "-i", str(path),
                                "-frames:v", "1", "-vf", f"scale={w}:{h}", "-f", "image2pipe",
                                "-vcodec", "png", "-"], capture_output=True, timeout=20)
            if r.stdout:
                return tk.PhotoImage(data=base64.b64encode(r.stdout))
        raise ValueError("FFmpeg could not generate a preview frame.")
    if path.suffix.lower() in VIDEO:
        raise ValueError("FFmpeg is required to preview video files.")
    try:
        from PIL import Image
    except ImportError:
        raise ValueError("FFmpeg or Pillow is required to resize images.")
    buf = io.BytesIO()
    Image.open(path).convert("RGB").resize((w, h)).save(buf, "PNG")
    return tk.PhotoImage(data=base64.b64encode(buf.getvalue()))

class Editor:
    def __init__(self, root):
        self.root = root
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        root.geometry(f"{min(1320, sw-40)}x{min(850, sh-80)}")
        self.path, self.header, self.rows = None, [], []
        self.selected, self.dirty, self.drag = None, False, None
        self.undo_stack, self.backgrounds, self.cache = [], {}, {}
        self.area = (0, 0, 1, 1)

        bar = ttk.Frame(root, padding=6); bar.pack(fill="x")
        for text, cmd in (("Open…", self.open_file), ("Save", self.save),
                          ("Undo", self.undo), ("Choose Background…", self.choose_bg),
                          ("Clear Background", self.clear_bg)):
            ttk.Button(bar, text=text, command=cmd).pack(side="left", padx=2)
        ttk.Button(bar, text="✕ Exit", command=self.quit).pack(side="right")
        self.view = tk.StringVar(value="2"); self.aspect = tk.StringVar(value="16:9")
        ttk.Label(bar, text="  Preview Screen:").pack(side="left")
        self.view_box = ttk.Combobox(bar, textvariable=self.view, width=5, state="readonly")
        self.view_box.pack(side="left")
        ttk.Label(bar, text="  Aspect Ratio:").pack(side="left")
        box = ttk.Combobox(bar, textvariable=self.aspect, values=list(ASPECTS), width=6, state="readonly")
        box.pack(side="left")
        self.view_box.bind("<<ComboboxSelected>>", lambda e: self.draw())
        box.bind("<<ComboboxSelected>>", lambda e: self.draw())

        self.status = ttk.Label(root, text="Open a screens.pup file.", padding=5)
        self.status.pack(side="bottom", fill="x")
        self.listbox = tk.Listbox(root, width=34, exportselection=False)
        self.listbox.pack(side="left", fill="y", padx=6)
        self.listbox.bind("<<ListboxSelect>>", self.list_select)
        right = ttk.Frame(root); right.pack(side="left", fill="both", expand=True)
        props = ttk.Frame(right); props.pack(fill="x")
        self.vars = {}
        for key, title, width in (("name", "Name", 18), ("mode", "Active", 13), ("ref", "Reference", 6),
                                  ("x", "X %", 7), ("y", "Y %", 7), ("w", "Width %", 7), ("h", "Height %", 7)):
            f = ttk.Frame(props); f.pack(side="left", padx=3)
            ttk.Label(f, text=title).pack(anchor="w")
            v = self.vars[key] = tk.StringVar()
            if key == "mode":
                self.mode_box = ttk.Combobox(f, textvariable=v, values=MODES, width=width, state="readonly")
                self.mode_box.pack()
            else:
                e = ttk.Entry(f, textvariable=v, width=width); e.pack()
                e.bind("<Return>", lambda ev: self.apply())
        btns = ttk.Frame(right); btns.pack(fill="x", pady=4)
        ttk.Button(btns, text="Apply", command=self.apply).pack(side="left", padx=3)
        ttk.Button(btns, text="Add Position", command=self.add_pos).pack(side="left", padx=3)
        ttk.Button(btns, text="Remove Position", command=self.remove_pos).pack(side="left", padx=3)

        self.canvas = tk.Canvas(right, bg="#171a20", highlightthickness=0, takefocus=True)
        self.canvas.pack(fill="both", expand=True, padx=6)
        self.canvas.bind("<Configure>", lambda e: self.draw())
        self.canvas.bind("<Button-1>", self.press)
        self.canvas.bind("<B1-Motion>", self.motion)
        self.canvas.bind("<ButtonRelease-1>", lambda e: setattr(self, "drag", None))
        for key, dx, dy in (("Left", -1, 0), ("Right", 1, 0), ("Up", 0, -1), ("Down", 0, 1)):
            self.canvas.bind(f"<{key}>", lambda e, dx=dx, dy=dy: self.nudge(dx*.1, dy*.1))
            self.canvas.bind(f"<Shift-{key}>", lambda e, dx=dx, dy=dy: self.nudge(dx, dy))
        root.bind("<Control-s>", lambda e: self.save())
        root.bind("<Control-z>", lambda e: self.undo())
        root.bind("<Control-q>", lambda e: self.quit())
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self.title()

    # ---------- Data ----------
    def get(self, i, key):
        c = self.header.index(key)
        return self.rows[i][c].strip() if c < len(self.rows[i]) else ""

    def put(self, i, key, value):
        c = self.header.index(key)
        row = self.rows[i]
        row.extend([""] * (c + 1 - len(row)))
        row[c] = value

    def pos(self, i):
        return parse_pos(self.get(i, "CustomPos"))

    def change(self, i, values):
        if all(self.get(i, k) == v for k, v in values.items()):
            return
        self.undo_stack.append(copy.deepcopy(self.rows))
        for k, v in values.items():
            self.put(i, k, v)
        self.dirty = True
        self.title()

    def title(self):
        self.root.title(f"PuP Layer Editor – {self.path or 'keine Datei'}{' *' if self.dirty else ''}")

    def confirm_discard(self):
        if not self.commit():
            return False
        if not self.dirty:
            return True
        answer = messagebox.askyesnocancel("Unsaved Changes", "Save your changes?")
        return False if answer is None else (self.save() if answer else True)

    def open_file(self):
        if not self.confirm_discard():
            return
        p = filedialog.askopenfilename(filetypes=[("PuP files", "*.pup"), ("All files", "*")])
        if not p:
            return
        try:
            raw = Path(p).read_bytes()
            encoding = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
            try:
                text = raw.decode(encoding)
            except UnicodeDecodeError:
                encoding = "cp1252"; text = raw.decode(encoding)
            data = [r for r in csv.reader(io.StringIO(text, newline="")) if r]
            missing = {"ScreenNum", "ScreenDes", "PlayList", "PlayFile", "Active", "CustomPos"} - set(data[0] if data else [])
            if missing:
                raise ValueError("Missing columns: " + ", ".join(sorted(missing)))
        except Exception as e:
            return messagebox.showerror("Could not open file", str(e))
        self.path, self.header, self.rows = Path(p), data[0], data[1:]
        self.encoding, self.newline = encoding, "\r\n" if "\r\n" in text else "\n"
        self.selected, self.dirty = None, False
        self.undo_stack, self.backgrounds, self.cache = [], {}, {}
        nums = {self.get(i, "ScreenNum") for i in range(len(self.rows))}
        nums |= {self.pos(i)[0] for i in range(len(self.rows)) if self.pos(i)}
        self.view_box["values"] = sorted(nums, key=lambda n: (len(n), n))
        self.view.set("2" if "2" in nums else next(iter(nums), ""))
        self.refresh(); self.title()
        self.status.config(text=f"{len(self.rows)} layers loaded.")

    def save(self):
        if not self.path or not self.commit():
            return False
        try:
            backup = f"{self.path}.{time.strftime('%Y%m%d-%H%M%S')}.bak"
            if not Path(backup).exists():
                shutil.copy2(self.path, backup)
            out = io.StringIO()
            csv.writer(out, lineterminator=self.newline).writerows([self.header] + self.rows)
            self.path.write_bytes(out.getvalue().encode(self.encoding))
        except Exception as e:
            messagebox.showerror("Could not save file", str(e))
            return False
        self.dirty = False; self.title()
        self.status.config(text=f"Saved. Backup: {Path(backup).name}")
        return True

    def quit(self):
        if self.confirm_discard():
            self.root.destroy()

    def undo(self):
        if not self.undo_stack:
            return
        self.rows = self.undo_stack.pop()
        self.dirty = True; self.title(); self.refresh(); self.load_fields()

    # ---------- Selection and fields ----------
    def refresh(self):
        top = self.listbox.yview()[0]
        self.listbox.delete(0, "end")
        for i in range(len(self.rows)):
            mark = "▣" if self.pos(i) else " "
            self.listbox.insert("end", f"{self.get(i,'ScreenNum'):>3} {mark} {self.get(i,'ScreenDes')} [{self.get(i,'Active')}]")
        if self.selected is not None:
            self.listbox.selection_set(self.selected)
        self.listbox.yview_moveto(top)
        self.draw()

    def field_values(self):
        return {k: v.get().strip() for k, v in self.vars.items()}

    def load_fields(self):
        i = self.selected
        if i is None:
            return
        p = self.pos(i)
        mode = self.get(i, "Active")
        self.mode_box["values"] = MODES if mode in MODES else MODES + [mode]
        values = [self.get(i, "ScreenDes"), mode] + ([p[0]] + [num(n) for n in p[1:]] if p else [""] * 5)
        for var, value in zip(self.vars.values(), values):
            var.set(value)
        self.loaded = self.field_values()

    def commit(self):
        """Write only fields that have actually changed to the row."""
        if self.selected is None:
            return True
        now = self.field_values()
        if now == self.loaded:
            return True
        values = {}
        if now["name"] != self.loaded["name"]:
            values["ScreenDes"] = now["name"]
        if now["mode"] != self.loaded["mode"]:
            values["Active"] = now["mode"]
        if any(now[k] != self.loaded[k] for k in ("ref", "x", "y", "w", "h")):
            try:
                ref = str(int(now["ref"]))
                x, y, w, h = (float(now[k].replace(",", ".")) for k in "xywh")
                if w <= 0 or h <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid Values", "Reference, X, Y, width and height must be numeric (width and height must be greater than 0).")
                return False
            values["CustomPos"] = ",".join([ref] + [num(n) for n in (x, y, w, h)])
        self.change(self.selected, values)
        self.loaded = now
        return True

    def apply(self):
        if self.selected is not None and self.commit():
            if self.pos(self.selected):
                self.view.set(self.pos(self.selected)[0])
            self.load_fields(); self.refresh()

    def select(self, i):
        if not self.commit():
            return self.refresh()
        self.selected = i
        self.view.set(self.pos(i)[0] if self.pos(i) else self.get(i, "ScreenNum"))
        self.load_fields(); self.refresh(); self.listbox.see(i)

    def list_select(self, _e):
        sel = self.listbox.curselection()
        if sel and sel[0] != self.selected:
            self.select(sel[0])

    def add_pos(self):
        i = self.selected
        if i is None or not self.commit() or self.pos(i):
            return
        ref = self.view.get()
        self.change(i, {"CustomPos": f"{ref},10,10,30,20"})
        self.load_fields(); self.refresh()

    def remove_pos(self):
        if self.selected is not None and self.commit():
            self.change(self.selected, {"CustomPos": ""})
            self.load_fields(); self.refresh()

    # ---------- Background ----------
    def find_bg(self, screen):
        if screen in self.backgrounds:
            return self.backgrounds[screen]
        found = None
        for i in range(len(self.rows)):
            if self.get(i, "ScreenNum") != screen or not self.get(i, "PlayList"):
                continue
            folder = self.path.parent / self.get(i, "PlayList")
            wanted = self.get(i, "PlayFile")
            if wanted and (folder / wanted).is_file():
                found = folder / wanted
            elif folder.is_dir():
                found = next((f for f in sorted(folder.iterdir())
                              if f.suffix.lower() in VIDEO | IMAGE), None)
        self.backgrounds[screen] = found
        return found

    def choose_bg(self):
        if not self.path:
            return
        types = " ".join("*" + s + " *" + s.upper() for s in sorted(VIDEO | IMAGE))
        p = filedialog.askopenfilename(initialdir=self.path.parent,
                                       filetypes=[("Images/Videos", types), ("All files", "*")])
        if p:
            self.backgrounds[self.view.get()] = Path(p)
            self.cache = {}; self.draw()

    def clear_bg(self):
        self.backgrounds[self.view.get()] = None
        self.draw()

    # ---------- Rendering and mouse interaction ----------
    def box(self, i):
        ox, oy, w, h = self.area
        _, x, y, bw, bh = self.pos(i)
        return ox + x*w/100, oy + y*h/100, ox + (x+bw)*w/100, oy + (y+bh)*h/100

    def visible(self):
        return [i for i in range(len(self.rows)) if self.pos(i) and self.pos(i)[0] == self.view.get()]

    def draw(self):
        c = self.canvas; c.delete("all")
        cw, ch, ratio = max(c.winfo_width(), 50), max(c.winfo_height(), 50), ASPECTS[self.aspect.get()]
        w = int(min(cw, ch*ratio)); h = int(w/ratio)
        ox, oy = (cw-w)//2, (ch-h)//2
        self.area = (ox, oy, w, h)
        c.create_rectangle(ox, oy, ox+w, oy+h, fill="#000", outline="#888")
        if not self.path:
            return
        bg = self.find_bg(self.view.get())
        note = f"Screen {self.view.get()} · no background"
        if bg:
            key = (bg, w, h)
            if key not in self.cache:
                try:
                    self.cache = {key: thumbnail(bg, w, h)}
                except Exception as e:
                    self.cache = {key: str(e)}
            img = self.cache[key]
            if isinstance(img, str):
                note = img
            else:
                c.create_image(ox, oy, image=img, anchor="nw")
                note = f"Screen {self.view.get()} · {bg.name}"
        c.create_text(ox+8, oy+8, text=note, fill="yellow", anchor="nw")
        # Draw the selected layer last so it appears on top
        for i in sorted(self.visible(), key=lambda i: i == self.selected):
            x1, y1, x2, y2 = self.box(i)
            sel = i == self.selected
            color = "#888" if self.get(i, "Active").lower() in ("off", "") else COLORS[i % len(COLORS)]
            c.create_rectangle(x1, y1, x2, y2, outline="white" if sel else color, width=3 if sel else 2,
                               fill=color, stipple="gray12")
            c.create_text(x1+5, y2-5 if sel else y1+5, anchor="sw" if sel else "nw", fill="white",
                          text=f"{self.get(i,'ScreenNum')}: {self.get(i,'ScreenDes')}")
            if sel:
                c.create_rectangle(x2-HANDLE, y2-HANDLE, x2+HANDLE, y2+HANDLE, fill="white")

    def press(self, e):
        self.canvas.focus_set(); self.drag = None
        def inside(i, pad=0):
            x1, y1, x2, y2 = self.box(i)
            return x1-pad <= e.x <= x2+pad and y1-pad <= e.y <= y2+pad
        shown, mode, hit = self.visible(), "move", None
        s = self.selected
        if s in shown:
            _, _, x2, y2 = self.box(s)
            if abs(e.x-x2) <= HANDLE*1.5 and abs(e.y-y2) <= HANDLE*1.5:
                hit, mode = s, "size"
            elif inside(s):
                hit = s
        if hit is None:
            hits = [i for i in shown if self.get(i, "Active").lower() not in ("off", "") and inside(i)]
            if not hits:
                return
            hit = min(hits, key=lambda i: self.pos(i)[3] * self.pos(i)[4])
            self.select(hit)
        if not self.commit():
            return
        self.drag = (mode, e.x, e.y, self.pos(hit)[1:], copy.deepcopy(self.rows))

    def set_rect(self, mode, start, dx, dy):
        x, y, w, h = start
        if mode == "move":
            x, y = max(0, min(100-w, x+dx)), max(0, min(100-h, y+dy))
        else:
            w, h = max(.5, min(100-x, w+dx)), max(.5, min(100-y, h+dy))
        i = self.selected
        self.put(i, "CustomPos", ",".join([self.pos(i)[0]] + [num(n) for n in (x, y, w, h)]))
        self.dirty = True; self.title(); self.load_fields(); self.draw()

    def motion(self, e):
        if not self.drag:
            return
        mode, sx, sy, start, before = self.drag
        if before is not None:  # One drag operation creates one undo step
            self.undo_stack.append(before)
            self.drag = (mode, sx, sy, start, None)
        self.set_rect(mode, start, (e.x-sx)/self.area[2]*100, (e.y-sy)/self.area[3]*100)

    def nudge(self, dx, dy):
        i = self.selected
        if i is not None and self.commit() and self.pos(i):
            self.undo_stack.append(copy.deepcopy(self.rows))
            self.set_rect("move", self.pos(i)[1:], dx, dy)

if __name__ == "__main__":
    root = tk.Tk()
    Editor(root)
    root.mainloop()
