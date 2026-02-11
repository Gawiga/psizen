import datetime
import random
import sqlite3

import datetime
import sqlite3

import pandas as pd
import streamlit as st


# App title and description
st.set_page_config(page_title="Pacientes", page_icon="🩺")
st.title("🩺 Pacientes")
st.write(
    """
    Aplicação simples para cadastrar pacientes (id, nome, data de início) em SQLite.
    Use o formulário abaixo para adicionar pacientes e a tabela para visualizar/excluir.
    """
)


# Initialize DB and load patients
DB_PATH = "patients.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            data_inicio TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


def load_patients():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM patients ORDER BY id DESC", conn)
    conn.close()
    return df


init_db()

if "df" not in st.session_state:
    st.session_state.df = load_patients()


# Form to add a new patient
st.header("Adicionar paciente")
with st.form("add_patient_form"):
    nome = st.text_input("Nome")
    data_inicio = st.date_input("Data de início", value=datetime.date.today())
    submitted = st.form_submit_button("Salvar paciente")

if submitted:
    if not nome:
        st.error("O nome do paciente é obrigatório.")
    else:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO patients (nome, data_inicio) VALUES (?, ?)",
            (nome, data_inicio.strftime("%Y-%m-%d")),
        )
        conn.commit()
        conn.close()
        st.success("Paciente salvo com sucesso!")
        st.session_state.df = load_patients()
        st.rerun()


# List existing patients with delete icon per row
st.header("Pacientes cadastrados")
st.write(f"Número de pacientes: `{len(st.session_state.df)}`")

if st.session_state.df.empty:
    st.info("Nenhum paciente cadastrado ainda.")
else:
    # Show dataframe (without index)
    display_df = st.session_state.df.copy()
    display_df["data_inicio"] = pd.to_datetime(display_df["data_inicio"]).dt.date
    st.dataframe(display_df, use_container_width=True)

    st.write("---")
    st.write("Remover paciente")

    # Render delete buttons per patient
    for _, row in st.session_state.df.iterrows():
        col1, col2, col3 = st.columns([1, 6, 1])
        with col1:
            st.write(f"`{row['id']}`")
        with col2:
            st.write(f"**{row['nome']}** — {row['data_inicio']}")
        with col3:
            if st.button("🗑️", key=f"del_{row['id']}"):
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM patients WHERE id = ?", (row["id"],))
                conn.commit()
                conn.close()
                st.success(f"Paciente {row['nome']} removido.")
                st.session_state.df = load_patients()
                st.rerun()
