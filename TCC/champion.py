"""
CLASSE CHAMPION
===============
Representa um campeão com 30 atributos e cálculos por nível.
Usa a fórmula QUADRÁTICA do LoL (não linear).
"""

class Champion:
    def __init__(self, name, stats_list):
        self.name = name
        
        # 0-3: Health
        self.hp = stats_list[0]
        self.hp_per_level = stats_list[1]
        self.hp5 = stats_list[2]
        self.hp5_per_level = stats_list[3]
        
        # 4-7: Mana/Energy
        self.mp = stats_list[4]
        self.mp_per_level = stats_list[5]
        self.mp5 = stats_list[6]
        self.mp5_per_level = stats_list[7]
        
        # 8-9: Attack Damage
        self.ad = stats_list[8]
        self.ad_per_level = stats_list[9]
        
        # 10-11: Attack Speed
        self.attack_speed = stats_list[10]
        self.attack_speed_per_level = stats_list[11]
        
        # 12-15: Defenses
        self.armor = stats_list[12]
        self.armor_per_level = stats_list[13]
        self.mr = stats_list[14]
        self.mr_per_level = stats_list[15]
        
        # 16-17: Movement & Range
        self.movement_speed = stats_list[16]
        self.attack_range = stats_list[17]
        
        # 18-19: Ability Power
        self.ap = stats_list[18] if len(stats_list) > 18 else 0
        self.ap_per_level = stats_list[19] if len(stats_list) > 19 else 0
        
        # 20-21: Critical Strike
        self.crit_chance = stats_list[20] if len(stats_list) > 20 else 0
        self.crit_damage = stats_list[21] if len(stats_list) > 21 else 200
        
        # 22-23: Lifesteal & Omnivamp
        self.lifesteal = stats_list[22] if len(stats_list) > 22 else 0
        self.omnivamp = stats_list[23] if len(stats_list) > 23 else 0
        
        # 24-25: Physical Penetration
        self.lethality = stats_list[24] if len(stats_list) > 24 else 0
        self.percent_armor_pen = stats_list[25] if len(stats_list) > 25 else 0
        
        # 26-27: Magic Penetration
        self.magic_pen_flat = stats_list[26] if len(stats_list) > 26 else 0
        self.percent_magic_pen = stats_list[27] if len(stats_list) > 27 else 0
        
        # 28-29: Tenacity & Heal/Shield Power
        self.tenacity = stats_list[28] if len(stats_list) > 28 else 0
        self.heal_shield_power = stats_list[29] if len(stats_list) > 29 else 0
    
    def is_melee(self):
        """Retorna True se for corpo a corpo (range ≤ 300)"""
        return self.attack_range <= 300
    
    def get_stats_at_level(self, level):
        """Calcula TODOS os atributos em um nível específico (1-18).
        
        Usa a fórmula QUADRÁTICA do LoL:
        Stat = base + growth × (n - 1) × (0.7025 + 0.0175 × (n - 1))
        """
        n_menos_1 = level - 1
        
        # Fórmula quadrática (fator de crescimento)
        fator = n_menos_1 * (0.7025 + 0.0175 * n_menos_1)
        
        # Attack speed usa fórmula própria (ratio = AS base, aproximação)
        as_bonus = (self.attack_speed_per_level / 100) * fator
        
        return {
            'hp': self.hp + (self.hp_per_level * fator),
            'hp5': self.hp5 + (self.hp5_per_level * fator),
            'mp': self.mp + (self.mp_per_level * fator),
            'mp5': self.mp5 + (self.mp5_per_level * fator),
            'ad': self.ad + (self.ad_per_level * fator),
            'ap': self.ap + (self.ap_per_level * fator),
            'attack_speed': self.attack_speed,          # multiplicador puro (0.625)
            'attack_speed_bonus': as_bonus,             # AS por nível (0.08775)
            'armor': self.armor + (self.armor_per_level * fator),
            'mr': self.mr + (self.mr_per_level * fator),
            'movement_speed': self.movement_speed,
            'attack_range': self.attack_range,
            'crit_chance': self.crit_chance,
            'crit_damage': self.crit_damage,
            'lifesteal': self.lifesteal,
            'omnivamp': self.omnivamp,
            'lethality': self.lethality,
            'percent_armor_pen': self.percent_armor_pen,
            'magic_pen_flat': self.magic_pen_flat,
            'percent_magic_pen': self.percent_magic_pen,
            'tenacity': self.tenacity,
            'heal_shield_power': self.heal_shield_power,
        }


def carregar_campeoes(champions_dict):
    """Transforma o dicionário de listas em dicionário de objetos Champion"""
    campeoes = {}
    for nome, stats in champions_dict.items():
        campeoes[nome] = Champion(nome, stats)
    print(f"✅ {len(campeoes)} campeões carregados com sucesso!")
    return campeoes