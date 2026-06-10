# === Charges Configuration ===
# Edit fees here without touching the main application logic.

charges = {
    "rc_service": {
        "Bike/Scooter": {"MH12": 2500, "MH14": 3000},
        "Car":          {"MH12": 3000, "MH14": 3500},
    },
    "green_tax": {
        "Bike/Scooter": {"base": 2000, "penalty_per_month": 40, "max_penalty": 2000},
        "Car": {
            "Petrol": {"base": 3000, "penalty_per_month": 60, "max_penalty": 3000},
            "Diesel": {"base": 3500, "penalty_per_month": 70, "max_penalty": 3500},
        },
    },
    "rc_renewal": {
        "Bike/Scooter": {"base": 1650, "penalty_per_month": 300},
        "Car":          {"base": 6050, "penalty_per_month": 500},
    },
}
