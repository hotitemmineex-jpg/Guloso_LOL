"""
CLASSE ITEM - COMPLETO
======================
Representa um item comprável na loja do LoL.
Inclui TODOS os itens da Season 2026 com passivas.
"""

# ==========================================
# CLASSE ITEM (ATUALIZADA PARA SUPORTAR PASSIVAS FUNCIONAIS)
# ==========================================

class Item:
    def __init__(self, name,
                 # Stats ofensivos
                 ad=0, ap=0, attack_speed=0, crit_chance=0,
                 lethality=0, percent_armor_pen=0,
                 magic_pen_flat=0, percent_magic_pen=0,
                 lifesteal=0, omnivamp=0,
                 # Stats defensivos
                 hp=0, armor=0, mr=0,
                 tenacity=0, heal_shield_power=0,
                 # Utilidade
                 ability_haste=0, ultimate_haste=0,
                 movement_speed=0, movement_speed_flat=0,
                 mana=0, mana_regen=0, hp5=0, gold_per_10=0,
                 # Passiva
                 passive_name="",
                 passive_description="",
                 passive_func=None,  # ← FUNÇÃO REAL
                 # Novos campos
                 custo=0,
                 keywords=None,
                 tags=None,
                 build_path=None,
                 builds_into=None,
                 sell_price=0,
                 is_boots=False,
                 midlane_upgrade=None,
                 requires_quest=False):
        
        self.name = name
        self.custo = custo
        self.sell_price = sell_price
        
        # Ofensivos
        self.ad = ad
        self.ap = ap
        self.attack_speed = attack_speed
        self.crit_chance = crit_chance
        self.lethality = lethality
        self.percent_armor_pen = percent_armor_pen
        self.magic_pen_flat = magic_pen_flat
        self.percent_magic_pen = percent_magic_pen
        self.lifesteal = lifesteal
        self.omnivamp = omnivamp
        
        # Defensivos
        self.hp = hp
        self.armor = armor
        self.mr = mr
        self.tenacity = tenacity
        self.heal_shield_power = heal_shield_power
        
        # Utilidade
        self.ability_haste = ability_haste
        self.ultimate_haste = ultimate_haste
        self.movement_speed = movement_speed
        self.movement_speed_flat = movement_speed_flat
        self.mana = mana
        self.mana_regen = mana_regen
        self.hp5 = hp5
        self.gold_per_10 = gold_per_10
        
        # Passiva
        self.passive_name = passive_name
        self.passive_description = passive_description
        self.passive_func = passive_func  # ← FUNÇÃO REAL
        
        # Novos campos
        self.keywords = keywords or []
        self.tags = tags or []
        self.build_path = build_path or []
        self.builds_into = builds_into or []
        self.is_boots = is_boots
        self.midlane_upgrade = midlane_upgrade
        self.requires_quest = requires_quest
    
    def __repr__(self):
        return f"Item('{self.name}')"
    
    def resumo(self):
        atributos = []
        if self.ad: atributos.append(f"AD:{self.ad}")
        if self.ap: atributos.append(f"AP:{self.ap}")
        if self.attack_speed: atributos.append(f"AS:{self.attack_speed*100:.0f}%")
        if self.crit_chance: atributos.append(f"Crit:{self.crit_chance*100:.0f}%")
        if self.lethality: atributos.append(f"Leth:{self.lethality}")
        if self.percent_armor_pen: atributos.append(f"ArmPen:{self.percent_armor_pen*100:.0f}%")
        if self.magic_pen_flat: atributos.append(f"MgPen:{self.magic_pen_flat}")
        if self.percent_magic_pen: atributos.append(f"MgPen%:{self.percent_magic_pen*100:.0f}%")
        if self.lifesteal: atributos.append(f"LS:{self.lifesteal*100:.0f}%")
        if self.omnivamp: atributos.append(f"Omni:{self.omnivamp*100:.0f}%")
        if self.hp: atributos.append(f"HP:{self.hp}")
        if self.armor: atributos.append(f"Arm:{self.armor}")
        if self.mr: atributos.append(f"MR:{self.mr}")
        if self.ability_haste: atributos.append(f"AH:{self.ability_haste}")
        if self.mana: atributos.append(f"Mana:{self.mana}")
        stats_str = ", ".join(atributos) if atributos else "sem stats"
        return f"{self.name} [{self.custo}g]: {stats_str}"


# ==========================================
# FUNÇÕES DE PASSIVA DOS STARTERS
# ==========================================

def passiva_dorans_shield(nivel, missing_hp_percent, melee=True):
    """
    Enduring Focus: Regeneração extra ao tomar dano de campeão.
    Retorna HP5 extra baseado na vida perdida.
    """
    max_regen = 5 if melee else 3.75
    return max_regen * missing_hp_percent

def passiva_dorans_ring_drain(ap, tem_mana=True):
    """
    Drain: Restaura mana por segundo. Se não usa mana, cura.
    Retorna mana/segundo ou cura/segundo.
    """
    if tem_mana:
        return 1.0  # 1 mana/segundo base
    else:
        return 0.45 * 1.0  # 45% do valor como cura

def passiva_dorans_ring_drain_combat(ap, tem_mana=True):
    """Drain em combate (ao danificar campeão)"""
    if tem_mana:
        return 2.0  # 2 mana/segundo
    else:
        return 0.45 * 2.0  # 45% como cura

def passiva_dark_seal_ap(stacks=0):
    """
    Glory: +4 AP por stack.
    stacks: 0 a 10
    """
    return stacks * 4

def passiva_tear_mana(cargas_usadas=0):
    """
    Manaflow: +3 mana por carga gasta (abilitando aliado/inimigo).
    cargas_usadas: quantas cargas já foram consumidas
    """
    return cargas_usadas * 3

def passiva_tear_mana_champion(cargas_usadas=0):
    """Manaflow: +6 mana quando usa em campeão"""
    return cargas_usadas * 6

def passiva_cull_on_hit():
    """
    Cull: +3 de vida ao acertar ataques básicos (on-hit).
    """
    return 3

def passiva_cull_gold(minions_mortos=0):
    """
    Reap: +1g por minion até 100.
    Retorna ouro extra ganho.
    """
    return min(minions_mortos, 100)

def passiva_cull_bonus(minions_mortos=0):
    """Reap: ao atingir 100 minions, +350g extra"""
    return 350 if minions_mortos >= 100 else 0

def passiva_world_atlas_gold_melee():
    """Shared Riches: ouro ao danificar campeão (melee)"""
    return 22

def passiva_world_atlas_gold_ranged():
    """Shared Riches: ouro ao danificar campeão (ranged)"""
    return 20

def passiva_world_atlas_gold_minion():
    """Shared Riches: ouro ao matar minion perto de aliado"""
    return 15


# ==========================================
# STARTER ITEMS (COM PASSIVAS FUNCIONAIS)
# ==========================================

DORANS_BLADE = Item("Doran's Blade",
    custo=450, sell_price=180,
    ad=10, hp=80, omnivamp=0.025,
    keywords=['starter'],
    tags=['ad', 'health', 'omnivamp', 'fighter', 'marksman', 'assassin'],
    passive_name="Limited to 1 Starter item")

DORANS_BOW = Item("Doran's Bow",
    custo=400, sell_price=160,
    ad=8, attack_speed=0.15, omnivamp=0.015,
    keywords=['starter'],
    tags=['ad', 'attack_speed', 'omnivamp', 'marksman'],
    passive_name="Limited to 1 Starter item")

DORANS_RING = Item("Doran's Ring",
    custo=400, sell_price=160,
    ap=18, hp=90,
    keywords=['starter', 'drain'],
    tags=['ap', 'health', 'mana', 'mage'],
    passive_name="Drain",
    passive_description="Restaura 1 mana/segundo (2 em combate). Se não usa mana, cura 45% do valor.",
    passive_func=passiva_dorans_ring_drain)

DORANS_SHIELD = Item("Doran's Shield",
    custo=450, sell_price=180,
    hp=110, hp5=4,
    keywords=['starter', 'enduring_focus'],
    tags=['health', 'fighter', 'marksman', 'assassin', 'mage', 'tank'],
    passive_name="Enduring Focus",
    passive_description="Após tomar dano de campeão: +HP5 baseado na vida perdida (0-5 melee / 0-3.75 ranged).",
    passive_func=passiva_dorans_shield)

DORANS_HELM = Item("Doran's Helm",
    custo=450, sell_price=180,
    armor=8, mr=8, hp=150,
    keywords=['starter'],
    tags=['armor', 'magic_resist', 'health', 'tank'],
    passive_name="Limited to 1 Starter item")

CULL = Item("Cull",
    custo=450, sell_price=180,
    ad=7,
    keywords=['reap'],
    tags=['starter', 'ad', 'on_hit', 'lifesteal', 'fighter', 'marksman', 'assassin'],
    passive_name="Reap + On-Hit Heal",
    passive_description="+1g por minion (máx 100g). Após 100 minions: +350g. +3 HP on-hit em ataques básicos.",
    passive_func=passiva_cull_on_hit)

DARK_SEAL = Item("Dark Seal",
    custo=350, sell_price=140,
    ap=15, hp=50,
    keywords=['glory'],
    tags=['starter', 'ap', 'health', 'mage'],
    builds_into=['Mejai Soulstealer'],
    passive_name="Glory",
    passive_description="+2 stacks por kill, +1 por assist (máx 10). +4 AP por stack. Perde 5 stacks ao morrer.",
    passive_func=passiva_dark_seal_ap)

TEAR = Item("Tear of the Goddess",
    custo=400, sell_price=280,
    mana=240,
    keywords=['manaflow'],
    tags=['mana', 'mage', 'marksman'],
    builds_into=['Archangel Staff', 'Manamune', 'Whispering Circlet', 'Winter Approach'],
    passive_name="Manaflow",
    passive_description="Ganha carga a cada 8s (máx 4). +3 mana ao usar habilidade (+6 em campeão). Máx 360 mana bônus.",
    passive_func=passiva_tear_mana)

WORLD_ATLAS = Item("World Atlas",
    custo=400, sell_price=0,
    hp=30, mana_regen=0.25, gold_per_10=3,
    keywords=['starter', 'support_quest'],
    tags=['support', 'health', 'mana', 'mage'],
    builds_into=['Runic Compass'],
    passive_name="Support Quest + Shared Riches",
    passive_description="Ganha cargas a cada 20s (máx 3). +15g ao matar minion perto de aliado. +22g(melee)/+20g(ranged) ao danificar campeão.",
    passive_func=passiva_world_atlas_gold_melee)


# ==========================================
# ITEM DATABASE - STARTERS
# ==========================================

ITEM_DATABASE_STARTERS = {
    "Doran's Blade": DORANS_BLADE,
    "Doran's Bow": DORANS_BOW,
    "Doran's Ring": DORANS_RING,
    "Doran's Shield": DORANS_SHIELD,
    "Doran's Helm": DORANS_HELM,
    "Cull": CULL,
    "Dark Seal": DARK_SEAL,
    "Tear of the Goddess": TEAR,
    "World Atlas": WORLD_ATLAS,
}
# ==========================================
# FUNÇÕES DE PASSIVA DAS BOTAS
# ==========================================

def passiva_plating(dano_basico_recebido):
    """
    Plated Steelcaps / Armored Advance: Reduz dano básico em 10%.
    """
    return dano_basico_recebido * 0.10

def passiva_fleetfooted(slow_percent):
    """
    Boots of Swiftness / Swiftmarch: Reduz slow em 25% ou 40%.
    """
    return slow_percent

def passiva_slay_omnivamp(stacks=0):
    """
    Gluttonous Greaves / Immortal Path: +0.6% omnivamp por stack (máx 10 = 6%).
    """
    return 0.04 + (0.006 * stacks)

def passiva_noxian_endurance(nivel, bonus_hp):
    """
    Armored Advance: Shield físico ao tomar dano físico (100-200 + 8% bonus HP).
    """
    shield_base = 100 + (100 * (nivel - 1) / 17)  # 100 a 200
    return shield_base + (bonus_hp * 0.08)

def passiva_noxian_persistence(nivel, bonus_hp):
    """
    Chainlaced Crushers: Shield mágico ao tomar dano mágico (100-200 + 8% bonus HP).
    """
    shield_base = 100 + (100 * (nivel - 1) / 17)
    return shield_base + (bonus_hp * 0.08)

def passiva_now_and_forever_dano(hp_percent):
    """
    Immortal Path: +5% dano acima de 50% HP.
    """
    return 0.05 if hp_percent >= 0.50 else 0

def passiva_now_and_forever_heal(hp_percent):
    """
    Immortal Path: +15% healing/shielding abaixo de 50% HP.
    """
    return 0.15 if hp_percent < 0.50 else 0

def passiva_noxian_fervor(ms_total):
    """
    Swiftmarch: Ganha adaptive force = 5% do MS total.
    """
    return ms_total * 0.05

def passiva_ionian_insight():
    """Ionian Boots: +10 summoner spell haste."""
    return 10

def passiva_crimson_lucidity():
    """Crimson Lucidity: +20 summoner spell haste."""
    return 20

def passiva_noxian_haste(melee=True):
    """Crimson Lucidity: +10% MS (melee) / +8% MS (ranged) ao buffar/danificar."""
    return 0.10 if melee else 0.08

def passiva_gunmetal_greaves_lifesteal():
    """Gunmetal Greaves: +5% lifesteal."""
    return 0.05


# ==========================================
# BOOTS (15 itens)
# ==========================================

BOOTS = Item("Boots",
    custo=300, sell_price=210,
    movement_speed_flat=25,
    keywords=['boots'],
    tags=['basic', 'movement', 'boots'],
    is_boots=True)

BERSERKERS_GREAVES = Item("Berserker's Greaves",
    custo=1100, sell_price=770,
    attack_speed=0.3, movement_speed_flat=45,
    keywords=['boots'],
    tags=['attack_speed', 'movement', 'boots'],
    build_path=['Boots', 'Dagger', 'Dagger'],
    is_boots=True,
    midlane_upgrade='Gunmetal Greaves')

BOOTS_OF_SWIFTNESS = Item("Boots of Swiftness",
    custo=1000, sell_price=700,
    movement_speed_flat=55,
    keywords=['boots', 'fleetfooted'],
    tags=['movement', 'boots'],
    build_path=['Boots'],
    is_boots=True,
    midlane_upgrade='Swiftmarch',
    passive_name="Fleetfooted",
    passive_description="25% slow resist.",
    passive_func=passiva_fleetfooted)

GLUTTONOUS_GREAVES = Item("Gluttonous Greaves",
    custo=1000, sell_price=700,
    omnivamp=0.04, movement_speed_flat=45,
    keywords=['boots', 'slay'],
    tags=['movement', 'omnivamp', 'boots'],
    build_path=['Boots'],
    is_boots=True,
    midlane_upgrade='Immortal Path',
    passive_name="Slay",
    passive_description="+0.6% omnivamp por takedown (máx 10 stacks = 6%).",
    passive_func=passiva_slay_omnivamp)

IONIAN_BOOTS = Item("Ionian Boots of Lucidity",
    custo=900, sell_price=630,
    ability_haste=10, movement_speed_flat=45,
    keywords=['boots', 'ionian_insight'],
    tags=['ability_haste', 'movement', 'boots'],
    build_path=['Boots', 'Glowing Mote'],
    is_boots=True,
    midlane_upgrade='Crimson Lucidity',
    passive_name="Ionian Insight",
    passive_description="+10 summoner spell haste.",
    passive_func=passiva_ionian_insight)

MERCURY_TREADS = Item("Mercury's Treads",
    custo=1250, sell_price=875,
    mr=20, tenacity=0.30, movement_speed_flat=45,
    keywords=['boots'],
    tags=['magic_resist', 'tenacity', 'movement', 'boots'],
    build_path=['Boots', 'Null-Magic Mantle'],
    is_boots=True,
    midlane_upgrade='Chainlaced Crushers')

PLATED_STEELCAPS = Item("Plated Steelcaps",
    custo=1200, sell_price=840,
    armor=25, movement_speed_flat=45,
    keywords=['boots', 'plating'],
    tags=['armor', 'movement', 'boots'],
    build_path=['Boots', 'Cloth Armor'],
    is_boots=True,
    midlane_upgrade='Armored Advance',
    passive_name="Plating",
    passive_description="Reduz dano básico recebido em 10%.",
    passive_func=passiva_plating)

SORCERER_SHOES = Item("Sorcerer's Shoes",
    custo=1100, sell_price=770,
    magic_pen_flat=12, movement_speed_flat=45,
    keywords=['boots'],
    tags=['magic_pen', 'movement', 'boots'],
    build_path=['Boots'],
    is_boots=True,
    midlane_upgrade="Spellslinger's Shoes")

# MIDLANE UPGRADES
ARMORED_ADVANCE = Item("Armored Advance",
    custo=1200, sell_price=840,
    armor=35, movement_speed_flat=45,
    keywords=['boots', 'plating', 'noxian_endurance'],
    tags=['armor', 'movement', 'boots', 'midlane'],
    build_path=['Plated Steelcaps'],
    is_boots=True, requires_quest=True,
    passive_name="Plating + Noxian Endurance",
    passive_description="Reduz dano básico em 10%. Shield físico ao tomar dano físico (15s CD).",
    passive_func=passiva_noxian_endurance)

CHAINLACED_CRUSHERS = Item("Chainlaced Crushers",
    custo=1250, sell_price=875,
    mr=30, tenacity=0.30, movement_speed_flat=45,
    keywords=['boots', 'noxian_persistence'],
    tags=['magic_resist', 'tenacity', 'movement', 'boots', 'midlane'],
    build_path=["Mercury's Treads"],
    is_boots=True, requires_quest=True,
    passive_name="Noxian Persistence",
    passive_description="Shield mágico ao tomar dano mágico (15s CD).",
    passive_func=passiva_noxian_persistence)

CRIMSON_LUCIDITY = Item("Crimson Lucidity",
    custo=900, sell_price=630,
    ability_haste=20, movement_speed_flat=45,
    keywords=['boots', 'ionian_lucidity', 'noxian_haste'],
    tags=['ability_haste', 'movement', 'boots', 'midlane'],
    build_path=['Ionian Boots of Lucidity'],
    is_boots=True, requires_quest=True,
    passive_name="Ionian Lucidity + Noxian Haste",
    passive_description="+20 summoner spell haste. +10% MS (melee) ao buffar/danificar campeão.",
    passive_func=passiva_crimson_lucidity)

