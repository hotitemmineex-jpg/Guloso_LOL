"""
BANCO DE HABILIDADES - LEAGUE OF LEGENDS
==========================================
Sistema UNIFICADO de habilidades - 5 campeões com métodos específicos.
"""

from formulas_dano import *



# ============================================
# CLASSE PRINCIPAL DE HABILIDADES
# ============================================

class CampeaoHabilidades:
    """
    Gerencia as habilidades de QUALQUER campeão.
    Usa dados reais do dicionário HABILIDADES_REAIS.
    """
    
    def __init__(self, nome, ad_total, ad_bonus, ap_total, bonus_hp, attack_speed, 
                 nivel=11, classe='adc',
                 lethality=0, percent_armor_pen=0, magic_pen_flat=0, percent_magic_pen=0,
                 ability_haste=0, ultimate_haste=0):
        self.nome = nome
        self.ad_total = ad_total
        self.ad_bonus = ad_bonus
        self.ap_total = ap_total
        self.bonus_hp = bonus_hp
        self.attack_speed = attack_speed
        self.nivel = nivel
        self.classe = classe
        self.lethality = lethality
        self.percent_armor_pen = percent_armor_pen
        self.magic_pen_flat = magic_pen_flat
        self.percent_magic_pen = percent_magic_pen
        self.ability_haste = ability_haste
        self.ultimate_haste = ultimate_haste
        
        # Carrega dados reais
        if nome in HABILIDADES_REAIS:
            self.dados = HABILIDADES_REAIS[nome]
        else:
            self.dados = self._gerar_generico()
    
    def _gerar_generico(self):
        """Habilidades genéricas (fallback) no formato `levels`."""
        return {
            'Q': {
                'type': 'physical',
                'levels': {
                    1: {'cd': 8, 'dano': 50, 'scaling_ad': 0.80},
                    2: {'cd': 7, 'dano': 80, 'scaling_ad': 0.80},
                    3: {'cd': 6, 'dano': 110, 'scaling_ad': 0.80},
                    4: {'cd': 5, 'dano': 140, 'scaling_ad': 0.80},
                    5: {'cd': 4, 'dano': 170, 'scaling_ad': 0.80},
                },
                'cast_time': 0.25,
            },
            'W': {
                'type': 'physical',
                'levels': {
                    1: {'cd': 12, 'dano': 30, 'scaling_ad': 0.60},
                    2: {'cd': 11, 'dano': 60, 'scaling_ad': 0.60},
                    3: {'cd': 10, 'dano': 90, 'scaling_ad': 0.60},
                    4: {'cd': 9, 'dano': 120, 'scaling_ad': 0.60},
                    5: {'cd': 8, 'dano': 150, 'scaling_ad': 0.60},
                },
                'cast_time': 0.25,
            },
            'E': {
                'type': 'utility',
                'levels': {
                    1: {'cd': 14},
                    2: {'cd': 13},
                    3: {'cd': 12},
                    4: {'cd': 11},
                    5: {'cd': 10},
                },
                'cast_time': 0.0,
            },
            'R': {
                'type': 'physical',
                'levels': {
                    1: {'cd': 120, 'dano': 150, 'scaling_ad': 1.0},
                    2: {'cd': 100, 'dano': 250, 'scaling_ad': 1.0},
                    3: {'cd': 80, 'dano': 350, 'scaling_ad': 1.0},
                },
                'cast_time': 0.5,
            },
        }
    
    # ==========================================
    # CDR EFETIVO
    # ==========================================
    
    def cd_efetivo(self, cd_base, is_ultimate=False):
        """Calcula CD com redução de Ability Haste."""
        if is_ultimate:
            return cd_base / (1 + self.ultimate_haste / 100)
        return cd_base / (1 + self.ability_haste / 100)
    
    # ==========================================
    # MÉTODO GENÉRICO DE DANO (DISPATCH)
    # ==========================================
    
    def dano_habilidade(self, tecla, skill_level, armor_alvo=80, mr_alvo=50, **kwargs):
        """Calcula dano de UMA habilidade (despacha para o específico)."""
        if self.nome == 'Aatrox':
            return self._dano_aatrox(tecla, skill_level, armor_alvo, mr_alvo, cast=kwargs.get('cast', 0))
        elif self.nome == 'Ahri':
            return self._dano_ahri(tecla, skill_level, armor_alvo, mr_alvo)
        elif self.nome == 'Jinx':
            return self._dano_jinx(tecla, skill_level, armor_alvo, mr_alvo, **kwargs)
        elif self.nome == 'Zed':
            return self._dano_zed(tecla, skill_level, armor_alvo, mr_alvo, **kwargs)
        elif self.nome == 'Tahm Kench':
            return self._dano_tk(tecla, skill_level, armor_alvo, mr_alvo)
        
        # Fallback genérico
        hab = self.dados.get(tecla, {})
        tipo = hab.get('type', 'physical')
        if tipo == 'utility':
            return 0
        dano_base = hab['dano'][min(skill_level-1, len(hab['dano'])-1)]
        if 'scaling_ad' in hab:
            dano = dano_base + self.ad_total * hab['scaling_ad']
        elif 'scaling_ap' in hab:
            dano = dano_base + self.ap_total * hab['scaling_ap']
        else:
            dano = dano_base
        
        if tipo == 'physical':
            armor_efetiva = calcular_armadura_efetiva(armor_alvo, self.lethality, self.percent_armor_pen, self.nivel)
            return dano * calcular_reducao_dano(armor_efetiva)
        elif tipo == 'magic':
            mr_efetiva = calcular_mr_efetiva(mr_alvo, self.magic_pen_flat, self.percent_magic_pen)
            return dano * calcular_reducao_dano(mr_efetiva)
        return dano
    
    # ==========================================
    # MÉTODOS ESPECÍFICOS - AATROX
    # ==========================================
    
    def _dano_aatrox(self, tecla, skill_level, armor_alvo, mr_alvo, cast=0):
        if tecla == 'Q':
            return self._dano_q_aatrox(skill_level, armor_alvo, cast=cast)
        elif tecla == 'W':
            return self._dano_w_aatrox(skill_level, armor_alvo)
        return 0
    
    def _dano_q_aatrox(self, skill_level, armor_alvo, cast=0, sweetspot=True):
        q = self.dados['Q']
        lvl = q['levels'][skill_level]
        sweetspot_bonus = q.get('sweetspot_bonus', 0.75)
        
        cast_nome = ['q1', 'q2', 'q3'][min(cast, 2)]
        dano_bruto = lvl[f'dano_{cast_nome}'] + self.ad_total * lvl[f'scaling_{cast_nome}']
        if sweetspot:
            dano_bruto *= (1 + sweetspot_bonus)
        
        armor_efetiva = calcular_armadura_efetiva(
            armor_alvo, self.lethality, self.percent_armor_pen, self.nivel
        )
        return dano_bruto * calcular_reducao_dano(armor_efetiva)
    
    def _dano_w_aatrox(self, skill_level, armor_alvo):
        w = self.dados['W']
        lvl = w['levels'][skill_level]
        dano_bruto = lvl['dano'] + self.ad_total * lvl['scaling_ad']
        armor_efetiva = calcular_armadura_efetiva(armor_alvo, self.lethality, self.percent_armor_pen, self.nivel)
        return 2 * dano_bruto * calcular_reducao_dano(armor_efetiva)
    
    def dano_passiva_aatrox(self, hp_alvo, armor_alvo, mr_alvo):
        """Passiva do Aatrox: SÓ o dano mágico (o AA é calculado no dano_auto_ataque)."""
        p = self.dados['P']['passive_effect']
        idx = min(self.nivel - 1, len(p['dano_percent_hp_valor']) - 1)
        percent_hp = p['dano_percent_hp_valor'][idx]

        mr_efetiva = calcular_mr_efetiva(
            mr_alvo, self.magic_pen_flat, self.percent_magic_pen
        )
        dano_magico = (hp_alvo * percent_hp) * calcular_reducao_dano(mr_efetiva)

        return dano_magico
    
    def buff_r_aatrox(self, r_level):
        r = self.dados['R']
        lvl = r['levels'][r_level]
        return {
            'ad_com_r': self.ad_total * (1 + lvl['bonus_ad_percent']),
            'heal_mult': 1 + lvl['heal_amp']
        }
    
    # ==========================================
    # MÉTODOS ESPECÍFICOS - AHRI
    # ==========================================
    
    def _dano_ahri(self, tecla, skill_level, armor_alvo, mr_alvo):
        hab = self.dados.get(tecla, {})
        tipo = hab.get('type', 'physical')
        if tipo == 'utility' or tipo == 'passive':
            return 0
        
        lvl = hab['levels'][skill_level]
        dano_base = lvl['dano']
        
        if 'scaling_ap' in lvl:
            dano_bruto = dano_base + self.ap_total * lvl['scaling_ap']
        else:
            dano_bruto = dano_base
        
        if tipo == 'magic':
            mr_efetiva = calcular_mr_efetiva(mr_alvo, self.magic_pen_flat, self.percent_magic_pen)
            dano = dano_bruto * calcular_reducao_dano(mr_efetiva)
        elif tipo == 'mixed':  # Q: ida mágica + volta true
            mr_efetiva = calcular_mr_efetiva(mr_alvo, self.magic_pen_flat, self.percent_magic_pen)
            dano_ida = dano_bruto * calcular_reducao_dano(mr_efetiva)
            dano_volta = dano_bruto  # True damage
            dano = dano_ida + dano_volta
        else:
            dano = dano_bruto
        
        # W multi-hit (3 flames = 1.8x)
        if tecla == 'W':
            dano *= 1.8
        
        return dano
    
    def cura_passiva_ahri(self, kills=0):
        p = self.dados['P']['passive_effect']
        if kills <= 0:
            return 0
        
        idx = min(self.nivel - 1, len(p['cura_takedown']) - 1)
        cura_base = p['cura_takedown'][idx]
        cura = (cura_base + self.ap_total * p['scaling_ap_takedown']) * kills
        return cura
    
    def total_dashes_ahri(self, kills=0):
        r = self.dados['R']
        return r['total_dashes_base'] + kills

    # ==========================================
    # MÉTODOS ESPECÍFICOS - JINX
    # ==========================================

    def _dano_jinx(self, tecla, skill_level, armor_alvo, mr_alvo, hp_max_alvo=2000, hp_atual_alvo=None, distancia=550):
        """
        Dano da Jinx.
        - E: dano mágico (escala AP)
        - W: dano físico (AD total)
        - R: dano físico (AD bônus) + missing HP + fator distância
        """
        hab = self.dados.get(tecla, {})
        tipo = hab.get('type', 'physical')
        
        if tipo == 'utility' or tipo == 'passive':
            return 0
        
        lvl = hab['levels'][skill_level]
        dano_base = lvl['dano']
        
        # E: dano MÁGICO (escala AP)
        if tecla == 'E':
            dano_bruto = dano_base + self.ap_total * lvl.get('scaling_ap', 0)
            mr_efetiva = calcular_mr_efetiva(
                mr_alvo, self.magic_pen_flat, self.percent_magic_pen
            )
            return dano_bruto * calcular_reducao_dano(mr_efetiva)
        
        # W: dano físico (AD total)
        if tecla == 'W':
            dano_bruto = dano_base + self.ad_total * lvl.get('scaling_ad', 0)
            armor_efetiva = calcular_armadura_efetiva(
                armor_alvo, self.lethality, self.percent_armor_pen, self.nivel
            )
            return dano_bruto * calcular_reducao_dano(armor_efetiva)
        
        # R: dano físico (AD bônus) + missing HP + fator distância
        if tecla == 'R':
            dano_base_r = dano_base + self.ad_bonus * lvl.get('scaling_ad_bonus', 0)
            # Fator distância: 10% + 6% por 100 de distância, máx 100%
            fator_dist = min(1.0, 0.10 + 0.06 * (distancia / 100))
            dano_dist = dano_base_r * fator_dist
            # Missing HP (não escala com distância)
            dano_missing = 0
            if hp_atual_alvo is not None and 'missing_hp_percent' in lvl:
                missing_hp = max(0, hp_max_alvo - hp_atual_alvo)
                dano_missing = missing_hp * lvl['missing_hp_percent']
            dano_bruto = dano_dist + dano_missing
            armor_efetiva = calcular_armadura_efetiva(
                armor_alvo, self.lethality, self.percent_armor_pen, self.nivel
            )
            return dano_bruto * calcular_reducao_dano(armor_efetiva)
        
        return 0
    
    def as_com_passiva_jinx(self, stacks=1):
        """AS com a passiva Get Excited!"""
        p = self.dados['P']['passive_effect']
        as_extra = p['as_per_stack'] * min(stacks, p['max_stacks'])
        return self.attack_speed * (1 + as_extra)
    
    def as_com_powpow_jinx(self, skill_level, stacks=3):
        """AS com Pow-Pow (minigun)"""
        q = self.dados['Q']
        lvl = q['powpow']['levels'][skill_level]
        as_extra = lvl['bonus_as'] * min(stacks, q['powpow']['max_stacks'])
        return self.attack_speed * (1 + as_extra)
    
    # ==========================================
    # MÉTODOS ESPECÍFICOS - ZED
    # ==========================================
    
    def _dano_zed(self, tecla, skill_level, armor_alvo, mr_alvo, num_sombras=0):
        """
        Dano do Zed (1 shuriken / 1 E).
        O multiplicador de sombras é passado por parâmetro (num_sombras).
        """
        hab = self.dados.get(tecla, {})
        tipo = hab.get('type', 'physical')
        
        if tipo == 'utility' or tipo == 'passive':
            return 0
        
        lvl = hab['levels'][skill_level]
        dano_base = lvl['dano']
        
        if 'scaling_ad_bonus' in lvl:
            dano_bruto = dano_base + self.ad_bonus * lvl['scaling_ad_bonus']
        else:
            dano_bruto = dano_base
        
        armor_efetiva = calcular_armadura_efetiva(armor_alvo, self.lethality, self.percent_armor_pen, self.nivel)
        dano_unitario = dano_bruto * calcular_reducao_dano(armor_efetiva)
        
        # Q: multiplica pelo número de sombras + 1 (Zed)
        if tecla == 'Q':
            dano = dano_unitario * (1 + num_sombras)
        else:
            # E: não multiplica (só dano base)
            dano = dano_unitario
        
        return dano
    
    def dano_passiva_zed(self, hp_alvo, mr_alvo):
        """
        Passiva do Zed: %HP máximo quando alvo < 50% HP.
        """
        p = self.dados['P']['passive_effect']
        idx = min(self.nivel - 1, len(p['dano_percent_hp']) - 1)
        percent_hp = p['dano_percent_hp'][idx]
        
        dano_bruto = hp_alvo * percent_hp
        mr_efetiva = calcular_mr_efetiva(
            mr_alvo, self.magic_pen_flat, self.percent_magic_pen
        )
        return dano_bruto * calcular_reducao_dano(mr_efetiva)
    
    def dano_r_zed(self, r_level, dano_causado_pre_mitigacao, armor_alvo):
        """R: dano base + detonação"""
        r = self.dados['R']
        lvl = r['levels'][r_level]
        
        # Dano base (100% AD)
        dano_base = self.ad_total
        
        # Detonação (% do dano armazenado)
        dano_detonacao = dano_causado_pre_mitigacao * lvl['dano_armazenado_percent']
        
        # Total (pós-mitigação)
        dano_total = dano_base + dano_detonacao
        armor_efetiva = calcular_armadura_efetiva(armor_alvo, self.lethality, self.percent_armor_pen, self.nivel)
        return dano_total * calcular_reducao_dano(armor_efetiva)
    
    # ==========================================
    # MÉTODOS ESPECÍFICOS - TAHM KENCH
    # ==========================================
    
    def _dano_tk(self, tecla, skill_level, armor_alvo, mr_alvo):
        hab = self.dados.get(tecla, {})
        tipo = hab.get('type', 'physical')
        
        if tipo == 'defensive' or tipo == 'utility' or tipo == 'passive':
            return 0
        
        lvl = hab['levels'][skill_level]
        dano_base = lvl['dano']
        
        if 'scaling_ap' in lvl:
            dano_bruto = dano_base + self.ap_total * lvl['scaling_ap']
        else:
            dano_bruto = dano_base
        
        # Q: soma a passiva embutida (An Acquired Taste)
        if tecla == 'Q':
            dano_bruto += self.dano_passiva_tk_bruto()
        
        mr_efetiva = calcular_mr_efetiva(mr_alvo, self.magic_pen_flat, self.percent_magic_pen)
        return dano_bruto * calcular_reducao_dano(mr_efetiva)
    
    def dano_passiva_tk_bruto(self):
        """
        Passiva (An Acquired Taste): dano mágico BRUTO (sem mitigação).
        5-60 (por nível) + 1.25% AP per 100 bonus HP + 4% bonus HP.
        """
        p = self.dados['P']['passive_effect']
        idx = min(self.nivel - 1, len(p['dano_base']) - 1)
        
        dano = p['dano_base'][idx]
        dano += self.ap_total * (self.bonus_hp / 100) * p['scaling_ap_por_100_hp']
        dano += self.bonus_hp * p['scaling_hp_bonus']
        
        return dano
    
    def dano_passiva_tk(self, mr_alvo):
        """Passiva mitigada (pra compatibilidade)."""
        dano_bruto = self.dano_passiva_tk_bruto()
        mr_efetiva = calcular_mr_efetiva(mr_alvo, self.magic_pen_flat, self.percent_magic_pen)
        return dano_bruto * calcular_reducao_dano(mr_efetiva)
    
    def dano_regurgitate_tk(self, r_level, hp_max_alvo, mr_alvo):
        """
        R - Regurgitate: 100/250/400 + 15% (+7% per 100 AP) do HP máximo do alvo.
        Dano mágico.
        """
        r = self.dados['R']
        lvl = r['levels'][r_level]
        
        dano_base = lvl['dano']
        scaling_hp = lvl['scaling_hp_alvo'] * hp_max_alvo
        scaling_ap = (self.ap_total / 100) * lvl['scaling_ap_hp'] * hp_max_alvo
        
        dano_bruto = dano_base + scaling_hp + scaling_ap
        
        mr_efetiva = calcular_mr_efetiva(mr_alvo, self.magic_pen_flat, self.percent_magic_pen)
        return dano_bruto * calcular_reducao_dano(mr_efetiva)
    
    # Alias pra compatibilidade
    def dano_r_tk(self, r_level, hp_alvo, mr_alvo):
        """Alias pra dano_regurgitate_tk (R = Regurgitate)."""
        return self.dano_regurgitate_tk(r_level, hp_alvo, mr_alvo)
    
    def shield_e_tk(self, e_level, hp_max, inimigos=1):
        """E: Shield baseado em grey health."""
        e = self.dados['E']
        lvl = e['levels'][e_level]
        
        if inimigos >= 2:
            grey_percent = lvl.get('grey_health_percent_2_inimigos', lvl['grey_health_percent'])
        else:
            grey_percent = lvl['grey_health_percent']
        
        grey_percent = min(grey_percent, e['max_grey_health_percent'])
        
        return hp_max * grey_percent
    
    def cura_q_tk(self, q_level, missing_hp):
        """
        Q: 10/20/30/40/50 + 5/5.5/6/6.5/7% do missing HP.
        """
        q = self.dados['Q']
        lvl = q['levels'][q_level]
        
        base_cura = 10 + (q_level - 1) * 10  # 10, 20, 30, 40, 50
        scaling_cura = lvl['cura_missing_hp'] * missing_hp
        
        return base_cura + scaling_cura


