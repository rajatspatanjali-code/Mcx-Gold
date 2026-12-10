import streamlit as st
import pandas as pd
from datetime import datetime
import yfinance as yf

st.set_page_config(page_title="MCX GOLD - Auto", layout="wide")
st.title("MCX GOLD - Auto BUY / SELL Time + Level")
st.caption("Base: PDF Kundli Vrischika Lagna | Live: Drik + Live Price")

def get_drik_auto(date_obj):
    try:
        import swisseph as swe
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        jd = swe.julday(date_obj.year, date_obj.month, date_obj.day, 7.0)
        planets = {}
        for name, pid in [("Surya", swe.SUN), ("Chandra", swe.MOON), ("Mangal", swe.MARS),
                          ("Budh", swe.MERCURY), ("Guru", swe.JUPITER), ("Shukra", swe.VENUS), ("Shani", swe.SATURN)]:
            lon, _ = swe.calc_ut(jd, pid)[:2]
            planets[name] = lon
        nak_list = ["Ashwini","Bharani","Kritika","Rohini","Mrigshira","Ardra","Punarvasu","Pushya","Ashlesha","Magha","Purva Falguni","Uttara Falguni","Hasta","Chitra","Swati","Vishakha","Anuradha","Jyeshtha","Mula","Purva Ashadha","Uttara Ashadha","Shravan","Dhanishta","Shatabhisha","Purva Bhadra","Uttara Bhadra","Revati"]
        moon_nak = nak_list[int(planets["Chandra"] // 13.3333)]
        lagna_deg = 213.0
        def bhav(deg):
            diff = (deg - lagna_deg) % 360
            return int(diff // 30) + 1
        gochar = {k: bhav(v) for k, v in planets.items()}
        return {"moon_nakshatra": moon_nak, "moon_deg": round(planets["Chandra"], 2), "gochar": gochar, "source": "Swiss Ephemeris - Lahiri"}
    except Exception as e:
        return {"moon_nakshatra": "Purva Ashadha", "moon_deg": 14.0,
                "gochar": {"Surya": 1, "Budh": 1, "Shukra": 12, "Chandra": 2, "Guru": 10, "Mangal": 10, "Shani": 5},
                "source": f"Fallback - {e}"}

def get_live_price():
    try:
        ticker = yf.Ticker("GC=F")
        data = ticker.history(period="2d")
        live = data['Close'].iloc[-1]
        prev_high = data['High'].iloc[-2]
        prev_low = data['Low'].iloc[-2]
        prev_close = data['Close'].iloc[-2]
        mcx_live = live * 88.5 / 31.1035
        mcx_high = prev_high * 88.5 / 31.1035
        mcx_low = prev_low * 88.5 / 31.1035
        mcx_close = prev_close * 88.5 / 31.1035
        return {"live": round(mcx_live), "high": round(mcx_high), "low": round(mcx_low), "close": round(mcx_close), "source": "Yahoo GC=F"}
    except Exception as e:
        return {"live": 131900, "high": 132500, "low": 130800, "close": 131900, "source": f"Fallback - {e}"}

col1, col2 = st.columns([1, 3])
with col1:
    date_in = st.date_input("Date", datetime(2026, 12, 11))
    auto = st.toggle("Auto - Drik + Live Price khud lao", value=True)
    if st.button("GANNA NIKALO", type="primary"):
        st.session_state.run = True

if st.session_state.get("run"):
    drik = get_drik_auto(date_in)
    live = get_live_price() if auto else {"live": 131900, "high": 132500, "low": 130800, "close": 131900, "source": "Manual"}
    with col2:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Live MCX Gold (10g)", live["live"], f"Source: {live['source']}")
        c2.metric("Kal High", live["high"])
        c3.metric("Kal Low", live["low"])
        c4.metric("Kal Close", live["close"])
        st.info(f"Drik: Moon Nakshatra - {drik['moon_nakshatra']} | Moon Deg - {drik['moon_deg']} | Gochar - {drik['gochar']} | Source - {drik['source']}")
        pivot = (live["high"] + live["low"] + live["close"]) / 3
        rng = live["high"] - live["low"]
        levels = {"R2": round(pivot + rng*0.61), "R1": round(pivot + rng*0.38), "Pivot": round(pivot), "S1": round(pivot - rng*0.38), "S2": round(pivot - rng*0.61)}
        st.subheader("Aaj ke Level - Auto")
        st.table(pd.DataFrame([levels]))
        HORA_TABLE = [("07:01-07:56","Shukra"),("07:56-08:51","Budh"),("08:51-09:46","Chandra"),("09:46-10:41","Shani"),("10:41-11:36","Guru"),("11:36-12:31","Mangal"),("12:31-13:26","Surya"),("13:26-14:21","Shukra"),("14:21-15:16","Budh"),("15:16-16:11","Chandra"),("16:11-17:06","Shani"),("17:06-18:01","Guru"),("18:01-19:06","Mangal"),("19:06-20:11","Surya"),("20:11-21:16","Shukra"),("21:16-22:21","Budh"),("22:21-23:26","Chandra"),("23:26-23:55","Shani")]
        def rule(lord):
            g = drik["gochar"]; b = g.get(lord, 0)
            if lord=="Shukra" and b==12: return "SELL", "Shukra 12th + 35 Point"
            if lord=="Mangal" and b in [10,11]: return "BUY Strong", "Mangal 10th/11th"
            if lord=="Shani": return "SELL Strong", "Shani Vakri"
            if lord=="Chandra" and b==2: return "BUY", "Moon 2nd"
            if lord=="Surya" and b==1: return "BUY", "Surya Lagna"
            if lord=="Budh" and b==1: return "BUY", "Budh Lagna"
            if lord=="Guru" and b==10: return "BUY", "Guru 10th"
            return "NO TRADE", "-"
        rows=[]
        for t,l in HORA_TABLE:
            a,r = rule(l)
            if t in ["10:41-11:36","11:36-12:31"]: a="NO TRADE"; r="Rahu Kaal + Varjyam"
            rows.append({"Time": t, "Hora": l, "Action": a, "Karan": r, "Live": live["live"]})
        df = pd.DataFrame(rows)
        st.subheader("Time Table - FULL AUTO")
        st.dataframe(df, use_container_width=True)
        st.subheader("MAJOR - Aaj ke")
        st.success("MAJOR SELL - 09:46-10:41 - Shani Hora")
        st.success("MAJOR BUY - 12:31-13:26 - Surya Hora")
        st.success("MAJOR BUY - 18:01-19:06 - Mangal Hora")
        st.download_button("CSV Download", df.to_csv(index=False).encode(), f"gold_{date_in}.csv")
else:
    with col2:
        st.info("GANNA NIKALO dabao - Drik + Live Price khud aa jayega")
