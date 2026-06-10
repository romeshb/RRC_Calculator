import streamlit as st
import datetime
import io
from dateutil.relativedelta import relativedelta
from fpdf import FPDF
from config import charges

today = datetime.date.today()

# === Utility Functions ===
def calculate_vehicle_age(reg_date):
    """Uses relativedelta for accurate years/months calculation."""
    delta = relativedelta(today, reg_date)
    return delta.years, delta.months

def calculate_terms(reg_date, last_renewed=None):
    """Determines all outstanding 5-year Green Tax terms since 15-year RC expiry."""
    terms = []
    expiry_date = reg_date + relativedelta(years=15)
    start_date = expiry_date

    if last_renewed and last_renewed > start_date:
        start_date = last_renewed

    while start_date < today:
        end_date = start_date + relativedelta(years=5)
        if end_date > today:
            end_date = today
        terms.append((start_date, end_date))
        start_date = end_date

    return terms

def generate_pdf(reg_no, vehicle_class, fuel_type, rto_code, age_years, age_months,
                 reg_date, last_renewal_date, terms_due, green_tax_term_data,
                 total_green_tax, total_green_penalty, green_tax_total,
                 rc_fee, months_penalty_rc, rc_penalty_amount, rc_penalty_per_month,
                 rc_service_fee, grand_total):
    """Generates a structured PDF from data, using ASCII-safe Rs. instead of rupee symbol."""
    pdf = FPDF(orientation='P', unit='mm', format='A4')
    pdf.set_margins(left=15, top=15, right=15)
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    W = pdf.w - pdf.l_margin - pdf.r_margin
    LH = 7  # line height

    def section_header(text):
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_fill_color(52, 73, 94)
        pdf.set_text_color(255, 255, 255)
        pdf.cell(W, 8, text, ln=True, fill=True)
        pdf.set_text_color(0, 0, 0)

    def row(label, value, fill=False):
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_fill_color(245, 248, 250)
        pdf.cell(W * 0.6, LH, label, border=0, fill=fill)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(W * 0.4, LH, str(value), border=0, fill=fill, ln=True)

    def divider():
        pdf.set_draw_color(180, 180, 180)
        pdf.line(pdf.l_margin, pdf.get_y(), pdf.l_margin + W, pdf.get_y())
        pdf.ln(2)

    # ── Title ──
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(52, 73, 94)
    pdf.cell(W, 12, "RC Renewal & Green Tax Estimate", ln=True, align="C")
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(W, 6, f"Generated on: {today.strftime('%d/%m/%Y')}", ln=True, align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)
    divider()

    # ── Vehicle Info ──
    section_header("Vehicle Information")
    pdf.ln(2)
    row("Registration Number", reg_no.upper())
    row("Vehicle Age", f"{age_years} years {age_months} months")
    row("Class of Vehicle", vehicle_class)
    row("Fuel Type", fuel_type if vehicle_class == "Car" else "N/A")
    row("RTO Code", rto_code)
    row("Registration Date", reg_date.strftime('%d/%m/%Y'))
    row("RC Expiry (15 yrs)", (reg_date + relativedelta(years=15)).strftime('%d/%m/%Y'))
    row("Last Renewal", last_renewal_date.strftime('%d/%m/%Y') if last_renewal_date else "Never Renewed")
    pdf.ln(4)

    # ── Green Tax ──
    section_header("Green Tax")
    pdf.ln(2)
    for (start, end), base, penalty, months in green_tax_term_data:
        pdf.set_font("Helvetica", "I", 9)
        pdf.set_text_color(80, 80, 80)
        pdf.cell(W, 5, f"  Term: {start.strftime('%b %Y')} - {end.strftime('%b %Y')}", ln=True)
        pdf.set_text_color(0, 0, 0)
        row(f"    Green Tax", f"Rs. {base}")
        row(f"    Penalty ({months} months, capped)", f"Rs. {penalty}")
    divider()
    pdf.set_font("Helvetica", "B", 10)
    row("Green Tax", f"Rs. {total_green_tax}")
    row("Green Tax Penalty", f"Rs. {total_green_penalty}")
    pdf.set_font("Helvetica", "B", 11)
    pdf.set_fill_color(220, 240, 220)
    pdf.cell(W * 0.6, LH, "Total Green Tax", fill=True)
    pdf.cell(W * 0.4, LH, f"Rs. {green_tax_total}", fill=True, ln=True)
    pdf.ln(4)

    # ── RC Renewal ──
    section_header("RC Renewal")
    pdf.ln(2)
    row("RC Renewal Term", f"{terms_due[-1][0].strftime('%d/%m/%Y')} - {terms_due[-1][1].strftime('%d/%m/%Y')}")
    row("RC Renewal Base Fee", f"Rs. {rc_fee}")
    row(f"RC Penalty ({months_penalty_rc} months @ Rs. {rc_penalty_per_month}/month)",
        f"Rs. {rc_penalty_amount}")
    row("Our Service Charges", f"Rs. {rc_service_fee}")
    pdf.ln(4)

    # ── Grand Total ──
    section_header("Grand Total")
    pdf.ln(2)
    row("Green Tax Total",   f"Rs. {green_tax_total}")
    row("RC Renewal Fee",    f"Rs. {rc_fee}")
    row("RC Penalty",        f"Rs. {rc_penalty_amount}")
    row("Service Charges",   f"Rs. {rc_service_fee}")
    divider()
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_fill_color(52, 73, 94)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(W * 0.6, 10, "GRAND TOTAL", fill=True)
    pdf.cell(W * 0.4, 10, f"Rs. {grand_total}", fill=True, ln=True)
    pdf.set_text_color(0, 0, 0)

    buf = io.BytesIO()
    pdf.output(buf)
    buf.seek(0)
    return buf.read()

