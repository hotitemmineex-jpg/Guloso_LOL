# ============================================
# otimizador_build.py - SIMULAÇÃO COMPLETA (OTIMIZADOR)
# ============================================

from champion import carregar_campeoes
from champions_data import CHAMPIONS_DATA
from calculadora_dano import CalculadoraDano
from formulas_dano import calcular_effective_hp
from gerenciador_runas import GerenciadorRunas, RUNAS_METADADOS
from item import ITEM_DATABASE_COMPLETO


_cache_build = {}

def _chave_build(campeao, nivel, alvo, itens, pagina):
    nomes = tuple(sorted(i.name for i in itens))
    return (campeao.name, nivel, alvo['hp'], alvo['armor'], alvo['mr'], nomes, str(pagina))

# ============================================
# EFICIÊNCIA DE OURO (PASSO 5)
# ============================================

# Valores em ouro por ponto de stat (tabela 1 + compostos + raros)
GOLD_PER_STAT = {
    'ad': 35.0,
    'ap': 20.0,
    'hp': 2.6667,
    'armor': 20.0,
    'mr': 20.0,
    'attack_speed': 25.0,
    'crit_chance': 40.0,
    'ability_haste': 50.0,
    'mana': 1.0,
    'hp5': 3.0,
    'mana_regen': 4.0,
    'movement_speed_flat': 12.0,
    'lethality': 30.0,
    'magic_pen_flat': 46.67,
    'lifesteal': 53.55,
    'omnivamp': 56.0,
    'on_hit': 21.67,
    'tenacity': 10.33,
    'heal_shield_power': 50.0,
    'percent_armor_pen': 41.67,  # fallback (usado só se não tiver alvo)
    'percent_magic_pen': 46.15,  # fallback
}

# Valor fixo das passivas de stat (manual — tu pode ajustar)
VALOR_PASSIVA_STAT = {
    'Black Cleaver': None,   # calculado dinamicamente (Carve)
    'Hullbreaker': None,     # calculado dinamicamente (Skipper)
    # Adicionar outros aqui conforme necessário
}

# Valor fixo das passivas de utilidade (spell shields)
VALOR_PASSIVA_UTILIDADE = {
    "Banshee's Veil": 300,
    'Edge of Night': 300,
    # Adicionar outros aqui conforme necessário
}

# Stats que NÃO têm peso (AS e defensivos são 1 por padrão)
STATS_PESO_FIXO = [
    'attack_speed', 'hp', 'armor', 'mr',
    'ability_haste', 'mana', 'mana_regen', 'hp5', 'movement_speed_flat',
    'tenacity', 'heal_shield_power', 'lifesteal', 'omnivamp',
    'lethality', 'magic_pen_flat', 'crit_chance', 'crit_damage',
]


def gold_per_stat(stat):
    """Retorna o valor em ouro por ponto do stat."""
    return GOLD_PER_STAT.get(stat, 0.0)


PESO_CAMPEAO_MANUAL = {
    'Aatrox': {'ad': 6.4, 'ap': 0, 'hp': 1.273},
    'Ahri': {'ad': 0, 'ap': 4.22, 'hp': 1},
    'Zed': {'ad': 5.7, 'ap': 0, 'hp': 1},
    'Jinx': {'ad': 2.98, 'ap': 2.0, 'hp': 1},
    'Tahm Kench': {'ad': 0, 'ap': 5.10, 'hp': 6.5},
}


def peso_campeao(campeao, stat, nivel):
    """Retorna o peso do stat pro campeão (manual)."""
    nome = campeao.name
    pesos = PESO_CAMPEAO_MANUAL.get(nome, {})
    return pesos.get(stat, 1.0)


