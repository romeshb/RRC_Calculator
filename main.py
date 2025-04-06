import streamlit as st
import datetime

today = datetime.date.today()

# === Charges Configuration (can be edited easily) ===
charges = {
    "rc_service": {
        "Bike/Scooter": {"MH12": 2500, "MH14": 3000},
        "Car": {"MH12": 3000, "MH14": 3500}
    },
    "green_tax": {
        "Bike/Scooter": {"base": 2000, "penalty_per_month": 40, "max_penalty": 2000},
        "Car": {
            "Petrol": {"base": 3000, "penalty_per_month": 60, "max_penalty": 3000},
            "Diesel": {"base": 3500, "penalty_per_month": 70, "max_penalty": 3500}
        },
    },
    "rc_renewal": {
        "Bike/Scooter": {"base": 1650, "penalty_per_month": 300},
        "Car": {"base": 6050, "penalty_per_month": 500}
    }
}

# === Utility Functions ===
def calculate_vehicle_age(reg_date):
    delta = today - reg_date
    years = delta.days // 365
    months = (delta.days % 365) // 30
    return years, months

def calculate_terms(reg_date, last_renewed=None):
    terms = []
    # Calculate first expiry date as 15 years after the registration date
    expiry_date = reg_date.replace(year=reg_date.year + 15)
    
    # Use expiry date to start the first renewal term
    start_date = expiry_date
    
    # If last renewal date is provided, ensure we start after it
    if last_renewed and last_renewed > start_date:
        start_date = last_renewed
    
    # Generate 5-year blocks for each renewal period until the current date
    while start_date < today:
        end_date = start_date.replace(year=start_date.year + 5)
        if end_date > today:
            end_date = today
        terms.append((start_date, end_date))
        start_date = end_date

    return terms

# === Streamlit App ===
st.set_page_config(page_title="RC Renewal Calculator", page_icon="📄")
st.title("🔧 Renewal of RC & Green Tax Calculator")
st.subheader("Maharashtra State - Bikes/Scooters & Cars")

col1, col2 = st.columns(2)

with col1:
    reg_no = st.text_input("Enter Registration Number")
    reg_date = st.date_input("Registration Date", min_value=datetime.date(1990, 1, 1), max_value=today)
    vehicle_class = st.radio("Class of Vehicle", ["Car", "Bike/Scooter"])
    owner_type = st.radio("Vehicle Owner Type", ["Individual", "Other than Personal"])
    rto_code = st.selectbox("RTO Code", ["MH12", "MH14"])

with col2:
    fuel_type = st.selectbox("Fuel Type", ["Petrol", "Diesel"], disabled=(vehicle_class == "Bike/Scooter"))
    renewed_before = st.checkbox("RC was renewed after 15 years expiry?")
    if renewed_before:
        last_renewal_date = st.date_input("Last Renewal Date", min_value=reg_date)
    else:
        last_renewal_date = None

# === Processing ===
if st.button("Calculate Charges"):
    age_years, age_months = calculate_vehicle_age(reg_date)
    terms_due = calculate_terms(reg_date, last_renewed=last_renewal_date)

    total_green_tax = 0
    total_green_penalty = 0
    green_tax_lines = []

    for start, end in terms_due:
        months_pending = round((today - start).days / 30)
        if vehicle_class == "Bike/Scooter":
            base = charges["green_tax"]["Bike/Scooter"]["base"]
            penalty = charges["green_tax"]["Bike/Scooter"]["penalty_per_month"] * months_pending
            penalty = min(penalty, charges["green_tax"]["Bike/Scooter"]["max_penalty"])
        else:
            base = charges["green_tax"][vehicle_class][fuel_type]["base"]
            penalty = charges["green_tax"][vehicle_class][fuel_type]["penalty_per_month"] * months_pending
            penalty = min(penalty, charges["green_tax"][vehicle_class][fuel_type]["max_penalty"])

        total_green_tax += base
        total_green_penalty += penalty
        green_tax_lines.append(f"🟢 Term: {start.strftime('%b %Y')} – {end.strftime('%b %Y')}  \n"
                               f"  📅 Green Tax: ₹{base}  \n"
                               f"  ⛔ Penalty ({months_pending} months): ₹{penalty} (capped)")

    green_tax_total = total_green_tax + total_green_penalty
    green_tax_with_service = green_tax_total

    # RC Renewal Fees (Only for last term)
    if terms_due:
        latest_term_start = terms_due[-1][0]
        months_penalty_rc = 0
        rc_penalty_amount = 0
        if latest_term_start >= datetime.date(2022, 4, 1):
            months_penalty_rc = round((today - latest_term_start).days / 30)
            rc_penalty_amount = charges["rc_renewal"][vehicle_class]["penalty_per_month"] * months_penalty_rc
        rc_fee = charges["rc_renewal"][vehicle_class]["base"]
    else:
        rc_fee = 0
        rc_penalty_amount = 0
        months_penalty_rc = 0

    rc_service_fee = charges["rc_service"][vehicle_class][rto_code]

    # === Summary Output ===
    summary_text = f"""
📝 *RC Renewal Estimate for {reg_no.upper()}*  
🔹 Age: {age_years} years {age_months} months  

📅 RC not renewed since expiry on {(reg_date + datetime.timedelta(days=15*365)).strftime('%d/%m/%Y')}  
📅 Renewal Term now due: {terms_due[-1][0].strftime('%d/%m/%Y')} – {terms_due[-1][1].strftime('%d/%m/%Y')}  

🔰 Green Tax  
🟢 Green Tax: ₹{total_green_tax}  
⛔ Penalty: ₹{total_green_penalty}  
➕ Total Green Tax: ₹{green_tax_total}
📄 Renewal of RC  
🛠️ RC Renewal Fees: ₹{rc_fee}  
⛔ Penalty ({months_penalty_rc} months): ₹{rc_penalty_amount}  
➕ Our Service Charges: ₹{rc_service_fee}  
"""

    internal_text = f"""
Vehicle: {reg_no.upper()}  
Age: {age_years} years, {age_months} months  
Vehicle Class: {vehicle_class}, Fuel: {fuel_type}, RTO: {rto_code}  
{"Last Renewal: " + last_renewal_date.strftime("%d-%m-%Y") if last_renewal_date else "Never Renewed"}

=== GREEN TAX ===  
{chr(10).join(green_tax_lines)}  
Total Green Tax: ₹{green_tax_total} 
👉 Final Green Tax Total: ₹{green_tax_with_service}

=== RC RENEWAL ===  
Base Fee: ₹{rc_fee}  
Penalty ({months_penalty_rc} months @ ₹{charges["rc_renewal"][vehicle_class]["penalty_per_month"]}/month): ₹{rc_penalty_amount}  
Our Service Fee: ₹{rc_service_fee}
"""

    st.text_area("📋 Copy this Summary for Client (WhatsApp Friendly)", summary_text.strip(), height=350)
    st.text_area("🛠️ Internal Breakdown for Reference", internal_text.strip(), height=450)
