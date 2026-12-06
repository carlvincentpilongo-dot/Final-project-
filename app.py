import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="CalTech", page_icon="🛠️", layout="wide")

COLUMNS = ["Time", "Category", "Inputs", "Result"]

if "history" not in st.session_state:
    st.session_state.history = []


# ---------- Logic functions (Logic & Core Programmer) ----------
def ohms_law(voltage, resistance):
    """Return current (A) and power (W). Raises ValueError on bad input."""
    if resistance <= 0:
        raise ValueError("Resistance must be greater than zero.")
    if voltage < 0:
        raise ValueError("Voltage cannot be negative.")
    current = voltage / resistance
    return current, voltage * current


def stress_strain(force, area, delta_l, length):
    """Return stress (MPa), strain, and Young's modulus (GPa)."""
    if area <= 0 or length <= 0:
        raise ValueError("Area and original length must be greater than zero.")
    if force < 0 or delta_l < 0:
        raise ValueError("Force and elongation cannot be negative.")
    stress = force / area  # N/mm^2 = MPa
    strain = delta_l / length
    modulus = stress / strain / 1000 if strain > 0 else None
    return stress, strain, modulus


def cylinder(radius, height):
    """Return volume (m^3) and total surface area (m^2)."""
    import math
    if radius <= 0 or height <= 0:
        raise ValueError("Radius and height must be greater than zero.")
    volume = math.pi * radius ** 2 * height
    area = 2 * math.pi * radius * (radius + height)
    return volume, area


def fluid_pressure(density, depth):
    """Return gauge pressure in kPa using P = rho * g * h."""
    if density <= 0:
        raise ValueError("Density must be greater than zero.")
    if depth < 0:
        raise ValueError("Depth cannot be negative.")
    return density * 9.81 * depth / 1000


def convert_temp(value, from_unit):
    """Return a dict of C, F, K values."""
    if from_unit == "Celsius":
        c = value
    elif from_unit == "Fahrenheit":
        c = (value - 32) * 5 / 9
    else:
        c = value - 273.15
    if c < -273.15:
        raise ValueError("Temperature is below absolute zero.")
    return {"°C": c, "°F": c * 9 / 5 + 32, "K": c + 273.15}


UNIT_TABLES = {
    "Length": {"mm": 0.001, "cm": 0.01, "m": 1, "km": 1000,
               "inch": 0.0254, "ft": 0.3048, "yard": 0.9144, "mile": 1609.344},
    "Weight": {"g": 0.001, "kg": 1, "lb": 0.45359237, "oz": 0.028349523},
}


def convert_unit(value, from_unit, to_unit, table):
    if value < 0:
        raise ValueError("Measurement cannot be negative.")
    return value * table[from_unit] / table[to_unit]


def save_record(category, inputs, result):
    st.session_state.history.append({
        "Time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Category": category,
        "Inputs": inputs,
        "Result": result,
    })


def history_df():
    return pd.DataFrame(st.session_state.history, columns=COLUMNS)


# ---------- Layout (UI/UX Lead) ----------
st.title("🛠️ CalTech")
st.caption("Engineering Formula & Unit Converter | BES 212")
with st.sidebar:
    st.title("🛠️ CalTech")
    st.caption("Engineering Formula & Unit Converter")
    st.divider()
    st.subheader("How to use")
    st.markdown(
        """
1. Open the **Calculator** tab.
2. Choose a calculation from the dropdown.
3. Enter your values and press **Calculate** or **Convert**.
4. See all past results in **History**.
5. Download your records as a **CSV** file.
6. Check the **Dashboard** for summary charts.
        """
    )
    st.divider()
    st.metric("Calculations done", len(st.session_state.history))
    st.caption("BES 212 – Computer Fundamentals and Programming")

tab_dash, tab_calc, tab_hist, tab_team = st.tabs(
    ["📊 Dashboard", "🧮 Calculator", "📜 History", "👥 About Team"]
)

