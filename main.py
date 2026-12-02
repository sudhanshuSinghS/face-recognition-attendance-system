############################################# IMPORTING ################################################
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox as mess
import tkinter.simpledialog as tsd
import cv2, os, csv
import numpy as np
from PIL import Image
import pandas as pd
import datetime
import time

BASE_DIR                = os.path.dirname(os.path.abspath(__file__))
TRAINING_IMAGE_LABEL_DIR= os.path.join(BASE_DIR, "TrainingImageLabel")
TRAINING_IMAGE_DIR      = os.path.join(BASE_DIR, "TrainingImage")
STUDENT_DETAILS_DIR     = os.path.join(BASE_DIR, "StudentDetails")
ATTENDANCE_DIR          = os.path.join(BASE_DIR, "Attendance")
PASSWORD_FILE           = os.path.join(TRAINING_IMAGE_LABEL_DIR, "psd.txt")
TRAINER_FILE            = os.path.join(TRAINING_IMAGE_LABEL_DIR, "Trainner.yml")
STUDENT_DETAILS_FILE    = os.path.join(STUDENT_DETAILS_DIR, "StudentDetails.csv")
HAARCASCADE_PATH        = os.path.join(BASE_DIR, "haarcascade_frontalface_default.xml")

import logging
LOG_FILE = os.path.join(BASE_DIR, 'recognizer_debug.log')
logging.basicConfig(level=logging.INFO, filename=LOG_FILE, filemode='a+',
                    format='%(asctime)s %(levelname)s: %(message)s')
logger = logging.getLogger('attendance')

# ─────────────────────────── DESIGN TOKENS ───────────────────────────────────
C = {
    'bg'          : '#080f1e',   # deep navy
    'surface'     : '#0d1b2a',   # card surface
    'surface2'    : '#112233',   # slightly lighter card
    'border'      : '#1e3a52',   # subtle border
    'accent'      : '#00c8a8',   # teal accent
    'accent2'     : '#f59e0b',   # amber accent (register side)
    'danger'      : '#e05c5c',   # soft red
    'header_text' : '#ffffff',
    'label_text'  : '#94afc8',   # muted blue-grey
    'body_text'   : '#dae6f2',
    'entry_bg'    : '#0a1929',
    'entry_fg'    : '#ffffff',
    'tree_bg'     : '#0b1a2d',
    'tree_row'    : '#0f2239',
    'tree_head'   : '#0d1b2a',
    'btn_fg'      : '#ffffff',
    'tag_even'    : '#0f2239',
    'tag_odd'     : '#0b1a2d',
}

FONT_TITLE   = ('Helvetica', 26, 'bold')
FONT_SECTION = ('Helvetica', 13, 'bold')
FONT_LABEL   = ('Helvetica', 11)
FONT_ENTRY   = ('Helvetica', 12)
FONT_BTN     = ('Helvetica', 12, 'bold')
FONT_BTN_SM  = ('Helvetica', 10, 'bold')
FONT_CLOCK   = ('Helvetica', 14, 'bold')
FONT_STATUS  = ('Helvetica', 10)

############################################# HELPERS ################################################

def assure_path_exists(path):
    d = os.path.dirname(path)
    if not os.path.exists(d):
        os.makedirs(d)

def tick():
    clock_var.set(time.strftime('%H:%M:%S'))
    window.after(500, tick)

