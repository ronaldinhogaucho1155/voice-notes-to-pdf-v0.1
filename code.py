import streamlit as st
from google import genai
from google.genai import types
from fpdf import FPDF
from datetime import datetime

st.set_page_config(page_title="Notas de Voz a PDF", layout="wide")
st.title("🎙️ Transformador de Notas de Voz a Reporte PDF")

api_key = st.sidebar.text_input("Gemini API Key:", type="password")
formato_salida = st.sidebar.selectbox(
    "Tipo de documento a generar:",
    [
        "Minuta de Reunión y Acuerdos",
        "Reporte Técnico de Incidente / Soporte",
        "Resumen Ejecutivo de Nota de Voz",
        "Lista de Tareas y Responsables"
    ]
)

archivo_audio = st.file_uploader(
    "Subí una nota de voz o grabación de reunión:",
    type=["mp3", "wav", "ogg", "m4a"]
)

def crear_pdf_minuta(titulo_doc, contenido):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # Encabezado
    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 10, titulo_doc.encode("latin-1", "replace").decode("latin-1"), ln=True)
    pdf.set_font("Helvetica", "I", 9)
    pdf.cell(0, 8, f"Generado automaticamente el {datetime.now().strftime('%d/%m/%Y %H:%M')}", ln=True)
    pdf.ln(5)
    
    # Cuerpo
    pdf.set_font("Helvetica", size=11)
    texto_limpio = contenido.encode("latin-1", "replace").decode("latin-1")
    pdf.multi_cell(0, 7, texto_limpio)
    return bytes(pdf.output())

if archivo_audio is not None:
    st.audio(archivo_audio)
    
    if st.button("Procesar Audio y Generar PDF", type="primary"):
        if not api_key:
            st.error("Ingresá tu Gemini API Key en la barra lateral.")
        else:
            try:
                with st.spinner("Escuchando audio, transcribiendo y redactando documento..."):
                    client = genai.Client(api_key=api_key)
                    audio_bytes = archivo_audio.read()
                    mime = archivo_audio.type or "audio/mpeg"
                    
                    prompt = f"""
                    Escuchá atentamente la grabación de audio adjunta.
                    Transformá su contenido en un documento formal bajo el formato: '{formato_salida}'.
                    
                    Incluí las siguientes secciones:
                    1. RESUMEN GENERAL DEL AUDIO
                    2. PUNTOS CLAVE TRATADOS (en viñetas claras)
                    3. TAREAS, DECISIONES O ACCIONES PENDIENTES
                    4. TRANSCRIPCIÓN DE REFERENCIA (limpia, sin muletillas)
                    
                    Redactá en texto plano limpio (sin asteriscos ni símbolos Markdown) para exportar directo a PDF.
                    """
                    
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=[
                            types.Part.from_bytes(data=audio_bytes, mime_type=mime),
                            prompt
                        ]
                    )
                    
                    texto_final = response.text
                    st.subheader("📝 Documento Generado")
                    st.text_area("Contenido listo para exportar:", texto_final, height=350)
                    
                    pdf_bytes = crear_pdf_minuta(formato_salida, texto_final)
                    st.download_button(
                        label="⬇️ Descargar Minuta en PDF",
                        data=pdf_bytes,
                        file_name="minuta_audio_ia.pdf",
                        mime="application/pdf"
                    )
            except Exception as e:
                st.error(f"Error al procesar el audio: {e}")