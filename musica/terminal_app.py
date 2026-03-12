import tkinter as tk
from tkinter import scrolledtext
import subprocess
import os

class ModernTerminalApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Pro Terminal")
        self.root.geometry("800x600")
        self.root.configure(bg="#1e1e1e")

        # UI Colors
        self.bg_color = "#1e1e1e"
        self.fg_color = "#ffffff"
        self.btn_color = "#333333"
        self.accent_color = "#007acc"

        # --- Sidebar / Button Area ---
        self.sidebar = tk.Frame(root, bg="#252526", width=150)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)

        self.add_sidebar_button("🚀 Run 'ls'", lambda: self.run_custom_command("ls -la"))
        self.add_sidebar_button("📂 Work Dir", lambda: self.run_custom_command("pwd"))
        self.add_sidebar_button("🧹 Clear", self.clear_terminal)
        self.add_sidebar_button("ℹ️ Info", lambda: self.append_output("Terminal App v1.0\nBuilt with Tkinter\n"))

        # --- Main Terminal Area ---
        self.main_frame = tk.Frame(root, bg=self.bg_color)
        self.main_frame.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH, padx=10, pady=10)

        # Output Display
        self.output_area = scrolledtext.ScrolledText(
            self.main_frame, 
            bg="#000000", 
            fg="#00ff00", 
            font=("Consolas", 11),
            insertbackground="white"
        )
        self.output_area.pack(expand=True, fill=tk.BOTH, pady=(0, 10))
        
        # Input Frame
        self.input_frame = tk.Frame(self.main_frame, bg=self.bg_color)
        self.input_frame.pack(fill=tk.X)

        self.prompt_label = tk.Label(self.input_frame, text=">>> ", fg=self.accent_color, bg=self.bg_color, font=("Consolas", 12, "bold"))
        self.prompt_label.pack(side=tk.LEFT)

        self.command_entry = tk.Entry(
            self.input_frame, 
            bg="#3c3c3c", 
            fg="white", 
            insertbackground="white", 
            font=("Consolas", 12),
            borderwidth=0
        )
        self.command_entry.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
        self.command_entry.bind("<Return>", self.execute_command)

        self.append_output("Benvingut a la Terminal Gràfica!\nEscriu una comanda o prem un botó.\n" + "-"*40 + "\n")

    def add_sidebar_button(self, text, command):
        btn = tk.Button(
            self.sidebar, 
            text=text, 
            command=command, 
            bg=self.btn_color, 
            fg="white", 
            relief=tk.FLAT,
            padx=10,
            pady=10,
            activebackground=self.accent_color,
            cursor="hand2"
        )
        btn.pack(fill=tk.X, padx=5, pady=5)

    def append_output(self, text):
        self.output_area.insert(tk.END, text)
        self.output_area.see(tk.END)

    def clear_terminal(self):
        self.output_area.delete('1.0', tk.END)

    def run_custom_command(self, cmd):
        self.append_output(f"\n$ {cmd}\n")
        self.process_command(cmd)

    def execute_command(self, event=None):
        cmd = self.command_entry.get()
        if cmd.strip():
            self.append_output(f"\n$ {cmd}\n")
            self.process_command(cmd)
            self.command_entry.delete(0, tk.END)

    def process_command(self, cmd):
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            if result.stdout:
                self.append_output(result.stdout)
            if result.stderr:
                self.append_output(f"ERROR: {result.stderr}")
        except Exception as e:
            self.append_output(f"CRITICAL ERROR: {str(e)}\n")

if __name__ == "__main__":
    root = tk.Tk()
    app = ModernTerminalApp(root)
    root.mainloop()
