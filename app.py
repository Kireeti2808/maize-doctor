import streamlit as st
from PIL import Image
from utils.weather import get_weather
from utils.image_processing import load_local_model, analyze_quadrants
from utils.ai_advice import get_smart_advice

st.set_page_config(page_title="Maize-Doctor", layout="wide")

CORN_CLASSES = ['Blight', 'Common_Rust', 'Gray_Leaf_Spot', 'Healthy', 'Sedge', 'Broadleaf', 'Grass']

st.markdown("""
    <style>
    .stButton>button { background-color: #4CAF50; color: white; border-radius: 20px; width: 100%; }
    .result-box { background-color: #f8f9fa; padding: 15px; border-radius: 10px; border: 1px solid #ddd; margin-bottom: 10px; }
    .weather-card { background: linear-gradient(135deg, #e0f7fa, #ffffff); padding: 20px; border-radius: 15px; border: 1px solid #b2ebf2; text-align: center; }
    </style>
""", unsafe_allow_html=True)

st.sidebar.title("🌱 Maize-Doctor")
crop_choice = st.sidebar.radio("Select Crop", ["Maize (Corn)", "Rice (Coming Soon)", "Cotton (Coming Soon)"])
user_location = st.sidebar.text_input("Location", placeholder="e.g. Vellore")
enable_ai = st.sidebar.checkbox("Enable AI Agronomist", value=True)

if crop_choice == "Maize (Corn)":
    st.header("🌽 Maize Health Analysis")
    
    interpreter = load_local_model("models/maize_model.tflite")
    
    uploaded_file = st.file_uploader("Upload Leaf Image", type=["jpg", "png", "jpeg"])

    if uploaded_file and interpreter:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            image = Image.open(uploaded_file)
            st.image(image, caption='Uploaded Field Image', use_column_width=True)

        with col2:
            weather_data = get_weather(user_location)
            if weather_data:
                st.markdown(f"""
                <div class="weather-card">
                    <h1>{weather_data['icon']} {weather_data['temp']}</h1>
                    <p><b>{weather_data['condition']}</b></p>
                    <small>Humidity: {weather_data['humidity']} | Rain: {weather_data['precip']}</small>
                </div>
                """, unsafe_allow_html=True)
            
            st.write("---")
            if st.button('Run Diagnosis'):
                with st.spinner('Scanning crop health...'):
                    quad_results = analyze_quadrants(image, interpreter, CORN_CLASSES)
                    
                    st.subheader("Detailed Analysis")
                    q1, q2 = st.columns(2)
                    
                    detected_issues = []
                    
                    for i, (name, res) in enumerate(quad_results.items()):
                        target = q1 if i % 2 == 0 else q2
                        with target:
                            label = res['label']
                            conf = res['conf']
                            color = "#28a745" if "Healthy" in label else "#dc3545"
                            
                            st.markdown(f"""
                            <div class="result-box">
                                <b>{name}</b><br>
                                <span style='color:{color}; font-size:18px;'>{label}</span> ({conf:.1f}%)
                                <div style="width:100%; background:#e0e0e0; height:5px; margin-top:5px;">
                                    <div style="width:{conf}%; background:{color}; height:5px;"></div>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            if "Healthy" not in label:
                                detected_issues.append(label)

                    if detected_issues:
                        primary_issue = max(set(detected_issues), key=detected_issues.count)
                        st.error(f"🚨 Diagnosis: {primary_issue} Detected")
                        
                        if enable_ai:
                            with st.spinner("Consulting AI Agronomist..."):
                                advice = get_smart_advice(primary_issue, None, weather_data, user_location, "Maize")
                                st.info("📝 **Treatment Plan**")
                                st.markdown(advice)
                    else:
                        st.success("✅ Crop appears Healthy! Keep monitoring.")