def valor_ponderado(item, campeao, nivel, alvo):
    """Calcula o valor ponderado dos stats do item (com peso do campeão + multiplicador do R)."""
    valor = 0.0

    # Multiplicador do R (se tiver) — ex.: Aatrox R = 1.20/1.30/1.40
    mult_ad = 1.0
    from habilidades import HABILIDADES_REAIS
    dados = HABILIDADES_REAIS.get(campeao.name, {})
    r_levels = dados.get('R', {}).get('levels', {})
    if r_levels:
        r_lvl = r_levels.get(min(nivel, max(r_levels.keys())), {})
        mult_ad = r_lvl.get('multiplicador_ad', 1.0)

    # MS base do campeão (pra valorar MS%)
    ms_base = campeao.movement_speed

    # Stats flats
    for stat in ['ad', 'ap', 'hp', 'armor', 'mr', 'attack_speed', 'crit_chance',
                 'ability_haste', 'mana', 'hp5', 'mana_regen', 'movement_speed_flat',
                 'lethality', 'magic_pen_flat', 'lifesteal', 'omnivamp',
                 'tenacity', 'heal_shield_power']:
        qtd = getattr(item, stat, 0)
        if qtd == 0:
            continue
        peso = peso_campeao(campeao, stat, nivel)
        if stat == 'ad':
            peso *= mult_ad
        valor += qtd * gold_per_stat(stat) * peso

    # MS percentual (ex.: Black Cleaver 4%, Zeal 4%) — depende do MS base do campeão
    if item.movement_speed > 0:
        ms_ganho = ms_base * item.movement_speed
        valor += ms_ganho * gold_per_stat('movement_speed_flat')

    # Penetração percentual (depende do alvo)
    if item.percent_armor_pen > 0:
        remove = alvo['armor'] * item.percent_armor_pen
        valor += remove * gold_per_stat('armor')
    if item.percent_magic_pen > 0:
        remove = alvo['mr'] * item.percent_magic_pen
        valor += remove * gold_per_stat('mr')

    return valor

def valor_passiva(item, campeao, nivel, alvo):
    """Calcula o valor em ouro da passiva do item."""
    # Passiva de utilidade (spell shield)
    if item.name in VALOR_PASSIVA_UTILIDADE:
        return VALOR_PASSIVA_UTILIDADE[item.name]

    # Doran's Ring: Drain (1 mana/s, 2 em combate) → valor em ouro
    if item.name == "Doran's Ring":
        # 1 mana/s × 20s (combate) = 20 mana × 1g/mana = 20g
        return 20.0

    # Doran's Shield: Enduring Focus (HP5 baseado em missing HP)
    if item.name == "Doran's Shield":
        # Estimativa: 5 HP5 × 20s = 100 HP × 2.6667g/HP ≈ 267g
        return 267.0

    # Tear of the Goddess: Manaflow (+3/+6 mana)
    if item.name == "Tear of the Goddess":
        # Estimativa: 360 mana bônus × 1g/mana = 360g
        return 360.0

    # Passiva de stat (Carve, Skipper, etc.)
    if item.name == 'Black Cleaver':
        # Carve: 30% armor pen → remove 30% do armor do alvo
        remove = alvo['armor'] * 0.30
        return remove * gold_per_stat('armor')

    if item.name == 'Hullbreaker':
        # Skipper: 120% base AD + 5% max HP on-hit
        ad_base = campeao.get_stats_at_level(nivel).get('ad', 0)
        dano = (ad_base * 1.20) + (alvo['hp'] * 0.05)
        return dano * 1.0  # 1 dano = 1g

    # Passiva de dano (Alternator, Luden's, etc.) — 1 dano = 1g
    # (o dano real é medido no simulador; aqui usamos uma estimativa)
    if item.passive_func and 'dano' in item.passive_description.lower():
        # Estimativa: dano fixo da passiva (sem simulador)
        # Isso é uma aproximação; o ideal é rodar o simulador
        return 50.0  # valor fixo estimado (ajustar depois)

    return 0.0


def eficiencia_ouro(item, campeao, nivel, alvo):
    """Calcula a eficiência de ouro do item."""
    if item.custo == 0:
        return 0.0
    valor_stats = valor_ponderado(item, campeao, nivel, alvo)
    valor_pass = valor_passiva(item, campeao, nivel, alvo)
    return (valor_stats + valor_pass) / item.custo

# ============================================
# INPUT DO USUÁRIO (TERMINAL SIMPLES)
# ============================================

def perguntar_tipo_simulacao():
    print("\n" + "=" * 60)
    print("🎮 OTIMIZADOR DE BUILD — League of Legends")
    print("=" * 60)
    print("\n📋 Tipo de simulação:")
    print("  [1] Básica (ouro infinito, generalizada)")
    print("  [2] Personalizada (nível, ouro, alvo, item obrigatório)")
    while True:
        escolha = input("\nEscolha (1 ou 2): ").strip()
        if escolha == '1':
            return 'basica'
        elif escolha == '2':
            return 'personalizada'
        print("❌ Opção inválida. Tente novamente.")


