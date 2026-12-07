# ============================================
# HELPER: FORÇA ADAPTATIVA
# ============================================

def tipo_dano_por_ratio(contexto, ad_ratio, ap_ratio):
    """
    Retorna 'physical' ou 'magic' baseado na contribuição de AD vs AP
    na fórmula de uma runa específica (Eletrocutar, Cometa).
    
    Regra:
    - Maior contribuição de AD → physical
    - Maior contribuição de AP → magic
    - Empate → magic (default)
    
    Args:
        ad_ratio: proporção de AD bônus na fórmula (ex.: 0.10 para Eletrocutar)
        ap_ratio: proporção de AP na fórmula (ex.: 0.05 para Eletrocutar)
    """
    ad_bonus = contexto.get('ad_bonus', 0)
    ap = contexto.get('ap_total', 0)
    
    contribuicao_ad = ad_bonus * ad_ratio
    contribuicao_ap = ap * ap_ratio
    
    if contribuicao_ad > contribuicao_ap:
        return 'physical'
    else:
        # Empate ou AP maior → mágico
        return 'magic'

def forca_adaptativa(contexto):
    """
    Retorna dict com a força adaptativa concedida.
    Regra: maior AD bônus → AD; maior AP → AP.
    Empate (ou ambos zero) → adaptive type do campeão (padrão: físico → AD).
    
    Retorna: {'ad': float, 'ap': float}
    """
    ad_bonus = contexto.get('ad_bonus', 0)
    ap = contexto.get('ap_total', 0)
    
    if ad_bonus > ap:
        return {'tipo': 'ad', 'mult_ad': 0.6, 'mult_ap': 0.0}
    elif ap > ad_bonus:
        return {'tipo': 'ap', 'mult_ad': 0.0, 'mult_ap': 1.0}
    else:
        # Empate: usa adaptive type do campeão (físico → AD, mágico → AP)
        adaptive_type = contexto.get('adaptive_type', 'physical')
        if adaptive_type == 'magic':
            return {'tipo': 'ap', 'mult_ad': 0.0, 'mult_ap': 1.0}
        return {'tipo': 'ad', 'mult_ad': 0.6, 'mult_ap': 0.0}


def tipo_dano_adaptativo(contexto):
    """
    Retorna 'physical' ou 'magic' baseado em AD bônus vs AP.
    Empate → adaptive type do campeão.
    """
    ad_bonus = contexto.get('ad_bonus', 0)
    ap = contexto.get('ap_total', 0)
    
    if ad_bonus > ap:
        return 'physical'
    elif ap > ad_bonus:
        return 'magic'
    else:
        adaptive_type = contexto.get('adaptive_type', 'physical')
        return 'physical' if adaptive_type == 'physical' else 'magic'


def aplicar_forca_adaptativa(valor_base, contexto, eh_ad_por_ponto=0.6, eh_ap_por_ponto=1.0):
    """
    Converte um valor de 'pontos de força adaptativa' em AD ou AP.
    Retorna: {'ad': float, 'ap': float}
    """
    fa = forca_adaptativa(contexto)
    if fa['tipo'] == 'ad':
        return {'ad': valor_base * eh_ad_por_ponto, 'ap': 0.0}
    else:
        return {'ad': 0.0, 'ap': valor_base * eh_ap_por_ponto}

# ============================================
# FUNÇÕES DE EFEITO (Cálculos puros, sem estado)
# ============================================

# --- PRECISÃO ---

def efeito_absorcao_vital(nivel):
    """Absorção Vital: cura por kill (1-27)."""
    if nivel <= 4: 
        return 1 + 0.25 * (nivel - 1)
    elif nivel <= 9: 
        return 2 + 1 * (nivel - 5)
    else: 
        return 7 + 2 * (nivel - 10)

def efeito_lenda_espontaneidade(stacks=0):
    """Lenda: Espontaneidade - +3% + 1.5% por stack AS (máx 18%)."""
    return 0.03 + (0.015 * min(stacks, 10))

def efeito_lenda_aceleracao(stacks=0):
    """Lenda: Aceleração - +1.5 AH por stack (máx 15 AH)."""
    return 1.5 * min(stacks, 10)

def efeito_lenda_linhagem(stacks=0):
    """Lenda: Linhagem - +0.45% lifesteal por stack + 85 HP (15 stacks)."""
    lifesteal = 0.0045 * min(stacks, 15)
    hp = 85 if stacks >= 15 else 0
    return {'lifesteal': lifesteal, 'hp': hp}

def efeito_golpe_misericordia():
    """Golpe de Misericórdia: +8% dano vs alvo < 40% HP."""
    return 0.08

def efeito_dilacerar():
    """Dilacerar: +8% dano vs alvo > 60% HP."""
    return 0.08

def efeito_ate_a_morte(hp_percent):
    """Até a Morte: +5-11% dano quando HP baixo."""
    if hp_percent >= 0.60: 
        return 0.0
    elif hp_percent >= 0.30: 
        return 0.05 + 0.06 * (0.60 - hp_percent) / 0.30
    else: 
        return 0.11

# --- DOMINAÇÃO ---

def efeito_eletrocutar(nivel, bonus_ad=0, ap=0):
    """Eletrocutar: dano base 70-260 + 10% bonus AD + 5% AP."""
    dano = (70 + (190 * (nivel - 1) / 17)) + (bonus_ad * 0.10) + (ap * 0.05)
    return dano

def efeito_colheita_sombria(almas=0, bonus_ad=0, ap=0):
    """Colheita Sombria: 30 base + 11 por alma + 10% bonus AD + 5% AP."""
    dano = 30 + (almas * 11) + (bonus_ad * 0.10) + (ap * 0.05)
    return dano

def efeito_chuva_laminas(nivel, bonus_ad=0, ap=0, melee=True):
    """Chuva de Lâminas: AS bonus + dano on-hit true."""
    as_bonus = 1.20 if melee else 0.60
    dano = (4 + (17.88 * (nivel - 1) / 17)) + (bonus_ad * 0.08) + (ap * 0.06)
    return {'as_bonus': as_bonus, 'dano': dano}

def efeito_golpe_desleal(nivel):
    """Golpe Desleal: 10-49 true damage (baseado no nível)."""
    return 10 + (39.12 * (nivel - 1) / 17)

def efeito_gosto_sangue(nivel, bonus_ad=0, ap=0):
    """Gosto de Sangue: cura base 16-43 + 10% bonus AD + 5% AP."""
    return (16 + (26.82 * (nivel - 1) / 17)) + (bonus_ad * 0.10) + (ap * 0.05)

def efeito_impacto_repentino(nivel):
    """Impacto Repentino: 20-80 true damage."""
    return 20 + (60 * (nivel - 1) / 17)

def efeito_cacador_tesouros(stacks=0):
    """Caçador de Tesouros: +50g base + 20g/stack (até 5)."""
    return 50 + min(stacks, 5) * 20

def efeito_cacador_incansavel(stacks=0):
    """Caçador Incansável: +8 MS por stack (até 5)."""
    return min(stacks, 5) * 8

def efeito_cacador_supremo(stacks=0):
    """Caçador Supremo: +6 ultimate haste + 5/stack (até 5)."""
    return 6 + min(stacks, 5) * 5

# --- FEITIÇARIA ---

def efeito_aery(nivel, bonus_ad=0, ap=0):
    """Aery: Dano 10-55 ou Shield 20-109."""
    dano = (10 + (44.71 * (nivel - 1) / 17)) + (bonus_ad * 0.10) + (ap * 0.05)
    shield = (20 + (89.41 * (nivel - 1) / 17)) + (bonus_ad * 0.10) + (ap * 0.05)
    return {'dano': dano, 'shield': shield}

def efeito_cometa_arcano(nivel, bonus_ad=0, ap=0, range=300):
    """Cometa Arcano: Dano 30-220, escala com range (até 750)."""
    dano_max = (30 + (190 * (nivel - 1) / 17)) + (bonus_ad * 0.20) + (ap * 0.10)
    fator_range = min(range / 750, 1.0)
    return dano_max * fator_range

def efeito_toque_igneo(nivel, bonus_ad=0, ap=0):
    """Toque Ígneo: Burn 1.5-6.5 por 0.5s."""
    dano_tick = (1.5 + (5.03 * (nivel - 1) / 17)) + (bonus_ad * 0.035) + (ap * 0.0125)
    return dano_tick

def efeito_axiom_arcanist():
    """Axiom Arcanist: Ult +8% dano (área)."""
    return 0.08

def efeito_manaflow_band(stacks=10):
    """Manaflow Band: +25 mana por stack (máx 250)."""
    return min(stacks, 10) * 25

def efeito_transcendencia(nivel):
    """Transcendência: +5 AH lvl 5, +5 AH lvl 8."""
    ah = (5 if nivel >= 5 else 0) + (5 if nivel >= 8 else 0)
    return ah

