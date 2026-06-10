# RRC Calculator — Codebase Analysis

> **Generated:** 2026-06-10  
> **Repository:** `romeshb/RRC_Calculator`  
> **Location:** `c:\Users\Admin\OneDrive\Documents\Repo\RRC_Calculator`

---

## 📁 Project Structure

```
RRC_Calculator/
├── main.py           # Core Streamlit application (158 lines)
├── requirement.txt   # Python dependencies
└── .git/             # Git version control
```

---

## 📦 Dependencies

| Package     | Version  | Purpose                          |
|-------------|----------|----------------------------------|
| `streamlit` | latest   | Web UI framework (only dependency) |
| `datetime`  | built-in | Date arithmetic for age & term calculations |

---

## 🎯 Application Purpose

**RC Renewal & Green Tax Calculator** — A Streamlit web app tailored for the **Maharashtra State RTO** (Regional Transport Office).  
It helps agents/users calculate the total charges due when renewing a vehicle's RC (Registration Certificate) and Green Tax for:
- Bikes / Scooters
- Cars (Petrol & Diesel)

Supported RTO codes: **MH12** and **MH14** (Pune & Nashik regions).

---

## ⚙️ Charges Configuration (`charges` dict)

All fee logic is centralised in a top-level `charges` dictionary (lines 7–23), making it easy to update without touching logic.

### RC Service Charges (`charges["rc_service"]`)
Agent's service fee for processing the RC renewal.

| Vehicle Class   | MH12   | MH14   |
|-----------------|--------|--------|
| Bike/Scooter    | ₹2,500 | ₹3,000 |
| Car             | ₹3,000 | ₹3,500 |

### Green Tax (`charges["green_tax"]`)
Charged per 5-year term after the vehicle crosses 15 years of age.

| Vehicle Class   | Fuel    | Base Tax | Penalty/Month | Max Penalty |
|-----------------|---------|----------|---------------|-------------|
| Bike/Scooter    | —       | ₹2,000   | ₹40           | ₹2,000      |
| Car             | Petrol  | ₹3,000   | ₹60           | ₹3,000      |
| Car             | Diesel  | ₹3,500   | ₹70           | ₹3,500      |

### RC Renewal Fees (`charges["rc_renewal"]`)
Government renewal fee for the RC book.

| Vehicle Class   | Base Fee | Penalty/Month |
|-----------------|----------|---------------|
| Bike/Scooter    | ₹1,650   | ₹300          |
| Car             | ₹6,050   | ₹500          |

> **Note:** RC penalty is only applied if the latest renewal term started **on or after 01 April 2022**.

---

## 🔧 Core Functions

### `calculate_vehicle_age(reg_date)` — Lines 26–30

```python
def calculate_vehicle_age(reg_date):
    delta = today - reg_date
    years = delta.days // 365
    months = (delta.days % 365) // 30
    return years, months
```

**Purpose:** Calculates vehicle age from registration date to today.  
**Returns:** `(years: int, months: int)` tuple.  
**Limitation:** Uses simple 365/30-day approximation — does not account for leap years or variable month lengths.

---

### `calculate_terms(reg_date, last_renewed=None)` — Lines 32–52

```python
def calculate_terms(reg_date, last_renewed=None):
    ...
    expiry_date = reg_date.replace(year=reg_date.year + 15)
    ...
    while start_date < today:
        end_date = start_date.replace(year=start_date.year + 5)
        ...
```

**Purpose:** Determines all 5-year renewal terms that have elapsed since the vehicle's 15-year RC expiry.  
**Logic:**
1. Computes first expiry = `reg_date + 15 years`
2. If `last_renewed` is provided and is later than expiry, use it as the starting point
3. Iterates in 5-year blocks from the start date up to today
4. Each block represents one pending Green Tax term

**Returns:** `List[Tuple[date, date]]` — list of `(start, end)` date pairs for each outstanding term.

---

## 🖥️ Streamlit UI Layout

### Input Panel (Two-Column Grid — Lines 59–74)

**Column 1:**
| Field | Widget | Notes |
|---|---|---|
| Registration Number | `text_input` | Free text, uppercased in output |
| Registration Date | `date_input` | Min: 1990-01-01, Max: today |
| Class of Vehicle | `radio` | Car / Bike/Scooter |
| Vehicle Owner Type | `radio` | Individual / Other than Personal (collected but not used in calculation) |
| RTO Code | `selectbox` | MH12 / MH14 |

**Column 2:**
| Field | Widget | Notes |
|---|---|---|
| Fuel Type | `selectbox` | Petrol / Diesel — disabled for Bike/Scooter |
| RC Renewed Before? | `checkbox` | Toggles last renewal date input |
| Last Renewal Date | `date_input` | Only shown when checkbox is ticked |

---

## 📊 Calculation Flow (on button press — Lines 77–157)

```
User clicks "Calculate Charges"
        │
        ▼
1. calculate_vehicle_age(reg_date)
        │
        ▼
2. calculate_terms(reg_date, last_renewal_date)
        │
        ▼
3. For each term → compute Green Tax base + capped penalty
        │
        ▼
4. For last term only → compute RC Renewal fee + penalty (if ≥ Apr 2022)
        │
        ▼
5. Look up RC Service Fee from charges["rc_service"]
        │
        ▼
6. Render two text areas:
   ├── Client Summary (WhatsApp-friendly)
   └── Internal Breakdown
```

---

## 📤 Output Format

### Client Summary (WhatsApp-Friendly)
A formatted multi-line text ready to be copy-pasted into WhatsApp:
- Vehicle reg no, age
- Expiry date and current term
- Green tax and penalty breakdown
- RC renewal fees and service charges

### Internal Breakdown
More verbose breakdown for the agent's reference:
- Per-term Green Tax details
- Month-wise penalty calculation
- Service fee line

---

## ⚠️ Known Issues / Observations

| # | Issue | Severity | Details |
|---|-------|----------|---------|
| 1 | `owner_type` field unused | Low | `Vehicle Owner Type` is collected from the user but never used in any calculation. |
| 2 | Approximate date math | Low | Vehicle age uses `365/30` approximation; could be off by a few days near boundaries. |
| 3 | No input validation | Medium | No check that `reg_date` is at least 15 years ago before calculating RC terms. If vehicle is under 15 years old, `terms_due` will be empty and referencing `terms_due[-1]` will raise an `IndexError`. |
| 4 | Green Tax term overlap | Low | If `last_renewal_date` falls mid-term, the whole term from that date is charged, which may overcharge. |
| 5 | Single file app | Low | All config, logic, and UI are in one `main.py` — separation of concerns would improve maintainability at scale. |
| 6 | No total grand summary | Low | There is no single "Grand Total" line combining all charges for quick reference. |

---

## 💡 Potential Enhancements

- [ ] Input validation: warn/block if vehicle is under 15 years old
- [ ] Add grand total calculation and display
- [ ] Move `charges` config to a separate `config.py` or JSON/YAML file
- [ ] Add support for more RTO codes (MH01–MH50)
- [ ] Use `Owner Type` in fee differentiation if applicable
- [ ] Use `dateutil.relativedelta` for more accurate age/term calculations
- [ ] Add PDF export of the summary
- [ ] Add history/log of past calculations

---

## 🚀 How to Run

```bash
# Install dependencies
pip install streamlit

# Run the app
streamlit run main.py
```

The app will open at `http://localhost:8501` by default.

---

*End of analysis.*
