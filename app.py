import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import io
import graphviz

# --- CONFIGURAZIONE PAGINA ---
st.set_page_config(page_title="Esercizio Costo Generalizzato Avanzato", layout="wide")

# --- 1. GESTIONE STATO E RESET ---
# Valori estratti esattamente dal report PDF "Bra - Polytechnic of Turin"
default_values = {
    # Sidebar Base
    "distanza": 60.0,
    "giorni": 220,
    "vot": 10.0,
    # Sidebar Avanzata
    "vot_mult_auto": 1.5,  # Driving stress factor
    "vot_mult_pt": 0.8,  # Rail comfort factor
    "vot_mult_active": 1.2,  # Dedotto da calcoli report (41€ tempo / 205 min)
    "co2_auto": 130.0,
    "co2_moto": 80.0,
    "co2_pt": 30.0,
    # Auto Privata (Opel Corsa 2012)
    "anno_imm": 2012, "anno_acq": 2024, "cilindrata": 1248, "potenza": 70,
    "fuel_type": "Benzina",
    "cons_urb": 12.0, "cons_extra": 21.0, "km_tot": 12000.0,
    "price_P": 4500.0, "price_Vr": 1500.0, "life_n": 2, "rate_i": 4.0,
    "rca": 500.0, "bollo": 162.54, "box": 0.0, "rev": 40.0,
    "tyres": 120.0, "oil": 150.0, "repair": 200.0, "maint": 100.0,
    "fuel_price": 1.80, "park_dest": 3.30, "time_auto": 80,
    # Car Sharing
    "cs_sblocco": 1.0, "cs_min": 0.29, "cs_t_guida": 80, "cs_t_acc": 10,
    # Bici Privata
    "bici_costo": 80.0, "bici_km": 1500.0, "bici_t": 205,
    # Bike Sharing
    "bs_sblocco": 1.0, "bs_min": 0.25, "bs_t_guida": 205, "bs_t_acc": 5,
    # Scooter Sharing
    "ss_sblocco": 1.0, "ss_min": 0.29, "ss_t_guida": 175, "ss_t_acc": 5,
    # Taxi
    "taxi_price": 90.0, "taxi_att": 10, "taxi_t": 80,
    # TPL (Treno SFM4)
    "pt_ticket": 2.50, "pt_access_cost": 0.0,
    "pt_acc": 12, "pt_att": 5, "pt_board": 52, "pt_inter": 0, "pt_egr": 15
}

# Inizializza session state
for key, value in default_values.items():
    if key not in st.session_state:
        st.session_state[key] = value


# Funzione Reset
def reset_to_zero():
    for key in default_values.keys():
        # Gestione speciale per gli slider che hanno il minimo a 0.5
        if "vot_mult" in key:
            st.session_state[key] = 0.5
        # Gestione per il tipo di carburante (non può essere 0)
        elif key == "fuel_type":
            st.session_state[key] = "Benzina"
        # Tutto il resto a 0
        else:
            if isinstance(default_values[key], float):
                st.session_state[key] = 0.0
            else:
                st.session_state[key] = 0
    st.rerun()


st.title("🎓 Esercizio: Calcolo Costo Generalizzato Casa-Politecnico")
st.markdown("Applicazione completa con i parametri del report: **Bra ➔ Politecnico di Torino**.")

# --- SIDEBAR ---
st.sidebar.header("Parametri Generali")
st.sidebar.button("🔄 Reset ai valori di default", on_click=reset_to_zero)
st.sidebar.markdown("---")

distanza_viaggio = st.sidebar.number_input("Distanza Casa-Politecnico (km)", step=0.1, key="distanza")
giorni_lavorativi = st.sidebar.number_input("Giorni di viaggio all'anno", key="giorni")
vot = st.sidebar.number_input("Value of Time Base (VOT) (€/ora)", step=0.5, key="vot")

