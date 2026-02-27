import streamlit as st
import google.generativeai as genai
import pandas as pd
import plotly.express as px
import os
import base64
from datetime import datetime

# =========================================================
# 1. CONFIGURAÇÕES E CAMINHOS (BLINDAGEM)
# =========================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "reservas_juclean.csv")
LOGO_PATH = os.path.join(BASE_DIR, "logo.png")
FUNDO_PATH = os.path.join(BASE_DIR, "fundo.jpg")

# --- CONFIGURAÇÃO API (COLA A TUA CHAVE AQUI) ---
API_KEY = "AIzaSyAUYMuCe5RCu5FeJXnyBz6JR1cv7cwaDjc" 
genai.configure(api_key=API_KEY)

# Configuração da Página - Sidebar começa fechada
st.set_page_config(page_title="Juclean - Nettoyage", page_icon="🧹", layout="wide", initial_sidebar_state="collapsed")

# =========================================================
# 2. FUNÇÕES DE SISTEMA
# =========================================================

def get_base64(file_path):
    if os.path.exists(file_path):
        with open(file_path, "rb") as f:
            data = f.read()
        return base64.b64encode(data).decode()
    return None

def carregar_dados():
    if os.path.exists(DB_FILE):
        return pd.read_csv(DB_FILE)
    return pd.DataFrame(columns=["Data_Registo", "Cliente", "Servico", "Dia", "Hora", "Morada"])

def guardar_reserva(nome, servico, dia, hora, morada):
    df = carregar_dados()
    nova_linha = {
        "Data_Registo": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Cliente": nome, "Servico": servico, "Dia": dia, "Hora": hora, "Morada": morada
    }
    df = pd.concat([df, pd.DataFrame([nova_linha])], ignore_index=True)
    df.to_csv(DB_FILE, index=False)

# =========================================================
# 3. DESIGN E FUNDO (CSS)
# =========================================================
bg_base64 = get_base64(FUNDO_PATH)
if bg_base64:
    st.markdown(f"""
        <style>
        .stApp {{
            background-image: url("data:image/png;base64,{bg_base64}");
            background-size: cover;
            background-attachment: fixed;
        }}
        [data-testid="stVerticalBlock"] > div:has(div.stMarkdown) {{
            background-color: rgba(255, 255, 255, 0.95);
            padding: 2rem; border-radius: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.1);
        }}
        .stButton>button {{ width: 100%; border-radius: 10px; font-weight: bold; background-color: #007bff; color: white; }}
        #MainMenu {{visibility: hidden;}} /* Esconde o menu do Streamlit */
        footer {{visibility: hidden;}}    /* Esconde o rodapé do Streamlit */
        </style>
    """, unsafe_allow_html=True)

# =========================================================
# 4. INTERFACE DO CLIENTE
# =========================================================

# Cabeçalho com Logo
col_l, col_r = st.columns([1, 4])
with col_l:
    if os.path.exists(LOGO_PATH):
        st.image(LOGO_PATH, width=150)
with col_r:
    st.title("Juclean - Services de Nettoyage")
    st.write("📍 Yffiniac & Saint-Brieuc | 📞 06 46 67 97 41")

st.divider()

c1, c2 = st.columns([1, 1])

with c1:
    st.subheader("📅 Réservation en ligne")
    with st.form("reserva_form"):
        nome = st.text_input("Nom Complet")
        morada = st.text_input("Votre Adresse")
        servico = st.selectbox("Service souhaité", ["Nettoyage Maison", "Bureaux", "Vitrages", "Fin de chantier"])
        
        d_col, h_col = st.columns(2)
        dia = d_col.selectbox("Jour", ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"])
        hora = h_col.selectbox("Horaire", ["09h00", "11h00", "14h00", "16h00"])
        
        submit = st.form_submit_button("VALIDER")
        
        if submit:
            if nome and morada:
                guardar_reserva(nome, servico, dia, hora, morada)
                st.success(f"Merci {nome}! Votre demande a été enregistrée.")
                wa_msg = f"Bonjour Juclean, je souhaite un nettoyage ({servico}) le {dia} à {hora}."
                st.link_button("👉 Confirmer sur WhatsApp", f"https://wa.me/33646679741?text={wa_msg}")
            else:
                st.error("Veuillez remplir tous les champs.")

with c2:
    st.subheader("✨ Pourquoi choisir Juclean ?")
    st.write("- **Professionnalisme :** Équipe qualifiée à Yffiniac.")
    st.write("- **Rapidité :** Intervention rapide à Saint-Brieuc.")
    st.write("- **Qualité :** Satisfaction garantie à 100%.")
    st.info("Utilisez le formulaire à gauche pour bloquer votre créneau immédiatement.")

# =========================================================
# 5. GESTÃO ADMIN (DISCRETA NO FUNDO)
# =========================================================
st.write("")
st.write("")
with st.expander("🔐"): # Só um cadeado pequeno no fundo
    senha = st.text_input("Code Admin", type="password")
    
    if senha == "Eurek@":
        st.subheader("📊 Tableau de Bord")
        df = carregar_dados()
        
        if not df.empty:
            m1, m2 = st.columns(2)
            m1.metric("Total Réservations", len(df))
            
            fig = px.pie(df, names='Servico', hole=.4, title="Demande par Service")
            st.plotly_chart(fig, use_container_width=True)
            
            st.write("### 📋 Liste des Clients")
            st.dataframe(df, use_container_width=True)
            
            st.divider()
            st.write("### ❌ Annuler une réservation")
            cliente_apagar = st.selectbox("Choisir le client :", ["---"] + df["Cliente"].tolist())
            if st.button("Supprimer"):
                if cliente_apagar != "---":
                    df_novo = df[df["Cliente"] != cliente_apagar]
                    df_novo.to_csv(DB_FILE, index=False)
                    st.success("Supprimé !")
                    st.rerun()
        else:
            st.write("Aucune donnée.")