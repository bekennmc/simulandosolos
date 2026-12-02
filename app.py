# ============================================================
#  SIMULADOR: IDENTIFICAÇÃO TÁTIL-VISUAL DE SOLOS
#  Solo grosso: procurar pedregulhos ou grãos de areia
#  Solo fino: argila ou silte?
#  Feito em Python com Streamlit.
#  Para rodar no seu computador:   streamlit run app.py
# ============================================================

import time
import random
import streamlit as st

st.set_page_config(page_title="Argila ou Silte?", page_icon="🧪", layout="centered")


# ============================================================
#  1) CONFIGURAÇÕES — edite aqui cores, tempos e textos
# ============================================================

TEMPO_POR_ETAPA = 2.2   # segundos que cada etapa fica na tela
TEMPO_RAPIDO = 0.3      # etapas rápidas (mãos batendo, dedo esfregando)

# ---------- PRIMEIRA ESCOLHA: tipo de solo ----------
TIPOS_DE_SOLO = {
    "Solo grosso": "🪨",
    "Solo fino": "🟫",
}

# ---------- SOLO GROSSO ----------
# Atenção: pode mudar os nomes, mas mantenha a ORDEM dos itens (pedregulhos, areia)
BUSCAS_GROSSO = {
    "Observar pedregulhos": "🔍",
    "Observar grãos de areia": "🏖️",
}

COR_AREIA = "#d9b26f"

RESULTADO_PEDREGULHO = (
    "Se os grãos estão bem distintos a olho nu, a amostra possui pedregulhos!"
)

EXPLICACAO_PEDREGULHO = (
    "Nos sistemas de classificação, o primeiro passo é estimar a provável quantidade de "
    "grossos (pedregulho e areia) existente no solo. Os grãos de pedregulho são grandes e "
    "bem distintos. Então, basta olhar a amostra para identificá-los. Já os grãos de areia, "
    "por mais que visíveis individualmente a olho nu, podem estar envoltos por partículas "
    "mais finas."
)

# Ordem: 1º amostra úmida (tato), 2º amostra seca (papel)
TESTES_AREIA = {
    "Amostra úmida": "💧",
    "Amostra seca": "📄",
}

RESULTADOS_AREIA = {
    "Amostra úmida":
        "Após umedecer, os torrões se desmancham, tornando possível sentir os "
        "grãos de areia nos dedos!",
    "Amostra seca":
        "Com a amostra seca, é possível estimar a proporção de finos e grossos "
        "esfregando-se sobre uma folha de papel. Desse modo, as partículas finas "
        "(siltes e argilas) impregnam-se no papel, se isolando das partículas "
        "arenosas.",
}

EXPLICACAO_AREIA = {
    "Amostra úmida":
        "Grãos de areia têm mais de cerca de 0,1 mm e é possível senti-los nos dedos. "
        "Mas, com o solo seco, eles podem estar envoltos por partículas finas e parecer "
        "torrões de argila. Por isso, a amostra é umedecida: os torrões de argila se "
        "desmancham e os grãos de areia, mesmo os menores, ficam fáceis de sentir.",
    "Amostra seca":
        "As partículas finas (silte e argila) são tão pequenas que se impregnam no "
        "papel. Os grãos de areia são grandes demais, assim, ficam soltos em "
        "cima da folha. Por isso, olhando o papel, dá para estimar quanto do solo é fino e "
        "quanto é grosso.",
}

# ---------- SOLO FINO: primeiro confirmar que é fino ----------
COR_FINO = "#8b5a3c"

RESULTADOS_CONFIRMA_FINO = {
    "Amostra úmida":
        "Depois de umedecer, os torrões se desmancharam e a textura ficou lisa e "
        "macia: nenhum grão de areia foi sentido. **O solo é fino!** "
        "Agora, vamos descobrir se é argila ou silte?",
    "Amostra seca":
        "Ao esfregar no papel, o pó impregnou a folha e não sobraram grãos soltos. "
        "**O solo é fino (silte e/ou argila)!** Agora vamos descobrir qual dos dois?",
}