def perguntar_campeao(campeoes):
    print("\n📋 Campeão:")
    nomes = sorted(campeoes.keys())
    for i, nome in enumerate(nomes, 1):
        print(f"  [{i}] {nome}")
    while True:
        try:
            escolha = int(input("\nEscolha o número do campeão: ").strip())
            if 1 <= escolha <= len(nomes):
                return campeoes[nomes[escolha - 1]]
        except ValueError:
            pass
        print("❌ Opção inválida. Tente novamente.")


def perguntar_tipo_build():
    print("\n📋 Tipo de build:")
    print("  [1] DPS (dano por segundo)")
    print("  [2] Vida (vida efetiva)")
    print("  [3] Híbrido (DPS + vida)")
    print("  [4] Eficiência de ouro")
    while True:
        escolha = input("\nEscolha (1-4): ").strip()
        if escolha in ('1', '2', '3', '4'):
            return {'1': 'dps', '2': 'vida', '3': 'hibrido', '4': 'eficiencia'}[escolha]
        print("❌ Opção inválida. Tente novamente.")


def perguntar_estado_jogo():
    print("\n📋 Estado de jogo:")
    print("  [1] Ganhando (itens primeiro, runa depois)")
    print("  [2] Perdendo (runa primeiro, itens depois)")
    while True:
        escolha = input("\nEscolha (1 ou 2): ").strip()
        if escolha == '1':
            return 'ganhando'
        elif escolha == '2':
            return 'perdendo'
        print("❌ Opção inválida. Tente novamente.")


def perguntar_rota():
    print("\n📋 Rota:")
    print("  [1] Top laner (nível até 20, 6 slots)")
    print("  [2] Mid laner (6 slots + bota = 6)")
    print("  [3] ADC (6 slots + bota = 7)")
    print("  [4] Jungle (6 slots, Smite não conta)")
    print("  [5] Suporte (6 slots, quest não considerada)")
    while True:
        escolha = input("\nEscolha (1-5): ").strip()
        if escolha in ('1', '2', '3', '4', '5'):
            return {
                '1': 'top',
                '2': 'mid',
                '3': 'adc',
                '4': 'jungle',
                '5': 'suporte',
            }[escolha]
        print("❌ Opção inválida. Tente novamente.")


def perguntar_nivel(rota):
    max_nivel = 20 if rota == 'top' else 18
    print(f"\n📋 Nível do campeão (1-{max_nivel}):")
    while True:
        try:
            nivel = int(input(f"Escolha o nível: ").strip())
            if 1 <= nivel <= max_nivel:
                return nivel
        except ValueError:
            pass
        print(f"❌ Nível inválido. Tente novamente (1-{max_nivel}).")


def perguntar_ouro():
    print("\n📋 Ouro disponível (ou 0 para ouro infinito):")
    while True:
        try:
            ouro = int(input("Ouro: ").strip())
            if ouro >= 0:
                return ouro
        except ValueError:
            pass
        print("❌ Valor inválido. Tente novamente.")


def perguntar_alvo():
    print("\n📋 Stats do alvo:")
    while True:
        try:
            hp = int(input("  HP do alvo: ").strip())
            armor = int(input("  Armor do alvo: ").strip())
            mr = int(input("  MR do alvo: ").strip())
            if hp > 0 and armor >= 0 and mr >= 0:
                return {'hp': hp, 'armor': armor, 'mr': mr}
        except ValueError:
            pass
        print("❌ Valores inválidos. Tente novamente.")


def perguntar_tem_bota():
    print("\n📋 A build tem bota?")
    print("  [1] Sim (default)")
    print("  [2] Não")
    while True:
        escolha = input("\nEscolha (1 ou 2): ").strip()
        if escolha == '1':
            return True
        elif escolha == '2':
            return False
        print("❌ Opção inválida. Tente novamente.")


def perguntar_item_obrigatorio():
    print("\n📋 Item obrigatório na build? (ou 'nao' para nenhum):")
    while True:
        nome = input("Item (ou 'nao'): ").strip()
        if nome.lower() == 'nao':
            return None
        if nome in ITEM_DATABASE_COMPLETO:
            return ITEM_DATABASE_COMPLETO[nome]
        print(f"❌ Item '{nome}' não encontrado. Tente novamente.")


# ============================================
# FILTRO HÍBRIDO (stats + passiva)
# ============================================

