import cv2, os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRAIN = os.path.join(BASE,'TrainingImageLabel','Trainner.yml')
IMG_DIR = os.path.join(BASE,'TrainingImage')
files = sorted(os.listdir(IMG_DIR))
print('images',len(files))
if len(files)==0:
    print('no images')
    sys.exit(1)
imgpath = os.path.join(IMG_DIR, files[0])
print('img',imgpath)
img = cv2.imread(imgpath, 0)
print('img ok', img is not None)
if img is None:
    sys.exit(2)
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read(TRAIN)
lab,conf = recognizer.predict(img)
print('pred', lab, conf)