# ---------- SOLO FINO: argila ou silte ----------
SOLOS = {
    "Argila": {"cor_umida": "#8b4513", "cor_seca": "#b8703f", "emoji": "🟤"},
    "Silte":  {"cor_umida": "#8a7d66", "cor_seca": "#cdbf9f", "emoji": "⚪"},
}

# Ordem: 1º resistência a seco, 2º shaking test
TESTES_FINOS = {
    "Resistência a seco": "💪",
    "Shaking test": "👏",
}

RESULTADOS_FINOS = {
    ("Argila", "Resistência a seco"):
        "A pelota ficou muito dura e, quando quebrada, se dividiu em "
        "pedaços bem distintos. **Esse é o comportamento de uma argila!**",
    ("Silte", "Resistência a seco"):
        "A pelota era pouco resistente e, quando quebrada, "
        "se pulverizou. **Esse é o comportamento de um silte!**",
    ("Argila", "Shaking test"):
        "O impacto das mãos não gerou o surgimento de água na superfície da pasta. "
        "**Esse é o comportamento de uma argila!**",
    ("Silte", "Shaking test"):
        "As batidas geraram o surgimento de água na superfície. Ao apertar com os dedos, "
        "a água voltou para dentro da pasta. **Esse é o comportamento de um silte!**",
}

EXPLICACAO_FINOS = {
    "Resistência a seco":
        "As partículas de argila são muito pequenas e têm forma de plaquinhas. "
        "Quando secam, ficam muito grudadas umas nas outras e, por isso, a "
        "pelota fica dura. As partículas de silte são maiores e quase não se grudam, "
        "então a pelota seca se desmancha em pó!",
    "Shaking test":
        "No silte, a água anda com facilidade entre os grãos. A batida reorganiza os "
        "grãos e empurra a água para fora. Ao apertar, os vazios aumentam e a água "
        "reflui pro interior da pasta (semelhante à aparente secagem da areia da praia "
        "ao redor do pé, quando se pisa no trecho saturado próximo ao mar). Na argila, "
        "a água anda muito devagar entre as partículas, então não dá tempo dela aparecer "
        "na superfície!",
}


# ============================================================
#  2) DESENHOS — cada função devolve um pedaço de desenho (SVG)
#     Coordenadas: a tela tem 400 de largura e 260 de altura.
# ============================================================

PELE, BORDA_PELE = "#f2c38f", "#c98f5a"
CORES_AREIA = ["#d9b26f", "#c89b54", "#e8cf96", "#a98552", "#f0dcb0"]


def tela(conteudo):
    """Monta a 'tela' do desenho com fundo azul claro."""
    return (
        '<div style="text-align:center">'
        '<svg viewBox="0 0 400 260" width="100%" style="max-width:440px;'
        'background:#eaf4ff;border-radius:18px" xmlns="http://www.w3.org/2000/svg">'
        + conteudo +
        '</svg></div>'
    )


def legenda(texto):
    return f'<text x="200" y="245" text-anchor="middle" font-size="15" font-family="sans-serif" fill="#1d3557">{texto}</text>'


def mao(cx, cy, virada=False):
    """Mão aberta vista de cima (palma + 4 dedos + polegar)."""
    dy = 1 if not virada else -1
    partes = f'<ellipse cx="{cx}" cy="{cy}" rx="75" ry="45" fill="{PELE}" stroke="{BORDA_PELE}" stroke-width="2"/>'
    for i, dx in enumerate([-48, -18, 12, 42]):
        altura = [40, 50, 48, 38][i]
        y = cy - dy * 40 - (altura if dy == 1 else 0)
        partes += (f'<rect x="{cx + dx - 11}" y="{y}" width="22" height="{altura}" rx="11" '
                   f'fill="{PELE}" stroke="{BORDA_PELE}" stroke-width="2"/>')
    partes += (f'<ellipse cx="{cx + 78}" cy="{cy + dy * 5}" rx="14" ry="26" '
               f'transform="rotate(-35 {cx + 78} {cy + dy * 5})" fill="{PELE}" stroke="{BORDA_PELE}" stroke-width="2"/>')
    return partes


