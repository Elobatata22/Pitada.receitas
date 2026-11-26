import streamlit as st
import json
import os

st.set_page_config(page_title="O que tem na geladeira?", page_icon="🍳", layout="centered")

ARQUIVO = "receitas.json"

def carregar_dados():
    if not os.path.exists(ARQUIVO):
        iniciais = [
            {
                "titulo": "Omelete Rápido",
                "tempo": "10 min",
                "ingredientes_base": ["ovo", "manteiga", "sal"],
                "lista_detalhada": ["2 ovos", "1 colher de manteiga", "Sal a gosto"],
                "preparo": "Bata os ovos com o sal. Derreta a manteiga na frigideira e despeje os ovos até dourar."
            },
            {
                "titulo": "Vitamina de Banana",
                "tempo": "5 min",
                "ingredientes_base": ["banana", "leite", "aveia"],
                "lista_detalhada": ["1 banana madura", "200ml de leite", "2 colheres de aveia"],
                "preparo": "Coloque tudo no liquidificador e bata por 1 minuto."
            }
        ]
        salvar_dados(iniciais)
    with open(ARQUIVO, "r", encoding="utf-8") as f:
        return json.load(f)

def salvar_dados(dados):
    with open(ARQUIVO, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=4)

receitas = carregar_dados()
todos_ingredientes = sorted(list({ing for r in receitas for ing in r["ingredientes_base"]}))

st.title("🍳 O que tem na geladeira?")
st.write("Marque o que você tem em casa e descubra o que dá pra cozinhar.")

aba_busca, aba_enviar = st.tabs(["🔍 Buscar Receitas", "➕ Enviar Nova Receita"])

# --- ABA 1: BUSCA POR INGREDIENTES ---
with aba_busca:
    escolhidos = st.multiselect(
        "Selecione seus ingredientes:",
        options=todos_ingredientes,
        placeholder="Ex: ovo, banana, leite..."
    )

    if escolhidos:
        resultados = []
        for r in receitas:
            tem = [i for i in r["ingredientes_base"] if i in escolhidos]
            faltam = [i for i in r["ingredientes_base"] if i not in escolhidos]
            if tem:
                pct = int((len(tem) / len(r["ingredientes_base"])) * 100)
                resultados.append((pct, r, tem, faltam))

        resultados.sort(key=lambda x: x[0], reverse=True)

        st.subheader(f"Encontramos {len(resultados)} receita(s):")
        for pct, r, tem, faltam in resultados:
            cor = "🟢" if pct == 100 else "🟡"
            with st.expander(f"{cor} {r['titulo']} ({pct}% compatível) • ⏱️ {r['tempo']}"):
                st.write(f"**Você já tem:** {', '.join(tem)}")
                if faltam:
                    st.error(f"**Falta comprar:** {', '.join(faltam)}")
                else:
                    st.success("Você tem todos os ingredientes!")
                
                st.markdown("**Ingredientes com medidas:**")
                for item in r["lista_detalhada"]:
                    st.write(f"- {item}")
                
                st.markdown("**Modo de preparo:**")
                st.write(r["preparo"])
    else:
        st.info("👆 Selecione pelo menos um ingrediente acima para começar.")

# --- ABA 2: FORMULÁRIO PARA USUÁRIOS ---
with aba_enviar:
    st.subheader("Compartilhe sua receita")
    with st.form("nova_receita", clear_on_submit=True):
        titulo = st.text_input("Nome do prato*", placeholder="Ex: Bolo de Caneca")
        tempo = st.text_input("Tempo de preparo", placeholder="Ex: 15 min")
        
        ings_selecionados = st.multiselect(
            "Ingredientes principais (para o filtro encontrar sua receita)*:",
            options=todos_ingredientes
        )
        ings_novos = st.text_input(
            "Tem algum ingrediente que não está na lista acima? Digite separado por vírgula:",
            placeholder="Ex: chocolate em pó, fermento"
        )
        
        detalhes = st.text_area(
            "Lista completa com quantidades (um por linha)*:",
            placeholder="2 ovos\n1 xícara de farinha\n1 colher de fermento"
        )
        preparo = st.text_area("Modo de preparo*", placeholder="Misture tudo e leve ao forno...")
        
        botao = st.form_submit_button("Publicar Receita 🚀")

        if botao:
            if not titulo or not detalhes or not preparo:
                st.warning("Preencha os campos obrigatórios (*).")
            else:
                base_final = list(ings_selecionados)
                if ings_novos:
                    base_final.extend([x.strip().lower() for x in ings_novos.split(",") if x.strip()])
                
                lista_linhas = [linha.strip() for linha in detalhes.split("\n") if linha.strip()]

                receitas.append({
                    "titulo": titulo,
                    "tempo": tempo if tempo else "Não informado",
                    "ingredientes_base": list(set(base_final)),
                    "lista_detalhada": lista_linhas,
                    "preparo": preparo
                })
                salvar_dados(receitas)
                st.success("Receita publicada! Clique na aba 'Buscar Receitas' para ver.")
                st.rerun()