st.sidebar.markdown("---")
with st.sidebar.expander("⚙️ Opzioni Avanzate (Sostenibilità & Percezione)", expanded=False):
    st.markdown("**Percezione del Tempo (Moltiplicatori)**")
    vot_mult_auto = st.slider("Stress Guida (Auto/Moto)", 0.5, 2.0, key="vot_mult_auto")
    vot_mult_pt = st.slider("Comfort TPL (Treno/Bus)", 0.5, 2.0, key="vot_mult_pt")
    vot_mult_active = st.slider("Fatica Fisica (Bici/Piedi)", 0.5, 2.5, key="vot_mult_active")

    st.markdown("**Emissioni CO₂ (g/km)**")
    co2_factor_auto = st.number_input("Auto (g/km)", value=130.0, key="co2_auto")
    co2_factor_pt = st.number_input("TPL (g/km/pax)", value=30.0, key="co2_pt")


# [Il resto del codice rimane invariato per mantenere le funzionalità esistenti]


# [Restante codice invariato...]

# Funzione ausiliaria tempo
def calc_tempo_costo(minuti, vot_orario, multiplier=1.0):
    return (minuti / 60) * vot_orario * multiplier

risultati = []

# =============================================================================
# SEZIONE 1: AUTO PRIVATA
# =============================================================================
st.header("1. Auto Privata")
col1, col2 = st.columns(2)
with col1:
    st.subheader("Caratteristiche Veicolo")
    anno_immatricolazione = st.number_input("Anno di immatricolazione", format="%d", step=1, key="anno_imm")
    anno_acquisto = st.number_input("Anno di acquisto (se usata)", format="%d", step=1, key="anno_acq")
    cilindrata = st.number_input("Cilindrata (cm³)", step=1, key="cilindrata")
    potenza = st.number_input("Potenza Max (kW)", step=1, key="potenza")
    alimentazione = st.selectbox("Tipo di carburante", ["Benzina", "Diesel", "GPL", "Metano", "Elettrico", "Ibrido"], key="fuel_type")
    consumo_urbano = st.number_input("Consumo medio urbano (km/l)", step=0.1, key="cons_urb")
    consumo_extra = st.number_input("Consumo medio extra-urbano (km/l)", step=0.1, key="cons_extra")
    km_totali_annui = st.number_input("Kilometri medi percorsi in un anno (Totali)", step=100.0, key="km_tot")

with col2:
    st.subheader("Parametri Ammortamento")
    P = st.number_input("Prezzo acquisto auto (P) [€]", step=100.0, key="price_P")
    Vr = st.number_input("Valore residuo presunto (Vr) [€]", step=100.0, key="price_Vr")
    n = st.number_input("Vita utile presunta (n) [anni]", min_value=0, step=1, key="life_n")
    i_perc = st.number_input("Tasso di interesse (i) [%]", step=0.1, key="rate_i")
    i = i_perc / 100.0

    A = 0.0
    if n > 0:
        if i > 0:
            fattore = ((1 + i) ** n * i) / ((1 + i) ** n - 1)
            A = (P - Vr) * fattore + (Vr * i)
        else:
            A = (P - Vr) / n
    
    st.info(f"💰 Ammortamento Tecnico Annuo (A) calcolato: **€ {A:.2f}**")

    with st.expander("ℹ️ Dettagli calcolo Ammortamento"):
        st.markdown("**Formula usata (dal PDF Pag. 2):**")
        st.latex(r"A = (P - V_R) \cdot \frac{(1+i)^n \cdot i}{(1+i)^n - 1} + (V_R \cdot i)")
        st.markdown("**Sostituzione valori:**")
        st.code(f"A = ({P} - {Vr}) * [((1+{i:.2f})^{n} * {i:.2f}) / ((1+{i:.2f})^{n} - 1)] + ({Vr} * {i:.2f})")
        st.markdown(f"**Risultato:** € {A:.4f}")

st.markdown("---")