GUNMETAL_GREAVES = Item("Gunmetal Greaves",
    custo=1100, sell_price=770,
    attack_speed=0.40, lifesteal=0.05, movement_speed_flat=45,
    keywords=['boots'],
    tags=['attack_speed', 'lifesteal', 'movement', 'boots', 'midlane'],
    build_path=["Berserker's Greaves"],
    is_boots=True, requires_quest=True,
    passive_name="Gunmetal Lifesteal",
    passive_description="+5% lifesteal.",
    passive_func=passiva_gunmetal_greaves_lifesteal)

IMMORTAL_PATH = Item("Immortal Path",
    custo=1000, sell_price=700,
    omnivamp=0.04, movement_speed_flat=45,
    keywords=['boots', 'slay', 'now_and_forever'],
    tags=['movement', 'omnivamp', 'boots', 'midlane'],
    build_path=['Gluttonous Greaves'],
    is_boots=True, requires_quest=True,
    passive_name="Slay + Now and Forever",
    passive_description="+0.6% omnivamp por stack. +5% dano acima de 50% HP; +15% heal/shield abaixo de 50% HP.",
    passive_func=passiva_slay_omnivamp)

SPELLSLINGER_SHOES = Item("Spellslinger's Shoes",
    custo=1100, sell_price=770,
    magic_pen_flat=18, percent_magic_pen=0.08, movement_speed_flat=45,
    keywords=['boots'],
    tags=['magic_pen', 'movement', 'boots', 'midlane'],
    build_path=["Sorcerer's Shoes"],
    is_boots=True, requires_quest=True,
    passive_name="Spellslinger's Penetration",
    passive_description="+18 magic pen flat + 8% magic pen.")

SWIFTMARCH = Item("Swiftmarch",
    custo=1000, sell_price=700,
    movement_speed_flat=65,
    keywords=['boots', 'fleetfooted', 'noxian_fervor'],
    tags=['movement', 'boots', 'midlane'],
    build_path=['Boots of Swiftness'],
    is_boots=True, requires_quest=True,
    passive_name="Fleetfooted + Noxian Fervor",
    passive_description="40% slow resist. +Adaptive force = 5% MS total.",
    passive_func=passiva_noxian_fervor)


# ==========================================
# ITEM DATABASE - BOOTS
# ==========================================

ITEM_DATABASE_BOOTS = {
    "Boots": BOOTS,
    "Berserker's Greaves": BERSERKERS_GREAVES,
    "Boots of Swiftness": BOOTS_OF_SWIFTNESS,
    "Gluttonous Greaves": GLUTTONOUS_GREAVES,
    "Ionian Boots of Lucidity": IONIAN_BOOTS,
    "Mercury's Treads": MERCURY_TREADS,
    "Plated Steelcaps": PLATED_STEELCAPS,
    "Sorcerer's Shoes": SORCERER_SHOES,
    "Armored Advance": ARMORED_ADVANCE,
    "Chainlaced Crushers": CHAINLACED_CRUSHERS,
    "Crimson Lucidity": CRIMSON_LUCIDITY,
    "Gunmetal Greaves": GUNMETAL_GREAVES,
    "Immortal Path": IMMORTAL_PATH,
    "Spellslinger's Shoes": SPELLSLINGER_SHOES,
    "Swiftmarch": SWIFTMARCH,
}

# ==========================================
# BASIC ITEMS (15 itens)
# ==========================================

AMPLIFYING_TOME = Item("Amplifying Tome",
    custo=400, sell_price=280,
    ap=20,
    keywords=[],
    tags=['basic', 'ap', 'mage'])

BF_SWORD = Item("B.F. Sword",
    custo=1300, sell_price=910,
    ad=40,
    keywords=[],
    tags=['basic', 'ad', 'fighter', 'marksman', 'assassin'])

BLASTING_WAND = Item("Blasting Wand",
    custo=850, sell_price=595,
    ap=45,
    keywords=[],
    tags=['basic', 'ap', 'mage'])

CLOAK_OF_AGILITY = Item("Cloak of Agility",
    custo=600, sell_price=420,
    crit_chance=0.15,
    keywords=[],
    tags=['basic', 'crit', 'marksman'])

CLOTH_ARMOR = Item("Cloth Armor",
    custo=300, sell_price=210,
    armor=15,
    keywords=[],
    tags=['basic', 'armor', 'tank'])

DAGGER = Item("Dagger",
    custo=250, sell_price=175,
    attack_speed=0.10,
    keywords=[],
    tags=['basic', 'attack_speed', 'marksman'])

FAERIE_CHARM = Item("Faerie Charm",
    custo=200, sell_price=140,
    mana_regen=0.50,
    keywords=[],
    tags=['basic', 'mana', 'mage', 'support'])

GLOWING_MOTE = Item("Glowing Mote",
    custo=250, sell_price=175,
    ability_haste=5,
    keywords=[],
    tags=['basic', 'ability_haste'])

LONG_SWORD = Item("Long Sword",
    custo=350, sell_price=245,
    ad=10,
    keywords=[],
    tags=['basic', 'ad', 'fighter', 'marksman', 'assassin'])

NEEDLESSLY_LARGE_ROD = Item("Needlessly Large Rod",
    custo=1200, sell_price=840,
    ap=65,
    keywords=[],
    tags=['basic', 'ap', 'mage'])

NULL_MAGIC_MANTLE = Item("Null-Magic Mantle",
    custo=400, sell_price=280,
    mr=20,
    keywords=[],
    tags=['basic', 'magic_resist', 'tank'])

PICKAXE = Item("Pickaxe",
    custo=875, sell_price=612,
    ad=25,
    keywords=[],
    tags=['basic', 'ad', 'fighter', 'marksman', 'assassin'])

REJUVENATION_BEAD = Item("Rejuvenation Bead",
    custo=300, sell_price=210,
    hp5=1.0,
    keywords=[],
    tags=['basic', 'health', 'tank'])

RUBY_CRYSTAL = Item("Ruby Crystal",
    custo=400, sell_price=280,
    hp=150,
    keywords=[],
    tags=['basic', 'health', 'tank'])

SAPPHIRE_CRYSTAL = Item("Sapphire Crystal",
    custo=300, sell_price=210,
    mana=300,
    keywords=[],
    tags=['basic', 'mana', 'mage'])


# ==========================================
# ITEM DATABASE - BASIC
# ==========================================

ITEM_DATABASE_BASIC = {
    "Amplifying Tome": AMPLIFYING_TOME,
    "B.F. Sword": BF_SWORD,
    "Blasting Wand": BLASTING_WAND,
    "Cloak of Agility": CLOAK_OF_AGILITY,
    "Cloth Armor": CLOTH_ARMOR,
    "Dagger": DAGGER,
    "Faerie Charm": FAERIE_CHARM,
    "Glowing Mote": GLOWING_MOTE,
    "Long Sword": LONG_SWORD,
    "Needlessly Large Rod": NEEDLESSLY_LARGE_ROD,
    "Null-Magic Mantle": NULL_MAGIC_MANTLE,
    "Pickaxe": PICKAXE,
    "Rejuvenation Bead": REJUVENATION_BEAD,
    "Ruby Crystal": RUBY_CRYSTAL,
    "Sapphire Crystal": SAPPHIRE_CRYSTAL,
}

# ==========================================
# FUNÇÕES DE PASSIVA DOS ÉPICOS
# ==========================================

def passiva_immolate(bonus_hp):
    """Bami's Cinder: 15 (+0% bonus HP) magic damage por segundo em área"""
    return 15

def passiva_thorns():
    """Bramble Vest: 10 magic damage ao ser atingido por AA"""
    return 10

def passiva_eternity_mana(dano_pre_mitigacao):
    """Catalyst: Restaura 10% do dano pré-mitigação como mana"""
    return dano_pre_mitigacao * 0.10

def passiva_eternity_heal(mana_gasta):
    """Catalyst: Cura 0-20 baseado na mana gasta"""
    return min(20, mana_gasta * 0.20)

def passiva_madness(stacks=3):
    """Haunting Guise: +2% dano por stack (máx 3 = 6%)"""
    return min(stacks, 3) * 0.02

def passiva_lifeline_shield(nivel, melee=True):
    """Hexdrinker: Shield mágico (110-280 melee / 82.5-210 ranged)"""
    if melee:
        return 110 + (170 * (nivel - 1) / 17)
    return 82.5 + (127.5 * (nivel - 1) / 17)

def passiva_revved():
    """Hextech Alternator: 65 bonus magic damage (40s CD)"""
    return 65

def passiva_rage(melee=True):
    """Phage: MS ao atacar (20 melee / 10 ranged)"""
    return 20 if melee else 10

def passiva_sting():
    """Recurve Bow: 15 bonus physical damage on-hit"""
    return 15

def passiva_bullseye():
    """Scout's Slingshot: 40 bonus magic damage (40s CD)"""
    return 40

def passiva_spellblade_sheen(ad_base):
    """Sheen: 100% base AD bonus physical damage"""
    return ad_base * 1.0

def passiva_cleave(ad, melee=True):
    """Tiamat: 40% AD (melee) / 20% AD (ranged) em área"""
    return ad * (0.40 if melee else 0.20)

def passiva_crescent(ad):
    """Tiamat Active: 75% AD em área"""
    return ad * 0.75

def passiva_rock_solid(dano_recebido):
    """Warden's Mail: Reduz dano básico em 15 (máx 20%)"""
    return min(15, dano_recebido * 0.20)

def passiva_inflame():
    """Fated Ashes: 15 magic damage over 3s (2.5 por 0.5s)"""
    return 15


# ==========================================
# EPIC ITEMS (45 itens)
# ==========================================

AETHER_WISP = Item("Aether Wisp",
    custo=900, sell_price=630,
    ap=30, movement_speed=0.04,
    keywords=[],
    tags=['epic', 'ap', 'movement', 'mage'],
    build_path=['Amplifying Tome'])

BAMIS_CINDER = Item("Bami's Cinder",
    custo=900, sell_price=630,
    hp=150, ability_haste=5,
    keywords=['immolate'],
    tags=['epic', 'health', 'ability_haste', 'tank'],
    build_path=['Ruby Crystal', 'Glowing Mote'],
    builds_into=['Hollow Radiance', 'Sunfire Aegis'],
    passive_name="Immolate",
    passive_description="15 magic damage/segundo em área (3s). 150% em minions, 200% em monstros.",
    passive_func=passiva_immolate)

BANDLEGLASS_MIRROR = Item("Bandleglass Mirror",
    custo=900, sell_price=630,
    ap=20, ability_haste=10, mana_regen=1.0,
    keywords=[],
    tags=['epic', 'ap', 'ability_haste', 'mana', 'support'],
    build_path=['Faerie Charm', 'Amplifying Tome', 'Glowing Mote'],
    builds_into=['Echoes of Helia', 'Imperial Mandate', 'Moonstone Renewer', "Shurelya's Battlesong"])

BLIGHTING_JEWEL = Item("Blighting Jewel",
    custo=1100, sell_price=770,
    ap=25, percent_magic_pen=0.13,
    keywords=['blight'],
    tags=['epic', 'ap', 'magic_pen', 'mage'],
    build_path=['Amplifying Tome'],
    builds_into=['Cryptbloom', 'Void Staff'])

BRAMBLE_VEST = Item("Bramble Vest",
    custo=800, sell_price=560,
    armor=30,
    keywords=['thorns', 'grievous_wounds'],
    tags=['epic', 'armor', 'grievous_wounds', 'tank'],
    build_path=['Cloth Armor', 'Cloth Armor'],
    builds_into=['Thornmail'],
    passive_name="Thorns",
    passive_description="10 magic damage ao ser atingido por AA. Grievous Wounds por 3s.",
    passive_func=passiva_thorns)

CATALYST_OF_AEONS = Item("Catalyst of Aeons",
    custo=1300, sell_price=910,
    hp=300, mana=375,
    keywords=['eternity'],
    tags=['epic', 'health', 'mana', 'mage'],
    build_path=['Ruby Crystal', 'Ruby Crystal', 'Sapphire Crystal'],
    builds_into=['Rod of Ages'],
    passive_name="Eternity",
    passive_description="Restaura 10% do dano pré-mitigação como mana. Cura 0-20 por habilidade.",
    passive_func=passiva_eternity_mana)

CAULFIELDS_WARHAMMER = Item("Caulfield's Warhammer",
    custo=1050, sell_price=735,
    ad=20, ability_haste=10,
    keywords=[],
    tags=['epic', 'ad', 'ability_haste', 'fighter', 'marksman', 'assassin'],
    build_path=['Long Sword', 'Glowing Mote', 'Long Sword'],
    builds_into=['Axiom Arc', 'Chempunk Chainsword', "Death's Dance", 'Eclipse', 
                 'Endless Hunger', 'Essence Reaver', 'Hubris', 'Manamune',
                 'Maw of Malmortius', 'Ravenous Hydra', "Serylda's Grudge", 
                 'Sundered Sky', 'Umbral Glaive'])

CHAIN_VEST = Item("Chain Vest",
    custo=800, sell_price=560,
    armor=40,
    keywords=[],
    tags=['epic', 'armor', 'tank'],
    build_path=['Cloth Armor'],
    builds_into=["Dead Man's Plate", 'Iceborn Gauntlet', "Jak'Sho", "Knight's Vow",
                 'Sunfire Aegis', 'Thornmail', 'Unending Despair'])

CRYSTALLINE_BRACER = Item("Crystalline Bracer",
    custo=800, sell_price=560,
    hp=200, hp5=1.0,
    keywords=[],
    tags=['epic', 'health', 'tank', 'support'],
    build_path=['Ruby Crystal', 'Rejuvenation Bead'],
    builds_into=['Heartsteel', "Warmog's Armor"])

EXECUTIONERS_CALLING = Item("Executioner's Calling",
    custo=800, sell_price=560,
    ad=15,
    keywords=['grievous_wounds'],
    tags=['epic', 'ad', 'grievous_wounds', 'fighter', 'marksman', 'assassin'],
    build_path=['Long Sword'],
    builds_into=['Chempunk Chainsword', 'Mortal Reminder'],
    passive_name="Grievous Wounds",
    passive_description="Dano físico aplica Grievous Wounds por 3s.")

FATED_ASHES = Item("Fated Ashes",
    custo=900, sell_price=630,
    ap=30,
    keywords=['inflame'],
    tags=['epic', 'ap', 'mage'],
    build_path=['Amplifying Tome'],
    builds_into=['Blackfire Torch', "Liandry's Torment"],
    passive_name="Inflame",
    passive_description="15 magic damage over 3s (2.5 por 0.5s). +7.5 por tick em monstros.",
    passive_func=passiva_inflame)

FIENDISH_CODEX = Item("Fiendish Codex",
    custo=850, sell_price=595,
    ap=25, ability_haste=10,
    keywords=[],
    tags=['epic', 'ap', 'ability_haste', 'mage'],
    build_path=['Amplifying Tome', 'Glowing Mote'],
    builds_into=["Archangel's Staff", "Bloodletter's Curse", 'Cosmic Drive', 'Cryptbloom',
                 'Hextech Rocketbelt', 'Horizon Focus', "Nashor's Tooth", 'Redemption',
                 'Riftmaker', 'Staff of Flowing Water'])

FORBIDDEN_IDOL = Item("Forbidden Idol",
    custo=600, sell_price=420,
    mana_regen=0.50, heal_shield_power=0.08,
    keywords=[],
    tags=['epic', 'mana', 'heal_shield', 'support'],
    build_path=['Faerie Charm'],
    builds_into=['Ardent Censer', 'Dawncore', "Mikael's Blessing", 'Redemption',
                 'Staff of Flowing Water', 'Whispering Circlet'])

GIANTS_BELT = Item("Giant's Belt",
    custo=900, sell_price=630,
    hp=350,
    keywords=[],
    tags=['epic', 'health', 'fighter', 'mage', 'tank'],
    build_path=['Ruby Crystal'],
    builds_into=['Chempunk Chainsword', 'Heartsteel', "Jak'Sho", 'Protoplasm Harness',
                 "Randuin's Omen", "Rylai's Crystal Scepter", 'Titanic Hydra',
                 "Warmog's Armor", "Winter's Approach"])

GLACIAL_BUCKLER = Item("Glacial Buckler",
    custo=900, sell_price=630,
    armor=25, mana=300, ability_haste=10,
    keywords=[],
    tags=['epic', 'armor', 'mana', 'ability_haste', 'tank', 'support'],
    build_path=['Cloth Armor', 'Sapphire Crystal', 'Glowing Mote'],
    builds_into=['Frozen Heart'])

HAUNTING_GUISE = Item("Haunting Guise",
    custo=1300, sell_price=910,
    ap=30, hp=200,
    keywords=['madness'],
    tags=['epic', 'ap', 'health', 'mage'],
    build_path=['Amplifying Tome', 'Ruby Crystal'],
    builds_into=["Bloodletter's Curse", "Liandry's Torment", 'Riftmaker'],
    passive_name="Madness",
    passive_description="+2% dano por segundo em combate (máx 6%).",
    passive_func=passiva_madness)

HEARTHBOUND_AXE = Item("Hearthbound Axe",
    custo=1200, sell_price=840,
    ad=20, attack_speed=0.20,
    keywords=[],
    tags=['epic', 'ad', 'attack_speed', 'fighter'],
    build_path=['Long Sword', 'Dagger', 'Long Sword'],
    builds_into=['Kraken Slayer', 'Terminus', 'Trinity Force'])

HEXDRINKER = Item("Hexdrinker",
    custo=1300, sell_price=910,
    ad=25, mr=25,
    keywords=['lifeline'],
    tags=['epic', 'ad', 'magic_resist', 'fighter', 'marksman', 'assassin'],
    build_path=['Long Sword', 'Null-Magic Mantle', 'Long Sword'],
    builds_into=['Maw of Malmortius'],
    passive_name="Lifeline",
    passive_description="Shield mágico ao cair abaixo de 30% HP (90s CD).",
    passive_func=passiva_lifeline_shield)

HEXTECH_ALTERNATOR = Item("Hextech Alternator",
    custo=1100, sell_price=770,
    ap=45,
    keywords=['revved'],
    tags=['epic', 'ap', 'mage'],
    build_path=['Amplifying Tome', 'Amplifying Tome'],
    builds_into=['Hextech Gunblade', 'Hextech Rocketbelt', "Luden's Echo", 'Shadowflame', 'Stormsurge'],
    passive_name="Revved",
    passive_description="65 bonus magic damage ao danificar campeão (40s CD).",
    passive_func=passiva_revved)