# ---------- Calculator tab ----------
with tab_calc:
    category = st.selectbox(
        "Choose calculation",
        ["Ohm's Law & Power", "Stress & Strain", "Cylinder Volume & Area",
         "Fluid Pressure", "Temperature Converter", "Unit Converter"],
    )

    try:
        if category == "Ohm's Law & Power":
            v = st.number_input("Voltage (V)", value=12.0)
            r = st.number_input("Resistance (Ω)", value=4.0)
            if st.button("Calculate"):
                i, p = ohms_law(v, r)
                st.success(f"Current = {i:.3f} A | Power = {p:.3f} W")
                save_record(category, f"V={v} V, R={r} Ω", f"I={i:.3f} A, P={p:.3f} W")

        elif category == "Stress & Strain":
            f = st.number_input("Force (N)", value=1000.0)
            a = st.number_input("Cross-section area (mm²)", value=50.0)
            dl = st.number_input("Elongation ΔL (mm)", value=0.5)
            l0 = st.number_input("Original length (mm)", value=200.0)
            if st.button("Calculate"):
                s, e, m = stress_strain(f, a, dl, l0)
                msg = f"Stress = {s:.2f} MPa | Strain = {e:.5f}"
                if m is not None:
                    msg += f" | E = {m:.2f} GPa"
                else:
                    msg += " | E undefined (zero strain)"
                st.success(msg)
                save_record(category, f"F={f} N, A={a} mm², ΔL={dl} mm, L0={l0} mm", msg)

        elif category == "Cylinder Volume & Area":
            rad = st.number_input("Radius (m)", value=0.5)
            h = st.number_input("Height (m)", value=2.0)
            if st.button("Calculate"):
                vol, area = cylinder(rad, h)
                st.success(f"Volume = {vol:.4f} m³ | Surface area = {area:.4f} m²")
                save_record(category, f"r={rad} m, h={h} m",
                            f"V={vol:.4f} m³, A={area:.4f} m²")

        elif category == "Fluid Pressure":
            rho = st.number_input("Fluid density (kg/m³)", value=1000.0)
            d = st.number_input("Depth (m)", value=10.0)
            if st.button("Calculate"):
                p = fluid_pressure(rho, d)
                st.success(f"Gauge pressure = {p:.2f} kPa")
                save_record(category, f"ρ={rho} kg/m³, h={d} m", f"P={p:.2f} kPa")

        elif category == "Unit Converter":
            kind = st.selectbox("Measurement type", list(UNIT_TABLES.keys()))
            table = UNIT_TABLES[kind]
            units = list(table.keys())
            val = st.number_input("Value", value=1.0)
            col1, col2 = st.columns(2)
            from_u = col1.selectbox("From", units, index=0)
            to_u = col2.selectbox("To", units, index=min(1, len(units) - 1))
            if st.button("Convert"):
                out = convert_unit(val, from_u, to_u, table)
                text = f"{val} {from_u} = {out:.6g} {to_u}"
                st.success(text)
                save_record(f"Unit Converter ({kind})", f"{val} {from_u} → {to_u}", text)

        else:
            t = st.number_input("Temperature value", value=25.0)
            unit = st.radio("From", ["Celsius", "Fahrenheit", "Kelvin"], horizontal=True)
            if st.button("Convert"):
                out = convert_temp(t, unit)
                text = " | ".join(f"{k}: {val:.2f}" for k, val in out.items())
                st.success(text)
                save_record(category, f"{t} {unit}", text)

    except ValueError as err:
        st.error(str(err))
    except Exception:
        st.warning("Something went wrong. Please check your inputs.")

# ---------- History tab ----------
with tab_hist:
    df = history_df()
    if df.empty:
        st.info("No calculations yet. Use the Calculator tab.")
    else:
        keyword = st.text_input("Filter by category or keyword")
        shown = df
        if keyword.strip():
            mask = df.apply(
                lambda row: keyword.lower() in " ".join(row.astype(str)).lower(), axis=1
            )
            shown = df[mask]
        st.dataframe(shown, use_container_width=True)
        st.download_button(
            "⬇️ Download history (CSV)",
            df.to_csv(index=False).encode("utf-8"),
            file_name="calculation_history.csv",
            mime="text/csv",
        )

    st.divider()
    up = st.file_uploader("Reload saved history (CSV)", type="csv")
    if up is not None and st.button("Load file"):
        try:
            loaded = pd.read_csv(up)
            if list(loaded.columns) != COLUMNS:
                st.error("Invalid file. Columns must be: " + ", ".join(COLUMNS))
            else:
                st.session_state.history = loaded.to_dict("records")
                st.success(f"Loaded {len(loaded)} records.")
                st.rerun()
        except Exception:
            st.error("Could not read that file.")

    if st.button("🗑️ Clear history"):
        st.session_state.history = []
        st.rerun()

# ---------- Dashboard tab ----------
with tab_dash:
    df = history_df()
    c1, c2, c3 = st.columns(3)
    c1.metric("Total calculations", len(df))
    c2.metric("Categories used", df["Category"].nunique() if not df.empty else 0)
    c3.metric("Most used", df["Category"].mode()[0] if not df.empty else "—")

    if df.empty:
        st.info("Run a few calculations to see your usage chart.")
    else:
        st.subheader("Calculations per category")
        st.bar_chart(df["Category"].value_counts())
        st.subheader("Latest 5 records")
        st.dataframe(df.tail(5), use_container_width=True)

# ---------- About tab ----------
with tab_team:
    st.subheader("Group Members")
    members = [
        ("Member 1 Vervie Samuelle L. Bauya", "UI/UX & Layout Lead"),
        ("Member 2 Carl Vincent O. Pilongo", "Logic & Core Programmer"),
        ("Member 3 Jerson Cordova", "Data, Deployment & QA Lead"),
    ]
    for name, role in members:
        st.write(f"**{name}** — {role}")
    st.caption("BES 212 – Computer Fundamentals and Programming")