c_fissi, c_var = st.columns(2)
with c_fissi:
    st.subheader("Costi Fissi [€/anno]")
    rca = st.number_input("Assicurazione RCA", step=10.0, key="rca")
    bollo = st.number_input("Bollo (Tassa di proprietà)", step=10.0, key="bollo")
    st.write(f"Ammortamento Tecnico (A): € {A:.2f}")
    box = st.number_input("Spese ricovero (Box/Parcheggio)", step=10.0, key="box")
    revisione = st.number_input("Revisione (quota annuale)", step=10.0, key="rev")
    tot_costi_fissi_annui = rca + bollo + A + box + revisione
    st.metric("TOT. Costi Fissi Annui", f"€ {tot_costi_fissi_annui:.2f}")
    
    with st.expander("ℹ️ Dettagli Costi Fissi"):
        st.markdown("**Formula Somma:**")
        st.latex(r"C_{fissi} = RCA + Bollo + Ammortamento + Box + Revisione")
        st.markdown("**Calcolo:**")
        st.code(f"{rca} + {bollo} + {A:.2f} + {box} + {revisione}")

with c_var:
    st.subheader("Costi Variabili [€/anno]")
    pneumatici = st.number_input("Pneumatici (Tyres)", step=10.0, key="tyres")
    olio = st.number_input("Olio motore (Engine oil)", step=10.0, key="oil")
    riparazioni = st.number_input("Riparazioni (Repair)", step=10.0, key="repair")
    manutenzione = st.number_input("Manutenzione ordinaria", step=10.0, key="maint")
    tot_costi_variabili_annui_manutenzione = pneumatici + olio + riparazioni + manutenzione
    st.metric("TOT. Variabili (Manutenzione) Annui", f"€ {tot_costi_variabili_annui_manutenzione:.2f}")
    
    with st.expander("ℹ️ Dettagli Costi Variabili"):
        st.markdown("**Formula Somma:**")
        st.latex(r"C_{var} = Pneumatici + Olio + Riparazioni + Manutenzione")
        st.markdown("**Calcolo:**")
        st.code(f"{pneumatici} + {olio} + {riparazioni} + {manutenzione}")

st.subheader("Costo Carburante e Parcheggio")
col_fuel1, col_fuel2 = st.columns(2)
with col_fuel1:
    prezzo_litro = st.number_input(f"Prezzo {alimentazione} (€/l o €/kWh)", step=0.01, key="fuel_price")
with col_fuel2:
    costo_parcheggio_poli = st.number_input("Costo parcheggio destinazione (a viaggio)", step=0.10, key="park_dest")
    tempo_auto = st.number_input("Tempo viaggio Auto (min)", step=1, key="time_auto")

# CALCOLO AUTO FINALE
costo_km_fissi = tot_costi_fissi_annui / km_totali_annui if km_totali_annui > 0 else 0
costo_km_var_manut = tot_costi_variabili_annui_manutenzione / km_totali_annui if km_totali_annui > 0 else 0
costo_km_carburante = prezzo_litro / consumo_urbano if consumo_urbano > 0 else 0

costo_km_totale = costo_km_fissi + costo_km_var_manut + costo_km_carburante
costo_monetario_auto = (costo_km_totale) * distanza_viaggio + costo_parcheggio_poli
costo_tempo_auto = calc_tempo_costo(tempo_auto, vot, vot_mult_auto)
cg_auto = costo_monetario_auto + costo_tempo_auto
co2_tot_auto = (co2_factor_auto * distanza_viaggio) / 1000

risultati.append({
    "Modo": "Auto Privata", "Monetario": costo_monetario_auto, "Tempo": costo_tempo_auto, 
    "Totale": cg_auto, "CO2 (kg)": co2_tot_auto, "Fissi Annui": tot_costi_fissi_annui, "Var Unitario": (costo_km_var_manut + costo_km_carburante) * distanza_viaggio + costo_parcheggio_poli
})

col_res1, col_res2 = st.columns(2)
with col_res1: st.success(f"🚘 Costo Generalizzato AUTO: **€ {cg_auto:.2f}**")
with col_res2: st.info(f"🌍 Emissioni CO₂ stimate: **{co2_tot_auto:.2f} kg**")

