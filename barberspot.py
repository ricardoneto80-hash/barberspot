import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(page_title="Barber Spot - MVP", layout="centered")

# --- GERENCIAMENTO DE ESTADO ---
if 'tela_atual' not in st.session_state:
    st.session_state['tela_atual'] = 'home'
if 'salao_selecionado' not in st.session_state:
    st.session_state['salao_selecionado'] = None
if 'reservas' not in st.session_state:
    st.session_state['reservas'] = [] 

# --- DADOS DOS SALÕES ---
dados_saloes = {
    "ID": [1, 2, 3, 4],
    "Nome do Salão": ["Salão Central", "Barbearia Vintage", "Espaço Beauty", "Cortes & Cia"],
    "Bairro": ["Centro", "Jardins", "Vila Madalena", "Centro"],
    "Endereço Completo": ["Rua das Flores, 123", "Av. Paulista, 1500", "Rua Girassol, 80", "Rua Sete de Setembro, 45"], # Informação sigilosa
    "Preço/Hora (R$)": [25.00, 40.00, 30.00, 20.00],
    "Avaliação": ["⭐⭐⭐⭐⭐", "⭐⭐⭐⭐", "⭐⭐⭐⭐⭐", "⭐⭐⭐"],
    "Distância (km)": [1.2, 3.5, 2.0, 0.8],
    "Equipamentos": ["Cadeira reclinável, Lavatório, Secador", "Cadeira vintage, Toalhas quentes", "Lavatório premium, Ring light", "Cadeira básica, Espelho"],
    "Regras": ["Limpar a bancada após o uso", "Proibido atrasos maiores que 15 min", "Levar próprios produtos", "Silêncio na área de espera"]
}
df_saloes = pd.DataFrame(dados_saloes)

# ==========================================
# MENU LATERAL
# ==========================================
with st.sidebar:
    st.title("👤 Perfil de Acesso")
    perfil_acesso = st.radio("Entrar como:", ["✂️ Barbeiro (Locatário)", "🏢 Dono do Salão (Anfitrião)"])
    
    menu_barbeiro = "🔍 Buscar Salões" # Padrão
    if perfil_acesso == "✂️ Barbeiro (Locatário)":
        st.divider()
        menu_barbeiro = st.radio("Navegação do Barbeiro:", ["🔍 Buscar Salões", "📋 Minhas Reservas"])