def efeito_foco_absoluto(nivel):
    """Foco Absoluto: +2-20 AD ou +3-33 AP acima de 70% HP."""
    ad = 1.8 + (18.11 * (nivel - 1) / 17)
    ap = 3 + (30.18 * (nivel - 1) / 17)
    return {'ad': ad, 'ap': ap}

def efeito_chamuscar(nivel):
    """Chamuscado: 20-42 magic damage após 1s."""
    return 20 + (22.35 * (nivel - 1) / 17)

def efeito_caminhar_aguas(nivel):
    """Caminhar Sobre as Águas: No rio +10 MS, +8-19 AD ou +13-32 AP."""
    ad = 7.8 + (11.4 * (nivel - 1) / 17)
    ap = 13 + (19 * (nivel - 1) / 17)
    return {'ms': 10, 'ad': ad, 'ap': ap}

def efeito_tempestade_crescente(minutos=0):
    """Tempestade Crescente: AD/AP a cada 10min."""
    tier = min(minutos // 10, 7)
    ad = [0, 4.8, 14.4, 28.8, 48, 72, 100.8, 134.4][tier]
    ap = [0, 8, 24, 48, 80, 120, 168, 224][tier]
    return {'ad': ad, 'ap': ap}

# --- DETERMINAÇÃO ---

def efeito_aperto_mortos(hp_max, melee=True):
    """Aperto: Dano + Cura + HP perm (por stack consumido)."""
    dano = hp_max * (0.035 if melee else 0.014)
    cura = hp_max * (0.013 if melee else 0.0052)
    hp_perm = 5 if melee else 2
    return {'dano': dano, 'cura': cura, 'hp_perm': hp_perm}

def efeito_pos_choque(nivel, bonus_armor=0, bonus_mr=0, bonus_hp=0):
    """Pós-choque: +Armor/MR ao dar CC + dano em área."""
    cap = 80 + (70 * (nivel - 1) / 17)
    armor = min(45 + bonus_armor * 0.75, cap)
    mr = min(45 + bonus_mr * 0.75, cap)
    dano = (25 + (95 * (nivel - 1) / 17)) + (bonus_hp * 0.08)
    return {'armor': armor, 'mr': mr, 'dano': dano}

def efeito_guardiao(nivel, ap=0, bonus_hp=0):
    """Guardião: Shield em você e aliado (dobrado no simulador)."""
    shield = (40 + (122.94 * (nivel - 1) / 17)) + (ap * 0.20) + (bonus_hp * 0.06)
    return shield * 2

def efeito_fonte_vida(nivel, melee=True):
    """Fonte da Vida: Cura ao dar CC."""
    return (10 if melee else 7) + ((44.71 if melee else 31.29) * (nivel - 1) / 17)

def efeito_golpe_escudo(nivel, bonus_hp=0, shield=0):
    """Golpe de Escudo: Dano ao ganhar shield."""
    dano = (5 + (27.94 * (nivel - 1) / 17)) + (bonus_hp * 0.025) + (shield * 0.15)
    return dano

def efeito_condicionamento(minutos=12):
    """Condicionamento: +8 armor/MR + 3% após 12min."""
    ativo = minutos >= 12
    return {'armor': 8 if ativo else 0, 'mr': 8 if ativo else 0}

def efeito_segundo_ar(missing_hp):
    """Segundo Ar: 4% missing HP em 10s."""
    return missing_hp * 0.04

def efeito_osso_revestido(nivel):
    """Osso Revestido: Bloqueia 30-64 dano (3 hits)."""
    return 30 + (33.53 * (nivel - 1) / 17)

def efeito_crescimento(stacks=0):
    """Crescimento Excessivo: +3 HP/stack, +3.5% HP total com 15 stacks."""
    return {'hp': stacks * 3, 'percent': 0.035 if stacks >= 15 else 0}

def efeito_revitalizar():
    """Revitalizar: +5% Heal/Shield, +10% abaixo de 40% HP."""
    return {'heal_shield': 0.05, 'bonus_40': 0.10}

def efeito_inabalavel():
    """Inabalável: +10 armor/MR com CC."""
    return {'armor': 10, 'mr': 10}

# --- INSPIRAÇÃO ---

def efeito_primeiro_ataque(nivel):
    """Primeiro Ataque: +7% true damage, ouro = 50%/35% do dano."""
    cd = 25 - (10 * (nivel - 1) / 17)
    return {'dano_true': 0.07, 'cd': cd}

def efeito_tonico_triplo(nivel=9):
    """Tônico Triplo: Level 9+ ganha +1 ponto de habilidade."""
    return 1 if nivel >= 9 else 0

def efeito_entrega_biscoitos(minutos=0):
    """Entrega de Biscoitos: 3 biscoitos (2, 4, 6 min) = +90 HP máx."""
    biscoitos = min(minutos // 2, 3)
    return biscoitos * 30

def efeito_quebra_galho(stacks=0):
    """Quebra-Galho (Jack of All Trades): +1 AH/stack, +AD/AP em 5 e 10."""
    ah = stacks
    ad = 6 if stacks >= 5 else 0
    ap = 10 if stacks >= 5 else 0
    if stacks >= 10:
        ad += 9
        ap += 15
    return {'ah': ah, 'ad': ad, 'ap': ap}


# --- FUNÇÕES DE EVENTO (Ativas/Hooks) ---
# ============================================
# RUNAS SEM EFEITO NO DPS (hook vazio)
# ============================================

def runa_sexto_sentido(estado, tempo_atual, tipo_evento, contexto):
    """Sexto Sentido: revela inimigos próximos. Não afeta DPS."""
    return estado

def runa_lembrancas_aterrorizantes(estado, tempo_atual, tipo_evento, contexto):
    """Lembranças Aterrorizantes: ganha ouro/visão. Não afeta DPS."""
    return estado

def runa_sentinela_profunda(estado, tempo_atual, tipo_evento, contexto):
    """Sentinela Profunda: visão. Não afeta DPS."""
    return estado

def runa_manto_de_nimbus(estado, tempo_atual, tipo_evento, contexto):
    """Manto de Nimbus: MS + shield. Não afeta DPS."""
    return estado

def runa_celeridade(estado, tempo_atual, tipo_evento, contexto):
    """Celeridade: MS. Não afeta DPS."""
    return estado

def runa_demolir(estado, tempo_atual, tipo_evento, contexto):
    """Demolir: dano em torres. Não afeta DPS em campeões."""
    return estado

def runa_ventos_revigorantes(estado, tempo_atual, tipo_evento, contexto):
    """Ventos Revigorantes: cura. Não afeta DPS."""
    return estado

def runa_primoramento_glacial(estado, tempo_atual, tipo_evento, contexto):
    """Primoramento Glacial: CC em área. Não afeta DPS."""
    return estado

def runa_livro_feiticos_deslacrado(estado, tempo_atual, tipo_evento, contexto):
    """Livro de Feitiços Deslacrado: troca de feitiços. Não afeta DPS."""
    return estado

def runa_flashtracao_hextec(estado, tempo_atual, tipo_evento, contexto):
    """Flashtração Hextec: Flash + item ativo. Não afeta DPS."""
    return estado

def runa_calcados_magicos(estado, tempo_atual, tipo_evento, contexto):
    """Calçados Mágicos: botas grátis. Não afeta DPS direto."""
    return estado

def runa_cashback(estado, tempo_atual, tipo_evento, contexto):
    """Cashback: ouro. Não afeta DPS."""
    return estado

def runa_time_warp_tonico(estado, tempo_atual, tipo_evento, contexto):
    """Time Warp Tônico: poção. Não afeta DPS."""
    return estado

def runa_velocidade_aproximacao(estado, tempo_atual, tipo_evento, contexto):
    """Velocidade de Aproximação: MS. Não afeta DPS."""
    return estado

def runa_perspicacia_cosmica(estado, tempo_atual, tipo_evento, contexto):
    """Perspicácia Cósmica: Summoner Haste. Não afeta DPS."""
    return estado

def runa_pta(estado, tempo_atual, tipo_evento, contexto):
    """PTA: 3 AAs no mesmo alvo → ativa (dano de impacto + 8% dano_bonus).
    Stacks expiram em 4s sem AA. Buff expira em 5s sem AA em campeão.
    Skills resetam stacks. CD do proc: 6s."""
    if 'stacks' not in estado:
        estado['stacks'] = 0
    if 'ativo' not in estado:
        estado['ativo'] = False
    if 'dano_bonus' not in estado:
        estado['dano_bonus'] = 0.0
    if 'dano' not in estado:
        estado['dano'] = 0.0
    if 'dano_tipo' not in estado:
        estado['dano_tipo'] = None
    if 'tempo_ultimo_aa' not in estado:
        estado['tempo_ultimo_aa'] = -999
    if 'tempo_ultimo_proc' not in estado:
        estado['tempo_ultimo_proc'] = -999

    # Skill reseta stacks (não são AAs)
    if tipo_evento in ('habilidade', 'habilidade_sem_dano'):
        estado['stacks'] = 0
        return estado

    # Expiração dos stacks (4s sem AA)
    if estado['stacks'] > 0 and tempo_atual - estado['tempo_ultimo_aa'] >= 4.0:
        estado['stacks'] = 0

    # Expiração do buff (5s sem AA em campeão)
    if estado['ativo'] and tempo_atual - estado['tempo_ultimo_aa'] >= 5.0:
        estado['ativo'] = False
        estado['dano_bonus'] = 0.0

    if tipo_evento == 'aa':
        estado['tempo_ultimo_aa'] = tempo_atual

        if not estado['ativo']:
            estado['stacks'] = min(estado['stacks'] + 1, 3)
            if estado['stacks'] >= 3:
                # Proc SÓ se o CD de 6s passou
                if tempo_atual - estado['tempo_ultimo_proc'] >= 6.0:
                    estado['dano_bonus'] = 0.08
                    estado['dano'] = 40 + (120 * (contexto.get('nivel', 11) - 1) / 17)
                    estado['dano_tipo'] = tipo_dano_adaptativo(contexto)
                    estado['tempo_ultimo_proc'] = tempo_atual
                estado['ativo'] = True
                estado['stacks'] = 0

    return estado


def runa_ritmo_fatal(estado, tempo_atual, tipo_evento, contexto):
    """Ritmo Fatal: 6 AAs → AS + dano bolt (dano adaptativo)."""
    if 'stacks' not in estado:
        estado['stacks'] = 0
    if 'ativo' not in estado:
        estado['ativo'] = False
    if 'as_bonus' not in estado:
        estado['as_bonus'] = 0.0
    if 'dano' not in estado:
        estado['dano'] = 0.0
    if 'dano_tipo' not in estado:
        estado['dano_tipo'] = None
    
    if tipo_evento == 'aa':
        if not estado['ativo']:
            estado['stacks'] = min(estado['stacks'] + 1, 6)
            if estado['stacks'] >= 6:
                estado['ativo'] = True
                melee = contexto.get('melee', False)
                nivel = contexto.get('nivel', 11)
                estado['as_bonus'] = 0.36 if melee else 0.288
                as_bonus_total = contexto.get('as_bonus_total', 0.0)
                dano_bolt_base = (9 if melee else 6) + ((32.47 - 9 if melee else 21.66 - 6) * (nivel - 1) / 17)
                estado['dano'] = dano_bolt_base * (1 + as_bonus_total)
                estado['dano_tipo'] = tipo_dano_adaptativo(contexto)  # ← ADAPTATIVO
    
    return estado


def runa_agilidade_pes(estado, tempo_atual, tipo_evento, contexto):
    """Agilidade nos Pés: usa o contador COMPARTILHADO de Energizado do EstadoRunas.
    O efeito (cura + MS) é aplicado em _processar_energizado quando o AA dispara com 100.
    Este hook fica vazio (só mantém o estado)."""
    return estado


def runa_conquistador(estado, tempo_atual, tipo_evento, contexto):
    """Conquistador: hab (2) + AA (1 ranged / 2 melee) → até 12 stacks.
    Cada stack dá AD adaptativo OU AP adaptativo (o maior).
    Stacks duram 5s (renovados a cada hit).
    Cura 8% melee / 5% ranged do dano pós-mitigação em campeões."""
    if 'stacks' not in estado:
        estado['stacks'] = 0
    if 'ad_bonus' not in estado:
        estado['ad_bonus'] = 0.0
    if 'ap_bonus' not in estado:
        estado['ap_bonus'] = 0.0
    if 'cura' not in estado:
        estado['cura'] = 0.0
    if 'tempo_ultimo_hit' not in estado:
        estado['tempo_ultimo_hit'] = -999

    melee = contexto.get('melee', False)
    nivel = contexto.get('nivel', 11)

    # Expiração dos stacks (5s sem hit)
    if estado['stacks'] > 0 and tempo_atual - estado['tempo_ultimo_hit'] >= 5.0:
        estado['stacks'] = 0

    if tipo_evento == 'aa':
        estado['stacks'] = min(estado['stacks'] + (2 if melee else 1), 12)
        estado['tempo_ultimo_hit'] = tempo_atual
    elif tipo_evento == 'habilidade':
        estado['stacks'] = min(estado['stacks'] + 2, 12)
        estado['tempo_ultimo_hit'] = tempo_atual
    elif tipo_evento == 'dano_campeao':
        # Cura do Conquistador (8% melee / 5% ranged do dano pós-mitigação)
        dano_recente = contexto.get('dano_recente', 0)
        if dano_recente > 0:
            cura_pct = 0.08 if melee else 0.05
            estado['cura'] += dano_recente * cura_pct
        return estado
    else:
        return estado

    # Adaptativo: AD ou AP (o maior, baseado no AD/AP do campeão)
    ad_por_stack = 1.08 + (1.48 * (nivel - 1) / 17)  # 1.08 a 2.56
    ap_por_stack = 1.8 + (2.46 * (nivel - 1) / 17)   # 1.8 a 4.26

    ad_total = ad_por_stack * estado['stacks']
    ap_total = ap_por_stack * estado['stacks']

    ad_campeao = contexto.get('ad_total', 0)
    ap_campeao = contexto.get('ap_total', 0)

    # Escolha adaptativa: o maior entre AD e AP do campeão
    if ap_campeao > ad_campeao:
        estado['ad_bonus'] = 0.0
        estado['ap_bonus'] = ap_total
    elif ad_campeao > ap_campeao:
        estado['ad_bonus'] = ad_total
        estado['ap_bonus'] = 0.0
    else:
        # Empate: depende do tipo adaptativo do campeão
        # (aproximação: se o campeão tem mais AD base, é físico; senão, mágico)
        ad_base = contexto.get('ad_base', 0)
        ap_base = contexto.get('ap_base', 0)
        if ad_base >= ap_base:
            estado['ad_bonus'] = ad_total
            estado['ap_bonus'] = 0.0
        else:
            estado['ad_bonus'] = 0.0
            estado['ap_bonus'] = ap_total

    return estado
    
    # Adaptativo: AD ou AP (o maior)
    # AD por stack: 1.08 + (1.48 * (nivel - 1) / 17)
    # AP por stack: 1.8 + (2.46 * (nivel - 1) / 17)
    ad_por_stack = 1.08 + (1.48 * (nivel - 1) / 17)
    ap_por_stack = 1.8 + (2.46 * (nivel - 1) / 17)
    
    ad_total = ad_por_stack * estado['stacks']
    ap_total = ap_por_stack * estado['stacks']
    
    # Adaptativo: escolhe o maior (baseado no AD/AP total do campeão)
    # (aproximação: se o campeão tem mais AP que AD, dá AP; senão, AD)
    ad_campeao = contexto.get('ad_total', 0)
    ap_campeao = contexto.get('ap_total', 0)
    
    if ap_campeao > ad_campeao:
        estado['ad_bonus'] = 0.0
        estado['ap_bonus'] = ap_total
    else:
        estado['ad_bonus'] = ad_total
        estado['ap_bonus'] = 0.0
    
    return estado
    
    ad_por_stack = (1.08 + (1.48 * (nivel - 1) / 17)) * 0.6
    ap_por_stack = 1.08 + (1.48 * (nivel - 1) / 17)
    estado['ad_bonus'] = ad_por_stack * estado['stacks']
    estado['ap_bonus'] = ap_por_stack * estado['stacks']
    
    return estado


def runa_triunfo(estado, tempo_atual, tipo_evento, contexto):
    """Triunfo: abate → cura (2.5% HP máx + 5% HP perdido) + 300g."""
    if 'cura' not in estado:
        estado['cura'] = 0.0
    if 'ouro_total' not in estado:
        estado['ouro_total'] = 0.0
    if 'abates' not in estado:
        estado['abates'] = 0
    
    if tipo_evento == 'abate' and contexto.get('abate', False):
        hp_max = contexto.get('hp_max_campeao', 1000)
        hp_atual = contexto.get('hp_atual_campeao', 1000)
        cura = (hp_max * 0.025) + ((hp_max - hp_atual) * 0.05)
        estado['cura'] += cura
        estado['ouro_total'] += 300
        estado['abates'] += 1
    
    return estado


def runa_presenca_espirito(estado, tempo_atual, tipo_evento, contexto):
    """Presença: CD 8s, dano em campeão → mana. Abate → restaura."""
    if 'mana_total' not in estado:
        estado['mana_total'] = 0.0
    if 'tempo_ultimo_proc' not in estado:
        estado['tempo_ultimo_proc'] = -999
    if 'abates' not in estado:
        estado['abates'] = 0
    
    melee = contexto.get('melee', False)
    nivel = contexto.get('nivel', 11)
    
    if tipo_evento in ('dano_campeao', 'dano') and tempo_atual - estado['tempo_ultimo_proc'] >= 8.0:
        mana = (6 if melee else 4.8) + ((50 if melee else 40) * (nivel - 1) / 17)
        estado['mana_total'] += mana
        estado['tempo_ultimo_proc'] = tempo_atual
    elif tipo_evento == 'abate' and contexto.get('abate', False):
        estado['mana_total'] += 20
        estado['abates'] += 1
    
    return estado


def runa_lenda_espontaneidade(estado, tempo_atual, tipo_evento, contexto):
    """Lenda: Espontaneidade - Stacks baseados em tempo de partida."""
    if 'stacks' not in estado:
        estado['stacks'] = 0
    if 'as_bonus' not in estado:
        estado['as_bonus'] = 0.03
    
    if tipo_evento == 'tempo':
        tempo_min = contexto.get('tempo_partida_min', 0)
        farm = contexto.get('farm_por_min', 6.5)
        pontos = tempo_min * farm * 4
        stacks = min(int(pontos / 100), 10)
        estado['stacks'] = stacks
        estado['as_bonus'] = efeito_lenda_espontaneidade(stacks)
    
    return estado


def runa_lenda_aceleracao(estado, tempo_atual, tipo_evento, contexto):
    """Lenda: Aceleração - Stacks baseados em tempo de partida."""
    if 'stacks' not in estado:
        estado['stacks'] = 0
    if 'ah_basico' not in estado:
        estado['ah_basico'] = 0.0
    
    if tipo_evento == 'tempo':
        tempo_min = contexto.get('tempo_partida_min', 0)
        farm = contexto.get('farm_por_min', 6.5)
        pontos = tempo_min * farm * 4
        stacks = min(int(pontos / 100), 10)
        estado['stacks'] = stacks
        estado['ah_basico'] = efeito_lenda_aceleracao(stacks)
    
    return estado


def runa_lenda_linhagem(estado, tempo_atual, tipo_evento, contexto):
    """Lenda: Linhagem - Stacks baseados em tempo de partida."""
    if 'stacks' not in estado:
        estado['stacks'] = 0
    if 'lifesteal' not in estado:
        estado['lifesteal'] = 0.0
    if 'hp' not in estado:
        estado['hp'] = 0
    
    if tipo_evento == 'tempo':
        tempo_min = contexto.get('tempo_partida_min', 0)
        farm = contexto.get('farm_por_min', 6.5)
        pontos = tempo_min * farm * 4
        stacks = min(int(pontos / 100), 15)
        res = efeito_lenda_linhagem(stacks)
        estado['stacks'] = stacks
        estado['lifesteal'] = res['lifesteal']
        estado['hp'] = res['hp']
    
    return estado


def runa_golpe_misericordia(estado, tempo_atual, tipo_evento, contexto):
    """Golpe de Misericórdia: +8% vs alvo < 40% HP."""
    if 'dano_bonus' not in estado:
        estado['dano_bonus'] = 0.0
    
    if tipo_evento in ('aa', 'habilidade', 'dano_campeao', 'dano'):
        hp_atual = contexto.get('hp_atual_alvo', 3000)
        hp_max = contexto.get('hp_max_alvo', 3000)
        estado['dano_bonus'] = efeito_golpe_misericordia() if hp_atual < hp_max * 0.4 else 0.0
    
    return estado


def runa_dilacerar(estado, tempo_atual, tipo_evento, contexto):
    """Dilacerar: +8% vs alvo > 60% HP."""
    if 'dano_bonus' not in estado:
        estado['dano_bonus'] = 0.0
    
    if tipo_evento in ('aa', 'habilidade', 'dano_campeao', 'dano'):
        hp_atual = contexto.get('hp_atual_alvo', 3000)
        hp_max = contexto.get('hp_max_alvo', 3000)
        estado['dano_bonus'] = efeito_dilacerar() if hp_atual > hp_max * 0.6 else 0.0
    
    return estado


def runa_ate_a_morte(estado, tempo_atual, tipo_evento, contexto):
    """Até a Morte: +5-11% dano quando campeão HP baixo."""
    if 'dano_bonus' not in estado:
        estado['dano_bonus'] = 0.0
    
    if tipo_evento == 'dano':
        hp_atual = contexto.get('hp_atual_campeao', 1000)
        hp_max = contexto.get('hp_max_campeao', 1000)
        hp_percent = hp_atual / hp_max if hp_max > 0 else 1.0
        estado['dano_bonus'] = efeito_ate_a_morte(hp_percent)
    
    return estado


def runa_absorcao_vital(estado, tempo_atual, tipo_evento, contexto):
    """Absorção Vital: cura por kill (1-27)."""
    if 'cura' not in estado:
        estado['cura'] = 0.0
    
    if tipo_evento == 'abate' and contexto.get('abate', False):
        nivel = contexto.get('nivel', 11)
        estado['cura'] += efeito_absorcao_vital(nivel)
    
    return estado
# ============================================
# MAPA DE RUNAS DA PRECISÃO (para o Módulo de Runas)
# ============================================

RUNAS_PRECISAO = {
    'pta': runa_pta,
    'ritmo_fatal': runa_ritmo_fatal,
    'agilidade_pes': runa_agilidade_pes,
    'conquistador': runa_conquistador,
    'triunfo': runa_triunfo,
    'presenca_espirito': runa_presenca_espirito,
    'lenda_espontaneidade': runa_lenda_espontaneidade,
    'lenda_aceleracao': runa_lenda_aceleracao,
    'lenda_linhagem': runa_lenda_linhagem,
    'golpe_misericordia': runa_golpe_misericordia,
    'dilacerar': runa_dilacerar,
    'ate_a_morte': runa_ate_a_morte,
    'absorcao_vital': runa_absorcao_vital,
}

# ============================================
# DOMINAÇÃO (Domination) - COMPLETO
# ============================================

# --- FUNÇÕES DE EVENTO (Ativas/Hooks) ---

def runa_eletrocutar(estado, tempo_atual, tipo_evento, contexto):
    """Eletrocutar: 3 hits em instâncias diferentes em até 3s.
    Dano variável: compara a contribuição de AD (10%) vs AP (5%).
    Empate → mágico (default)."""
    if 'hits' not in estado:
        estado['hits'] = 0
    if 'tempo_primeiro_hit' not in estado:
        estado['tempo_primeiro_hit'] = -999
    if 'cd_restante' not in estado:
        estado['cd_restante'] = 0.0
    if 'dano' not in estado:
        estado['dano'] = 0.0
    if 'dano_tipo' not in estado:
        estado['dano_tipo'] = None
    if 'tempo_anterior' not in estado:
        estado['tempo_anterior'] = tempo_atual

    if estado['cd_restante'] > 0:
        estado['cd_restante'] = max(0, estado['cd_restante'] - (tempo_atual - estado['tempo_anterior']))

    conta_hit = False
    if tipo_evento in ('aa', 'habilidade'):
        conta_hit = True
    elif tipo_evento == 'habilidade_sem_dano' and contexto.get('atinge_alvo', False):
        conta_hit = True

    if conta_hit and estado['cd_restante'] <= 0:
        if tempo_atual - estado['tempo_primeiro_hit'] > 3.0:
            estado['hits'] = 0
            estado['tempo_primeiro_hit'] = tempo_atual

        estado['hits'] += 1

        if estado['hits'] >= 3:
            nivel = contexto.get('nivel', 11)
            bonus_ad = contexto.get('ad_bonus', 0)
            ap = contexto.get('ap_total', 0)
            estado['dano'] = efeito_eletrocutar(nivel, bonus_ad, ap)
            # Variável: AD (10%) vs AP (5%)
            estado['dano_tipo'] = tipo_dano_por_ratio(contexto, 0.10, 0.05)
            estado['hits'] = 0
            estado['tempo_primeiro_hit'] = -999
            estado['cd_restante'] = 20.0

    estado['tempo_anterior'] = tempo_atual
    return estado

def runa_colheita_sombria(estado, tempo_atual, tipo_evento, contexto):
    """Colheita Sombria: alvo < 50% HP → dano adaptativo (baseado em almas)."""
    if 'almas' not in estado:
        estado['almas'] = 0
    if 'cd_restante' not in estado:
        estado['cd_restante'] = 0.0
    if 'dano' not in estado:
        estado['dano'] = 0.0
    if 'dano_tipo' not in estado:
        estado['dano_tipo'] = None
    if 'tempo_anterior' not in estado:
        estado['tempo_anterior'] = tempo_atual
    
    if estado['cd_restante'] > 0:
        estado['cd_restante'] = max(0, estado['cd_restante'] - (tempo_atual - estado['tempo_anterior']))
    
    if tipo_evento in ('dano_campeao', 'dano') and estado['cd_restante'] <= 0:
        hp_atual = contexto.get('hp_atual_alvo', 3000)
        hp_max = contexto.get('hp_max_alvo', 3000)
        
        if hp_atual < hp_max * 0.5:
            estado['almas'] += 1
            bonus_ad = contexto.get('ad_bonus', 0)
            ap = contexto.get('ap_total', 0)
            estado['dano'] = efeito_colheita_sombria(estado['almas'], bonus_ad, ap)
            estado['dano_tipo'] = tipo_dano_adaptativo(contexto)  # ← ADAPTATIVO
            estado['cd_restante'] = 90.0
    
    estado['tempo_anterior'] = tempo_atual
    return estado

def runa_chuva_laminas(estado, tempo_atual, tipo_evento, contexto):
    """Chuva de Lâminas: 1º AA → +AS e dano on-hit por 3 AAs. CD 10s."""
    if 'ativo' not in estado:
        estado['ativo'] = False
    if 'aas_restantes' not in estado:
        estado['aas_restantes'] = 0
    if 'cd_restante' not in estado:
        estado['cd_restante'] = 0.0
    if 'tempo_ativacao' not in estado:
        estado['tempo_ativacao'] = -999
    if 'as_bonus' not in estado:
        estado['as_bonus'] = 0.0
    if 'dano' not in estado:
        estado['dano'] = 0.0
    if 'tempo_anterior' not in estado:
        estado['tempo_anterior'] = tempo_atual
    
    if estado['cd_restante'] > 0:
        estado['cd_restante'] = max(0, estado['cd_restante'] - (tempo_atual - estado['tempo_anterior']))
    
    if tipo_evento == 'aa':
        if estado['ativo'] and (tempo_atual - estado['tempo_ativacao'] <= 3.0) and estado['aas_restantes'] > 0:
            nivel = contexto.get('nivel', 11)
            bonus_ad = contexto.get('ad_bonus', 0)
            ap = contexto.get('ap_total', 0)
            melee = contexto.get('melee', False)
            res = efeito_chuva_laminas(nivel, bonus_ad, ap, melee)
            estado['dano'] = res['dano']
            estado['aas_restantes'] -= 1
            if estado['aas_restantes'] == 0:
                estado['ativo'] = False
        elif estado['ativo'] and (tempo_atual - estado['tempo_ativacao'] > 3.0):
            estado['ativo'] = False
        elif not estado['ativo'] and estado['cd_restante'] <= 0:
            nivel = contexto.get('nivel', 11)
            bonus_ad = contexto.get('ad_bonus', 0)
            ap = contexto.get('ap_total', 0)
            melee = contexto.get('melee', False)
            res = efeito_chuva_laminas(nivel, bonus_ad, ap, melee)
            estado['ativo'] = True
            estado['aas_restantes'] = 3
            estado['tempo_ativacao'] = tempo_atual
            estado['as_bonus'] = res['as_bonus']
            estado['dano'] = res['dano']
            estado['cd_restante'] = 10.0
    
    estado['tempo_anterior'] = tempo_atual
    return estado

def runa_golpe_desleal(estado, tempo_atual, tipo_evento, contexto):
    """Golpe Desleal: CC no inimigo → dano verdadeiro. CD 4s."""
    if 'cd_restante' not in estado:
        estado['cd_restante'] = 0.0
    if 'dano' not in estado:
        estado['dano'] = 0.0
    if 'tempo_anterior' not in estado:
        estado['tempo_anterior'] = tempo_atual
    
    if estado['cd_restante'] > 0:
        estado['cd_restante'] = max(0, estado['cd_restante'] - (tempo_atual - estado['tempo_anterior']))
    
    if tipo_evento == 'cc' and estado['cd_restante'] <= 0:
        nivel = contexto.get('nivel', 11)
        estado['dano'] = efeito_golpe_desleal(nivel)
        estado['cd_restante'] = 4.0
    
    estado['tempo_anterior'] = tempo_atual
    return estado

def runa_gosto_sangue(estado, tempo_atual, tipo_evento, contexto):
    """Gosto de Sangue: dano em campeão → cura. CD 20s."""
    if 'cura' not in estado:
        estado['cura'] = 0.0
    if 'cd_restante' not in estado:
        estado['cd_restante'] = 0.0
    if 'tempo_anterior' not in estado:
        estado['tempo_anterior'] = tempo_atual
    
    if estado['cd_restante'] > 0:
        estado['cd_restante'] = max(0, estado['cd_restante'] - (tempo_atual - estado['tempo_anterior']))
    
    if tipo_evento in ('dano_campeao', 'dano') and estado['cd_restante'] <= 0:
        nivel = contexto.get('nivel', 11)
        bonus_ad = contexto.get('ad_bonus', 0)
        ap = contexto.get('ap_total', 0)
        estado['cura'] = efeito_gosto_sangue(nivel, bonus_ad, ap)
        estado['cd_restante'] = 20.0
    
    estado['tempo_anterior'] = tempo_atual
    return estado

def runa_impacto_repentino(estado, tempo_atual, tipo_evento, contexto):
    """Impacto Repentino: dash/teleporte → dano verdadeiro. CD 10s."""
    if 'cd_restante' not in estado:
        estado['cd_restante'] = 0.0
    if 'dano' not in estado:
        estado['dano'] = 0.0
    if 'tempo_anterior' not in estado:
        estado['tempo_anterior'] = tempo_atual
    
    if estado['cd_restante'] > 0:
        estado['cd_restante'] = max(0, estado['cd_restante'] - (tempo_atual - estado['tempo_anterior']))
    
    if tipo_evento == 'dash' and estado['cd_restante'] <= 0:
        nivel = contexto.get('nivel', 11)
        estado['dano'] = efeito_impacto_repentino(nivel)
        estado['cd_restante'] = 10.0
    
    estado['tempo_anterior'] = tempo_atual
    return estado

def runa_cacador_tesouros(estado, tempo_atual, tipo_evento, contexto):
    """Caçador de Tesouros: abate → ouro."""
    if 'stacks' not in estado:
        estado['stacks'] = 0
    if 'ouro_total' not in estado:
        estado['ouro_total'] = 0.0
    
    if tipo_evento == 'abate' and contexto.get('abate', False):
        if estado['stacks'] < 5:
            estado['stacks'] += 1
            estado['ouro_total'] += efeito_cacador_tesouros(estado['stacks'])
    
    return estado

def runa_cacador_incansavel(estado, tempo_atual, tipo_evento, contexto):
    """Caçador Incansável: abate → +MS."""
    if 'stacks' not in estado:
        estado['stacks'] = 0
    if 'ms' not in estado:
        estado['ms'] = 0.0
    
    if tipo_evento == 'abate' and contexto.get('abate', False):
        if estado['stacks'] < 5:
            estado['stacks'] += 1
            estado['ms'] = efeito_cacador_incansavel(estado['stacks'])
    
    return estado

def runa_cacador_supremo(estado, tempo_atual, tipo_evento, contexto):
    """Caçador Supremo: abate → ultimate haste."""
    if 'stacks' not in estado:
        estado['stacks'] = 0
    if 'ult_haste' not in estado:
        estado['ult_haste'] = 0
    
    if tipo_evento == 'abate' and contexto.get('abate', False):
        if estado['stacks'] < 5:
            estado['stacks'] += 1
            estado['ult_haste'] = efeito_cacador_supremo(estado['stacks'])
    
    return estado

# ============================================
# MAPA DE RUNAS DA DOMINAÇÃO
# ============================================

RUNAS_DOMINACAO = {
    'eletrocutar': runa_eletrocutar,
    'colheita_sombria': runa_colheita_sombria,
    'chuva_laminas': runa_chuva_laminas,
    'golpe_desleal': runa_golpe_desleal,
    'gosto_sangue': runa_gosto_sangue,
    'impacto_repentino': runa_impacto_repentino,
    'sexto_sentido': runa_sexto_sentido,  # ← NOVO
    'lembrancas_aterrorizantes': runa_lembrancas_aterrorizantes,  # ← NOVO
    'sentinela_profunda': runa_sentinela_profunda,  # ← NOVO
    'cacador_tesouros': runa_cacador_tesouros,
    'caca_incansavel': runa_cacador_incansavel,  # ← ALIAS
    'caca_suprema': runa_cacador_supremo,  # ← ALIAS
}

# ============================================
# FEITIÇARIA (Sorcery) - COMPLETO
# ============================================

# --- FUNÇÕES DE EVENTO (Ativas/Hooks) ---

def runa_aery(estado, tempo_atual, tipo_evento, contexto):
    """Aery: AA ou habilidade em campeão → dano/shield (dano adaptativo).
    Tempo de retorno = 2.0s de aplicação + tempo de viagem:
      - Melee: 0.2s de viagem → total 2.2s
      - Ranged: 2.0s de viagem → total 4.0s
    """
    if 'disponivel' not in estado:
        estado['disponivel'] = True
    if 'tempo_retorno' not in estado:
        estado['tempo_retorno'] = 0.0
    if 'dano' not in estado:
        estado['dano'] = 0.0
    if 'dano_tipo' not in estado:
        estado['dano_tipo'] = None
    if 'shield' not in estado:
        estado['shield'] = 0.0

    if not estado['disponivel'] and tempo_atual >= estado['tempo_retorno']:
        estado['disponivel'] = True

    if tipo_evento in ('aa', 'habilidade') and estado['disponivel']:
        nivel = contexto.get('nivel', 11)
        bonus_ad = contexto.get('ad_bonus', 0)
        ap = contexto.get('ap_total', 0)
        res = efeito_aery(nivel, bonus_ad, ap)
        estado['dano'] = res['dano']
        estado['dano_tipo'] = tipo_dano_adaptativo(contexto)
        estado['shield'] = res['shield']

        melee = contexto.get('melee', False)
        tempo_aplicacao = 2.0
        tempo_viagem = 0.2 if melee else 2.0
        tempo_total = tempo_aplicacao + tempo_viagem

        estado['disponivel'] = False
        estado['tempo_retorno'] = tempo_atual + tempo_total

    return estado


def runa_cometa(estado, tempo_atual, tipo_evento, contexto):
    """Cometa: acerta habilidade em campeão → cometa (dano).
    Dano variável: compara a contribuição de AD (20%) vs AP (10%).
    Empate → mágico (default).
    CD: 20 - (13.41 * (nível - 1) / 17)."""
    if 'cd_restante' not in estado:
        estado['cd_restante'] = 0.0
    if 'dano' not in estado:
        estado['dano'] = 0.0
    if 'dano_tipo' not in estado:
        estado['dano_tipo'] = None
    if 'tempo_anterior' not in estado:
        estado['tempo_anterior'] = tempo_atual

    nivel = contexto.get('nivel', 11)
    cd_max = 20 - (13.41 * (nivel - 1) / 17)

    if estado['cd_restante'] > 0:
        estado['cd_restante'] = max(0, estado['cd_restante'] - (tempo_atual - estado['tempo_anterior']))

    if tipo_evento == 'habilidade' and estado['cd_restante'] <= 0:
        bonus_ad = contexto.get('ad_bonus', 0)
        ap = contexto.get('ap_total', 0)
        estado['dano'] = efeito_cometa_arcano(nivel, bonus_ad, ap, range=300)
        # Variável: AD (20%) vs AP (10%)
        estado['dano_tipo'] = tipo_dano_por_ratio(contexto, 0.20, 0.10)
        estado['cd_restante'] = cd_max

    estado['tempo_anterior'] = tempo_atual
    return estado


def runa_toque_igneo(estado, tempo_atual, tipo_evento, contexto):
    """Toque Ígneo: Dano de habilidade queima (dano mágico ao longo do tempo)."""
    if 'burn_restante' not in estado:
        estado['burn_restante'] = 0.0
    if 'tempo_ultimo_tick' not in estado:
        estado['tempo_ultimo_tick'] = 0.0
    if 'dano' not in estado:
        estado['dano'] = 0.0
    
    # Atualiza burn
    if estado['burn_restante'] > 0:
        if tempo_atual - estado['tempo_ultimo_tick'] >= 0.5:
            estado['tempo_ultimo_tick'] = tempo_atual
            estado['burn_restante'] -= 0.5
            nivel = contexto.get('nivel', 11)
            bonus_ad = contexto.get('ad_bonus', 0)
            ap = contexto.get('ap_total', 0)
            estado['dano'] += efeito_toque_igneo(nivel, bonus_ad, ap)
    
    if tipo_evento == 'habilidade':
        estado['burn_restante'] = 4.0
        estado['tempo_ultimo_tick'] = tempo_atual
    
    return estado


def runa_axiom_arcanist(estado, tempo_atual, tipo_evento, contexto):
    """Axiom Arcanist: Ult +8% dano."""
    if 'ult_bonus' not in estado:
        estado['ult_bonus'] = 0.08
    
    return estado


def runa_manaflow_band(estado, tempo_atual, tipo_evento, contexto):
    """Manaflow Band: Acerta habilidade → +25 mana (com CD)."""
    if 'mana_total' not in estado:
        estado['mana_total'] = 0.0
    if 'cd_restante' not in estado:
        estado['cd_restante'] = 0.0
    if 'stacks' not in estado:
        estado['stacks'] = 0
    if 'tempo_anterior' not in estado:
        estado['tempo_anterior'] = tempo_atual
    
    if estado['cd_restante'] > 0:
        estado['cd_restante'] = max(0, estado['cd_restante'] - (tempo_atual - estado['tempo_anterior']))
    
    if tipo_evento == 'habilidade' and estado['cd_restante'] <= 0:
        if estado['stacks'] < 10:
            estado['stacks'] += 1
            estado['mana_total'] += 25
            estado['cd_restante'] = 15.0
    
    estado['tempo_anterior'] = tempo_atual
    return estado


def runa_transcendencia(estado, tempo_atual, tipo_evento, contexto):
    """Transcendência: Abate reduz CD das básicas em 20%."""
    if 'reducao_cd' not in estado:
        estado['reducao_cd'] = 0.0
    
    if tipo_evento == 'abate' and contexto.get('abate', False):
        estado['reducao_cd'] = 0.20
    
    return estado


def runa_foco_absoluto(estado, tempo_atual, tipo_evento, contexto):
    """Foco Absoluto: HP > 70% → +AD/AP (força adaptativa)."""
    if 'ad' not in estado:
        estado['ad'] = 0.0
    if 'ap' not in estado:
        estado['ap'] = 0.0
    
    if tipo_evento == 'dano':
        hp_atual = contexto.get('hp_atual_campeao', 1000)
        hp_max = contexto.get('hp_max_campeao', 1000)
        if hp_atual > hp_max * 0.7:
            nivel = contexto.get('nivel', 11)
            res = efeito_foco_absoluto(nivel)  # {'ad': X, 'ap': Y} — vamos pegar o "valor bruto" adaptativo
            # efeito_foco_absoluto retorna ad e ap separados (valores máximos de cada).
            # Para força adaptativa, o valor de "pontos" é o mesmo: usamos o AD como base
            # e convertemos.
            pontos_ad = res['ad'] / 0.6  # pontos de força adaptativa (se fosse AD)
            fa = aplicar_forca_adaptativa(pontos_ad, contexto, 0.6, 1.0)
            estado['ad'] = fa['ad']
            estado['ap'] = fa['ap']
        else:
            estado['ad'] = 0.0
            estado['ap'] = 0.0
    
    return estado


def runa_chamuscar(estado, tempo_atual, tipo_evento, contexto):
    """Chamuscado: Dano em campeão → dano mágico (após 1s). CD 10s."""
    if 'cd_restante' not in estado:
        estado['cd_restante'] = 0.0
    if 'tempo_dano' not in estado:
        estado['tempo_dano'] = 0.0
    if 'dano' not in estado:
        estado['dano'] = 0.0
    if 'tempo_anterior' not in estado:
        estado['tempo_anterior'] = tempo_atual
    
    if estado['cd_restante'] > 0:
        estado['cd_restante'] = max(0, estado['cd_restante'] - (tempo_atual - estado['tempo_anterior']))
    
    if tipo_evento in ('dano_campeao', 'dano') and estado['cd_restante'] <= 0:
        estado['cd_restante'] = 10.0
        estado['tempo_dano'] = tempo_atual + 1.0
        nivel = contexto.get('nivel', 11)
        estado['dano'] = efeito_chamuscar(nivel)
    
    estado['tempo_anterior'] = tempo_atual
    return estado


def runa_caminhar_aguas(estado, tempo_atual, tipo_evento, contexto):
    """Caminhar Sobre as Águas: Assume sempre no rio. Força adaptativa."""
    if 'ad' not in estado:
        estado['ad'] = 0.0
    if 'ap' not in estado:
        estado['ap'] = 0.0
    
    if tipo_evento == 'tempo':
        nivel = contexto.get('nivel', 11)
        res = efeito_caminhar_aguas(nivel)
        pontos_ad = res['ad'] / 0.6
        fa = aplicar_forca_adaptativa(pontos_ad, contexto, 0.6, 1.0)
        estado['ad'] = fa['ad']
        estado['ap'] = fa['ap']
    
    return estado


def runa_tempestade_crescente(estado, tempo_atual, tipo_evento, contexto):
    """Tempestade Crescente: AD/AP a cada 10min (força adaptativa)."""
    if 'ad' not in estado:
        estado['ad'] = 0.0
    if 'ap' not in estado:
        estado['ap'] = 0.0
    
    if tipo_evento == 'tempo':
        tempo_min = contexto.get('tempo_partida_min', 0)
        res = efeito_tempestade_crescente(tempo_min)
        pontos_ad = res['ad'] / 0.6
        fa = aplicar_forca_adaptativa(pontos_ad, contexto, 0.6, 1.0)
        estado['ad'] = fa['ad']
        estado['ap'] = fa['ap']
    
    return estado

def runa_avanco_da_tempestade(estado, tempo_atual, tipo_evento, contexto):
    """Avanço da Tempestade: dano extra em área. (hook vazio por enquanto)"""
    return estado

# ============================================
# MAPA DE RUNAS DA FEITIÇARIA
# ============================================

RUNAS_FEITICARIA = {
    'aery': runa_aery,
    'cometa_arcano': runa_cometa,
    'avanco_da_tempestade': runa_avanco_da_tempestade,  # ← NOVO (hook vazio)
    'toque_igneo': runa_toque_igneo,
    'axiom_arcanist': runa_axiom_arcanist,
    'manaflow_band': runa_manaflow_band,
    'manto_de_nimbus': runa_manto_de_nimbus,  # ← NOVO (já existe)
    'transcendencia': runa_transcendencia,
    'celeridade': runa_celeridade,  # ← NOVO (já existe)
    'foco_absoluto': runa_foco_absoluto,
    'chamuscar': runa_chamuscar,  # ← NOVO (renomear de chamuscado)
    'caminhar_aguas': runa_caminhar_aguas,
    'tempestade_crescente': runa_tempestade_crescente,
}

# ============================================
# DETERMINAÇÃO (Resolve) - COMPLETO
# ============================================

# --- FUNÇÕES DE EVENTO (Ativas/Hooks) ---

def runa_aperto_mortos(estado, tempo_atual, tipo_evento, contexto):
    """Aperto: 1 stack/s (até 4). No 4º stack, próximo AA consome."""
    if 'stacks' not in estado:
        estado['stacks'] = 0
    if 'tempo_ultimo_stack' not in estado:
        estado['tempo_ultimo_stack'] = -999
    if 'pronto' not in estado:
        estado['pronto'] = False
    if 'dano' not in estado:
        estado['dano'] = 0.0
    if 'cura' not in estado:
        estado['cura'] = 0.0
    
    if tipo_evento == 'tempo':
        # Gera 1 stack por segundo em combate (se já tiver começado)
        if 0 < estado['stacks'] < 4:
            if tempo_atual - estado['tempo_ultimo_stack'] >= 1.0:
                estado['stacks'] = min(estado['stacks'] + 1, 4)
                estado['tempo_ultimo_stack'] = tempo_atual
                if estado['stacks'] == 4:
                    estado['pronto'] = True
    
    elif tipo_evento == 'aa':
        # Se já tem 4 stacks (pronto), consome
        if estado['pronto'] and estado['stacks'] == 4:
            hp_max = contexto.get('hp_max_campeao', 1000)
            melee = contexto.get('melee', False)
            res = efeito_aperto_mortos(hp_max, melee)
            estado['dano'] = res['dano']
            estado['cura'] = res['cura']
            estado['stacks'] = 0
            estado['pronto'] = False
        elif estado['stacks'] == 0:
            # Primeiro ataque do combate: começa a contar
            estado['stacks'] = 1
            estado['tempo_ultimo_stack'] = tempo_atual
    
    return estado


def runa_pos_choque(estado, tempo_atual, tipo_evento, contexto):
    """Pós-choque: CC → armor/MR + dano. CD 20s."""
    if 'cd_restante' not in estado:
        estado['cd_restante'] = 0.0
    if 'dano' not in estado:
        estado['dano'] = 0.0
    if 'armor' not in estado:
        estado['armor'] = 0
    if 'mr' not in estado:
        estado['mr'] = 0
    if 'tempo_anterior' not in estado:
        estado['tempo_anterior'] = tempo_atual
    
    if estado['cd_restante'] > 0:
        estado['cd_restante'] = max(0, estado['cd_restante'] - (tempo_atual - estado['tempo_anterior']))
    
    if tipo_evento == 'cc' and estado['cd_restante'] <= 0:
        nivel = contexto.get('nivel', 11)
        bonus_armor = contexto.get('bonus_armor', 0)
        bonus_mr = contexto.get('bonus_mr', 0)
        bonus_hp = contexto.get('bonus_hp', 0)
        res = efeito_pos_choque(nivel, bonus_armor, bonus_mr, bonus_hp)
        estado['armor'] = res['armor']
        estado['mr'] = res['mr']
        estado['dano'] = res['dano']
        estado['cd_restante'] = 20.0
    
    estado['tempo_anterior'] = tempo_atual
    return estado


def runa_guardiao(estado, tempo_atual, tipo_evento, contexto):
    """Guardião: Shield dobrado. CD alto."""
    if 'cd_restante' not in estado:
        estado['cd_restante'] = 0.0
    if 'shield' not in estado:
        estado['shield'] = 0.0
    if 'tempo_anterior' not in estado:
        estado['tempo_anterior'] = tempo_atual
    
    if estado['cd_restante'] > 0:
        estado['cd_restante'] = max(0, estado['cd_restante'] - (tempo_atual - estado['tempo_anterior']))
    
    if tipo_evento == 'aliado_perto' and estado['cd_restante'] <= 0:
        nivel = contexto.get('nivel', 11)
        ap = contexto.get('ap_total', 0)
        bonus_hp = contexto.get('bonus_hp', 0)
        estado['shield'] = efeito_guardiao(nivel, ap, bonus_hp)
        estado['cd_restante'] = 50.0
    
    estado['tempo_anterior'] = tempo_atual
    return estado


def runa_fonte_vida(estado, tempo_atual, tipo_evento, contexto):
    """Fonte da Vida: CC → cura. CD 20s."""
    if 'cd_restante' not in estado:
        estado['cd_restante'] = 0.0
    if 'cura' not in estado:
        estado['cura'] = 0.0
    if 'tempo_anterior' not in estado:
        estado['tempo_anterior'] = tempo_atual
    
    if estado['cd_restante'] > 0:
        estado['cd_restante'] = max(0, estado['cd_restante'] - (tempo_atual - estado['tempo_anterior']))
    
    if tipo_evento == 'cc' and estado['cd_restante'] <= 0:
        nivel = contexto.get('nivel', 11)
        melee = contexto.get('melee', False)
        estado['cura'] = efeito_fonte_vida(nivel, melee)
        estado['cd_restante'] = 20.0
    
    estado['tempo_anterior'] = tempo_atual
    return estado


def runa_golpe_escudo(estado, tempo_atual, tipo_evento, contexto):
    """Golpe de Escudo: Ganha shield → dano adaptativo no próximo AA."""
    if 'pronto' not in estado:
        estado['pronto'] = False
    if 'dano' not in estado:
        estado['dano'] = 0.0
    if 'dano_tipo' not in estado:
        estado['dano_tipo'] = None
    
    if tipo_evento == 'ganhou_shield':
        estado['pronto'] = True
    elif tipo_evento == 'aa' and estado['pronto']:
        nivel = contexto.get('nivel', 11)
        bonus_hp = contexto.get('bonus_hp', 0)
        shield = contexto.get('shield_total', 0)
        estado['dano'] = efeito_golpe_escudo(nivel, bonus_hp, shield)
        estado['dano_tipo'] = tipo_dano_adaptativo(contexto)  # ← ADAPTATIVO
        estado['pronto'] = False
    
    return estado


def runa_condicionamento(estado, tempo_atual, tipo_evento, contexto):
    """Condicionamento: Tempo > 12min → +Armor/MR."""
    if 'armor' not in estado:
        estado['armor'] = 0
    if 'mr' not in estado:
        estado['mr'] = 0
    
    if tipo_evento == 'tempo':
        tempo_min = contexto.get('tempo_partida_min', 0)
        res = efeito_condicionamento(tempo_min)
        estado['armor'] = res['armor']
        estado['mr'] = res['mr']
    
    return estado


def runa_segundo_ar(estado, tempo_atual, tipo_evento, contexto):
    """Segundo Ar: Tomou dano → cura 4% HP perdido em 10s."""
    if 'cura' not in estado:
        estado['cura'] = 0.0
    
    if tipo_evento == 'tomou_dano':
        missing_hp = contexto.get('missing_hp', 0)
        estado['cura'] += efeito_segundo_ar(missing_hp)
    
    return estado


def runa_osso_revestido(estado, tempo_atual, tipo_evento, contexto):
    """Osso Revestido: Tomou dano → reduz 3 hits. CD 55s."""
    if 'cd_restante' not in estado:
        estado['cd_restante'] = 0.0
    if 'reducao' not in estado:
        estado['reducao'] = 0.0
    if 'tempo_anterior' not in estado:
        estado['tempo_anterior'] = tempo_atual
    
    if estado['cd_restante'] > 0:
        estado['cd_restante'] = max(0, estado['cd_restante'] - (tempo_atual - estado['tempo_anterior']))
    
    if tipo_evento == 'tomou_dano' and estado['cd_restante'] <= 0:
        nivel = contexto.get('nivel', 11)
        estado['reducao'] = efeito_osso_revestido(nivel)
        estado['cd_restante'] = 55.0
    
    estado['tempo_anterior'] = tempo_atual
    return estado


def runa_crescimento(estado, tempo_atual, tipo_evento, contexto):
    """Crescimento: 8 minions por stack (farm/min 8.5). +3 HP/stack + 3.5% (15 stacks)."""
    if 'stacks' not in estado:
        estado['stacks'] = 0
    if 'hp' not in estado:
        estado['hp'] = 0.0
    if 'percent' not in estado:
        estado['percent'] = 0.0
    
    if tipo_evento == 'tempo':
        tempo_min = contexto.get('tempo_partida_min', 0)
        farm_por_min = contexto.get('farm_por_min', 8.5)
        pontos = tempo_min * farm_por_min
        stacks = min(int(pontos / 8), 15)
        res = efeito_crescimento(stacks)
        estado['stacks'] = stacks
        estado['hp'] = res['hp']
        estado['percent'] = res['percent']
    
    return estado


def runa_revitalizar(estado, tempo_atual, tipo_evento, contexto):
    """Revitalizar: +5% heal/shield (+10% se HP < 40%)."""
    if 'heal_shield' not in estado:
        estado['heal_shield'] = 0.05
    if 'bonus_40' not in estado:
        estado['bonus_40'] = 0.0
    
    if tipo_evento == 'dano':
        hp_atual = contexto.get('hp_atual_campeao', 1000)
        hp_max = contexto.get('hp_max_campeao', 1000)
        if hp_atual < hp_max * 0.4:
            estado['bonus_40'] = 0.10
        else:
            estado['bonus_40'] = 0.0
    
    return estado


def runa_inabalavel(estado, tempo_atual, tipo_evento, contexto):
    """Inabalável: Recebe CC → +Armor/MR."""
    if 'armor' not in estado:
        estado['armor'] = 0
    if 'mr' not in estado:
        estado['mr'] = 0
    if 'ativo' not in estado:
        estado['ativo'] = False
    
    if tipo_evento == 'cc' and contexto.get('tomou_cc', False):
        res = efeito_inabalavel()
        estado['armor'] = res['armor']
        estado['mr'] = res['mr']
        estado['ativo'] = True
    
    return estado

# ============================================
# MAPA DE RUNAS DA DETERMINAÇÃO
# ============================================

RUNAS_DETERMINACAO = {
    'aperto_mortos': runa_aperto_mortos,
    'pos_choque': runa_pos_choque,
    'guardiao': runa_guardiao,
    'demolir': runa_demolir,  # ← NOVO (já existe)
    'fonte_vida': runa_fonte_vida,
    'golpe_escudo': runa_golpe_escudo,
    'condicionamento': runa_condicionamento,
    'ventos_revigorantes': runa_ventos_revigorantes,  # ← NOVO (já existe)
    'osso_revestido': runa_osso_revestido,
    'crescimento': runa_crescimento,
    'revitalizar': runa_revitalizar,
    'inabalavel': runa_inabalavel,
}


# ============================================
# INSPIRAÇÃO (Inspiration) - COMPLETO
# ============================================

# --- FUNÇÕES DE EVENTO (Ativas/Hooks) ---

def runa_primeiro_ataque(estado, tempo_atual, tipo_evento, contexto):
    """Primeiro Ataque: Dano primeiro → true damage + ouro. CD."""
    if 'cd_restante' not in estado:
        estado['cd_restante'] = 0.0
    if 'proco' not in estado:
        estado['proco'] = False
    if 'dano' not in estado:
        estado['dano'] = 0.0
    if 'ouro' not in estado:
        estado['ouro'] = 0.0
    if 'tempo_anterior' not in estado:
        estado['tempo_anterior'] = tempo_atual
    
    nivel = contexto.get('nivel', 11)
    cd_max = efeito_primeiro_ataque(nivel)['cd']
    
    if estado['cd_restante'] > 0:
        estado['cd_restante'] = max(0, estado['cd_restante'] - (tempo_atual - estado['tempo_anterior']))
    
    if tipo_evento in ('dano_campeao', 'dano') and estado['cd_restante'] <= 0:
        dano_base = contexto.get('dano_recente', 0)
        estado['dano'] = dano_base * efeito_primeiro_ataque(nivel)['dano_true']
        estado['ouro'] = estado['dano'] * 0.5
        estado['cd_restante'] = cd_max
        estado['proco'] = True
    
    estado['tempo_anterior'] = tempo_atual
    return estado


def runa_tonico_triplo(estado, tempo_atual, tipo_evento, contexto):
    """Tônico Triplo: No nível 9, ganha +1 ponto de habilidade."""
    if 'ativo' not in estado:
        estado['ativo'] = False
    if 'pontos_extras' not in estado:
        estado['pontos_extras'] = 0
    
    if tipo_evento == 'tempo':
        nivel = contexto.get('nivel', 11)
        if nivel >= 9:
            estado['ativo'] = True
            estado['pontos_extras'] = 1
    
    return estado


def runa_perspicacia_cosmica(estado, tempo_atual, tipo_evento, contexto):
    """Perspicácia Cósmica: +18 summoner haste, +10 item haste (passivo)."""
    if 'summoner_haste' not in estado:
        estado['summoner_haste'] = 18
    if 'item_haste' not in estado:
        estado['item_haste'] = 10
    
    return estado


def runa_entrega_biscoitos(estado, tempo_atual, tipo_evento, contexto):
    """Entrega de Biscoitos: +30 HP a cada 2min (até 3 biscoitos = 90 HP)."""
    if 'biscoitos' not in estado:
        estado['biscoitos'] = 0
    if 'hp_max' not in estado:
        estado['hp_max'] = 0.0
    
    if tipo_evento == 'tempo' and estado['biscoitos'] < 3:
        tempo_min = contexto.get('tempo_partida_min', 0)
        biscoitos_agora = min(tempo_min // 2, 3)
        if biscoitos_agora > estado['biscoitos']:
            estado['biscoitos'] = biscoitos_agora
            estado['hp_max'] = biscoitos_agora * 30
    
    return estado


def runa_quebra_galho(estado, tempo_atual, tipo_evento, contexto):
    """Quebra-Galho: Stacks baseados em itens. AD/AP em 5 e 10 stacks (força adaptativa)."""
    if 'stacks' not in estado:
        estado['stacks'] = 0
    if 'ah' not in estado:
        estado['ah'] = 0
    if 'ad' not in estado:
        estado['ad'] = 0
    if 'ap' not in estado:
        estado['ap'] = 0
    
    if tipo_evento == 'tempo':
        stacks = contexto.get('stacks_quebra_galho', 0)
        res = efeito_quebra_galho(stacks)
        estado['stacks'] = stacks
        estado['ah'] = res['ah']
        # AD/AP em 5 e 10 stacks → força adaptativa
        pontos_ad = res['ad'] / 0.6
        fa = aplicar_forca_adaptativa(pontos_ad, contexto, 0.6, 1.0)
        estado['ad'] = fa['ad']
        estado['ap'] = fa['ap']
    
    return estado

# ============================================
# MAPA DE RUNAS DA INSPIRAÇÃO
# ============================================

RUNAS_INSPIRACAO = {
    'primoramento_glacial': runa_primoramento_glacial,
    'livro_feiticos_deslacrado': runa_livro_feiticos_deslacrado,
    'primeiro_ataque': runa_primeiro_ataque,
    'flashtracao_hextec': runa_flashtracao_hextec,
    'calcados_magicos': runa_calcados_magicos,
    'cashback': runa_cashback,
    'tonico_triplo': runa_tonico_triplo,
    'time_warp_tonico': runa_time_warp_tonico,
    'entrega_biscoitos': runa_entrega_biscoitos,
    'perspicacia_cosmica': runa_perspicacia_cosmica,
    'velocidade_aproximacao': runa_velocidade_aproximacao,
    'quebra_galho': runa_quebra_galho,
}