PALAVRAS_DEFENSIVAS = [
    "vida", "hp", "health", "armor", "armadura", "mr", "resist",
    "shield", "escudo", "cura", "heal", "reduz", "reduce",
    "dano recebido", "damage taken", "tenacity", "tenacidade",
]

PALAVRAS_OFENSIVAS = [
    "dano", "damage", "ad", "ap", "attack speed", "velocidade de ataque",
    "crit", "crítico", "pen", "burn", "queim", "true", "verdadeiro",
    "magic", "mágico", "physical", "físico",
]


def item_e_hibrido(item):
    """Retorna True se o item é híbrido (ofensivo E defensivo, stats OU passiva)."""
    # Stats ofensivos
    tem_ofensivo = (
        item.ad > 0 or item.ap > 0 or item.attack_speed > 0
        or item.crit_chance > 0 or item.lethality > 0
        or item.magic_pen_flat > 0 or item.ability_haste > 0
        or item.percent_armor_pen > 0 or item.percent_magic_pen > 0
    )
    # Stats defensivos
    tem_defensivo = (
        item.hp > 0 or item.armor > 0 or item.mr > 0
        or item.lifesteal > 0 or item.omnivamp > 0
        or item.heal_shield_power > 0 or item.tenacity > 0
    )

    # Passiva (descrição)
    desc = (item.passive_description or "").lower()
    if desc:
        tem_def_passiva = any(p in desc for p in PALAVRAS_DEFENSIVAS)
        tem_ofe_passiva = any(p in desc for p in PALAVRAS_OFENSIVAS)
        tem_defensivo = tem_defensivo or tem_def_passiva
        tem_ofensivo = tem_ofensivo or tem_ofe_passiva

    return tem_defensivo and tem_ofensivo


# ============================================
# FUNÇÕES DE LÓGICA
# ============================================

def avaliar_runas(campeao, itens, nivel, alvo, estado_jogo, toggles=None):
    gerenciador = GerenciadorRunas(
        campeao, nivel, itens,
        alvo['armor'], alvo['mr'], alvo['hp'],
        toggles=toggles or {}
    )
    resultados = gerenciador.retornar_3_opcoes(cenario=None)
    return resultados[:2]


def calcular_vida_efetiva(stats, cura_total=0.0, escudo_geral=0.0, escudo_magico=0.0, tem_dd=False):
    """Vida efetiva = HP + cura + escudos, com armor/MR (físico e mágico separados).
    - escudo_geral: entra nos DOIS (físico e mágico).
    - escudo_magico: entra SÓ no mágico (ex.: Kaenic).
    - tem_dd: Death's Dance dobra o VALOR EM OURO do escudo geral (na vida efetiva).
    """
    if tem_dd:
        escudo_geral *= 2.0  # DD dobra o escudo geral na vida efetiva

    hp_base = stats['hp'] + cura_total + escudo_geral
    ehp_fisico = hp_base * (1 + stats['armor'] / 100)
    ehp_magico = (hp_base + escudo_magico) * (1 + stats['mr'] / 100)
    vida_efetiva = (ehp_fisico + ehp_magico) / 2
    hp_total = stats['hp'] + cura_total + escudo_geral + escudo_magico

    return {
        'hp_total': hp_total,
        'ehp_fisico': ehp_fisico,
        'ehp_magico': ehp_magico,
        'vida_efetiva': vida_efetiva,
    }


def calcular_criterio(resultado_simulacao, stats, tipo_build):
    dano_total = resultado_simulacao.get('dano_total', 0)
    vida_dict = calcular_vida_efetiva(stats)
    vida_efetiva = vida_dict['vida_efetiva']

    if tipo_build == 'dps':
        return dano_total
    elif tipo_build == 'vida':
        return vida_efetiva
    elif tipo_build in ('hibrido', 'bruiser'):
        return dano_total + vida_efetiva
    elif tipo_build == 'gold':
        return dano_total  # guloso por DPS (filtro dos 16 já é aplicado no gerar_build_gulosa)
    return dano_total

