import tensorflow as tf
import numpy as np
import os
import streamlit as st

@st.cache_resource
def load_local_model(model_path):
    if not os.path.exists(model_path):
        st.error(f"Model file not found: {model_path}")
        return None
    
    interpreter = tf.lite.Interpreter(model_path=model_path)
    interpreter.allocate_tensors()
    return interpreter

def predict_frame(image, interpreter):
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    
    img = image.resize((224, 224))
    img_array = np.array(img, dtype=np.float32)
    img_array = np.expand_dims(img_array, axis=0)
    img_array = tf.keras.applications.efficientnet_v2.preprocess_input(img_array)

    interpreter.set_tensor(input_details[0]['index'], img_array)
    interpreter.invoke()
    return interpreter.get_tensor(output_details[0]['index'])[0]

def analyze_quadrants(image, interpreter, classes):
    w, h = image.size
    mid_w, mid_h = w // 2, h // 2
    
    quadrants = {
        "Top-Left": image.crop((0, 0, mid_w, mid_h)),
        "Top-Right": image.crop((mid_w, 0, w, mid_h)),
        "Bottom-Left": image.crop((0, mid_h, mid_w, h)),
        "Bottom-Right": image.crop((mid_w, mid_h, w, h))
    }
    
    results = {}
    for name, img_crop in quadrants.items():
        preds = predict_frame(img_crop, interpreter)
        idx = np.argmax(preds)
        conf = np.max(preds) * 100
        results[name] = {"label": classes[idx], "conf": conf, "img": img_crop}
    
    return results