# ============================================
# DADOS REAIS DOS 5 CAMPEÕES
# ============================================

AATROX = {
    'P': {
        'passive_effect': {
            'dano_percent_hp_valor': [0.04, 0.045, 0.05, 0.055, 0.06, 0.065, 0.07, 0.075, 0.08, 0.085, 0.09, 0.08],
            'heal_percent': 1.0,
        }
    },
    'Q': {
        'levels': {
            1: {'cd': 14, 'dano_q1': 10, 'dano_q2': 12.5, 'dano_q3': 15,
                'scaling_q1': 0.60, 'scaling_q2': 0.75, 'scaling_q3': 0.90,
                'scaling_ad': 0.60 + 0.75 + 0.90,  # 2.25
                'scaling_ap': 0, 'scaling_hp': 0},
            2: {'cd': 12, 'dano_q1': 25, 'dano_q2': 31.25, 'dano_q3': 37.5,
                'scaling_q1': 0.675, 'scaling_q2': 0.84375, 'scaling_q3': 1.0125,
                'scaling_ad': 0.675 + 0.84375 + 1.0125,  # 2.53125
                'scaling_ap': 0, 'scaling_hp': 0},
            3: {'cd': 10, 'dano_q1': 40, 'dano_q2': 50, 'dano_q3': 60,
                'scaling_q1': 0.75, 'scaling_q2': 0.9375, 'scaling_q3': 1.125,
                'scaling_ad': 0.75 + 0.9375 + 1.125,  # 2.8125
                'scaling_ap': 0, 'scaling_hp': 0},
            4: {'cd': 8, 'dano_q1': 55, 'dano_q2': 68.75, 'dano_q3': 82.5,
                'scaling_q1': 0.825, 'scaling_q2': 1.03125, 'scaling_q3': 1.2375,
                'scaling_ad': 0.825 + 1.03125 + 1.2375,  # 3.09375
                'scaling_ap': 0, 'scaling_hp': 0},
            5: {'cd': 6, 'dano_q1': 70, 'dano_q2': 87.5, 'dano_q3': 105,
                'scaling_q1': 0.90, 'scaling_q2': 1.125, 'scaling_q3': 1.35,
                'scaling_ad': 0.90 + 1.125 + 1.35,  # 3.375
                'scaling_ap': 0, 'scaling_hp': 0},
        },
        'cast_time': 0.6,
        'cd_entre_casts': 1.0,
        'sweetspot_bonus': 0.75,
    },
    'W': {
        'levels': {
            1: {'cd': 20, 'dano': 30, 'scaling_ad': 0.40, 'scaling_ap': 0, 'scaling_hp': 0, 'num_aplicacoes': 2},
            2: {'cd': 18, 'dano': 40, 'scaling_ad': 0.40, 'scaling_ap': 0, 'scaling_hp': 0, 'num_aplicacoes': 2},
            3: {'cd': 16, 'dano': 50, 'scaling_ad': 0.40, 'scaling_ap': 0, 'scaling_hp': 0, 'num_aplicacoes': 2},
            4: {'cd': 14, 'dano': 60, 'scaling_ad': 0.40, 'scaling_ap': 0, 'scaling_hp': 0, 'num_aplicacoes': 2},
            5: {'cd': 12, 'dano': 70, 'scaling_ad': 0.40, 'scaling_ap': 0, 'scaling_hp': 0, 'num_aplicacoes': 2},
        },
        'cast_time': 0.25,
        'tether_duration': 1.5,
    },
    'E': {
        'levels': {
            1: {'cd': 9, 'heal_percent': 0.16, 'scaling_ad': 0, 'scaling_ap': 0, 'scaling_hp': 0},
            2: {'cd': 8, 'heal_percent': 0.17, 'scaling_ad': 0, 'scaling_ap': 0, 'scaling_hp': 0},
            3: {'cd': 7, 'heal_percent': 0.18, 'scaling_ad': 0, 'scaling_ap': 0, 'scaling_hp': 0},
            4: {'cd': 6, 'heal_percent': 0.19, 'scaling_ad': 0, 'scaling_ap': 0, 'scaling_hp': 0},
            5: {'cd': 5, 'heal_percent': 0.20, 'scaling_ad': 0, 'scaling_ap': 0, 'scaling_hp': 0},
        },
        'cast_time': 0.0,
        'reseta_aa': True,
    },
    'R': {
        'levels': {
            1: {'cd': 120, 'bonus_ad_percent': 0.20, 'heal_amp': 0.50,
                'scaling_ad': 0, 'scaling_ap': 0, 'scaling_hp': 0,
                'multiplicador_ad': 1.20},
            2: {'cd': 100, 'bonus_ad_percent': 0.30, 'heal_amp': 0.75,
                'scaling_ad': 0, 'scaling_ap': 0, 'scaling_hp': 0,
                'multiplicador_ad': 1.30},
            3: {'cd': 80, 'bonus_ad_percent': 0.40, 'heal_amp': 1.00,
                'scaling_ad': 0, 'scaling_ap': 0, 'scaling_hp': 0,
                'multiplicador_ad': 1.40},
        },
        'cast_time': 0.25,
        'duration': 10,
    }
}