with st.expander("ℹ️ Dettagli calcolo Costo Generalizzato Auto"):
    st.markdown("**1. Costo Chilometrico (€/km):**")
    st.latex(r"C_{km} = \frac{Fissi_{annui}}{Km_{tot}} + \frac{Var_{annui}}{Km_{tot}} + \frac{P_{benzina}}{Consumo}")
    st.code(f"C_km = {tot_costi_fissi_annui:.2f}/{km_totali_annui} + {tot_costi_variabili_annui_manutenzione:.2f}/{km_totali_annui} + {prezzo_litro}/{consumo_urbano}")
    st.write(f"Totale per km = € {costo_km_totale:.3f}")
    
    st.markdown("**2. Costo Monetario Viaggio:**")
    st.latex(r"C_{mon} = (C_{km} \times Distanza) + Parcheggio")
    st.code(f"C_mon = ({costo_km_totale:.3f} * {distanza_viaggio}) + {costo_parcheggio_poli} = {costo_monetario_auto:.2f}")
    
    st.markdown("**3. Costo Generalizzato Totale:**")
    st.latex(r"CG = C_{mon} + (Tempo_{h} \times VOT \times StressFactor)")
    st.code(f"CG = {costo_monetario_auto:.2f} + ({tempo_auto}/60 * {vot} * {vot_mult_auto})")

# =============================================================================
# SEZIONE 2: ALTRI MODI
# =============================================================================
st.header("2. Altre Modalità di Trasporto")
tabs = st.tabs(["Car Sharing", "Bici Privata", "Bike Sharing", "Scooter Sharing", "Taxi/Uber", "Trasporto Pubblico"])

# --- CAR SHARING ---
with tabs[0]:
    st.subheader("Car Sharing")
    cs_sblocco = st.number_input("Costo sblocco (€)", step=0.1, key="cs_sblocco")
    cs_minuto = st.number_input("Tariffa al minuto (€/min)", step=0.01, key="cs_min")
    cs_tempo_guida = st.number_input("Tempo di guida (min)", step=1, key="cs_t_guida")
    cs_tempo_accesso = st.number_input("Tempo per raggiungere l'auto (min)", step=1, key="cs_t_acc")

    cs_monetario = cs_sblocco + (cs_minuto * cs_tempo_guida)
    cs_tempo_tot = cs_tempo_guida + cs_tempo_accesso
    cs_costo_tempo = calc_tempo_costo(cs_tempo_tot, vot, vot_mult_auto)
    cs_cg = cs_monetario + cs_costo_tempo
    co2_cs = (co2_factor_auto * distanza_viaggio) / 1000

    risultati.append({
        "Modo": "Car Sharing", "Monetario": cs_monetario, "Tempo": cs_costo_tempo, 
        "Totale": cs_cg, "CO2 (kg)": co2_cs, "Fissi Annui": 0, "Var Unitario": cs_monetario
    })
    st.write(f"Costo Generalizzato: € {cs_cg:.2f}")
    with st.expander("ℹ️ Dettagli calcolo Car Sharing"):
        st.markdown(f"**Stress Guida (Auto/Moto):** {vot_mult_auto:.2f}")
        st.latex(r"C_{mon} = Sblocco + (Tariffa_{min} \times T_{guida})")
        st.code(f"C_mon = {cs_sblocco} + ({cs_minuto} * {cs_tempo_guida}) = {cs_monetario:.2f}")
        st.latex(r"C_{tempo} = (T_{guida} + T_{accesso}) \times VOT \times StressFactor")
        st.code(f"C_tempo = ({cs_tempo_guida} + {cs_tempo_accesso})/60 * {vot} * {vot_mult_auto} = {cs_costo_tempo:.2f}")
        st.latex(r"CG = C_{mon} + C_{tempo}")
        st.code(f"CG = {cs_monetario:.2f} + {cs_costo_tempo:.2f} = {cs_cg:.2f}")