KINDLEGEM = Item("Kindlegem",
    custo=800, sell_price=560,
    hp=200, ability_haste=10,
    keywords=[],
    tags=['epic', 'health', 'ability_haste', 'fighter', 'tank', 'support'],
    build_path=['Ruby Crystal', 'Glowing Mote'],
    builds_into=['Abyssal Mask', 'Bandlepipes', 'Black Cleaver', 'Cosmic Drive', 'Dusk and Dawn',
                 'Echoes of Helia', "Knight's Vow", 'Locket of the Iron Solari', "Mikael's Blessing",
                 'Moonstone Renewer', 'Morellonomicon', 'Protoplasm Harness', 'Spirit Visage',
                 'Unending Despair', "Winter's Approach", "Zeke's Convergence"])

LAST_WHISPER = Item("Last Whisper",
    custo=1450, sell_price=1015,
    ad=20, percent_armor_pen=0.18,
    keywords=['fatality'],
    tags=['epic', 'ad', 'armor_pen', 'fighter', 'marksman', 'assassin'],
    build_path=['Long Sword', 'Long Sword'],
    builds_into=["Lord Dominik's Regards", 'Mortal Reminder', "Serylda's Grudge"])

LOST_CHAPTER = Item("Lost Chapter",
    custo=1200, sell_price=840,
    ap=40, mana=300, ability_haste=10,
    keywords=['enlighten'],
    tags=['epic', 'ap', 'mana', 'ability_haste', 'mage'],
    build_path=['Amplifying Tome', 'Sapphire Crystal', 'Glowing Mote'],
    builds_into=['Actualizer', "Archangel's Staff", 'Blackfire Torch', "Luden's Echo", 'Malignance'],
    passive_name="Enlighten",
    passive_description="Ao upar: restaura 20% da mana máxima em 3s.")

NEGATRON_CLOAK = Item("Negatron Cloak",
    custo=850, sell_price=595,
    mr=45,
    keywords=[],
    tags=['epic', 'magic_resist', 'tank'],
    build_path=['Null-Magic Mantle'],
    builds_into=['Abyssal Mask', 'Force of Nature', "Jak'Sho", 'Kaenic Rookern', "Wit's End"])

NOONQUIVER = Item("Noonquiver",
    custo=1300, sell_price=910,
    ad=15, crit_chance=0.20,
    keywords=[],
    tags=['epic', 'ad', 'crit', 'marksman'],
    build_path=['Long Sword', 'Cloak of Agility'],
    builds_into=['Hexoptics C44', 'Immortal Shieldbow', "Lord Dominik's Regards"])

OBLIVION_ORB = Item("Oblivion Orb",
    custo=800, sell_price=560,
    ap=25,
    keywords=['grievous_wounds'],
    tags=['epic', 'ap', 'grievous_wounds', 'mage', 'support'],
    build_path=['Amplifying Tome'],
    builds_into=['Morellonomicon'],
    passive_name="Grievous Wounds",
    passive_description="Dano mágico aplica Grievous Wounds por 3s.")

PHAGE = Item("Phage",
    custo=1100, sell_price=770,
    ad=15, hp=200,
    keywords=['rage'],
    tags=['epic', 'ad', 'health', 'fighter', 'tank'],
    build_path=['Ruby Crystal', 'Long Sword'],
    builds_into=['Black Cleaver', 'Experimental Hexplate', 'Stridebreaker', 'Trinity Force'],
    passive_name="Rage",
    passive_description="+20 MS (melee) / +10 MS (ranged) por 2s ao atacar.",
    passive_func=passiva_rage)

QUICKSILVER_SASH = Item("Quicksilver Sash",
    custo=1300, sell_price=910,
    mr=30,
    keywords=['quicksilver'],
    tags=['epic', 'magic_resist', 'active', 'fighter', 'marksman', 'assassin'],
    build_path=['Null-Magic Mantle'],
    builds_into=['Mercurial Scimitar'],
    passive_name="Quicksilver",
    passive_description="Ativo: Remove todos os CC (exceto Airborne) (90s CD).")

RECTRIX = Item("Rectrix",
    custo=775, sell_price=542,
    ad=15, movement_speed=0.04,
    keywords=[],
    tags=['epic', 'ad', 'movement', 'fighter', 'assassin'],
    build_path=['Long Sword'],
    builds_into=['Kraken Slayer', "Youmuu's Ghostblade"])

RECURVE_BOW = Item("Recurve Bow",
    custo=700, sell_price=490,
    attack_speed=0.15,
    keywords=['sting'],
    tags=['epic', 'attack_speed', 'on_hit', 'fighter', 'marksman'],
    build_path=['Dagger'],
    builds_into=['Blade of the Ruined King', "Guinsoo's Rageblade", 'Kraken Slayer', "Nashor's Tooth",
                 'Terminus', "Wit's End"],
    passive_name="Sting",
    passive_description="15 bonus physical damage on-hit.",
    passive_func=passiva_sting)

RUNIC_COMPASS = Item("Runic Compass",
    custo=400, sell_price=0,
    hp=100, hp5=0.50, mana_regen=0.50, gold_per_10=5,
    keywords=['starter', 'support_quest'],
    tags=['epic', 'support', 'health', 'mana'],
    build_path=['World Atlas'],
    builds_into=['Bounty of Worlds'])

SCOUTS_SLINGSHOT = Item("Scout's Slingshot",
    custo=600, sell_price=420,
    attack_speed=0.20,
    keywords=['bullseye'],
    tags=['epic', 'attack_speed', 'on_hit', 'marksman'],
    build_path=['Dagger', 'Dagger'],
    builds_into=['Fiendhunter Bolts', 'Rapid Firecannon', "Runaan's Hurricane", 'Statikk Shiv',
                 'Stormrazor', 'Yun Tal Wildarrows'],
    passive_name="Bullseye",
    passive_description="40 bonus magic damage ao danificar campeão (40s CD).",
    passive_func=passiva_bullseye)

SEEKERS_ARMGUARD = Item("Seeker's Armguard",
    custo=1600, sell_price=640,
    ap=40, armor=25,
    keywords=['stasis'],
    tags=['epic', 'ap', 'armor', 'mage'],
    build_path=['Amplifying Tome', 'Cloth Armor', 'Amplifying Tome'],
    builds_into=["Zhonya's Hourglass"],
    passive_name="Time Stop",
    passive_description="Ativo: Stasis por 2.5s. Único uso, depois vira Shattered Armguard.")

SERRATED_DIRK = Item("Serrated Dirk",
    custo=1000, sell_price=700,
    ad=20, lethality=10,
    keywords=['dirk'],
    tags=['epic', 'ad', 'lethality', 'assassin'],
    build_path=['Long Sword', 'Long Sword'],
    builds_into=['Bastionbreaker', 'Edge of Night', 'Hubris', "Serpent's Fang",
                 'Spectral Cutlass', 'The Collector', 'Umbral Glaive', "Youmuu's Ghostblade"])

SHEEN = Item("Sheen",
    custo=900, sell_price=630,
    ability_haste=10,
    keywords=['spellblade'],
    tags=['epic', 'ability_haste', 'fighter', 'marksman', 'mage'],
    build_path=['Glowing Mote'],
    builds_into=['Dusk and Dawn', 'Essence Reaver', 'Iceborn Gauntlet', 'Lich Bane', 'Trinity Force'],
    passive_name="Spellblade",
    passive_description="Após habilidade: próximo AA causa 100% base AD de dano físico extra (1.5s CD).",
    passive_func=passiva_spellblade_sheen)

SPECTRES_COWL = Item("Spectre's Cowl",
    custo=1250, sell_price=875,
    hp=200, mr=35, hp5=1.0,
    keywords=[],
    tags=['epic', 'health', 'magic_resist', 'tank'],
    build_path=['Ruby Crystal', 'Null-Magic Mantle', 'Rejuvenation Bead'],
    builds_into=['Hollow Radiance', 'Kaenic Rookern', 'Spirit Visage'])

STEEL_SIGIL = Item("Steel Sigil",
    custo=1100, sell_price=770,
    ad=15, armor=30,
    keywords=[],
    tags=['epic', 'ad', 'armor', 'fighter'],
    build_path=['Cloth Armor', 'Long Sword', 'Cloth Armor'],
    builds_into=["Death's Dance", 'Guardian Angel'])

THE_BRUTALIZER = Item("The Brutalizer",
    custo=1337, sell_price=936,
    ad=25, ability_haste=10, lethality=5,
    keywords=[],
    tags=['epic', 'ad', 'ability_haste', 'lethality', 'assassin'],
    build_path=['Glowing Mote', 'Pickaxe'],
    builds_into=['Axiom Arc', 'Bastionbreaker', 'Profane Hydra', 'Voltaic Cyclosword'])

TIAMAT = Item("Tiamat",
    custo=1200, sell_price=840,
    ad=20,
    keywords=['hydra', 'cleave'],
    tags=['epic', 'ad', 'on_hit', 'fighter', 'tank'],
    build_path=['Long Sword', 'Long Sword'],
    builds_into=['Profane Hydra', 'Ravenous Hydra', 'Stridebreaker', 'Titanic Hydra'],
    passive_name="Cleave + Crescent",
    passive_description="Cleave: 40% AD em área. Ativo: 75% AD em área (10s CD).",
    passive_func=passiva_cleave)

TUNNELER = Item("Tunneler",
    custo=1150, sell_price=805,
    ad=15, hp=250,
    keywords=[],
    tags=['epic', 'ad', 'health', 'fighter'],
    build_path=['Long Sword', 'Ruby Crystal'],
    builds_into=['Edge of Night', 'Experimental Hexplate', 'Hullbreaker', "Overlord's Bloodmail",
                 'Spear of Shojin', "Sterak's Gage", 'Sundered Sky', 'Titanic Hydra'])

VAMPIRIC_SCEPTER = Item("Vampiric Scepter",
    custo=900, sell_price=630,
    ad=15, lifesteal=0.07,
    keywords=[],
    tags=['epic', 'ad', 'lifesteal', 'fighter', 'marksman', 'assassin'],
    build_path=['Long Sword'],
    builds_into=['Blade of the Ruined King', 'Bloodthirster', 'Hextech Gunblade',
                 'Mercurial Scimitar', 'Ravenous Hydra'])

VERDANT_BARRIER = Item("Verdant Barrier",
    custo=1600, sell_price=1120,
    ap=40, mr=25,
    keywords=['annul'],
    tags=['epic', 'ap', 'magic_resist', 'mage'],
    build_path=['Amplifying Tome', 'Null-Magic Mantle', 'Amplifying Tome'],
    builds_into=["Banshee's Veil"],
    passive_name="Annul",
    passive_description="Spell shield que bloqueia a próxima habilidade inimiga (60s CD).")

WARDENS_MAIL = Item("Warden's Mail",
    custo=1000, sell_price=700,
    armor=40,
    keywords=['rock_solid'],
    tags=['epic', 'armor', 'tank'],
    build_path=['Cloth Armor', 'Cloth Armor'],
    builds_into=['Frozen Heart', "Randuin's Omen"],
    passive_name="Rock Solid",
    passive_description="Reduz dano básico recebido em 15 (máx 20% por hit).",
    passive_func=passiva_rock_solid)

WINGED_MOONPLATE = Item("Winged Moonplate",
    custo=800, sell_price=560,
    hp=200, movement_speed=0.04,
    keywords=[],
    tags=['epic', 'health', 'movement', 'tank'],
    build_path=['Ruby Crystal'],
    builds_into=["Dead Man's Plate", 'Force of Nature', 'Hullbreaker'])

ZEAL = Item("Zeal",
    custo=1200, sell_price=840,
    attack_speed=0.15, crit_chance=0.15, movement_speed=0.04,
    keywords=[],
    tags=['epic', 'attack_speed', 'crit', 'movement', 'marksman'],
    build_path=['Cloak of Agility', 'Dagger'],
    builds_into=['Fiendhunter Bolts', 'Navori Flickerblade', 'Phantom Dancer',
                 'Rapid Firecannon', "Runaan's Hurricane"])


# ==========================================
# ITEM DATABASE - EPIC
# ==========================================

ITEM_DATABASE_EPIC = {
    "Aether Wisp": AETHER_WISP,
    "Bami's Cinder": BAMIS_CINDER,
    "Bandleglass Mirror": BANDLEGLASS_MIRROR,
    "Blighting Jewel": BLIGHTING_JEWEL,
    "Bramble Vest": BRAMBLE_VEST,
    "Catalyst of Aeons": CATALYST_OF_AEONS,
    "Caulfield's Warhammer": CAULFIELDS_WARHAMMER,
    "Chain Vest": CHAIN_VEST,
    "Crystalline Bracer": CRYSTALLINE_BRACER,
    "Executioner's Calling": EXECUTIONERS_CALLING,
    "Fated Ashes": FATED_ASHES,
    "Fiendish Codex": FIENDISH_CODEX,
    "Forbidden Idol": FORBIDDEN_IDOL,
    "Giant's Belt": GIANTS_BELT,
    "Glacial Buckler": GLACIAL_BUCKLER,
    "Haunting Guise": HAUNTING_GUISE,
    "Hearthbound Axe": HEARTHBOUND_AXE,
    "Hexdrinker": HEXDRINKER,
    "Hextech Alternator": HEXTECH_ALTERNATOR,
    "Kindlegem": KINDLEGEM,
    "Last Whisper": LAST_WHISPER,
    "Lost Chapter": LOST_CHAPTER,
    "Negatron Cloak": NEGATRON_CLOAK,
    "Noonquiver": NOONQUIVER,
    "Oblivion Orb": OBLIVION_ORB,
    "Phage": PHAGE,
    "Quicksilver Sash": QUICKSILVER_SASH,
    "Rectrix": RECTRIX,
    "Recurve Bow": RECURVE_BOW,
    "Runic Compass": RUNIC_COMPASS,
    "Scout's Slingshot": SCOUTS_SLINGSHOT,
    "Seeker's Armguard": SEEKERS_ARMGUARD,
    "Serrated Dirk": SERRATED_DIRK,
    "Sheen": SHEEN,
    "Spectre's Cowl": SPECTRES_COWL,
    "Steel Sigil": STEEL_SIGIL,
    "The Brutalizer": THE_BRUTALIZER,
    "Tiamat": TIAMAT,
    "Tunneler": TUNNELER,
    "Vampiric Scepter": VAMPIRIC_SCEPTER,
    "Verdant Barrier": VERDANT_BARRIER,
    "Warden's Mail": WARDENS_MAIL,
    "Winged Moonplate": WINGED_MOONPLATE,
    "Zeal": ZEAL,
}

# ==========================================
# LENDÁRIOS - LOTE 1 (29 itens) - COMPLETO COM PASSIVAS
# ==========================================

# ==========================================
# PASSIVA: Abyssal Mask (CORRIGIDA)
# ==========================================
def passiva_unmake(dano_magico):
    """
    Inimigos em 700 unidades: +12% dano mágico recebido.
    Não reduz MR, aumenta o dano!
    """
    return dano_magico * 1.12

ABYSSAL_MASK = Item("Abyssal Mask", custo=2650, sell_price=1855,
    hp=350, mr=45, ability_haste=15,
    keywords=['unmake'], tags=['health', 'magic_resist', 'ability_haste', 'tank', 'support'],
    build_path=['Kindlegem', 'Negatron Cloak'],
    passive_name="Unmake",
    passive_description="Inimigos em 700 unidades recebem 12% mais dano mágico.",
    passive_func=passiva_unmake)

# ==========================================
# PASSIVA: Actualizer
# ==========================================
def passiva_mana_made_real(bonus_mana):
    """Ativo: +15% (+0.5% por 100 mana bônus) dano por 8s"""
    return 0.15 + (bonus_mana / 100 * 0.005)

ACTUALIZER = Item("Actualizer", custo=2800, sell_price=1960,
    ap=90, mana=300, ability_haste=10,
    keywords=['mana_made_real'], tags=['ap', 'mana', 'ability_haste', 'active', 'mage'],
    build_path=['Lost Chapter', 'Blasting Wand'],
    passive_name="Mana Made Real",
    passive_description="Ativo (60s): Habilidades custam +100% mana, causam +15% (+0.5%/100 mana) dano por 8s.",
    passive_func=passiva_mana_made_real)


# ==========================================
# PASSIVA: Archangel's Staff
# ==========================================
def passiva_awe_ap(bonus_mana):
    """AP = 1% da mana bônus"""
    return bonus_mana * 0.01

ARCHANGELS_STAFF = Item("Archangel's Staff", custo=2900, sell_price=2030,
    ap=70, mana=600, ability_haste=25,
    keywords=['manaflow', 'lifeline'], tags=['awe', 'ap', 'mana', 'ability_haste', 'mage'],
    build_path=['Tear of the Goddess', 'Lost Chapter', 'Fiendish Codex'],
    builds_into=["Seraph's Embrace"],
    passive_name="Awe",
    passive_description="AP = 1% bonus mana.",
    passive_func=passiva_awe_ap)


# ==========================================
# PASSIVA: Ardent Censer
# ==========================================
def passiva_sanctify():
    """+25% AS e +20 magic damage on-hit ao buffar aliado"""
    return {'as_bonus': 0.25, 'on_hit_dano': 20}

ARDENT_CENSER = Item("Ardent Censer", custo=2200, sell_price=1540,
    ap=45, mana_regen=1.25, heal_shield_power=0.10, movement_speed=0.04,
    keywords=['sanctify'], tags=['ap', 'mana', 'heal_shield', 'movement', 'support'],
    build_path=['Aether Wisp', 'Forbidden Idol'],
    passive_name="Sanctify",
    passive_description="Ao curar/buffar aliado: +25% AS e +20 magic damage on-hit por 6s.",
    passive_func=passiva_sanctify)


# ==========================================
# PASSIVA: Axiom Arc
# ==========================================
def passiva_flux(lethality):
    """Takedown: 10% + 0.25% por Lethality do CD da ult"""
    return 0.10 + (lethality * 0.0025)

AXIOM_ARC = Item("Axiom Arc", custo=2750, sell_price=1925,
    ad=55, lethality=18, ability_haste=20,
    keywords=['flux'], tags=['ad', 'lethality', 'ability_haste', 'assassin'],
    build_path=['The Brutalizer', "Caulfield's Warhammer"],
    passive_name="Flux",
    passive_description="Takedown restaura 10% (+0.25% por Lethality) do CD da ult.",
    passive_func=passiva_flux)


# ==========================================
# PASSIVA: Bandlepipes
# ==========================================
def passiva_fanfare(melee=True):
    """Ao dar CC: +20 MS. Aliados ganham 30%(melee)/20%(ranged) AS"""
    return {'ms_bonus': 20, 'as_aliado': 0.30 if melee else 0.20}