AHRI = {
    'P': {
        'passive_effect': {
            'cura_takedown': [75, 80, 85, 90, 95, 100, 105, 110, 115, 120, 125, 130, 135, 140, 150, 160, 170, 175],
            'scaling_ap_takedown': 0.30,
        }
    },
    'Q': {
        'levels': {
            1: {'cd': 7, 'dano': 35, 'scaling_ap': 0.50},
            2: {'cd': 7, 'dano': 60, 'scaling_ap': 0.50},
            3: {'cd': 7, 'dano': 85, 'scaling_ap': 0.50},
            4: {'cd': 7, 'dano': 110, 'scaling_ap': 0.50},
            5: {'cd': 7, 'dano': 135, 'scaling_ap': 0.50},
        },
        'cast_time': 0.25,
        'type': 'mixed',
    },
    'W': {
        'levels': {
            1: {'cd': 9, 'dano': 40, 'scaling_ap': 0.40},
            2: {'cd': 8, 'dano': 60, 'scaling_ap': 0.40},
            3: {'cd': 7, 'dano': 80, 'scaling_ap': 0.40},
            4: {'cd': 6, 'dano': 100, 'scaling_ap': 0.40},
            5: {'cd': 5, 'dano': 120, 'scaling_ap': 0.40},
        },
        'cast_time': 0.0,
        'type': 'magic',
    },
    'E': {
        'levels': {
            1: {'cd': 12, 'dano': 80, 'scaling_ap': 0.85},
            2: {'cd': 12, 'dano': 120, 'scaling_ap': 0.85},
            3: {'cd': 12, 'dano': 160, 'scaling_ap': 0.85},
            4: {'cd': 12, 'dano': 200, 'scaling_ap': 0.85},
            5: {'cd': 12, 'dano': 240, 'scaling_ap': 0.85},
        },
        'cast_time': 0.25,
        'type': 'magic',
    },
    'R': {
        'levels': {
            1: {'cd': 140, 'dano': 75, 'scaling_ap': 0.35},
            2: {'cd': 120, 'dano': 125, 'scaling_ap': 0.35},
            3: {'cd': 100, 'dano': 175, 'scaling_ap': 0.35},
        },
        'cast_time': 0.0,
        'dash_time': 0.2,
        'dashes_ofensivos': 2,
        'total_dashes_base': 3,
        'dashes_por_kill': 1,
        'type': 'magic',
    }
}