# --- BICI PRIVATA ---
with tabs[1]:
    st.subheader("Bici Privata")
    bici_costo_annuo = st.number_input("Costi totali annui Bici [€]", step=10.0, key="bici_costo")
    bici_km_annui = st.number_input("Km totali annui in bici", step=10.0, key="bici_km")
    bici_tempo = st.number_input("Tempo viaggio Bici (min)", step=1, key="bici_t")

    bici_monetario = (bici_costo_annuo / bici_km_annui * distanza_viaggio) if bici_km_annui > 0 else 0
    bici_costo_tempo = calc_tempo_costo(bici_tempo, vot, vot_mult_active)
    bici_cg = bici_monetario + bici_costo_tempo
    
    risultati.append({
        "Modo": "Bici Privata", "Monetario": bici_monetario, "Tempo": bici_costo_tempo, 
        "Totale": bici_cg, "CO2 (kg)": 0.0, "Fissi Annui": 0, "Var Unitario": bici_monetario
    })
    st.write(f"Costo Generalizzato: € {bici_cg:.2f}")
    with st.expander("ℹ️ Dettagli calcolo Bici Privata"):
        st.markdown(f"**Fatica Fisica (Bici/Piedi):** {vot_mult_active:.2f}")
        st.latex(r"C_{mon} = \frac{Costi_{annui}}{Km_{annui}} \times Distanza")
        st.code(f"C_mon = ({bici_costo_annuo} / {bici_km_annui}) * {distanza_viaggio} = {bici_monetario:.2f}")
        st.latex(r"C_{tempo} = T_{viaggio} \times VOT \times Fatica\ Fisica")
        st.code(f"C_tempo = {bici_tempo}/60 * {vot} * {vot_mult_active} = {bici_costo_tempo:.2f}")
        st.latex(r"CG = C_{mon} + C_{tempo}")
        st.code(f"CG = {bici_monetario:.2f} + {bici_costo_tempo:.2f} = {bici_cg:.2f}")

# --- BIKE SHARING ---
with tabs[2]:
    st.subheader("Bike Sharing")
    bs_sblocco = st.number_input("Sblocco Bike Sharing (€)", step=0.1, key="bs_sblocco")
    bs_min = st.number_input("Tariffa min Bike Sharing (€)", step=0.01, key="bs_min")
    bs_tempo_guida = st.number_input("Tempo viaggio Bici Sharing (min)", step=1, key="bs_t_guida")
    bs_tempo_acc = st.number_input("Tempo accesso a piedi (min)", step=1, key="bs_t_acc")

    bs_monetario = bs_sblocco + (bs_min * bs_tempo_guida)
    bs_tempo_tot = bs_tempo_guida + bs_tempo_acc
    bs_costo_tempo = calc_tempo_costo(bs_tempo_tot, vot, vot_mult_active)
    bs_cg = bs_monetario + bs_costo_tempo
    
    risultati.append({
        "Modo": "Bike Sharing", "Monetario": bs_monetario, "Tempo": bs_costo_tempo, 
        "Totale": bs_cg, "CO2 (kg)": 0.0, "Fissi Annui": 0, "Var Unitario": bs_monetario
    })
    st.write(f"Costo Generalizzato: € {bs_cg:.2f}")
    with st.expander("ℹ️ Dettagli calcolo Bike Sharing"):
        st.markdown(f"**Fatica Fisica (Bici/Piedi):** {vot_mult_active:.2f}")
        st.latex(r"C_{mon} = Sblocco + (Tariffa_{min} \times T_{viaggio})")
        st.code(f"C_mon = {bs_sblocco} + ({bs_min} * {bs_tempo_guida}) = {bs_monetario:.2f}")
        st.latex(r"C_{tempo} = (T_{viaggio} + T_{accesso}) \times VOT \times Fatica\ Fisica")
        st.code(f"C_tempo = ({bs_tempo_guida} + {bs_tempo_acc})/60 * {vot} * {vot_mult_active} = {bs_costo_tempo:.2f}")
        st.latex(r"CG = C_{mon} + C_{tempo}")
        st.code(f"CG = {bs_monetario:.2f} + {bs_costo_tempo:.2f} = {bs_cg:.2f}")

