from flask import Flask, render_template, request
import pandas as pd

app = Flask(__name__)

# Read electricity data
data = pd.read_csv("data/electricity_data.csv")

# Device-wise electricity usage
device_usage = data.groupby("device")["units_consumed"].sum()

# Highest electricity consuming device
highest_device = device_usage.idxmax()
highest_usage = device_usage.max()

# AI recommendation
if highest_device == "AC":
    recommendation = "Reduce AC usage and set the temperature around 24°C."
elif highest_device == "Computer":
    recommendation = "Switch off the computer when it is not being used."
elif highest_device == "Fan":
    recommendation = "Switch off the fan when the room is not occupied."
elif highest_device == "Light":
    recommendation = "Switch off unnecessary lights."
else:
    recommendation = "Try reducing the usage of this device."

# Daily electricity usage
daily_usage = data.groupby("date")["units_consumed"].sum()

first_day = daily_usage.iloc[0]
last_day = daily_usage.iloc[-1]

if last_day > first_day:
    usage_status = "Electricity usage is increasing."
else:
    usage_status = "Electricity usage is not increasing."

# Electricity cost
cost_per_unit = 8

total_units = data["units_consumed"].sum()
estimated_cost = total_units * cost_per_unit

# Estimated saving
saving_percentage = 10

estimated_saving_units = total_units * saving_percentage / 100
estimated_saving_money = estimated_saving_units * cost_per_unit

# AI Agent decision
if last_day > first_day and highest_device == "AC":
    agent_decision = "High electricity usage detected. Your AC is the main electricity consumer. Try reducing AC usage to save electricity."
elif last_day > first_day:
    agent_decision = f"Electricity usage is increasing. Check your {highest_device} usage."
else:
    agent_decision = "Electricity usage is under control."


@app.route("/")
def home():

    # Data for charts
    device_names = device_usage.index.tolist()
    device_values = device_usage.values.tolist()

    daily_dates = daily_usage.index.tolist()
    daily_values = daily_usage.values.tolist()

    return render_template(
        "index.html",
        total_units=total_units,
        highest_device=highest_device,
        highest_usage=highest_usage,
        estimated_cost=estimated_cost,
        recommendation=recommendation,
        usage_status=usage_status,
        estimated_saving_units=estimated_saving_units,
        estimated_saving_money=estimated_saving_money,
        agent_decision=agent_decision,
        device_names=device_names,
        device_values=device_values,
        daily_dates=daily_dates,
        daily_values=daily_values
    )

@app.route("/analyze", methods=["POST"])
def analyze():

    # Get values from website
    device = request.form.get("device")
    usage = request.form.get("usage")

    # Convert usage into number
    usage = float(usage)

    # Find average usage of selected device
    device_data = data[data["device"] == device]
    average_usage = device_data["units_consumed"].mean()

    # Compare user usage with average usage
    if usage > average_usage:
        usage_status = "Above Average"

    elif usage < average_usage:
        usage_status = "Below Average"

    else:
        usage_status = "Normal"

    # Smart usage level based on device average
    if usage < average_usage * 0.75:
        usage_level = "Low"

    elif usage <= average_usage * 1.25:
        usage_level = "Moderate"

    else:
        usage_level = "High"

    # Smart device-based recommendation
    if usage_status == "Above Average":

        if device == "AC":
            recommendation = "❄️ High AC usage detected. Set the AC temperature around 24°C and reduce unnecessary usage."

        elif device == "Fan":
            recommendation = "🌀 Fan usage is above average. Switch off the fan when the room is not occupied."

        elif device == "Light":
            recommendation = "💡 Light usage is above average. Switch off unnecessary lights."

        elif device == "Computer":
            recommendation = "💻 Computer usage is above average. Shut down the computer when it is not being used."

        else:
            recommendation = f"⚠️ {device} usage is above average. Try reducing unnecessary usage."

    elif usage_status == "Below Average":
        recommendation = f"✅ {device} usage is below average. Keep following this energy-saving habit!"

    else:
        recommendation = f"🟡 {device} usage is around the normal average. Try to maintain this usage."

    # AI Agent Decision
    if usage_status == "Above Average":
        agent_decision = f"🔴 Your {device} usage is above the normal average. Try reducing usage."

    elif usage_status == "Below Average":
        agent_decision = f"🟢 Your {device} usage is below the normal average. Good energy-saving habit!"

    else:
        agent_decision = f"🟡 Your {device} usage is around the normal average."

    # Suggested Action
    if usage_level == "High":
        suggested_action = f"Reduce {device} usage by at least 1 hour per day."

    elif usage_level == "Moderate":
        suggested_action = f"Try reducing {device} usage when it is not needed."

    else:
        suggested_action = f"Continue your current {device} usage habit."

            # Estimated monthly saving
    if usage_level == "High":
        saving_units_per_day = average_usage * 0.10
        monthly_saving_units = saving_units_per_day * 30
        monthly_saving_money = monthly_saving_units * cost_per_unit

    elif usage_level == "Moderate":
        saving_units_per_day = average_usage * 0.05
        monthly_saving_units = saving_units_per_day * 30
        monthly_saving_money = monthly_saving_units * cost_per_unit

    else:
        monthly_saving_units = 0
        monthly_saving_money = 0

    # Send result to analysis page
    return render_template(
        "analysis.html",
        device=device,
        usage=usage,
        usage_level=usage_level,
        usage_status=usage_status,
        average_usage=average_usage,
        agent_decision=agent_decision,
        recommendation=recommendation,
        suggested_action=suggested_action,
        monthly_saving_units=monthly_saving_units,
        monthly_saving_money=monthly_saving_money
    )
if __name__ == "__main__":
    app.run(debug=True)