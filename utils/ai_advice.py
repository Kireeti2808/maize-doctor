import openai
import streamlit as st

def get_smart_advice(disease_detected, weed_detected, weather, location, crop):
    try:
        client = openai.OpenAI(api_key=st.secrets["openai_key"])
        
        weather_txt = "Unknown"
        if weather:
            weather_txt = f"Temp: {weather['temp']}, Humidity: {weather['humidity']}, Rain: {weather['precip']}, Sky: {weather['condition']}"

        issues = []
        if disease_detected: issues.append(f"Disease ({disease_detected})")
        if weed_detected: issues.append(f"Weed ({weed_detected})")
        diagnosis_str = " AND ".join(issues) if issues else "Healthy Crop"

        prompt = f"""
        You are an expert Agronomist AI.
        
        CROP: {crop}
        ISSUES DETECTED: {diagnosis_str}
        LOCATION: {location}
        CURRENT WEATHER: {weather_txt}
        
        TASK: Provide a comprehensive management plan.
        1. **DIAGNOSIS SUMMARY**: Confirm findings.
        2. **WEATHER CHECK**: Can they spray chemicals given the humidity/rain?
        3. **ACTION PLAN**: Specific Fungicide/Herbicide names.
        4. **ORGANIC ALTERNATIVE**: Non-chemical solution.
        """
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo", 
            messages=[{"role": "user", "content": prompt}]
        )
        return response.choices[0].message.content
    except Exception as e: return f"AI Agronomist is offline. Error: {e}"