def melhor_combinacao_componentes(item_final, ouro_restante, campeao, runa, tipo_build, nivel, alvo, nomes_usados, toggles=None):
    """Testa subconjuntos do build_path do item_final que cabem no ouro_restante.
    Retorna a melhor combinação (lista de itens) por critério (DPS/vida/híbrido).
    Cada componente ocupa 1 slot separado.
    """
    from itertools import combinations

    # Pega os componentes do build_path (itens reais, não nomes)
    componentes = []
    for nome_comp in item_final.build_path:
        if nome_comp in ITEM_DATABASE_COMPLETO:
            comp = ITEM_DATABASE_COMPLETO[nome_comp]
            if comp.name not in nomes_usados:
                componentes.append(comp)

    if not componentes:
        return []

    melhor_comb = []
    melhor_criterio = float('-inf')

    # Testa todos os subconjuntos (de 1 até len(componentes))
    for r in range(1, len(componentes) + 1):
        for comb in combinations(componentes, r):
            custo_total = sum(c.custo for c in comb)
            if custo_total > ouro_restante:
                continue  # não cabe

            # Simula com a combinação
            calc = CalculadoraDano(campeao, nivel=nivel, toggles=toggles or {})
            pagina = runa['pagina'] if runa else None
            resultado = calc.simular_linha_do_tempo(
                20, list(comb),
                alvo['armor'], alvo['mr'], alvo['hp'],
                pagina_runas=pagina,
            )
            stats = calc.stats_totais(list(comb))
            criterio = calcular_criterio(resultado, stats, tipo_build)

            if criterio > melhor_criterio:
                melhor_criterio = criterio
                melhor_comb = list(comb)

    return melhor_comb

def top_16_por_eficiencia(campeao, nivel, alvo):
    """Retorna os 16 itens finais (sem bota) de maior eficiência."""
    comps = set()
    for item in ITEM_DATABASE_COMPLETO.values():
        for comp_nome in item.build_path:
            comps.add(comp_nome)

    candidatos = []
    for nome, item in ITEM_DATABASE_COMPLETO.items():
        if item.custo < 1000 or item.is_boots or nome in comps:
            continue
        ef = eficiencia_ouro(item, campeao, nivel, alvo)
        candidatos.append((ef, item))
    candidatos.sort(key=lambda x: x[0], reverse=True)
    return [item for ef, item in candidatos[:16]]