BANDLEPIPES = Item("Bandlepipes", custo=2300, sell_price=1610,
    hp=200, armor=20, mr=20, ability_haste=15,
    keywords=['fanfare'], tags=['health', 'armor', 'magic_resist', 'ability_haste', 'tank', 'support'],
    build_path=['Kindlegem', 'Cloth Armor', 'Null-Magic Mantle'],
    passive_name="Fanfare",
    passive_description="Ao dar CC: +20 MS. Aliados ganham 30%(melee)/20%(ranged) AS.",
    passive_func=passiva_fanfare)


# ==========================================
# PASSIVA: Banshee's Veil (sem função - é spell shield)
# ==========================================
BANSHEES_VEIL = Item("Banshee's Veil", custo=3000, sell_price=2100,
    ap=105, mr=40,
    keywords=['annul'], tags=['ap', 'magic_resist', 'spell_shield', 'mage'],
    build_path=['Needlessly Large Rod', 'Verdant Barrier'],
    passive_name="Annul",
    passive_description="Spell shield que bloqueia a próxima habilidade inimiga (40s CD).")


# ==========================================
# PASSIVA: Bastionbreaker
# ==========================================
def passiva_shaped_charge(melee=True, lethality=0):
    """True damage: 30(melee)/15(ranged) + 1.5/0.75 por lethality"""
    return (30 if melee else 15) + (lethality * (1.5 if melee else 0.75))

BASTIONBREAKER = Item("Bastionbreaker", custo=3200, sell_price=2240,
    ad=55, lethality=22, ability_haste=15,
    keywords=['shaped_charge', 'sabotage'], tags=['ad', 'lethality', 'ability_haste', 'true_damage', 'assassin'],
    build_path=['The Brutalizer', 'Serrated Dirk'],
    passive_name="Shaped Charge",
    passive_description="30(melee)/15(ranged) +1.5/0.75 por lethality true damage (45s CD).",
    passive_func=passiva_shaped_charge)


# ==========================================
# PASSIVA: Black Cleaver
# ==========================================
def passiva_carve():
    """Até 30% armor reduction (5 stacks de 6%)"""
    return 0.30

BLACK_CLEAVER = Item("Black Cleaver", custo=3000, sell_price=2100,
    ad=40, hp=400, ability_haste=20,
    keywords=['fatality', 'carve', 'fervor'], tags=['ad', 'health', 'ability_haste', 'armor_shred', 'fighter'],
    build_path=['Phage', 'Kindlegem', 'Pickaxe'],
    passive_name="Carve",
    passive_description="Até 30% armor reduction (5 stacks). +20 MS ao dar dano físico.",
    passive_func=passiva_carve)


# ==========================================
# PASSIVA: Blackfire Torch
# ==========================================
def passiva_baleful_blaze(ap):
    """Burn: 60 (+6% AP) magic damage over 3s"""
    return 60 + (ap * 0.06)

BLACKFIRE_TORCH = Item("Blackfire Torch", custo=2800, sell_price=1960,
    ap=80, mana=600, ability_haste=20,
    keywords=['baleful_blaze', 'blackfire'], tags=['ap', 'mana', 'ability_haste', 'burn', 'mage'],
    build_path=['Lost Chapter', 'Fated Ashes'],
    passive_name="Baleful Blaze",
    passive_description="60 (+6% AP) magic damage burn. +4% AP por inimigo queimado.",
    passive_func=passiva_baleful_blaze)


# ==========================================
# PASSIVA: Blade of the Ruined King
# ==========================================
def passiva_mists_edge(hp_alvo, melee=True):
    """9%(melee)/6%(ranged) current HP on-hit (cap 100)"""
    percent = 0.09 if melee else 0.06
    return min(hp_alvo * percent, 100)

BLADE_OF_THE_RUINED_KING = Item("Blade of the Ruined King", custo=3200, sell_price=2240,
    ad=40, attack_speed=0.25, lifesteal=0.10,
    keywords=['mists_edge', 'clawing_shadows'], tags=['ad', 'attack_speed', 'lifesteal', 'on_hit', 'fighter', 'marksman'],
    build_path=['Vampiric Scepter', 'Recurve Bow', 'Pickaxe'],
    passive_name="Mist's Edge",
    passive_description="9%(melee)/6%(ranged) current HP on-hit (cap 100). 3 stacks = slow 30% (15s CD).",
    passive_func=passiva_mists_edge)


# ==========================================
# PASSIVA: Bloodletter's Curse
# ==========================================
def passiva_vile_decay():
    """Até 30% MR reduction (4 stacks de 7.5%)"""
    return 0.30

BLOODLETTERS_CURSE = Item("Bloodletter's Curse", custo=2900, sell_price=2030,
    ap=65, hp=400, ability_haste=15,
    keywords=['blight', 'vile_decay'], tags=['ap', 'health', 'ability_haste', 'magic_shred', 'mage'],
    build_path=['Haunting Guise', 'Fiendish Codex'],
    passive_name="Vile Decay",
    passive_description="Até 30% MR reduction (4 stacks de 7.5%).",
    passive_func=passiva_vile_decay)


# ==========================================
# PASSIVA: Bloodsong
# ==========================================
def passiva_expose_weakness(melee=True):
    """+8%(melee)/+5%(ranged) dano de todas as fontes"""
    return 0.08 if melee else 0.05

BLOODSONG = Item("Bloodsong", custo=400, sell_price=160,
    hp=200, hp5=0.75, mana_regen=0.75, gold_per_10=9,
    keywords=['starter', 'spellblade', 'expose_weakness'], tags=['support', 'health', 'mana', 'spellblade', 'on_hit'],
    build_path=['Bounty of Worlds'],
    passive_name="Spellblade + Expose Weakness",
    passive_description="Spellblade: 100% base AD. +8%(melee)/5%(ranged) dano de todas as fontes por 4s.",
    passive_func=passiva_expose_weakness)


# ==========================================
# PASSIVA: Bloodthirster
# ==========================================
def passiva_ichorshield(nivel):
    """Shield 165-345 baseado no nível"""
    return 165 + (180 * (nivel - 1) / 17)

BLOODTHIRSTER = Item("Bloodthirster", custo=3400, sell_price=2380,
    ad=80, lifesteal=0.15,
    keywords=['ichorshield'], tags=['ad', 'lifesteal', 'shield', 'marksman'],
    build_path=['B.F. Sword', 'Pickaxe', 'Vampiric Scepter'],
    passive_name="Ichorshield",
    passive_description="Shield 165-345 baseado no nível com excesso de lifesteal.",
    passive_func=passiva_ichorshield)


# ==========================================
# Bounty of Worlds (sem função - é upgrade)
# ==========================================
BOUNTY_OF_WORLDS = Item("Bounty of Worlds", custo=400, sell_price=0,
    hp=200, hp5=0.75, mana_regen=0.75, gold_per_10=5,
    keywords=['starter', 'support_quest', 'upgrade'], tags=['support', 'health', 'mana'],
    build_path=['Runic Compass'],
    builds_into=['Bloodsong', 'Celestial Opposition', 'Dream Maker', 'Solstice Sleigh', "Zaz'Zak's Realmspike"],
    passive_name="Upgrade",
    passive_description="Pode ser upgradeado para 5 itens de suporte.")


# ==========================================
# Celestial Opposition (sem função - é defensivo)
# ==========================================
CELESTIAL_OPPOSITION = Item("Celestial Opposition", custo=400, sell_price=160,
    hp=200, hp5=0.75, mana_regen=0.75, gold_per_10=9,
    keywords=['starter', 'blessing_of_the_mountain'], tags=['support', 'health', 'mana', 'shield'],
    build_path=['Bounty of Worlds'],
    passive_name="Blessing of the Mountain",
    passive_description="Reduz dano de campeão em 35%(melee)/25%(ranged). Shockwave slow 50% (18s CD).")


# ==========================================
# PASSIVA: Chempunk Chainsword
# ==========================================
def passiva_hackshorn():
    """Grievous Wounds ao dar dano físico"""
    return True

CHEMPUNK_CHAINSWORD = Item("Chempunk Chainsword", custo=3000, sell_price=2100,
    ad=45, hp=450, ability_haste=15,
    keywords=['hackshorn', 'grievous_wounds'], tags=['ad', 'health', 'ability_haste', 'grievous_wounds', 'fighter', 'assassin'],
    build_path=["Executioner's Calling", "Giant's Belt", "Caulfield's Warhammer"],
    passive_name="Hackshorn",
    passive_description="Dano físico aplica Grievous Wounds por 3s.",
    passive_func=passiva_hackshorn)


# ==========================================
# PASSIVA: Cosmic Drive
# ==========================================
def passiva_spelldance():
    """+20 MS por 4s ao dar dano mágico/true"""
    return 20

COSMIC_DRIVE = Item("Cosmic Drive", custo=3000, sell_price=2100,
    ap=70, hp=350, ability_haste=25, movement_speed=0.04,
    keywords=['spelldance'], tags=['ap', 'health', 'ability_haste', 'movement', 'mage'],
    build_path=['Kindlegem', 'Aether Wisp', 'Fiendish Codex'],
    passive_name="Spelldance",
    passive_description="+20 MS por 4s ao dar dano mágico/true a campeão.",
    passive_func=passiva_spelldance)


# ==========================================
# PASSIVA: Cryptbloom
# ==========================================
def passiva_life_from_death(ap):
    """Cura 100 (+20% AP) em área ao matar (60s CD)"""
    return 100 + (ap * 0.20)

CRYPTBLOOM = Item("Cryptbloom", custo=3000, sell_price=2100,
    ap=75, ability_haste=20, percent_magic_pen=0.30,
    keywords=['blight', 'life_from_death'], tags=['ap', 'ability_haste', 'magic_pen', 'heal', 'mage'],
    build_path=['Blighting Jewel', 'Fiendish Codex', 'Fiendish Codex'],
    passive_name="Life From Death",
    passive_description="Ao matar/assistir: cura 100 (+20% AP) em área (60s CD).",
    passive_func=passiva_life_from_death)


# ==========================================
# PASSIVA: Dawncore
# ==========================================
def passiva_first_light(base_mana_regen):
    """+2% heal/shield power e +10 AP por 100% base mana regen"""
    return {'heal_shield': base_mana_regen * 0.02, 'ap': base_mana_regen * 10}

DAWNCORE = Item("Dawncore", custo=2500, sell_price=1750,
    ap=45, mana_regen=1.00, heal_shield_power=0.16,
    keywords=['first_light'], tags=['ap', 'mana', 'heal_shield', 'support'],
    build_path=['Blasting Wand', 'Forbidden Idol', 'Forbidden Idol'],
    passive_name="First Light",
    passive_description="+2% heal/shield power e +10 AP por 100% base mana regen.",
    passive_func=passiva_first_light)


# ==========================================
# PASSIVA: Dead Man's Plate
# ==========================================
def passiva_shipwrecker(momentum=100, base_ad=100):
    """Momentum: até 40 (+100% base AD) on-hit"""
    return momentum * (40 + base_ad) / 100

DEAD_MANS_PLATE = Item("Dead Man's Plate", custo=2900, sell_price=2030,
    hp=350, armor=55, movement_speed=0.04,
    keywords=['momentum', 'shipwrecker', 'unsinkable'], tags=['health', 'armor', 'movement', 'on_hit', 'tank', 'fighter'],
    build_path=['Winged Moonplate', 'Ruby Crystal', 'Chain Vest'],
    passive_name="Shipwrecker",
    passive_description="Momentum: até 40 (+100% base AD) on-hit. 15% slow resist.",
    passive_func=passiva_shipwrecker)


# ==========================================
# PASSIVA: Death's Dance
# ==========================================
def passiva_ignore_pain(melee=True):
    """30%(melee)/10%(ranged) dano convertido em bleed"""
    return 0.30 if melee else 0.10

DEATHS_DANCE = Item("Death's Dance", custo=3300, sell_price=2310,
    ad=60, armor=50, ability_haste=15,
    keywords=['ignore_pain', 'defy'], tags=['ad', 'armor', 'ability_haste', 'fighter'],
    build_path=['Steel Sigil', "Caulfield's Warhammer", 'Pickaxe'],
    passive_name="Ignore Pain",
    passive_description="30%(melee)/10%(ranged) dano convertido em bleed. Cura 75% bonus AD em takedown.",
    passive_func=passiva_ignore_pain)


# ==========================================
# PASSIVA: Diadem of Songs
# ==========================================
def passiva_harmony(bonus_mana):
    """+0.5% heal/shield power por bonus mana"""
    return bonus_mana * 0.005

DIADEM_OF_SONGS = Item("Diadem of Songs", custo=2250, sell_price=1575,
    hp=200, mana=1000, mana_regen=1.00, heal_shield_power=0.08,
    keywords=['whispering_circlet', 'harmony', 'consonance'], tags=['health', 'mana', 'heal_shield', 'support'],
    build_path=['Whispering Circlet'],
    passive_name="Harmony",
    passive_description="+0.5% heal/shield power por bonus mana. Cura aliado mais ferido em combate.",
    passive_func=passiva_harmony)


# ==========================================
# Dream Maker (sem função - é suporte)
# ==========================================
DREAM_MAKER = Item("Dream Maker", custo=400, sell_price=160,
    hp=200, hp5=0.75, mana_regen=0.75, gold_per_10=9,
    keywords=['starter', 'dream_maker'], tags=['support', 'health', 'mana'],
    build_path=['Bounty of Worlds'],
    passive_name="Dream Maker",
    passive_description="Blue Bubble: reduz dano 50-194. Purple Bubble: +40-160 magic damage on-hit.")


# ==========================================
# PASSIVA: Dusk and Dawn
# ==========================================
def passiva_dusk_and_dawn_spellblade(ad_base, ap):
    """Spellblade: 75% base AD (+10% AP) magic damage"""
    return (ad_base * 0.75) + (ap * 0.10)

DUSK_AND_DAWN = Item("Dusk and Dawn", custo=3100, sell_price=2170,
    ap=60, attack_speed=0.20, hp=300, ability_haste=20,
    keywords=['spellblade', 'on_hit_2x'], tags=['ap', 'attack_speed', 'health', 'ability_haste', 'spellblade', 'on_hit', 'fighter', 'mage'],
    build_path=['Sheen', 'Blasting Wand', 'Kindlegem', 'Dagger'],
    passive_name="Spellblade + On-hit 2x",
    passive_description="Spellblade: 75% base AD (+10% AP). Aplica on-hit 2x após 0.2s.",
    passive_func=passiva_dusk_and_dawn_spellblade)


# ==========================================
# PASSIVA: Echoes of Helia
# ==========================================
def passiva_soul_siphon(nivel):
    """Soul Charges: 80-250 baseado no nível"""
    return 80 + (170 * (nivel - 1) / 17)

ECHOES_OF_HELIA = Item("Echoes of Helia", custo=2200, sell_price=1540,
    ap=35, hp=200, ability_haste=20, mana_regen=1.25,
    keywords=['soul_siphon'], tags=['ap', 'health', 'ability_haste', 'mana', 'heal', 'support'],
    build_path=['Kindlegem', 'Bandleglass Mirror'],
    passive_name="Soul Siphon",
    passive_description="30% dano pré-mitigação vira Soul Charges (80-250). Cura aliado ao buffar.",
    passive_func=passiva_soul_siphon)


# ==========================================
# PASSIVA: Eclipse
# ==========================================
def passiva_ever_rising_moon(hp_alvo, bonus_ad, melee=True):
    """2 hits: 6%(melee)/4%(ranged) max HP dano + shield (6s CD)"""
    percent = 0.06 if melee else 0.04
    dano = hp_alvo * percent
    shield = (160 if melee else 80) + (bonus_ad * (0.40 if melee else 0.20))
    return {'dano': dano, 'shield': shield}

ECLIPSE = Item("Eclipse", custo=2900, sell_price=2030,
    ad=60, ability_haste=15,
    keywords=['ever_rising_moon'], tags=['ad', 'ability_haste', 'percent_hp_damage', 'shield', 'fighter', 'assassin'],
    build_path=["Caulfield's Warhammer", 'Pickaxe', 'Long Sword'],
    passive_name="Ever Rising Moon",
    passive_description="2 hits em 2s: 6%(melee)/4%(ranged) max HP dano + shield (6s CD).",
    passive_func=passiva_ever_rising_moon)


# ==========================================
# Edge of Night (sem função - é spell shield)
# ==========================================
EDGE_OF_NIGHT = Item("Edge of Night", custo=3000, sell_price=2100,
    ad=50, lethality=15, hp=250,
    keywords=['annul'], tags=['ad', 'lethality', 'health', 'spell_shield', 'assassin'],
    build_path=['Serrated Dirk', 'Tunneler'],
    passive_name="Annul",
    passive_description="Spell shield que bloqueia a próxima habilidade inimiga (40s CD).")


# ==========================================
# PASSIVA: Endless Hunger
# ==========================================
def passiva_famine(bonus_ad, melee=True):
    """+5 (+13%melee/10%ranged bonus AD) ability haste"""
    return 5 + (bonus_ad * (0.13 if melee else 0.10))

ENDLESS_HUNGER = Item("Endless Hunger", custo=3100, sell_price=2170,
    ad=65, omnivamp=0.05, tenacity=0.20,
    keywords=['famine', 'feast'], tags=['ad', 'omnivamp', 'tenacity', 'fighter'],
    build_path=["Caulfield's Warhammer", 'Pickaxe', 'Long Sword'],
    passive_name="Famine",
    passive_description="+5 (+13%melee/10%ranged bonus AD) AH. +15% omnivamp por 8s em takedown.",
    passive_func=passiva_famine)


# ==========================================
# ITEM DATABASE - LOTE 1
# ==========================================
ITEM_DATABASE_LENDARIOS_1 = {
    "Abyssal Mask": ABYSSAL_MASK, "Actualizer": ACTUALIZER, "Archangel's Staff": ARCHANGELS_STAFF,
    "Ardent Censer": ARDENT_CENSER, "Axiom Arc": AXIOM_ARC, "Bandlepipes": BANDLEPIPES,
    "Banshee's Veil": BANSHEES_VEIL, "Bastionbreaker": BASTIONBREAKER, "Black Cleaver": BLACK_CLEAVER,
    "Blackfire Torch": BLACKFIRE_TORCH, "Blade of the Ruined King": BLADE_OF_THE_RUINED_KING,
    "Bloodletter's Curse": BLOODLETTERS_CURSE, "Bloodsong": BLOODSONG, "Bloodthirster": BLOODTHIRSTER,
    "Bounty of Worlds": BOUNTY_OF_WORLDS, "Celestial Opposition": CELESTIAL_OPPOSITION,
    "Chempunk Chainsword": CHEMPUNK_CHAINSWORD, "Cosmic Drive": COSMIC_DRIVE, "Cryptbloom": CRYPTBLOOM,
    "Dawncore": DAWNCORE, "Dead Man's Plate": DEAD_MANS_PLATE, "Death's Dance": DEATHS_DANCE,
    "Diadem of Songs": DIADEM_OF_SONGS, "Dream Maker": DREAM_MAKER, "Dusk and Dawn": DUSK_AND_DAWN,
    "Echoes of Helia": ECHOES_OF_HELIA, "Eclipse": ECLIPSE, "Edge of Night": EDGE_OF_NIGHT,
    "Endless Hunger": ENDLESS_HUNGER,
}

