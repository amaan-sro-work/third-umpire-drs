import tkinter as tk
import cv2  
import PIL.Image, PIL.ImageTk  
from functools import partial
import threading


stream = cv2.VideoCapture("clip.mp4")
flag = True


SET_WIDTH = 650
SET_HEIGHT = 368

def resize_frame(frame):

    """Resize pictures if wrong dimensions"""

    return cv2.resize(frame, (SET_WIDTH, SET_HEIGHT))

def show_frame(frame):

    """Convert and show a frame on the canvas"""

    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    frame = resize_frame(frame)
    frame = PIL.ImageTk.PhotoImage(image=PIL.Image.fromarray(frame))
    canvas.image = frame
    canvas.create_image(0, 0, image=frame, anchor=tk.NW)

def play(speed):

    global flag

    print(f"You clicked on play. Speed is {speed}")

    total_frames = int(stream.get(cv2.CAP_PROP_FRAME_COUNT))
    frame1 = stream.get(cv2.CAP_PROP_POS_FRAMES)
    new_frame = frame1 + speed

    if new_frame < 0:
        new_frame = total_frames - 1  
    elif new_frame >= total_frames:
        new_frame = 0  

    stream.set(cv2.CAP_PROP_POS_FRAMES, new_frame)

    grabbed, frame = stream.read()
    if not grabbed:
        return  # to prevent crash

    show_frame(frame)

    if flag:
        canvas.create_text(134, 26, fill="black", font="Times 26 bold", text="Decision Pending")
    flag = not flag

def pending(decision):

    

    def show_pending():
        show_frame(cv2.imread("pending.png"))
        window.after(1500, show_sponsor)  # after 1.5s

    def show_sponsor():
        show_frame(cv2.imread("sponsor.png"))
        window.after(2500, show_result)  # after 2.5s

    def show_result():
        if decision == 'out':
            img = "out.png"
        else:
            img = "not_out.png"
        show_frame(cv2.imread(img))

    show_pending()

def out():
    threading.Thread(target=lambda: pending("out"), daemon=True).start()
    print("Player is out")

def not_out():
    threading.Thread(target=lambda: pending("not out"), daemon=True).start()
    print("Player is not out")


window = tk.Tk()
window.title("Third Umpire Decision Review Kit")


welcome_img = cv2.imread("welcome.png")
welcome_img = cv2.cvtColor(welcome_img, cv2.COLOR_BGR2RGB)
welcome_img = resize_frame(welcome_img)
photo = PIL.ImageTk.PhotoImage(image=PIL.Image.fromarray(welcome_img))

canvas = tk.Canvas(window, width=SET_WIDTH, height=SET_HEIGHT)
canvas.create_image(0, 0, anchor=tk.NW, image=photo)
canvas.pack()


tk.Button(window, text="<< Previous (fast)", width=50, command=partial(play, -25)).pack()
tk.Button(window, text="<< Previous (slow)", width=50, command=partial(play, -2)).pack()
tk.Button(window, text="Next (slow) >>", width=50, command=partial(play, 2)).pack()
tk.Button(window, text="Next (fast) >>", width=50, command=partial(play, 25)).pack()
tk.Button(window, text="Give Out", width=50, command=out).pack()
tk.Button(window, text="Give Not Out", width=50, command=not_out).pack()

window.mainloop()