def gerar_build_gulosa(campeao, runa, tipo_build, rota, nivel, alvo, tem_bota=True, item_obrigatorio=None, ouro_disponivel=None, toggles=None):
    """Gera a build gulosa (locka o melhor item a cada slot).
    - ouro_disponivel=None → ouro infinito.
    - ouro_disponivel=X → ouro limitado (compra componentes se o final não couber).
    - Bota: se tem_bota=True, força a melhor bota no 2º slot.
    - Item obrigatório: se houver, entra no 1º slot.
    - tipo_build='eficiencia': locka o item de maior eficiência (sem simular combate).
    - Keywords: itens com keywords conflitantes NÃO entram na mesma build.
    """
    # Número de slots por rota
    slots_por_rota = {
        'top': 6,
        'mid': 6,
        'adc': 7,
        'jungle': 6,
        'suporte': 6,
    }
    num_slots = slots_por_rota.get(rota, 6)

    # Candidatos: itens FINAIS (custo >= 1000, não são componentes de outros itens)
    # Um item é "final" se NÃO aparece em nenhum build_path de outro item.
    componentes_de_outros = set()
    for item in ITEM_DATABASE_COMPLETO.values():
        for comp_nome in item.build_path:
            componentes_de_outros.add(comp_nome)
            
    candidatos_base = [
        item for nome, item in ITEM_DATABASE_COMPLETO.items()
        if item.custo >= 1000 and (nome not in componentes_de_outros or item.is_boots)
    ]
    candidatos_botas = [
        i for i in candidatos_base
        if i.is_boots and (not i.requires_quest or rota == 'mid')
    ]
    if tipo_build == 'gold':
        candidatos_itens = top_16_por_eficiencia(campeao, nivel, alvo)
    else:
        candidatos_itens = [i for i in candidatos_base if not i.is_boots]

    build = []
    nomes_usados = set()
    keywords_usadas = set()
    tem_bota_na_build = False
    ouro_restante = ouro_disponivel if ouro_disponivel is not None else float('inf')

    def conflita_keywords(item):
        """Retorna True se alguma keyword do item já está em uso."""
        for kw in item.keywords:
            if kw in keywords_usadas:
                return True
        return False

    def adicionar_item(item):
        """Adiciona item à build e atualiza keywords."""
        build.append(item)
        nomes_usados.add(item.name)
        for kw in item.keywords:
            keywords_usadas.add(kw)

    # 1º slot: item obrigatório (se houver) ou melhor item
    if item_obrigatorio:
        adicionar_item(item_obrigatorio)
        if item_obrigatorio.is_boots:
            tem_bota_na_build = True
        ouro_restante -= item_obrigatorio.custo
    else:
        melhor_item_1 = None
        melhor_criterio_1 = float('-inf')

        for item in candidatos_itens:
            if tipo_build in ('hibrido', 'bruiser') and not item_e_hibrido(item):
                continue
            if ouro_disponivel is not None and item.custo > ouro_restante:
                continue
            if conflita_keywords(item):
                continue

            if tipo_build == 'gold':
                criterio = eficiencia_ouro(item, campeao, nivel, alvo)
            else:
                build_teste = build + [item]
                calc = CalculadoraDano(campeao, nivel=nivel, toggles=toggles or {})
                pagina = runa['pagina'] if runa else None
                resultado = calc.simular_linha_do_tempo(
                    20, build_teste,
                    alvo['armor'], alvo['mr'], alvo['hp'],
                    pagina_runas=pagina,
                )
                stats = calc.stats_totais(build_teste)
                criterio = calcular_criterio(resultado, stats, tipo_build)

            if criterio > melhor_criterio_1:
                melhor_criterio_1 = criterio
                melhor_item_1 = item

        if melhor_item_1:
            adicionar_item(melhor_item_1)
            ouro_restante -= melhor_item_1.custo

    # 2º slot: bota forçada (se toggle = sim e ainda não tem bota)
    if tem_bota and not tem_bota_na_build:
        melhor_bota = None
        melhor_criterio_bota = float('-inf')

        for bota in candidatos_botas:
            if bota.name in nomes_usados:
                continue
            if ouro_disponivel is not None and bota.custo > ouro_restante:
                continue
            if conflita_keywords(bota):
                continue

            if tipo_build == 'gold':
                criterio = eficiencia_ouro(bota, campeao, nivel, alvo)
            else:
                build_teste = build + [bota]
                calc = CalculadoraDano(campeao, nivel=nivel, toggles=toggles or {})
                pagina = runa['pagina'] if runa else None
                resultado = calc.simular_linha_do_tempo(
                    20, build_teste,
                    alvo['armor'], alvo['mr'], alvo['hp'],
                    pagina_runas=pagina,
                )
                stats = calc.stats_totais(build_teste)
                criterio = calcular_criterio(resultado, stats, tipo_build)

            if criterio > melhor_criterio_bota:
                melhor_criterio_bota = criterio
                melhor_bota = bota

        if melhor_bota:
            adicionar_item(melhor_bota)
            tem_bota_na_build = True
            ouro_restante -= melhor_bota.custo

    # Loop de slots (guloso puro nos restantes)
    while len(build) < num_slots:
        melhor_item = None
        melhor_criterio = float('-inf')

        for item in candidatos_itens:
            if item.name in nomes_usados:
                continue
            if tipo_build in ('hibrido', 'bruiser') and not item_e_hibrido(item):
                continue
            if conflita_keywords(item):
                continue

            if tipo_build == 'gold':
                criterio = eficiencia_ouro(item, campeao, nivel, alvo)
                if criterio > melhor_criterio:
                    melhor_criterio = criterio
                    melhor_item = item
            else:
                # Se o item final cabe no ouro → testa normal
                if ouro_disponivel is None or item.custo <= ouro_restante:
                    build_teste = build + [item]
                    pagina = runa['pagina'] if runa else None
                    chave = _chave_build(campeao, nivel, alvo, build_teste, pagina)
                    if chave in _cache_build:
                        resultado = _cache_build[chave]
                        stats = _cache_build.get((chave, 'stats'), None)
                        if stats is None:
                            calc = CalculadoraDano(campeao, nivel=nivel, toggles=toggles or {})
                            stats = calc.stats_totais(build_teste)
                            _cache_build[(chave, 'stats')] = stats
                    else:
                        calc = CalculadoraDano(campeao, nivel=nivel, toggles=toggles or {})
                        resultado = calc.simular_linha_do_tempo(
                            20, build_teste,
                            alvo['armor'], alvo['mr'], alvo['hp'],
                            pagina_runas=pagina,
                        )
                        stats = calc.stats_totais(build_teste)
                        _cache_build[chave] = resultado
                        _cache_build[(chave, 'stats')] = stats
                    criterio = calcular_criterio(resultado, stats, tipo_build)

                    if criterio > melhor_criterio:
                        melhor_criterio = criterio
                        melhor_item = item
                else:
                    # Item não cabe → testa componentes
                    comb_comp = melhor_combinacao_componentes(
                        item, ouro_restante, campeao, runa, tipo_build, nivel, alvo, nomes_usados, toggles=toggles
                    )
                    if comb_comp:
                        build_teste = build + comb_comp
                        calc = CalculadoraDano(campeao, nivel=nivel, toggles=toggles or {})
                        pagina = runa['pagina'] if runa else None
                        resultado = calc.simular_linha_do_tempo(
                            20, build_teste,
                            alvo['armor'], alvo['mr'], alvo['hp'],
                            pagina_runas=pagina,
                        )
                        stats = calc.stats_totais(build_teste)
                        criterio = calcular_criterio(resultado, stats, tipo_build)

                        if criterio > melhor_criterio:
                            melhor_criterio = criterio
                            melhor_item = ('componentes', comb_comp)

        if melhor_item is None:
            break

        # Se for item normal
        if not isinstance(melhor_item, tuple):
            adicionar_item(melhor_item)
            ouro_restante -= melhor_item.custo
        else:
            # Se for combinação de componentes
            _, comb_comp = melhor_item
            for comp in comb_comp:
                if len(build) < num_slots:
                    adicionar_item(comp)
                    ouro_restante -= comp.custo

    return build

