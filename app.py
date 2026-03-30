"""
Binance CSV Downloader — Streamlit App
"""

import io
from datetime import datetime, timedelta, timezone

import pandas as pd
import streamlit as st

from binance_downloader import INTERVAL_MS, fetch_klines, to_ms, validate_symbol

# ── Página ────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Binance CSV Downloader",
    page_icon="📊",
    layout="centered",
)

st.title("📊 Binance CSV Downloader")
st.caption("Descarga histórico de velas desde api.binance.com en formato CSV.")

# ── Formulario ────────────────────────────────────────────────────────────────
with st.form("download_form"):
    col1, col2 = st.columns(2)

    with col1:
        symbol = st.text_input(
            "Activo (símbolo)",
            value="BTCUSDT",
            help="Ej: BTCUSDT, ETHUSDT, SOLUSDT",
        ).strip().upper()

    with col2:
        interval = st.selectbox(
            "Temporalidad",
            options=list(INTERVAL_MS.keys()),
            index=list(INTERVAL_MS.keys()).index("1h"),
        )

    col3, col4 = st.columns(2)

    today = datetime.now(timezone.utc).date()
    with col3:
        start_date = st.date_input(
            "Fecha inicio",
            value=today - timedelta(days=30),
            max_value=today,
        )
    with col4:
        end_date = st.date_input(
            "Fecha fin",
            value=today,
            max_value=today,
        )

    submitted = st.form_submit_button("Descargar datos", type="primary", use_container_width=True)

# ── Descarga ──────────────────────────────────────────────────────────────────
if submitted:
    if start_date >= end_date:
        st.error("La fecha de inicio debe ser anterior a la fecha de fin.")
        st.stop()

    start_dt = datetime.combine(start_date, datetime.min.time()).replace(tzinfo=timezone.utc)
    end_dt = datetime.combine(end_date, datetime.max.time()).replace(tzinfo=timezone.utc)

    interval_ms = INTERVAL_MS[interval]
    estimated = int((end_dt.timestamp() - start_dt.timestamp()) * 1000 / interval_ms)

    st.info(f"Consultando **{symbol}** · **{interval}** · ~{estimated:,} velas estimadas")

    # Validar símbolo
    with st.spinner("Verificando símbolo..."):
        try:
            if not validate_symbol(symbol):
                st.error(f"El símbolo **{symbol}** no existe en Binance.")
                st.stop()
        except Exception as e:
            st.error(f"Error al validar símbolo: {e}")
            st.stop()

    # Barra de progreso
    progress_bar = st.progress(0, text="Descargando velas...")
    status_text = st.empty()

    def update_progress(fetched: int, total: int):
        pct = min(fetched / max(total, 1), 1.0)
        progress_bar.progress(pct, text=f"Descargando... {fetched:,} / {total:,} velas")
        status_text.caption(f"Batch recibido: {fetched:,} velas")

    try:
        df = fetch_klines(
            symbol=symbol,
            interval=interval,
            start_ms=to_ms(start_dt),
            end_ms=to_ms(end_dt),
            progress_callback=update_progress,
        )
    except Exception as e:
        st.error(f"Error durante la descarga: {e}")
        st.stop()

    progress_bar.progress(1.0, text="Completado")
    status_text.empty()

    if df.empty:
        st.warning("No se encontraron datos para el rango seleccionado.")
        st.stop()

    # ── Resultados ────────────────────────────────────────────────────────────
    st.success(f"**{len(df):,}** velas descargadas correctamente.")

    # Métricas rápidas
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Velas", f"{len(df):,}")
    m2.metric("Precio apertura", f"{df['open'].iloc[0]:,.4f}")
    m3.metric("Precio cierre", f"{df['close'].iloc[-1]:,.4f}")
    pct_change = (df["close"].iloc[-1] / df["open"].iloc[0] - 1) * 100
    m4.metric("Cambio %", f"{pct_change:+.2f}%")

    # Preview tabla
    with st.expander("Vista previa de datos", expanded=True):
        st.dataframe(df.head(50), use_container_width=True)

    # Generar CSV
    csv_buffer = io.StringIO()
    df.to_csv(csv_buffer, index=False)
    csv_bytes = csv_buffer.getvalue().encode("utf-8")

    filename = f"{symbol}_{interval}_{start_date}_{end_date}.csv"

    st.download_button(
        label="⬇️ Descargar CSV",
        data=csv_bytes,
        file_name=filename,
        mime="text/csv",
        use_container_width=True,
        type="primary",
    )

    st.caption(f"Archivo: `{filename}` · {len(csv_bytes) / 1024:.1f} KB")