# ==========================================
# LENDÁRIOS - LOTE 2 (30 itens) - CORRIGIDO
# ==========================================

# ==========================================
# PASSIVA: Essence Reaver
# ==========================================
def passiva_spellblade_essence_reaver(ad_base, crit_chance):
    """Spellblade: 125% base AD (+0-50 baseado em crit chance)"""
    bonus = min(50, crit_chance * 200)
    return ad_base * 1.25 + bonus

ESSENCE_REAVER = Item("Essence Reaver", custo=3050, sell_price=2135,
    ad=50, crit_chance=0.25, ability_haste=20,
    keywords=['spellblade'], tags=['ad', 'crit', 'ability_haste', 'spellblade', 'on_hit', 'marksman'],
    build_path=['Sheen', "Caulfield's Warhammer", 'Cloak of Agility'],
    passive_name="Spellblade",
    passive_description="Spellblade: 125% base AD (+0-50 baseado em crit). Restaura mana = 50% do dano.",
    passive_func=passiva_spellblade_essence_reaver)

# ==========================================
# PASSIVA: Experimental Hexplate
# ==========================================
def passiva_hexcharged(): return 30
def passiva_overdrive(melee=True): return {'as': 0.50 if melee else 0.35, 'ms': 0.20 if melee else 0.14}

EXPERIMENTAL_HEXPLATE = Item("Experimental Hexplate", custo=3000, sell_price=2100,
    ad=40, attack_speed=0.20, hp=450, ultimate_haste=30,
    keywords=['hexcharged', 'overdrive'], tags=['ad', 'attack_speed', 'health', 'fighter'],
    build_path=['Tunneler', 'Phage', 'Dagger'],
    passive_name="Hexcharged + Overdrive",
    passive_description="+30 ultimate haste. Ao usar ult: +50%(melee)/35%(ranged) AS + 20%/14% MS por 8s.",
    passive_func=passiva_hexcharged)

# ==========================================
# PASSIVA: Fiendhunter Bolts
# ==========================================
def passiva_night_vigil(): return 30
def passiva_opening_barrage(): return {'as_bonus': 0.50, 'crit_damage': 0.60, 'ataques': 3}

FIENDHUNTER_BOLTS = Item("Fiendhunter Bolts", custo=2650, sell_price=1855,
    attack_speed=0.45, crit_chance=0.25, movement_speed=0.04, ultimate_haste=30,
    keywords=['night_vigil', 'opening_barrage'], tags=['attack_speed', 'crit', 'movement', 'marksman'],
    build_path=['Zeal', "Scout's Slingshot"],
    passive_name="Night Vigil + Opening Barrage",
    passive_description="+30 ultimate haste. Após ult: 3 AA com +50% AS e crit por 60% bonus (45s CD).",
    passive_func=passiva_night_vigil)

# ==========================================
# PASSIVA: Fimbulwinter
# ==========================================
def passiva_awe_hp(bonus_mana): return bonus_mana * 0.15
def passiva_everlasting(mana_atual): return 100 + (mana_atual * 0.045)

FIMBULWINTER = Item("Fimbulwinter", custo=2400, sell_price=1680,
    hp=550, mana=1000, ability_haste=15,
    keywords=['everlasting'], tags=['awe','health', 'mana', 'ability_haste', 'shield', 'tank'],
    build_path=["Winter's Approach"],
    passive_name="Awe + Everlasting",
    passive_description="HP = 15% bonus mana. Shield 100 (+4.5% current mana) ao dar CC (8s CD).",
    passive_func=passiva_awe_hp)

# ==========================================
# PASSIVA: Force of Nature
# ==========================================
def passiva_steadfast(): return {'mr': 70, 'ms': 0.06}

FORCE_OF_NATURE = Item("Force of Nature", custo=2800, sell_price=1960,
    hp=400, mr=55, movement_speed=0.04,
    keywords=['steadfast'], tags=['health', 'magic_resist', 'movement', 'tank'],
    build_path=['Negatron Cloak', 'Ruby Crystal', 'Winged Moonplate'],
    passive_name="Steadfast",
    passive_description="8 stacks: +70 MR e +6% MS ao tomar dano mágico.",
    passive_func=passiva_steadfast)

# ==========================================
# PASSIVA: Frozen Heart
# ==========================================
def passiva_winters_caress(): return 0.20

FROZEN_HEART = Item("Frozen Heart", custo=2500, sell_price=1750,
    armor=75, mana=400, ability_haste=20,
    keywords=['winters_caress'], tags=['armor', 'mana', 'ability_haste', 'tank', 'support'],
    build_path=["Warden's Mail", 'Glacial Buckler'],
    passive_name="Winter's Caress",
    passive_description="-20% AS em inimigos em 700 unidades.",
    passive_func=passiva_winters_caress)

# ==========================================
# PASSIVA: Guardian Angel
# ==========================================
def passiva_rebirth(): return {'hp_percent': 0.50, 'mana_percent': 1.0}

GUARDIAN_ANGEL = Item("Guardian Angel", custo=3200, sell_price=1280,
    ad=55, armor=45,
    keywords=['rebirth'], tags=['ad', 'armor', 'revive', 'fighter', 'marksman', 'assassin'],
    build_path=['Steel Sigil', 'B.F. Sword'],
    passive_name="Rebirth",
    passive_description="Ressuscita com 50% base HP e 100% mana (300s CD).",
    passive_func=passiva_rebirth)

# ==========================================
# PASSIVA: Guinsoo's Rageblade
# ==========================================
def passiva_wrath(): return 30
def passiva_seething_strike(): return {'as_por_stack': 0.08, 'max_stacks': 4}
def passiva_phantom_hit(dano_on_hit_total): return dano_on_hit_total * (4/3)

GUINSOOS_RAGEBLADE = Item("Guinsoo's Rageblade", custo=3000, sell_price=2100,
    ad=30, ap=30, attack_speed=0.25,
    keywords=['wrath', 'seething_strike', 'phantom'], tags=['ad', 'ap', 'attack_speed', 'on_hit', 'phantom', 'fighter', 'marksman'],
    build_path=['Amplifying Tome', 'Recurve Bow', 'Pickaxe'],
    passive_name="Wrath + Seething Strike + Phantom Hit",
    passive_description="30 magic on-hit. +8% AS por stack (máx 32%). Phantom: on-hit 2x a cada 3º AA (média 1.33x com pré-stack).",
    passive_func=passiva_wrath)

# ==========================================
# PASSIVA: Heartsteel
# ==========================================
def passiva_colossal_consumption(hp_max): return 70 + (hp_max * 0.06)

HEARTSTEEL = Item("Heartsteel", custo=3000, sell_price=2100,
    hp=900, hp5=1.0,
    keywords=['colossal_consumption', 'goliath'], tags=['health', 'on_hit', 'tank'],
    build_path=["Giant's Belt", 'Crystalline Bracer', "Giant's Belt"],
    passive_name="Colossal Consumption",
    passive_description="70 (+6% max HP) on-hit. +10% do dano como HP permanente. 0-30% size.",
    passive_func=passiva_colossal_consumption)

# ==========================================
# PASSIVA: Hexoptics C44
# ==========================================
def passiva_magnification(distancia): return min(0.10, distancia / 7000)

HEXOPTICS_C44 = Item("Hexoptics C44", custo=2800, sell_price=1960,
    ad=55, crit_chance=0.25,
    keywords=['magnification', 'arcane_aim'], tags=['ad', 'crit', 'marksman'],
    build_path=['Pickaxe', 'Noonquiver', 'Long Sword'],
    passive_name="Magnification + Arcane Aim",
    passive_description="0-10% increased damage por distância. +100 range em takedown.",
    passive_func=passiva_magnification)

# ==========================================
# PASSIVA: Hextech Gunblade
# ==========================================
def passiva_lightning_bolt(nivel, ap):
    dano = 175 + (78 * (nivel - 1) / 17)
    return dano + (ap * 0.30)

HEXTECH_GUNBLADE = Item("Hextech Gunblade", custo=3000, sell_price=2100,
    ad=40, ap=80, omnivamp=0.10,
    keywords=['lightning_bolt'], tags=['ad', 'ap', 'omnivamp', 'active', 'mage'],
    build_path=['Vampiric Scepter', 'Hextech Alternator', 'Amplifying Tome'],
    passive_name="Lightning Bolt",
    passive_description="Ativo: 175-253 (+30% AP) magic damage + 25% slow (60s CD).",
    passive_func=passiva_lightning_bolt)

# ==========================================
# PASSIVA: Hextech Rocketbelt
# ==========================================
def passiva_supersonic(ap): return 100 + (ap * 0.10)

HEXTECH_ROCKETBELT = Item("Hextech Rocketbelt", custo=2650, sell_price=1855,
    ap=70, hp=300, ability_haste=20,
    keywords=['supersonic'], tags=['ap', 'health', 'ability_haste', 'active', 'mage'],
    build_path=['Hextech Alternator', 'Fiendish Codex', 'Ruby Crystal'],
    passive_name="Supersonic",
    passive_description="Ativo: Dash + 100 (+10% AP) magic damage em área (40s CD). Reseta AA.",
    passive_func=passiva_supersonic)

# ==========================================
# PASSIVA: Hollow Radiance
# ==========================================
def passiva_desolate(bonus_hp, takedown=False):
    if takedown: return 60 + (bonus_hp * 0.04)
    return 30 + (bonus_hp * 0.02)

HOLLOW_RADIANCE = Item("Hollow Radiance", custo=2800, sell_price=1960,
    hp=400, mr=40, ability_haste=10, hp5=1.0,
    keywords=['immolate', 'desolate'], tags=['health', 'magic_resist', 'ability_haste', 'burn', 'tank'],
    build_path=["Bami's Cinder", "Spectre's Cowl"],
    passive_name="Immolate + Desolate",
    passive_description="Immolate: 15 (+1% bonus HP)/s. Desolate: erupção ao matar.",
    passive_func=passiva_desolate)

# ==========================================
# PASSIVA: Horizon Focus
# ==========================================
def passiva_hypershot(): return 0.10

HORIZON_FOCUS = Item("Horizon Focus", custo=2700, sell_price=1890,
    ap=75, ability_haste=25,
    keywords=['hypershot', 'focus'], tags=['ap', 'ability_haste', 'mage'],
    build_path=['Fiendish Codex', 'Fiendish Codex', 'Amplifying Tome'],
    passive_name="Hypershot + Focus",
    passive_description="+10% dano a alvos a 600+ unidades. Revela área ao ativar (30s CD).",
    passive_func=passiva_hypershot)

# ==========================================
# PASSIVA: Hubris
# ==========================================
def passiva_eminence(stacks=0): return 12 + (stacks * 3)

HUBRIS = Item("Hubris", custo=2800, sell_price=1960,
    ad=55, lethality=18, ability_haste=10,
    keywords=['eminence'], tags=['ad', 'lethality', 'ability_haste', 'assassin'],
    build_path=['Serrated Dirk', "Caulfield's Warhammer"],
    passive_name="Eminence",
    passive_description="Takedown: +12 (+3 por stack) bonus AD por 90s.",
    passive_func=passiva_eminence)

# ==========================================
# PASSIVA: Hullbreaker
# ==========================================
def passiva_skipper(base_ad, hp_max, melee=True):
    ad_scaling = 1.20 if melee else 0.84
    hp_scaling = 0.05 if melee else 0.035
    return (base_ad * ad_scaling) + (hp_max * hp_scaling)

HULLBREAKER = Item("Hullbreaker", custo=3000, sell_price=2100,
    ad=40, hp=500, movement_speed=0.04,
    keywords=['skipper', 'boarding_party'], tags=['ad', 'health', 'movement', 'on_hit', 'fighter'],
    build_path=['Tunneler', 'Winged Moonplate', 'Pickaxe'],
    passive_name="Skipper + Boarding Party",
    passive_description="5 stacks: 120%(melee)/84%(ranged) base AD + 5%/3.5% max HP on-hit.",
    passive_func=passiva_skipper)

# ==========================================
# PASSIVA: Iceborn Gauntlet
# ==========================================
def passiva_spellblade_iceborn(ad_base): return ad_base * 1.50

ICEBORN_GAUNTLET = Item("Iceborn Gauntlet", custo=2900, sell_price=2030,
    armor=50, hp=300, ability_haste=15,
    keywords=['spellblade'], tags=['armor', 'health', 'ability_haste', 'spellblade', 'on_hit', 'fighter', 'tank'],
    build_path=['Sheen', 'Ruby Crystal', 'Chain Vest'],
    passive_name="Spellblade",
    passive_description="Spellblade: 150% base AD + slow field 25%(melee)/12.5%(ranged) por 2s.",
    passive_func=passiva_spellblade_iceborn)

# ==========================================
# PASSIVA: Immortal Shieldbow
# ==========================================
def passiva_lifeline_shieldbow(nivel, melee=True):
    if melee: return 400 + (300 * (nivel - 1) / 17)
    return 320 + (240 * (nivel - 1) / 17)

IMMORTAL_SHIELDBOW = Item("Immortal Shieldbow", custo=3000, sell_price=2100,
    ad=55, crit_chance=0.25,
    keywords=['lifeline'], tags=['ad', 'crit', 'shield', 'marksman'],
    build_path=['Pickaxe', 'Noonquiver'],
    passive_name="Lifeline",
    passive_description="Shield 400-700(melee)/320-560(ranged) ao cair abaixo de 30% HP (90s CD).",
    passive_func=passiva_lifeline_shieldbow)

# ==========================================
# PASSIVA: Imperial Mandate
# ==========================================
def passiva_control(): return 20
def passiva_command(): return 0.07

IMPERIAL_MANDATE = Item("Imperial Mandate", custo=2400, sell_price=1680,
    ap=60, ability_haste=15, mana_regen=1.50,
    keywords=['control', 'command'], tags=['ap', 'ability_haste', 'mana', 'support'],
    build_path=['Amplifying Tome', 'Bandleglass Mirror', 'Amplifying Tome'],
    passive_name="Control + Command",
    passive_description="CC reduz CD em 20 AH. +7% dano de todas as fontes em alvo com CC.",
    passive_func=passiva_control)

# ==========================================
# PASSIVA: Infinity Edge
# ==========================================
def passiva_critical_damage(): return 0.30

INFINITY_EDGE = Item("Infinity Edge", custo=3500, sell_price=2450,
    ad=75, crit_chance=0.25,
    keywords=['critical_damage'], tags=['ad', 'crit', 'marksman'],
    build_path=['B.F. Sword', 'Pickaxe', 'Cloak of Agility'],
    passive_name="Critical Damage",
    passive_description="+30% critical strike damage (total 230%).",
    passive_func=passiva_critical_damage)

# ==========================================
# PASSIVA: Jak'Sho
# ==========================================
def passiva_voidborn_resilience(bonus_armor, bonus_mr):
    return {'armor': bonus_armor * 0.30, 'mr': bonus_mr * 0.30}

JAKSHO = Item("Jak'Sho, The Protean", custo=3200, sell_price=2240,
    hp=350, armor=45, mr=45,
    keywords=['voidborn_resilience'], tags=['health', 'armor', 'magic_resist', 'tank'],
    build_path=["Giant's Belt", 'Chain Vest', 'Negatron Cloak'],
    passive_name="Voidborn Resilience",
    passive_description="5 stacks: +30% bonus armor e MR até o fim do combate.",
    passive_func=passiva_voidborn_resilience)

# ==========================================
# PASSIVA: Kaenic Rookern
# ==========================================
def passiva_magebane(hp_max): return hp_max * 0.15

KAENIC_ROOKERN = Item("Kaenic Rookern", custo=2900, sell_price=2030,
    hp=400, mr=80, hp5=1.0,
    keywords=['magebane'], tags=['health', 'magic_resist', 'shield', 'tank'],
    build_path=["Spectre's Cowl", 'Negatron Cloak'],
    passive_name="Magebane",
    passive_description="Shield mágico = 15% max HP (15s sem tomar dano mágico).",
    passive_func=passiva_magebane)

# ==========================================
# PASSIVA: Knight's Vow
# ==========================================
def passiva_pledge(): return {'redirect': 0.14, 'heal': 0.12}

KNIGHTS_VOW = Item("Knight's Vow", custo=2300, sell_price=1610,
    hp=200, armor=40, ability_haste=10, hp5=1.0,
    keywords=['pledge', 'sacrifice'], tags=['health', 'armor', 'ability_haste', 'tank', 'support'],
    build_path=['Kindlegem', 'Chain Vest', 'Rejuvenation Bead'],
    passive_name="Pledge + Sacrifice",
    passive_description="Redireciona 14% do dano do aliado. Cura 12% do dano do aliado a campeões.",
    passive_func=passiva_pledge)

# ==========================================
# PASSIVA: Kraken Slayer
# ==========================================
def passiva_bring_it_down(nivel, missing_hp_percent, melee=True):
    base = (150 if melee else 120) + ((60 if melee else 48) * (nivel - 1) / 17)
    return base * (1 + missing_hp_percent * 0.75)

KRAKEN_SLAYER = Item("Kraken Slayer", custo=3000, sell_price=2100,
    ad=45, attack_speed=0.40, movement_speed=0.04,
    keywords=['bring_it_down'], tags=['ad', 'attack_speed', 'movement', 'on_hit', 'marksman'],
    build_path=['Rectrix', 'Hearthbound Axe', 'Recurve Bow'],
    passive_name="Bring It Down",
    passive_description="3º AA: 150-210(melee)/120-168(ranged) + até 75% por missing HP.",
    passive_func=passiva_bring_it_down)

# ==========================================
# PASSIVA: Liandry's Torment
# ==========================================
def passiva_torment(hp_max): return hp_max * 0.01 * 6
def passiva_suffering(stacks=3): return min(stacks, 3) * 0.02