JINX = {
    'P': {
        'passive_effect': {
            'as_per_stack': 0.25,
            'max_stacks': 5,
            'ms_bonus': 1.75,
        }
    },
    'Q': {
        'powpow': {
            'levels': {
                1: {'bonus_as': 0.15},
                2: {'bonus_as': 0.275},
                3: {'bonus_as': 0.40},
                4: {'bonus_as': 0.525},
                5: {'bonus_as': 0.65},
            },
            'max_stacks': 3,
            'dano_percent': 1.0,
        },
        'fishbones': {
            'dano_percent': 1.10,
            'as_penalty': 0.10,
            'bonus_range': [100, 125, 150, 175, 200],
        },
        'cast_time': 0.0,
        'static_cooldown': 0.9,
    },
    'W': {
        'levels': {
            1: {'cd': 8, 'dano': 10, 'scaling_ad': 1.40},
            2: {'cd': 7, 'dano': 60, 'scaling_ad': 1.40},
            3: {'cd': 6, 'dano': 110, 'scaling_ad': 1.40},
            4: {'cd': 5, 'dano': 160, 'scaling_ad': 1.40},
            5: {'cd': 4, 'dano': 210, 'scaling_ad': 1.40},
        },
        'cast_time_base': 0.6,
        'cast_time_min': 0.4,
        'type': 'physical',
    },
    'E': {
        'levels': {
            1: {'cd': 24, 'dano': 90, 'scaling_ap': 1.00},
            2: {'cd': 20.5, 'dano': 140, 'scaling_ap': 1.00},
            3: {'cd': 17, 'dano': 190, 'scaling_ap': 1.00},
            4: {'cd': 13.5, 'dano': 240, 'scaling_ap': 1.00},
            5: {'cd': 10, 'dano': 290, 'scaling_ap': 1.00},
        },
        'cast_time': 0.0,
        'ignorar_dano': True,
        'type': 'magic',
    },
    'R': {
        'levels': {
            1: {'cd': 85, 'dano': 200, 'scaling_ad_bonus': 1.20, 'missing_hp_percent': 0.25},
            2: {'cd': 65, 'dano': 350, 'scaling_ad_bonus': 1.20, 'missing_hp_percent': 0.30},
            3: {'cd': 45, 'dano': 500, 'scaling_ad_bonus': 1.20, 'missing_hp_percent': 0.35},
        },
        'cast_time': 0.6,
        'type': 'physical',
    }
}

