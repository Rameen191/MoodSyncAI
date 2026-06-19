# emotion.py — AI Emotion Detection Module
# Yeh file poore project ka AI brain hai
# 3 kaam karta hai:
#   1. EfficientNet B0 model load karna
#   2. Image mein se face crop karna (OpenCV)
#   3. Emotion predict karna (Deep Learning)

import torch
import torch.nn.functional as F   # Softmax ke liye
import numpy as np
import timm                        # EfficientNet load karne ke liye
import cv2                         # Face detection ke liye
import albumentations as A         # Image preprocessing ke liye
from albumentations.pytorch import ToTensorV2
from PIL import Image
from config import MODEL_PATH, IMG_SIZE, CLASS_NAMES

# CPU use karenge — GPU nahi chahiye inference ke liye
device = torch.device("cpu")

# ── Model Build Function ──
def build_model():
    # EfficientNet B0 — lightweight CNN, pretrained weights use nahi
    # kyunki hum apni trained .pth file load karenge
    m = timm.create_model("efficientnet_b0", pretrained=False, num_classes=7)

    # .pth file se saved weights load karo
    checkpoint = torch.load(MODEL_PATH, map_location=device)

    # Model mein weights daalo
    m.load_state_dict(checkpoint["model_state_dict"])

    # Evaluation mode — training mode off karo
    # Dropout aur BatchNorm inference mode mein aa jaate hain
    m.eval()
    return m

# ── Lazy Loading ──
# MODEL = None matlab startup par load nahi hoga
# Pehli baar detect karne par load hoga
# Faida: GUI turant open hoti hai — 1 min wait nahi
MODEL = None

def get_model():
    global MODEL
    if MODEL is None:
        # Sirf pehli baar load hoga
        print("Loading model...")
        MODEL = build_model()
        print("Model loaded!")
    return MODEL  # Already loaded hai toh seedha return karo

# ── Image Preprocessing Pipeline ──
# Yahi pipeline training mein use hui thi — same honi chahiye
transform = A.Compose([
    # Image ko 48x48 resize karo — model ka input size
    A.Resize(IMG_SIZE, IMG_SIZE),

    # Pixels normalize karo ImageNet mean/std se
    # Kyunki EfficientNet ImageNet par pretrained hai
    A.Normalize(mean=(0.485,0.456,0.406), std=(0.229,0.224,0.225)),

    # NumPy array ko PyTorch tensor mein convert karo
    ToTensorV2(),
])

# ── Face Detection Function ──
def crop_face(img_rgb):
    # RGB image ko grayscale karo — Haar Cascade grayscale chahta hai
    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)

    # OpenCV ka built-in Haar Cascade Classifier load karo
    # Yeh classical AI algorithm hai — faces detect karta hai
    cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    # Face dhundo image mein
    # 1.1 = scale factor, 4 = min neighbors, minSize = minimum face size
    faces = cascade.detectMultiScale(gray, 1.1, 4, minSize=(30,30))

    if len(faces) > 0:
        # Pehla face lo
        x, y, w, h = faces[0]

        # Face crop karo — thoda extra margin (10px) lao
        img_rgb = img_rgb[max(0,y-10):y+h+10, max(0,x-10):x+w+10]

    return img_rgb  # Face crop hua ya poori image return karo

# ── Main Prediction Function ──
@torch.no_grad()  # Gradient calculate mat karo — sirf predict karna hai
def predict_emotion(pil_img):
    # PIL image ko NumPy array mein convert karo
    img = np.array(pil_img.convert("RGB"))

    # Face crop karne ki koshish karo
    try:
        img = crop_face(img)
    except:
        pass  # Face na mile toh poori image use karo

    # Image ko preprocess karo aur tensor banao
    # unsqueeze(0) = batch dimension add karo [1, 3, 48, 48]
    tensor = transform(image=img)["image"].unsqueeze(0)

    # Model se prediction lo
    # Softmax = raw scores ko probabilities mein convert karo (sum=1)
    probs = F.softmax(get_model()(tensor), dim=1).squeeze().numpy()

    # Highest probability wala index = predicted emotion
    idx = int(np.argmax(probs))

    # Return: emotion name, confidence score, saari probabilities
    return CLASS_NAMES[idx], float(probs[idx]), probs