LIANDRYS_TORMENT = Item("Liandry's Torment", custo=3000, sell_price=2100,
    ap=60, hp=300,
    keywords=['torment', 'suffering'], tags=['ap', 'health', 'burn', 'mage'],
    build_path=['Haunting Guise', 'Fated Ashes'],
    passive_name="Torment + Suffering",
    passive_description="1% max HP/0.5s por 3s. +2% dano por segundo em combate (máx 6%).",
    passive_func=passiva_torment)

# ==========================================
# PASSIVA: Lich Bane
# ==========================================
def passiva_spellblade_lich_bane(ad_base, ap): return (ad_base * 0.75) + (ap * 0.45)

LICH_BANE = Item("Lich Bane", custo=2900, sell_price=2030,
    ap=100, ability_haste=10, movement_speed=0.06,
    keywords=['spellblade'], tags=['ap', 'ability_haste', 'movement', 'spellblade', 'on_hit', 'mage'],
    build_path=['Sheen', 'Aether Wisp', 'Blasting Wand'],
    passive_name="Spellblade",
    passive_description="Spellblade: 75% base AD (+45% AP) magic damage. +50% AS no ataque.",
    passive_func=passiva_spellblade_lich_bane)

# ==========================================
# PASSIVA: Locket of the Iron Solari
# ==========================================
def passiva_devotion(nivel_alvo): return 290 + (70 * (nivel_alvo - 1) / 17)

LOCKET = Item("Locket of the Iron Solari", custo=2200, sell_price=1540,
    hp=200, armor=30, mr=30, ability_haste=10,
    keywords=['devotion'], tags=['health', 'armor', 'magic_resist', 'ability_haste', 'shield', 'active', 'tank', 'support'],
    build_path=['Kindlegem', 'Cloth Armor', 'Null-Magic Mantle'],
    passive_name="Devotion",
    passive_description="Ativo: Shield 290-360 em área (90s CD).",
    passive_func=passiva_devotion)

# ==========================================
# PASSIVA: Lord Dominik's Regards
# ==========================================
def passiva_giant_slayer(bonus_hp_alvo): return min(0.15, bonus_hp_alvo / 10000)

LORD_DOMINIKS = Item("Lord Dominik's Regards", custo=3300, sell_price=2310,
    ad=35, crit_chance=0.25, percent_armor_pen=0.35,
    keywords=['fatality', 'giant_slayer'], tags=['ad', 'crit', 'armor_pen', 'marksman'],
    build_path=['Last Whisper', 'Noonquiver'],
    passive_name="Giant Slayer",
    passive_description="0% a 15% increased damage baseado no bonus HP do alvo.",
    passive_func=passiva_giant_slayer)

# ==========================================
# PASSIVA: Luden's Echo
# ==========================================
def passiva_echo(ap): return 75 + (ap * 0.05)

LUDENS_ECHO = Item("Luden's Echo", custo=2750, sell_price=1925,
    ap=100, mana=600, ability_haste=10,
    keywords=['echo'], tags=['ap', 'mana', 'ability_haste', 'mage'],
    build_path=['Lost Chapter', 'Hextech Alternator'],
    passive_name="Echo",
    passive_description="75 (+5% AP) magic damage. Stacks extras: +15-75 (+1-5% AP) (12s CD).",
    passive_func=passiva_echo)

# ==========================================
# PASSIVA: Malignance (CORRIGIDA - adicionado -10 MR)
# ==========================================
def passiva_scorn(): return 20

def passiva_hatefog(ap):
    """Ult cria zona: 15 (+1.25% AP) por 0.25s + -10 MR flat"""
    return {
        'dano_por_tick': 15 + (ap * 0.0125),
        'mr_reduction': 10
    }

MALIGNANCE = Item("Malignance", custo=2700, sell_price=1890,
    ap=90, mana=600, ability_haste=15, ultimate_haste=20,
    keywords=['scorn', 'hatefog'], tags=['ap', 'mana', 'ability_haste', 'mage'],
    build_path=['Lost Chapter', 'Blasting Wand'],
    passive_name="Scorn + Hatefog",
    passive_description="+20 ultimate haste. Ult cria zona: 15 (+1.25% AP) por 0.25s (3s). -10 MR flat.",
    passive_func=passiva_scorn)


# ==========================================
# ITEM DATABASE - LOTE 2
# ==========================================
ITEM_DATABASE_LENDARIOS_2 = {
    "Essence Reaver": ESSENCE_REAVER, "Experimental Hexplate": EXPERIMENTAL_HEXPLATE,
    "Fiendhunter Bolts": FIENDHUNTER_BOLTS, "Fimbulwinter": FIMBULWINTER,
    "Force of Nature": FORCE_OF_NATURE, "Frozen Heart": FROZEN_HEART,
    "Guardian Angel": GUARDIAN_ANGEL, "Guinsoo's Rageblade": GUINSOOS_RAGEBLADE,
    "Heartsteel": HEARTSTEEL, "Hexoptics C44": HEXOPTICS_C44,
    "Hextech Gunblade": HEXTECH_GUNBLADE, "Hextech Rocketbelt": HEXTECH_ROCKETBELT,
    "Hollow Radiance": HOLLOW_RADIANCE, "Horizon Focus": HORIZON_FOCUS,
    "Hubris": HUBRIS, "Hullbreaker": HULLBREAKER,
    "Iceborn Gauntlet": ICEBORN_GAUNTLET, "Immortal Shieldbow": IMMORTAL_SHIELDBOW,
    "Imperial Mandate": IMPERIAL_MANDATE, "Infinity Edge": INFINITY_EDGE,
    "Jak'Sho, The Protean": JAKSHO, "Kaenic Rookern": KAENIC_ROOKERN,
    "Knight's Vow": KNIGHTS_VOW, "Kraken Slayer": KRAKEN_SLAYER,
    "Liandry's Torment": LIANDRYS_TORMENT, "Lich Bane": LICH_BANE,
    "Locket of the Iron Solari": LOCKET, "Lord Dominik's Regards": LORD_DOMINIKS,
    "Luden's Echo": LUDENS_ECHO, "Malignance": MALIGNANCE,
}
# ==========================================
# LENDÁRIOS - LOTE 3 (29 itens) - COMPLETO COM PASSIVAS
# ==========================================

# ==========================================
# PASSIVA: Manamune
# ==========================================
def passiva_awe_manamune(mana_max):
    """AD = 2% maximum mana"""
    return mana_max * 0.02

MANAMUNE = Item("Manamune", custo=2900, sell_price=2030,
    ad=35, mana=500, ability_haste=15,
    keywords=['manaflow'], tags=['awe', 'ad', 'mana', 'ability_haste', 'fighter', 'marksman', 'assassin'],
    build_path=['Tear of the Goddess', "Caulfield's Warhammer", 'Long Sword'],
    builds_into=['Muramana'],
    passive_name="Awe + Manaflow",
    passive_description="AD = 2% max mana. Carga: +3 mana (+6 em campeão). Máx 360 mana bônus.",
    passive_func=passiva_awe_manamune)

# ==========================================
# PASSIVA: Maw of Malmortius
# ==========================================
def passiva_lifeline_maw(nivel, bonus_ad, melee=True):
    """Shield 200/150 +150%/112.5% bonus AD. +3% omnivamp ao ativar."""
    base = 200 if melee else 150
    scaling = 1.50 if melee else 1.125
    shield = base + (bonus_ad * scaling)
    return {'shield': shield, 'omnivamp': 0.03}

MAW_OF_MALMORTIUS = Item("Maw of Malmortius", custo=3100, sell_price=2170,
    ad=60, mr=40, ability_haste=15,
    keywords=['lifeline'], tags=['ad', 'magic_resist', 'ability_haste', 'shield', 'fighter', 'marksman', 'assassin'],
    build_path=['Hexdrinker', "Caulfield's Warhammer"],
    passive_name="Lifeline",
    passive_description="Shield 200/150 +150%/112.5% bonus AD. +3% omnivamp ao ativar (90s CD).",
    passive_func=passiva_lifeline_maw)

# ==========================================
# PASSIVA: Mejai's Soulstealer
# ==========================================
def passiva_glory_mejai(stacks=0):
    """+5 AP por stack (máx 25 = 125 AP). +10% MS com 10+ stacks."""
    ap = stacks * 5
    ms = 0.10 if stacks >= 10 else 0
    return {'ap': ap, 'ms': ms}

MEJAIS_SOULSTEALER = Item("Mejai's Soulstealer", custo=1500, sell_price=1050,
    ap=20, hp=100,
    keywords=['glory'], tags=['ap', 'health', 'movement', 'mage'],
    build_path=['Dark Seal'],
    passive_name="Glory",
    passive_description="+5 AP por stack (máx 25 = 125 AP). +10% MS com 10+ stacks. Perde 10 stacks ao morrer.",
    passive_func=passiva_glory_mejai)

# ==========================================
# PASSIVA: Mercurial Scimitar
# ==========================================
def passiva_quicksilver():
    """Ativo: Remove CC, +50% MS e ghosting por 2s (90s CD)"""
    return {'ms': 0.50, 'duracao': 2}

MERCURIAL_SCIMITAR = Item("Mercurial Scimitar", custo=3200, sell_price=2240,
    ad=50, mr=35, lifesteal=0.10,
    keywords=['quicksilver'], tags=['ad', 'magic_resist', 'lifesteal', 'active', 'fighter', 'marksman'],
    build_path=['Quicksilver Sash', 'Pickaxe', 'Vampiric Scepter'],
    passive_name="Quicksilver",
    passive_description="Ativo: Remove CC, +50% MS e ghosting por 2s (90s CD).",
    passive_func=passiva_quicksilver)

# ==========================================
# PASSIVA: Mikael's Blessing
# ==========================================
def passiva_purify(nivel_alvo):
    """Cura 100-250 (120s CD)"""
    return 100 + (150 * (nivel_alvo - 1) / 17)

MIKAELS_BLESSING = Item("Mikael's Blessing", custo=2300, sell_price=1610,
    hp=250, mana_regen=1.00, ability_haste=15, heal_shield_power=0.12,
    keywords=['purify'], tags=['health', 'mana', 'ability_haste', 'heal_shield', 'active', 'support'],
    build_path=['Kindlegem', 'Forbidden Idol'],
    passive_name="Purify",
    passive_description="Ativo: Remove CC, cura 100-250 (120s CD).",
    passive_func=passiva_purify)

# ==========================================
# PASSIVA: Moonstone Renewer
# ==========================================
def passiva_starlit_grace(shield_amount):
    """30% shield extra no aliado mais ferido"""
    return shield_amount * 0.30

MOONSTONE_RENEWER = Item("Moonstone Renewer", custo=2200, sell_price=1540,
    ap=25, hp=200, ability_haste=20, mana_regen=1.25,
    keywords=['starlit_grace'], tags=['ap', 'health', 'ability_haste', 'mana', 'heal', 'support'],
    build_path=['Kindlegem', 'Bandleglass Mirror'],
    passive_name="Starlit Grace",
    passive_description="30% shield extra no aliado mais ferido ao curar/buffar.",
    passive_func=passiva_starlit_grace)

# ==========================================
# PASSIVA: Morellonomicon
# ==========================================
def passiva_grievous_wounds():
    """Dano mágico aplica Grievous Wounds por 3s"""
    return True

MORELLONOMICON = Item("Morellonomicon", custo=2850, sell_price=1995,
    ap=75, hp=350, ability_haste=15,
    keywords=['grievous_wounds'], tags=['ap', 'health', 'ability_haste', 'grievous_wounds', 'mage', 'support'],
    build_path=['Oblivion Orb', 'Blasting Wand', 'Kindlegem'],
    passive_name="Grievous Wounds",
    passive_description="Dano mágico aplica Grievous Wounds por 3s.",
    passive_func=passiva_grievous_wounds)

# ==========================================
# PASSIVA: Mortal Reminder
# ==========================================
MORTAL_REMINDER = Item("Mortal Reminder", custo=3000, sell_price=2100,
    ad=35, crit_chance=0.25, percent_armor_pen=0.30,
    keywords=['fatality', 'grievous_wounds'], tags=['ad', 'crit', 'armor_pen', 'grievous_wounds', 'marksman'],
    build_path=["Executioner's Calling", 'Last Whisper', 'Cloak of Agility'],
    passive_name="Grievous Wounds",
    passive_description="Dano físico aplica Grievous Wounds por 3s.",
    passive_func=passiva_grievous_wounds)

# ==========================================
# PASSIVA: Muramana
# ==========================================
def passiva_shock(mana_max, melee=True):
    """AA on-hit: 1.2% max mana. Habilidade: 4%(melee)/3%(ranged) max mana (6.5s CD)"""
    return mana_max * (0.04 if melee else 0.03)

MURAMANA = Item("Muramana", custo=2900, sell_price=2030,
    ad=35, mana=1000, ability_haste=15,
    keywords=['muramana', 'shock'], tags=['awe', 'ad', 'mana', 'ability_haste', 'on_hit', 'fighter', 'marksman', 'assassin'],
    build_path=['Manamune'],
    passive_name="Awe + Shock",
    passive_description="AD = 2% max mana. AA: 1.2% max mana on-hit. Habilidade: 4%(melee)/3%(ranged) max mana (6.5s CD).",
    passive_func=passiva_awe_manamune)

# ==========================================
# PASSIVA: Nashor's Tooth
# ==========================================
def passiva_icathian_bite(ap):
    """15 (+15% AP) bonus magic damage on-hit"""
    return 15 + (ap * 0.15)

NASHORS_TOOTH = Item("Nashor's Tooth", custo=2900, sell_price=2030,
    ap=80, attack_speed=0.50, ability_haste=15,
    keywords=['icathian_bite'], tags=['ap', 'attack_speed', 'ability_haste', 'on_hit', 'marksman', 'mage'],
    build_path=['Recurve Bow', 'Blasting Wand', 'Fiendish Codex'],
    passive_name="Icathian Bite",
    passive_description="15 (+15% AP) bonus magic damage on-hit.",
    passive_func=passiva_icathian_bite)

# ==========================================
# PASSIVA: Navori Flickerblade
# ==========================================
def passiva_transcendence():
    """AA on-attack reduz CD de habilidades básicas em 15%"""
    return 0.15

NAVORI_FLICKERBLADE = Item("Navori Flickerblade", custo=2650, sell_price=1855,
    attack_speed=0.40, crit_chance=0.25, movement_speed=0.04,
    keywords=['transcendence'], tags=['attack_speed', 'crit', 'movement', 'marksman'],
    build_path=['Dagger', 'Zeal', 'Dagger'],
    passive_name="Transcendence",
    passive_description="AA on-attack reduz CD de habilidades básicas em 15%.",
    passive_func=passiva_transcendence)

# ==========================================
# PASSIVA: Overlord's Bloodmail
# ==========================================
def passiva_tyranny(bonus_hp):
    """AD = 2.5% bonus health"""
    return bonus_hp * 0.025

def passiva_retribution(total_ad, missing_hp_percent):
    """+0% a 12% AD baseado em missing HP"""
    return total_ad * min(0.12, missing_hp_percent * 0.12)

OVERLORDS_BLOODMAIL = Item("Overlord's Bloodmail", custo=3300, sell_price=2310,
    ad=40, hp=550,
    keywords=['tyranny', 'retribution'], tags=['ad', 'health', 'fighter', 'tank'],
    build_path=['Tunneler', 'Tunneler'],
    passive_name="Tyranny + Retribution",
    passive_description="AD = 2.5% bonus HP. +0-12% AD baseado em missing HP.",
    passive_func=passiva_tyranny)

# ==========================================
# PASSIVA: Phantom Dancer
# ==========================================
def passiva_spectral_waltz():
    """Permanent ghosted"""
    return True

PHANTOM_DANCER = Item("Phantom Dancer", custo=2650, sell_price=1855,
    attack_speed=0.65, crit_chance=0.25, movement_speed=0.10,
    keywords=['spectral_waltz'], tags=['attack_speed', 'crit', 'movement', 'marksman'],
    build_path=['Dagger', 'Zeal', 'Dagger'],
    passive_name="Spectral Waltz",
    passive_description="Permanent ghosted.",
    passive_func=passiva_spectral_waltz)

# ==========================================
# PASSIVA: Profane Hydra
# ==========================================
def passiva_heretical_cleave(ad):
    """Ativo: 80% AD physical damage em área (10s CD)"""
    return ad * 0.80

PROFANE_HYDRA = Item("Profane Hydra", custo=2850, sell_price=1995,
    ad=55, lethality=18, ability_haste=10,
    keywords=['hydra', 'heretical_cleave', 'cleave'], tags=['ad', 'lethality', 'ability_haste', 'active', 'on_hit', 'cleave', 'assassin'],
    build_path=['Tiamat', 'The Brutalizer'],
    passive_name="Heretical Cleave + Cleave",
    passive_description="Ativo: 80% AD em área (10s CD). Cleave: 40%(melee)/20%(ranged) AD em área.",
    passive_func=passiva_heretical_cleave)

# ==========================================
# PASSIVA: Protoplasm Harness
# ==========================================
def passiva_protoplasm_harness(nivel, bonus_armor, bonus_mr):
    """Abaixo de 30% HP: +200-300 HP, cura, +MS, +tenacity, +size"""
    hp_bonus = 200 + (100 * (nivel - 1) / 17)
    heal = (200 + (200 * (nivel - 1) / 17)) + ((bonus_armor + bonus_mr) * 1.75)
    return {'hp_bonus': hp_bonus, 'heal': heal, 'ms': 0.10, 'tenacity': 0.25, 'size': 0.15}

PROTOPLASM_HARNESS = Item("Protoplasm Harness", custo=2500, sell_price=1750,
    hp=600, ability_haste=20,
    keywords=['lifeline'], tags=['health', 'ability_haste', 'shield', 'tank'],
    build_path=['Kindlegem', "Giant's Belt"],
    passive_name="Lifeline",
    passive_description="Abaixo de 30% HP: +200-300 HP, cura 200-400 (+175% bonus armor+MR), +10% MS, +25% tenacity.",
    passive_func=passiva_protoplasm_harness)

# ==========================================
# PASSIVA: Rabadon's Deathcap
# ==========================================
def passiva_magical_opus(ap):
    """+30% total AP"""
    return ap * 0.30

RABADON = Item("Rabadon's Deathcap", custo=3500, sell_price=2450,
    ap=130,
    keywords=['magical_opus'], tags=['ap', 'mage'],
    build_path=['Needlessly Large Rod', 'Needlessly Large Rod'],
    passive_name="Magical Opus",
    passive_description="+30% total AP.",
    passive_func=passiva_magical_opus)

