import tkinter as tk
import tkinter.filedialog as filedialog
import tkinter.messagebox as messagebox
import convertLib as cl
import typing

guiWindow = tk.Tk()

guiWindow.wm_title("gmd2gdlvl+ GUI!")

usedProfile = ""

def handleFileInput() -> None:
    if usedProfile == "": messagebox.showwarning("bro", "Select a profile before setting input and output files.")
    else:
        global inputFile
        ext = cl.conversionInfo[usedProfile][2]
        if ext == "":
            file = filedialog.askdirectory(mustexist=True)
        else:
            file = filedialog.askopenfilename(defaultextension=ext,filetypes=[("GMD File" if ext==".gmd" else "GD Level File",ext)])
        if file is not None: inputFile=file
        inputFileText.configure(text=inputFile)
    
def handleFileOutput() -> None:
    if usedProfile == "": messagebox.showwarning("bro", "Select a profile before setting input and output files.")
    else:
        global outputFile
        ext = cl.conversionInfo[usedProfile][3]
        if ext == "":
            file = filedialog.askdirectory()
        else:
            file = filedialog.asksaveasfilename(defaultextension=ext,filetypes=[("GMD File" if ext==".gmd" else "GD Level File",ext)])
        if file is not None: outputFile=file
        outputFileText.configure(text=outputFile)
        
def conversion() -> None:
    if usedProfile == "" or inputFile == "" or outputFile == "": messagebox.showwarning("bro", "Select a profile, input and output file before converting.")
    typing.cast(typing.Callable,cl.conversionInfo[usedProfile][1])(inputFile, outputFile)
    messagebox.showinfo("Success!", "Files converted!")
    

tk.Label(guiWindow,text="gmd2gdlvl GUI!").pack()
tk.Label(guiWindow,text="by VicDash78. Yes this GUI sucks but I wanted to get this out",font=("Arial",7)).pack()

tk.Frame(guiWindow,background="#575757",height=3).pack(fill="x")

mainFrame = tk.PanedWindow(guiWindow, orient="horizontal")

filesFrame = tk.Frame(mainFrame)

inputFileText = tk.Label(filesFrame,text="No file selected",font=("Arial",7),width=75)
inputFileText.pack()

inputFile = ""
tk.Button(filesFrame,text="Set input",relief="raised", bd=3, command=handleFileInput).pack(side='top',expand=1,fill="both")

outputFileText = tk.Label(filesFrame,text="No file selected",font=("Arial",7),width=75)
outputFileText.pack()

outputFile = ""
tk.Button(filesFrame,text="Set output",relief="raised", bd=3, command=handleFileOutput).pack(side='top',expand=1,fill="both")

filesFrame.pack(side='left',expand=1,fill="both")

optionsFrame = tk.Frame(mainFrame)

for k,v in cl.conversionInfo.items():
    def funct(k=k) -> None:
        global usedProfile, outputFile, inputFile
        usedProfile, outputFile, inputFile = k, "", ""
        inputFileText.configure(text="No file selected" if k not in ["FG","FL"] else "No folder selected")
        outputFileText.configure(text="No file selected" if k not in ["GF","LF"] else "No folder selected")
        for i in optionsFrame.winfo_children(): i.configure(background="#969696" if i.winfo_name() != k.lower() else "#D4D4D4") 
    tk.Button(optionsFrame,text=v[0],name=k.lower(),command=funct,background="#D4D4D4", relief="ridge", bd=3).pack(expand=1,fill="both")

tk.Frame(mainFrame,background="#575757",width=3).pack(side='left',fill="y")

optionsFrame.pack(side='right',expand=1,fill="both")

mainFrame.pack(fill="both",expand=1)

tk.Frame(guiWindow,background="#575757",height=3).pack(fill="x")
tk.Button(guiWindow,text="Convert!", relief="raised", bd=4, command=conversion).pack(side='top',fill="x")

guiWindow.mainloop()