# --- SCOOTER SHARING ---
with tabs[3]:
    st.subheader("Scooter Sharing")
    ss_sblocco = st.number_input("Sblocco Monopattino (€)", step=0.1, key="ss_sblocco")
    ss_min = st.number_input("Tariffa min Monopattino (€)", step=0.01, key="ss_min")
    ss_tempo_guida = st.number_input("Tempo viaggio Monopattino (min)", step=1, key="ss_t_guida")
    ss_tempo_acc = st.number_input("Tempo accesso Monopattino (min)", step=1, key="ss_t_acc")

    ss_monetario = ss_sblocco + (ss_min * ss_tempo_guida)
    ss_tempo_tot = ss_tempo_guida + ss_tempo_acc
    ss_costo_tempo = calc_tempo_costo(ss_tempo_tot, vot, vot_mult_active)
    ss_cg = ss_monetario + ss_costo_tempo
    
    risultati.append({
        "Modo": "Scooter Sharing", "Monetario": ss_monetario, "Tempo": ss_costo_tempo, 
        "Totale": ss_cg, "CO2 (kg)": 0.0, "Fissi Annui": 0, "Var Unitario": ss_monetario
    })
    st.write(f"Costo Generalizzato: € {ss_cg:.2f}")
    with st.expander("ℹ️ Dettagli calcolo Scooter Sharing"):
        st.markdown(f"**Fatica Fisica (Bici/Piedi):** {vot_mult_active:.2f}")
        st.latex(r"C_{mon} = Sblocco + (Tariffa_{min} \times T_{viaggio})")
        st.code(f"C_mon = {ss_sblocco} + ({ss_min} * {ss_tempo_guida}) = {ss_monetario:.2f}")
        st.latex(r"C_{tempo} = (T_{viaggio} + T_{accesso}) \times VOT \times Fatica\ Fisica")
        st.code(f"C_tempo = ({ss_tempo_guida} + {ss_tempo_acc})/60 * {vot} * {vot_mult_active} = {ss_costo_tempo:.2f}")
        st.latex(r"CG = C_{mon} + C_{tempo}")
        st.code(f"CG = {ss_monetario:.2f} + {ss_costo_tempo:.2f} = {ss_cg:.2f}")

# --- TAXI ---
with tabs[4]:
    st.subheader("Taxi & Ride Hailing")
    taxi_prezzo = st.number_input("Prezzo totale corsa [€]", step=0.5, key="taxi_price")
    taxi_attesa = st.number_input("Tempo di attesa arrivo veicolo (min)", step=1, key="taxi_att")
    taxi_viaggio = st.number_input("Tempo viaggio a bordo (min)", step=1, key="taxi_t")

    taxi_tempo_tot = taxi_attesa + taxi_viaggio
    taxi_costo_tempo = calc_tempo_costo(taxi_tempo_tot, vot, vot_mult_auto)
    taxi_cg = taxi_prezzo + taxi_costo_tempo
    co2_taxi = (co2_factor_auto * distanza_viaggio) / 1000

    risultati.append({
        "Modo": "Taxi/Uber", "Monetario": taxi_prezzo, "Tempo": taxi_costo_tempo, 
        "Totale": taxi_cg, "CO2 (kg)": co2_taxi, "Fissi Annui": 0, "Var Unitario": taxi_prezzo
    })
    st.write(f"Costo Generalizzato: € {taxi_cg:.2f}")
    with st.expander("ℹ️ Dettagli calcolo Taxi"):
        st.markdown(f"**Stress Guida (Auto/Moto):** {vot_mult_auto:.2f}")
        st.latex(r"C_{mon} = P_{corsa}")
        st.code(f"C_mon = {taxi_prezzo:.2f}")
        st.latex(r"C_{tempo} = (T_{att} + T_{viaggio}) \times VOT \times StressFactor")
        st.code(f"C_tempo = ({taxi_attesa} + {taxi_viaggio})/60 * {vot} * {vot_mult_auto} = {taxi_costo_tempo:.2f}")
        st.latex(r"CG = C_{mon} + C_{tempo}")
        st.code(f"CG = {taxi_prezzo:.2f} + {taxi_costo_tempo:.2f} = {taxi_cg:.2f}")