def otimizar_ordem_construcao(itens, campeao, runa, nivel, alvo, toggles=None):
    """Reordena os itens pela ordem de construção que maximiza o DPS incremental.
    Guloso: a cada slot, testa os itens restantes e locka o de maior DPS incremental.
    """
    itens_restantes = list(itens)
    ordem = []
    build_parcial = []

    while itens_restantes:
        melhor_item = None
        melhor_dps = float('-inf')

        for item in itens_restantes:
            build_teste = build_parcial + [item]
            calc = CalculadoraDano(campeao, nivel=nivel, toggles=toggles or {})
            pagina = runa['pagina'] if runa else None
            resultado = calc.simular_linha_do_tempo(
                20, build_teste,
                alvo['armor'], alvo['mr'], alvo['hp'],
                pagina_runas=pagina,
            )
            dps = resultado.get('dano_total', 0)

            if dps > melhor_dps:
                melhor_dps = dps
                melhor_item = item

        if melhor_item is None:
            break

        ordem.append(melhor_item)
        build_parcial.append(melhor_item)
        itens_restantes.remove(melhor_item)

    return ordem


def avaliar_build(build, campeao, runa, nivel, alvo, tipo_build='dps', toggles=None):
    """Avalia a build (DPS, vida, eficiência, etc.)."""
    calc = CalculadoraDano(campeao, nivel=nivel, toggles=toggles or {})
    pagina = runa['pagina'] if runa else None
    resultado = calc.simular_linha_do_tempo(
        20, build,
        alvo['armor'], alvo['mr'], alvo['hp'],
        pagina_runas=pagina,
    )
    stats = calc.stats_totais(build)

    # Eficiência total = valor total / custo total
    valor_total = 0.0
    custo_total = 0.0
    for item in build:
        v_pond = valor_ponderado(item, campeao, nivel, alvo)
        v_pass = valor_passiva(item, campeao, nivel, alvo)
        v_item = v_pond + v_pass
        print(f"  {item.name:30} | custo: {item.custo:5} | valor: {v_item:8.2f} (stats: {v_pond:.2f}, passiva: {v_pass:.2f})")
        valor_total += v_item
        custo_total += item.custo
    eficiencia_total = (valor_total / custo_total) if custo_total > 0 else 0.0
    print(f"  {'TOTAL':30} | custo: {custo_total:5} | valor: {valor_total:8.2f} | eficiência: {eficiencia_total:.2f}")


    # Vida efetiva (com cura e escudo)
    cura_total = resultado.get('cura_total', 0.0)
    escudo_geral = resultado.get('escudo_geral', 0.0)
    escudo_magico = resultado.get('escudo_magico', 0.0)
    tem_dd = any(item.name == "Death's Dance" for item in build)
    vida = calcular_vida_efetiva(stats, cura_total, escudo_geral, escudo_magico, tem_dd=tem_dd)
    
    return {
        'dano_total': resultado.get('dano_total', 0),
        'dano_em_3s': resultado.get('dano_em_3s', 0) or 0,
        'dano_em_10s': resultado.get('dano_em_10s', 0) or 0,
        'cura_total': cura_total,
        'escudo_total': escudo_geral + escudo_magico,
        'escudo_geral': escudo_geral,
        'escudo_magico': escudo_magico,
        'hp_total': vida['hp_total'],
        'ehp_fisico': vida['ehp_fisico'],
        'ehp_magico': vida['ehp_magico'],
        'vida_efetiva': vida['vida_efetiva'],
        'eficiencia_total': eficiencia_total,
        'stats': stats,
        'log': resultado.get('log', []),
    }


