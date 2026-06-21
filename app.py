import tkinter as tk
from tkinter import messagebox
from duckduckgo_search import DDGS
import webbrowser, pyperclip, speech_recognition as sr, wikipedia

root = tk.Tk()
root.title("AI Search Bot")
root.geometry("900x700")
root.configure(bg="#000000")
history, results, start = [], [], [0]
summary_text = tk.StringVar()

summary_title_label = tk.Label(root, text="Summary:", font=("Segoe UI", 14, "bold"), bg="#000000", fg="#ffffff")
summary_title_label.pack(pady=10, padx=10, anchor="w")

summary_label = tk.Label(root, textvariable=summary_text, wraplength=700, justify="left", bg="#000000", fg="#ffffff", font=("Segoe UI", 11, "italic"))
summary_label.pack(pady=0, padx=10, fill="both", expand=True, anchor="w")

def speak_search():
    r = sr.Recognizer()
    with sr.Microphone() as src:
        try:
            messagebox.showinfo("Listening", "Speak now...")
            query = r.recognize_google(r.listen(src, timeout=5, phrase_time_limit=8))
            entry.delete(0, tk.END)
            entry.insert(0, query)
            search()
        except:
            messagebox.showerror("Voice Error", "Could not recognize voice input.")

def get_summary(topic):
    try:
        return wikipedia.summary(topic, sentences=8)
    except (wikipedia.exceptions.DisambiguationError, wikipedia.exceptions.PageError):
        return "Error: No summary found."
    except Exception as e:
        return f"Error: {str(e)}"

def handle_link(url): webbrowser.open(url)

def display_results():
    for w in result_box.winfo_children(): w.destroy()
    for r in results[start[0]:start[0]+5]:
        card = tk.Frame(result_box, bg="#2e2e2e", bd=2, relief="groove", padx=12, pady=8)
        card.pack(fill="x", padx=10, pady=6)
        tk.Label(card, text=r['title'], font=("Segoe UI", 12, "bold"), bg="#2e2e2e", fg="#ffffff").pack(anchor="w")
        tk.Label(card, text=r['body'][:120] + "...", font=("Segoe UI", 10), bg="#2e2e2e", fg="#dcdcdc").pack(anchor="w")
        btn_frame = tk.Frame(card, bg="#2e2e2e")
        tk.Button(btn_frame, text="Open", command=lambda l=r['href']: handle_link(l), bg="#4caf50", fg="white", font=("Segoe UI", 10, "bold")).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Copy", command=lambda l=r['href']: pyperclip.copy(l), bg="#03a9f4", fg="white", font=("Segoe UI", 10, "bold")).pack(side="left", padx=6)
        btn_frame.pack(anchor="w", pady=4)

def search():
    q = entry.get().strip()
    if not q: return messagebox.showwarning("Input", "Enter a query.")
    history.insert(0, q); del history[5:]; update_history(); start[0] = 0
    try:
        summary_text.set(get_summary(q))
        with DDGS() as ddgs:
            global results
            results = ddgs.text(q, max_results=15)
        display_results()
    except Exception as e:
        messagebox.showerror("Search Error", str(e))

def update_history():
    for w in history_frame.winfo_children(): w.destroy()
    for h in history:
        tk.Button(history_frame, text=h, command=lambda t=h: (entry.delete(0, tk.END), entry.insert(0, t), search()), bg="#616161", fg="#ffffff", font=("Segoe UI", 9, "bold")).pack(side="left", padx=4)

def load_more():
    if start[0] + 5 < len(results): start[0] += 5; display_results()

tk.Label(root, text="AI Search Bot", font=("Segoe UI", 18, "bold"), bg="#000000", fg="white").pack(pady=10)
top = tk.Frame(root, bg="#000000"); top.pack(pady=10)
entry = tk.Entry(top, font=("Segoe UI", 12), width=40, bd=2, relief="solid", bg="#2e2e2e", fg="white"); entry.grid(row=0, column=0, padx=5)
tk.Button(top, text="Search", command=search, bg="#4caf50", fg="white", font=("Helvetica", 12, "bold")).grid(row=0, column=1, padx=5)
tk.Button(top, text="Voice", command=speak_search, bg="#03a9f4", fg="white", font=("Helvetica", 12, "bold")).grid(row=0, column=2, padx=5)
tk.Button(top, text="More", command=load_more, bg="#ff9800", fg="white", font=("Helvetica", 12, "bold")).grid(row=0, column=3, padx=5)

history_frame = tk.Frame(root, bg="#000000"); history_frame.pack(pady=5)
canvas = tk.Canvas(root, bg="#000000", highlightthickness=0)
scroll = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
result_box = tk.Frame(canvas, bg="#000000"); result_box.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
canvas.create_window((0, 0), window=result_box, anchor="nw")
canvas.configure(yscrollcommand=scroll.set)
canvas.pack(side="left", fill="both", expand=True, padx=10)
scroll.pack(side="right", fill="y")

root.mainloop()