def dedo(x, y):
    """Um dedo (visto de cima) esfregando, apontando para baixo."""
    return f'<rect x="{x - 14}" y="{y - 70}" width="28" height="75" rx="14" fill="{PELE}" stroke="{BORDA_PELE}" stroke-width="2"/>'


def dedos_apertando(cx, cy, distancia=55):
    """Polegar e indicador apertando de um lado e do outro."""
    return (f'<rect x="{cx - distancia - 70}" y="{cy - 14}" width="70" height="28" rx="14" fill="{PELE}" stroke="{BORDA_PELE}" stroke-width="2"/>'
            f'<rect x="{cx + distancia}" y="{cy - 14}" width="70" height="28" rx="14" fill="{PELE}" stroke="{BORDA_PELE}" stroke-width="2"/>')


def torroes(cx, cy, cor):
    """Amostra seca: alguns torrões irregulares."""
    desenho = ""
    for dx, dy, r in [(-22, 0, 14), (0, -8, 16), (20, 2, 13), (-5, 10, 11), (32, -10, 9)]:
        desenho += f'<circle cx="{cx + dx}" cy="{cy + dy}" r="{r}" fill="{cor}" stroke="#3b2414" stroke-width="1.5"/>'
    return desenho


def gotas_caindo(cx, cy):
    desenho = ""
    for dx, dy in [(-25, -60), (0, -75), (25, -55), (-10, -40), (15, -35)]:
        x, y = cx + dx, cy + dy
        desenho += f'<path d="M{x} {y - 10} Q{x + 6} {y} {x} {y + 4} Q{x - 6} {y} {x} {y - 10} Z" fill="#3b8fe8"/>'
    return desenho


def grãos_areia(cx, cy, quantidade, largura, altura, semente=1):
    sorteio = random.Random(semente)
    desenho = ""
    for _ in range(quantidade):
        x = cx + sorteio.uniform(-largura / 2, largura / 2)
        y = cy + sorteio.uniform(-altura / 2, altura / 2)
        r = sorteio.uniform(2.5, 5)
        cor = sorteio.choice(CORES_AREIA)
        desenho += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{cor}" stroke="#6b5130" stroke-width="0.8"/>'
    return desenho


def lupa(cx, cy, conteudo, nome):
    """Lupa mostrando um 'zoom' do que os dedos sentem."""
    return (f'<clipPath id="lente-{nome}"><circle cx="{cx}" cy="{cy}" r="55"/></clipPath>'
            f'<circle cx="{cx}" cy="{cy}" r="55" fill="white"/>'
            f'<g clip-path="url(#lente-{nome})">{conteudo}</g>'
            f'<circle cx="{cx}" cy="{cy}" r="55" fill="none" stroke="#333" stroke-width="6"/>'
            f'<line x1="{cx + 40}" y1="{cy + 40}" x2="{cx + 70}" y2="{cy + 70}" stroke="#333" stroke-width="10" stroke-linecap="round"/>')


def papel():
    return ('<rect x="70" y="40" width="260" height="160" fill="white" stroke="#bbb" stroke-width="2"/>'
            + "".join(f'<line x1="80" y1="{y}" x2="320" y2="{y}" stroke="#cfe3f7" stroke-width="1"/>'
                      for y in range(60, 200, 20)))


def mancha(cor, intensidade, comprimento):
    """Marca de pó fino impregnado no papel."""
    return (f'<rect x="120" y="105" width="{comprimento}" height="30" rx="15" '
            f'fill="{cor}" opacity="{intensidade}"/>')


def brilho_molhado(cx, cy, r):
    return f'<ellipse cx="{cx - r * 0.35}" cy="{cy - r * 0.4}" rx="{r * 0.35}" ry="{r * 0.18}" fill="white" opacity="0.6"/>'


def pelota(cx, cy, r, cor, molhada=False):
    desenho = f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{cor}" stroke="#3b2414" stroke-width="2"/>'
    if molhada:
        desenho += brilho_molhado(cx, cy, r)
    return desenho