# ==========================================
# PASSIVA: Randuin's Omen
# ==========================================
def passiva_humility():
    """Ativo: 70% slow por 2s em área (90s CD)"""
    return 0.70

def passiva_resilience():
    """-30% dano de críticos"""
    return 0.30

RANDUINS_OMEN = Item("Randuin's Omen", custo=2700, sell_price=1890,
    hp=350, armor=75,
    keywords=['humility', 'resilience'], tags=['health', 'armor', 'active', 'tank'],
    build_path=["Warden's Mail", "Giant's Belt"],
    passive_name="Humility + Resilience",
    passive_description="Ativo: 70% slow por 2s (90s CD). -30% dano de críticos.",
    passive_func=passiva_humility)

# ==========================================
# PASSIVA: Rapid Firecannon
# ==========================================
def passiva_energized_sharpshooter(AS):
    """Energizado: +35% range (cap 150). 40 magic damage (~5s por proc)"""
    tempo_por_proc = max(2.5, 100 / (AS * 12))
    return {'range_bonus': 0.35, 'cap': 150, 'dano': 40, 'dps': 40 / tempo_por_proc}

RAPID_FIRECANNON = Item("Rapid Firecannon", custo=2650, sell_price=1855,
    attack_speed=0.35, crit_chance=0.25, movement_speed=0.04,
    keywords=['sharpshooter'], tags=['energized', 'attack_speed', 'crit', 'movement', 'energized', 'on_hit', 'marksman'],
    build_path=['Zeal', "Scout's Slingshot"],
    passive_name="Energized + Sharpshooter",
    passive_description="+35% range (cap 150). 40 magic damage on-hit energizado (~5s CD).",
    passive_func=passiva_energized_sharpshooter)

# ==========================================
# PASSIVA: Ravenous Hydra
# ==========================================
def passiva_ravenous_crescent(ad):
    """Ativo: 80% AD em área (100% lifesteal efetivo)"""
    return ad * 0.80

RAVENOUS_HYDRA = Item("Ravenous Hydra", custo=3300, sell_price=2310,
    ad=65, ability_haste=15, lifesteal=0.12,
    keywords=['hydra', 'ravenous_crescent', 'cleave'], tags=['ad', 'ability_haste', 'lifesteal', 'active', 'on_hit', 'cleave', 'fighter'],
    build_path=['Tiamat', 'Vampiric Scepter', "Caulfield's Warhammer"],
    passive_name="Ravenous Crescent + Cleave",
    passive_description="Ativo: 80% AD em área (100% lifesteal efetivo). Cleave: 40%/20% AD.",
    passive_func=passiva_ravenous_crescent)

# ==========================================
# PASSIVA: Redemption
# ==========================================
def passiva_intervention(nivel_alvo):
    """Cura 150-350. 10% max HP true damage em inimigos (90s CD)"""
    return 150 + (200 * (nivel_alvo - 1) / 17)

REDEMPTION = Item("Redemption", custo=2250, sell_price=1575,
    ap=30, ability_haste=15, mana_regen=1.00, heal_shield_power=0.10,
    keywords=['intervention'], tags=['ap', 'ability_haste', 'mana', 'heal_shield', 'active', 'support'],
    build_path=['Fiendish Codex', 'Forbidden Idol'],
    passive_name="Intervention",
    passive_description="Ativo: Cura 150-350, 10% max HP true damage em inimigos (90s CD).",
    passive_func=passiva_intervention)

# ==========================================
# PASSIVA: Riftmaker
# ==========================================
def passiva_void_corruption(stacks=4, melee=True):
    """+2% dano por stack (máx 8%). Máx stacks: 10%(melee)/6%(ranged) omnivamp"""
    dano = min(stacks, 4) * 0.02
    omnivamp = (0.10 if melee else 0.06) if stacks >= 4 else 0
    return {'dano': dano, 'omnivamp': omnivamp}

def passiva_void_infusion(bonus_hp):
    """AP = 2% bonus health"""
    return bonus_hp * 0.02

RIFTMAKER = Item("Riftmaker", custo=3100, sell_price=2170,
    ap=70, hp=350, ability_haste=15,
    keywords=['void_corruption', 'void_infusion'], tags=['ap', 'health', 'ability_haste', 'omnivamp', 'mage'],
    build_path=['Haunting Guise', 'Fiendish Codex'],
    passive_name="Void Corruption + Void Infusion",
    passive_description="+2% dano por stack (máx 8%). Máx stacks: 10%(melee)/6%(ranged) omnivamp. AP = 2% bonus HP.",
    passive_func=passiva_void_corruption)

# ==========================================
# PASSIVA: Rod of Ages
# ==========================================
def passiva_timeless(minutos=0):
    """+10 HP, +30 mana, +3 AP por minuto (máx 10 stacks)"""
    stacks = min(minutos, 10)
    return {'hp': stacks * 10, 'mana': stacks * 30, 'ap': stacks * 3}

ROD_OF_AGES = Item("Rod of Ages", custo=2600, sell_price=1820,
    ap=45, hp=350, mana=500,
    keywords=['eternity', 'timeless'], tags=['ap', 'health', 'mana', 'mage'],
    build_path=['Blasting Wand', 'Catalyst of Aeons'],
    passive_name="Timeless + Eternity",
    passive_description="+10 HP, +30 mana, +3 AP por minuto (máx 10).",
    passive_func=passiva_timeless)

# ==========================================
# PASSIVA: Runaan's Hurricane
# ==========================================
def passiva_winds_fury(ad, on_hit_total):
    """Bolts em 2 alvos: 55% AD + TODOS os on-hits"""
    return (ad * 0.55) + on_hit_total

RUNAANS_HURRICANE = Item("Runaan's Hurricane", custo=2650, sell_price=1855,
    attack_speed=0.40, crit_chance=0.25, movement_speed=0.04,
    keywords=['winds_fury'], tags=['attack_speed', 'crit', 'movement', 'on_hit', 'marksman'],
    build_path=['Zeal', "Scout's Slingshot"],
    passive_name="Wind's Fury",
    passive_description="Bolts em 2 alvos: 55% AD + aplica TODOS os efeitos on-hit.",
    passive_func=passiva_winds_fury)

# ==========================================
# PASSIVA: Rylai's Crystal Scepter
# ==========================================
def passiva_rimefrost():
    """Slow 30% por 1s ao dar dano de habilidade"""
    return 0.30

RYLAIS = Item("Rylai's Crystal Scepter", custo=2600, sell_price=1820,
    ap=65, hp=400,
    keywords=['rimefrost'], tags=['ap', 'health', 'mage'],
    build_path=['Blasting Wand', "Giant's Belt", 'Amplifying Tome'],
    passive_name="Rimefrost",
    passive_description="Slow 30% por 1s ao dar dano de habilidade.",
    passive_func=passiva_rimefrost)

# ==========================================
# PASSIVA: Seraph's Embrace
# ==========================================
def passiva_awe_seraph(mana_max):
    """AP = 2% bonus mana. Shield = 18% max mana (90s CD)"""
    return {'ap': mana_max * 0.02, 'shield': mana_max * 0.18}

SERAPHS_EMBRACE = Item("Seraph's Embrace", custo=2900, sell_price=2030,
    ap=70, mana=1000, ability_haste=25,
    keywords=['lifeline'], tags=['awe', 'ap', 'mana', 'ability_haste', 'shield', 'mage'],
    build_path=["Archangel's Staff"],
    passive_name="Awe + Lifeline",
    passive_description="AP = 2% bonus mana. Shield = 18% max mana ao cair abaixo de 30% HP (90s CD).",
    passive_func=passiva_awe_seraph)

# ==========================================
# PASSIVA: Serpent's Fang
# ==========================================
def passiva_shield_reaver(melee=True):
    """-50%(melee)/35%(ranged) shields por 3s"""
    return 0.50 if melee else 0.35

SERPENTS_FANG = Item("Serpent's Fang", custo=2500, sell_price=1750,
    ad=55, lethality=15,
    keywords=['shield_reaver'], tags=['ad', 'lethality', 'assassin'],
    build_path=['Serrated Dirk', 'Pickaxe'],
    passive_name="Shield Reaver",
    passive_description="-50%(melee)/35%(ranged) shields por 3s.",
    passive_func=passiva_shield_reaver)

# ==========================================
# PASSIVA: Serylda's Grudge
# ==========================================
def passiva_bitter_cold():
    """Slow 30% por 1s em alvos abaixo de 50% HP"""
    return 0.30

SERYLDAS_GRUDGE = Item("Serylda's Grudge", custo=3000, sell_price=2100,
    ad=45, ability_haste=15, percent_armor_pen=0.35,
    keywords=['fatality', 'bitter_cold'], tags=['ad', 'ability_haste', 'armor_pen', 'assassin'],
    build_path=["Caulfield's Warhammer", 'Last Whisper'],
    passive_name="Bitter Cold",
    passive_description="Slow 30% por 1s em alvos abaixo de 50% HP.",
    passive_func=passiva_bitter_cold)

# ==========================================
# PASSIVA: Shadowflame
# ==========================================
def passiva_cinderbloom(dano_magico):
    """+20% dano mágico/true em alvos abaixo de 40% HP"""
    return dano_magico * 1.20

SHADOWFLAME = Item("Shadowflame", custo=3200, sell_price=2240,
    ap=110, magic_pen_flat=15,
    keywords=['cinderbloom'], tags=['ap', 'magic_pen', 'mage'],
    build_path=['Hextech Alternator', 'Needlessly Large Rod'],
    passive_name="Cinderbloom",
    passive_description="+20% dano mágico/true em alvos abaixo de 40% HP.",
    passive_func=passiva_cinderbloom)

# ==========================================
# PASSIVA: Shurelya's Battlesong
# ==========================================
def passiva_inspiring_speech():
    """Ativo: +30% MS para time por 4s (75s CD)"""
    return 0.30

SHURELYAS = Item("Shurelya's Battlesong", custo=2200, sell_price=1540,
    ap=50, ability_haste=15, mana_regen=1.25, movement_speed=0.04,
    keywords=['inspiring_speech'], tags=['ap', 'ability_haste', 'mana', 'movement', 'active', 'support'],
    build_path=['Aether Wisp', 'Bandleglass Mirror'],
    passive_name="Inspiring Speech",
    passive_description="Ativo: +30% MS para time por 4s (75s CD).",
    passive_func=passiva_inspiring_speech)


# ==========================================
# ITEM DATABASE - LOTE 3
# ==========================================
ITEM_DATABASE_LENDARIOS_3 = {
    "Manamune": MANAMUNE, "Maw of Malmortius": MAW_OF_MALMORTIUS,
    "Mejai's Soulstealer": MEJAIS_SOULSTEALER, "Mercurial Scimitar": MERCURIAL_SCIMITAR,
    "Mikael's Blessing": MIKAELS_BLESSING, "Moonstone Renewer": MOONSTONE_RENEWER,
    "Morellonomicon": MORELLONOMICON, "Mortal Reminder": MORTAL_REMINDER,
    "Muramana": MURAMANA, "Nashor's Tooth": NASHORS_TOOTH,
    "Navori Flickerblade": NAVORI_FLICKERBLADE, "Overlord's Bloodmail": OVERLORDS_BLOODMAIL,
    "Phantom Dancer": PHANTOM_DANCER, "Profane Hydra": PROFANE_HYDRA,
    "Protoplasm Harness": PROTOPLASM_HARNESS, "Rabadon's Deathcap": RABADON,
    "Randuin's Omen": RANDUINS_OMEN, "Rapid Firecannon": RAPID_FIRECANNON,
    "Ravenous Hydra": RAVENOUS_HYDRA, "Redemption": REDEMPTION,
    "Riftmaker": RIFTMAKER, "Rod of Ages": ROD_OF_AGES,
    "Runaan's Hurricane": RUNAANS_HURRICANE, "Rylai's Crystal Scepter": RYLAIS,
    "Seraph's Embrace": SERAPHS_EMBRACE, "Serpent's Fang": SERPENTS_FANG,
    "Serylda's Grudge": SERYLDAS_GRUDGE, "Shadowflame": SHADOWFLAME,
    "Shurelya's Battlesong": SHURELYAS,
}

# ==========================================
# LENDÁRIOS - LOTE 4 (29 itens) - CORRIGIDO FINAL
# ==========================================

# ==========================================
# PASSIVA: Solstice Sleigh
# ==========================================
def passiva_going_sledding(nivel):
    hp_bonus = 50 + (180 * (nivel - 1) / 17)
    return {'ms': 0.20, 'hp_bonus': hp_bonus}

SOLSTICE_SLEIGH = Item("Solstice Sleigh", custo=400, sell_price=160,
    hp=200, hp5=0.75, mana_regen=0.75, gold_per_10=9,
    keywords=['starter', 'going_sledding'], tags=['support', 'health', 'mana'],
    build_path=['Bounty of Worlds'],
    passive_name="Going Sledding",
    passive_description="Ao dar CC: +20% MS e +50-230 HP por 2.5s (30s CD).",
    passive_func=passiva_going_sledding)

# ==========================================
# PASSIVA: Spear of Shojin
# ==========================================
def passiva_dragonforce(): return 25
def passiva_focused_will(stacks=4): return min(stacks, 4) * 0.03

SPEAR_OF_SHOJIN = Item("Spear of Shojin", custo=3100, sell_price=2170,
    ad=45, hp=450,
    keywords=['dragonforce', 'focused_will'], tags=['ad', 'health', 'fighter'],
    build_path=['Pickaxe', 'Tunneler', 'Ruby Crystal'],
    passive_name="Dragonforce + Focused Will",
    passive_description="+25 basic ability haste. +3% dano por stack (máx 4 = 12%).",
    passive_func=passiva_dragonforce)

# ==========================================
# PASSIVA: Spirit Visage (CORRIGIDA)
# ==========================================
def passiva_boundless_vitality(lifesteal=0, omnivamp=0):
    return {'lifesteal': lifesteal * 1.25, 'omnivamp': omnivamp * 1.25}

SPIRIT_VISAGE = Item("Spirit Visage", custo=2700, sell_price=1890,
    hp=400, mr=50, ability_haste=10, hp5=1.0,
    keywords=['boundless_vitality'], tags=['health', 'magic_resist', 'ability_haste', 'tank'],
    build_path=["Spectre's Cowl", 'Kindlegem'],
    passive_name="Boundless Vitality",
    passive_description="+25% lifesteal e omnivamp (multiplica o stat). +25% healing/shielding/regen.",
    passive_func=passiva_boundless_vitality)

# ==========================================
# PASSIVA: Staff of Flowing Water
# ==========================================
def passiva_rapids(): return {'ap': 40, 'ah': 15}

STAFF_OF_FLOWING_WATER = Item("Staff of Flowing Water", custo=2250, sell_price=1575,
    ap=35, ability_haste=10, mana_regen=1.25, heal_shield_power=0.10,
    keywords=['rapids'], tags=['ap', 'ability_haste', 'mana', 'heal_shield', 'support'],
    build_path=['Fiendish Codex', 'Forbidden Idol'],
    passive_name="Rapids",
    passive_description="Ao curar/buffar aliado: +40 AP e +15 AH por 6s.",
    passive_func=passiva_rapids)

