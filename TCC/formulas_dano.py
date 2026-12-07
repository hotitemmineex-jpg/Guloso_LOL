"""
FÓRMULAS DE DANO - LEAGUE OF LEGENDS (CORRIGIDO)
==================================================
Fórmulas simplificadas e corretas baseadas no patch atual.
"""

# ============================================
# REDUÇÃO DE DANO
# ============================================

def calcular_reducao_dano(resistencia):
    """
    Multiplicador de dano baseado na resistência.
    - Resistência positiva: 100 / (100 + resistência)
    - Resistência negativa: 2 - (100 / (100 - resistência))
    """
    if resistencia >= 0:
        return 100 / (100 + resistencia)
    else:
        return 2 - (100 / (100 - resistencia))


# ============================================
# PENETRAÇÃO
# ============================================

def calcular_lethality_efetiva(lethality, nivel):
    """Lethality escala com nível: 0.6 a 1.0"""
    return lethality * (0.6 + 0.4 * nivel / 18)


def calcular_armadura_efetiva(armor_alvo, lethality, percent_armor_pen, nivel):
    """
    Armadura efetiva após penetração.
    Ordem: %Pen primeiro, depois Lethality plana.
    """
    # % Armor Pen
    armor_apos_percent = armor_alvo * (1 - percent_armor_pen)
    
    # Lethality plana
    lethality_efetiva = calcular_lethality_efetiva(lethality, nivel)
    armor_final = armor_apos_percent - lethality_efetiva
    
    return max(0, armor_final)


def calcular_mr_efetiva(mr_alvo, magic_pen_flat, percent_magic_pen):
    """
    MR efetiva após penetração mágica.
    Ordem: %Pen primeiro, depois pen plana.
    """
    mr_apos_percent = mr_alvo * (1 - percent_magic_pen)
    mr_final = mr_apos_percent - magic_pen_flat
    return max(0, mr_final)


# ============================================
# DANO FÍSICO (SIMPLIFICADO E CORRETO)
# ============================================

def calcular_dano_fisico(ad_total, armor_alvo, lethality=0, percent_armor_pen=0, nivel=11,
                         dano_base=0, scaling_ad_total=0, scaling_ad_bonus=0, ad_bonus=0):
    """
    Calcula dano FÍSICO final.
    
    Fórmula: (dano_base + AD_bonus * scaling_ad_bonus + AD_total * scaling_ad_total) * redução
    
    Args:
        ad_total: AD total (base + bônus)
        ad_bonus: AD bônus (de itens)
        dano_base: Dano base da habilidade
        scaling_ad_total: % do AD total
        scaling_ad_bonus: % do AD bônus
    """
    # Dano bruto
    dano_bruto = dano_base
    dano_bruto += ad_bonus * scaling_ad_bonus
    dano_bruto += ad_total * scaling_ad_total
    
    # Se não tem dano base nem scaling, é auto-ataque
    if dano_base == 0 and scaling_ad_total == 0 and scaling_ad_bonus == 0:
        dano_bruto = ad_total
    
    # Armadura efetiva
    armor_efetiva = calcular_armadura_efetiva(armor_alvo, lethality, percent_armor_pen, nivel)
    
    # Redução
    multiplicador = calcular_reducao_dano(armor_efetiva)
    dano_final = dano_bruto * multiplicador
    
    return dano_final


# ============================================
# DANO MÁGICO
# ============================================

def calcular_dano_magico(dano_bruto, mr_alvo, magic_pen_flat=0, percent_magic_pen=0):
    """
    Calcula dano MÁGICO final.
    
    Args:
        dano_bruto: Dano antes da redução
    """
    mr_efetiva = calcular_mr_efetiva(mr_alvo, magic_pen_flat, percent_magic_pen)
    multiplicador = calcular_reducao_dano(mr_efetiva)
    return dano_bruto * multiplicador


# ============================================
# DANO VERDADEIRO
# ============================================

def calcular_dano_verdadeiro(dano):
    """Dano verdadeiro ignora resistências."""
    return dano


# ============================================
# EFFECTIVE HP
# ============================================

def calcular_effective_hp(hp, armor, mr):
    """HP efetivo contra dano físico e mágico."""
    ehp_fisico = hp * (1 + armor / 100)
    ehp_magico = hp * (1 + mr / 100)
    return {
        'ehp_fisico': ehp_fisico,
        'ehp_magico': ehp_magico,
        'ehp_medio': (ehp_fisico + ehp_magico) / 2
    }


# ============================================
# DPS
# ============================================

def calcular_dps_auto_ataques(ad_total, attack_speed, armor_alvo,
                              lethality=0, percent_armor_pen=0, nivel=11):
    """DPS de auto-ataques."""
    dano_por_ataque = calcular_dano_fisico(ad_total, armor_alvo, lethality, percent_armor_pen, nivel)
    dps = dano_por_ataque * attack_speed
    return {
        'dano_por_ataque': dano_por_ataque,
        'ataques_por_segundo': attack_speed,
        'dps': dps
    }