ZED = {
    'P': {
        'passive_effect': {
            'dano_percent_hp': [0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.075, 0.075, 0.075, 0.075, 0.075, 0.075, 0.10, 0.10, 0.10, 0.10, 0.10],
            'condicao': 'alvo < 50% HP',
        }
    },
    'Q': {
        'levels': {
            1: {'cd': 6, 'dano': 80, 'scaling_ad_bonus': 1.00},
            2: {'cd': 6, 'dano': 120, 'scaling_ad_bonus': 1.00},
            3: {'cd': 6, 'dano': 160, 'scaling_ad_bonus': 1.00},
            4: {'cd': 6, 'dano': 200, 'scaling_ad_bonus': 1.00},
            5: {'cd': 6, 'dano': 240, 'scaling_ad_bonus': 1.00},
        },
        'cast_time': 0.25,
        'multi_shuriken': 3,
        'dano_total_multiplier': 3.0,
        'type': 'physical',
    },
    'W': {
        'levels': {
            1: {'cd': 20},
            2: {'cd': 19},
            3: {'cd': 18},
            4: {'cd': 17},
            5: {'cd': 16},
        },
        'cast_time': 0.0,
        'type': 'utility',
    },
    'E': {
        'levels': {
            1: {'cd': 5, 'dano': 70, 'scaling_ad_bonus': 0.70},
            2: {'cd': 4.5, 'dano': 92.5, 'scaling_ad_bonus': 0.70},
            3: {'cd': 4, 'dano': 115, 'scaling_ad_bonus': 0.70},
            4: {'cd': 3.5, 'dano': 137.5, 'scaling_ad_bonus': 0.70},
            5: {'cd': 3, 'dano': 160, 'scaling_ad_bonus': 0.70},
        },
        'cast_time': 0.0,
        'type': 'physical',
    },
    'R': {
        'levels': {
            1: {'cd': 120, 'dano_armazenado_percent': 0.25},
            2: {'cd': 110, 'dano_armazenado_percent': 0.40},
            3: {'cd': 100, 'dano_armazenado_percent': 0.55},
        },
        'cast_time': 0.6,
        'duracao_marca': 3,
        'type': 'physical',
    }
}

