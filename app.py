import streamlit as st
import pandas as pd
import requests

# 1. Definição dos Programas (Dicionário de Referência)
PROGRAMAS_DINAMICOS = {
    "Assistência Humanitária (20N2)": {
        "Geral": ["Cestas básicas", "Kits de higiene", "Dormitórios"],
        "Inundação / Enxurrada": ["Kits de limpeza", "Filtros de água", "Roupas e agasalhos"],
        "Seca / Estiagem": ["Aluguel de Caminhão-pipa", "Cisternas emergenciais", "Floculantes para água"],
        "requisito": "Plano de Resposta aprovado no S2iD"
    },
    "Restabelecimento (20EC)": {
        "Geral": ["Limpeza de vias públicos", "Desobstrução de bueiros"],
        "Inundação / Enxurrada": ["Retirada de lama e entulho", "Bombas de drenagem"],
        "Deslizamento": ["Contenção de encostas (emergencial)", "Estabilização de solo"],
        "requisito": "Relatório de Danos (FIDE)"
    }
}

# 2. Função de busca de dados com Cache
@st.cache_data
def carregar_municipios():
    url = "https://servicodados.ibge.gov.br/api/v1/localidades/municipios"
    try:
        response = requests.get(url)
        response.raise_for_status()
        df = pd.DataFrame(response.json())
        return df[['id', 'nome']]
    except Exception as e:
        st.error(f"Erro ao conectar com a API do IBGE: {e}")
        return pd.DataFrame()

# 3. Interface Principal
st.title("Monitor de Auxílio a Municípios em Desastre")

municipio_input = st.sidebar.text_input("Digite o nome do Município (ex: Porto Alegre)")

# Carrega a base de dados
df_municipios = carregar_municipios()

if municipio_input and not df_municipios.empty:
    # Lógica de Identificação
    resultado = df_municipios[df_municipios['nome'].str.contains(municipio_input, case=False, na=False)]
    
    if not resultado.empty:
        selecionado = resultado.iloc[0]
        cod_ibge = selecionado['id']
        nome_completo = selecionado['nome']
        
        st.success(f"Município Identificado: **{nome_completo}** | Código IBGE: `{cod_ibge}`")
        
        st.divider()
        st.subheader("🛠️ Plano de Ação Sugerido")
        
        # Selectbox (Apenas uma vez, dentro do escopo correto)
        tipo_desastre = st.selectbox(
            "Qual o tipo de desastre predominante?",
            ["Inundação / Enxurrada", "Seca / Estiagem", "Deslizamento", "Granizo / Vendaval"]
        )

        cols = st.columns(2)

        # Itera sobre o dicionário dinâmico (Mantido dentro do IF)
        for i, (nome_prog, dados) in enumerate(PROGRAMAS_DINAMICOS.items()):
            with cols[i % 2]:
                with st.expander(f"**{nome_prog}**", expanded=True):
                    st.write("**O que pode ser solicitado:**")
                    
                    # 1. Itens comuns
                    itens_finais = dados["Geral"].copy()
                    
                    # 2. Itens específicos baseados na escolha do usuário
                    if tipo_desastre in dados:
                        itens_finais.extend(dados[tipo_desastre])
                    
                    # Exibe a lista final
                    for item in sorted(list(set(itens_finais))):
                        st.markdown(f"- {item}")
                        
                    st.caption(f"⚠️ **Requisito:** {dados['requisito']}")
                    
        # Botão de Checklist (Também dentro do escopo)
        if st.button("Gerar Checklist para o Prefeito"):
            st.write(f"### Checklist de Documentação: {nome_completo}")
            st.write("1. [ ] Publicar Decreto de Emergência no Diário Oficial Municipal.")
            st.write("2. [ ] Preencher o FIDE no S2iD.")
            st.info("O sistema detectou que, para este tipo de desastre, a prioridade é a ação de " + tipo_desastre)
    else:
        st.warning("Nenhum município encontrado.")