def pasta(cx, cy, cor, molhada=False, rachada=False):
    """Pasta de solo espalhada na mão."""
    desenho = f'<ellipse cx="{cx}" cy="{cy}" rx="48" ry="24" fill="{cor}" stroke="#3b2414" stroke-width="2"/>'
    if molhada:
        desenho += f'<ellipse cx="{cx - 12}" cy="{cy - 8}" rx="18" ry="6" fill="white" opacity="0.45"/>'
    if rachada:
        desenho += (f'<path d="M{cx - 25} {cy - 5} l10 6 l8 -5 l9 7" stroke="#3b2414" fill="none" stroke-width="1.5"/>'
                    f'<path d="M{cx + 5} {cy + 8} l8 -6 l10 4" stroke="#3b2414" fill="none" stroke-width="1.5"/>')
    return desenho


def agua_na_superficie(cx, cy):
    """Película de água brilhante + gotinhas."""
    desenho = f'<ellipse cx="{cx}" cy="{cy - 4}" rx="44" ry="18" fill="#4fa3ff" opacity="0.55"/>'
    for dx, dy in [(-30, -14), (-8, -18), (15, -15), (32, -8), (0, -2)]:
        desenho += f'<ellipse cx="{cx + dx}" cy="{cy + dy}" rx="5" ry="3.5" fill="#1e7be0" opacity="0.9"/>'
    return desenho


def sol():
    raios = "".join(
        f'<line x1="350" y1="45" x2="{350 + 38 * c}" y2="{45 + 38 * s}" stroke="#f5b400" stroke-width="3"/>'
        for c, s in [(1, 0), (-1, 0), (0, 1), (0, -1), (0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)])
    return raios + '<circle cx="350" cy="45" r="22" fill="#ffd23f"/>'


def mesa():
    return '<rect x="40" y="170" width="320" height="16" rx="4" fill="#a87b4f"/>'


def pedacos(cor):
    """Pelota quebrada em pedaços bem distintos (argila)."""
    return (f'<polygon points="130,165 150,118 185,125 180,165" fill="{cor}" stroke="#3b2414" stroke-width="2"/>'
            f'<polygon points="195,165 200,110 240,105 245,165" fill="{cor}" stroke="#3b2414" stroke-width="2"/>'
            f'<polygon points="258,165 262,130 290,135 285,165" fill="{cor}" stroke="#3b2414" stroke-width="2"/>')


def po(cor):
    """Pelota pulverizada: monte de pó + partículas voando (silte)."""
    sorteio = random.Random(7)  # sempre igual
    desenho = f'<path d="M140 168 Q200 140 260 168 Z" fill="{cor}" stroke="#3b2414" stroke-width="1"/>'
    for _ in range(70):
        x, y, r = sorteio.uniform(120, 280), sorteio.uniform(90, 165), sorteio.uniform(1, 3)
        desenho += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{cor}" opacity="0.85"/>'
    return desenho


def impacto(cx, cy):
    linhas = "".join(f'<line x1="{cx}" y1="{cy}" x2="{cx + dx}" y2="{cy + dy}" stroke="#e63946" stroke-width="3"/>'
                     for dx, dy in [(-20, -25), (0, -30), (20, -25)])
    return linhas + f'<text x="{cx}" y="{cy - 35}" text-anchor="middle" font-size="18" font-weight="bold" fill="#e63946">CLAP</text>'


# ============================================================
#  3) ROTEIROS DAS SIMULAÇÕES
#     Cada etapa = (desenho, texto que aparece embaixo, tempo na tela)
# ============================================================

N = TEMPO_POR_ETAPA
R = TEMPO_RAPIDO


# ---------- SOLO GROSSO: pedregulhos ----------

def pedregulhos(semente=2):
    """Pedras grandes e cinzentas, bem visíveis."""
    sorteio = random.Random(semente)
    desenho = ""
    for x, y in [(120, 150), (165, 135), (215, 152), (255, 132), (290, 150), (190, 115)]:
        rx, ry = sorteio.uniform(11, 17), sorteio.uniform(8, 12)
        cor = sorteio.choice(["#8d8d8d", "#a3a3a3", "#7a7468", "#b0a999"])
        desenho += (f'<ellipse cx="{x}" cy="{y}" rx="{rx:.0f}" ry="{ry:.0f}" fill="{cor}" '
                    f'stroke="#444" stroke-width="2"/>'
                    f'<ellipse cx="{x - 4}" cy="{y - 3}" rx="{rx / 3:.0f}" ry="{ry / 4:.0f}" fill="white" opacity="0.4"/>')
    return desenho