# ==========================================
# VISÃO 1: O BARBEIRO
# ==========================================
if perfil_acesso == "✂️ Barbeiro (Locatário)":
    
    # ABA 1: BUSCA E AGENDAMENTO
    if menu_barbeiro == "🔍 Buscar Salões":
        if st.session_state['tela_atual'] == 'home':
            st.title("💈 Barber Spot")
            st.subheader("Encontre o espaço ideal para o seu próximo atendimento")

            col1, col2 = st.columns(2)
            bairro_selecionado = col1.selectbox("Escolha o Bairro", ["Todos", "Centro", "Jardins", "Vila Madalena"])
            ordenar_por = col2.selectbox("Ordenar por", ["Menor Distância", "Menor Preço", "Melhor Avaliação"])

            df_filtrado = df_saloes.copy()
            if bairro_selecionado != "Todos":
                df_filtrado = df_filtrado[df_filtrado["Bairro"] == bairro_selecionado]

            if ordenar_por == "Menor Distância":
                df_filtrado = df_filtrado.sort_values(by="Distância (km)")
            elif ordenar_por == "Menor Preço":
                df_filtrado = df_filtrado.sort_values(by="Preço/Hora (R$)")

            st.write("### Cadeiras Disponíveis")
            for index, row in df_filtrado.iterrows():
                with st.container():
                    st.markdown(f"**{row['Nome do Salão']}** - {row['Bairro']}")
                    st.write(f"Valor: R$ {row['Preço/Hora (R$)']:.2f} / hora | {row['Avaliação']}")
                    
                    if st.button(f"Ver Disponibilidade", key=f"btn_{row['ID']}"):
                        st.session_state['tela_atual'] = 'detalhes'
                        st.session_state['salao_selecionado'] = row
                        st.rerun()
                    st.divider()

        elif st.session_state['tela_atual'] == 'detalhes':
            salao = st.session_state['salao_selecionado']
            
            if st.button("⬅️ Voltar para a busca"):
                st.session_state['tela_atual'] = 'home'
                st.session_state['salao_selecionado'] = None
                st.rerun()

            st.title(salao['Nome do Salão'])
            st.write(f"📍 Bairro: {salao['Bairro']} | {salao['Avaliação']}")
            st.info("💡 O endereço completo será revelado após a confirmação da reserva.")
            st.image("https://images.unsplash.com/photo-1503951914875-452162b0f3f1?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80", caption="Ambiente do Salão")

            st.write("### 📅 Selecione a Data e Horário")
            
            col_data, col_hora = st.columns(2)
            data_escolhida = col_data.date_input("Data do Atendimento", min_value=date.today())
            
            todos_horarios = ["09:00 às 10:00", "10:00 às 11:00", "11:00 às 12:00", "14:00 às 15:00", "15:00 às 16:00", "16:00 às 17:00"]
            horarios_ocupados = [
                reserva['horario'] for reserva in st.session_state['reservas'] 
                if reserva['id_salao'] == salao['ID'] and reserva['data'] == data_escolhida
            ]
            horarios_disponiveis = [h for h in todos_horarios if h not in horarios_ocupados]

            if len(horarios_disponiveis) == 0:
                st.error("Todas as cadeiras reservadas para este dia.")
            else:
                horario_escolhido = col_hora.selectbox("Horários Livres", horarios_disponiveis)
                st.write("### 💰 Resumo da Reserva")
                st.write(f"**Total a Pagar:** R$ {salao['Preço/Hora (R$)']:.2f}")

                if st.button("Confirmar Reserva e Pagar", type="primary"):
                    nova_reserva = {
                        'id_salao': salao['ID'],
                        'nome_barbeiro': "João (Você)", 
                        'data': data_escolhida,
                        'horario': horario_escolhido,
                        'valor_pago': salao['Preço/Hora (R$)']
                    }
                    st.session_state['reservas'].append(nova_reserva)
                    st.success("✅ Reserva confirmada! Vá até 'Minhas Reservas' no menu para ver o endereço.")
                    st.balloons()

    # ABA 2: MINHAS RESERVAS E HISTÓRICO
    elif menu_barbeiro == "📋 Minhas Reservas":
        st.title("📋 Minhas Reservas")
        st.subheader("Histórico de locações e endereços")
        
        # Filtra as reservas feitas por este barbeiro
        minhas_locacoes = [r for r in st.session_state['reservas'] if r.get('nome_barbeiro') == "João (Você)"]
        
        if not minhas_locacoes:
            st.info("Você ainda não fez nenhuma reserva. Volte para a busca e garanta sua primeira cadeira!")
        else:
            total_gasto = sum(r['valor_pago'] for r in minhas_locacoes)
            st.metric("Total Investido em Locações", f"R$ {total_gasto:.2f}")
            st.divider()
            
            for reserva in minhas_locacoes:
                # Busca os dados do salão para exibir o endereço completo agora
                salao_reservado = df_saloes[df_saloes['ID'] == reserva['id_salao']].iloc[0]
                
                with st.container():
                    st.write(f"### {salao_reservado['Nome do Salão']}")
                    st.write(f"**Data:** {reserva['data'].strftime('%d/%m/%Y')} | **Horário:** {reserva['horario']}")
                    st.success(f"📍 **Endereço Liberado:** {salao_reservado['Endereço Completo']}")
                    st.write(f"**Valor pago:** R$ {reserva['valor_pago']:.2f}")
                    st.divider()

# ==========================================
# VISÃO 2: O DONO DO SALÃO
# ==========================================
elif perfil_acesso == "🏢 Dono do Salão (Anfitrião)":
    st.title("🏢 Painel do Anfitrião")
    st.subheader("Gestão do seu espaço e faturamento")

    meu_salao_nome = st.selectbox("Acessar painel do salão:", df_saloes["Nome do Salão"].tolist())
    meu_salao_dados = df_saloes[df_saloes["Nome do Salão"] == meu_salao_nome].iloc[0]
    id_meu_salao = meu_salao_dados['ID']

    st.divider()

    minhas_reservas = [r for r in st.session_state['reservas'] if r['id_salao'] == id_meu_salao]
    total_reservas = len(minhas_reservas)
    faturamento_bruto = total_reservas * meu_salao_dados['Preço/Hora (R$)']
    taxa_plataforma = faturamento_bruto * 0.10 
    faturamento_liquido = faturamento_bruto - taxa_plataforma

    st.write("### 📊 Visão Geral")
    col1, col2, col3 = st.columns(3)
    col1.metric("Locações Feitas", total_reservas)
    col2.metric("Seu Faturamento", f"R$ {faturamento_liquido:.2f}")
    col3.metric("Taxa do App (10%)", f"R$ {taxa_plataforma:.2f}")

    st.write("### 📅 Agenda de Locações")
    if total_reservas == 0:
        st.info("Nenhuma reserva efetuada para o seu salão ainda.")
    else:
        dados_tabela = []
        for r in minhas_reservas:
            dados_tabela.append({
                "Profissional": r['nome_barbeiro'],
                "Data": r['data'].strftime('%d/%m/%Y'),
                "Horário Reservado": r['horario'],
                "Valor Recebido": f"R$ {meu_salao_dados['Preço/Hora (R$)'] * 0.9:.2f}"
            })
        st.table(pd.DataFrame(dados_tabela))