# --- TPL ---
with tabs[5]:
    st.subheader("Trasporto Pubblico (PT)")
    pt_biglietto = st.number_input("Costo biglietto (o quota parte abbonamento)", step=0.1, key="pt_ticket")
    pt_access_cost = st.number_input("Costo Accesso Intermodale (es. Park&Ride, Benzina per stazione)", step=0.1, key="pt_access_cost")

    col_pt1, col_pt2, col_pt3, col_pt4 = st.columns(4)
    with col_pt1: t_acc = st.number_input("Tempo Accesso (piedi)", step=1, key="pt_acc")
    with col_pt2: t_att = st.number_input("Tempo Attesa fermata", step=1, key="pt_att")
    with col_pt3: t_bordo = st.number_input("Tempo a Bordo (totale)", step=1, key="pt_board")
    with col_pt4: t_inter = st.number_input("Tempo Interscambio", step=1, key="pt_inter")
    t_egr = st.number_input("Tempo Egresso (piedi)", step=1, key="pt_egr")

    pt_tempo_tot = t_acc + t_att + t_bordo + t_inter + t_egr
    pt_costo_tempo = calc_tempo_costo(pt_tempo_tot, vot, vot_mult_pt)
    pt_cg = pt_biglietto + pt_access_cost + pt_costo_tempo
    co2_pt_tot = (co2_factor_pt * distanza_viaggio) / 1000

    risultati.append({
        "Modo": "Trasporto Pubblico", "Monetario": pt_biglietto + pt_access_cost, "Tempo": pt_costo_tempo, 
        "Totale": pt_cg, "CO2 (kg)": co2_pt_tot, "Fissi Annui": 0, "Var Unitario": pt_biglietto + pt_access_cost
    })
    st.write(f"Tempo Totale: {pt_tempo_tot} min")
    st.write(f"Costo Generalizzato: € {pt_cg:.2f}")

    with st.expander("ℹ️ Dettagli calcolo TPL"):
        st.markdown(f"**Comfort TPL (Treno/Bus):** {vot_mult_pt:.2f}")
        st.markdown("**Costo Monetario:**")
        st.latex(r"C_{mon} = P_{biglietto} + C_{accesso}")
        st.code(f"C_mon = {pt_biglietto} + {pt_access_cost} = {pt_biglietto + pt_access_cost:.2f}")
        st.markdown("**Somma dei Tempi:**")
        st.latex(r"T_{tot} = T_{acc} + T_{att} + T_{bordo} + T_{inter} + T_{egr}")
        st.code(f"T_tot = {t_acc} + {t_att} + {t_bordo} + {t_inter} + {t_egr} = {pt_tempo_tot} min")
        st.markdown("**Costo Tempo:**")
        st.latex(r"C_{tempo} = T_{tot} \times VOT \times ComfortFactor")
        st.code(f"C_tempo = {pt_tempo_tot}/60 * {vot} * {vot_mult_pt} = {pt_costo_tempo:.2f}")
        st.markdown("**Costo Generalizzato:**")
        st.latex(r"CG = C_{mon} + C_{tempo}")
        st.code(f"CG = {pt_biglietto + pt_access_cost:.2f} + {pt_costo_tempo:.2f} = {pt_cg:.2f}")

# =============================================================================
# CONFRONTO FINALE E VISUALIZZAZIONI AVANZATE
# =============================================================================
st.markdown("---")
st.header("📊 Analisi e Confronto Multidimensionale")