def monte_de_solo(cor="#9a7350"):
    return (f'<path d="M80 168 Q200 70 320 168 Z" fill="{cor}" stroke="#3b2414" stroke-width="2"/>'
            + grãos_areia(200, 145, 25, 160, 30, semente=11).replace("#6b5130", cor))


def olho(x, y):
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-size="46">👀</text>'


def roteiro_pedregulho():
    espalhado = mesa() + '<path d="M70 168 Q200 128 330 168 Z" fill="#9a7350" stroke="#3b2414" stroke-width="2"/>'
    return [
        (mesa() + monte_de_solo(), "Pegamos a amostra de solo.", N),
        (espalhado, "Espalhamos a amostra sobre a mesa.", N),
        (espalhado + olho(200, 70), "Observamos a amostra a olho nu...", N),
        (espalhado + pedregulhos() + olho(200, 70), "Os grãos são grandes e bem distintos!", N),
    ]


# ---------- SOLO GROSSO: grãos de areia ----------

def roteiro_tato_umido(fino=False):
    cor = COR_FINO if fino else COR_AREIA
    etapas = [
        (mao(200, 160) + torroes(200, 140, cor),
         "Pegamos um pouco da amostra na mão.", N),
        (mao(200, 160) + torroes(200, 140, cor) + gotas_caindo(200, 140),
         "Umedecemos para os torrões se desmancharem.", N),
    ]
    base = mao(200, 160) + pasta(200, 140, cor, molhada=True)
    if not fino:
        base += grãos_areia(200, 140, 18, 80, 36, semente=3)
    for _ in range(3):
        etapas.append((base + dedo(180, 145), "Esfregamos o solo entre os dedos...", R))
        etapas.append((base + dedo(220, 145), "Esfregamos o solo entre os dedos...", R))

    fundo = f'<rect x="0" y="0" width="400" height="260" fill="{cor}"/>'
    if fino:
        zoom = fundo + brilho_molhado(200, 120, 50)
        etapas.append((base + lupa(200, 120, zoom, "tato"), "Nenhum grão foi sentido.", N))
    else:
        zoom = fundo + grãos_areia(200, 120, 45, 120, 120, semente=5)
        etapas.append((base + lupa(200, 120, zoom, "tato"), "Dá para sentir grãos de areia!", N))
    return etapas


def roteiro_papel_seco(fino=False):
    cor = COR_FINO if fino else COR_AREIA
    intensidade = 0.75 if fino else 0.25
    etapas = [
        (papel() + torroes(140, 120, cor), "Colocamos a amostra seca sobre uma folha de papel.", N),
    ]
    # O dedo vai esfregando da esquerda para a direita
    for passo in range(1, 7):
        desenho = papel() + mancha(cor, intensidade, passo * 25)
        if not fino:
            desenho += grãos_areia(120 + passo * 12, 120, 6 * passo, passo * 25, 40, semente=passo)
        desenho += dedo(120 + passo * 25, 125)
        etapas.append((desenho, "Esfregamos o solo no papel...", R * 1.5))

    final = papel() + mancha(cor, intensidade, 160)
    if fino:
        etapas.append((final, "O pó fino ficou impregnado no papel!", N))
    else:
        final += grãos_areia(200, 120, 55, 170, 50, semente=9)
        etapas.append((final, "Os grãos de areia ficaram soltos no papel!", N))
    return etapas


# ---------- SOLO FINO: argila ou silte ----------

