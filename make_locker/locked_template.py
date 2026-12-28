# Template for Encrypted Program
# Just a Launcher
TEMPLATE = r'''import os
import sys
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox
from hashlib import sha256
from Crypto.Cipher import AES

BIN_PATH = %r
EXE_NAME = %r
PASS_HASH = %r
PROCESS_NAME = %r

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

def _run_attrib(args):
    try:
        subprocess.run(
            f'attrib {args}',
            shell=True,
            creationflags=CREATE_NO_WINDOW,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
    except Exception:
        pass

def _is_process_running(proc_name):
    target = proc_name.strip().strip('"').lower()
    if not target:
        return False
    try:
        result = subprocess.run(
            ["tasklist", "/FO", "CSV", "/NH"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="ignore",
            creationflags=CREATE_NO_WINDOW
        )
        if result.returncode != 0:
            return False
        for line in result.stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            if line.startswith('"'):
                name = line.split('","', 1)[0].lstrip('"').strip().lower()
            else:
                name = line.split(",", 1)[0].strip().lower()
            if name == target:
                return True
        return False
    except Exception:
        return False

def decrypt_and_run(passwd):
    if sha256(passwd.encode()).hexdigest() != PASS_HASH:
        return False
    with open(BIN_PATH, "rb") as f:
        data = f.read()
    nonce = data[:16]
    tag = data[16:32]
    ct = data[32:]
    key = sha256(passwd.encode()).digest()
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
    pt = cipher.decrypt_and_verify(ct, tag)
    out_dir = os.path.dirname(os.path.abspath(BIN_PATH))
    exe_path = os.path.join(out_dir, EXE_NAME)
    with open(exe_path, "wb") as f:
        f.write(pt)
    _run_attrib(f'+h "{exe_path}"')
    return exe_path

def run_exe(exe_path, root, status_label):
    subprocess.Popen(
        [exe_path],
        cwd=os.path.dirname(exe_path) or None,
        creationflags=CREATE_NO_WINDOW
    )
    root.withdraw()
    def check_process():
        if _is_process_running(PROCESS_NAME):
            root.after(1000, check_process)
            return
        _run_attrib(f'-h "{exe_path}"')
        try:
            os.remove(exe_path)
        except OSError:
            pass
        root.destroy()
    root.after(3000, check_process)

def main():
    root = tk.Tk()
    root.title("Input Password to Launch %%s" %% EXE_NAME)
    root.resizable(False, False)
    frm = ttk.Frame(root, padding=10)
    frm.pack(fill="both", expand=True)
    ttk.Label(frm, text="Password:").grid(row=0, column=0, sticky="w")
    entry = ttk.Entry(frm, show="*", width=32)
    entry.grid(row=0, column=1, padx=(6, 0))
    entry.focus_set()
    status_label = ttk.Label(frm, text="")
    status_label.grid(row=1, column=0, columnspan=2, sticky="w", pady=(8, 0))
    def on_confirm():
        pw = entry.get()
        try:
            exe_path = decrypt_and_run(pw)
        except Exception as exc:
            messagebox.showerror("Error", str(exc))
            return
        if exe_path is False:
            messagebox.showerror("Error", "Wrong password")
            return
        entry.configure(state="disabled")
        confirm_button.configure(state="disabled")
        cancel_button.configure(state="disabled")
        run_exe(exe_path, root, status_label)
    def on_cancel():
        root.destroy()
    btns = ttk.Frame(frm)
    btns.grid(row=1, column=0, columnspan=2, pady=(10, 0), sticky="e")
    confirm_button = ttk.Button(btns, text="Confirm", command=on_confirm)
    confirm_button.pack(side="left", padx=(0, 6))
    cancel_button = ttk.Button(btns, text="Cancel", command=on_cancel)
    cancel_button.pack(side="left")
    root.bind("<Return>", lambda e: on_confirm())
    root.bind("<Escape>", lambda e: on_cancel())
    root.mainloop()

if __name__ == "__main__":
    main()
'''