# ==========================================
# PASSIVA: Statikk Shiv (CORRIGIDA - aplica on-hit no chain)
# ==========================================
def passiva_energized_electrospark(nivel, AS, on_hit_total):
    dano = 60
    alvos = min(8, 4 + int((nivel - 1) // 4))
    tempo_por_proc = max(2.5, 100 / (AS * 15))
    return {'dano': dano + on_hit_total, 'alvos': alvos, 'dps': (dano + on_hit_total) / tempo_por_proc}

STATIKK_SHIV = Item("Statikk Shiv", custo=3000, sell_price=2100,
    ad=45, ap=45, attack_speed=0.30, movement_speed=0.04,
    keywords=['electroshock', 'electrospark'], tags=['energized', 'ad', 'ap', 'attack_speed', 'movement', 'energized', 'on_hit', 'marksman'],
    build_path=["Scout's Slingshot", 'Pickaxe', 'Aether Wisp'],
    passive_name="Electrospark",
    passive_description="Energizado: 60 magic + aplica on-hit em 4-8 alvos (~5s CD).",
    passive_func=passiva_energized_electrospark)

# ==========================================
# PASSIVA: Sterak's Gage
# ==========================================
def passiva_the_claws_that_catch(base_ad): return base_ad * 0.45
def passiva_lifeline_sterak(bonus_hp): return bonus_hp * 0.60

STERAKS_GAGE = Item("Sterak's Gage", custo=3200, sell_price=2240,
    hp=400, tenacity=0.20,
    keywords=['lifeline', 'the_claws_that_catch'], tags=['health', 'tenacity', 'shield', 'fighter'],
    build_path=['Pickaxe', 'Tunneler', 'Ruby Crystal'],
    passive_name="The Claws That Catch + Lifeline",
    passive_description="AD = 45% base AD. Shield = 60% bonus HP (decai 4.5s) (90s CD).",
    passive_func=passiva_the_claws_that_catch)

# ==========================================
# PASSIVA: Stormrazor
# ==========================================
def passiva_energized_bolt(AS):
    tempo_por_proc = max(2.5, 100 / (AS * 12))
    return {'dano': 100, 'ms': 0.45, 'dps': 100 / tempo_por_proc}

STORMRAZOR = Item("Stormrazor", custo=3200, sell_price=2240,
    ad=50, attack_speed=0.20, crit_chance=0.25,
    keywords=['bolt'], tags=['energized', 'ad', 'attack_speed', 'crit', 'energized', 'on_hit', 'marksman'],
    build_path=['B.F. Sword', 'Cloak of Agility', "Scout's Slingshot"],
    passive_name="Bolt",
    passive_description="Energizado: 100 magic damage on-hit + 45% MS por 1.5s (~5s CD).",
    passive_func=passiva_energized_bolt)

# ==========================================
# PASSIVA: Stormsurge
# ==========================================
def passiva_squall(ap): return 125 + (ap * 0.10)

STORMSURGE = Item("Stormsurge", custo=2800, sell_price=1960,
    ap=90, magic_pen_flat=15, movement_speed=0.06,
    keywords=['stormraider', 'squall'], tags=['ap', 'magic_pen', 'movement', 'mage'],
    build_path=['Hextech Alternator', 'Aether Wisp'],
    passive_name="Squall",
    passive_description="25% max HP em 2.5s ativa Squall: 125 (+10% AP) magic damage (30s CD).",
    passive_func=passiva_squall)

# ==========================================
# PASSIVA: Stridebreaker
# ==========================================
def passiva_breaking_shockwave(ad): return ad * 0.80

STRIDEBREAKER = Item("Stridebreaker", custo=3300, sell_price=2310,
    ad=40, attack_speed=0.25, hp=450,
    keywords=['hydra', 'breaking_shockwave', 'cleave'], tags=['ad', 'attack_speed', 'health', 'active', 'cleave', 'fighter'],
    build_path=['Tiamat', 'Phage', 'Dagger'],
    passive_name="Breaking Shockwave + Cleave",
    passive_description="Ativo: 80% AD em área, slow 35% por 3s (15s CD).",
    passive_func=passiva_breaking_shockwave)

# ==========================================
# PASSIVA: Sundered Sky
# ==========================================
def passiva_lightshield_strike(base_ad, missing_hp, melee=True):
    heal = (base_ad * (1.0 if melee else 0.50)) + (missing_hp * 0.06)
    return {'crit_bonus': 0.60, 'heal': heal}

SUNDERED_SKY = Item("Sundered Sky", custo=3100, sell_price=2170,
    ad=45, hp=400, ability_haste=10,
    keywords=['lightshield_strike'], tags=['ad', 'health', 'ability_haste', 'fighter'],
    build_path=['Tunneler', "Caulfield's Warhammer", 'Ruby Crystal'],
    passive_name="Lightshield Strike",
    passive_description="Crit por 60% bonus. Cura 100%(melee)/50%(ranged) base AD + 6% missing HP (10s CD).",
    passive_func=passiva_lightshield_strike)

# ==========================================
# PASSIVA: Sunfire Aegis
# ==========================================
def passiva_immolate_sunfire(bonus_hp): return 20 + (bonus_hp * 0.01)

SUNFIRE_AEGIS = Item("Sunfire Aegis", custo=2700, sell_price=1890,
    hp=350, armor=50, ability_haste=10,
    keywords=['immolate'], tags=['health', 'armor', 'ability_haste', 'burn', 'tank'],
    build_path=["Bami's Cinder", 'Chain Vest', 'Ruby Crystal'],
    passive_name="Immolate",
    passive_description="20 (+1% bonus HP) magic damage/s em área.",
    passive_func=passiva_immolate_sunfire)

# ==========================================
# PASSIVA: Terminus (CORRIGIDA)
# ==========================================
def passiva_shadow(): return 30

def passiva_juxtaposition(nivel):
    if nivel < 11: resist = 6
    elif nivel < 14: resist = 7
    else: resist = 8
    return {'resist_por_stack': resist, 'max_stacks': 3, 'pen_por_stack': 0.10, 'max_pen': 0.30}

TERMINUS = Item("Terminus", custo=3000, sell_price=2100,
    ad=30, attack_speed=0.35,
    keywords=['fatality', 'blight', 'shadow', 'juxtaposition'], tags=['ad', 'attack_speed', 'on_hit', 'armor_pen', 'magic_pen', 'fighter', 'marksman'],
    build_path=['Hearthbound Axe', 'Recurve Bow'],
    passive_name="Shadow + Juxtaposition",
    passive_description="30 magic on-hit. 3 Light (+6-8 resist) + 3 Dark (+10% pen) = 30% pen max.",
    passive_func=passiva_shadow)

# ==========================================
# PASSIVA: The Collector
# ==========================================
def passiva_death(): return 0.05
def passiva_taxes(): return 25

THE_COLLECTOR = Item("The Collector", custo=3000, sell_price=2100,
    ad=50, lethality=10, crit_chance=0.25,
    keywords=['death', 'taxes'], tags=['ad', 'lethality', 'crit', 'execute', 'marksman', 'assassin'],
    build_path=['Pickaxe', 'Serrated Dirk', 'Cloak of Agility'],
    passive_name="Death + Taxes",
    passive_description="Executa abaixo de 5% HP. +25g por kill.",
    passive_func=passiva_death)

# ==========================================
# PASSIVA: Thornmail
# ==========================================
def passiva_thorns_thornmail(armor_bonus): return 20 + (armor_bonus * 0.10)

THORNMAIL = Item("Thornmail", custo=2450, sell_price=1715,
    hp=150, armor=75,
    keywords=['thorns', 'grievous_wounds'], tags=['health', 'armor', 'grievous_wounds', 'tank'],
    build_path=['Bramble Vest', 'Chain Vest', 'Ruby Crystal'],
    passive_name="Thorns",
    passive_description="20 (+10% bonus armor) magic damage ao ser atingido. Grievous Wounds 3s.",
    passive_func=passiva_thorns_thornmail)

# ==========================================
# PASSIVA: Titanic Hydra
# ==========================================
def passiva_titanic_crescent(hp_max, melee=True): return hp_max * (0.04 if melee else 0.02)
def passiva_titanic_cleave(hp_max, melee=True): return hp_max * (0.01 if melee else 0.005)

TITANIC_HYDRA = Item("Titanic Hydra", custo=3300, sell_price=2310,
    ad=40, hp=600,
    keywords=['hydra', 'titanic_crescent', 'cleave'], tags=['ad', 'health', 'active', 'on_hit', 'cleave', 'fighter', 'tank'],
    build_path=['Tiamat', 'Tunneler', "Giant's Belt"],
    passive_name="Titanic Crescent + Cleave",
    passive_description="Ativo: 4%(melee)/2%(ranged) max HP (10s CD). Passivo: 1%(melee)/0.5%(ranged) max HP on-hit.",
    passive_func=passiva_titanic_crescent)

# ==========================================
# PASSIVA: Trinity Force
# ==========================================
def passiva_spellblade_trinity(ad_base): return ad_base * 2.0
def passiva_quicken(): return 20

TRINITY_FORCE = Item("Trinity Force", custo=3333, sell_price=2333,
    ad=36, attack_speed=0.30, hp=333, ability_haste=15,
    keywords=['spellblade', 'quicken'], tags=['ad', 'attack_speed', 'health', 'ability_haste', 'spellblade', 'on_hit', 'fighter', 'marksman'],
    build_path=['Sheen', 'Phage', 'Hearthbound Axe'],
    passive_name="Spellblade + Quicken",
    passive_description="Spellblade: 200% base AD (1.5s CD). +20 MS por 2s ao atacar.",
    passive_func=passiva_spellblade_trinity)

# ==========================================
# PASSIVA: Umbral Glaive
# ==========================================
def passiva_nightstalker(lethality): return 50 + (lethality * 1.5)

UMBRAL_GLAIVE = Item("Umbral Glaive", custo=2800, sell_price=1960,
    ad=60, lethality=18, ability_haste=15,
    keywords=['blackout', 'nightstalker'], tags=['ad', 'lethality', 'ability_haste', 'true_damage', 'assassin'],
    build_path=['Serrated Dirk', "Caulfield's Warhammer"],
    passive_name="Nightstalker",
    passive_description="50 (+1.5 por Lethality) true damage após não ser visto por 1s.",
    passive_func=passiva_nightstalker)

# ==========================================
# PASSIVA: Unending Despair
# ==========================================
def passiva_anguish(bonus_hp):
    dano = bonus_hp * 0.03
    return {'dano': dano, 'heal': dano * 2.50}

UNENDING_DESPAIR = Item("Unending Despair", custo=2800, sell_price=1960,
    hp=400, armor=50, ability_haste=15,
    keywords=['anguish'], tags=['health', 'armor', 'ability_haste', 'burn', 'tank'],
    build_path=['Chain Vest', 'Kindlegem', 'Ruby Crystal'],
    passive_name="Anguish",
    passive_description="A cada 4s: 3% bonus HP magic damage. Cura 250% do dano do item.",
    passive_func=passiva_anguish)

# ==========================================
# PASSIVA: Void Staff
# ==========================================
def passiva_void_staff(): return 0.40

VOID_STAFF = Item("Void Staff", custo=3000, sell_price=2100,
    ap=95, percent_magic_pen=0.40,
    keywords=['blight'], tags=['ap', 'magic_pen', 'mage'],
    build_path=['Blighting Jewel', 'Blasting Wand'],
    passive_name="Void Penetration",
    passive_description="40% magic penetration.",
    passive_func=passiva_void_staff)

# ==========================================
# PASSIVA: Voltaic Cyclosword
# ==========================================
def passiva_energized_firmament(hp_alvo, melee=True):
    return {'lethality': 15 if melee else 12, 'dano': min(hp_alvo * (0.09 if melee else 0.07), 200)}

VOLTAIC_CYCLOSWORD = Item("Voltaic Cyclosword", custo=3000, sell_price=2100,
    ad=55, lethality=10, ability_haste=10,
    keywords=['galvanize', 'firmament'], tags=['energized', 'ad', 'lethality', 'ability_haste', 'energized', 'on_hit', 'assassin'],
    build_path=['The Brutalizer', 'Long Sword', 'Long Sword'],
    passive_name="Firmament",
    passive_description="Energizado: +15/12 lethality + 9%/7% current HP (cap 200) (~5s CD).",
    passive_func=passiva_energized_firmament)

# ==========================================
# PASSIVA: Warmog's Armor
# ==========================================
def passiva_warmogs_heart(hp_max): return hp_max * 0.015
def passiva_warmogs_vitality(bonus_hp): return bonus_hp * 0.12

WARMOGS_ARMOR = Item("Warmog's Armor", custo=3100, sell_price=2170,
    hp=1000, hp5=1.0,
    keywords=['warmogs_heart', 'warmogs_vitality'], tags=['health', 'tank'],
    build_path=["Giant's Belt", "Giant's Belt", 'Crystalline Bracer'],
    passive_name="Warmog's Heart + Vitality",
    passive_description="1.5% max HP/0.5s FORA DE COMBATE (8s). +12% bonus HP from items.",
    passive_func=passiva_warmogs_heart)

# ==========================================
# PASSIVA: Whispering Circlet
# ==========================================
def passiva_harmony_whispering(bonus_mana): return bonus_mana * 0.005

WHISPERING_CIRCLET = Item("Whispering Circlet", custo=2250, sell_price=1575,
    hp=200, mana=300, mana_regen=0.75, heal_shield_power=0.08,
    keywords=['manaflow', 'harmony'], tags=['health', 'mana', 'heal_shield', 'support'],
    build_path=['Forbidden Idol', 'Ruby Crystal', 'Tear of the Goddess'],
    builds_into=['Diadem of Songs'],
    passive_name="Harmony + Manaflow",
    passive_description="+0.5% heal/shield power por bonus mana.",
    passive_func=passiva_harmony_whispering)

# ==========================================
# PASSIVA: Winter's Approach
# ==========================================
def passiva_winters_awe(bonus_mana): return bonus_mana * 0.15

WINTERS_APPROACH = Item("Winter's Approach", custo=2400, sell_price=1680,
    hp=550, mana=500, ability_haste=15,
    keywords=['manaflow'], tags=['awe', 'health', 'mana', 'ability_haste', 'tank'],
    build_path=['Tear of the Goddess', "Giant's Belt", 'Kindlegem'],
    builds_into=['Fimbulwinter'],
    passive_name="Awe + Manaflow",
    passive_description="HP = 15% bonus mana.",
    passive_func=passiva_winters_awe)

# ==========================================
# PASSIVA: Wit's End
# ==========================================
def passiva_fray(): return 45

WITS_END = Item("Wit's End", custo=2800, sell_price=1960,
    mr=45, attack_speed=0.50, tenacity=0.20,
    keywords=['fray'], tags=['magic_resist', 'attack_speed', 'tenacity', 'on_hit', 'fighter', 'marksman'],
    build_path=['Recurve Bow', 'Negatron Cloak', 'Recurve Bow'],
    passive_name="Fray",
    passive_description="45 magic damage on-hit.",
    passive_func=passiva_fray)

# ==========================================
# PASSIVA: Youmuu's Ghostblade
# ==========================================
def passiva_wraith_step(melee=True): return {'ms': 0.20 if melee else 0.15, 'duracao': 6 if melee else 4}
def passiva_haunt(melee=True): return 20 if melee else 10

YOUMUU = Item("Youmuu's Ghostblade", custo=2800, sell_price=1960,
    ad=55, lethality=18, movement_speed=0.04,
    keywords=['wraith_step', 'haunt'], tags=['ad', 'lethality', 'movement', 'active', 'assassin'],
    build_path=['Serrated Dirk', 'Rectrix', 'Long Sword'],
    passive_name="Wraith Step + Haunt",
    passive_description="Ativo: +20%(melee)/15%(ranged) MS + ghosting (45s CD). +20/10 MS fora de combate.",
    passive_func=passiva_wraith_step)

# ==========================================
# PASSIVA: Yun Tal Wildarrows (CORRIGIDA)
# ==========================================
def passiva_practice_makes_lethal(minutos=15):
    if minutos >= 15: return 0.25
    return 0.25 * (minutos / 15)

def passiva_flurry(): return 0.30

YUN_TAL_WILDARROWS = Item("Yun Tal Wildarrows", custo=3100, sell_price=2170,
    ad=50, attack_speed=0.45,
    keywords=['practice_makes_lethal', 'flurry'], tags=['ad', 'attack_speed', 'crit', 'marksman'],
    build_path=['B.F. Sword', "Scout's Slingshot", 'Long Sword'],
    passive_name="Practice Makes Lethal + Flurry",
    passive_description="Após 15min: 25% crit chance (stacks completos). +30% AS por 6s (30s CD).",
    passive_func=passiva_practice_makes_lethal)

# ==========================================
# PASSIVA: Zaz'Zak's Realmspike
# ==========================================
def passiva_void_explosion(ap, hp_alvo): return min(10 + (ap * 0.15) + (hp_alvo * 0.03), 300)

ZAZZAKS_REALMSPIKE = Item("Zaz'Zak's Realmspike", custo=400, sell_price=160,
    hp=200, hp5=0.75, mana_regen=0.75, gold_per_10=9,
    keywords=['starter', 'void_explosion'], tags=['support', 'health', 'mana', 'burn'],
    build_path=['Bounty of Worlds'],
    passive_name="Void Explosion",
    passive_description="10 (+15% AP) (+3% max HP) magic damage (10s CD, cap 300 em monstros).",
    passive_func=passiva_void_explosion)

# ==========================================
# PASSIVA: Zeke's Convergence
# ==========================================
def passiva_cryocombustion(): return 15
def passiva_frostfire_tempest(): return {'dano_por_tick': 7.5, 'slow': 0.30, 'duracao': 5}

ZEKES_CONVERGENCE = Item("Zeke's Convergence", custo=2200, sell_price=1540,
    hp=300, armor=25, mr=25, ability_haste=10, ultimate_haste=15,
    keywords=['cryocombustion', 'frostfire_tempest'], tags=['health', 'armor', 'magic_resist', 'ability_haste', 'burn', 'tank', 'support'],
    build_path=['Kindlegem', 'Cloth Armor', 'Null-Magic Mantle'],
    passive_name="Frostfire Tempest",
    passive_description="+15 ultimate haste. Ao usar ult: 7.5 magic/0.25s + slow 30% por 5s (45s CD).",
    passive_func=passiva_cryocombustion)

# ==========================================
# PASSIVA: Zhonya's Hourglass
# ==========================================
def passiva_time_stop(): return 2.5

ZHONYAS = Item("Zhonya's Hourglass", custo=3250, sell_price=2275,
    ap=105, armor=50,
    keywords=['stasis', 'time_stop'], tags=['ap', 'armor', 'active', 'mage'],
    build_path=['Needlessly Large Rod', "Seeker's Armguard"],
    passive_name="Time Stop",
    passive_description="Ativo: Stasis por 2.5s (120s CD).",
    passive_func=passiva_time_stop)


# ==========================================
# ITEM DATABASE - LOTE 4 (FINAL)
# ==========================================
ITEM_DATABASE_LENDARIOS_4 = {
    "Solstice Sleigh": SOLSTICE_SLEIGH, "Spear of Shojin": SPEAR_OF_SHOJIN,
    "Spirit Visage": SPIRIT_VISAGE, "Staff of Flowing Water": STAFF_OF_FLOWING_WATER,
    "Statikk Shiv": STATIKK_SHIV, "Sterak's Gage": STERAKS_GAGE,
    "Stormrazor": STORMRAZOR, "Stormsurge": STORMSURGE,
    "Stridebreaker": STRIDEBREAKER, "Sundered Sky": SUNDERED_SKY,
    "Sunfire Aegis": SUNFIRE_AEGIS, "Terminus": TERMINUS,
    "The Collector": THE_COLLECTOR, "Thornmail": THORNMAIL,
    "Titanic Hydra": TITANIC_HYDRA, "Trinity Force": TRINITY_FORCE,
    "Umbral Glaive": UMBRAL_GLAIVE, "Unending Despair": UNENDING_DESPAIR,
    "Void Staff": VOID_STAFF, "Voltaic Cyclosword": VOLTAIC_CYCLOSWORD,
    "Warmog's Armor": WARMOGS_ARMOR, "Whispering Circlet": WHISPERING_CIRCLET,
    "Winter's Approach": WINTERS_APPROACH, "Wit's End": WITS_END,
    "Youmuu's Ghostblade": YOUMUU, "Yun Tal Wildarrows": YUN_TAL_WILDARROWS,
    "Zaz'Zak's Realmspike": ZAZZAKS_REALMSPIKE, "Zeke's Convergence": ZEKES_CONVERGENCE,
    "Zhonya's Hourglass": ZHONYAS,
}

# ==========================================
# ITEM DATABASE COMPLETO (TODOS OS ITENS)
# ==========================================

ITEM_DATABASE_COMPLETO = {}

# Junta todos os dicionários
ITEM_DATABASE_COMPLETO.update(ITEM_DATABASE_STARTERS)
ITEM_DATABASE_COMPLETO.update(ITEM_DATABASE_BASIC)
ITEM_DATABASE_COMPLETO.update(ITEM_DATABASE_EPIC)
ITEM_DATABASE_COMPLETO.update(ITEM_DATABASE_BOOTS)
ITEM_DATABASE_COMPLETO.update(ITEM_DATABASE_LENDARIOS_1)
ITEM_DATABASE_COMPLETO.update(ITEM_DATABASE_LENDARIOS_2)
ITEM_DATABASE_COMPLETO.update(ITEM_DATABASE_LENDARIOS_3)
ITEM_DATABASE_COMPLETO.update(ITEM_DATABASE_LENDARIOS_4)

print(f"✅ ITEM_DATABASE_COMPLETO: {len(ITEM_DATABASE_COMPLETO)} itens carregados!")