def roteiro_resistencia(solo):
    cor_u, cor_s = SOLOS[solo]["cor_umida"], SOLOS[solo]["cor_seca"]
    etapas = [
        (mao(200, 150) + pelota(200, 140, 28, cor_u, molhada=True),
         "Umedecemos o solo e moldamos uma pelota.", N),
        (sol() + mesa() + pelota(200, 142, 28, cor_u, molhada=True),
         "Deixamos a pelota secar ao ar...", N),
        (sol() + mesa() + pelota(200, 142, 28, cor_s),
         "... ☀️", N),
        (mesa() + pelota(200, 142, 28, cor_s) + dedos_apertando(200, 142, 45),
         "Agora tentamos quebrar a pelota com os dedos.", N),
    ]
    if solo == "Argila":
        etapas.append((mesa() + pedacos(cor_s), "Muito dura! Quebrou em pedaços bem distintos.", N))
    else:
        etapas.append((mesa() + po(cor_s), "Pouco resistente! A pelota virou pó.", N))
    return etapas


def roteiro_shaking(solo):
    cor = SOLOS[solo]["cor_umida"]
    base = mao(200, 160) + pasta(200, 140, cor, molhada=True)
    etapas = [(base, "Fazemos uma pasta úmida na palma da mão.", N)]

    # Mãos batendo: a outra mão desce e sobe algumas vezes
    for _ in range(4):
        etapas.append((base + mao(200, 30, virada=True), "Batemos uma mão contra a outra...", R))
        etapas.append((base + impacto(200, 95), "Batemos uma mão contra a outra...", R))

    if solo == "Silte":
        etapas.append((base + agua_na_superficie(200, 140), "Apareceu água na superfície!", N))
        etapas.append((base + agua_na_superficie(200, 140) + dedos_apertando(200, 140, 50),
                       "Apertamos com o polegar e o indicador...", N))
        etapas.append((mao(200, 160) + pasta(200, 140, SOLOS[solo]["cor_seca"], rachada=True)
                       + dedos_apertando(200, 140, 42), "A água voltou para dentro! A pasta parece seca.", N))
    else:
        etapas.append((base, "Nenhuma água apareceu na superfície.", N))
        etapas.append((base + dedos_apertando(200, 140, 50), "Apertamos com o polegar e o indicador...", N))
        etapas.append((base + dedos_apertando(200, 140, 45), "A pasta só se deforma, nada muda!", N))
    return etapas


# ============================================================
#  4) FUNÇÕES DA PÁGINA
#     A página mostra UMA etapa por vez. As escolhas feitas
#     aparecem resumidas no topo, com botões de voltar.
# ============================================================

# Ordem das escolhas (usada pelo botão Voltar)
ORDEM = ["tipo", "busca", "teste_areia", "teste_confirma", "confirmado", "solo", "teste_fino"]


def recomecar():
    for chave in ORDEM:
        st.session_state[chave] = None
    st.session_state.feito = False


def voltar():
    """Desfaz a última escolha."""
    for chave in reversed(ORDEM):
        if st.session_state[chave]:
            st.session_state[chave] = None
            break
    st.session_state.feito = False


def topo():
    """Título pequeno + resumo das escolhas + botões Voltar/Recomeçar."""
    st.markdown("### 🧪 Identificação Tátil-visual dos Solos")
    escolhas = []
    for chave in ORDEM:
        valor = st.session_state[chave]
        if valor:
            escolhas.append("✅ é fino" if chave == "confirmado" else valor)
    if escolhas:
        c1, c2, c3 = st.columns([5, 1.4, 1.8])
        c1.markdown("📍 " + " › ".join(f"**{e}**" for e in escolhas))
        c2.button("⬅️ Voltar", on_click=voltar, use_container_width=True)
        c3.button("🔄 Recomeçar", on_click=recomecar, use_container_width=True)


def pergunta(titulo, opcoes, chave):
    """Mostra a pergunta com botões e PARA a página aqui até o aluno escolher."""
    st.subheader(titulo)
    colunas = st.columns(len(opcoes))
    for coluna, (nome, info) in zip(colunas, opcoes.items()):
        emoji = info["emoji"] if isinstance(info, dict) else info
        if coluna.button(f"{emoji} {nome}", key=f"{chave}-{nome}", use_container_width=True):
            st.session_state[chave] = nome
            st.session_state.feito = False
            st.rerun()
    st.stop()