def refresh_reg_count():
    res = 0
    if os.path.isfile(STUDENT_DETAILS_FILE):
        with open(STUDENT_DETAILS_FILE, 'r') as f:
            res = max(0, (sum(1 for _ in csv.reader(f)) // 2) - 1)
    reg_count_var.set(f"Registered students: {res}")

def set_status(msg, color=None):
    status_var.set(msg)
    status_lbl.config(fg=color or C['accent'])

############################################# PASSWORD ################################################

def save_pass():
    assure_path_exists(TRAINING_IMAGE_LABEL_DIR + os.sep)
    exists1 = os.path.isfile(PASSWORD_FILE)
    if exists1:
        with open(PASSWORD_FILE, "r") as tf:
            key = tf.read()
    else:
        master.destroy()
        new_pas = tsd.askstring('No Password Found', 'Set a new password:', show='*')
        if new_pas is None:
            mess._show(title='Cancelled', message='Password not set.')
        else:
            with open(PASSWORD_FILE, "w") as tf:
                tf.write(new_pas)
            mess._show(title='Password Set', message='New password registered successfully!')
        return
    op   = old.get()
    newp = new.get()
    nnewp= nnew.get()
    if op == key:
        if newp == nnewp:
            with open(PASSWORD_FILE, "w") as tf:
                tf.write(newp)
        else:
            mess._show(title='Mismatch', message='New passwords do not match.')
            return
    else:
        mess._show(title='Wrong Password', message='Old password is incorrect.')
        return
    mess._show(title='Changed', message='Password changed successfully!')
    master.destroy()

def change_pass():
    global master, old, new, nnew
    master = tk.Tk()
    master.geometry("420x200")
    master.resizable(False, False)
    master.title("Change Password")
    master.configure(bg=C['surface'])
    master.grab_set()
    fields = [('Old Password', 0), ('New Password', 55), ('Confirm New', 110)]
    entries = {}
    for label, y in fields:
        tk.Label(master, text=label, bg=C['surface'], fg=C['label_text'],
                 font=FONT_LABEL).place(x=15, y=y + 15)
        e = tk.Entry(master, width=22, fg=C['entry_fg'], bg=C['entry_bg'],
                     insertbackground='white', font=FONT_ENTRY, relief='flat', show='*',
                     highlightthickness=1, highlightcolor=C['accent'],
                     highlightbackground=C['border'])
        e.place(x=185, y=y + 12)
        entries[label] = e
    old, new, nnew = entries['Old Password'], entries['New Password'], entries['Confirm New']
    btn_frame = tk.Frame(master, bg=C['surface'])
    btn_frame.place(x=15, y=160)
    tk.Button(btn_frame, text="Save", command=save_pass, bg=C['accent'],
              fg=C['btn_fg'], font=FONT_BTN_SM, relief='flat', padx=18, pady=4,
              cursor='hand2').pack(side='left', padx=(0, 10))
    tk.Button(btn_frame, text="Cancel", command=master.destroy, bg=C['danger'],
              fg=C['btn_fg'], font=FONT_BTN_SM, relief='flat', padx=14, pady=4,
              cursor='hand2').pack(side='left')
    master.mainloop()

def contact():
    mess._show(title='Contact Us', message="Email us at: Sudhchandravanshi@gmail.com")

############################################# CHECK ##################################################

def check_haarcascadefile():
    if not os.path.isfile(HAARCASCADE_PATH):
        mess._show(title='Missing File', message='Haarcascade XML not found. Please re-download the project.')
        window.destroy()
        return False
    return True

############################################# PSWD GATE ##############################################

def psw():
    assure_path_exists(TRAINING_IMAGE_LABEL_DIR + os.sep)
    if os.path.isfile(PASSWORD_FILE):
        with open(PASSWORD_FILE, "r") as tf:
            key = tf.read()
    else:
        new_pas = tsd.askstring('No Password Found', 'Set a new password below:', show='*')
        if new_pas is None:
            mess._show(title='Cancelled', message='Password not set.')
        else:
            with open(PASSWORD_FILE, "w") as tf:
                tf.write(new_pas)
            mess._show(title='Password Set', message='New password registered!')
        return
    password = tsd.askstring('Password Required', 'Enter password to save profile:', show='*')
    if password == key:
        TrainImages()
    elif password is None:
        pass
    else:
        mess._show(title='Wrong Password', message='Incorrect password.')

############################################# CLEAR ##################################################

def clear():
    txt_id.delete(0, 'end')
    txt_name.delete(0, 'end')
    set_status("Fields cleared.", C['label_text'])

############################################# TAKE IMAGES ############################################

def TakeImages():
    if not check_haarcascadefile():
        return
    columns = ['SERIAL NO.', '', 'ID', '', 'NAME']
    assure_path_exists(STUDENT_DETAILS_DIR + os.sep)
    assure_path_exists(TRAINING_IMAGE_DIR + os.sep)
    serial = 0
    if os.path.isfile(STUDENT_DETAILS_FILE):
        with open(STUDENT_DETAILS_FILE, 'r') as f:
            serial = max(0, sum(1 for _ in csv.reader(f)) // 2)
    else:
        with open(STUDENT_DETAILS_FILE, 'a+') as f:
            csv.writer(f).writerow(columns)
            serial = 1

    Id   = txt_id.get().strip()
    name = txt_name.get().strip()

    if not Id:
        set_status("⚠  Please enter an ID.", C['danger'])
        return
    if not (name.isalpha() or ' ' in name):
        set_status("⚠  Name must contain only letters.", C['danger'])
        return

    set_status("📷  Camera opening — capturing face images …", C['accent'])
    window.update()

    cam      = cv2.VideoCapture(0)
    detector = cv2.CascadeClassifier(HAARCASCADE_PATH)
    sampleNum = 0

    while True:
        ret, img = cam.read()
        if not ret:
            continue
        gray  = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = detector.detectMultiScale(gray, 1.3, 5)
        for (x, y, w, h) in faces:
            cv2.rectangle(img, (x, y), (x+w, y+h), (0, 200, 168), 2)
            sampleNum += 1
            path = os.path.join(TRAINING_IMAGE_DIR,
                                f"{name}.{serial}.{Id}.{sampleNum}.jpg")
            cv2.imwrite(path, gray[y:y+h, x:x+w])
            cv2.putText(img, f"Capturing {sampleNum}/50", (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 200, 168), 2)
        cv2.imshow('Capturing Face Images  [ press S to stop ]', img)
        if cv2.waitKey(100) & 0xFF == ord('s') or sampleNum > 50:
            break

    cam.release()
    cv2.destroyAllWindows()

    row = [serial, '', Id, '', name]
    with open(STUDENT_DETAILS_FILE, 'a+') as f:
        csv.writer(f).writerow(row)

    set_status(f"✅  {sampleNum} images captured for  {name}  (ID: {Id})", C['accent'])
    refresh_reg_count()

############################################# TRAIN ##################################################

def TrainImages():
    if not check_haarcascadefile():
        return
    assure_path_exists(TRAINING_IMAGE_LABEL_DIR + os.sep)
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    faces, IDs = getImagesAndLabels(TRAINING_IMAGE_DIR)
    try:
        recognizer.train(faces, np.array(IDs))
    except Exception:
        mess._show(title='No Data', message='No registered faces found. Please capture images first.')
        return
    recognizer.save(TRAINER_FILE)
    set_status(f"✅  Profile saved — {IDs[0] if IDs else 0} samples trained.", C['accent'])
    refresh_reg_count()

def getImagesAndLabels(path):
    imagePaths = [os.path.join(path, f) for f in os.listdir(path)]
    faces, Ids = [], []
    for imagePath in imagePaths:
        try:
            pil_img = Image.open(imagePath).convert('L')
            img_np  = np.array(pil_img, 'uint8')
            ID      = int(os.path.split(imagePath)[-1].split(".")[1])
            faces.append(img_np)
            Ids.append(ID)
        except Exception:
            continue
    return faces, Ids

############################################# TRACK ##################################################

def TrackImages():
    if not check_haarcascadefile():
        return
    assure_path_exists(ATTENDANCE_DIR + os.sep)
    assure_path_exists(STUDENT_DETAILS_DIR + os.sep)

    for k in tv.get_children():
        tv.delete(k)

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    if not os.path.isfile(TRAINER_FILE):
        mess._show(title='No Profile', message='No saved profile found. Please train first.')
        return
    recognizer.read(TRAINER_FILE)

    if not os.path.isfile(STUDENT_DETAILS_FILE):
        mess._show(title='No Data', message='Student details file missing.')
        return
    df = pd.read_csv(STUDENT_DETAILS_FILE)

    faceCascade     = cv2.CascadeClassifier(HAARCASCADE_PATH)
    col_names       = ['Id', '', 'Name', '', 'Date', '', 'Time']
    recorded_ids    = set()
    attendance_rows = []
    WIN_NAME        = 'Attendance  |  SPACE = mark  |  Q = quit'

    set_status("📷  Camera open — look at camera, then press  SPACE  to mark attendance.", C['accent2'])
    window.update()

    cam  = cv2.VideoCapture(0)
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.namedWindow(WIN_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WIN_NAME, 800, 560)

    # live state
    current_name = None   # name on screen right now
    current_id   = None
    current_row  = None
    TIMEOUT      = 90
    start        = time.time()

    try:
        while True:
            ret, im = cam.read()
            if not ret:
                cv2.waitKey(10)
                continue

            gray  = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            faces = faceCascade.detectMultiScale(gray, 1.2, 5)

            # reset live state each frame
            current_name = None
            current_id   = None
            current_row  = None

            h_img, w_img = im.shape[:2]

            for (x, y, w, h) in faces:
                try:
                    serial, conf = recognizer.predict(gray[y:y+h, x:x+w])
                    logger.info(f'Predict serial={serial} conf={conf:.1f}')

                    if conf < 50:
                        name_vals = df.loc[df['SERIAL NO.'] == serial]['NAME'].values
                        id_vals   = df.loc[df['SERIAL NO.'] == serial]['ID'].values

                        if len(name_vals) > 0 and len(id_vals) > 0:
                            bb_name = str(name_vals[0]).strip()
                            bb_id   = str(id_vals[0]).strip()

                            if bb_name and bb_id:
                                ts        = time.time()
                                date      = datetime.datetime.fromtimestamp(ts).strftime('%d-%m-%Y')
                                timeStamp = datetime.datetime.fromtimestamp(ts).strftime('%H:%M:%S')

                                current_name = bb_name
                                current_id   = bb_id
                                current_row  = [bb_id, '', bb_name, '', date, '', timeStamp]

                                already = bb_id in recorded_ids

                                # green box when recognised
                                box_col = (0, 200, 80) if not already else (80, 180, 80)
                                cv2.rectangle(im, (x, y), (x+w, y+h), box_col, 3)

                                # name badge above face
                                label     = f"  {bb_name}  "
                                (tw, th), _ = cv2.getTextSize(label, font, 0.85, 2)
                                cv2.rectangle(im, (x, y - th - 18), (x + tw + 4, y), (0, 160, 80), -1)
                                cv2.putText(im, label, (x + 2, y - 8),
                                            font, 0.85, (255, 255, 255), 2)

                                if already:
                                    cv2.putText(im, "Already marked", (x, y + h + 24),
                                                font, 0.65, (0, 200, 80), 2)
                                else:
                                    cv2.putText(im, f"Conf: {conf:.0f}%  |  Press SPACE", (x, y + h + 24),
                                                font, 0.65, (0, 255, 180), 2)
                        else:
                            cv2.rectangle(im, (x, y), (x+w, y+h), (80, 80, 220), 2)
                            cv2.putText(im, 'Unknown', (x, y - 8),
                                        font, 0.75, (80, 80, 220), 2)
                    else:
                        cv2.rectangle(im, (x, y), (x+w, y+h), (80, 80, 220), 2)
                        cv2.putText(im, 'Unknown', (x, y - 8),
                                    font, 0.75, (80, 80, 220), 2)
                except Exception:
                    logger.exception('Predict error')

            # ── bottom HUD bar ──
            bar_y = h_img - 44
            cv2.rectangle(im, (0, bar_y), (w_img, h_img), (10, 20, 40), -1)
            if current_name and current_id not in recorded_ids:
                hud = f"  SPACE = mark attendance for  {current_name}      Q = quit"
                cv2.putText(im, hud, (8, h_img - 14),
                            font, 0.62, (0, 230, 180), 2)
            elif current_name and current_id in recorded_ids:
                cv2.putText(im, f"  {current_name} already marked today.      Q = quit",
                            (8, h_img - 14), font, 0.62, (0, 200, 80), 2)
            else:
                cv2.putText(im, "  Position your face in the frame …      Q = quit",
                            (8, h_img - 14), font, 0.62, (160, 160, 160), 2)

            cv2.imshow(WIN_NAME, im)
            key = cv2.waitKey(1) & 0xFF

            # ── SPACE = mark instantly and exit ──
            if key == ord(' '):
                if current_row and current_id not in recorded_ids:
                    recorded_ids.add(current_id)
                    attendance_rows.append(current_row)
                    logger.info(f'SPACE-marked attendance id={current_id} name={current_name}')
                    try:
                        tag = 'even' if len(tv.get_children()) % 2 == 0 else 'odd'
                        tv.insert('', 0, text=current_id,
                                  values=(current_name, current_row[4], current_row[6]),
                                  tags=(tag,))
                    except Exception:
                        logger.exception('Treeview insert failed')
                    break   # ← exit camera immediately after marking
                elif current_id in recorded_ids:
                    # already marked — just close
                    break

            # ── Q = quit without saving new ──
            if key == ord('q') or key == ord('a'):
                break

            try:
                if cv2.getWindowProperty(WIN_NAME, cv2.WND_PROP_VISIBLE) < 1:
                    break
            except Exception:
                pass

            if time.time() - start > TIMEOUT:
                logger.info('Attendance timed out')
                break
    finally:
        cam.release()
        cv2.destroyAllWindows()

    if not attendance_rows:
        set_status("⚠  No attendance marked. Press SPACE when your face is recognised.", C['danger'])
        return

    ts   = time.time()
    date = datetime.datetime.fromtimestamp(ts).strftime('%d-%m-%Y')
    att_file = os.path.join(ATTENDANCE_DIR, f"Attendance_{date}.csv")
    exists   = os.path.isfile(att_file)
    with open(att_file, 'a+', newline='') as f:
        w = csv.writer(f)
        if not exists:
            w.writerow(col_names)
        for row in attendance_rows:
            w.writerow(row)

    names = ', '.join(r[2] for r in attendance_rows)
    set_status(f"✅  Attendance marked for: {names}", C['accent'])

######################################## DATE / TIME #################################################

ts = time.time()
date = datetime.datetime.fromtimestamp(ts).strftime('%d-%m-%Y')
day, month, year = date.split("-")
MONTH_NAMES = {
    '01':'January','02':'February','03':'March','04':'April',
    '05':'May','06':'June','07':'July','08':'August',
    '09':'September','10':'October','11':'November','12':'December',
}

######################################## WINDOW ######################################################

window = tk.Tk()
window.title("Face Recognition Attendance System")
window.geometry("1350x760")
window.minsize(1100, 660)
window.configure(bg=C['bg'])

# ── Style (must be AFTER Tk()) ──
style = ttk.Style()
try:   style.theme_use('default')
except Exception: pass
style.configure('Treeview',
                background=C['tree_bg'], foreground=C['body_text'],
                fieldbackground=C['tree_bg'], rowheight=28, font=('Helvetica', 10))
style.configure('Treeview.Heading',
                background=C['surface'], foreground=C['accent'],
                font=('Helvetica', 11, 'bold'), relief='flat')
style.map('Treeview', background=[('selected', C['accent'])])

# ════════════════════════ VARS ════════════════════════════
clock_var   = tk.StringVar()
status_var  = tk.StringVar(value="Ready.")
reg_count_var = tk.StringVar(value="Registered students: 0")

######################################## TOP BAR #####################################################

topbar = tk.Frame(window, bg=C['surface'], height=72)
topbar.pack(fill='x', side='top')
topbar.pack_propagate(False)

# left: logo + title
logo_frame = tk.Frame(topbar, bg=C['surface'])
logo_frame.pack(side='left', padx=24, pady=10)
tk.Label(logo_frame, text="◉", font=('Helvetica', 28, 'bold'),
         fg=C['accent'], bg=C['surface']).pack(side='left', padx=(0, 10))
title_block = tk.Frame(logo_frame, bg=C['surface'])
title_block.pack(side='left')
tk.Label(title_block, text="Face Recognition Attendance",
         font=('Helvetica', 20, 'bold'), fg=C['header_text'], bg=C['surface']).pack(anchor='w')
tk.Label(title_block, text="Automated presence tracking system",
         font=('Helvetica', 9), fg=C['label_text'], bg=C['surface']).pack(anchor='w')

# right: date + clock
right_frame = tk.Frame(topbar, bg=C['surface'])
right_frame.pack(side='right', padx=28, pady=10)
tk.Label(right_frame, text=f"{day}  {MONTH_NAMES[month]}  {year}",
         font=FONT_CLOCK, fg=C['accent2'], bg=C['surface']).pack(anchor='e')
tk.Label(right_frame, textvariable=clock_var,
         font=FONT_CLOCK, fg=C['accent'], bg=C['surface']).pack(anchor='e')

# thin accent line below topbar
tk.Frame(window, bg=C['accent'], height=2).pack(fill='x')

######################################## CONTENT AREA ################################################

content = tk.Frame(window, bg=C['bg'])
content.pack(fill='both', expand=True, padx=20, pady=(16, 8))
content.columnconfigure(0, weight=3)
content.columnconfigure(1, weight=2)
content.rowconfigure(0, weight=1)

# ════════ LEFT PANEL — ATTENDANCE ═══════════════════════════════
left_outer = tk.Frame(content, bg=C['border'], bd=0)
left_outer.grid(row=0, column=0, sticky='nsew', padx=(0, 10))

left = tk.Frame(left_outer, bg=C['surface'], padx=20, pady=18)
left.pack(fill='both', expand=True, padx=1, pady=1)

# section header
lh = tk.Frame(left, bg=C['surface'])
lh.pack(fill='x', pady=(0, 14))
tk.Label(lh, text="▶", font=('Helvetica', 14, 'bold'),
         fg=C['accent2'], bg=C['surface']).pack(side='left')
tk.Label(lh, text="  Mark Attendance",
         font=FONT_SECTION, fg=C['header_text'], bg=C['surface']).pack(side='left')

# treeview frame
tv_frame = tk.Frame(left, bg=C['border'], bd=0)
tv_frame.pack(fill='both', expand=True)

tv_inner = tk.Frame(tv_frame, bg=C['tree_bg'])
tv_inner.pack(fill='both', expand=True, padx=1, pady=1)

tv = ttk.Treeview(tv_inner, columns=('name', 'date', 'time'), show='headings', height=16)
tv.heading('name', text='NAME')
tv.heading('date', text='DATE')
tv.heading('time', text='TIME')
tv.column('name', width=230, anchor='w')
tv.column('date', width=140, anchor='center')
tv.column('time', width=110, anchor='center')
tv.tag_configure('even', background=C['tag_even'])
tv.tag_configure('odd',  background=C['tag_odd'])
tv.pack(side='left', fill='both', expand=True)

scroll = ttk.Scrollbar(tv_inner, orient='vertical', command=tv.yview)
scroll.pack(side='right', fill='y')
tv.configure(yscrollcommand=scroll.set)

# take attendance button
def make_btn(parent, text, cmd, bg, fg=C['btn_fg'], font=FONT_BTN,
             pady=10, cursor='hand2', **kw):
    b = tk.Button(parent, text=text, command=cmd, bg=bg, fg=fg,
                  font=font, activebackground=bg, activeforeground=fg,
                  relief='flat', pady=pady, cursor=cursor,
                  bd=0, **kw)
    return b

tk.Frame(left, bg=C['surface'], height=14).pack()
make_btn(left, "  ▶   Take Attendance", TrackImages,
         C['accent2'], pady=13).pack(fill='x')

# ════════ RIGHT PANEL — REGISTER ════════════════════════════════
right_outer = tk.Frame(content, bg=C['border'], bd=0)
right_outer.grid(row=0, column=1, sticky='nsew')

right = tk.Frame(right_outer, bg=C['surface'], padx=24, pady=18)
right.pack(fill='both', expand=True, padx=1, pady=1)

# section header
rh = tk.Frame(right, bg=C['surface'])
rh.pack(fill='x', pady=(0, 18))
tk.Label(rh, text="✦", font=('Helvetica', 14, 'bold'),
         fg=C['accent'], bg=C['surface']).pack(side='left')
tk.Label(rh, text="  Register Student",
         font=FONT_SECTION, fg=C['header_text'], bg=C['surface']).pack(side='left')

# divider
tk.Frame(right, bg=C['border'], height=1).pack(fill='x', pady=(0, 18))

def field(parent, label, var=None):
    """Return a labeled entry widget."""
    tk.Label(parent, text=label, font=FONT_LABEL,
             fg=C['label_text'], bg=C['surface']).pack(anchor='w')
    e = tk.Entry(parent, textvariable=var, font=FONT_ENTRY,
                 bg=C['entry_bg'], fg=C['entry_fg'],
                 insertbackground='white', relief='flat',
                 highlightthickness=1, highlightcolor=C['accent'],
                 highlightbackground=C['border'])
    e.pack(fill='x', ipady=7, pady=(4, 16))
    return e

txt_id   = field(right, "Student ID")
txt_name = field(right, "Name")

# reg count badge
reg_badge = tk.Frame(right, bg=C['surface2'], pady=6)
reg_badge.pack(fill='x', pady=(0, 18))
tk.Label(reg_badge, textvariable=reg_count_var,
         font=FONT_STATUS, fg=C['accent'], bg=C['surface2']).pack()

# buttons
def btn_row(parent, items):
    f = tk.Frame(parent, bg=C['surface'])
    f.pack(fill='x', pady=4)
    for text, cmd, bg in items:
        make_btn(f, text, cmd, bg, pady=11).pack(side='left', fill='x', expand=True, padx=3)

btn_row(right, [
    ("📷  Capture Images", TakeImages, C['accent']),
    ("✕  Clear", clear, C['danger']),
])

tk.Frame(right, bg=C['surface'], height=4).pack()

make_btn(right, "💾  Save & Train Profile", psw,
         C['accent2'], pady=12).pack(fill='x', padx=3)

# instructions card
tk.Frame(right, bg=C['surface'], height=18).pack()
info_card = tk.Frame(right, bg=C['surface2'], padx=14, pady=12)
info_card.pack(fill='x')
for line in ("① Enter Student ID and Full Name",
             "② Click  Capture Images  (50 photos taken)",
             "③ Click  Save & Train Profile  (enter password)",
             "④ Go to Take Attendance to mark presence"):
    tk.Label(info_card, text=line, font=('Helvetica', 9),
             fg=C['label_text'], bg=C['surface2'], anchor='w').pack(fill='x', pady=1)

######################################## STATUS BAR ##################################################

status_bar = tk.Frame(window, bg=C['surface2'], height=32)
status_bar.pack(fill='x', side='bottom')
status_bar.pack_propagate(False)

status_lbl = tk.Label(status_bar, textvariable=status_var,
                      font=FONT_STATUS, fg=C['accent'], bg=C['surface2'], anchor='w')
status_lbl.pack(side='left', padx=16, pady=6)

tk.Label(status_bar, text="Press  Q  in the camera window to stop",
         font=FONT_STATUS, fg=C['label_text'], bg=C['surface2']).pack(side='right', padx=16)

######################################## MENU ########################################################

menubar = tk.Menu(window, bg=C['surface'], fg=C['body_text'],
                  activebackground=C['accent'], activeforeground='white',
                  relief='flat', bd=0)
filemenu = tk.Menu(menubar, tearoff=0, bg=C['surface'], fg=C['body_text'],
                   activebackground=C['accent'], activeforeground='white')
filemenu.add_command(label='Change Password', command=change_pass)
filemenu.add_command(label='Contact Us',      command=contact)
filemenu.add_separator()
filemenu.add_command(label='Exit',            command=window.destroy)
menubar.add_cascade(label='Menu', menu=filemenu)
window.configure(menu=menubar)

######################################## INIT ########################################################

refresh_reg_count()
tick()
window.mainloop()
