import math
from datetime import datetime
import streamlit as st

st.set_page_config(page_title="ProxChat - Chat por Proximidade", layout="centered")


# Fórmula de Haversine para calcular distância exata em metros entre duas coordenadas
def calcular_distancia_metros(lat1, lon1, lat2, lon2):
    raio_terra = 6371000  # Raio da Terra em metros
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return raio_terra * c


# Inicialização do estado (simulando banco de dados na memória)
if "cafeteria" not in st.session_state:
    st.session_state.cafeteria = {
        "nome": "Cafeteria Central",
        "assinatura_ativa": False,
        "lat": -23.305100,
        "lon": -45.965800,
        "raio_max": 20.0,
    }

if "mensagens" not in st.session_state:
    st.session_state.mensagens = [
        {
            "autor": "Cafeteria Central (Host)",
            "texto": "Bem-vindos! Aproveitem o Wi-Fi e o café fresco.",
            "hora": "15:00",
        }
    ]

if "usuario_logado" not in st.session_state:
    st.session_state.usuario_logado = None

st.title("📍 ProxChat (MVP)")
st.caption("Salas de bate-papo exclusivas por proximidade (Raio de 20m)")

aba_cliente, aba_loja = st.tabs(["📱 App do Cliente", "🏪 Painel da Cafeteria (B2B)"])

# ==========================================
# ABA 1: APP DO CLIENTE
# ==========================================
with aba_cliente:
    if not st.session_state.usuario_logado:
        st.subheader("Entrar com seu número")
        telefone = st.text_input("Número de WhatsApp/Celular", placeholder="(12) 99999-9999")
        nome_usuario = st.text_input("Seu nome ou apelido", placeholder="Ex: Carlos")

        if st.button("Enviar código SMS e Entrar"):
            if len(telefone) >= 8 and nome_usuario:
                st.session_state.usuario_logado = {"telefone": telefone, "nome": nome_usuario}
                st.rerun()
            else:
                st.error("Preencha um telefone válido e seu nome.")
    else:
        col1, col2 = st.columns([3, 1])
        with col1:
            st.success(
                f"Logado como: **{st.session_state.usuario_logado['nome']}** ({st.session_state.usuario_logado['telefone']})"
            )
        with col2:
            if st.button("Sair"):
                st.session_state.usuario_logado = None
                st.rerun()

        st.divider()

        # Verifica se a cafeteria pagou para manter a sala ativa
        if not st.session_state.cafeteria["assinatura_ativa"]:
            st.warning(
                "Nenhuma sala ativa encontrada na sua região. (A cafeteria precisa ativar o plano no painel ao lado)."
            )
        else:
            st.subheader("Simulador de GPS do Cliente")
            st.write("Ajuste sua posição em relação à cafeteria para testar o bloqueio de 20m:")

            deslocamento = st.slider(
                "Sua distância simulada até o balcão da cafeteria (em metros):",
                min_value=0,
                max_value=100,
                value=10,
            )

            # Converte o deslocamento em metros para variação aproximada de latitude
            lat_cliente = st.session_state.cafeteria["lat"] + (deslocamento / 111320)
            lon_cliente = st.session_state.cafeteria["lon"]

            distancia_real = calcular_distancia_metros(
                st.session_state.cafeteria["lat"],
                st.session_state.cafeteria["lon"],
                lat_cliente,
                lon_cliente,
            )

            st.metric("Distância atual da sala", f"{distancia_real:.1f} metros")

            if distancia_real <= st.session_state.cafeteria["raio_max"]:
                st.success(f"🟢 Você está dentro da sala: **{st.session_state.cafeteria['nome']}**")

                # Área de mensagens
                container_chat = st.container(height=300)
                with container_chat:
                    for msg in st.session_state.mensagens:
                        st.markdown(f"**{msg['autor']}** *({msg['hora']})*: {msg['texto']}")

                nova_msg = st.chat_input("Digite sua mensagem para a sala...")
                if nova_msg:
                    hora_atual = datetime.now().strftime("%H:%M")
                    st.session_state.mensagens.append({
                        "autor": f"{st.session_state.usuario_logado['nome']}",
                        "texto": nova_msg,
                        "hora": hora_atual,
                    })
                    st.rerun()
            else:
                st.error(
                    f"🔴 Você saiu do raio permitido ({st.session_state.cafeteria['raio_max']}m). Aproxime-se da cafeteria para visualizar e enviar mensagens."
                )

# ==========================================
# ABA 2: PAINEL DA CAFETERIA
# ==========================================
with aba_loja:
    st.subheader("Configuração do Estabelecimento")
    st.session_state.cafeteria["nome"] = st.text_input(
        "Nome do Estabelecimento", value=st.session_state.cafeteria["nome"]
    )

    col_lat, col_lon = st.columns(2)
    with col_lat:
        st.session_state.cafeteria["lat"] = st.number_input(
            "Latitude do Local", value=st.session_state.cafeteria["lat"], format="%.6f"
        )
    with col_lon:
        st.session_state.cafeteria["lon"] = st.number_input(
            "Longitude do Local", value=st.session_state.cafeteria["lon"], format="%.6f"
        )

    st.info("Plano Mensal: **R$ 79,90/mês** — Sala ilimitada em raio de 20 metros.")

    if not st.session_state.cafeteria["assinatura_ativa"]:
        if st.button("💳 Simular Pagamento e Ativar Sala", type="primary"):
            st.session_state.cafeteria["assinatura_ativa"] = True
            st.rerun()
    else:
        st.success("✅ Assinatura Ativa! A sala está visível para clientes num raio de 20 metros.")
        if st.button("Cancelar Assinatura / Desativar Sala"):
            st.session_state.cafeteria["assinatura_ativa"] = False
            st.rerun()
