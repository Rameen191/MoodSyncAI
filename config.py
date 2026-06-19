# config.py — Global Settings / Configuration File
# Poore project ki settings yahan hain
# Koi bhi setting change karni ho — sirf yahan aao

# Spotify API credentials (ab use nahi ho rahi — iTunes use ho rahi hai)
SPOTIFY_CLIENT_ID     = "b3458197eacc404795948f000c85ceb2"
SPOTIFY_CLIENT_SECRET = "714ec58d732742b4ba5a4d871310f578"
SPOTIFY_REDIRECT_URI  = "http://127.0.0.1:8080/callback"

# Trained model ki location
# Yeh .pth file EfficientNet B0 ke weights contain karti hai
MODEL_PATH  = "model/moodsync_complete.pth"

# Image size — model sirf 48x48 pixels accept karta hai
# Training bhi 48x48 par hui thi isliye same size zaroori hai
IMG_SIZE    = 48

# 7 emotion classes — model inhi mein se ek predict karta hai
# Order important hai — model ka output index inhi se match karta hai
CLASS_NAMES = ["Angry","Disgust","Fear","Happy","Sad","Surprise","Neutral"]