def simulacao(roteiro, resultado, explicacao):
    """Botão de iniciar + animação. Depois de rodar, o resultado continua na tela."""
    texto_botao = "🔁 Repetir simulação" if st.session_state.feito else "▶️ Iniciar simulação"
    if st.button(texto_botao, type="primary", use_container_width=True):
        quadro = st.empty()
        for desenho, texto, tempo in roteiro:
            quadro.markdown(tela(desenho + legenda(texto)), unsafe_allow_html=True)
            time.sleep(tempo)
        st.session_state.feito = True
    else:
        # Antes de iniciar mostra a 1ª etapa; depois, a última
        desenho, texto, _ = roteiro[-1] if st.session_state.feito else roteiro[0]
        st.markdown(tela(desenho + legenda(texto)), unsafe_allow_html=True)

    if st.session_state.feito:
        st.success(resultado)
        with st.expander("🤔 Por que isso acontece?"):
            st.markdown(f'<div style="text-align: justify">{explicacao}</div>', unsafe_allow_html=True)
    return st.session_state.feito


# ============================================================
#  5) A PÁGINA
# ============================================================

# Diminui o espaço em branco no topo da página
st.markdown("<style>.block-container{padding-top:2rem;padding-bottom:1rem}</style>",
            unsafe_allow_html=True)

if "tipo" not in st.session_state:
    recomecar()

topo()
ss = st.session_state

# Nomes das opções, pegos dos dicionários da seção 1 (na mesma ordem em que aparecem lá).
# Assim você pode renomear os botões lá em cima sem quebrar nada aqui embaixo.
PEDREGULHOS, AREIA = BUSCAS_GROSSO
UMIDA, SECA = TESTES_AREIA
RESISTENCIA, SHAKING = TESTES_FINOS

if not ss.tipo:
    pergunta("Qual tipo de solo você gostaria de observar?", TIPOS_DE_SOLO, "tipo")

# ---------------- SOLO GROSSO ----------------
if ss.tipo == "Solo grosso":
    if not ss.busca:
        pergunta("O que você procura?", BUSCAS_GROSSO, "busca")

    if ss.busca == PEDREGULHOS:
        simulacao(roteiro_pedregulho(), RESULTADO_PEDREGULHO, EXPLICACAO_PEDREGULHO)

    if ss.busca == AREIA:
        if not ss.teste_areia:
            pergunta("Qual ensaio você quer fazer?", TESTES_AREIA, "teste_areia")
        roteiro = roteiro_tato_umido() if ss.teste_areia == UMIDA else roteiro_papel_seco()
        simulacao(roteiro, RESULTADOS_AREIA[ss.teste_areia], EXPLICACAO_AREIA[ss.teste_areia])

# ---------------- SOLO FINO ----------------
if ss.tipo == "Solo fino":
    # Etapa A: confirmar que o solo é fino
    if not ss.teste_confirma:
        pergunta("Qual amostra você gostaria de testar?", TESTES_AREIA, "teste_confirma")

    if not ss.confirmado:
        fino = True
        roteiro = roteiro_tato_umido(fino) if ss.teste_confirma == UMIDA else roteiro_papel_seco(fino)
        feito = simulacao(roteiro, RESULTADOS_CONFIRMA_FINO[ss.teste_confirma], EXPLICACAO_AREIA[ss.teste_confirma])
        if feito and st.button("➡️ Continuar: é argila ou silte?", use_container_width=True):
            ss.confirmado = True
            ss.feito = False
            st.rerun()
        st.stop()

    # Etapa B: argila ou silte
    if not ss.solo:
        pergunta("Qual solo fino você quer testar?", SOLOS, "solo")
    if not ss.teste_fino:
        pergunta("Qual ensaio você quer fazer?", TESTES_FINOS, "teste_fino")
    roteiro = roteiro_resistencia(ss.solo) if ss.teste_fino == RESISTENCIA else roteiro_shaking(ss.solo)
    simulacao(roteiro, RESULTADOS_FINOS[(ss.solo, ss.teste_fino)], EXPLICACAO_FINOS[ss.teste_fino])