# === Streamlit App ===
st.set_page_config(page_title="RC Renewal Calculator", page_icon="📄")
st.title("🔧 Renewal of RC & Green Tax Calculator")
st.subheader("Maharashtra State - Bikes/Scooters & Cars")

col1, col2 = st.columns(2)

with col1:
    reg_no = st.text_input("Enter Registration Number")
    reg_date = st.date_input("Registration Date", min_value=datetime.date(1990, 1, 1), max_value=today)
    vehicle_class = st.radio("Class of Vehicle", ["Car", "Bike/Scooter"])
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
        months_pending = (today.year - start.year) * 12 + (today.month - start.month)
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
        green_tax_lines.append(
            f"🟢 Term: {start.strftime('%b %Y')} – {end.strftime('%b %Y')}  \n"
            f"  📅 Green Tax: ₹{base}  \n"
            f"  ⛔ Penalty ({months_pending} months): ₹{penalty} (capped)"
        )

    green_tax_total = total_green_tax + total_green_penalty

    # === Guard: No terms due (vehicle under 15 years old) ===
    if not terms_due:
        expiry_date = reg_date + relativedelta(years=15)
        st.info(
            f"ℹ️ No RC renewal is due yet for **{reg_no.upper()}**.\n\n"
            f"The RC will first expire on **{expiry_date.strftime('%d/%m/%Y')}** "
            f"(15 years from registration). The vehicle is currently "
            f"**{age_years} years and {age_months} months** old."
        )
    else:
        # RC Renewal Fees (Only for last term)
        latest_term_start = terms_due[-1][0]
        months_penalty_rc = 0
        rc_penalty_amount = 0
        if latest_term_start >= datetime.date(2022, 4, 1):
            months_penalty_rc = (today.year - latest_term_start.year) * 12 + (today.month - latest_term_start.month)
            rc_penalty_amount = charges["rc_renewal"][vehicle_class]["penalty_per_month"] * months_penalty_rc
        rc_fee = charges["rc_renewal"][vehicle_class]["base"]
        rc_service_fee = charges["rc_service"][vehicle_class][rto_code]

        # Grand Total
        grand_total = green_tax_total + rc_fee + rc_penalty_amount + rc_service_fee

        # === Summary Output ===
        summary_text = f"""
📝 *RC Renewal Estimate for {reg_no.upper()}*  
🔹 Age: {age_years} years {age_months} months  

📅 RC not renewed since expiry on {(reg_date + relativedelta(years=15)).strftime('%d/%m/%Y')}  
📅 Renewal Term now due: {terms_due[-1][0].strftime('%d/%m/%Y')} – {terms_due[-1][1].strftime('%d/%m/%Y')}  

🔰 Green Tax  
🟢 Green Tax: ₹{total_green_tax}  
⛔ Penalty: ₹{total_green_penalty}  
➕ Total Green Tax: ₹{green_tax_total}  

📄 Renewal of RC  
🛠️ RC Renewal Fees: ₹{rc_fee}  
⛔ Penalty ({months_penalty_rc} months): ₹{rc_penalty_amount}  
➕ Our Service Charges: ₹{rc_service_fee}  

💰 *Grand Total: ₹{grand_total}*  
"""

        internal_text = f"""
Vehicle: {reg_no.upper()}  
Age: {age_years} years, {age_months} months  
Vehicle Class: {vehicle_class}, Fuel: {fuel_type}, RTO: {rto_code}  
{"Last Renewal: " + last_renewal_date.strftime("%d-%m-%Y") if last_renewal_date else "Never Renewed"}

=== GREEN TAX ===  
{chr(10).join(green_tax_lines)}  
Total Green Tax: ₹{green_tax_total}

=== RC RENEWAL ===  
Base Fee: ₹{rc_fee}  
Penalty ({months_penalty_rc} months @ ₹{charges["rc_renewal"][vehicle_class]["penalty_per_month"]}/month): ₹{rc_penalty_amount}  
Our Service Fee: ₹{rc_service_fee}

=== GRAND TOTAL ===  
Green Tax Total:  ₹{green_tax_total}  
RC Renewal Fee:   ₹{rc_fee}  
RC Penalty:       ₹{rc_penalty_amount}  
Service Charges:  ₹{rc_service_fee}  
─────────────────────  
GRAND TOTAL:      ₹{grand_total}
"""

        st.text_area("📋 Copy this Summary for Client (WhatsApp Friendly)", summary_text.strip(), height=350)
        st.text_area("🛠️ Internal Breakdown for Reference", internal_text.strip(), height=450)

        # === PDF Export ===
        green_tax_term_data = []
        for start, end in terms_due:
            m = (today.year - start.year) * 12 + (today.month - start.month)
            if vehicle_class == "Bike/Scooter":
                b = charges["green_tax"]["Bike/Scooter"]["base"]
                p = min(charges["green_tax"]["Bike/Scooter"]["penalty_per_month"] * m,
                        charges["green_tax"]["Bike/Scooter"]["max_penalty"])
            else:
                b = charges["green_tax"][vehicle_class][fuel_type]["base"]
                p = min(charges["green_tax"][vehicle_class][fuel_type]["penalty_per_month"] * m,
                        charges["green_tax"][vehicle_class][fuel_type]["max_penalty"])
            green_tax_term_data.append(((start, end), b, p, m))

        st.divider()
        pdf_bytes = generate_pdf(
            reg_no=reg_no, vehicle_class=vehicle_class, fuel_type=fuel_type,
            rto_code=rto_code, age_years=age_years, age_months=age_months,
            reg_date=reg_date, last_renewal_date=last_renewal_date,
            terms_due=terms_due, green_tax_term_data=green_tax_term_data,
            total_green_tax=total_green_tax, total_green_penalty=total_green_penalty,
            green_tax_total=green_tax_total, rc_fee=rc_fee,
            months_penalty_rc=months_penalty_rc, rc_penalty_amount=rc_penalty_amount,
            rc_penalty_per_month=charges["rc_renewal"][vehicle_class]["penalty_per_month"],
            rc_service_fee=rc_service_fee, grand_total=grand_total
        )
        st.download_button(
            label="⬇️ Download PDF Report",
            data=pdf_bytes,
            file_name=f"RC_Renewal_{reg_no.upper()}_{today.strftime('%d%m%Y')}.pdf",
            mime="application/pdf"
        )
