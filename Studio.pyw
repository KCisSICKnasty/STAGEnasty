from pathlib import Path
from contextlib import ExitStack
import os
import subprocess
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

sys.path.insert(0, str(Path(__file__).resolve().parent / "tools"))
from asset_sources import ArchiveIndex, profile_sources

BASE = Path(__file__).resolve().parent
SUITE = Path(r"D:\SICKnasty Suite")


def inventory(instance, profile, mod):
    roots, archives = profile_sources(instance, profile, [mod])
    names = set()
    for root in roots:
        for directory, dirs, files in os.walk(root / "meshes"):
            dirs[:] = [d for d in dirs if not (Path(directory) / d).is_junction()]
            for name in files:
                if name.lower().endswith(".nif"):
                    names.add((Path(directory) / name).relative_to(root).as_posix().lower())
    for path in archives:
        if path.stem.lower().endswith(" - main"):
            with ExitStack() as stack:
                archive = ArchiveIndex(path, stack)
                names.update("/".join(key) for key in archive.entries
                             if key[0] == "meshes" and key[-1].endswith(".nif"))
    return sorted(names)


def command(instance, profile, items, scene):
    args = [str(BASE / "STAGEnasty.exe"), "profile", items[0][1], str(scene),
            str(scene.with_suffix(".png")), "--instance", str(instance), "--profile", profile]
    for mod in dict.fromkeys(mod for mod, path in items):
        args.extend(["--mod", mod])
    for mod, path in items[1:]:
        args.extend(["--add", path])
    return args


class Studio:
    def __init__(self, root):
        self.root = root
        self.instance = SUITE
        self.items = []
        self.source = None
        self.last = None
        root.title("STAGEnasty   /   Scene builder")
        root.geometry("1050x630")
        root.minsize(800, 450)
        frame = ttk.Frame(root, padding=20)
        frame.pack(fill="both", expand=True)
        frame.rowconfigure(3, weight=1)
        for i in range(3):
            frame.columnconfigure(i, weight=1, uniform="pane")
        ttk.Label(frame, text="STAGEnasty", font=("Segoe UI", 21, "bold")).grid(row=0, column=0, sticky="w")
        ttk.Button(frame, text="Choose MO2 folder…", command=self.choose).grid(row=0, column=1, sticky="ew", padx=6)
        self.profile = ttk.Combobox(frame, state="readonly")
        self.profile.grid(row=0, column=2, sticky="ew", padx=6)
        self.profile.bind("<<ComboboxSelected>>", self.refresh)
        self.search = tk.StringVar()
        self.search.trace_add("write", self.filter)
        self.mods = []
        self.lists = []
        for i, title in enumerate(["Enabled mods", "Available meshes", "Scene order"]):
            ttk.Label(frame, text=title, font=("Segoe UI", 11, "bold")).grid(row=1, column=i, sticky="w", pady=(20,6))
            box = tk.Listbox(frame, exportselection=False, font=("Segoe UI", 10), borderwidth=0,
                             selectbackground="#17675e", activestyle="none", width=24)
            box.grid(row=3, column=i, sticky="nsew", padx=5, pady=6)
            scroll = ttk.Scrollbar(frame, orient="horizontal", command=box.xview)
            scroll.grid(row=4, column=i, sticky="ew", padx=5)
            box.configure(xscrollcommand=scroll.set)
            self.lists.append(box)
        ttk.Entry(frame, textvariable=self.search).grid(row=2, column=0, sticky="ew", padx=5)
        ttk.Button(frame, text="Add selected mesh →", command=self.add).grid(row=2, column=1, sticky="ew", padx=5)
        ttk.Button(frame, text="Remove selected", command=self.remove).grid(row=2, column=2, sticky="ew", padx=5)
        self.lists[0].bind("<<ListboxSelect>>", self.browse)
        self.lists[1].bind("<Double-Button-1>", self.add)
        self.status = tk.StringVar()
        ttk.Label(frame, textvariable=self.status, wraplength=530).grid(row=5, column=0, columnspan=2, sticky="w", pady=15)
        self.render = ttk.Button(frame, text="Save scene and render…", command=self.save)
        self.render.grid(row=5, column=2, sticky="ew", padx=5)
        self.load()

    def choose(self):
        folder = filedialog.askdirectory()
        if folder:
            self.instance = Path(folder)
            self.load()

    def load(self):
        names = sorted(p.name for p in (self.instance / "profiles").glob("*") if (p / "modlist.txt").exists())
        self.profile["values"] = names
        self.profile.set("Default" if "Default" in names else next(iter(names), ""))
        self.refresh()

    def refresh(self, *_):
        self.items.clear()
        self.lists[2].delete(0, "end")
        self.mods = []
        try:
            lines = (self.instance / "profiles" / self.profile.get() / "modlist.txt").read_text(encoding="utf-8-sig").splitlines()
            self.mods = sorted((s[1:] for s in lines if s.startswith("+")), key=str.casefold)
            self.status.set(f"{len(self.mods)} enabled mods   /   Search by mod name")
        except OSError as error:
            self.status.set(str(error))
        self.filter()

    def filter(self, *_):
        for box in self.lists[:2]:
            box.delete(0, "end")
        self.source = None
        for name in self.mods:
            if self.search.get().casefold() in name.casefold():
                self.lists[0].insert("end", name)

    def browse(self, *_):
        box, meshes, _ = self.lists
        if not box.curselection():
            return
        self.source = box.get(box.curselection()[0])
        meshes.delete(0, "end")
        try:
            paths = inventory(self.instance, self.profile.get(), self.source)
            for path in paths:
                meshes.insert("end", path)
            self.status.set(f"{len(paths)} meshes   /   Double-click to add")
        except Exception as error:
            self.status.set(str(error))

    def add(self, *_):
        box = self.lists[1]
        if self.source and box.curselection():
            path = box.get(box.curselection()[0])
            self.items.append((self.source, path))
            self.lists[2].insert("end", Path(path).name)

    def remove(self):
        box = self.lists[2]
        if box.curselection():
            i = box.curselection()[0]
            self.items.pop(i)
            box.delete(i)

    def save(self):
        if not self.items:
            self.status.set("Add a mesh first.")
            return
        output = filedialog.asksaveasfilename(defaultextension=".blend", filetypes=[("Blender scene", "*.blend")])
        if not output:
            return
        scene = Path(output).resolve()
        if any(scene.is_relative_to(p.resolve()) for p in (SUITE, self.instance)) or any(scene.with_suffix(ext).exists() for ext in [".blend",".png",".log"]):
            messagebox.showerror("Choose a new name", "Use an unused name outside the MO2 folder.")
            return
        try:
            with scene.with_suffix(".log").open("xb") as log:
                job = subprocess.Popen(command(self.instance, self.profile.get(), self.items, scene),
                                       stdout=log, stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
        except OSError as error:
            messagebox.showerror("Capture failed", str(error))
            return
        self.render.state(["disabled"])
        self.status.set("Rendering " + scene.name)
        def poll():
            if job.poll() is None:
                self.root.after(400, poll)
                return
            self.render.state(["!disabled"])
            if job.returncode or not scene.with_suffix(".png").is_file():
                self.status.set("Capture failed. See " + str(scene.with_suffix(".log")))
            else:
                self.status.set("Saved " + str(scene))
                os.startfile(scene.with_suffix(".png"))
        poll()


if __name__ == "__main__":
    root = tk.Tk()
    Studio(root)
    root.mainloop()
