import pandas
import tkinter as tk
from tkinter import simpledialog, messagebox

NOTES_FILE = "notes.csv"
# Function for loading the actual CSV table into the program for notes #
def load_notes_from_csv():
    try:
        # Had to do a lot of debugging to figure out how to fix an error that was happening while saving and stack overflow said it was because of empty cells in the automatically created CSV this fills the cells with nothing #
        df = pandas.read_csv(NOTES_FILE).fillna("")
        notes = df.set_index("tab_name")["contents"].to_dict()
        return notes
    
# The filenotefounderror makes a new CSV automatically to store data in with the first note being called General #
    except FileNotFoundError:
        print("No notes file found. Creating one now...")
        NoFile_df = pandas.DataFrame({"tab_name": ["General"], "contents": [""]})
        NoFile_df.to_csv(NOTES_FILE, index=False)
        return {"General": ""}

# The function that saves the notes to the file created #
def save_notes_csv(notes):
    try:
        df = pandas.DataFrame(list(notes.items()), columns=["tab_name", "contents"])
        df.to_csv(NOTES_FILE, index=False)
        print("Notes saved.")

# Error exception #
    except Exception as e:
        print(f"Error: {e}")

# creating a new tab function that checks to see if the name already is taken # 
def create_tab(notes, tab_name):
    if tab_name in notes:
        print(f"A tab called '{tab_name}' already exists.")
        return notes

# this is how the new tabs are named #
    notes[tab_name] = ""
    save_notes_csv(notes)
    print(f"Tab '{tab_name}' created.")
    return notes

# delete tab function to get rid of the tab cant delete if only one tab exsists #
def delete_tab(notes, tab_name):
    if len(notes) == 1:
        print("Can't delete the last tab.")
        return notes, tab_name

# this is what trys to delete the tab and switch to a different one automatically #
    try:
        del notes[tab_name]
        save_notes_csv(notes)
        new_active = list(notes.keys())[0]
        print(f"Tab '{tab_name}' deleted. Switched to '{new_active}'.")
        return notes, new_active

# Error which tells you theres no item to load because it doesnt exsist in the CSV #
    except KeyError:
        print(f"Tab '{tab_name}' not found.")
        return notes, tab_name

# loads the notes formating the tab list spot to make the first one active #
notes = load_notes_from_csv()
active_tab = list(notes.keys())[0]

# clears a tabs on the side to make it update when a tabs created or deleted with tkinter #
def refresh_tab_list():
    tab_listbox.delete(0, "end")
    for i, name in enumerate(notes.keys()):
        tab_listbox.insert("end", name)

# Highlighted tab thats active to be more easy to understand #
        if name == active_tab:
            tab_listbox.selection_set(i)

# Clears the text area and fills it with the csvs tab #
def load_note():
    text_area.delete("1.0", "end")
    text_area.insert("1.0", notes.get(active_tab, ""))
    window.title(f"NotesTaker.py — {active_tab}")

# switching tabs function from clicking using tkinter and the buttonns #
def on_tab_click(event):
    global active_tab
    sel = tab_listbox.curselection()
    if not sel:
        return
    chosen = tab_listbox.get(sel[0])
    if chosen != active_tab:
        btn_save()
        active_tab = chosen
        load_note()

# Button to save the different note tabs with a button from tkinter which selects from position 1 in the text to the end of the text area which is what that means -1c deletes a extra space added with tkinter adds by default #
def btn_save():
    notes[active_tab] = text_area.get("1.0", "end-1c")
    save_notes_csv(notes)

#Button that makes creating a tab possible and the simple media log function is with tkinter and gives a little type in box to name the tab #
def btn_new_tab():
    global notes, active_tab
    name = simpledialog.askstring("New Tab", "Enter new tab name:")
    if name:
        notes = create_tab(notes, name.strip())
        active_tab = name.strip()
        refresh_tab_list()
        load_note()

# Button to make deleting a tab possible with added message box secondary confirmation delete window in case something is important #
def btn_delete_tab():
    global notes, active_tab
    confirm = messagebox.askyesno("Delete Tab", f"Delete tab '{active_tab}'?")
    if confirm:
        notes, active_tab = delete_tab(notes, active_tab)
        refresh_tab_list()
        load_note()

# What the bold function actually does #
def btn_bold():
    try:
        start = text_area.index("sel.first")
        end   = text_area.index("sel.last")
# this is the error for when theres an error with a tkinter function so pressing bold with no text does work functionaly #
    except tk.TclError:
        print("Select some text first.")
        return

# if pressed with text in the area for notes without selecting any specific space it inverts whats bold or makes it all bold #
    if "bold" in text_area.tag_names("sel.first"):
        text_area.tag_remove("bold", start, end)
    else:
        text_area.tag_add("bold", start, end)

def on_close():
    btn_save()
    window.destroy()

# window container with tkinter that makes it feel like an app grey color background #
window = tk.Tk()
window.title("Notes App")
window.resizable(True,True)
window.geometry("650x450")
window.configure(bg="grey")

# buttons row on the top with save and bold top right and save and delete top left #
btn_row = tk.Frame(window, bg="grey")
btn_row.pack(fill="x", padx=6, pady=4)
tk.Button(btn_row, text="New Tab",    command=btn_new_tab   ).pack(side="left", padx=2)
tk.Button(btn_row, text="Delete Tab", command=btn_delete_tab).pack(side="left", padx=2)
tk.Button(btn_row, text="Save",       command=btn_save      ).pack(side="right", padx=2)
tk.Button(btn_row, text="Bold",       command=btn_bold      ).pack(side="right", padx=2)

# tabs list left side of the screen and ability to switch tabs by clicking them #
tab_listbox = tk.Listbox(window, width=16)
tab_listbox.pack(side="left", fill="y", padx=(6,0), pady=4)
tab_listbox.bind("<<ListboxSelect>>", on_tab_click)

# text area default fonts and the bold function font change aswell as the ability to select area of text with this using tkinter #
text_area = tk.Text(window, wrap="word", undo=True, font=("Arial", 11))
text_area.pack(side="left", fill="both", expand=True, padx=6, pady=4)
text_area.tag_configure("bold", font=("Arial", 11, "bold"))
text_area.bind("<Control-b>", lambda e: btn_bold())

# load csv and start app #
refresh_tab_list()
load_note()
window.protocol("WM_DELETE_WINDOW", on_close)
window.mainloop()