if risultati:
    df_res = pd.DataFrame(risultati)
    df_res = df_res.set_index("Modo")

    # 1. TABELLA PRINCIPALE
    st.subheader("1. Tabella Costi")
    st.table(df_res[["Monetario", "Tempo", "Totale", "CO2 (kg)"]].style.format("{:.2f}"))

    # 2. SCHEMA VISIVO (Diagramma concettuale)
    st.subheader("2. Schema Visivo Componenti Costo Generalizzato")
    graph = graphviz.Digraph()
    graph.attr(rankdir='LR', size='8,5')
    graph.node('CG', 'Costo Generalizzato', shape='doublecircle', style='filled', fillcolor='lightblue')
    graph.node('CM', 'Costo Monetario', shape='box')
    graph.node('CT', 'Costo Tempo', shape='box')
    graph.edge('CG', 'CM')
    graph.edge('CG', 'CT')
    
    graph.node('CF', 'Costi Fissi')
    graph.node('CV', 'Costi Variabili')
    graph.edge('CM', 'CF')
    graph.edge('CM', 'CV')

    graph.node('T', 'Tempo Totale')
    graph.node('VOT', 'Value of Time')
    graph.edge('CT', 'T')
    graph.edge('CT', 'VOT')
    
    st.graphviz_chart(graph)

    col_chart1, col_chart2 = st.columns(2)

    # 3. GRAFICO COSTI
    with col_chart1:
        st.subheader("3. Composizione Costo (€)")
        fig, ax = plt.subplots()
        df_res[["Monetario", "Tempo"]].plot(kind="bar", stacked=True, ax=ax, color=["#FF6F61", "#6B5B95"])
        ax.set_ylabel("Costo (€)")
        st.pyplot(fig)

    # 4. GRAFICO CO2
    with col_chart2:
        st.subheader("4. Impatto Ambientale (kg CO₂)")
        fig2, ax2 = plt.subplots()
        df_res["CO2 (kg)"].plot(kind="bar", ax=ax2, color="#2E8B57")
        ax2.set_ylabel("CO₂ (kg)")
        st.pyplot(fig2)

    # 5. ANALISI BREAK-EVEN
    st.subheader("5. Analisi Punto di Pareggio (Break-Even)")
    days_range = np.arange(1, 366, 5) # Da 1 a 365 giorni
    fig3, ax3 = plt.subplots(figsize=(10, 5))
    
    auto_fixed = df_res.loc["Auto Privata", "Fissi Annui"]
    auto_var = df_res.loc["Auto Privata", "Var Unitario"]
    y_auto = auto_fixed + (auto_var * days_range * 2) 
    ax3.plot(days_range, y_auto, label="Auto Privata", color="red", linewidth=2)
    
    if "Car Sharing" in df_res.index:
        cs_var = df_res.loc["Car Sharing", "Var Unitario"]
        y_cs = cs_var * days_range * 2
        ax3.plot(days_range, y_cs, label="Car Sharing", color="blue", linestyle="--")
        
    if "Trasporto Pubblico" in df_res.index:
        pt_var = df_res.loc["Trasporto Pubblico", "Var Unitario"]
        y_pt = pt_var * days_range * 2
        ax3.plot(days_range, y_pt, label="Trasporto Pubblico", color="green")

    ax3.set_xlabel("Giorni di viaggio all'anno")
    ax3.set_ylabel("Costo Monetario Annuo (€)")
    ax3.legend()
    ax3.grid(True, linestyle=':', alpha=0.6)
    st.pyplot(fig3)

    migliore = df_res["Totale"].idxmin()
    valore_min = df_res["Totale"].min()
    st.success(f"🏆 L'opzione più efficiente è: **{migliore}** con € {valore_min:.2f} per viaggio.")

# =============================================================================
# SALVATAGGIO
# =============================================================================
st.markdown("---")
st.header("💾 Salva la tua Analisi Completa")
if risultati:
    input_data = {k: st.session_state[k] for k in default_values.keys()}
    df_inputs = pd.DataFrame(list(input_data.items()), columns=["Parametro", "Valore Inserito"])
    df_results = df_res.reset_index()
    buffer = io.StringIO()
    buffer.write("--- REPORT ANALISI COSTO GENERALIZZATO ---\n")
    df_inputs.to_csv(buffer, index=False)
    buffer.write("\n--- RISULTATI ---\n")
    df_results.to_csv(buffer, index=False)
    csv_completo = buffer.getvalue().encode('utf-8')

    st.download_button(
        label="📥 Scarica Report Completo (CSV)",
        data=csv_completo,
        file_name='Analisi_Avanzata_Trasporti.csv',
        mime='text/csv'
    )