TAHM_KENCH = {
    'P': {
        'passive_effect': {
            'dano_base': [5, 8, 11, 14, 17, 20, 23, 26, 29, 32, 35, 38, 41, 44, 47, 50, 55, 60],
            'scaling_ap_por_100_hp': 0.0125,
            'scaling_hp_bonus': 0.04,
            'max_stacks': 3,
            'duracao_stacks': 5.0,
            'decay_por_stack': 0.67,
        }
    },
    'Q': {
        'levels': {
            1: {'cd': 7, 'dano': 75, 'scaling_ap': 1.00, 'cura_missing_hp': 0.05, 'cura_base': 10},
            2: {'cd': 6.5, 'dano': 120, 'scaling_ap': 1.00, 'cura_missing_hp': 0.055, 'cura_base': 20},
            3: {'cd': 6, 'dano': 165, 'scaling_ap': 1.00, 'cura_missing_hp': 0.06, 'cura_base': 30},
            4: {'cd': 5.5, 'dano': 210, 'scaling_ap': 1.00, 'cura_missing_hp': 0.065, 'cura_base': 40},
            5: {'cd': 5, 'dano': 255, 'scaling_ap': 1.00, 'cura_missing_hp': 0.07, 'cura_base': 50},
        },
        'cast_time': 0.25,
        'type': 'magic',
    },
    'W': {
        'levels': {
            1: {'cd': 21, 'dano': 100, 'scaling_ap': 1.50, 'refund_cd': 0.40},
            2: {'cd': 20, 'dano': 135, 'scaling_ap': 1.50, 'refund_cd': 0.425},
            3: {'cd': 19, 'dano': 170, 'scaling_ap': 1.50, 'refund_cd': 0.45},
            4: {'cd': 18, 'dano': 205, 'scaling_ap': 1.50, 'refund_cd': 0.475},
            5: {'cd': 17, 'dano': 240, 'scaling_ap': 1.50, 'refund_cd': 0.50},
        },
        'cast_time': 0.0,
        'channel_time': 1.35,
        'delay_local': 0.15,
        'lockout': 0.65,
        'type': 'magic',
    },
    'E': {
        'levels': {
            1: {'cd': 3, 'grey_health_percent': 0.15, 'grey_health_percent_2_inimigos': 0.42},
            2: {'cd': 3, 'grey_health_percent': 0.23, 'grey_health_percent_2_inimigos': 0.44},
            3: {'cd': 3, 'grey_health_percent': 0.31, 'grey_health_percent_2_inimigos': 0.46},
            4: {'cd': 3, 'grey_health_percent': 0.39, 'grey_health_percent_2_inimigos': 0.48},
            5: {'cd': 3, 'grey_health_percent': 0.47, 'grey_health_percent_2_inimigos': 0.50},
        },
        'cast_time': 0.25,
        'max_grey_health_percent': 3.0,
        'shield_duracao': 2.5,
        'type': 'defensive',
    },
    'R': {
        'levels': {
            1: {'cd': 120, 'dano': 100, 'scaling_hp_alvo': 0.15, 'scaling_ap_hp': 0.07},
            2: {'cd': 100, 'dano': 250, 'scaling_hp_alvo': 0.15, 'scaling_ap_hp': 0.07},
            3: {'cd': 80, 'dano': 400, 'scaling_hp_alvo': 0.15, 'scaling_ap_hp': 0.07},
        },
        'cast_time': 0.25,
        'duracao_devour': 3.0,
        'type': 'magic',
    }
}

HABILIDADES_REAIS = {
    'Aatrox': AATROX,
    'Ahri': AHRI,
    'Jinx': JINX,
    'Zed': ZED,
    'Tahm Kench': TAHM_KENCH,
}