def compilar_resultado(campeao, tipo_build, estado_jogo, rota, nivel, ouro, alvo, tem_bota, item_obrigatorio, toggles=None):
    """Compila o resultado (2 builds com runas diferentes).
    - 'perdendo': runa primeiro (itens=[]), depois build.
    - 'ganhando': build primeiro, depois reavalia runa com a build.
    - 'eficiencia': build de eficiência (6 itens), depois ordem de construção.
    """
    ouro_param = None if ouro == 0 else ouro

    # ==========================================
    # CASO 1: PERDENDO (runa primeiro, itens depois)
    # ==========================================
    if estado_jogo == 'perdendo':
        runas = avaliar_runas(campeao, [], nivel, alvo, estado_jogo)
        if len(runas) < 2:
            return {'builds': []}

        resultados = []
        for runa in runas[:2]:
            build = gerar_build_gulosa(                campeao, runa, tipo_build, rota, nivel, alvo,
                tem_bota=tem_bota, item_obrigatorio=item_obrigatorio,
                ouro_disponivel=ouro_param, toggles=toggles,
            )
            avaliacao = avaliar_build(build, campeao, runa, nivel, alvo, tipo_build, toggles=toggles)
            resultados.append({
                'runa': runa,
                'build': build,
                'avaliacao': avaliacao,
            })
        return {'builds': resultados}

    # ==========================================
    # CASO 2: GANHANDO (build primeiro, runa depois)
    # ==========================================
    else:
        print("⏳ Rodando runas...")
        # 1) Avalia runas iniciais (sem itens) → 2 runas
        runas_iniciais = avaliar_runas(campeao, [], nivel, alvo, estado_jogo)
        if not runas_iniciais:
            return {'builds': []}
        print(f"✅ Runas: {len(runas_iniciais)} encontradas")

        print("⏳ Rodando build...")
        
        # 2) Gera a build com a melhor runa inicial (sem itens)
        runa_inicial = runas_iniciais[0]
        build_inicial = gerar_build_gulosa(
            campeao, runa_inicial, tipo_build, rota, nivel, alvo,
            tem_bota=tem_bota, item_obrigatorio=item_obrigatorio,
            ouro_disponivel=ouro_param,
        )
        print(f"✅ Build inicial gerada: {len(build_inicial)} itens")


        print("⏳ Avaliando build...")

        # 3) Reavalia as runas com a build (itens=build_inicial)
        runas_reavaliadas = avaliar_runas(campeao, build_inicial, nivel, alvo, estado_jogo)
        if len(runas_reavaliadas) < 2:
            return {'builds': []}

        print("✅ Build avaliada")


        # 4) Gera as 2 builds finais com as 2 melhores runas reavaliadas
        resultados = []
        for runa in runas_reavaliadas[:2]:
            build = gerar_build_gulosa(
                campeao, runa, tipo_build, rota, nivel, alvo,
                tem_bota=tem_bota, item_obrigatorio=item_obrigatorio,
                ouro_disponivel=ouro_param, toggles=toggles,
            )
            avaliacao = avaliar_build(build, campeao, runa, nivel, alvo, tipo_build, toggles=toggles)            
            resultados.append({
                'runa': runa,
                'build': build,
                'avaliacao': avaliacao,
            })
        # Se for eficiência, otimiza a ordem de construção
        if tipo_build == 'gold':
            for res in resultados:
                ordem = otimizar_ordem_construcao(res['build'], campeao, res['runa'], nivel, alvo, toggles=toggles)
                res['ordem_construcao'] = ordem

        return {'builds': resultados}
