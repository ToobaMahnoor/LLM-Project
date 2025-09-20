import json
import os
from datetime import datetime

# --- Your LLM interface (TUM chatbot) ---
from chatbot import ask_llm

# --- Import weather module ---
from weather import get_weather_for_datetime

# --- File paths ---
DATA_PATH = "data/construction_data.json"
REPORTS_DIR = "reports"

# --- Setup folders ---
os.makedirs(REPORTS_DIR, exist_ok=True)

# --- Load JSON file ---
def load_json(path):
    with open(path, "r") as file:
        return json.load(file)

# --- Date selection ---
def choose_date(dates):
    print("\n📅 Available Dates:\n")
    for i, date in enumerate(dates, start=1):
        print(f"{i}. {date}")
    print(f"{len(dates)+1}. All Dates\n")

    choice = input("🔍 Select a date number: ")

    if choice.isdigit():
        idx = int(choice)
        if 1 <= idx <= len(dates):
            return [dates[idx-1]]
        elif idx == len(dates)+1:
            return dates
    print("❌ Invalid choice.")
    return []

# --- Build prompt ---
def build_prompt(date, date_data, hallucinate=False):
    report = []

    for image, meta in date_data.items():
        location = meta['location']
        objects = meta['objects']

        # Count objects
        object_counts = {}
        for obj in objects:
            object_counts[obj["class"]] = object_counts.get(obj["class"], 0) + 1

        workers = object_counts.get("worker", 0)

        equipment_lines = ""
        for item, count in object_counts.items():
            if item != "worker":
                equipment_lines += f"  - {item.replace('_', ' ').title()} × {count}\n"

        # Weather data
        weather_data = get_weather_for_datetime(
            location['latitude'],
            location['longitude'],
            date,
            meta['time']
        )
        weather = weather_data["summary"] if weather_data else "Weather data not available."

        # AI sections
        if hallucinate:
            work_summary = "[LLM to generate based on visual and equipment context]"
            safety = "[LLM to assess potential hazards or PPE usage from context]"
        else:
            work_summary = "Not available – no activity analysis provided in the data."
            safety = "Not available – no visual safety indicators in JSON."

        # Build structured prompt
        prompt = f"""
Generate a construction report in this exact format. Do not deviate from the structure.
If fields are marked with [LLM to generate...], analyze the provided equipment, personnel, timestamp, and weather to infer likely construction activities or safety conditions.

📍 Project Name: {location['site_name']}  
📅 Date: {date}  
📌 Location: Latitude {location['latitude']}, Longitude {location['longitude']}  
⏰ Image Timestamp: {meta['time']}  

---

📊 Weather Conditions  
{weather}

---

👷 Personnel On Site  
• Number of Workers Detected: {workers}

---

🚜 Equipment On Site  
• Equipment Types Detected:  
{equipment_lines.strip() if equipment_lines else '  - None detected'}

---

🛠️ Work Summary  
{work_summary}

---

⚠️ Safety Observations  
{safety}

---

📸 Attached Image: {image}  
""".strip()

        report.append(prompt)

    return "\n\n".join(report)

# --- Report saving with versioning ---
def save_report(date, text):
    base_filename = f"{date}_report"
    filename = base_filename + ".txt"
    path = os.path.join(REPORTS_DIR, filename)

    version = 1
    while os.path.exists(path):
        version += 1
        filename = f"{base_filename}_v{version}.txt"
        path = os.path.join(REPORTS_DIR, filename)

    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

    print(f"✅ Report saved: {filename}")

# --- Main execution ---
def main():
    print("📂 Loading construction data...")
    data = load_json(DATA_PATH)
    available_dates = list(data.keys())

    selected_dates = choose_date(available_dates)
    if not selected_dates:
        return

    hallucinate = input(
        "\n⚠️ Some sections like activity or safety conditions are missing from JSON.\n"
        "Do you want the AI to fill in missing parts with assumptions? (y/n): "
    ).lower().strip() == "y"

    for date in selected_dates:
        try:
            date_data = data[date]
            print(f"\n🧠 Generating report for {date} (hallucinate={hallucinate})")
            prompt = build_prompt(date, date_data, hallucinate=hallucinate)
            response = ask_llm(prompt)
            save_report(date, response)
        except Exception as e:
            print(f"⚠️ Error generating report for {date}: {e}")

if __name__ == "__main__":
    main()
