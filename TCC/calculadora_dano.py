# ============================================
# calculadora_dano.py - MOTOR DE CÁLCULO DE DPS (COMPLETO)
# ============================================

from champion import *
from champions_data import *
from item import *
from formulas_dano import *
from habilidades import *
from runas import *



def aplicar_evolucao_tear(itens, toggles):
    """Se o toggle tear_stacks == 1, substitui Manamune→Muramana, etc.
    Regra global: qualquer lugar que use itens passa por aqui.
    """
    if not toggles or toggles.get('tear_stacks', 0) != 1:
        return itens

    mapa_evolucao = {
        'Manamune': 'Muramana',
        "Archangel's Staff": "Seraph's Embrace",
        "Winter's Approach": 'Fimbulwinter',
        'Whispering Circlet': 'Diadem of Songs',
    }

    itens_evoluidos = []
    for item in itens:
        nome_novo = mapa_evolucao.get(item.name)
        if nome_novo and nome_novo in ITEM_DATABASE_COMPLETO:
            itens_evoluidos.append(ITEM_DATABASE_COMPLETO[nome_novo])
        else:
            itens_evoluidos.append(item)
    return itens_evoluidos

# ============================================
# ORDENS DE UP POR CAMPEÃO
# ============================================

ORDENS_UP = {
    'Aatrox': ['Q', 'E', 'W', 'Q', 'Q', 'R', 'Q', 'E', 'Q', 'E', 'R', 'E', 'E', 'W', 'W', 'R', 'W', 'W'],
    'Ahri':   ['W', 'Q', 'E', 'Q', 'Q', 'R', 'Q', 'E', 'Q', 'E', 'R', 'E', 'E', 'W', 'W', 'R', 'W', 'W'],
    'Jinx':   ['Q', 'W', 'E', 'Q', 'Q', 'R', 'Q', 'W', 'Q', 'W', 'R', 'W', 'W', 'E', 'E', 'R', 'E', 'E'],
    'Zed':    ['Q', 'W', 'E', 'Q', 'Q', 'R', 'Q', 'E', 'Q', 'E', 'R', 'E', 'E', 'W', 'W', 'R', 'W', 'W'],
    'Tahm Kench': ['Q', 'W', 'E', 'Q', 'Q', 'R', 'Q', 'W', 'Q', 'W', 'R', 'W', 'W', 'E', 'E', 'R', 'E', 'E'],
}


def get_skill_levels(nivel, ordem_up):
    contagem = {'Q': 0, 'W': 0, 'E': 0, 'R': 0}
    for i in range(min(nivel, len(ordem_up))):
        contagem[ordem_up[i]] += 1
    contagem['Q'] = min(contagem['Q'], 5)
    contagem['W'] = min(contagem['W'], 5)
    contagem['E'] = min(contagem['E'], 5)
    contagem['R'] = min(contagem['R'], 3)
    return contagem


# ============================================
# SKILL CD
# ============================================

class SkillCD:
    def __init__(self, nome, cd_base, cast_time, is_ultimate=False):
        self.nome = nome
        self.cd_base = cd_base
        self.cast_time = cast_time
        self.is_ultimate = is_ultimate
        self.tempo_ultimo_uso = -999
        self.disponivel = True
    
    def cd_efetivo(self, ability_haste=0, ultimate_haste=0, basic_ability_haste=0, navori_cd_reducao=0.0):
        if self.is_ultimate:
            return self.cd_base / (1 + ultimate_haste / 100)
        ah_total = ability_haste + basic_ability_haste
        cd = self.cd_base / (1 + ah_total / 100)
        cd *= (1 - navori_cd_reducao)
        return cd
    
    def usar(self, tempo_atual):
        self.tempo_ultimo_uso = tempo_atual
        self.disponivel = False
    
    def atualizar(self, tempo_atual, ability_haste=0, ultimate_haste=0, basic_ability_haste=0, navori_cd_reducao=0.0):
        if not self.disponivel:
            cd = self.cd_efetivo(ability_haste, ultimate_haste, basic_ability_haste, navori_cd_reducao)
            if tempo_atual - self.tempo_ultimo_uso >= cd:
                self.disponivel = True


# ============================================
# Q ESPECIAL DO AATROX
# ============================================

class Q_Aatrox:
    def __init__(self, cd_base=6, cast_time=0.6, cd_entre=1.0):
        self.cd_base = cd_base
        self.cast_time = cast_time
        self.cd_entre = cd_entre
        self.casts_usados = 0
        self.tempo_ultimo_cast = -999
        self.em_recarga = False
        self.tempo_inicio_cd_real = -999
    
    def pode_usar(self, tempo_atual):
        if self.em_recarga:
            return False
        if self.casts_usados >= 3:
            return False
        if self.casts_usados == 0:
            return True
        return tempo_atual - self.tempo_ultimo_cast >= self.cd_entre
    
    def usar(self, tempo_atual):
        self.casts_usados += 1
        self.tempo_ultimo_cast = tempo_atual
        if self.casts_usados == 3:
            self.em_recarga = True
            self.tempo_inicio_cd_real = tempo_atual + self.cast_time
    
    def atualizar(self, tempo_atual, ability_haste=0, ultimate_haste=0, basic_ability_haste=0, navori_cd_reducao=0.0):
        if self.em_recarga:
            ah_total = ability_haste + basic_ability_haste
            cd_real = self.cd_base / (1 + ah_total / 100)
            cd_real *= (1 - navori_cd_reducao)
            if tempo_atual - self.tempo_inicio_cd_real >= cd_real:
                self.em_recarga = False
                self.casts_usados = 0


# ============================================
# ESTADO DAS RUNAS
# ============================================

class EstadoRunas:
    """Gerencia o estado das runas e dos itens, acumulando dano separado."""
    def __init__(self, pagina_runas, campeao, nivel, stats, hp_max_alvo, armor_alvo=80, mr_alvo=50):
        self.pagina = pagina_runas or {}
        self.campeao = campeao
        self.nivel = nivel
        self.stats = stats
        self.hp_max_alvo = hp_max_alvo
        self.hp_atual_alvo = hp_max_alvo
        self.armor_alvo = armor_alvo
        self.mr_alvo = mr_alvo

        self.estado = {}
        self.dano_por_runa = {}
        self.cura_por_runa = {}
        self.tempo_partida_min = 20
        self.farm_por_min = 8.5
        self.abates = 0

        self.mapas = {
            'precisao': RUNAS_PRECISAO,
            'dominacao': RUNAS_DOMINACAO,
            'feiticaria': RUNAS_FEITICARIA,
            'determinacao': RUNAS_DETERMINACAO,
            'inspiracao': RUNAS_INSPIRACAO,
        }

        self.runas_ativas = []
        for nome in self.pagina.values():
            if nome is None:
                continue
            for arvore, mapa in self.mapas.items():
                if nome in mapa:
                    self.runas_ativas.append((nome, mapa[nome]))
                    break

        # --- Shards (stats flats) ---
        self.shard_bonus = {
            'as_bonus': 0.0,
            'ad_bonus': 0.0,
            'ap_bonus': 0.0,
            'hp_bonus': 0.0,
            'armor_bonus': 0.0,
            'mr_bonus': 0.0,
            'tenacity_bonus': 0.0,
            'ah_bonus': 0.0,
        }
        shard1 = self.pagina.get('shard1')
        shard2 = self.pagina.get('shard2')
        shard3 = self.pagina.get('shard3')

        # Shard 1: AS, Adaptive, Haste
        if shard1 == 'as_10':
            self.shard_bonus['as_bonus'] += 0.10
        elif shard1 == 'adaptive_9':
            self.shard_bonus['ad_bonus'] += 9
            self.shard_bonus['ap_bonus'] += 15
        elif shard1 == 'haste_8':
            self.shard_bonus['ah_bonus'] += 8

        # Shard 2: Adaptive, Armor, MR
        if shard2 == 'adaptive_9':
            self.shard_bonus['ad_bonus'] += 9
            self.shard_bonus['ap_bonus'] += 15
        elif shard2 == 'armor_6':
            self.shard_bonus['armor_bonus'] += 6
        elif shard2 == 'mr_6':
            self.shard_bonus['mr_bonus'] += 6

        # Shard 3: HP flat, Tenacity, HP escala
        if shard3 == 'hp_65':
            self.shard_bonus['hp_bonus'] += 65
        elif shard3 == 'tenacity_10':
            self.shard_bonus['tenacity_bonus'] += 0.10
        elif shard3 == 'hp_escala':
            self.shard_bonus['hp_bonus'] += 10 + (180 - 10) * (self.nivel - 1) / 17

        # --- Spellblade ---
        self.spellblade_pronto = {}
        self.spellblade_ultimo_uso = {}

        # --- Malignance (zona de Hatefog) ---
        self.malignance_zona_tempo = -999
        self.malignance_zona_ativo = False
        self.malignance_mr_reducao = 0

        # Burn / DoT / Proc periódico
        self.burns_ativos = {}  # {nome_item: {'tempo_fim': X, 'dano_por_tick': Y}}
        self.ultimo_tick_burn = -999
        self.ultimo_tick_immolate = -999

        self.actualizer_bonus_ate = -999
        self.tempo_atual_contexto = 0.0

        # Contadores de ativos/ procs de itens
        self.proc_redemption_ultimo = -999
        self.proc_gunblade_ultimo = -999
        self.proc_actualizer_ultimo = -999
        self.proc_rocketbelt_ultimo = -999

        # Bloodsong (dano_bonus 8%/5% por 4s após skill)
        self.bloodsong_bonus_ate = -999

        self.hullbreaker_stacks = 0
        self.hullbreaker_ultimo_stack = -999

        # Liandry's Suffering: +2%/stack (máx 3 = 6%), reset 3s
        self.liandry_stacks = 0
        self.liandry_ultimo_dano = -999

        # Riftmaker Void Corruption: +2%/stack (máx 4 = 8%), reset 3s
        self.riftmaker_stacks = 0
        self.riftmaker_ultimo_dano = -999

        # Liandry's Suffering: +2%/stack (máx 3 = 6%), reset 3s
        self.liandry_stacks = 0
        self.liandry_inicio_combate = -999
        self.liandry_ultimo_dano = -999

        # Riftmaker Void Corruption: +2%/stack (máx 4 = 8%), reset 3s
        self.riftmaker_stacks = 0
        self.riftmaker_inicio_combate = -999
        self.riftmaker_ultimo_dano = -999

        # Navori — Transcendence
        self.navori_cd_reducao = 0.0

        # Hexplate — Overdrive
        self.hexplate_ativo = False
        self.hexplate_timer = 0.0
        self.hexplate_cd_restante = 0.0

        # Fiendhunter — Opening Barrage
        self.fiendhunter_ataques_restantes = 0
        self.fiendhunter_timer = 0.0
        self.fiendhunter_cd_restante = 0.0

        # Contadores de proc de itens (Alternator, Slingshot, Muramana, Sundered, Tiamat, Hydras, Stride)
        self.proc_alternator_ultimo = -999
        self.proc_slingshot_ultimo = -999
        self.proc_muramana_skill_ultimo = -999
        self.proc_sundered_ultimo = -999
        self.proc_tiamat_ultimo = -999
        self.proc_titanic_ultimo = -999
        self.proc_profane_ultimo = -999
        self.proc_ravenous_ultimo = -999
        self.proc_stridebreaker_ultimo = -999

        self.black_cleaver_stacks = 0
        self.black_cleaver_ultimo_stack = -999
        self.black_cleaver_shred = 0.0  # 0.0 a 0.30

        # Contadores de on-hit (Kraken, Guinsoo phantom)
        self.kraken_stacks = 0
        self.guinsoo_stacks = 0

        # Yun Tal — Flurry
        self.flurry_ativo = False
        self.flurry_timer = 0.0
        self.flurry_cd_restante = 0.0

        # Contadores de itens especiais
        self.collector_usado = False
        self.umbral_usado = False
        self.dano_collector_acumulado = 0.0
        self.escudo_acumulado = 0.0
        self.escudo_geral_acumulado = 0.0
        self.escudo_magico_acumulado = 0.0
        self.cura_itens_acumulada = 0.0
        self.blackfire_ap_bonus = 0.0
        self.log_collector = []

        # Yun Tal — Flurry
        self.flurry_ativo = False
        self.flurry_timer = 0.0
        self.flurry_cd_restante = 0.0

        # --- Crítico organizado ---
        self.aa_count = 0
        self.crit_count = 0
        self.proximo_crit_em = 0

        self.is_ultimate_contexto = False

        # --- Energizado (compartilhado: itens + Agilidade nos Pés) ---
        self.energizado = 0.0
        # Movimento: energizado por segundo (só acumula quando NÃO está castando/atacando)
        self.energizado_por_segundo = self.stats.get('movement_speed', 0) / 24.0
        self.ultimo_tempo_energizado = -1
        self.energizado_movimento_ativo = True
        self.energizado_movimento_fim = -999

        # Terminus — Juxtaposition
        self.terminus_light_stacks = 0
        self.terminus_dark_stacks = 0
        self.terminus_ultimo_aa = -999

        # --- Item haste (Cosmic Insight) ---
        self.item_haste = 0
        if self.pagina:
            for nome_runa in self.pagina.values():
                if nome_runa == 'perspicacia_cosmica':
                    self.item_haste = 10
                    break

    @property
    def armor_alvo_efetivo(self):
        """Armor do alvo com o shred do Black Cleaver aplicado."""
        return self.armor_alvo * (1 - self.black_cleaver_shred)


    def _contexto(self, atinge_alvo=False, dano_recente=0.0):
        stats_base = self.campeao.get_stats_at_level(self.nivel)
        return {
            'nivel': self.nivel,
            'melee': self.campeao.is_melee(),
            'hp_max_alvo': self.hp_max_alvo,
            'hp_atual_alvo': self.hp_atual_alvo,
            'hp_max_campeao': self.stats['hp'],
            'hp_atual_campeao': self.stats['hp'],
            'tempo_partida_min': self.tempo_partida_min,
            'farm_por_min': self.farm_por_min,
            'abate': False,
            'atinge_alvo': atinge_alvo,
            'ad_total': self.stats.get('ad', 0),
            'ap_total': self.stats.get('ap', 0),
            'ad_bonus': self.stats.get('ad', 0) - stats_base.get('ad', 0),
            'dano_recente': dano_recente,
            'bonus_armor': self.stats.get('armor', 0) - stats_base.get('armor', 0),
            'bonus_mr': self.stats.get('mr', 0) - stats_base.get('mr', 0),
            'bonus_hp': self.stats.get('hp', 0) - stats_base.get('hp', 0),
            'adaptive_type': self._detectar_adaptive_type(),
            'as_bonus_total': 0.0,
            'lethality': self.stats.get('lethality', 0),
            'percent_armor_pen': self.stats.get('percent_armor_pen', 0),
            'magic_pen_flat': self.stats.get('magic_pen_flat', 0),
            'percent_magic_pen': self.stats.get('percent_magic_pen', 0),
            'movement_speed': self.stats.get('movement_speed', 0),
        }

    def _detectar_adaptive_type(self):
        nome = self.campeao.name
        mapa = {
            'Aatrox': 'physical',
            'Zed': 'physical',
            'Jinx': 'physical',
            'Tahm Kench': 'magic',
            'Ahri': 'magic',
        }
        return mapa.get(nome, 'physical')

    def _multiplicadores_itens(self, itens):
        """Retorna dict com multiplicadores de dano concedidos por itens.
        - 'magico': multiplicador de dano mágico/true recebido pelo alvo
        - 'geral': multiplicador de dano geral
        """
        mults = {'magico': 0.0, 'geral': 0.0}

        if not itens:
            return mults

        hp_atual = self.hp_atual_alvo if self.hp_atual_alvo > 0 else self.hp_max_alvo
        hp_pct = hp_atual / self.hp_max_alvo if self.hp_max_alvo > 0 else 1.0
        attack_range = self.campeao.attack_range

        for item in itens:
            if item.name == "Abyssal Mask":
                mults['magico'] += 0.12
            elif item.name == "Shadowflame":
                if hp_pct < 0.40:
                    mults['magico'] += 0.20
            elif item.name == "Horizon Focus":
                mults['geral'] += 0.10
            elif item.name == "Imperial Mandate":
                mults['geral'] += 0.07
            elif item.name == "Lord Dominik's Regards":
                bonus_hp_alvo = 0
                mults['geral'] += min(0.15, bonus_hp_alvo / 10000)
            elif item.name == "Hexoptics C44":
                mults['geral'] += min(0.10, attack_range / 5000.0)
            elif item.name == "Spear of Shojin":
                mults['geral'] += 0.12
            elif item.name == "Riftmaker":
                # Void Corruption: +2%/stack (máx 4 = 8%)
                mults['geral'] += 0.02 * self.riftmaker_stacks
            elif item.name == "Liandry's Torment":
                # Suffering: +2%/stack (máx 3 = 6%)
                mults['geral'] += 0.02 * self.liandry_stacks
            elif item.name == "Haunting Guise":
                # Madness: +2%/stack (máx 3 = 6%) — assume 3 stacks em combate
                mults['geral'] += 0.06  
            elif item.name == "Bloodsong":
                melee = self.campeao.is_melee()
                mults['geral'] += 0.08 if melee else 0.05
            elif item.name == "Overlord's Bloodmail":
                # Retribution: assume 35% missing HP = +5% de AD
                mults['geral'] += 0.05

        return mults

    # ==========================================
    # PROCESSAR RUNAS (dano de runa)
    # ==========================================

    def processar(self, tempo_atual, tipo_evento, atinge_alvo=False, dano_recente=0.0, itens=None):
        self.tempo_atual_contexto = tempo_atual
        itens = itens or []
        ctx = self._contexto(atinge_alvo, dano_recente)
        mults = self._multiplicadores_itens(itens)

        for nome, hook in self.runas_ativas:
            self.estado[nome] = hook(self.estado.get(nome, {}), tempo_atual, tipo_evento, ctx)
            est = self.estado[nome]
            if 'dano' in est and est['dano'] > 0:
                dano_bruto = est['dano']
                tipo = est.get('dano_tipo', 'true')
                if tipo == 'physical':
                    armor_ef = calcular_armadura_efetiva(
                        self.armor_alvo_efetivo,
                        ctx.get('lethality', 0),
                        ctx.get('percent_armor_pen', 0),
                        self.nivel,
                    )
                    dano_final = dano_bruto * calcular_reducao_dano(armor_ef)
                elif tipo == 'magic':
                    mr_ef = calcular_mr_efetiva(
                        self.mr_alvo,
                        ctx.get('magic_pen_flat', 0),
                        ctx.get('percent_magic_pen', 0),
                    )
                    dano_final = dano_bruto * calcular_reducao_dano(mr_ef)
                else:
                    dano_final = dano_bruto

                if tipo == 'magic':
                    dano_final *= (1 + mults['magico'] + mults['geral'])
                else:
                    dano_final *= (1 + mults['geral'])

                self.dano_por_runa[nome] = self.dano_por_runa.get(nome, 0) + dano_final
                est['dano'] = 0
                est['dano_tipo'] = None
            if 'cura' in est and est['cura'] > 0:
                self.cura_por_runa[nome] = self.cura_por_runa.get(nome, 0) + est['cura']
                est['cura'] = 0

    def _processar_spellblade(self, itens, tempo_atual, tipo_evento):
        self.tempo_atual_contexto = tempo_atual
        """Processa spellblades (Sheen, Trinity, Iceborn, Lich Bane, ER, Dusk, Bloodsong)."""
        deltas = {'dano': 0.0, 'dano_fisico': 0.0, 'dano_magico': 0.0}

        if not itens:
            return deltas

        ctx = self._contexto()
        melee = self.campeao.is_melee()
        mults = self._multiplicadores_itens(itens)
        ad_base = self.campeao.get_stats_at_level(self.nivel).get('ad', 0)

        SPELLBLADES = {
            'Sheen': ('physical', lambda ctx, ad_base: ad_base * 1.00),
            'Trinity Force': ('physical', lambda ctx, ad_base: ad_base * 2.00),
            'Iceborn Gauntlet': ('physical', lambda ctx, ad_base: ad_base * 1.50),
            'Lich Bane': ('magic', lambda ctx, ad_base: ad_base * 0.75 + ctx.get('ap_total', 0) * 0.45),
            'Essence Reaver': ('physical', lambda ctx, ad_base: ad_base * 1.25 + min(50, ctx.get('crit_chance', 0) * 200)),
            'Dusk and Dawn': ('magic', lambda ctx, ad_base: ad_base * 0.75 + ctx.get('ap_total', 0) * 0.10),
            'Bloodsong': ('physical', lambda ctx, ad_base: ad_base * 1.00),
        }

        CD_SPELLBLADE = 1.5

        for item in itens:
            if item.name not in SPELLBLADES:
                continue

            tipo, formula = SPELLBLADES[item.name]

            if tipo_evento == 'habilidade':
                ultimo_uso = self.spellblade_ultimo_uso.get(item.name, -999)
                if tempo_atual - ultimo_uso >= CD_SPELLBLADE:
                    self.spellblade_pronto[item.name] = True

            elif tipo_evento == 'aa':
                if self.spellblade_pronto.get(item.name, False):
                    dano_bruto = formula(ctx, ad_base)

                    if tipo == 'physical':
                        armor_ef = calcular_armadura_efetiva(
                            self.armor_alvo_efetivo,
                            ctx.get('lethality', 0),
                            ctx.get('percent_armor_pen', 0),
                            self.nivel,
                        )
                        dano = dano_bruto * calcular_reducao_dano(armor_ef)
                        dano *= (1 + mults['geral'])
                        deltas['dano_fisico'] += dano
                    else:
                        mr_ef = calcular_mr_efetiva(
                            self.mr_alvo,
                            ctx.get('magic_pen_flat', 0),
                            ctx.get('percent_magic_pen', 0),
                        )
                        dano = dano_bruto * calcular_reducao_dano(mr_ef)
                        dano *= (1 + mults['magico'] + mults['geral'])
                        deltas['dano_magico'] += dano

                    deltas['dano'] += dano
                    self.spellblade_pronto[item.name] = False
                    self.spellblade_ultimo_uso[item.name] = tempo_atual

        return deltas

    # ==========================================
    # MALIGNANCE (só ultimate com dano)
    # ==========================================

    def _processar_malignance(self, itens, tempo_atual, tipo_evento):
        self.tempo_atual_contexto = tempo_atual
        """Processa Malignance (SÓ em ultimate COM dano)."""
        deltas = {'dano': 0.0, 'dano_fisico': 0.0, 'dano_magico': 0.0}

        tem_malignance = any(item.name == 'Malignance' for item in itens)
        if not tem_malignance:
            return deltas

        if self.malignance_zona_ativo and tempo_atual > self.malignance_zona_tempo:
            self.malignance_zona_ativo = False
            self.malignance_mr_reducao = 0

        if tipo_evento != 'ultimate':
            return deltas

        ctx = self._contexto()
        mults = self._multiplicadores_itens(itens)
        ap_total = ctx.get('ap_total', 0)

        dano_tick = 15 + ap_total * 0.0125
        num_ticks = 12
        dano_bruto_total = dano_tick * num_ticks

        mr_alvo_efetivo = max(0, self.mr_alvo - 10)

        mr_ef = calcular_mr_efetiva(
            mr_alvo_efetivo,
            ctx.get('magic_pen_flat', 0),
            ctx.get('percent_magic_pen', 0),
        )
        dano = dano_bruto_total * calcular_reducao_dano(mr_ef)
        dano *= (1 + mults['magico'] + mults['geral'])

        deltas['dano'] += dano
        deltas['dano_magico'] += dano

        self.malignance_zona_ativo = True
        self.malignance_zona_tempo = tempo_atual + 3.0
        self.malignance_mr_reducao = 10

        return deltas

    def _processar_proc_skill(self, itens, tempo_atual, tipo_evento):
        self.tempo_atual_contexto = tempo_atual
        """Processa procs de skill (Luden's, Stormsurge, Eclipse).
        Malignance NÃO está aqui (tem método próprio).
        """
        deltas = {'dano': 0.0, 'dano_fisico': 0.0, 'dano_magico': 0.0}

        if not itens:
            return deltas

        if tipo_evento != 'habilidade':
            return deltas

        ctx = self._contexto()
        melee = self.campeao.is_melee()
        mults = self._multiplicadores_itens(itens)
        item_haste = self.item_haste

        PROCS = {
            'Luden\'s Echo': (
                'magic', 12.0,
                lambda ctx: 75 + ctx.get('ap_total', 0) * 0.05
            ),
            'Stormsurge': (
                'magic', 30.0,
                lambda ctx: 125 + ctx.get('ap_total', 0) * 0.10
            ),
            'Eclipse': (
                'physical', 6.0,
                lambda ctx: self.hp_max_alvo * (0.06 if melee else 0.04)
            ),
            'Hextech Alternator': (
                'magic', 40.0,
                lambda ctx: 65
            ),
            'Scout\'s Slingshot': (
                'magic', 40.0,
                lambda ctx: 40
            ),
            'Muramana': (
                'physical', 6.5,
                lambda ctx: (self.stats.get('mana', 0) + sum(i.mana for i in itens)) * (0.04 if melee else 0.03)
            )
        }

        for item in itens:
            if item.name not in PROCS:
                continue

            tipo, cd_base, formula = PROCS[item.name]
            cd_efetivo = cd_base / (1 + item_haste / 100)

            chave_ultimo_uso = f'proc_{item.name}'
            ultimo_uso = self.estado.get(chave_ultimo_uso, -999)

            if tempo_atual - ultimo_uso < cd_efetivo:
                continue

            dano_bruto = formula(ctx)

            if tipo == 'physical':
                armor_ef = calcular_armadura_efetiva(
                    self.armor_alvo_efetivo,
                    ctx.get('lethality', 0),
                    ctx.get('percent_armor_pen', 0),
                    self.nivel,
                )
                dano = dano_bruto * calcular_reducao_dano(armor_ef)
                dano *= (1 + mults['geral'])
                deltas['dano_fisico'] += dano
            else:
                mr_ef = calcular_mr_efetiva(
                    self.mr_alvo,
                    ctx.get('magic_pen_flat', 0),
                    ctx.get('percent_magic_pen', 0),
                )
                dano = dano_bruto * calcular_reducao_dano(mr_ef)
                dano *= (1 + mults['magico'] + mults['geral'])
                deltas['dano_magico'] += dano

            deltas['dano'] += dano
            self.estado[chave_ultimo_uso] = tempo_atual

        return deltas

    # ==========================================
    # ENERGIZADO (compartilhado: itens + Agilidade nos Pés)
    # ==========================================

    def _processar_energizado(self, itens, tempo_atual, tipo_evento):

        self.tempo_atual_contexto = tempo_atual
        """Energizado compartilhado: Statikk, RFC, Stormrazor, Voltaic, Agilidade nos Pés.
        - AA: +6 de energizado
        - Skill (habilidade/ultimate): +12 de energizado
        - Movimento: +movement_speed/24 por segundo, SÓ quando NÃO está castando/atacando
        - Ao chegar em 100: próximo AA dispara TODOS os efeitos equipados
        - Voltaic também dispara em habilidade (Galvanize) com 100
        """
        deltas = {'dano': 0.0, 'dano_fisico': 0.0, 'dano_magico': 0.0, 'cura': 0.0, 'ms_bonus': 0.0}

        tem_energizado_item = any(
            item.name in ('Statikk Shiv', 'Rapid Firecannon', 'Stormrazor', 'Voltaic Cyclosword')
            for item in itens
        )
        tem_agilidade_pes = 'agilidade_pes' in self.pagina.values()

        if not tem_energizado_item and not tem_agilidade_pes:
            return deltas

        # ==========================================
        # Movimento (só acumula quando livre)
        # ==========================================
        if tipo_evento == 'tempo':
            if self.ultimo_tempo_energizado < 0:
                self.ultimo_tempo_energizado = tempo_atual
                return deltas

            delta = tempo_atual - self.ultimo_tempo_energizado
            self.ultimo_tempo_energizado = tempo_atual

            if self.energizado_movimento_fim > 0 and tempo_atual >= self.energizado_movimento_fim:
                self.energizado_movimento_ativo = True
                self.energizado_movimento_fim = -999

            if delta > 0 and self.energizado_movimento_ativo:
                self.energizado = min(100.0, self.energizado + self.energizado_por_segundo * delta)

            return deltas

        # ==========================================
        # Cast/ataque/canal → para o movimento
        # ==========================================
        DURACAO_CAST_PADRAO = 0.3
        DURACAO_AA_PADRAO = 0.25
        DURACAO_CANAL = 1.5

        if tipo_evento in ('habilidade', 'ultimate'):
            self.energizado_movimento_ativo = False
            self.energizado_movimento_fim = tempo_atual + DURACAO_CAST_PADRAO
        elif tipo_evento == 'aa':
            self.energizado_movimento_ativo = False
            self.energizado_movimento_fim = tempo_atual + DURACAO_AA_PADRAO
        elif tipo_evento == 'canal':
            self.energizado_movimento_ativo = False
            self.energizado_movimento_fim = tempo_atual + DURACAO_CANAL

        # ==========================================
        # Acumula energizado
        # ==========================================
        if tipo_evento == 'aa':
            self.energizado = min(100.0, self.energizado + 6.0)
        elif tipo_evento in ('habilidade', 'ultimate'):
            self.energizado = min(100.0, self.energizado + 12.0)
        else:
            return deltas

        # ==========================================
        # Condição de disparo
        # ==========================================
        tem_voltaic = any(item.name == 'Voltaic Cyclosword' for item in itens)

        pode_disparar = False
        if self.energizado >= 100.0:
            if tipo_evento == 'aa':
                pode_disparar = True
            elif tipo_evento in ('habilidade', 'ultimate') and tem_voltaic:
                pode_disparar = True

        if not pode_disparar:
            return deltas

        # ==========================================
        # Dispara todos os efeitos
        # ==========================================
        ctx = self._contexto()
        melee = self.campeao.is_melee()
        mults = self._multiplicadores_itens(itens)

        # --- Agilidade nos Pés (runa) ---
        if tem_agilidade_pes:
            nivel = ctx.get('nivel', 11)
            cura_base = (10 if melee else 6) + ((138.81 if melee else 83.29) * (nivel - 1) / 17)
            estado_runa = self.estado.get('agilidade_pes', {})
            heal_shield = self.stats.get('heal_shield_power', 0)
            estado_runa['cura'] = cura_base * (1 + heal_shield)
            estado_runa['ms'] = 0.20 if melee else 0.15
            self.estado['agilidade_pes'] = estado_runa
            deltas['cura'] += estado_runa['cura']
            deltas['ms_bonus'] += estado_runa['ms']

        # --- Itens energizados ---
        for item in itens:
            if item.name == 'Statikk Shiv':
                dano_bruto = 60
                mr_ef = calcular_mr_efetiva(
                    self.mr_alvo,
                    ctx.get('magic_pen_flat', 0),
                    ctx.get('percent_magic_pen', 0),
                )
                dano = dano_bruto * calcular_reducao_dano(mr_ef)
                dano *= (1 + mults['magico'] + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_magico'] += dano

            elif item.name == 'Rapid Firecannon':
                dano_bruto = 40
                mr_ef = calcular_mr_efetiva(
                    self.mr_alvo,
                    ctx.get('magic_pen_flat', 0),
                    ctx.get('percent_magic_pen', 0),
                )
                dano = dano_bruto * calcular_reducao_dano(mr_ef)
                dano *= (1 + mults['magico'] + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_magico'] += dano

            elif item.name == 'Stormrazor':
                dano_bruto = 100
                mr_ef = calcular_mr_efetiva(
                    self.mr_alvo,
                    ctx.get('magic_pen_flat', 0),
                    ctx.get('percent_magic_pen', 0),
                )
                dano = dano_bruto * calcular_reducao_dano(mr_ef)
                dano *= (1 + mults['magico'] + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_magico'] += dano
                deltas['ms_bonus'] += 0.45

            elif item.name == 'Voltaic Cyclosword':
                hp_atual = max(0, self.hp_atual_alvo)
                if hp_atual <= 0:
                    continue  # alvo morto, não dispara
                percent = 0.09 if melee else 0.07
                dano_bruto = min(hp_atual * percent, 200)
                armor_ef = calcular_armadura_efetiva(
                    self.armor_alvo_efetivo,
                    ctx.get('lethality', 0),
                    ctx.get('percent_armor_pen', 0),
                    self.nivel,
                )
                dano = dano_bruto * calcular_reducao_dano(armor_ef)
                dano *= (1 + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_fisico'] += dano

        # Reseta energizado
        self.energizado = 0.0

        return deltas

    def _processar_immolate(self, itens, tempo_atual, tipo_evento):

        self.tempo_atual_contexto = tempo_atual
        """Immolate contínuo (Bami's, Sunfire, Hollow). DPS em área, sempre ativo.
        Só ticka em 'tempo' (1s)."""
        deltas = {'dano': 0.0, 'dano_fisico': 0.0, 'dano_magico': 0.0}

        if not itens or tipo_evento != 'tempo':
            return deltas

        # Tick de 1s
        if tempo_atual - self.ultimo_tick_immolate < 1.0:
            return deltas
        self.ultimo_tick_immolate = tempo_atual

        ctx = self._contexto()
        mults = self._multiplicadores_itens(itens)
        bonus_hp = ctx.get('bonus_hp', 0)

        IMMOLATES = {
            'Bami\'s Cinder': lambda hp: 15,
            'Sunfire Aegis': lambda hp: 20 + hp * 0.015,
            'Hollow Radiance': lambda hp: 30 + hp * 0.02,
        }

        for item in itens:
            if item.name not in IMMOLATES:
                continue
            dano_bruto = IMMOLATES[item.name](bonus_hp)
            mr_ef = calcular_mr_efetiva(
                self.mr_alvo,
                ctx.get('magic_pen_flat', 0),
                ctx.get('percent_magic_pen', 0),
            )
            dano = dano_bruto * calcular_reducao_dano(mr_ef)
            dano *= (1 + mults['magico'] + mults['geral'])
            deltas['dano'] += dano
            deltas['dano_magico'] += dano

        return deltas


    def _processar_burn(self, itens, tempo_atual, tipo_evento):
        self.tempo_atual_contexto = tempo_atual
        """Burn por skill (Liandry's, Blackfire, Fated Ashes).
        - 'habilidade': aplica burn (3s, tick 0.5s, refresh)
        - 'tempo': ticka o burn (0.5s)"""
        deltas = {'dano': 0.0, 'dano_fisico': 0.0, 'dano_magico': 0.0}

        if not itens:
            return deltas

        ctx = self._contexto()
        mults = self._multiplicadores_itens(itens)
        hp_max = self.hp_max_alvo
        ap_total = ctx.get('ap_total', 0)

        BURNS = {
            'Liandry\'s Torment': hp_max * 0.01 * 6,   # 6% HP máx total
            'Blackfire Torch': 60 + ap_total * 0.06,   # 60 + 6% AP total
            'Fated Ashes': 15,                          # 15 total
        }

        DURACAO = 3.0
        NUM_TICKS = 6  # 3s / 0.5s

        # Aplicar burn em skill
        if tipo_evento == 'habilidade':
            for item in itens:
                if item.name not in BURNS:
                    continue
                self.burns_ativos[item.name] = {
                    'tempo_fim': tempo_atual + DURACAO,
                    'dano_por_tick': BURNS[item.name] / NUM_TICKS,
                }
            return deltas

        # Tickar burn em tempo (0.5s)
        if tipo_evento != 'tempo':
            return deltas

        if tempo_atual - self.ultimo_tick_burn < 0.5:
            return deltas
        self.ultimo_tick_burn = tempo_atual

        for nome_item in list(self.burns_ativos.keys()):
            info = self.burns_ativos[nome_item]
            if tempo_atual >= info['tempo_fim']:
                del self.burns_ativos[nome_item]
                continue
            dano_tick = info['dano_por_tick']
            mr_ef = calcular_mr_efetiva(
                self.mr_alvo,
                ctx.get('magic_pen_flat', 0),
                ctx.get('percent_magic_pen', 0),
            )
            dano = dano_tick * calcular_reducao_dano(mr_ef)
            dano *= (1 + mults['magico'] + mults['geral'])
            deltas['dano'] += dano
            deltas['dano_magico'] += dano

        # Blackfire: +8% AP enquanto o burn do Blackfire está ativo (2 inimigos × 4%)
        if 'Blackfire Torch' in self.burns_ativos:
            self.blackfire_ap_bonus = 0.08
        else:
            self.blackfire_ap_bonus = 0.0

        return deltas

    def _processar_proc_periodico(self, itens, tempo_atual, tipo_evento):

        self.tempo_atual_contexto = tempo_atual
        """Procs periódicos: Unending Despair (4s), Zaz'Zak's (10s), Zeke's (ult, 5s).
        Simplificação do Zeke's: aplica todo o dano em 5s quando o ult é usado."""
        deltas = {'dano': 0.0, 'dano_fisico': 0.0, 'dano_magico': 0.0, 'cura': 0.0}

        if not itens:
            return deltas

        ctx = self._contexto()
        mults = self._multiplicadores_itens(itens)
        bonus_hp = ctx.get('bonus_hp', 0)
        ap_total = ctx.get('ap_total', 0)
        hp_max = self.hp_max_alvo

        # --- Unending Despair (a cada 4s) ---
        tem_unending = any(item.name == 'Unending Despair' for item in itens)
        if tem_unending and tipo_evento == 'tempo':
            ultimo = self.estado.get('unending_ultimo', -999)
            if tempo_atual - ultimo >= 4.0:
                self.estado['unending_ultimo'] = tempo_atual
                dano_bruto = bonus_hp * 0.03
                mr_ef = calcular_mr_efetiva(self.mr_alvo, ctx.get('magic_pen_flat', 0), ctx.get('percent_magic_pen', 0))
                dano = dano_bruto * calcular_reducao_dano(mr_ef)
                dano *= (1 + mults['magico'] + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_magico'] += dano
                deltas['cura'] += dano * 2.50

        # --- Zaz'Zak's Realmspike (CD 10s, em habilidade) ---
        tem_zaz = any(item.name == "Zaz'Zak's Realmspike" for item in itens)
        if tem_zaz and tipo_evento == 'habilidade':
            ultimo = self.estado.get('zaz_ultimo', -999)
            if tempo_atual - ultimo >= 10.0:
                self.estado['zaz_ultimo'] = tempo_atual
                dano_bruto = 10 + ap_total * 0.15 + hp_max * 0.03
                mr_ef = calcular_mr_efetiva(self.mr_alvo, ctx.get('magic_pen_flat', 0), ctx.get('percent_magic_pen', 0))
                dano = dano_bruto * calcular_reducao_dano(mr_ef)
                dano *= (1 + mults['magico'] + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_magico'] += dano

        # --- Zeke's (ult, dano total em 5s) ---
        tem_zeke = any(item.name == "Zeke's Convergence" for item in itens)
        if tem_zeke and (tipo_evento == 'ultimate' or self.is_ultimate_contexto):
            ultimo = self.estado.get('zeke_ultimo', -999)
            if tempo_atual - ultimo >= 45.0:
                self.estado['zeke_ultimo'] = tempo_atual
                # 7.5 por 0.25s × 20 ticks (5s) = 150 total
                dano_bruto = 150
                mr_ef = calcular_mr_efetiva(self.mr_alvo, ctx.get('magic_pen_flat', 0), ctx.get('percent_magic_pen', 0))
                dano = dano_bruto * calcular_reducao_dano(mr_ef)
                dano *= (1 + mults['magico'] + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_magico'] += dano

        return deltas

    def _processar_runaan(self, itens, tempo_atual, tipo_evento, dano_aa_principal, critou):
        """Runaan's Hurricane: 2 flechas em alvos extras (60% AD + on-hits).
        Só para campeões ranged. Pode critar (se o AA principal critou).
        Só processa em 'aa'.
        Retorna dict com 'dano', 'dano_fisico', 'dano_magico' e 'alvos_atingidos'.
        - 'alvos_atingidos' = 2 (as 2 flechas) se ranged, 0 se melee.
        """
        deltas = {'dano': 0.0, 'dano_fisico': 0.0, 'dano_magico': 0.0, 'alvos_atingidos': 0}

        if not itens or tipo_evento != 'aa':
            return deltas

        tem_runaan = any(item.name == "Runaan's Hurricane" for item in itens)
        if not tem_runaan:
            return deltas

        # Validação: Runaan's é só para ranged
        if self.campeao.is_melee():
            return deltas

        ctx = self._contexto()
        mults = self._multiplicadores_itens(itens)
        ad_total = self.stats.get('ad', 0)

        # Dano base por flecha: 60% AD
        dano_bruto_flecha = ad_total * 0.60

        # Crítico (se o AA principal critou)
        if critou:
            crit_chance = min(self.stats.get('crit_chance', 0), 1.0)
            crit_multiplier = self.stats.get('crit_damage', 200) / 100
            dano_bruto_flecha *= (1 + crit_chance * (crit_multiplier - 1))

        # Mitigação
        armor_ef = calcular_armadura_efetiva(
            self.armor_alvo_efetivo,
            ctx.get('lethality', 0),
            ctx.get('percent_armor_pen', 0),
            self.nivel,
        )
        dano_flecha = dano_bruto_flecha * calcular_reducao_dano(armor_ef)
        dano_flecha *= (1 + mults['geral'])

        # 2 flechas (2 alvos extras)
        dano_2_flechas = dano_flecha * 2

        # On-hits também aplicam (BotRK, Wit's, etc.)
        on_hit_extra = 0.0
        for item in itens:
            if not item.passive_func:
                continue
            if item.name == "Blade of the Ruined King":
                hp_atual_alvo = self.hp_atual_alvo if self.hp_atual_alvo > 0 else self.hp_max_alvo
                dano_bruto = item.passive_func(hp_atual_alvo, False)  # ranged
                dano = dano_bruto * calcular_reducao_dano(armor_ef)
                dano *= (1 + mults['geral'])
                on_hit_extra += dano * 2  # 2 flechas
            elif item.name == "Wit's End":
                dano_bruto = item.passive_func()
                mr_ef = calcular_mr_efetiva(
                    self.mr_alvo,
                    ctx.get('magic_pen_flat', 0),
                    ctx.get('percent_magic_pen', 0),
                )
                dano = dano_bruto * calcular_reducao_dano(mr_ef)
                dano *= (1 + mults['magico'] + mults['geral'])
                on_hit_extra += dano * 2

        deltas['dano'] += dano_2_flechas + on_hit_extra
        deltas['dano_fisico'] += dano_2_flechas + on_hit_extra
        deltas['alvos_atingidos'] = 2

        return deltas

    def _processar_extras_on_hit(self, itens, tempo_atual, tipo_evento):
        """Extras on-hit: Kraken (3º AA), Terminus (stacks), Guinsoo phantom (3º AA).
        Só processa em 'aa' (não em skill)."""
        deltas = {'dano': 0.0, 'dano_fisico': 0.0, 'dano_magico': 0.0, 'as_bonus': 0.0, 'escudo': 0.0, 'cura': 0.0}
        self.tempo_atual_contexto = tempo_atual
        if not itens or tipo_evento != 'aa':
            return deltas

        ctx = self._contexto()
        mults = self._multiplicadores_itens(itens)
        melee = self.campeao.is_melee()
        nivel = self.nivel

        tem_kraken = any(item.name == 'Kraken Slayer' for item in itens)
        tem_terminus = any(item.name == 'Terminus' for item in itens)
        tem_guinsoo = any(item.name == "Guinsoo's Rageblade" for item in itens)

        # CULL — on-hit heal (+3 HP por AA)
        if any(item.name == "Cull" for item in itens):
            deltas['cura'] += 3

        # YUN TAL — Flurry (+30% AS por 6s, CD 30s)
        if any(item.name == "Yun Tal Wildarrows" for item in itens) and tipo_evento == 'aa':
            # Expira se passou 6s
            if self.flurry_ativo and tempo_atual >= self.flurry_timer:
                self.flurry_ativo = False

            # Reduz CD
            if self.flurry_cd_restante > 0:
                self.flurry_cd_restante = max(0, self.flurry_cd_restante - 1.0)

            # Ativa se possível
            if not self.flurry_ativo and self.flurry_cd_restante <= 0:
                self.flurry_ativo = True
                self.flurry_timer = tempo_atual + 6.0
                self.flurry_cd_restante = 30.0

        # HEARTSTEEL — Colossal Consumption (1× por combate)
        if any(item.name == 'Heartsteel' for item in itens):
            if not hasattr(self, '_heartsteel_usado'):
                self._heartsteel_usado = False
            if not self._heartsteel_usado:
                self._heartsteel_usado = True
                dano_bruto = 70 + (self.hp_max_alvo * 0.06)
                armor_ef = calcular_armadura_efetiva(
                    self.armor_alvo_efetivo,
                    ctx.get('lethality', 0),
                    ctx.get('percent_armor_pen', 0),
                    nivel,
                )
                dano = dano_bruto * calcular_reducao_dano(armor_ef)
                dano *= (1 + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_fisico'] += dano

        # TERMINUS — Shadow (30 + 10% bonus AD + 10% AP, on-hit mágico)
        if any(item.name == 'Terminus' for item in itens):
            ad_bonus = self.stats.get('ad', 0) - self.campeao.get_stats_at_level(nivel).get('ad', 0)
            ap_total = self.stats.get('ap', 0)
            dano_bruto = 30 + (ad_bonus * 0.10) + (ap_total * 0.10)
            mr_ef = calcular_mr_efetiva(
                self.mr_alvo,
                ctx.get('magic_pen_flat', 0),
                ctx.get('percent_magic_pen', 0),
            )
            dano = dano_bruto * calcular_reducao_dano(mr_ef)
            dano *= (1 + mults['magico'] + mults['geral'])
            deltas['dano'] += dano
            deltas['dano_magico'] += dano

        # TERMINUS — Juxtaposition (Light/Dark dinâmico)
        if any(item.name == 'Terminus' for item in itens) and tipo_evento == 'aa':
            # Expira stacks se passou 5s sem AA
            if tempo_atual - self.terminus_ultimo_aa >= 5.0:
                self.terminus_light_stacks = 0
                self.terminus_dark_stacks = 0

            # Alterna Light/Dark
            if self.terminus_light_stacks + self.terminus_dark_stacks < 6:
                if self.terminus_light_stacks <= self.terminus_dark_stacks:
                    if self.terminus_light_stacks < 3:
                        self.terminus_light_stacks += 1
                else:
                    if self.terminus_dark_stacks < 3:
                        self.terminus_dark_stacks += 1

            self.terminus_ultimo_aa = tempo_atual

            # Shadow (on-hit mágico)
            ad_bonus = self.stats.get('ad', 0) - self.campeao.get_stats_at_level(nivel).get('ad', 0)
            ap_total = self.stats.get('ap', 0)
            dano_bruto = 30 + (ad_bonus * 0.10) + (ap_total * 0.10)
            mr_ef = calcular_mr_efetiva(
                self.mr_alvo,
                ctx.get('magic_pen_flat', 0),
                ctx.get('percent_magic_pen', 0) + (self.terminus_dark_stacks * 0.10),  # pen Dark
            )
            dano = dano_bruto * calcular_reducao_dano(mr_ef)
            dano *= (1 + mults['magico'] + mults['geral'])
            deltas['dano'] += dano
            deltas['dano_magico'] += dano

        # NAVORI — Transcendence (on-hit reduz CD em 10%)
        if any(item.name == "Navori Flickerblade" for item in itens) and tipo_evento == 'aa':
            self.navori_cd_reducao = 0.10

        # FIENDHUNTER — Opening Barrage (aplica nos 3 AAs após ult)
        if any(item.name == "Fiendhunter Bolts" for item in itens):
            if self.fiendhunter_ataques_restantes > 0 and tempo_atual <= self.fiendhunter_timer:
                # +50% AS (não implementado aqui — implementar no as_atual/stats_efetivos_agora)
                # Crit forçado (implementar no dano_auto_ataque)
                self.fiendhunter_ataques_restantes -= 1

        # YUN TAL — Flurry (+30% AS por 6s, CD 30s, reduzido por on-hit/crit)
        if any(item.name == "Yun Tal Wildarrows" for item in itens):
            # Atualiza o CD
            if self.flurry_cd_restante > 0:
                self.flurry_cd_restante = max(0, self.flurry_cd_restante - (tempo_atual - getattr(self, '_flurry_ultimo_tempo', tempo_atual)))
            self._flurry_ultimo_tempo = tempo_atual

            # Se o Flurry está ativo, verifica expiração
            if self.flurry_ativo and tempo_atual >= self.flurry_timer:
                self.flurry_ativo = False

            # Se não está ativo e o CD zerou, dispara no AA
            if not self.flurry_ativo and self.flurry_cd_restante <= 0:
                self.flurry_ativo = True
                self.flurry_timer = tempo_atual + 6.0
                self.flurry_cd_restante = 30.0

            # Reduz o CD por on-hit/crit (simplificação: -1s por AA, -2s se critou)
            if self.flurry_cd_restante > 0:
                self.flurry_cd_restante = max(0, self.flurry_cd_restante - 1.0)  # -1s por on-hit

        # YUN TAL — Flurry (+30% AS por 6s, CD 30s, reduzido por on-hit/crit)
        if any(item.name == "Yun Tal Wildarrows" for item in itens):
            # Atualiza o CD
            if self.flurry_cd_restante > 0:
                self.flurry_cd_restante = max(0, self.flurry_cd_restante - (tempo_atual - getattr(self, '_flurry_ultimo_tempo', tempo_atual)))
            self._flurry_ultimo_tempo = tempo_atual

            # Se o Flurry está ativo, verifica expiração
            if self.flurry_ativo and tempo_atual >= self.flurry_timer:
                self.flurry_ativo = False

            # Se não está ativo e o CD zerou, dispara no AA
            if not self.flurry_ativo and self.flurry_cd_restante <= 0:
                self.flurry_ativo = True
                self.flurry_timer = tempo_atual + 6.0
                self.flurry_cd_restante = 30.0

            # Reduz o CD por on-hit/crit (simplificação: -1s por AA, -2s se critou)
            if self.flurry_cd_restante > 0:
                self.flurry_cd_restante = max(0, self.flurry_cd_restante - 1.0)  # -1s por on-hit

        # DEAD MAN'S PLATE — Shipwrecker (1º hit = 100 stacks, resto = 10)
        if any(item.name == "Dead Man's Plate" for item in itens):
            ad_base = self.campeao.get_stats_at_level(nivel).get('ad', 0)
            if not hasattr(self, '_dmp_primeiro_hit_usado'):
                self._dmp_primeiro_hit_usado = False
            if not self._dmp_primeiro_hit_usado:
                momentum = 100  # 1º hit: 100 stacks
                self._dmp_primeiro_hit_usado = True
            else:
                momentum = 10  # hits seguintes: 10 stacks
            dano_bruto = (momentum / 100.0) * 40 + (momentum / 100.0) * ad_base
            armor_ef = calcular_armadura_efetiva(
                self.armor_alvo_efetivo,
                ctx.get('lethality', 0),
                ctx.get('percent_armor_pen', 0),
                nivel,
            )
            dano = dano_bruto * calcular_reducao_dano(armor_ef)
            dano *= (1 + mults['geral'])
            deltas['dano'] += dano
            deltas['dano_fisico'] += dano

        # TIAMAT — Crescent (ativo): 75% AD em área (10s CD)
        tem_tiamat = any(item.name == 'Tiamat' for item in itens)
        if tem_tiamat and tipo_evento == 'aa':
            if tempo_atual - self.proc_tiamat_ultimo >= 10.0:
                self.proc_tiamat_ultimo = tempo_atual
                ad_total = self.stats.get('ad', 0)
                dano_crescent = ad_total * 0.75
                armor_ef = calcular_armadura_efetiva(
                    self.armor_alvo_efetivo,
                    ctx.get('lethality', 0),
                    ctx.get('percent_armor_pen', 0),
                    nivel,
                )
                dano_crescent *= calcular_reducao_dano(armor_ef)
                dano_crescent *= (1 + mults['geral'])
                deltas['dano'] += dano_crescent
                deltas['dano_fisico'] += dano_crescent

        # KRAKEN SLAYER — 3º AA
        if tem_kraken:
            self.kraken_stacks += 1
            if self.kraken_stacks >= 3:
                self.kraken_stacks = 0
                base = (150 if melee else 120) + ((60 if melee else 48) * (nivel - 1) / 17)
                hp_atual = max(0, self.hp_atual_alvo)
                missing_pct = 0.0
                if self.hp_max_alvo > 0:
                    missing_pct = 1.0 - (hp_atual / self.hp_max_alvo)
                dano_bruto = base * (1 + missing_pct * 0.75)
                armor_ef = calcular_armadura_efetiva(
                    self.armor_alvo_efetivo,
                    ctx.get('lethality', 0),
                    ctx.get('percent_armor_pen', 0),
                    nivel,
                )
                dano = dano_bruto * calcular_reducao_dano(armor_ef)
                dano *= (1 + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_fisico'] += dano

        # TERMINUS — stacks de Light/Dark
        if tem_terminus:
            self.terminus_stacks = getattr(self, 'terminus_stacks', 0) + 1
            if self.terminus_stacks > 6:
                self.terminus_stacks = 6
            dano_bruto = 30
            mr_ef = calcular_mr_efetiva(
                self.mr_alvo,
                ctx.get('magic_pen_flat', 0),
                ctx.get('percent_magic_pen', 0),
            )
            dano = dano_bruto * calcular_reducao_dano(mr_ef)
            dano *= (1 + mults['magico'] + mults['geral'])
            deltas['dano'] += dano
            deltas['dano_magico'] += dano

        # GUINSOO PHANTOM — 3º AA (on-hit 2x)
        if tem_guinsoo:
            self.guinsoo_stacks += 1
            if self.guinsoo_stacks >= 3:
                self.guinsoo_stacks = 0
                dano_bruto = 30
                mr_ef = calcular_mr_efetiva(
                    self.mr_alvo,
                    ctx.get('magic_pen_flat', 0),
                    ctx.get('percent_magic_pen', 0),
                )
                dano = dano_bruto * calcular_reducao_dano(mr_ef)
                dano *= (1 + mults['magico'] + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_magico'] += dano

        # RECURVE BOW — 15 physical on-hit
        tem_recurve = any(item.name == 'Recurve Bow' for item in itens)
        if tem_recurve:
            dano_bruto = 15
            armor_ef = calcular_armadura_efetiva(
                self.armor_alvo_efetivo,
                ctx.get('lethality', 0),
                ctx.get('percent_armor_pen', 0),
                nivel,
            )
            dano = dano_bruto * calcular_reducao_dano(armor_ef)
            dano *= (1 + mults['geral'])
            deltas['dano'] += dano
            deltas['dano_fisico'] += dano

        # HULLBREAKER — Skipper: stacks em AA, consome com 5 (ou 4) stacks
        tem_hull = any(item.name == 'Hullbreaker' for item in itens)
        if tem_hull:
            self.hullbreaker_stacks = getattr(self, 'hullbreaker_stacks', 0)
            self.hullbreaker_ultimo_stack = getattr(self, 'hullbreaker_ultimo_stack', -999)

            # Expira stacks se passou 10s
            if self.hullbreaker_stacks > 0 and tempo_atual - self.hullbreaker_ultimo_stack >= 10.0:
                self.hullbreaker_stacks = 0

            # Aplica stack em AA
            self.hullbreaker_stacks = min(self.hullbreaker_stacks + 1, 5)
            self.hullbreaker_ultimo_stack = tempo_atual

            # Consome com 5 stacks (ou 4, no jogo real — vou usar 5 pra simplificar)
            if self.hullbreaker_stacks >= 5:
                self.hullbreaker_stacks = 0
                ad_base = self.campeao.get_stats_at_level(nivel).get('ad', 0)
                ad_scaling = 1.20 if melee else 0.84
                hp_scaling = 0.05 if melee else 0.035
                dano_bruto = (ad_base * ad_scaling) + (self.hp_max_alvo * hp_scaling)
                armor_ef = calcular_armadura_efetiva(
                    self.armor_alvo_efetivo,
                    ctx.get('lethality', 0),
                    ctx.get('percent_armor_pen', 0),
                    nivel,
                )
                dano = dano_bruto * calcular_reducao_dano(armor_ef)
                dano *= (1 + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_fisico'] += dano

        # MURAMANA — AA: 1.2% max mana on-hit
        tem_muramana = any(item.name == 'Muramana' for item in itens)
        if tem_muramana:
            mana_max = self.stats.get('mana', 0) + sum(i.mana for i in itens)
            dano_bruto = mana_max * 0.012
            armor_ef = calcular_armadura_efetiva(
                self.armor_alvo_efetivo,
                ctx.get('lethality', 0),
                ctx.get('percent_armor_pen', 0),
                nivel,
            )
            dano = dano_bruto * calcular_reducao_dano(armor_ef)
            dano *= (1 + mults['geral'])
            deltas['dano'] += dano
            deltas['dano_fisico'] += dano

        # SUNDERED SKY — Crit 60% + heal (CD 10s por alvo)
        tem_sundered = any(item.name == 'Sundered Sky' for item in itens)
        if tem_sundered:
            if tempo_atual - self.proc_sundered_ultimo >= 10.0:
                self.proc_sundered_ultimo = tempo_atual
                ad_base = self.campeao.get_stats_at_level(nivel).get('ad', 0)
                ad_total = self.stats.get('ad', 0)
                dano_bruto = ad_total * 0.60
                armor_ef = calcular_armadura_efetiva(
                    self.armor_alvo_efetivo,
                    ctx.get('lethality', 0),
                    ctx.get('percent_armor_pen', 0),
                    nivel,
                )
                dano = dano_bruto * calcular_reducao_dano(armor_ef)
                dano *= (1 + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_fisico'] += dano
                # Cura do Sundered Sky: 90% base AD (melee) / 45% base AD (ranged) + 4% missing HP
                missing_hp_alvo = max(0, self.hp_max_alvo - self.hp_atual_alvo)
                missing_hp_alvo = min(missing_hp_alvo, self.hp_max_alvo)  # cap no HP máx do alvo
                if melee:
                    cura_sundered = ad_base * 0.90 + missing_hp_alvo * 0.04
                else:
                    cura_sundered = ad_base * 0.45 + missing_hp_alvo * 0.04
                deltas['cura'] += cura_sundered

        # TIAMAT / PROFANE / RAVENOUS / STRIDEBREAKER — Cleave
        itens_com_cleave = ['Tiamat', 'Profane Hydra', 'Ravenous Hydra', 'Stridebreaker']
        tem_cleave = any(item.name in itens_com_cleave for item in itens)
        if tem_cleave:
            ad_total = self.stats.get('ad', 0)
            percent = 0.40 if melee else 0.20
            dano_bruto = ad_total * percent
            armor_ef = calcular_armadura_efetiva(
                self.armor_alvo_efetivo,
                ctx.get('lethality', 0),
                ctx.get('percent_armor_pen', 0),
                nivel,
            )
            dano = dano_bruto * calcular_reducao_dano(armor_ef)
            dano *= (1 + mults['geral'])
            deltas['dano'] += dano
            deltas['dano_fisico'] += dano

        # TITANIC HYDRA — 1% max HP on-hit (passivo)
        tem_titanic = any(item.name == 'Titanic Hydra' for item in itens)
        if tem_titanic:
            hp_scaling_passivo = 0.01 if melee else 0.005
            dano_bruto = self.hp_max_alvo * hp_scaling_passivo
            armor_ef = calcular_armadura_efetiva(
                self.armor_alvo_efetivo,
                ctx.get('lethality', 0),
                ctx.get('percent_armor_pen', 0),
                nivel,
            )
            dano = dano_bruto * calcular_reducao_dano(armor_ef)
            dano *= (1 + mults['geral'])
            deltas['dano'] += dano
            deltas['dano_fisico'] += dano

        # UMBRAL GLAIVE — True damage (só 1 vez no início)
        tem_umbral = any(item.name == 'Umbral Glaive' for item in itens)
        if tem_umbral and not self.umbral_usado:
            lethality = ctx.get('lethality', 0)
            dano_bruto = 50 + (1.5 * lethality)
            deltas['dano'] += dano_bruto
            deltas['dano_magico'] += dano_bruto
            self.umbral_usado = True

        return deltas

    def _processar_ativos_itens(self, itens, tempo_atual, tipo_evento):
        """Ativos de itens: Redemption, Hextech Gunblade, Actualizer, Hextech Rocketbelt.
        Todos disparam em 'habilidade' com CD próprio.
        Retorna deltas com dano/cura."""
        self.tempo_atual_contexto = tempo_atual
        deltas = {'dano': 0.0, 'dano_fisico': 0.0, 'dano_magico': 0.0, 'cura': 0.0}

        if not itens or tipo_evento not in ('habilidade', 'ultimate'):
            return deltas

        ctx = self._contexto()
        mults = self._multiplicadores_itens(itens)
        ap_total = ctx.get('ap_total', 0)
        hp_max = self.hp_max_alvo
        nivel = self.nivel

        # ============================================
        # REDEMPTION — 10% max HP true damage (CD 90s)
        # ============================================
        tem_redemption = any(item.name == 'Redemption' for item in itens)
        if tem_redemption and tempo_atual - self.proc_redemption_ultimo >= 90.0:
            self.proc_redemption_ultimo = tempo_atual
            dano_bruto = hp_max * 0.10  # true damage, ignora resistências
            deltas['dano'] += dano_bruto
            deltas['dano_magico'] += dano_bruto

        # ============================================
        # HEXTECH GUNBLADE — 175-253 + 30% AP magic (CD 60s)
        # ============================================
        tem_gunblade = any(item.name == 'Hextech Gunblade' for item in itens)
        if tem_gunblade and tempo_atual - self.proc_gunblade_ultimo >= 60.0:
            self.proc_gunblade_ultimo = tempo_atual
            dano_base = 175 + (78 * (nivel - 1) / 17)
            dano_bruto = dano_base + (ap_total * 0.30)
            mr_ef = calcular_mr_efetiva(
                self.mr_alvo,
                ctx.get('magic_pen_flat', 0),
                ctx.get('percent_magic_pen', 0),
            )
            dano = dano_bruto * calcular_reducao_dano(mr_ef)
            dano *= (1 + mults['magico'] + mults['geral'])
            deltas['dano'] += dano
            deltas['dano_magico'] += dano

        # ============================================
        # HEXTECH ROCKETBELT — 100 + 10% AP magic (CD 40s)
        # ============================================
        tem_rocketbelt = any(item.name == 'Hextech Rocketbelt' for item in itens)
        if tem_rocketbelt and tempo_atual - self.proc_rocketbelt_ultimo >= 40.0:
            self.proc_rocketbelt_ultimo = tempo_atual
            dano_bruto = 100 + (ap_total * 0.10)
            mr_ef = calcular_mr_efetiva(
                self.mr_alvo,
                ctx.get('magic_pen_flat', 0),
                ctx.get('percent_magic_pen', 0),
            )
            dano = dano_bruto * calcular_reducao_dano(mr_ef)
            dano *= (1 + mults['magico'] + mults['geral'])
            deltas['dano'] += dano
            deltas['dano_magico'] += dano

        # ============================================
        # ACTUALIZER — +15% dano por 8s (CD 60s)
        # ============================================
        tem_actualizer = any(item.name == 'Actualizer' for item in itens)
        if tem_actualizer and tempo_atual - self.proc_actualizer_ultimo >= 60.0:
            self.proc_actualizer_ultimo = tempo_atual
            self.actualizer_bonus_ate = tempo_atual + 8.0

        return deltas

    def _processar_collector(self, itens, tempo_atual):
        """The Collector: execute 5% do HP máximo (true damage), 1x por combate.
        Proca em QUALQUER dano (AA, skill, DoT, item).
        Dispara quando o alvo JÁ CRUZOU o limiar de 5% do HP máx (hp_atual_alvo <= 5%).
        Acumula em self.dano_collector_acumulado e loga em self.log_collector (t real).
        Retorna deltas ZERADO (a soma é feita no fim via acumulador).
        """
        deltas = {'dano': 0.0, 'dano_magico': 0.0}

        tem_collector = any(item.name == 'The Collector' for item in itens)
        if not tem_collector or self.collector_usado:
            return deltas

        hp_atual = self.hp_atual_alvo
        if hp_atual <= self.hp_max_alvo * 0.05:
            dano_execute = self.hp_max_alvo * 0.05
            self.dano_collector_acumulado += dano_execute
            self.log_collector.append(
                f"[{tempo_atual:6.2f}s] ⚔️ COLLECTOR: +{dano_execute:.0f} (execute 5%)"
            )
            self.collector_usado = True

        return deltas

    def _processar_black_cleaver(self, itens, tempo_atual, tipo_evento):
        """Black Cleaver: cada dano físico aplica 1 stack de Carve (6s, máx 5).
        Cada stack = 6% armor reduction (máx 30%).
        Cada hit RENOVA o timer (mesmo com 5 stacks).
        Atualiza self.black_cleaver_shred (0.0 a 0.30).
        """
        tem_bc = any(item.name == 'Black Cleaver' for item in itens)
        if not tem_bc:
            self.black_cleaver_shred = 0.0
            return

        # Expira stacks se passou 6s SEM dano físico
        if self.black_cleaver_stacks > 0 and tempo_atual - self.black_cleaver_ultimo_stack >= 6.0:
            self.black_cleaver_stacks = 0
            self.black_cleaver_shred = 0.0

        # Aplica stack em dano físico (AA, skill, dano_campeao)
        if tipo_evento in ('aa', 'habilidade', 'dano_campeao'):
            if self.black_cleaver_stacks < 5:
                self.black_cleaver_stacks += 1
            # ← SEMPRE renova o timer (mesmo com 5 stacks)
            self.black_cleaver_ultimo_stack = tempo_atual
            self.black_cleaver_shred = self.black_cleaver_stacks * 0.06

    def _atualizar_stacks_combate(self, tempo_atual, tem_dano=False, itens=None):
        """Atualiza stacks de Liandry (Suffering) e Riftmaker (Void Corruption).
        - +1 stack por segundo EM COMBATE (a partir do 1º dano).
        - Reset se passar 3s sem dano.
        - tem_dano=True: evento de dano (inicia/renova o timer).
        - tem_dano=False: tick de tempo (só checa reset e acumula se em combate).
        """
        if not itens:
            return

        tem_liandry = any(item.name == "Liandry's Torment" for item in itens)
        tem_riftmaker = any(item.name == "Riftmaker" for item in itens)

        # Liandry Suffering (máx 3 stacks)
        if tem_liandry:
            # Reset: 3s sem dano
            if self.liandry_inicio_combate >= 0 and tempo_atual - self.liandry_ultimo_dano >= 3.0:
                self.liandry_stacks = 0
                self.liandry_inicio_combate = -999
                self.liandry_ultimo_dano = -999

            # Dano: inicia ou renova
            if tem_dano:
                if self.liandry_inicio_combate < 0:
                    self.liandry_inicio_combate = tempo_atual
                self.liandry_ultimo_dano = tempo_atual

            # Acumula stack (1/s desde o início do combate)
            if self.liandry_inicio_combate >= 0:
                segundos_em_combate = int(tempo_atual - self.liandry_inicio_combate)
                self.liandry_stacks = min(segundos_em_combate, 3)

        # Riftmaker Void Corruption (máx 4 stacks)
        if tem_riftmaker:
            if self.riftmaker_inicio_combate >= 0 and tempo_atual - self.riftmaker_ultimo_dano >= 3.0:
                self.riftmaker_stacks = 0
                self.riftmaker_inicio_combate = -999
                self.riftmaker_ultimo_dano = -999

            if tem_dano:
                if self.riftmaker_inicio_combate < 0:
                    self.riftmaker_inicio_combate = tempo_atual
                self.riftmaker_ultimo_dano = tempo_atual

            if self.riftmaker_inicio_combate >= 0:
                segundos_em_combate = int(tempo_atual - self.riftmaker_inicio_combate)
                self.riftmaker_stacks = min(segundos_em_combate, 4)
    
    # ==========================================
    # PASSIVAS DE ITENS (ponto de entrada)
    # ==========================================

    def processar_passivas_itens(self, itens, tempo_atual, tipo_evento):
        """Processa passivas de itens que dão dano/cura por evento.
        Ordem: spellblade → Malignance → procs → Energizado → on-hit.
        Retorna dict com deltas."""
        self.tempo_atual_contexto = tempo_atual
        deltas = {'dano': 0.0, 'cura': 0.0, 'dano_fisico': 0.0, 'dano_magico': 0.0}

        if not itens:
            return deltas
        # Black Cleaver: atualiza stacks de Carve (antes de calcular dano)
        self._processar_black_cleaver(itens, tempo_atual, tipo_evento)

        ctx = self._contexto()
        melee = self.campeao.is_melee()
        mults = self._multiplicadores_itens(itens)

        # 1) Spellblade
        deltas_spellblade = self._processar_spellblade(itens, tempo_atual, tipo_evento)
        deltas['dano'] += deltas_spellblade['dano']
        deltas['dano_fisico'] += deltas_spellblade['dano_fisico']
        deltas['dano_magico'] += deltas_spellblade['dano_magico']

        # 2) Malignance (só ultimate)
        deltas_mal = self._processar_malignance(itens, tempo_atual, tipo_evento)
        deltas['dano'] += deltas_mal['dano']
        deltas['dano_fisico'] += deltas_mal['dano_fisico']
        deltas['dano_magico'] += deltas_mal['dano_magico']

        # 3) Procs de skill
        deltas_procs = self._processar_proc_skill(itens, tempo_atual, tipo_evento)
        deltas['dano'] += deltas_procs['dano']
        deltas['dano_fisico'] += deltas_procs['dano_fisico']
        deltas['dano_magico'] += deltas_procs['dano_magico']

        # 4) Energizado
        deltas_energ = self._processar_energizado(itens, tempo_atual, tipo_evento)
        deltas['dano'] += deltas_energ['dano']
        deltas['dano_fisico'] += deltas_energ['dano_fisico']
        deltas['dano_magico'] += deltas_energ['dano_magico']
        deltas['cura'] += deltas_energ['cura']

        # Extras on-hit (Kraken, Terminus, Guinsoo phantom)
        deltas_extras = self._processar_extras_on_hit(itens, tempo_atual, tipo_evento)
        deltas['dano'] += deltas_extras['dano']
        deltas['dano_fisico'] += deltas_extras['dano_fisico']
        deltas['dano_magico'] += deltas_extras['dano_magico']
        if 'escudo' in deltas_extras:
            self.escudo_acumulado += deltas_extras['escudo']
        if 'cura' in deltas_extras:
            self.cura_itens_acumulada += deltas_extras['cura']
            deltas['cura'] += deltas_extras['cura']

        # Burn / DoT
        deltas_immolate = self._processar_immolate(itens, tempo_atual, tipo_evento)
        deltas['dano'] += deltas_immolate['dano']
        deltas['dano_fisico'] += deltas_immolate['dano_fisico']
        deltas['dano_magico'] += deltas_immolate['dano_magico']

        deltas_burn = self._processar_burn(itens, tempo_atual, tipo_evento)
        deltas['dano'] += deltas_burn['dano']
        deltas['dano_fisico'] += deltas_burn['dano_fisico']
        deltas['dano_magico'] += deltas_burn['dano_magico']

        deltas_proc_periodico = self._processar_proc_periodico(itens, tempo_atual, tipo_evento)
        deltas['dano'] += deltas_proc_periodico['dano']
        deltas['dano_fisico'] += deltas_proc_periodico['dano_fisico']
        deltas['dano_magico'] += deltas_proc_periodico['dano_magico']
        deltas['cura'] += deltas_proc_periodico['cura']

        # Ativos de itens (Redemption, Gunblade, Rocketbelt, Actualizer)
        deltas_ativos = self._processar_ativos_itens(itens, tempo_atual, tipo_evento)
        deltas['dano'] += deltas_ativos['dano']
        deltas['dano_fisico'] += deltas_ativos['dano_fisico']
        deltas['dano_magico'] += deltas_ativos['dano_magico']
        deltas['cura'] += deltas_ativos['cura']

        # 5) On-hit
        for item in itens:
            if not item.passive_func:
                continue

            if item.name == "Blade of the Ruined King" and tipo_evento == 'aa':
                hp_atual_alvo = self.hp_atual_alvo if self.hp_atual_alvo > 0 else self.hp_max_alvo
                dano_bruto = item.passive_func(hp_atual_alvo, melee)
                armor_ef = calcular_armadura_efetiva(
                    self.armor_alvo_efetivo,
                    ctx.get('lethality', 0),
                    ctx.get('percent_armor_pen', 0),
                    self.nivel,
                )
                dano = dano_bruto * calcular_reducao_dano(armor_ef)
                dano *= (1 + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_fisico'] += dano

            elif item.name == "Wit's End" and tipo_evento == 'aa':
                dano_bruto = item.passive_func()
                mr_ef = calcular_mr_efetiva(
                    self.mr_alvo,
                    ctx.get('magic_pen_flat', 0),
                    ctx.get('percent_magic_pen', 0),
                )
                dano = dano_bruto * calcular_reducao_dano(mr_ef)
                dano *= (1 + mults['magico'] + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_magico'] += dano

            elif item.name == "Nashor's Tooth" and tipo_evento == 'aa':
                ap = ctx.get('ap_total', 0)
                dano_bruto = item.passive_func(ap)
                mr_ef = calcular_mr_efetiva(
                    self.mr_alvo,
                    ctx.get('magic_pen_flat', 0),
                    ctx.get('percent_magic_pen', 0),
                )
                dano = dano_bruto * calcular_reducao_dano(mr_ef)
                dano *= (1 + mults['magico'] + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_magico'] += dano

            elif item.name == "Guinsoo's Rageblade" and tipo_evento == 'aa':
                dano_bruto = item.passive_func()
                mr_ef = calcular_mr_efetiva(
                    self.mr_alvo,
                    ctx.get('magic_pen_flat', 0),
                    ctx.get('percent_magic_pen', 0),
                )
                dano = dano_bruto * calcular_reducao_dano(mr_ef)
                dano *= (1 + mults['magico'] + mults['geral'])
                deltas['dano'] += dano
                deltas['dano_magico'] += dano

        # The Collector (execute 5% — qualquer fonte de dano)
        self._processar_collector(itens, tempo_atual)

        return deltas

    # ==========================================
    # GETTERS
    # ==========================================

    def get_modificadores(self):
        mods = {'as_bonus': 0.0, 'ad_bonus': 0.0, 'ap_bonus': 0.0, 'dano_bonus': 0.0}
        for nome, est in self.estado.items():
            if isinstance(est, dict):
                mods['as_bonus'] += est.get('as_bonus', 0.0)
                mods['ad_bonus'] += est.get('ad_bonus', 0.0)
                mods['ap_bonus'] += est.get('ap_bonus', 0.0)
                mods['dano_bonus'] += est.get('dano_bonus', 0.0)
        return mods

    def get_dano_extra(self):
        return sum(self.dano_por_runa.values())

    def get_as_bonus(self):
        """Retorna o bônus de AS do Flurry (Yun Tal), se ativo."""
        if self.flurry_ativo:
            return 0.30
        return 0.0

    def get_cura_extra(self):
        return sum(self.cura_por_runa.values())

    def get_multiplicador_geral(self, itens):
        """Retorna o multiplicador de dano geral dos itens (Liandry, Riftmaker, Shojin, etc.).
        Recalculado a cada chamada (Liandry/Riftmaker mudam com stacks).
        """
        mults = self._multiplicadores_itens(itens or [])
        return mults['geral']

    def get_stats_efetivos(self, stats):
        """Retorna stats com todos os bônus das runas + shards aplicados."""
        mods = {
            'ad_bonus': 0.0, 'ap_bonus': 0.0, 'as_bonus': 0.0,
            'armor_bonus': 0.0, 'mr_bonus': 0.0, 'ms_bonus': 0.0,
            'hp_bonus': 0.0, 'lifesteal_bonus': 0.0, 'omnivamp_bonus': 0.0,
            'heal_shield_bonus': 0.0, 'ah_bonus': 0.0, 'tenacity_bonus': 0.0,
            'crit_chance_bonus': 0.0, 'crit_damage_bonus': 0.0, 'dano_bonus': 0.0,
        }

        for nome, est in self.estado.items():
            if not isinstance(est, dict):
                continue
            mods['ad_bonus'] += est.get('ad_bonus', 0.0)
            mods['ap_bonus'] += est.get('ap_bonus', 0.0)
            mods['as_bonus'] += est.get('as_bonus', 0.0)
            mods['armor_bonus'] += est.get('armor_bonus', 0.0)
            mods['mr_bonus'] += est.get('mr_bonus', 0.0)
            mods['ms_bonus'] += est.get('ms_bonus', 0.0)
            mods['hp_bonus'] += est.get('hp_bonus', 0.0)
            mods['lifesteal_bonus'] += est.get('lifesteal_bonus', 0.0)
            mods['omnivamp_bonus'] += est.get('omnivamp_bonus', 0.0)
            mods['heal_shield_bonus'] += est.get('heal_shield_bonus', 0.0)
            mods['ah_bonus'] += est.get('ah_bonus', 0.0)
            mods['tenacity_bonus'] += est.get('tenacity_bonus', 0.0)
            mods['crit_chance_bonus'] += est.get('crit_chance_bonus', 0.0)
            mods['crit_damage_bonus'] += est.get('crit_damage_bonus', 0.0)
            mods['dano_bonus'] += est.get('dano_bonus', 0.0)

        # --- Shards (stats flats) ---
        mods['as_bonus'] += self.shard_bonus['as_bonus']
        mods['ad_bonus'] += self.shard_bonus['ad_bonus']
        mods['ap_bonus'] += self.shard_bonus['ap_bonus']
        mods['hp_bonus'] += self.shard_bonus['hp_bonus']
        mods['armor_bonus'] += self.shard_bonus['armor_bonus']
        mods['mr_bonus'] += self.shard_bonus['mr_bonus']
        mods['tenacity_bonus'] += self.shard_bonus['tenacity_bonus']
        mods['ah_bonus'] += self.shard_bonus['ah_bonus']

        # --- Adaptativo: escolher AD ou AP (baseado no campeão) ---
        adaptive_type = self._detectar_adaptive_type()
        if adaptive_type == 'physical':
            mods['ap_bonus'] = 0.0  # ignora o AP do adaptive
        else:
            mods['ad_bonus'] = 0.0  # ignora o AD do adaptive

        s = dict(stats)
        s['ad'] = s.get('ad', 0) + mods['ad_bonus']
        s['ap'] = s.get('ap', 0) + mods['ap_bonus']
        # Soma o as_bonus das runas ao attack_speed_bonus (que já tem nível + itens)
        as_bonus_total = s.get('attack_speed_bonus', 0) + mods['as_bonus']
        s['attack_speed'] = self.campeao.attack_speed * (1 + as_bonus_total)
        s['armor'] = s.get('armor', 0) + mods['armor_bonus']
        s['mr'] = s.get('mr', 0) + mods['mr_bonus']
        s['movement_speed'] = s.get('movement_speed', 0) + mods['ms_bonus']
        s['hp'] = s.get('hp', 0) + mods['hp_bonus']
        s['lifesteal'] = s.get('lifesteal', 0) + mods['lifesteal_bonus']
        s['omnivamp'] = s.get('omnivamp', 0) + mods['omnivamp_bonus']
        s['heal_shield_power'] = s.get('heal_shield_power', 0) + mods['heal_shield_bonus']
        s['ability_haste'] = s.get('ability_haste', 0) + mods['ah_bonus']
        s['tenacity'] = s.get('tenacity', 0) + mods['tenacity_bonus']
        s['crit_chance'] = s.get('crit_chance', 0) + mods['crit_chance_bonus']
        s['crit_damage'] = s.get('crit_damage', 200) + mods['crit_damage_bonus']

        return s, mods
    

# ============================================
# CALCULADORA DE DANO
# ============================================

class CalculadoraDano:
    def __init__(self, campeao, nivel=11, runas=None, estilo=None,
                 skill_levels=None, toggles=None):
        self.campeao = campeao
        self.nivel = nivel
        self.runas = runas or {}
        self.toggles = toggles or {}
        self.stats_base = campeao.get_stats_at_level(nivel)
        
        if skill_levels is None:
            ordem = ORDENS_UP.get(self.campeao.name, [])
            self.skill_levels = get_skill_levels(nivel, ordem)
        else:
            self.skill_levels = skill_levels
        
        if estilo is None:
            self.estilo = self._detectar_estilo()
        else:
            self.estilo = estilo

    def _detectar_estilo(self):
        nome = self.campeao.name
        if nome in ['Aatrox', 'Tahm Kench']:
            return 'hibrido'
        elif nome in ['Ahri', 'Zed']:
            return 'caster'
        elif nome == 'Jinx':
            return 'aa'
        return 'hibrido'
    
    def _detectar_classe(self):
        nome = self.campeao.name
        if nome == 'Aatrox':
            return 'bruiser'
        elif nome == 'Ahri':
            return 'mago'
        elif nome == 'Jinx':
            return 'adc'
        elif nome == 'Zed':
            return 'assassino'
        elif nome == 'Tahm Kench':
            return 'tank'
        return 'adc'
    
    def stats_totais(self, itens):
        itens = aplicar_evolucao_tear(itens, self.toggles)
        s = self.stats_base.copy()
        
        for key in ['ap', 'crit_chance', 'crit_damage', 'lifesteal', 'omnivamp',
                     'lethality', 'percent_armor_pen', 'magic_pen_flat',
                     'percent_magic_pen', 'ability_haste', 'ultimate_haste',
                     'tenacity', 'heal_shield_power',
                     'mana', 'mana_regen', 'hp5', 'basic_ability_haste']:
            s.setdefault(key, 0)
        
        for item in itens:
            s['ad'] += item.ad
            s['ap'] += item.ap
            s['attack_speed_bonus'] = s.get('attack_speed_bonus', 0) + item.attack_speed
            s['crit_chance'] += item.crit_chance
            s['armor'] += item.armor
            s['mr'] += item.mr
            s['hp'] += item.hp
            s['lethality'] += item.lethality
            s['percent_armor_pen'] = max(s['percent_armor_pen'], item.percent_armor_pen)
            s['magic_pen_flat'] += item.magic_pen_flat
            s['percent_magic_pen'] = max(s['percent_magic_pen'], item.percent_magic_pen)
            s['lifesteal'] += item.lifesteal
            s['omnivamp'] += item.omnivamp
            s['ability_haste'] += item.ability_haste
            s['ultimate_haste'] += item.ultimate_haste
            s['mana_regen'] += item.mana_regen  # ← NOVO
            s['hp5'] += item.hp5  # ← NOVO
            s['mana'] += item.mana  # ← NOVO
        
        for item in itens:
            if item.name == "Infinity Edge":
                s['crit_damage'] = s.get('crit_damage', 200) + 30

            if item.name == "Rabadon's Deathcap":
                s['ap'] *= 1.30

            if item.name == "Sterak's Gage":

                s['ad'] += self.stats_base['ad'] * 0.50
            if item.name == "Dark Seal":
                stacks = self.toggles.get('dark_seal_stacks', 0)
                s['ap'] += 4 * stacks

            if item.name == "Mejai's Soulstealer":
                stacks = self.toggles.get('mejai_stacks', 0)
                s['ap'] += 5 * stacks

            if item.name == "Heartsteel":
                procs = self.toggles.get('heartsteel_procs', 0)
                # Vida permanente: procs × (7 + 0.6% HP máximo) — aproximação com HP base
                hp_ganho = procs * (7 + (self.stats_base['hp'] * 0.006))
                s['hp'] += hp_ganho

            if item.name == "Overlord's Bloodmail":
                bonus_hp = s['hp'] - self.stats_base['hp']
                s['ad'] += bonus_hp * 0.025

            if item.name == "Yun Tal Wildarrows":
                s['crit_chance'] = min(1.0, s.get('crit_chance', 0) + 0.25)

            if item.name == "Terminus":
                # Juxtaposition: assume 3 stacks de Light (+18/21/24 armor/MR)
                nivel_resist = 6 if self.nivel < 11 else (7 if self.nivel < 14 else 8)
                resist_bonus = nivel_resist * 3
                s['armor'] += resist_bonus
                s['mr'] += resist_bonus

            if item.name == "Spear of Shojin":
                s['basic_ability_haste'] = s.get('basic_ability_haste', 0) + 25

            if item.name == "Hubris":
                stacks = self.toggles.get('hubris_stacks', 0)
                s['ad'] += 12 + (stacks * 3)

            if item.name == "Rod of Ages":
                stacks = self.toggles.get('rod_of_ages_stacks', 0)
                s['hp'] += 10 * stacks
                s['mana'] += 30 * stacks
                s['ap'] += 3 * stacks

        # Endless Hunger (Famine) — calculado depois de todos os itens
        if any(item.name == "Endless Hunger" for item in itens):
            bonus_ad = s['ad'] - self.stats_base['ad']
            ah_extra = 5 + (bonus_ad * (0.13 if self.campeao.is_melee() else 0.10))
            s['ability_haste'] += ah_extra

        # NÃO multiplica aqui — deixa o attack_speed (multiplicador puro) e o attack_speed_bonus separados.
        # O get_stats_efetivos (do EstadoRunas) é quem soma o as_bonus das runas e multiplica.
        s['attack_speed'] = s.get('attack_speed', 0.625) * (1 + s.get('attack_speed_bonus', 0))

        return s
    
    def criar_habilidades(self, stats):
        return CampeaoHabilidades(
            nome=self.campeao.name,
            ad_total=stats['ad'],
            ad_bonus=stats['ad'] - self.stats_base['ad'],
            ap_total=stats.get('ap', 0),
            bonus_hp=stats['hp'] - self.stats_base['hp'],
            attack_speed=stats['attack_speed'],
            nivel=self.nivel,
            classe=self._detectar_classe(),
            lethality=stats.get('lethality', 0),
            percent_armor_pen=stats.get('percent_armor_pen', 0),
            magic_pen_flat=stats.get('magic_pen_flat', 0),
            percent_magic_pen=stats.get('percent_magic_pen', 0),
            ability_haste=stats.get('ability_haste', 0),
            ultimate_haste=stats.get('ultimate_haste', 0),
        )
    
    def dano_auto_ataque(self, stats, armor_alvo=80, multiplicador_ad=1.0, estado_runas=None, critar_forcado=False):
        """Calcula o dano de um auto-ataque (com crítico organizado).
        - critar_forcado=True: força o crítico (1º AA do burst ou Fiendhunter).
        - estado_runas: contador de AAs/crits (se None, sem crítico).
        """
        armor_efetiva = calcular_armadura_efetiva(
            armor_alvo, stats.get('lethality', 0), stats.get('percent_armor_pen', 0), self.nivel
        )
        multiplicador = 100 / (100 + armor_efetiva)
        dano_base = stats['ad'] * multiplicador_ad * multiplicador

        crit_chance = min(stats.get('crit_chance', 0), 1.0)
        crit_multiplier = stats.get('crit_damage', 200) / 100

        # Sem crítico (crit_chance = 0 ou sem estado)
        if crit_chance <= 0 or estado_runas is None:
            if critar_forcado:
                return dano_base * crit_multiplier
            return dano_base

        # Contador de AA
        estado_runas.aa_count += 1

        # --- FIENDHUNTER (crit forçado) ---
        if critar_forcado:
            # Verifica se o AA "já critaria" pelo contador normal
            ja_critaria = estado_runas.aa_count >= estado_runas.proximo_crit_em
            if ja_critaria:
                # Já critaria: +100% + 15% true
                dano = dano_base * crit_multiplier * 2.0
                dano_true = dano * 0.15
                dano += dano_true
            else:
                # Não critaria: +60%
                dano = dano_base * crit_multiplier * 1.60
            # Atualiza o contador (porque o crítico foi "consumido")
            estado_runas.crit_count += 1
            estado_runas.proximo_crit_em = estado_runas.aa_count + (1 / crit_chance)
            return dano

        # --- CONTADOR NORMAL ---
        if estado_runas.aa_count >= estado_runas.proximo_crit_em:
            estado_runas.crit_count += 1
            estado_runas.proximo_crit_em = estado_runas.aa_count + (1 / crit_chance)
            return dano_base * crit_multiplier

        return dano_base
    
    def dano_on_hit(self, stats, itens, hp_alvo=2000, mr_alvo=50):
        dano_fisico = 0
        dano_magico = 0
        for item in itens:
            if item.passive_func:
                if item.name == "Blade of the Ruined King":
                    dano_fisico += item.passive_func(hp_alvo, self.campeao.is_melee())
                elif item.name == "Wit's End":
                    dano_magico += item.passive_func()
                elif item.name == "Nashor's Tooth":
                    dano_magico += item.passive_func(stats['ap'])
                elif item.name == "Guinsoo's Rageblade":
                    dano_magico += item.passive_func()
        
        mr_efetiva = calcular_mr_efetiva(
            mr_alvo, stats.get('magic_pen_flat', 0), stats.get('percent_magic_pen', 0)
        )
        multiplicador_mr = 100 / (100 + mr_efetiva)
        return dano_fisico + (dano_magico * multiplicador_mr)
    
    def dps_auto_ataque(self, itens, armor_efetivo_agora=80, mr_alvo=50, hp_alvo=2000):
        stats = self.stats_totais(itens)
        dano_por_ataque = self.dano_auto_ataque(stats, armor_efetivo_agora)
        dano_por_ataque += self.dano_on_hit(stats, itens, hp_alvo, mr_alvo)
        return dano_por_ataque * stats['attack_speed']



    def _get_cd_base(self, hab, tecla):
        dados = hab.dados
        skill_level = self.skill_levels.get(tecla, 1)
        return dados[tecla]['levels'][skill_level]['cd']
    
    def simular_linha_do_tempo(self, tempo_janela, itens, armor_efetivo_agora=80, mr_alvo=50, hp_alvo=2000, pagina_runas=None):
        stats = self.stats_totais(itens)
        hab = self.criar_habilidades(stats)
        
        # Cria o estado de runas
        estado_runas = EstadoRunas(pagina_runas or {}, self.campeao, self.nivel, stats, hp_alvo, armor_efetivo_agora, mr_alvo)
        
        if self.campeao.name == 'Aatrox':
            resultado = self._simular_aatrox(tempo_janela, stats, hab, armor_efetivo_agora, mr_alvo, hp_alvo, estado_runas, itens)
        elif self.campeao.name == 'Ahri':
            resultado = self._simular_ahri(tempo_janela, stats, hab, armor_efetivo_agora, mr_alvo, hp_alvo, estado_runas, itens)
        elif self.campeao.name == 'Jinx':
            pos_combo = self.toggles.get('jinx_pos_combo', 'powpow')
            resultado = self._simular_jinx(tempo_janela, stats, hab, armor_efetivo_agora, mr_alvo, hp_alvo, pos_combo, estado_runas, itens)
        elif self.campeao.name == 'Zed':
            resultado = self._simular_zed(tempo_janela, stats, hab, armor_efetivo_agora, mr_alvo, hp_alvo, estado_runas, itens)
        elif self.campeao.name == 'Tahm Kench':
            resultado = self._simular_tk(tempo_janela, stats, hab, armor_efetivo_agora, mr_alvo, hp_alvo, estado_runas, itens)
        else:
            dps = self.dps_auto_ataque(itens, armor_efetivo_agora, mr_alvo, hp_alvo)
            resultado = {
                'dano_total': dps * tempo_janela,
                'dps_final': dps,
                'dano_por_runa': {},
                'log': [f"[{tempo_janela}s] DPS contínuo: {dps:.0f}"]
            }

        # The Collector: soma o acumulado no fim (dano e itens)
        if estado_runas.dano_collector_acumulado > 0:
            resultado['dano_total'] += estado_runas.dano_collector_acumulado
            if 'dano_itens' in resultado:
                resultado['dano_itens'] += estado_runas.dano_collector_acumulado
            # Injeta as linhas do Collector no log, em ordem cronológica
            if 'log' in resultado:
                resultado['log'].extend(estado_runas.log_collector)
                resultado['log'].sort(key=lambda linha: float(linha.split('s]')[0].strip('[').strip()))

        return resultado

    def _processar_shields_fim_combate(self, itens, stats):
        """Soma cada shield UMA ÚNICA VEZ no fim do combate (não por AA).
        Separa em escudo_geral e escudo_magico (Kaenic).
        Retorna dict com 'escudo_geral' e 'escudo_magico'.
        """
        deltas = {'escudo_geral': 0.0, 'escudo_magico': 0.0}

        if not itens:
            return deltas

        melee = self.campeao.is_melee()
        nivel = self.nivel
        hp_max_campeao = stats['hp']
        bonus_hp = stats['hp'] - self.campeao.get_stats_at_level(nivel).get('hp', 0)
        ad_base = self.campeao.get_stats_at_level(nivel).get('ad', 0)
        ad_bonus = stats['ad'] - ad_base

        # Locket of the Iron Solari: Devotion (shield 290-360) × 3 aliados
        if any(item.name == "Locket of the Iron Solari" for item in itens):
            shield_base = 290 + (70 * (nivel - 1) / 17)
            deltas['escudo_geral'] += shield_base * 3

        # Hexdrinker: Lifeline shield mágico (110-280 melee / 82.5-210 ranged)
        if any(item.name == "Hexdrinker" for item in itens):
            if melee:
                deltas['escudo_magico'] += 110 + (170 * (nivel - 1) / 17)
            else:
                deltas['escudo_magico'] += 82.5 + (127.5 * (nivel - 1) / 17)    

        # Sterak's Gage: 60% bonus HP (Lifeline)
        if any(item.name == "Sterak's Gage" for item in itens):
            deltas['escudo_geral'] += bonus_hp * 0.60

        # Immortal Shieldbow: 400-700 (melee) / 320-560 (ranged)
        if any(item.name == "Immortal Shieldbow" for item in itens):
            if melee:
                deltas['escudo_geral'] += 400 + (300 * (nivel - 1) / 17)
            else:
                deltas['escudo_geral'] += 320 + (240 * (nivel - 1) / 17)

        # Bloodthirster: Ichorshield 165-345
        if any(item.name == "Bloodthirster" for item in itens):
            deltas['escudo_geral'] += 165 + (180 * (nivel - 1) / 17)

        # Maw of Malmortius: 200 (melee)/150 (ranged) + 150%/112.5% bonus AD
        if any(item.name == "Maw of Malmortius" for item in itens):
            if melee:
                deltas['escudo_geral'] += 200 + (ad_bonus * 1.50)
            else:
                deltas['escudo_geral'] += 150 + (ad_bonus * 1.125)

        # Eclipse: 160 (melee)/80 (ranged) + 40%/20% bonus AD
        if any(item.name == "Eclipse" for item in itens):
            if melee:
                deltas['escudo_geral'] += 160 + (ad_bonus * 0.40)
            else:
                deltas['escudo_geral'] += 80 + (ad_bonus * 0.20)

        # Kaenic Rookern: 15% HP máx do CAMPEÃO → escudo MÁGICO
        if any(item.name == "Kaenic Rookern" for item in itens):
            deltas['escudo_magico'] += hp_max_campeao * 0.15

        return deltas

    def _processar_curas_fim_combate(self, itens, stats):
        """Curas de item que são flat (Redemption, Mikael, Cryptbloom, Protoplasm).
        Retorna dict com 'cura'.
        """
        deltas = {'cura': 0.0}
        if not itens:
            return deltas

        # Redemption: 150-350 × 3 aliados
        if any(item.name == "Redemption" for item in itens):
            cura_base = 150 + (200 * (self.nivel - 1) / 17)
            deltas['cura'] += cura_base * 3

        # Mikael: 100-250 × 2 aliados
        if any(item.name == "Mikael's Blessing" for item in itens):
            cura_base = 100 + (150 * (self.nivel - 1) / 17)
            deltas['cura'] += cura_base * 2

        # Cryptbloom: 100 + 20% AP
        if any(item.name == "Cryptbloom" for item in itens):
            deltas['cura'] += 100 + (stats.get('ap', 0) * 0.20)

        # Protoplasm Harness: 100-400 + 175% bonus armor + 175% bonus MR
        if any(item.name == "Protoplasm Harness" for item in itens):
            cura_base = 100 + (300 * (self.nivel - 1) / 17)
            bonus_armor = stats.get('armor', 0) - self.stats_base['armor']
            bonus_mr = stats.get('mr', 0) - self.stats_base['mr']
            deltas['cura'] += cura_base + (bonus_armor * 1.75) + (bonus_mr * 1.75)

        return deltas
    
    def _simular_aatrox(self, tempo_janela, stats, hab, armor_alvo, mr_alvo, hp_alvo, estado_runas, itens):
        q_cd_base = self._get_cd_base(hab, 'Q')
        w_cd_base = self._get_cd_base(hab, 'W')
        e_cd_base = self._get_cd_base(hab, 'E')
        r_cd_base = self._get_cd_base(hab, 'R')

        q_aatrox = Q_Aatrox(cd_base=q_cd_base, cast_time=0.6, cd_entre=1.0)
        w_cd = SkillCD('W', w_cd_base, 0.25)
        e_cd = SkillCD('E', e_cd_base, 0.0)
        r_cd = SkillCD('R', r_cd_base, 0.25, is_ultimate=True)

        passiva_cd_max = 22 - (12/17) * (self.nivel - 1)
        passiva_cd_restante = 0
        passiva_disponivel = True

        combo_inicial = ['R', 'Q', 'W', 'Q', 'AA', 'Q', 'E', 'AA']
        indice_combo = 0
        combo_ativo = True

        tempo_atual = 0.0
        ultimo_tempo = 0.0
        ultimo_aa = -999
        dano_acumulado = 0
        dano_itens_total = 0
        dano_aa_fisico_total = 0.0
        cura_total = 0.0
        log = []

        marcos = {3.0: False, 10.0: False}
        dano_em_3s = None
        dano_em_10s = None

        r_ativo = False
        r_timer_fim = -1
        r_bonus_ad_pct = 0.0

        w_tether_tempo = -1
        w_tether_dano_metade = 0.0

        dano_q_total = hab.dano_habilidade('Q', self.skill_levels['Q'], armor_alvo, mr_alvo)
        dano_q_por_cast = dano_q_total / 3

        self._heartsteel_usado = False
        self._dmp_primeiro_hit_usado = False

        def processar_runas(t, tipo_evento, atinge_alvo=False, is_ultimate=False):
            if not estado_runas:
                return 0.0, {'dano_bonus': 0.0, 'as_bonus': 0.0, 'ad_bonus': 0.0, 'ap_bonus': 0.0}, 0.0
            estado_runas.hp_atual_alvo = hp_alvo - dano_acumulado

            # Atualiza stacks de Liandry/Riftmaker (dano recebido pelo alvo)
            tem_dano = tipo_evento in ('aa', 'habilidade', 'dano_campeao')
            estado_runas._atualizar_stacks_combate(t, tem_dano=tem_dano, itens=itens)

            antes = estado_runas.get_dano_extra()
            estado_runas.processar(t, tipo_evento, atinge_alvo=atinge_alvo, itens=itens)
            depois = estado_runas.get_dano_extra()
            delta_runas = depois - antes

            estado_runas.is_ultimate_contexto = is_ultimate

            deltas_itens = estado_runas.processar_passivas_itens(itens, t, tipo_evento)
            delta_itens = deltas_itens['dano']

            return delta_runas, estado_runas.get_modificadores(), delta_itens

        def armor_efetivo_agora():
            """Retorna o armor_alvo com o shred do Black Cleaver aplicado."""
            if estado_runas:
                return estado_runas.armor_alvo_efetivo
            return armor_alvo

        def logar_dano_runas(t, delta_runas, delta_itens=0.0):
            if delta_runas > 0:
                log.append(f"[{t:6.2f}s] 🔮 RUNAS: +{delta_runas:.0f} dano")
            if delta_itens > 0:
                log.append(f"[{t:6.2f}s] ⚔️ ITENS: +{delta_itens:.0f} dano")

        def stats_efetivos_agora():
            if estado_runas:
                s_ef, mods = estado_runas.get_stats_efetivos(stats)
                s_ef['attack_speed'] *= (1 + estado_runas.get_as_bonus())  # Flurry
                if estado_runas.hexplate_ativo:
                    s_ef['attack_speed'] *= (1 + (0.50 if self.campeao.is_melee() else 0.25))
                if estado_runas.fiendhunter_ataques_restantes > 0:
                    s_ef['attack_speed'] *= 1.50
            else:
                s_ef = dict(stats)
                mods = {'dano_bonus': 0.0, 'as_bonus': 0.0, 'ad_bonus': 0.0, 'ap_bonus': 0.0}
            if r_ativo and tempo_atual < r_timer_fim:
                s_ef = dict(s_ef)
                s_ef['ad'] = s_ef.get('ad', 0) * (1 + r_bonus_ad_pct)
            return s_ef, mods

        def criar_hab_efetiva():
            s_ef, _ = stats_efetivos_agora()
            return CampeaoHabilidades(
                nome=self.campeao.name,
                ad_total=s_ef.get('ad', 0),
                ad_bonus=s_ef.get('ad', 0) - self.stats_base['ad'],
                ap_total=s_ef.get('ap', 0) * (1 + (estado_runas.blackfire_ap_bonus if estado_runas else 0.0)),
                bonus_hp=s_ef.get('hp', 0) - self.stats_base['hp'],
                attack_speed=s_ef.get('attack_speed', 0),
                nivel=self.nivel,
                classe=self._detectar_classe(),
                lethality=s_ef.get('lethality', 0),
                percent_armor_pen=s_ef.get('percent_armor_pen', 0),
                magic_pen_flat=s_ef.get('magic_pen_flat', 0),
                percent_magic_pen=s_ef.get('percent_magic_pen', 0),
                ability_haste=s_ef.get('ability_haste', 0),
                ultimate_haste=s_ef.get('ultimate_haste', 0),
            )

        while tempo_atual < tempo_janela:
            delta_tempo = tempo_atual - ultimo_tempo
            mults_geral_agora = estado_runas.get_multiplicador_geral(itens) if estado_runas else 0.0

            if estado_runas and estado_runas.hexplate_ativo and tempo_atual >= estado_runas.hexplate_timer:
                estado_runas.hexplate_ativo = False

            if r_ativo and tempo_atual >= r_timer_fim:
                r_ativo = False
                log.append(f"[{tempo_atual:6.2f}s] R expirou (buff AD acabou)")

            if w_tether_tempo > 0 and tempo_atual >= w_tether_tempo:
                delta_w2, mods_w2, delta_w2_itens = processar_runas(tempo_atual, 'habilidade')
                dano_w_2 = w_tether_dano_metade * (1 + mods_w2['dano_bonus']) * (1 + mults_geral_agora)
                dano_acumulado += dano_w_2 + delta_w2_itens
                dano_itens_total += delta_w2_itens
                log.append(f"[{tempo_atual:6.2f}s] W (tether)   | Dano: {dano_w_2:6.0f}")
                logar_dano_runas(tempo_atual, delta_w2, delta_w2_itens)

                delta_cc, _, delta_cc_itens = processar_runas(tempo_atual, 'cc')
                logar_dano_runas(tempo_atual, delta_cc, delta_cc_itens)

                delta_w2c, _, delta_w2c_itens = processar_runas(tempo_atual, 'dano_campeao')
                logar_dano_runas(tempo_atual, delta_w2c, delta_w2c_itens)

                if not passiva_disponivel:
                    passiva_cd_restante = max(0, passiva_cd_restante - 2)

                w_tether_tempo = -1
                w_tether_dano_metade = 0.0

            if estado_runas:
                estado_runas.hp_atual_alvo = hp_alvo - dano_acumulado
                estado_runas._atualizar_stacks_combate(tempo_atual, tem_dano=False, itens=itens)
                antes_t = estado_runas.get_dano_extra()
                estado_runas.processar(tempo_atual, 'tempo')
                delta_t = estado_runas.get_dano_extra() - antes_t
                logar_dano_runas(tempo_atual, delta_t)

                deltas_itens_tempo = estado_runas.processar_passivas_itens(itens, tempo_atual, 'tempo')
                if deltas_itens_tempo['dano'] > 0:
                    dano_acumulado += deltas_itens_tempo['dano']
                    dano_itens_total += deltas_itens_tempo['dano']

            for marco in [3.0, 10.0]:
                if not marcos[marco] and tempo_atual >= marco:
                    marcos[marco] = True
                    dano_runas_ate_marco = estado_runas.get_dano_extra() if estado_runas else 0
                    if marco == 3.0:
                        dano_em_3s = dano_acumulado + dano_runas_ate_marco
                    else:
                        dano_em_10s = dano_acumulado + dano_runas_ate_marco
                    log.append(
                        f"[{tempo_atual:6.2f}s] ═══ MARCADOR {marco:.0f}s ═══ "
                        f"Dano acumulado: {dano_acumulado + dano_runas_ate_marco:.0f}"
                    )

            if not passiva_disponivel:
                passiva_cd_restante -= delta_tempo
                if passiva_cd_restante <= 0:
                    passiva_disponivel = True
                    passiva_cd_restante = 0
                    log.append(f"[{tempo_atual:6.2f}s] ✨ PASSIVA PRONTA")

            basic_ah = stats.get('basic_ability_haste', 0)
            navori_red = estado_runas.navori_cd_reducao if estado_runas else 0.0
            q_aatrox.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            w_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            e_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            r_cd.atualizar(tempo_atual, stats['ability_haste'], stats['ultimate_haste'])

            usou_algo = False

            if combo_ativo and indice_combo < len(combo_inicial):
                acao = combo_inicial[indice_combo]

                if acao == 'R' and r_cd.disponivel:
                    delta_r, _, delta_r_itens = processar_runas(tempo_atual, 'habilidade_sem_dano', is_ultimate=True)

                    dano_acumulado += delta_r_itens
                    dano_itens_total += delta_r_itens

                    r_cd.usar(tempo_atual)
                    r_ativo = True
                    r_timer_fim = tempo_atual + 10.0
                    r_level = self.skill_levels['R']
                    r_bonus_ad_pct = hab.dados['R']['levels'][r_level]['bonus_ad_percent']

                    # Hexplate: ativa Overdrive
                    if any(item.name == "Experimental Hexplate" for item in itens):
                        if estado_runas:
                            estado_runas.hexplate_ativo = True
                            estado_runas.hexplate_timer = tempo_atual + 8.0
                            estado_runas.hexplate_cd_restante = 30.0

                    # Fiendhunter: ativa Opening Barrage
                    if any(item.name == "Fiendhunter Bolts" for item in itens):
                        if estado_runas:
                            estado_runas.fiendhunter_ataques_restantes = 3
                            estado_runas.fiendhunter_timer = tempo_atual + 8.0
                            estado_runas.fiendhunter_cd_restante = 45.0

                    cd_real = r_cd.cd_efetivo(stats['ability_haste'], stats['ultimate_haste'])
                    log.append(
                        f"[{tempo_atual:6.2f}s] R usado     | Volta em: {tempo_atual + cd_real:6.2f}s | "
                        f"AD +{r_bonus_ad_pct*100:.0f}% por 10s"
                    )
                    logar_dano_runas(tempo_atual, delta_r, delta_r_itens)
                    tempo_atual += 0.25
                    indice_combo += 1
                    usou_algo = True

                elif acao == 'Q' and q_aatrox.pode_usar(tempo_atual):
                    delta_q, mods_q, delta_q_itens = processar_runas(tempo_atual, 'habilidade')

                    cast_atual = q_aatrox.casts_usados
                    hab_ef = criar_hab_efetiva()
                    dano = hab_ef.dano_habilidade('Q', self.skill_levels['Q'], armor_efetivo_agora(), mr_alvo, cast=cast_atual)
                    dano *= (1 + mods_q['dano_bonus'])
                    dano *= (1 + mults_geral_agora)

                    q_aatrox.usar(tempo_atual)
                    dano_acumulado += dano + delta_q_itens
                    dano_itens_total += delta_q_itens
                    if not passiva_disponivel:
                        passiva_cd_restante = max(0, passiva_cd_restante - 4)
                    log.append(f"[{tempo_atual:6.2f}s] Q{cast_atual + 1} usado    | Dano: {dano:6.0f} | Passiva CD: {passiva_cd_restante:.2f}s")
                    logar_dano_runas(tempo_atual, delta_q, delta_q_itens)
                    tempo_atual += 0.60
                    indice_combo += 1
                    usou_algo = True

                    delta_qc, _, delta_qc_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_qc, delta_qc_itens)

                elif acao == 'W' and w_cd.disponivel:
                    delta_w1, mods_w1, delta_w1_itens = processar_runas(tempo_atual, 'habilidade')

                    hab_ef = criar_hab_efetiva()
                    dano_w_total = hab_ef.dano_habilidade('W', self.skill_levels['W'], armor_efetivo_agora(), mr_alvo)
                    dano_w_1 = dano_w_total / 2
                    dano_w_1 *= (1 + mods_w1['dano_bonus'])
                    dano_w_1 *= (1 + mults_geral_agora)

                    w_cd.usar(tempo_atual)
                    dano_acumulado += dano_w_1 + delta_w1_itens
                    dano_itens_total += delta_w1_itens
                    if not passiva_disponivel:
                        passiva_cd_restante = max(0, passiva_cd_restante - 2)
                    log.append(f"[{tempo_atual:6.2f}s] W (chain)   | Dano: {dano_w_1:6.0f}")
                    logar_dano_runas(tempo_atual, delta_w1, delta_w1_itens)

                    delta_w1c, _, delta_w1c_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_w1c, delta_w1c_itens)

                    w_tether_tempo = tempo_atual + 1.5
                    w_tether_dano_metade = dano_w_total / 2

                    tempo_atual += 0.25
                    indice_combo += 1
                    usou_algo = True

                elif acao == 'E' and e_cd.disponivel:
                    delta_e, _, delta_e_itens = processar_runas(tempo_atual, 'habilidade_sem_dano')

                    e_cd.usar(tempo_atual)
                    ultimo_aa = tempo_atual - 999
                    log.append(f"[{tempo_atual:6.2f}s] E usado    | Reset AA")
                    logar_dano_runas(tempo_atual, delta_e, delta_e_itens)
                    tempo_atual += 0.0
                    indice_combo += 1
                    usou_algo = True

                elif acao == 'AA' and tempo_atual - ultimo_aa >= 1 / stats['attack_speed']:
                    delta_aa, mods_aa, delta_aa_itens = processar_runas(tempo_atual, 'aa')

                    s_ef, _ = stats_efetivos_agora()
                    critar_forcado = (tempo_atual < 3.0 and estado_runas and estado_runas.aa_count == 0)
                    dano_fisico_aa = self.dano_auto_ataque(s_ef, armor_efetivo_agora(), estado_runas=estado_runas, critar_forcado=critar_forcado)
                    dano_fisico_aa *= (1 + mults_geral_agora)

                    dano_passiva = 0.0
                    if passiva_disponivel:
                        hab_ef = criar_hab_efetiva()
                        dano_passiva = hab_ef.dano_passiva_aatrox(hp_alvo, armor_efetivo_agora(), mr_alvo)
                        passiva_disponivel = False
                        passiva_cd_restante = passiva_cd_max
                        log.append(f"[{tempo_atual:6.2f}s] AA+PASSIVA | Dano: {dano_fisico_aa + dano_passiva:6.0f}")
                    else:
                        passiva_cd_restante = max(0, passiva_cd_restante - 2)
                        log.append(f"[{tempo_atual:6.2f}s] AA         | Dano: {dano_fisico_aa:6.0f}")

                    dano_aa_fisico_total += dano_fisico_aa
                    dano_acumulado += dano_fisico_aa + dano_passiva
                    dano_itens_total += delta_aa_itens
                    logar_dano_runas(tempo_atual, delta_aa, delta_aa_itens)
                    ultimo_aa = tempo_atual
                    tempo_atual += 1 / stats['attack_speed']
                    indice_combo += 1
                    usou_algo = True

                    delta_aac, _, delta_aac_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_aac, delta_aac_itens)

                if indice_combo >= len(combo_inicial):
                    combo_ativo = False
                    log.append(f"[{tempo_atual:6.2f}s] 🎯 COMBO INICIAL TERMINADO")

            else:
                combo_ativo = False

                if w_cd.disponivel and w_tether_tempo < 0:
                    delta_w1, mods_w1, delta_w1_itens = processar_runas(tempo_atual, 'habilidade')

                    hab_ef = criar_hab_efetiva()
                    dano_w_total = hab_ef.dano_habilidade('W', self.skill_levels['W'], armor_efetivo_agora(), mr_alvo)
                    dano_w_1 = dano_w_total / 2
                    dano_w_1 *= (1 + mods_w1['dano_bonus'])
                    dano_w_1 *= (1 + mults_geral_agora)

                    w_cd.usar(tempo_atual)
                    dano_acumulado += dano_w_1 + delta_w1_itens
                    dano_itens_total += delta_w1_itens
                    if not passiva_disponivel:
                        passiva_cd_restante = max(0, passiva_cd_restante - 2)
                    log.append(f"[{tempo_atual:6.2f}s] W (chain)   | Dano: {dano_w_1:6.0f}")
                    logar_dano_runas(tempo_atual, delta_w1, delta_w1_itens)

                    delta_w1c, _, delta_w1c_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_w1c, delta_w1c_itens)

                    w_tether_tempo = tempo_atual + 1.5
                    w_tether_dano_metade = dano_w_total / 2

                    tempo_atual += 0.25
                    usou_algo = True

                elif q_aatrox.pode_usar(tempo_atual):
                    delta_q, mods_q, delta_q_itens = processar_runas(tempo_atual, 'habilidade')

                    cast_atual = q_aatrox.casts_usados
                    hab_ef = criar_hab_efetiva()
                    dano = hab_ef.dano_habilidade('Q', self.skill_levels['Q'], armor_efetivo_agora(), mr_alvo, cast=cast_atual)
                    dano *= (1 + mods_q['dano_bonus'])
                    dano *= (1 + mults_geral_agora)

                    q_aatrox.usar(tempo_atual)
                    dano_acumulado += dano + delta_q_itens
                    dano_itens_total += delta_q_itens
                    if not passiva_disponivel:
                        passiva_cd_restante = max(0, passiva_cd_restante - 4)
                    log.append(f"[{tempo_atual:6.2f}s] Q{cast_atual + 1} usado    | Dano: {dano:6.0f}")
                    logar_dano_runas(tempo_atual, delta_q, delta_q_itens)
                    tempo_atual += 0.60
                    usou_algo = True

                    delta_qc, _, delta_qc_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_qc, delta_qc_itens)

                elif e_cd.disponivel:
                    delta_e, _, delta_e_itens = processar_runas(tempo_atual, 'habilidade_sem_dano')
                    e_cd.usar(tempo_atual)
                    ultimo_aa = tempo_atual - 999
                    log.append(f"[{tempo_atual:6.2f}s] E usado    | Reset AA")
                    logar_dano_runas(tempo_atual, delta_e, delta_e_itens)
                    tempo_atual += 0.0
                    usou_algo = True

                elif tempo_atual - ultimo_aa >= 1 / stats['attack_speed']:
                    delta_aa, mods_aa, delta_aa_itens = processar_runas(tempo_atual, 'aa')

                    s_ef, _ = stats_efetivos_agora()
                    dano_fisico_aa = self.dano_auto_ataque(s_ef, armor_efetivo_agora(), estado_runas=estado_runas)
                    dano_fisico_aa *= (1 + mods_aa['dano_bonus'])
                    dano_fisico_aa *= (1 + mults_geral_agora)
                    dano_fisico_aa += delta_aa_itens

                    dano_passiva = 0.0
                    if passiva_disponivel:
                        hab_ef = criar_hab_efetiva()
                        dano_passiva = hab_ef.dano_passiva_aatrox(hp_alvo, armor_efetivo_agora(), mr_alvo)
                        dano_passiva *= (1 + mults_geral_agora)
                        passiva_disponivel = False
                        passiva_cd_restante = passiva_cd_max
                        log.append(f"[{tempo_atual:6.2f}s] AA+PASSIVA | Dano: {dano_fisico_aa + dano_passiva:6.0f}")
                    else:
                        passiva_cd_restante = max(0, passiva_cd_restante - 2)
                        log.append(f"[{tempo_atual:6.2f}s] AA         | Dano: {dano_fisico_aa:6.0f}")

                    dano_aa_fisico_total += dano_fisico_aa
                    dano_acumulado += dano_fisico_aa + dano_passiva
                    dano_itens_total += delta_aa_itens
                    logar_dano_runas(tempo_atual, delta_aa, delta_aa_itens)
                    ultimo_aa = tempo_atual
                    tempo_atual += 1 / stats['attack_speed']
                    usou_algo = True

                    delta_aac, _, delta_aac_itens = processar_runas(tempo_atual, 'dano_campeao')
                    dano_acumulado += delta_aac_itens
                    dano_itens_total += delta_aac_itens
                    logar_dano_runas(tempo_atual, delta_aac, delta_aac_itens)

            if not usou_algo:
                tempo_atual += 0.01

            ultimo_tempo = tempo_atual

        dano_runas = estado_runas.get_dano_extra() if estado_runas else 0
        dano_total_final = dano_acumulado + dano_runas

        # ==========================================
        # CURA: E (omnivamp) + lifesteal + omnivamp + itens
        # ==========================================
        # E passivo do Aatrox = omnivamp (cura proporcional ao dano pós-mitigação)
        bonus_hp = stats['hp'] - self.stats_base['hp']
        heal_percent_E = 0.16 + (bonus_hp / 100) * 0.013
        cura_E = dano_total_final * heal_percent_E

        # Lifesteal: só dano físico de AA
        lifesteal = stats.get('lifesteal', 0)
        cura_lifesteal = dano_aa_fisico_total * lifesteal

        # Omnivamp: todo dano pós-mitigação
        omnivamp = stats.get('omnivamp', 0)
        omnivamp_riftmaker = 0.0
        if estado_runas and estado_runas.riftmaker_stacks >= 4:
            omnivamp_riftmaker = 0.10 if self.campeao.is_melee() else 0.06
        cura_omnivamp = dano_total_final * (omnivamp + omnivamp_riftmaker)

        # Curas de item (fim de combate)
        cura_itens = estado_runas.cura_itens_acumulada if estado_runas else 0.0
        curas_item_fim = self._processar_curas_fim_combate(itens, stats)
        cura_itens += curas_item_fim['cura']

        # Spirit Visage / Immortal Path: × 1.25 em cura e escudo
        tem_visage = any(item.name == "Spirit Visage" for item in itens)
        tem_immortal = any(item.name == "Immortal Path" for item in itens)
        mult_visage = 1.25 if (tem_visage or tem_immortal) else 1.0

        # R amplia TODA a cura (heal/shield power)
        r_level = self.skill_levels['R']
        heal_amp_R = hab.dados['R']['levels'][r_level]['heal_amp']
        cura_total = (cura_E + cura_lifesteal + cura_omnivamp + cura_itens) * (1 + heal_amp_R) * mult_visage

        # ==========================================
        # ESCUDOS (Sterak's, Shieldbow, Kaenic, etc.)
        # ==========================================
        escudos = self._processar_shields_fim_combate(itens, stats)
        escudo_geral = escudos['escudo_geral']
        escudo_magico = escudos['escudo_magico']

        # Spirit Visage: +25% no escudo
        escudo_geral *= mult_visage
        escudo_magico *= mult_visage

        # Death's Dance: dobra o VALOR EM OURO do escudo (na vida efetiva)
        # NÃO dobra o escudo real — o x2 vai pro calcular_vida_efetiva
        escudo_total = escudo_geral + escudo_magico

        if estado_runas:
            estado_runas.escudo_geral_acumulado = escudo_geral
            estado_runas.escudo_magico_acumulado = escudo_magico
            estado_runas.escudo_acumulado = escudo_total

        return {
            'dano_total': dano_total_final,
            'dps_final': dano_total_final / max(tempo_janela, 1),
            'dano_itens': dano_itens_total,
            'cura_total': cura_total,
            'cura_E': cura_E,
            'cura_lifesteal': cura_lifesteal,
            'cura_omnivamp': cura_omnivamp,
            'cura_itens': cura_itens,
            'escudo_total': escudo_total,
            'escudo_geral': escudo_geral,
            'escudo_magico': escudo_magico,
            'liandry_stacks': estado_runas.liandry_stacks if estado_runas else 0,
            'riftmaker_stacks': estado_runas.riftmaker_stacks if estado_runas else 0,
            'dano_em_3s': dano_em_3s,
            'dano_em_10s': dano_em_10s,
            'dano_por_runa': estado_runas.dano_por_runa if estado_runas else {},
            'log': log
        }

    def _simular_ahri(self, tempo_janela, stats, hab, armor_alvo, mr_alvo, hp_alvo, estado_runas, itens=None):
        """
        Ahri - Combo R(dano) → W → E → AA → Q → AA → R(fora)
        """
        itens = itens or []
        takedowns = self.toggles.get('ahri_takedowns', 0)
        total_dashes = 3 + takedowns
        total_combos = (total_dashes + 1) // 2

        p = hab.dados['P']['passive_effect']
        idx = min(self.nivel - 1, len(p['cura_takedown']) - 1)
        cura_base = p['cura_takedown'][idx]
        cura_por_takedown = cura_base + stats.get('ap', 0) * p['scaling_ap_takedown']

        hp_max_ahri = stats['hp']
        hp_atual_ahri = hp_max_ahri

        q_cd = SkillCD('Q', self._get_cd_base(hab, 'Q'), 0.25)
        w_cd = SkillCD('W', self._get_cd_base(hab, 'W'), 0.0)
        e_cd = SkillCD('E', self._get_cd_base(hab, 'E'), 0.25)
        r_cd = SkillCD('R', self._get_cd_base(hab, 'R'), 0.0, is_ultimate=True)

        DASH_DURACAO = 0.5
        R_DURACAO_BASE = 15.0
        R_TIMER_MAX = 10.0
        W_CAST_TIME = 0.0
        E_CAST_TIME = 0.25
        Q_CAST_TIME = 0.25
        TAKEDOWN_DELAY = 0.5

        aa_interval = 1 / stats['attack_speed']

        tempo_atual = 0.0
        ultimo_aa = -999
        dano_acumulado = 0
        dano_itens_total = 0
        dano_aa_fisico_total = 0.0
        cura_acumulada = 0
        log = []

        dashes_usados = 0
        combos_feitos = 0
        curas_distribuidas = 0
        r_ativo = False
        r_timer_fim = 0
        takedowns_pendentes = []
        r_ja_usado = False

        marcos = {3.0: False, 10.0: False}
        dano_em_3s = None
        dano_em_10s = None

        self._heartsteel_usado = False
        self._dmp_primeiro_hit_usado = False

        def processar_runas(t, tipo_evento, atinge_alvo=False, is_ultimate=False):
            if not estado_runas:
                return 0.0, {'dano_bonus': 0.0, 'as_bonus': 0.0, 'ad_bonus': 0.0, 'ap_bonus': 0.0}, 0.0
            estado_runas.hp_atual_alvo = hp_alvo - dano_acumulado

            tem_dano = tipo_evento in ('aa', 'habilidade', 'dano_campeao')
            estado_runas._atualizar_stacks_combate(t, tem_dano=tem_dano, itens=itens)

            antes = estado_runas.get_dano_extra()
            estado_runas.processar(t, tipo_evento, atinge_alvo=atinge_alvo, itens=itens)
            depois = estado_runas.get_dano_extra()
            delta_runas = depois - antes

            estado_runas.is_ultimate_contexto = is_ultimate

            deltas_itens = estado_runas.processar_passivas_itens(itens, t, tipo_evento)
            delta_itens = deltas_itens['dano']

            return delta_runas, estado_runas.get_modificadores(), delta_itens

        def logar_dano_runas(t, delta_runas, delta_itens=0.0):
            if delta_runas > 0:
                log.append(f"[{t:6.2f}s] 🔮 RUNAS: +{delta_runas:.0f} dano")
            if delta_itens > 0:
                log.append(f"[{t:6.2f}s] ⚔️ ITENS: +{delta_itens:.0f} dano")

        def stats_efetivos_agora():
            if estado_runas:
                s_ef, mods = estado_runas.get_stats_efetivos(stats)
                s_ef['attack_speed'] *= (1 + estado_runas.get_as_bonus())  # Flurry
                if estado_runas.hexplate_ativo:
                    s_ef['attack_speed'] *= (1 + (0.50 if self.campeao.is_melee() else 0.25))
                if estado_runas.fiendhunter_ataques_restantes > 0:
                    s_ef['attack_speed'] *= 1.50
            else:
                s_ef = dict(stats)
                mods = {'dano_bonus': 0.0, 'as_bonus': 0.0, 'ad_bonus': 0.0, 'ap_bonus': 0.0}

            return s_ef, mods

        def criar_hab_efetiva():
            s_ef, _ = stats_efetivos_agora()
            blackfire_bonus = estado_runas.blackfire_ap_bonus if estado_runas else 0.0
            return CampeaoHabilidades(
                nome=self.campeao.name,
                ad_total=s_ef.get('ad', 0),
                ad_bonus=s_ef.get('ad', 0) - self.stats_base['ad'],
                ap_total=s_ef.get('ap', 0) * (1 + blackfire_bonus),
                bonus_hp=s_ef.get('hp', 0) - self.stats_base['hp'],
                attack_speed=s_ef.get('attack_speed', 0),
                nivel=self.nivel,
                classe=self._detectar_classe(),
                lethality=s_ef.get('lethality', 0),
                percent_armor_pen=s_ef.get('percent_armor_pen', 0),
                magic_pen_flat=s_ef.get('magic_pen_flat', 0),
                percent_magic_pen=s_ef.get('percent_magic_pen', 0),
                ability_haste=s_ef.get('ability_haste', 0),
                ultimate_haste=s_ef.get('ultimate_haste', 0),
            )

        def dano_ahri_efetivo(tecla, skill_level):
            hab_ef = criar_hab_efetiva()
            dano = hab_ef.dano_habilidade(tecla, skill_level, armor_alvo, mr_alvo)
            return dano

        def armor_efetivo_agora():
            if estado_runas:
                return estado_runas.armor_alvo_efetivo
            return armor_alvo

        # ==========================================
        # FASE 1: COMBOS COM R
        # ==========================================
        while tempo_atual < tempo_janela and combos_feitos < total_combos:
            mults_geral_agora = estado_runas.get_multiplicador_geral(itens) if estado_runas else 0.0

            basic_ah = stats.get('basic_ability_haste', 0)
            navori_red = estado_runas.navori_cd_reducao if estado_runas else 0.0
            q_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            w_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            e_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            r_cd.atualizar(tempo_atual, stats['ability_haste'], stats['ultimate_haste'])

            if estado_runas:
                estado_runas.hp_atual_alvo = hp_alvo - dano_acumulado
                estado_runas._atualizar_stacks_combate(tempo_atual, tem_dano=False, itens=itens)
                antes_t = estado_runas.get_dano_extra()
                estado_runas.processar(tempo_atual, 'tempo')
                delta_t = estado_runas.get_dano_extra() - antes_t
                logar_dano_runas(tempo_atual, delta_t)

                deltas_itens_tempo = estado_runas.processar_passivas_itens(itens, tempo_atual, 'tempo')
                if deltas_itens_tempo['dano'] > 0:
                    dano_acumulado += deltas_itens_tempo['dano']
                    dano_itens_total += deltas_itens_tempo['dano']

            for marco in [3.0, 10.0]:
                if not marcos[marco] and tempo_atual >= marco:
                    marcos[marco] = True
                    dano_runas_ate_marco = estado_runas.get_dano_extra() if estado_runas else 0
                    if marco == 3.0:
                        dano_em_3s = dano_acumulado + dano_runas_ate_marco
                    else:
                        dano_em_10s = dano_acumulado + dano_runas_ate_marco
                    liandry_s = estado_runas.liandry_stacks if estado_runas else 0
                    rift_s = estado_runas.riftmaker_stacks if estado_runas else 0
                    log.append(
                        f"[{tempo_atual:6.2f}s] ═══ MARCADOR {marco:.0f}s ═══ "
                        f"Dano acumulado: {dano_acumulado + dano_runas_ate_marco:.0f} | "
                        f"Liandry: {liandry_s}/3 | Riftmaker: {rift_s}/4"
                    )

            for tempo_takedown in takedowns_pendentes[:]:
                if tempo_takedown <= tempo_atual:
                    if curas_distribuidas < takedowns:
                        hp_atual_ahri = min(hp_max_ahri, hp_atual_ahri + cura_por_takedown)
                        cura_acumulada += cura_por_takedown
                        curas_distribuidas += 1
                        tempo_restante = r_timer_fim - tempo_takedown
                        if tempo_restante < R_TIMER_MAX:
                            r_timer_fim = tempo_takedown + R_TIMER_MAX
                            reset_msg = f" | ⏱️ R resetado pra {R_TIMER_MAX}s"
                        else:
                            reset_msg = ""
                        log.append(
                            f"[{tempo_takedown:6.2f}s] 💚 Takedown ({curas_distribuidas}/{takedowns}) | "
                            f"+{cura_por_takedown:.0f} HP{reset_msg}"
                        )
                    takedowns_pendentes.remove(tempo_takedown)

            if r_ativo and tempo_atual >= r_timer_fim:
                if not takedowns_pendentes:
                    r_ativo = False
                    log.append(f"[{tempo_atual:6.2f}s] R expirou")
                    break
                else:
                    tempo_atual += 0.01
                    continue

            if not r_ativo and r_cd.disponivel and not r_ja_usado:
                delta_r, _, delta_r_itens = processar_runas(tempo_atual, 'habilidade_sem_dano', atinge_alvo=False, is_ultimate=True)
                dano_acumulado += delta_r_itens
                dano_itens_total += delta_r_itens
                r_cd.usar(tempo_atual)
                r_ativo = True
                r_ja_usado = True
                r_timer_fim = tempo_atual + R_DURACAO_BASE

                # Hexplate: ativa Overdrive
                if any(item.name == "Experimental Hexplate" for item in itens):
                    if estado_runas:
                        estado_runas.hexplate_ativo = True
                        estado_runas.hexplate_timer = tempo_atual + 8.0
                        estado_runas.hexplate_cd_restante = 30.0

                # Fiendhunter: ativa Opening Barrage
                if any(item.name == "Fiendhunter Bolts" for item in itens):
                    if estado_runas:
                        estado_runas.fiendhunter_ataques_restantes = 3
                        estado_runas.fiendhunter_timer = tempo_atual + 8.0
                        estado_runas.fiendhunter_cd_restante = 45.0

                log.append(
                    f"[{tempo_atual:6.2f}s] R ATIVADO ({total_dashes} dashes, {R_DURACAO_BASE}s)"
                )
                logar_dano_runas(tempo_atual, delta_r, delta_r_itens)

            if not r_ativo:
                break

            skills_disponiveis = sum([q_cd.disponivel, w_cd.disponivel, e_cd.disponivel])
            if skills_disponiveis < 2:
                tempo_atual += 0.01
                continue

            if tempo_atual >= tempo_janela:
                break

            delta_rd, mods_rd, delta_rd_itens = processar_runas(tempo_atual, 'habilidade')
            dano_r = dano_ahri_efetivo('R', self.skill_levels['R'])
            dano_r *= (1 + mods_rd['dano_bonus'])
            dano_r *= (1 + mults_geral_agora)
            dano_acumulado += dano_r + delta_rd_itens
            dano_itens_total += delta_rd_itens
            log.append(
                f"[{tempo_atual:6.2f}s] R dash {dashes_usados+1} (DANO) | Dano: {dano_r:.0f}"
            )
            logar_dano_runas(tempo_atual, delta_rd, delta_rd_itens)
            dashes_usados += 1
            tempo_atual += DASH_DURACAO

            delta_rc, _, delta_rc_itens = processar_runas(tempo_atual, 'dano_campeao')
            logar_dano_runas(tempo_atual, delta_rc, delta_rc_itens)
            if w_cd.disponivel and tempo_atual < tempo_janela:
                delta_w, mods_w, delta_w_itens = processar_runas(tempo_atual, 'habilidade')
                dano_w = dano_ahri_efetivo('W', self.skill_levels['W'])
                dano_w *= (1 + mods_w['dano_bonus'])
                dano_w *= (1 + mults_geral_agora)
                w_cd.usar(tempo_atual)
                dano_acumulado += dano_w + delta_w_itens
                dano_itens_total += delta_w_itens
                log.append(f"[{tempo_atual:6.2f}s] W usado | Dano: {dano_w:.0f}")
                logar_dano_runas(tempo_atual, delta_w, delta_w_itens)
                tempo_atual += W_CAST_TIME
                delta_wc, _, delta_wc_itens = processar_runas(tempo_atual, 'dano_campeao')
                logar_dano_runas(tempo_atual, delta_wc, delta_wc_itens)

            e_disponivel = e_cd.disponivel
            if e_disponivel and tempo_atual < tempo_janela:
                delta_e, mods_e, delta_e_itens = processar_runas(tempo_atual, 'habilidade')
                dano_e = dano_ahri_efetivo('E', self.skill_levels['E'])
                dano_e *= (1 + mods_e['dano_bonus'])
                dano_e *= (1 + mults_geral_agora)
                e_cd.usar(tempo_atual)
                dano_acumulado += dano_e + delta_e_itens
                dano_itens_total += delta_e_itens
                log.append(f"[{tempo_atual:6.2f}s] E usado | Dano: {dano_e:.0f}")
                logar_dano_runas(tempo_atual, delta_e, delta_e_itens)
                tempo_atual += E_CAST_TIME

                delta_cc, _, delta_cc_itens = processar_runas(tempo_atual, 'cc')
                logar_dano_runas(tempo_atual, delta_cc, delta_cc_itens)
                delta_ec, _, delta_ec_itens = processar_runas(tempo_atual, 'dano_campeao')
                logar_dano_runas(tempo_atual, delta_ec, delta_ec_itens)

                if tempo_atual < tempo_janela and tempo_atual - ultimo_aa >= aa_interval:
                    delta_aa, mods_aa, delta_aa_itens = processar_runas(tempo_atual, 'aa')
                    s_ef, _ = stats_efetivos_agora()
                    dano_aa = self.dano_auto_ataque(s_ef, armor_efetivo_agora(), estado_runas=estado_runas)
                    dano_aa *= (1 + mods_aa['dano_bonus'])
                    dano_aa *= (1 + mults_geral_agora)
                    dano_aa_fisico_total += dano_aa
                    dano_acumulado += dano_aa + delta_aa_itens
                    dano_itens_total += delta_aa_itens
                    ultimo_aa = tempo_atual
                    log.append(f"[{tempo_atual:6.2f}s] AA | Dano: {dano_aa:.0f}")
                    logar_dano_runas(tempo_atual, delta_aa, delta_aa_itens)
                    tempo_atual += aa_interval
                    delta_aac, _, delta_aac_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_aac, delta_aac_itens)

            if q_cd.disponivel and tempo_atual < tempo_janela:
                delta_q, mods_q, delta_q_itens = processar_runas(tempo_atual, 'habilidade')
                dano_q = dano_ahri_efetivo('Q', self.skill_levels['Q'])
                dano_q *= (1 + mods_q['dano_bonus'])
                dano_q *= (1 + mults_geral_agora)
                q_cd.usar(tempo_atual)
                dano_acumulado += dano_q + delta_q_itens
                dano_itens_total += delta_q_itens
                log.append(f"[{tempo_atual:6.2f}s] Q usado | Dano: {dano_q:.0f}")
                logar_dano_runas(tempo_atual, delta_q, delta_q_itens)
                tempo_atual += Q_CAST_TIME
                delta_qc, _, delta_qc_itens = processar_runas(tempo_atual, 'dano_campeao')
                logar_dano_runas(tempo_atual, delta_qc, delta_qc_itens)

            if e_disponivel and tempo_atual < tempo_janela and tempo_atual - ultimo_aa >= aa_interval:
                delta_aa2, mods_aa2, delta_aa2_itens = processar_runas(tempo_atual, 'aa')
                s_ef, _ = stats_efetivos_agora()
                dano_aa = self.dano_auto_ataque(s_ef, armor_efetivo_agora(), estado_runas=estado_runas)
                dano_aa *= (1 + mods_aa2['dano_bonus'])
                dano_aa *= (1 + mults_geral_agora)
                dano_aa_fisico_total += dano_aa
                dano_acumulado += dano_aa + delta_aa2_itens
                dano_itens_total += delta_aa2_itens
                ultimo_aa = tempo_atual
                log.append(f"[{tempo_atual:6.2f}s] AA | Dano: {dano_aa:.0f}")
                logar_dano_runas(tempo_atual, delta_aa2, delta_aa2_itens)
                tempo_atual += aa_interval
                delta_aa2c, _, delta_aa2c_itens = processar_runas(tempo_atual, 'dano_campeao')
                logar_dano_runas(tempo_atual, delta_aa2c, delta_aa2c_itens)

            dashes_usados += 1
            tempo_atual += DASH_DURACAO
            combos_feitos += 1
            log.append(f"[{tempo_atual:6.2f}s] 🎯 COMBO {combos_feitos}/{total_combos} TERMINADO")

            if curas_distribuidas < takedowns:
                tempo_takedown = tempo_atual + TAKEDOWN_DELAY
                takedowns_pendentes.append(tempo_takedown)
        # ==========================================
        # FASE 2: PÓS-COMBO (sem R)
        # ==========================================
        while tempo_atual < tempo_janela:
            mults_geral_agora = estado_runas.get_multiplicador_geral(itens) if estado_runas else 0.0

            basic_ah = stats.get('basic_ability_haste', 0)
            navori_red = estado_runas.navori_cd_reducao if estado_runas else 0.0
            q_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            w_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            e_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            r_cd.atualizar(tempo_atual, stats['ability_haste'], stats['ultimate_haste'])

            if estado_runas:
                estado_runas.hp_atual_alvo = hp_alvo - dano_acumulado
                estado_runas._atualizar_stacks_combate(tempo_atual, tem_dano=False, itens=itens)
                antes_t = estado_runas.get_dano_extra()
                estado_runas.processar(tempo_atual, 'tempo')
                delta_t = estado_runas.get_dano_extra() - antes_t
                logar_dano_runas(tempo_atual, delta_t)

                deltas_itens_tempo = estado_runas.processar_passivas_itens(itens, tempo_atual, 'tempo')
                if deltas_itens_tempo['dano'] > 0:
                    dano_acumulado += deltas_itens_tempo['dano']
                    dano_itens_total += deltas_itens_tempo['dano']

            for marco in [3.0, 10.0]:
                if not marcos[marco] and tempo_atual >= marco:
                    marcos[marco] = True
                    dano_runas_ate_marco = estado_runas.get_dano_extra() if estado_runas else 0
                    if marco == 3.0:
                        dano_em_3s = dano_acumulado + dano_runas_ate_marco
                    else:
                        dano_em_10s = dano_acumulado + dano_runas_ate_marco
                    liandry_s = estado_runas.liandry_stacks if estado_runas else 0
                    rift_s = estado_runas.riftmaker_stacks if estado_runas else 0
                    log.append(
                        f"[{tempo_atual:6.2f}s] ═══ MARCADOR {marco:.0f}s ═══ "
                        f"Dano acumulado: {dano_acumulado + dano_runas_ate_marco:.0f} | "
                        f"Liandry: {liandry_s}/3 | Riftmaker: {rift_s}/4"
                    )

            skills_disponiveis = sum([q_cd.disponivel, w_cd.disponivel, e_cd.disponivel])
            if skills_disponiveis < 2:
                tempo_atual += 0.01
                continue

            if w_cd.disponivel and tempo_atual < tempo_janela:
                delta_w, mods_w, delta_w_itens = processar_runas(tempo_atual, 'habilidade')
                dano_w = dano_ahri_efetivo('W', self.skill_levels['W'])
                dano_w *= (1 + mods_w['dano_bonus'])
                dano_w *= (1 + mults_geral_agora)
                w_cd.usar(tempo_atual)
                dano_acumulado += dano_w + delta_w_itens
                dano_itens_total += delta_w_itens
                log.append(f"[{tempo_atual:6.2f}s] W usado (pós) | Dano: {dano_w:.0f}")
                logar_dano_runas(tempo_atual, delta_w, delta_w_itens)
                tempo_atual += W_CAST_TIME
                delta_wc, _, delta_wc_itens = processar_runas(tempo_atual, 'dano_campeao')
                logar_dano_runas(tempo_atual, delta_wc, delta_wc_itens)

            e_disponivel = e_cd.disponivel
            if e_disponivel and tempo_atual < tempo_janela:
                delta_e, mods_e, delta_e_itens = processar_runas(tempo_atual, 'habilidade')
                dano_e = dano_ahri_efetivo('E', self.skill_levels['E'])
                dano_e *= (1 + mods_e['dano_bonus'])
                dano_e *= (1 + mults_geral_agora)
                e_cd.usar(tempo_atual)
                dano_acumulado += dano_e + delta_e_itens
                dano_itens_total += delta_e_itens
                log.append(f"[{tempo_atual:6.2f}s] E usado (pós) | Dano: {dano_e:.0f}")
                logar_dano_runas(tempo_atual, delta_e, delta_e_itens)
                tempo_atual += E_CAST_TIME

                delta_cc, _, delta_cc_itens = processar_runas(tempo_atual, 'cc')
                logar_dano_runas(tempo_atual, delta_cc, delta_cc_itens)
                delta_ec, _, delta_ec_itens = processar_runas(tempo_atual, 'dano_campeao')
                logar_dano_runas(tempo_atual, delta_ec, delta_ec_itens)

                if tempo_atual < tempo_janela and tempo_atual - ultimo_aa >= aa_interval:
                    delta_aa, mods_aa, delta_aa_itens = processar_runas(tempo_atual, 'aa')
                    s_ef, _ = stats_efetivos_agora()
                    dano_aa = self.dano_auto_ataque(s_ef, armor_efetivo_agora(), estado_runas=estado_runas)
                    dano_aa *= (1 + mods_aa['dano_bonus'])
                    dano_aa *= (1 + mults_geral_agora)
                    dano_aa_fisico_total += dano_aa
                    dano_acumulado += dano_aa + delta_aa_itens
                    dano_itens_total += delta_aa_itens
                    ultimo_aa = tempo_atual
                    log.append(f"[{tempo_atual:6.2f}s] AA (pós) | Dano: {dano_aa:.0f}")
                    logar_dano_runas(tempo_atual, delta_aa, delta_aa_itens)
                    tempo_atual += aa_interval
                    delta_aac, _, delta_aac_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_aac, delta_aac_itens)

            if q_cd.disponivel and tempo_atual < tempo_janela:
                delta_q, mods_q, delta_q_itens = processar_runas(tempo_atual, 'habilidade')
                dano_q = dano_ahri_efetivo('Q', self.skill_levels['Q'])
                dano_q *= (1 + mods_q['dano_bonus'])
                dano_q *= (1 + mults_geral_agora)
                q_cd.usar(tempo_atual)
                dano_acumulado += dano_q + delta_q_itens
                dano_itens_total += delta_q_itens
                log.append(f"[{tempo_atual:6.2f}s] Q usado (pós) | Dano: {dano_q:.0f}")
                logar_dano_runas(tempo_atual, delta_q, delta_q_itens)
                tempo_atual += Q_CAST_TIME
                delta_qc, _, delta_qc_itens = processar_runas(tempo_atual, 'dano_campeao')
                logar_dano_runas(tempo_atual, delta_qc, delta_qc_itens)

            if e_disponivel and tempo_atual < tempo_janela and tempo_atual - ultimo_aa >= aa_interval:
                delta_aa2, mods_aa2, delta_aa2_itens = processar_runas(tempo_atual, 'aa')
                s_ef, _ = stats_efetivos_agora()
                dano_aa = self.dano_auto_ataque(s_ef, armor_efetivo_agora(), estado_runas=estado_runas)
                dano_aa *= (1 + mods_aa2['dano_bonus'])
                dano_aa *= (1 + mults_geral_agora)
                dano_aa_fisico_total += dano_aa
                dano_acumulado += dano_aa + delta_aa2_itens
                dano_itens_total += delta_aa2_itens
                ultimo_aa = tempo_atual
                log.append(f"[{tempo_atual:6.2f}s] AA (pós) | Dano: {dano_aa:.0f}")
                logar_dano_runas(tempo_atual, delta_aa2, delta_aa2_itens)
                tempo_atual += aa_interval
                delta_aa2c, _, delta_aa2c_itens = processar_runas(tempo_atual, 'dano_campeao')
                logar_dano_runas(tempo_atual, delta_aa2c, delta_aa2c_itens)

        dano_runas = estado_runas.get_dano_extra() if estado_runas else 0
        dano_total_final = dano_acumulado + dano_runas

        # Lifesteal / Omnivamp
        lifesteal = stats.get('lifesteal', 0)
        cura_lifesteal = dano_aa_fisico_total * lifesteal

        omnivamp = stats.get('omnivamp', 0)
        omnivamp_riftmaker = 0.0
        if estado_runas and estado_runas.riftmaker_stacks >= 4:
            omnivamp_riftmaker = 0.10 if self.campeao.is_melee() else 0.06
        cura_omnivamp = dano_total_final * (omnivamp + omnivamp_riftmaker)

        # Curas de item (fim de combate)
        cura_itens = estado_runas.cura_itens_acumulada if estado_runas else 0.0
        curas_item_fim = self._processar_curas_fim_combate(itens, stats)
        cura_itens += curas_item_fim['cura']

        # Spirit Visage / Immortal Path
        tem_visage = any(item.name == "Spirit Visage" for item in itens)
        tem_immortal = any(item.name == "Immortal Path" for item in itens)
        mult_visage = 1.25 if (tem_visage or tem_immortal) else 1.0

        # Cura da passiva (takedown) — NÃO ampliada pelo R (R da Ahri não dá heal/shield)
        cura_total = (cura_acumulada + cura_lifesteal + cura_omnivamp + cura_itens) * mult_visage

        # Escudos
        escudos = self._processar_shields_fim_combate(itens, stats)
        escudo_geral = escudos['escudo_geral']
        escudo_magico = escudos['escudo_magico']

        escudo_geral *= mult_visage
        escudo_magico *= mult_visage

        escudo_total = escudo_geral + escudo_magico

        if estado_runas:
            estado_runas.escudo_geral_acumulado = escudo_geral
            estado_runas.escudo_magico_acumulado = escudo_magico
            estado_runas.escudo_acumulado = escudo_total

        return {
            'dano_total': dano_total_final,
            'dps_final': dano_total_final / max(tempo_janela, 1),
            'dano_itens': dano_itens_total,
            'cura_total': cura_total,
            'cura_lifesteal': cura_lifesteal,
            'cura_omnivamp': cura_omnivamp,
            'cura_itens': cura_itens,
            'escudo_total': escudo_total,
            'escudo_geral': escudo_geral,
            'escudo_magico': escudo_magico,
            'liandry_stacks': estado_runas.liandry_stacks if estado_runas else 0,
            'riftmaker_stacks': estado_runas.riftmaker_stacks if estado_runas else 0,
            'dano_em_3s': dano_em_3s,
            'dano_em_10s': dano_em_10s,
            'dano_por_runa': estado_runas.dano_por_runa if estado_runas else {},
            'log': log,
        }
    
    def _simular_jinx(self, tempo_janela, stats, hab, armor_alvo=80, mr_alvo=50, hp_alvo=2000, pos_combo='powpow', estado_runas=None, itens=None):
        itens = itens or []
        WINDUP = 0.16875
        Q_COOLDOWN = 0.9
        POWPOW_MAX_STACKS = 3
        STACK_DURACAO = 2.5
        FISHBONES_MULT_AD = 1.10
        FISHBONES_AS_PENALTY = 0.10
        AS_CAP = 3.0
        FISHBONES_ALVOS = 2
        AS_LIMITE_W = 2.8

        passiva_stacks = self.toggles.get('jinx_passiva', 0)
        passiva_bonus_as = passiva_stacks * 0.25
        passiva_permite_exceder_cap = passiva_stacks > 0

        q_level = self.skill_levels.get('Q', 1)
        powpow_data = hab.dados['Q']['powpow']['levels'][q_level]
        powpow_bonus_base = powpow_data['bonus_as']
        powpow_bonus = [
            0,
            powpow_bonus_base,
            powpow_bonus_base + powpow_bonus_base * 0.5,
            powpow_bonus_base + powpow_bonus_base * 0.5 + powpow_bonus_base * 0.5,
        ]

        w_cd = SkillCD('W', self._get_cd_base(hab, 'W'), 0.4)
        e_cd = SkillCD('E', self._get_cd_base(hab, 'E'), 0.0)
        r_cd = SkillCD('R', self._get_cd_base(hab, 'R'), 0.6, is_ultimate=True)

        estado = {
            'arma': 'powpow',
            'stacks': 0,
            'stack_timer': -1,
            'cd_q': 0,
            'proximo_aa': 0,
            'ultimo_aa': -999,
            'aa_herda_stacks': False,
        }

        combo_inicial = [
            ('W', None), ('AA_P', None), ('E', None), ('AA_P', None),
            ('AA_P', None), ('Q_F', None), ('AA_F', None), ('AA_F', None),
            ('R', None), ('AA_F', None), ('Q_P', None), ('AA_P', None),
        ]
        indice_combo = 0
        combo_ativo = True
        fase_stackando = False
        aa_minimo_dado = False

        tempo_atual = 0.0
        dano_acumulado = 0
        dano_itens_total = 0
        dano_aa_fisico_total = 0.0
        dano_powpow = 0
        dano_fishbones = 0
        hp_atual_alvo = hp_alvo
        log = []
        marcos = {3.0: False, 10.0: False}
        dano_em_3s = None
        dano_em_10s = None
        pos_combo_iniciado = False
        troca_pendente_pra_fish = False

        self._heartsteel_usado = False
        self._dmp_primeiro_hit_usado = False

        def processar_runas(t, tipo_evento, atinge_alvo=False, is_ultimate=False):
            if not estado_runas:
                return 0.0, {'dano_bonus': 0.0, 'as_bonus': 0.0, 'ad_bonus': 0.0, 'ap_bonus': 0.0}, 0.0
            estado_runas.hp_atual_alvo = hp_atual_alvo

            tem_dano = tipo_evento in ('aa', 'habilidade', 'dano_campeao')
            estado_runas._atualizar_stacks_combate(t, tem_dano=tem_dano, itens=itens)

            antes = estado_runas.get_dano_extra()
            estado_runas.processar(t, tipo_evento, atinge_alvo=atinge_alvo, itens=itens)
            depois = estado_runas.get_dano_extra()
            delta_runas = depois - antes

            estado_runas.is_ultimate_contexto = is_ultimate

            deltas_itens = estado_runas.processar_passivas_itens(itens, t, tipo_evento)
            delta_itens = deltas_itens['dano']

            return delta_runas, estado_runas.get_modificadores(), delta_itens

        def logar_dano_runas(t, delta_runas, delta_itens=0.0):
            if delta_runas > 0:
                log.append(f"[{t:6.2f}s] 🔮 RUNAS: +{delta_runas:.0f} dano")
            if delta_itens > 0:
                log.append(f"[{t:6.2f}s] ⚔️ ITENS: +{delta_itens:.0f} dano")

        def stats_efetivos_agora():
            if estado_runas:
                s_ef, mods = estado_runas.get_stats_efetivos(stats)
            else:
                s_ef = dict(stats)
                mods = {'dano_bonus': 0.0, 'as_bonus': 0.0, 'ad_bonus': 0.0, 'ap_bonus': 0.0}
            return s_ef, mods

        def criar_hab_efetiva():
            s_ef, _ = stats_efetivos_agora()
            blackfire_bonus = estado_runas.blackfire_ap_bonus if estado_runas else 0.0
            return CampeaoHabilidades(
                nome=self.campeao.name,
                ad_total=s_ef.get('ad', 0),
                ad_bonus=s_ef.get('ad', 0) - self.stats_base['ad'],
                ap_total=s_ef.get('ap', 0) * (1 + blackfire_bonus),
                bonus_hp=s_ef.get('hp', 0) - self.stats_base['hp'],
                attack_speed=s_ef.get('attack_speed', 0),
                nivel=self.nivel,
                classe=self._detectar_classe(),
                lethality=s_ef.get('lethality', 0),
                percent_armor_pen=s_ef.get('percent_armor_pen', 0),
                magic_pen_flat=s_ef.get('magic_pen_flat', 0),
                percent_magic_pen=s_ef.get('percent_magic_pen', 0),
                ability_haste=s_ef.get('ability_haste', 0),
                ultimate_haste=s_ef.get('ultimate_haste', 0),
            )

        def as_atual():
            bonus = 0
            penalidade_fishbones = False

            if estado['arma'] == 'powpow':
                bonus = powpow_bonus[estado['stacks']] + passiva_bonus_as
            else:
                if estado['aa_herda_stacks']:
                    bonus = powpow_bonus[estado['stacks']] + passiva_bonus_as
                else:
                    penalidade_fishbones = True

            flurry = 0.0
            hexplate = 0.0
            fiend = 0.0
            if estado_runas:
                flurry = estado_runas.get_as_bonus()
                if estado_runas.hexplate_ativo:
                    hexplate = 0.50 if self.campeao.is_melee() else 0.25
                if estado_runas.fiendhunter_ataques_restantes > 0:
                    fiend = 0.50
                bonus += flurry + hexplate + fiend

            s_ef, _ = stats_efetivos_agora()
            as_base_campeao = self.campeao.attack_speed

            # AS adicional total = AS dos itens/runas + bonus (kit/efeitos)
            as_bonus_total = (s_ef['attack_speed'] / as_base_campeao - 1) + bonus

            # Fishbones: -10% no AS adicional (não no multiplicador)
            if penalidade_fishbones:
                as_bonus_total *= 0.90

            as_calc = as_base_campeao * (1 + as_bonus_total)

            if not passiva_permite_exceder_cap:
                as_calc = min(as_calc, AS_CAP)
            return as_calc

        def atacar_e_logar(tipo_aa):
            nonlocal dano_acumulado, dano_powpow, dano_fishbones, hp_atual_alvo, dano_itens_total, dano_aa_fisico_total
            as_log = as_atual()
            mults_geral_agora = estado_runas.get_multiplicador_geral(itens) if estado_runas else 0.0

            delta_aa, mods_aa, delta_aa_itens = processar_runas(tempo_atual, 'aa')
            s_ef, _ = stats_efetivos_agora()

            if estado['arma'] == 'powpow':
                dano = self.dano_auto_ataque(s_ef, armor_alvo, estado_runas=estado_runas)
                dano *= (1 + mods_aa['dano_bonus'])
                dano *= (1 + mults_geral_agora)
                dano_aa_fisico_total += dano
                dano_powpow += dano
                dano_acumulado += dano + delta_aa_itens
                hp_atual_alvo -= dano
                log.append(
                    f"[{tempo_atual:6.2f}s] AA Pow-Pow      | "
                    f"Dano: {dano:6.0f} | "
                    f"Stacks (antes): {estado['stacks']}/3 | "
                    f"AS: {as_log:.3f}"
                )
            else:
                dano_single = self.dano_auto_ataque(s_ef, armor_alvo, FISHBONES_MULT_AD, estado_runas=estado_runas)
                dano_single *= (1 + mods_aa['dano_bonus'])
                dano_single *= (1 + mults_geral_agora)
                dano_aa_fisico_total += dano_single * FISHBONES_ALVOS
                dano = dano_single * FISHBONES_ALVOS
                dano_fishbones += dano
                dano_acumulado += dano + delta_aa_itens
                hp_atual_alvo -= dano
                herda_str = "HERDOU (sem -10%)" if estado['aa_herda_stacks'] else "normal (-10%)"
                log.append(
                    f"[{tempo_atual:6.2f}s] AA Fishbones     | "
                    f"Dano: {dano:6.0f} (x2 alvos) | "
                    f"Herança: {herda_str} | "
                    f"AS: {as_log:.3f}"
                )
                estado['aa_herda_stacks'] = False

            dano_itens_total += delta_aa_itens
            logar_dano_runas(tempo_atual, delta_aa, delta_aa_itens)

            if estado['arma'] == 'powpow':
                if estado['stacks'] < POWPOW_MAX_STACKS:
                    estado['stacks'] += 1
                estado['stack_timer'] = tempo_atual + STACK_DURACAO

            estado['ultimo_aa'] = tempo_atual
            as_pos_stacks = as_atual()   # ← recalcula com as stacks atualizadas
            estado['proximo_aa'] = tempo_atual + (1 / as_pos_stacks)

            delta_aac, _, delta_aac_itens = processar_runas(tempo_atual, 'dano_campeao')
            dano_itens_total += delta_aac_itens
            logar_dano_runas(tempo_atual, delta_aac, delta_aac_itens)
        def trocar_arma(nova_arma):
            estado['cd_q'] = Q_COOLDOWN
            if nova_arma == 'fishbones':
                estado['aa_herda_stacks'] = True
                estado['arma'] = 'fishbones'
                log.append(
                    f"[{tempo_atual:6.2f}s] Q -> Fishbones   | "
                    f"1º AA herda stacks (sem -10%) | "
                    f"AS base: {as_atual():.3f}"
                )
            else:
                if estado['arma'] == 'fishbones':
                    estado['arma'] = 'powpow'
                    as_agora = as_atual()
                    intervalo = 1 / as_agora
                    estado['proximo_aa'] = tempo_atual + intervalo * WINDUP
                    log.append(
                        f"[{tempo_atual:6.2f}s] Q -> Pow-Pow     | "
                        f"Cancela recuperação (AA no windup) | "
                        f"AS: {as_agora:.3f}"
                    )
                else:
                    log.append(f"[{tempo_atual:6.2f}s] Q -> Pow-Pow     | (já em Pow-Pow)")

        def expirar_stacks(t):
            while estado['stacks'] > 0 and estado['stack_timer'] != -1 and t >= estado['stack_timer']:
                estado['stacks'] -= 1
                if estado['stacks'] > 0:
                    estado['stack_timer'] = t + STACK_DURACAO
                else:
                    estado['stack_timer'] = -1
                log.append(
                    f"[{t:6.2f}s] ⏳ Stack expirou    | "
                    f"Stacks: {estado['stacks']}/3 | "
                    f"AS: {as_atual():.3f}"
                )

        def calcular_r():
            hab_ef = criar_hab_efetiva()
            r_lvl = self.skill_levels['R']
            dano_r = hab_ef.dano_habilidade(
                'R', r_lvl, armor_alvo, mr_alvo,
                hp_max_alvo=hp_alvo,
                hp_atual_alvo=hp_atual_alvo,
                distancia=550
            )
            missing_hp = hp_alvo - hp_atual_alvo
            return dano_r, missing_hp

        def calcular_w():
            hab_ef = criar_hab_efetiva()
            return hab_ef.dano_habilidade('W', self.skill_levels['W'], armor_alvo, mr_alvo)

        def calcular_e():
            hab_ef = criar_hab_efetiva()
            return hab_ef.dano_habilidade('E', self.skill_levels['E'], armor_alvo, mr_alvo)

        def cast_time_w():
            bonus_as_atual = (as_atual() / self.stats_base['attack_speed']) - 1
            return max(0.4, 0.6 - 0.02 * (bonus_as_atual / 0.25))

        def pode_usar_w():
            return as_atual() < AS_LIMITE_W

        while tempo_atual < tempo_janela:
            mults_geral_agora = estado_runas.get_multiplicador_geral(itens) if estado_runas else 0.0

            basic_ah = stats.get('basic_ability_haste', 0)
            navori_red = estado_runas.navori_cd_reducao if estado_runas else 0.0
            w_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            e_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            r_cd.atualizar(tempo_atual, stats['ability_haste'], stats['ultimate_haste'])
            expirar_stacks(tempo_atual)

            if estado_runas:
                estado_runas.hp_atual_alvo = hp_atual_alvo
                estado_runas._atualizar_stacks_combate(tempo_atual, tem_dano=False, itens=itens)
                antes_t = estado_runas.get_dano_extra()
                estado_runas.processar(tempo_atual, 'tempo')
                delta_t = estado_runas.get_dano_extra() - antes_t
                logar_dano_runas(tempo_atual, delta_t)

                deltas_itens_tempo = estado_runas.processar_passivas_itens(itens, tempo_atual, 'tempo')
                if deltas_itens_tempo['dano'] > 0:
                    dano_acumulado += deltas_itens_tempo['dano']
                    dano_itens_total += deltas_itens_tempo['dano']

            if estado['cd_q'] > 0:
                estado['cd_q'] = max(0, estado['cd_q'] - 0.01)

            for marco in [3.0, 10.0]:
                if not marcos[marco] and tempo_atual >= marco:
                    marcos[marco] = True
                    dano_runas_ate_marco = estado_runas.get_dano_extra() if estado_runas else 0
                    if marco == 3.0:
                        dano_em_3s = dano_acumulado + dano_runas_ate_marco
                    else:
                        dano_em_10s = dano_acumulado + dano_runas_ate_marco
                    liandry_s = estado_runas.liandry_stacks if estado_runas else 0
                    rift_s = estado_runas.riftmaker_stacks if estado_runas else 0
                    log.append(
                        f"[{tempo_atual:6.2f}s] ═══ MARCADOR {marco:.0f}s ═══ "
                        f"Dano acumulado: {dano_acumulado + dano_runas_ate_marco:.0f} | "
                        f"Liandry: {liandry_s}/3 | Riftmaker: {rift_s}/4"
                    )

            usou_algo = False

            if combo_ativo and indice_combo < len(combo_inicial):
                acao, _ = combo_inicial[indice_combo]

                if acao == 'W' and w_cd.disponivel:
                    delta_w, mods_w, delta_w_itens = processar_runas(tempo_atual, 'habilidade')
                    dano_w = calcular_w()
                    dano_w *= (1 + mods_w['dano_bonus'])
                    dano_w *= (1 + mults_geral_agora)
                    w_cd.usar(tempo_atual)
                    dano_acumulado += dano_w + delta_w_itens
                    dano_itens_total += delta_w_itens
                    hp_atual_alvo -= dano_w
                    cast_w = cast_time_w()
                    cd_real = w_cd.cd_efetivo(stats['ability_haste'])
                    log.append(
                        f"[{tempo_atual:6.2f}s] W usado          | "
                        f"Dano: {dano_w:6.0f} | Cast: {cast_w:.2f}s | "
                        f"Volta em: {tempo_atual + cd_real:.2f}s"
                    )
                    logar_dano_runas(tempo_atual, delta_w, delta_w_itens)
                    tempo_atual += cast_w
                    indice_combo += 1
                    usou_algo = True
                    delta_wc, _, delta_wc_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_wc, delta_wc_itens)

                elif acao == 'E' and e_cd.disponivel:
                    delta_e, mods_e, delta_e_itens = processar_runas(tempo_atual, 'habilidade')
                    dano_e = calcular_e()
                    dano_e *= (1 + mods_e['dano_bonus'])
                    dano_e *= (1 + mults_geral_agora)
                    e_cd.usar(tempo_atual)
                    dano_acumulado += dano_e + delta_e_itens
                    dano_itens_total += delta_e_itens
                    hp_atual_alvo -= dano_e
                    cd_real = e_cd.cd_efetivo(stats['ability_haste'])
                    log.append(
                        f"[{tempo_atual:6.2f}s] E usado          | "
                        f"Dano: {dano_e:6.0f} | Volta em: {tempo_atual + cd_real:.2f}s"
                    )
                    logar_dano_runas(tempo_atual, delta_e, delta_e_itens)
                    tempo_atual += 0.0
                    indice_combo += 1
                    usou_algo = True
                    delta_cc, _, delta_cc_itens = processar_runas(tempo_atual, 'cc')
                    logar_dano_runas(tempo_atual, delta_cc, delta_cc_itens)
                    delta_ec, _, delta_ec_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_ec, delta_ec_itens)

                elif acao == 'R' and r_cd.disponivel:
                    delta_r, mods_r, delta_r_itens = processar_runas(tempo_atual, 'habilidade', is_ultimate=True)
                    dano_r, missing_hp = calcular_r()
                    dano_r *= (1 + mods_r['dano_bonus'])
                    dano_r *= (1 + mults_geral_agora)
                    r_cd.usar(tempo_atual)
                    dano_acumulado += dano_r + delta_r_itens
                    dano_itens_total += delta_r_itens
                    hp_atual_alvo -= dano_r
                    cd_real = r_cd.cd_efetivo(stats['ability_haste'], stats['ultimate_haste'])

                    # Hexplate: ativa Overdrive
                    if any(item.name == "Experimental Hexplate" for item in itens):
                        if estado_runas:
                            estado_runas.hexplate_ativo = True
                            estado_runas.hexplate_timer = tempo_atual + 8.0
                            estado_runas.hexplate_cd_restante = 30.0

                    # Fiendhunter: ativa Opening Barrage
                    if any(item.name == "Fiendhunter Bolts" for item in itens):
                        if estado_runas:
                            estado_runas.fiendhunter_ataques_restantes = 3
                            estado_runas.fiendhunter_timer = tempo_atual + 8.0
                            estado_runas.fiendhunter_cd_restante = 45.0

                    log.append(
                        f"[{tempo_atual:6.2f}s] R usado          | "
                        f"Dano: {dano_r:6.0f} | Missing HP: {missing_hp:.0f} | "
                        f"Volta em: {tempo_atual + cd_real:.2f}s"
                    )
                    logar_dano_runas(tempo_atual, delta_r, delta_r_itens)
                    tempo_atual += 0.6
                    indice_combo += 1
                    usou_algo = True
                    delta_rc, _, delta_rc_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_rc, delta_rc_itens)

                elif acao == 'Q_F' and estado['cd_q'] <= 0:
                    trocar_arma('fishbones')
                    tempo_atual += 0.0
                    indice_combo += 1
                    usou_algo = True

                elif acao == 'Q_P' and estado['cd_q'] <= 0:
                    trocar_arma('powpow')
                    tempo_atual += 0.0
                    indice_combo += 1
                    usou_algo = True

                elif acao in ('AA_P', 'AA_F'):
                    if tempo_atual >= estado['proximo_aa']:
                        atacar_e_logar(acao)
                        tempo_atual += 0.0
                        indice_combo += 1
                        usou_algo = True

                if indice_combo >= len(combo_inicial):
                    fase_stackando = True
                    aa_minimo_dado = False
                    log.append(
                        f"[{tempo_atual:6.2f}s] 🔄 FASE DINÂMICA: stackar até 3 e trocar "
                        f"(stacks atuais: {estado['stacks']}/3)"
                    )

            elif fase_stackando:
                if estado['stacks'] >= 3 and estado['cd_q'] <= 0 and aa_minimo_dado:
                    trocar_arma('fishbones')
                    fase_stackando = False
                    combo_ativo = False
                    log.append(
                        f"[{tempo_atual:6.2f}s] 🎯 COMBO INICIAL TERMINADO | "
                        f"Dano até aqui: {dano_acumulado:.0f}"
                    )
                    usou_algo = True
                elif tempo_atual >= estado['proximo_aa']:
                    atacar_e_logar('AA_P')
                    aa_minimo_dado = True
                    tempo_atual += 0.0
                    usou_algo = True
            else:
                if not pos_combo_iniciado:
                    pos_combo_iniciado = True
                    if pos_combo == 'fishbones':
                        troca_pendente_pra_fish = True
                        log.append(f"[{tempo_atual:6.2f}s] ▶️ PÓS-COMBO: Fishbones forçado")
                    else:
                        log.append(f"[{tempo_atual:6.2f}s] ▶️ PÓS-COMBO: Pow-Pow forçado")

                as_agora = as_atual()
                usa_w_agora = pode_usar_w()

                if pos_combo == 'fishbones' and estado['arma'] == 'powpow' and troca_pendente_pra_fish:
                    if estado['cd_q'] <= 0:
                        trocar_arma('fishbones')
                        troca_pendente_pra_fish = False
                        usou_algo = True
                    elif tempo_atual >= estado['proximo_aa']:
                        atacar_e_logar('AA_P')
                        tempo_atual += 0.0
                        usou_algo = True
                elif pos_combo == 'powpow' and estado['arma'] == 'fishbones':
                    if estado['cd_q'] <= 0:
                        trocar_arma('powpow')
                        usou_algo = True
                else:
                    if usa_w_agora and w_cd.disponivel:
                        delta_w, mods_w, delta_w_itens = processar_runas(tempo_atual, 'habilidade')
                        dano_w = calcular_w()
                        dano_w *= (1 + mods_w['dano_bonus'])
                        dano_w *= (1 + mults_geral_agora)
                        w_cd.usar(tempo_atual)
                        dano_acumulado += dano_w + delta_w_itens
                        dano_itens_total += delta_w_itens
                        hp_atual_alvo -= dano_w
                        cast_w = cast_time_w()
                        cd_real = w_cd.cd_efetivo(stats['ability_haste'])
                        log.append(
                            f"[{tempo_atual:6.2f}s] W usado          | "
                            f"Dano: {dano_w:6.0f} | Cast: {cast_w:.2f}s | "
                            f"Volta em: {tempo_atual + cd_real:.2f}s"
                        )
                        logar_dano_runas(tempo_atual, delta_w, delta_w_itens)
                        tempo_atual += cast_w
                        usou_algo = True
                        delta_wc, _, delta_wc_itens = processar_runas(tempo_atual, 'dano_campeao')
                        logar_dano_runas(tempo_atual, delta_wc, delta_wc_itens)
                    elif r_cd.disponivel:
                        delta_r, mods_r, delta_r_itens = processar_runas(tempo_atual, 'habilidade', is_ultimate=True)
                        dano_r, missing_hp = calcular_r()
                        dano_r *= (1 + mods_r['dano_bonus'])
                        dano_r *= (1 + mults_geral_agora)
                        r_cd.usar(tempo_atual)
                        dano_acumulado += dano_r + delta_r_itens
                        dano_itens_total += delta_r_itens
                        hp_atual_alvo -= dano_r

                        # Hexplate: ativa Overdrive
                        if any(item.name == "Experimental Hexplate" for item in itens):
                            if estado_runas:
                                estado_runas.hexplate_ativo = True
                                estado_runas.hexplate_timer = tempo_atual + 8.0
                                estado_runas.hexplate_cd_restante = 30.0

                        # Fiendhunter: ativa Opening Barrage
                        if any(item.name == "Fiendhunter Bolts" for item in itens):
                            if estado_runas:
                                estado_runas.fiendhunter_ataques_restantes = 3
                                estado_runas.fiendhunter_timer = tempo_atual + 8.0
                                estado_runas.fiendhunter_cd_restante = 45.0

                        cd_real = r_cd.cd_efetivo(stats['ability_haste'], stats['ultimate_haste'])
                        log.append(
                            f"[{tempo_atual:6.2f}s] R usado          | "
                            f"Dano: {dano_r:6.0f} | Missing HP: {missing_hp:.0f} | "
                            f"Volta em: {tempo_atual + cd_real:.2f}s"
                        )
                        logar_dano_runas(tempo_atual, delta_r, delta_r_itens)
                        tempo_atual += 0.6
                        usou_algo = True
                        delta_rc, _, delta_rc_itens = processar_runas(tempo_atual, 'dano_campeao')
                        logar_dano_runas(tempo_atual, delta_rc, delta_rc_itens)
                    elif e_cd.disponivel:
                        delta_e, mods_e, delta_e_itens = processar_runas(tempo_atual, 'habilidade')
                        dano_e = calcular_e()
                        dano_e *= (1 + mods_e['dano_bonus'])
                        dano_e *= (1 + mults_geral_agora)
                        e_cd.usar(tempo_atual)
                        dano_acumulado += dano_e + delta_e_itens
                        dano_itens_total += delta_e_itens
                        hp_atual_alvo -= dano_e
                        cd_real = e_cd.cd_efetivo(stats['ability_haste'])
                        log.append(
                            f"[{tempo_atual:6.2f}s] E usado          | "
                            f"Dano: {dano_e:6.0f} | Volta em: {tempo_atual + cd_real:.2f}s"
                        )
                        logar_dano_runas(tempo_atual, delta_e, delta_e_itens)
                        tempo_atual += 0.0
                        usou_algo = True
                        delta_cc, _, delta_cc_itens = processar_runas(tempo_atual, 'cc')
                        logar_dano_runas(tempo_atual, delta_cc, delta_cc_itens)
                        delta_ec, _, delta_ec_itens = processar_runas(tempo_atual, 'dano_campeao')
                        logar_dano_runas(tempo_atual, delta_ec, delta_ec_itens)
                    elif tempo_atual >= estado['proximo_aa']:
                        tipo = 'AA_P' if estado['arma'] == 'powpow' else 'AA_F'
                        atacar_e_logar(tipo)
                        tempo_atual += 0.0
                        usou_algo = True

            if not usou_algo:
                tempo_atual += 0.01

        dano_runas = estado_runas.get_dano_extra() if estado_runas else 0
        dano_total_final = dano_acumulado + dano_runas

        # Lifesteal / Omnivamp
        lifesteal = stats.get('lifesteal', 0)
        cura_lifesteal = dano_aa_fisico_total * lifesteal

        omnivamp = stats.get('omnivamp', 0)
        omnivamp_riftmaker = 0.0
        if estado_runas and estado_runas.riftmaker_stacks >= 4:
            omnivamp_riftmaker = 0.10 if self.campeao.is_melee() else 0.06
        cura_omnivamp = dano_total_final * (omnivamp + omnivamp_riftmaker)

        # Curas de item (fim de combate)
        cura_itens = estado_runas.cura_itens_acumulada if estado_runas else 0.0
        curas_item_fim = self._processar_curas_fim_combate(itens, stats)
        cura_itens += curas_item_fim['cura']

        # Spirit Visage / Immortal Path
        tem_visage = any(item.name == "Spirit Visage" for item in itens)
        tem_immortal = any(item.name == "Immortal Path" for item in itens)
        mult_visage = 1.25 if (tem_visage or tem_immortal) else 1.0

        # Jinx não tem cura do kit
        cura_total = (cura_lifesteal + cura_omnivamp + cura_itens) * mult_visage

        # Escudos
        escudos = self._processar_shields_fim_combate(itens, stats)
        escudo_geral = escudos['escudo_geral']
        escudo_magico = escudos['escudo_magico']

        escudo_geral *= mult_visage
        escudo_magico *= mult_visage

        escudo_total = escudo_geral + escudo_magico

        s_ef_final, _ = stats_efetivos_agora()
        aa_count_final = estado_runas.aa_count if estado_runas else 0
        crit_count_final = estado_runas.crit_count if estado_runas else 0
        crit_chance_efetivo = s_ef_final.get('crit_chance', 0)
        proximo_crit_final = estado_runas.proximo_crit_em if estado_runas else 0

        if estado_runas:
            estado_runas.escudo_geral_acumulado = escudo_geral
            estado_runas.escudo_magico_acumulado = escudo_magico
            estado_runas.escudo_acumulado = escudo_total

        return {
            'aa_count': aa_count_final,
            'crit_count': crit_count_final,
            'crit_chance_efetivo': crit_chance_efetivo,
            'proximo_crit_em': proximo_crit_final,
            'dano_total': dano_total_final,
            'dps_final': dano_total_final / max(tempo_janela, 1),
            'dano_itens': dano_itens_total,
            'dano_powpow': dano_powpow,
            'dano_fishbones': dano_fishbones,
            'cura_total': cura_total,
            'cura_lifesteal': cura_lifesteal,
            'cura_omnivamp': cura_omnivamp,
            'cura_itens': cura_itens,
            'escudo_total': escudo_total,
            'escudo_geral': escudo_geral,
            'escudo_magico': escudo_magico,
            'liandry_stacks': estado_runas.liandry_stacks if estado_runas else 0,
            'riftmaker_stacks': estado_runas.riftmaker_stacks if estado_runas else 0,
            'dano_em_3s': dano_em_3s,
            'dano_em_10s': dano_em_10s,
            'dano_por_runa': estado_runas.dano_por_runa if estado_runas else {},
            'pos_combo': pos_combo,
            'log': log,
        }
    
    def _simular_zed(self, tempo_janela, stats, hab, armor_alvo=80, mr_alvo=50, hp_alvo=2000, estado_runas=None, itens=None):
        itens = itens or []
        R_DELAY = 0.6
        R_SOMBRA_DURACAO = 7.5
        R_MARCA_DURACAO = 3.0
        W_DELAY = 0.25
        W_SOMBRA_DURACAO = 5.0
        E_REDUZ_CD_W = 3.0
        PASSIVA_CD = 10.0
        ENERGIA_MAX = 200
        ENERGIA_REGEN = 10.0
        WINDUP_PCT = 0.19759
        AA_INTERVAL = 1 / stats['attack_speed']
        AA_WINDUP = AA_INTERVAL * WINDUP_PCT

        q_level = self.skill_levels.get('Q', 1)
        w_level = self.skill_levels.get('W', 1)
        e_level = self.skill_levels.get('E', 1)
        r_level = self.skill_levels.get('R', 1)

        q_custo = [75, 70, 65, 60, 55][q_level - 1]
        w_custo = [40, 35, 30, 25, 20][w_level - 1]
        e_custo = 40
        r_custo = 0
        q_restaura = [30, 35, 40, 45, 50][w_level - 1]

        estado = {
            'energy': ENERGIA_MAX,
            'sombras': [],
            'r_ativo': False,
            'r_marca_inicio': -1,
            'r_dano_armazenado': 0,
            'r_detonou': False,
            'passiva_cd_restante': 0,
            'ultimo_aa': -999,
        }

        q_cd = SkillCD('Q', self._get_cd_base(hab, 'Q'), 0.25)
        w_cd = SkillCD('W', self._get_cd_base(hab, 'W'), 0.0)
        e_cd = SkillCD('E', self._get_cd_base(hab, 'E'), 0.0)
        r_cd = SkillCD('R', self._get_cd_base(hab, 'R'), 0.0, is_ultimate=True)

        combo = ['R', 'W', 'AA', 'E', 'Q', 'W_SWAP', 'AA', 'E', 'R_SWAP']
        indice_combo = 0
        combo_ativo = True

        tempo_atual = 0.0
        dano_acumulado = 0
        dano_itens_total = 0
        dano_aa_fisico_total = 0.0
        hp_atual_alvo = hp_alvo
        log = []
        marcos = {3.0: False, 10.0: False}
        dano_em_3s = None
        dano_em_10s = None
        mini_combo_ativo = False
        mini_combo_passo = 0

        self._heartsteel_usado = False
        self._dmp_primeiro_hit_usado = False

        def processar_runas(t, tipo_evento, atinge_alvo=False, is_ultimate=False):
            if not estado_runas:
                return 0.0, {'dano_bonus': 0.0, 'as_bonus': 0.0, 'ad_bonus': 0.0, 'ap_bonus': 0.0}, 0.0
            estado_runas.hp_atual_alvo = hp_atual_alvo

            tem_dano = tipo_evento in ('aa', 'habilidade', 'dano_campeao')
            estado_runas._atualizar_stacks_combate(t, tem_dano=tem_dano, itens=itens)

            antes = estado_runas.get_dano_extra()
            estado_runas.processar(t, tipo_evento, atinge_alvo=atinge_alvo, itens=itens)
            depois = estado_runas.get_dano_extra()
            delta_runas = depois - antes

            estado_runas.is_ultimate_contexto = is_ultimate

            deltas_itens = estado_runas.processar_passivas_itens(itens, t, tipo_evento)
            delta_itens = deltas_itens['dano']

            return delta_runas, estado_runas.get_modificadores(), delta_itens

        def logar_dano_runas(t, delta_runas, delta_itens=0.0):
            if delta_runas > 0:
                log.append(f"[{t:6.2f}s] 🔮 RUNAS: +{delta_runas:.0f} dano")
            if delta_itens > 0:
                log.append(f"[{t:6.2f}s] ⚔️ ITENS: +{delta_itens:.0f} dano")

        def stats_efetivos_agora():
            if estado_runas:
                s_ef, mods = estado_runas.get_stats_efetivos(stats)
                s_ef['attack_speed'] *= (1 + estado_runas.get_as_bonus())  # Flurry
                if estado_runas.hexplate_ativo:
                    s_ef['attack_speed'] *= (1 + (0.50 if self.campeao.is_melee() else 0.25))
                if estado_runas.fiendhunter_ataques_restantes > 0:
                    s_ef['attack_speed'] *= 1.50
            else:
                s_ef = dict(stats)
                mods = {'dano_bonus': 0.0, 'as_bonus': 0.0, 'ad_bonus': 0.0, 'ap_bonus': 0.0}

            return s_ef, mods

        def criar_hab_efetiva():
            s_ef, _ = stats_efetivos_agora()
            blackfire_bonus = estado_runas.blackfire_ap_bonus if estado_runas else 0.0
            return CampeaoHabilidades(
                nome=self.campeao.name,
                ad_total=s_ef.get('ad', 0),
                ad_bonus=s_ef.get('ad', 0) - self.stats_base['ad'],
                ap_total=s_ef.get('ap', 0) * (1 + blackfire_bonus),
                bonus_hp=s_ef.get('hp', 0) - self.stats_base['hp'],
                attack_speed=s_ef.get('attack_speed', 0),
                nivel=self.nivel,
                classe=self._detectar_classe(),
                lethality=s_ef.get('lethality', 0),
                percent_armor_pen=s_ef.get('percent_armor_pen', 0),
                magic_pen_flat=s_ef.get('magic_pen_flat', 0),
                percent_magic_pen=s_ef.get('percent_magic_pen', 0),
                ability_haste=s_ef.get('ability_haste', 0),
                ultimate_haste=s_ef.get('ultimate_haste', 0),
            )

        def num_sombras_ativas(t):
            return sum(1 for s in estado['sombras'] if s['expira_em'] > t)

        def sombra_w_ativa(t):
            return any(s['tipo'] == 'W' and s['expira_em'] > t for s in estado['sombras'])

        def sombra_r_ativa(t):
            return any(s['tipo'] == 'R' and s['expira_em'] > t for s in estado['sombras'])

        def armor_efetivo_agora():
            if estado_runas:
                return estado_runas.armor_alvo_efetivo
            return armor_alvo

        def aplicar_dano_q(t):
            nonlocal dano_acumulado, dano_itens_total, hp_atual_alvo
            mults_geral_agora = estado_runas.get_multiplicador_geral(itens) if estado_runas else 0.0
            num_sombras = num_sombras_ativas(t)
            multiplicador = 1 + num_sombras
            hab_ef = criar_hab_efetiva()
            dano_total = hab_ef.dano_habilidade(
                'Q', q_level, armor_efetivo_agora(), mr_alvo,
                num_sombras=num_sombras
            )
            delta_q, mods_q, delta_q_itens = processar_runas(t, 'habilidade')
            dano_total *= (1 + mods_q['dano_bonus'])
            dano_total *= (1 + mults_geral_agora)
            if estado['r_ativo']:
                q_data = hab_ef.dados['Q']['levels'][q_level]
                dano_bruto_unit = q_data['dano'] + hab_ef.ad_bonus * q_data['scaling_ad_bonus']
                estado['r_dano_armazenado'] += dano_bruto_unit * multiplicador
            dano_acumulado += dano_total + delta_q_itens
            dano_itens_total += delta_q_itens
            hp_atual_alvo -= dano_total
            logar_dano_runas(t, delta_q, delta_q_itens)
            return dano_total, multiplicador

        def aplicar_dano_e(t):
            nonlocal dano_acumulado, dano_itens_total, hp_atual_alvo
            mults_geral_agora = estado_runas.get_multiplicador_geral(itens) if estado_runas else 0.0
            hab_ef = criar_hab_efetiva()
            dano = hab_ef.dano_habilidade('E', e_level, armor_efetivo_agora(), mr_alvo)
            delta_e, mods_e, delta_e_itens = processar_runas(t, 'habilidade')
            dano *= (1 + mods_e['dano_bonus'])
            dano *= (1 + mults_geral_agora)
            if estado['r_ativo']:
                e_data = hab_ef.dados['E']['levels'][e_level]
                dano_bruto = e_data['dano'] + hab_ef.ad_bonus * e_data['scaling_ad_bonus']
                estado['r_dano_armazenado'] += dano_bruto
            dano_acumulado += dano + delta_e_itens
            dano_itens_total += delta_e_itens
            hp_atual_alvo -= dano
            logar_dano_runas(t, delta_e, delta_e_itens)
            return dano

        def aplicar_aa(t):
            nonlocal dano_acumulado, dano_itens_total, dano_aa_fisico_total, hp_atual_alvo, estado
            mults_geral_agora = estado_runas.get_multiplicador_geral(itens) if estado_runas else 0.0
            s_ef, _ = stats_efetivos_agora()
            dano = self.dano_auto_ataque(s_ef, armor_efetivo_agora(), estado_runas=estado_runas)
            delta_aa, mods_aa, delta_aa_itens = processar_runas(t, 'aa')
            dano *= (1 + mods_aa['dano_bonus'])
            dano *= (1 + mults_geral_agora)
            dano_aa_fisico_total += dano

            passiva_ativa = False
            if hp_atual_alvo < hp_alvo * 0.5 and estado['passiva_cd_restante'] <= 0:
                hab_ef = criar_hab_efetiva()
                dano_passiva_final = hab_ef.dano_passiva_zed(hp_alvo, mr_alvo)
                dano_passiva_final *= (1 + mults_geral_agora)
                dano += dano_passiva_final
                estado['passiva_cd_restante'] = PASSIVA_CD
                passiva_ativa = True
            if estado['r_ativo']:
                estado['r_dano_armazenado'] += dano
            dano_acumulado += dano + delta_aa_itens
            dano_itens_total += delta_aa_itens
            hp_atual_alvo -= dano
            logar_dano_runas(t, delta_aa, delta_aa_itens)
            return dano, passiva_ativa
        def aplicar_r_marca(t):
            nonlocal dano_acumulado, dano_itens_total, hp_atual_alvo, estado
            mults_geral_agora = estado_runas.get_multiplicador_geral(itens) if estado_runas else 0.0
            s_ef, _ = stats_efetivos_agora()
            dano_base_r = s_ef.get('ad', 0)
            armor_efetiva = calcular_armadura_efetiva(
                armor_efetivo_agora(), s_ef.get('lethality', 0), s_ef.get('percent_armor_pen', 0), self.nivel
            )
            dano_r = dano_base_r * calcular_reducao_dano(armor_efetiva)
            delta_r, mods_r, delta_r_itens = processar_runas(t, 'habilidade', is_ultimate=True)
            dano_r *= (1 + mods_r['dano_bonus'])
            dano_r *= (1 + mults_geral_agora)
            dano_acumulado += dano_r + delta_r_itens
            dano_itens_total += delta_r_itens
            hp_atual_alvo -= dano_r
            estado['r_ativo'] = True
            estado['r_marca_inicio'] = t + R_DELAY
            estado['r_dano_armazenado'] = 0
            estado['r_detonou'] = False
            logar_dano_runas(t, delta_r, delta_r_itens)
            return dano_r

        def detonar_r(t):
            nonlocal dano_acumulado, dano_itens_total, hp_atual_alvo, estado
            mults_geral_agora = estado_runas.get_multiplicador_geral(itens) if estado_runas else 0.0
            hab_ef = criar_hab_efetiva()
            dano_detonacao = hab_ef.dano_r_zed(
                r_level,
                estado['r_dano_armazenado'],
                armor_efetivo_agora()
            )
            r_data = hab_ef.dados['R']['levels'][r_level]
            s_ef, _ = stats_efetivos_agora()
            dano_base_r = s_ef.get('ad', 0)
            armor_efetiva = calcular_armadura_efetiva(
                armor_efetivo_agora(), s_ef.get('lethality', 0), s_ef.get('percent_armor_pen', 0), self.nivel
            )
            dano_base_mitigado = dano_base_r * calcular_reducao_dano(armor_efetiva)
            dano_detonacao_real = dano_detonacao - dano_base_mitigado

            dano_bruto = estado['r_dano_armazenado'] * r_data['dano_armazenado_percent']
            delta_det, mods_det, delta_det_itens = processar_runas(t, 'habilidade', is_ultimate=True)
            dano_detonacao_real *= (1 + mods_det['dano_bonus'])
            dano_detonacao_real *= (1 + mults_geral_agora)
            dano_acumulado += dano_detonacao_real + delta_det_itens
            dano_itens_total += delta_det_itens
            hp_atual_alvo -= dano_detonacao_real
            estado['r_ativo'] = False
            estado['r_detonou'] = True
            logar_dano_runas(t, delta_det, delta_det_itens)
            return dano_detonacao_real, dano_bruto

        def pode_pagar(custo):
            return estado['energy'] >= custo

        def tempo_restante_w(t):
            if w_cd.disponivel:
                return 0
            cd = w_cd.cd_efetivo(stats['ability_haste'])
            return max(0, (w_cd.tempo_ultimo_uso + cd) - t)

        while tempo_atual < tempo_janela:
            mults_geral_agora = estado_runas.get_multiplicador_geral(itens) if estado_runas else 0.0

            if tempo_atual > 0:
                estado['energy'] = min(ENERGIA_MAX, estado['energy'] + ENERGIA_REGEN * 0.01)

            if estado['passiva_cd_restante'] > 0:
                estado['passiva_cd_restante'] = max(0, estado['passiva_cd_restante'] - 0.01)

            estado['sombras'] = [s for s in estado['sombras'] if s['expira_em'] > tempo_atual]

            if estado_runas:
                estado_runas.hp_atual_alvo = hp_atual_alvo
                estado_runas._atualizar_stacks_combate(tempo_atual, tem_dano=False, itens=itens)
                antes_t = estado_runas.get_dano_extra()
                estado_runas.processar(tempo_atual, 'tempo')
                delta_t = estado_runas.get_dano_extra() - antes_t
                logar_dano_runas(tempo_atual, delta_t)

                deltas_itens_tempo = estado_runas.processar_passivas_itens(itens, tempo_atual, 'tempo')
                if deltas_itens_tempo['dano'] > 0:
                    dano_acumulado += deltas_itens_tempo['dano']
                    dano_itens_total += deltas_itens_tempo['dano']

            if estado['r_ativo'] and not estado['r_detonou']:
                if tempo_atual >= estado['r_marca_inicio'] + R_MARCA_DURACAO:
                    dano_det, bruto = detonar_r(tempo_atual)
                    log.append(
                        f"[{tempo_atual:6.2f}s] 💥 R DETONOU     | "
                        f"Dano: {dano_det:6.0f} | "
                        f"Armazenado: {bruto:6.0f}"
                    )
                    delta_rc, _, delta_rc_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_rc, delta_rc_itens)

            basic_ah = stats.get('basic_ability_haste', 0)
            navori_red = estado_runas.navori_cd_reducao if estado_runas else 0.0
            q_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            w_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            e_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            r_cd.atualizar(tempo_atual, stats['ability_haste'], stats['ultimate_haste'])

            for marco in [3.0, 10.0]:
                if not marcos[marco] and tempo_atual >= marco:
                    marcos[marco] = True
                    dano_runas_ate_marco = estado_runas.get_dano_extra() if estado_runas else 0
                    if marco == 3.0:
                        dano_em_3s = dano_acumulado + dano_runas_ate_marco
                    else:
                        dano_em_10s = dano_acumulado + dano_runas_ate_marco
                    liandry_s = estado_runas.liandry_stacks if estado_runas else 0
                    rift_s = estado_runas.riftmaker_stacks if estado_runas else 0
                    log.append(
                        f"[{tempo_atual:6.2f}s] ═══ MARCADOR {marco:.0f}s ═══ "
                        f"Dano: {dano_acumulado + dano_runas_ate_marco:.0f} | Energia: {estado['energy']:.0f} | "
                        f"Liandry: {liandry_s}/3 | Riftmaker: {rift_s}/4"
                    )

            usou_algo = False

            if combo_ativo and indice_combo < len(combo):
                acao = combo[indice_combo]

                if acao == 'R' and r_cd.disponivel and pode_pagar(r_custo):
                    dano_r = aplicar_r_marca(tempo_atual)
                    r_cd.usar(tempo_atual)

                    # Hexplate: ativa Overdrive
                    if any(item.name == "Experimental Hexplate" for item in itens):
                        if estado_runas:
                            estado_runas.hexplate_ativo = True
                            estado_runas.hexplate_timer = tempo_atual + 8.0
                            estado_runas.hexplate_cd_restante = 30.0

                    # Fiendhunter: ativa Opening Barrage
                    if any(item.name == "Fiendhunter Bolts" for item in itens):
                        if estado_runas:
                            estado_runas.fiendhunter_ataques_restantes = 3
                            estado_runas.fiendhunter_timer = tempo_atual + 8.0
                            estado_runas.fiendhunter_cd_restante = 45.0

                    estado['sombras'].append({'tipo': 'R', 'expira_em': tempo_atual + R_DELAY + R_SOMBRA_DURACAO})
                    log.append(
                        f"[{tempo_atual:6.2f}s] R usado          | "
                        f"Dano: {dano_r:6.0f} | Marca inicia em +0.6s"
                    )
                    tempo_atual += R_DELAY
                    indice_combo += 1
                    usou_algo = True
                    delta_rc, _, delta_rc_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_rc, delta_rc_itens)

                elif acao == 'W' and w_cd.disponivel and pode_pagar(w_custo):
                    w_cd.usar(tempo_atual)
                    estado['energy'] -= w_custo
                    estado['sombras'].append({'tipo': 'W', 'expira_em': tempo_atual + W_DELAY + W_SOMBRA_DURACAO})
                    log.append(
                        f"[{tempo_atual:6.2f}s] W usado          | Energy: {estado['energy']:.0f}"
                    )
                    tempo_atual += W_DELAY
                    indice_combo += 1
                    usou_algo = True

                elif acao == 'W_SWAP':
                    if sombra_w_ativa(tempo_atual):
                        log.append(f"[{tempo_atual:6.2f}s] W SWAP (recast)  | Reposicionou")
                    else:
                        log.append(f"[{tempo_atual:6.2f}s] W SWAP falhou")
                    indice_combo += 1
                    usou_algo = True

                elif acao == 'R_SWAP':
                    if sombra_r_ativa(tempo_atual):
                        log.append(f"[{tempo_atual:6.2f}s] R SWAP (recast)  | Reposicionou")
                    else:
                        log.append(f"[{tempo_atual:6.2f}s] R SWAP falhou")
                    indice_combo += 1
                    usou_algo = True

                elif acao == 'E':
                    if e_cd.disponivel and pode_pagar(e_custo):
                        dano_e = aplicar_dano_e(tempo_atual)
                        e_cd.usar(tempo_atual)
                        estado['energy'] -= e_custo
                        w_cd.tempo_ultimo_uso -= E_REDUZ_CD_W
                        log.append(
                            f"[{tempo_atual:6.2f}s] E usado          | "
                            f"Dano: {dano_e:6.0f} | W reduzido 3s | Energy: {estado['energy']:.0f}"
                        )
                        indice_combo += 1
                        usou_algo = True
                        delta_ec, _, delta_ec_itens = processar_runas(tempo_atual, 'dano_campeao')
                        logar_dano_runas(tempo_atual, delta_ec, delta_ec_itens)
                    else:
                        if tempo_atual - estado['ultimo_aa'] >= AA_INTERVAL:
                            dano_aa, passiva = aplicar_aa(tempo_atual)
                            estado['ultimo_aa'] = tempo_atual
                            passiva_str = " +PASSIVA" if passiva else ""
                            log.append(f"[{tempo_atual:6.2f}s] AA{passiva_str} (esperando E) | Dano: {dano_aa:6.0f}")
                            tempo_atual += AA_WINDUP
                            usou_algo = True
                            delta_aac, _, delta_aac_itens = processar_runas(tempo_atual, 'dano_campeao')
                            logar_dano_runas(tempo_atual, delta_aac, delta_aac_itens)

                elif acao == 'Q':
                    if q_cd.disponivel and pode_pagar(q_custo):
                        dano_q, mult = aplicar_dano_q(tempo_atual)
                        q_cd.usar(tempo_atual)
                        estado['energy'] -= q_custo
                        estado['energy'] = min(ENERGIA_MAX, estado['energy'] + q_restaura)
                        log.append(
                            f"[{tempo_atual:6.2f}s] Q usado ({mult}x)    | "
                            f"Dano: {dano_q:6.0f} | Energy: {estado['energy']:.0f}"
                        )
                        tempo_atual += 0.25
                        indice_combo += 1
                        usou_algo = True
                        delta_qc, _, delta_qc_itens = processar_runas(tempo_atual, 'dano_campeao')
                        logar_dano_runas(tempo_atual, delta_qc, delta_qc_itens)
                    else:
                        if tempo_atual - estado['ultimo_aa'] >= AA_INTERVAL:
                            dano_aa, passiva = aplicar_aa(tempo_atual)
                            estado['ultimo_aa'] = tempo_atual
                            passiva_str = " +PASSIVA" if passiva else ""
                            log.append(f"[{tempo_atual:6.2f}s] AA{passiva_str} (esperando Q) | Dano: {dano_aa:6.0f}")
                            tempo_atual += AA_WINDUP
                            usou_algo = True
                            delta_aac, _, delta_aac_itens = processar_runas(tempo_atual, 'dano_campeao')
                            logar_dano_runas(tempo_atual, delta_aac, delta_aac_itens)

                elif acao == 'AA':
                    if tempo_atual - estado['ultimo_aa'] >= AA_INTERVAL:
                        dano_aa, passiva = aplicar_aa(tempo_atual)
                        estado['ultimo_aa'] = tempo_atual
                        passiva_str = " +PASSIVA" if passiva else ""
                        log.append(f"[{tempo_atual:6.2f}s] AA{passiva_str}              | Dano: {dano_aa:6.0f}")
                        tempo_atual += AA_WINDUP
                        indice_combo += 1
                        usou_algo = True
                        delta_aac, _, delta_aac_itens = processar_runas(tempo_atual, 'dano_campeao')
                        logar_dano_runas(tempo_atual, delta_aac, delta_aac_itens)

                if indice_combo >= len(combo):
                    combo_ativo = False
                    log.append(f"[{tempo_atual:6.2f}s] 🎯 COMBO INICIAL TERMINADO")

            else:
                combo_ativo = False
                tempo_rest_w = tempo_restante_w(tempo_atual)

                if not mini_combo_ativo:
                    if 0 < tempo_rest_w <= E_REDUZ_CD_W:
                        if e_cd.disponivel and q_cd.disponivel and pode_pagar(e_custo + q_custo):
                            mini_combo_ativo = True
                            mini_combo_passo = 0
                            log.append(f"[{tempo_atual:6.2f}s] ▶️ MINI COMBO (W em {tempo_rest_w:.2f}s)")
                    elif w_cd.disponivel and e_cd.disponivel and q_cd.disponivel:
                        if pode_pagar(e_custo + w_custo + q_custo):
                            mini_combo_ativo = True
                            mini_combo_passo = 0
                            log.append(f"[{tempo_atual:6.2f}s] ▶️ MINI COMBO (skills prontas)")

                if mini_combo_ativo:
                    passo = mini_combo_passo

                    if passo == 0:
                        if tempo_atual - estado['ultimo_aa'] >= AA_INTERVAL:
                            dano_aa, passiva = aplicar_aa(tempo_atual)
                            estado['ultimo_aa'] = tempo_atual
                            passiva_str = " +PASSIVA" if passiva else ""
                            log.append(f"[{tempo_atual:6.2f}s] AA{passiva_str} (mini)       | Dano: {dano_aa:6.0f}")
                            tempo_atual += AA_WINDUP
                            mini_combo_passo = 1
                            usou_algo = True
                            delta_aac, _, delta_aac_itens = processar_runas(tempo_atual, 'dano_campeao')
                            logar_dano_runas(tempo_atual, delta_aac, delta_aac_itens)
                    elif passo == 1:
                        if e_cd.disponivel and pode_pagar(e_custo):
                            dano_e = aplicar_dano_e(tempo_atual)
                            e_cd.usar(tempo_atual)
                            estado['energy'] -= e_custo
                            w_cd.tempo_ultimo_uso -= E_REDUZ_CD_W
                            log.append(f"[{tempo_atual:6.2f}s] E usado (mini)   | Dano: {dano_e:6.0f} | Energy: {estado['energy']:.0f}")
                            mini_combo_passo = 2
                            usou_algo = True
                            delta_ec, _, delta_ec_itens = processar_runas(tempo_atual, 'dano_campeao')
                            logar_dano_runas(tempo_atual, delta_ec, delta_ec_itens)
                    elif passo == 2:
                        if w_cd.disponivel and pode_pagar(w_custo):
                            w_cd.usar(tempo_atual)
                            estado['energy'] -= w_custo
                            estado['sombras'].append({'tipo': 'W', 'expira_em': tempo_atual + W_DELAY + W_SOMBRA_DURACAO})
                            log.append(f"[{tempo_atual:6.2f}s] W usado (mini)   | Energy: {estado['energy']:.0f}")
                            tempo_atual += W_DELAY
                            mini_combo_passo = 3
                            usou_algo = True
                    elif passo == 3:
                        if q_cd.disponivel and pode_pagar(q_custo):
                            dano_q, mult = aplicar_dano_q(tempo_atual)
                            q_cd.usar(tempo_atual)
                            estado['energy'] -= q_custo
                            estado['energy'] = min(ENERGIA_MAX, estado['energy'] + q_restaura)
                            log.append(f"[{tempo_atual:6.2f}s] Q usado ({mult}x) (mini) | Dano: {dano_q:6.0f} | Energy: {estado['energy']:.0f}")
                            tempo_atual += 0.25
                            mini_combo_passo = 4
                            usou_algo = True
                            delta_qc, _, delta_qc_itens = processar_runas(tempo_atual, 'dano_campeao')
                            logar_dano_runas(tempo_atual, delta_qc, delta_qc_itens)
                    elif passo == 4:
                        if sombra_w_ativa(tempo_atual):
                            log.append(f"[{tempo_atual:6.2f}s] W SWAP (mini)    | Reposicionou")
                        else:
                            log.append(f"[{tempo_atual:6.2f}s] W SWAP falhou (sombra expirou)")
                        mini_combo_ativo = False
                        mini_combo_passo = 0
                        usou_algo = True

            if not usou_algo:
                tempo_atual += 0.01

        dano_runas = estado_runas.get_dano_extra() if estado_runas else 0
        dano_total_final = dano_acumulado + dano_runas

        # Lifesteal / Omnivamp
        lifesteal = stats.get('lifesteal', 0)
        cura_lifesteal = dano_aa_fisico_total * lifesteal

        omnivamp = stats.get('omnivamp', 0)
        omnivamp_riftmaker = 0.0
        if estado_runas and estado_runas.riftmaker_stacks >= 4:
            omnivamp_riftmaker = 0.10 if self.campeao.is_melee() else 0.06
        cura_omnivamp = dano_total_final * (omnivamp + omnivamp_riftmaker)

        # Curas de item (fim de combate)
        cura_itens = estado_runas.cura_itens_acumulada if estado_runas else 0.0
        curas_item_fim = self._processar_curas_fim_combate(itens, stats)
        cura_itens += curas_item_fim['cura']

        # Spirit Visage / Immortal Path
        tem_visage = any(item.name == "Spirit Visage" for item in itens)
        tem_immortal = any(item.name == "Immortal Path" for item in itens)
        mult_visage = 1.25 if (tem_visage or tem_immortal) else 1.0

        # Zed não tem cura do kit
        cura_total = (cura_lifesteal + cura_omnivamp + cura_itens) * mult_visage

        # Escudos
        escudos = self._processar_shields_fim_combate(itens, stats)
        escudo_geral = escudos['escudo_geral']
        escudo_magico = escudos['escudo_magico']

        escudo_geral *= mult_visage
        escudo_magico *= mult_visage

        escudo_total = escudo_geral + escudo_magico

        if estado_runas:
            estado_runas.escudo_geral_acumulado = escudo_geral
            estado_runas.escudo_magico_acumulado = escudo_magico
            estado_runas.escudo_acumulado = escudo_total

        return {
            'dano_total': dano_total_final,
            'dps_final': dano_total_final / max(tempo_janela, 1),
            'dano_itens': dano_itens_total,
            'cura_total': cura_total,
            'cura_lifesteal': cura_lifesteal,
            'cura_omnivamp': cura_omnivamp,
            'cura_itens': cura_itens,
            'escudo_total': escudo_total,
            'escudo_geral': escudo_geral,
            'escudo_magico': escudo_magico,
            'liandry_stacks': estado_runas.liandry_stacks if estado_runas else 0,
            'riftmaker_stacks': estado_runas.riftmaker_stacks if estado_runas else 0,
            'dano_em_3s': dano_em_3s,
            'dano_em_10s': dano_em_10s,
            'dano_por_runa': estado_runas.dano_por_runa if estado_runas else {},
            'log': log,
        }
    
    def _simular_tk(self, tempo_janela, stats, hab, armor_alvo=80, mr_alvo=50, hp_alvo=2000, estado_runas=None, itens=None):
        itens = itens or []
        WINDUP_PCT = 0.25016
        AA_INTERVAL = 1 / stats['attack_speed']
        AA_WINDUP = AA_INTERVAL * WINDUP_PCT

        W_CHANNEL = 1.35
        W_DELAY = 0.15
        W_LOCKOUT = 0.65
        W_TOTAL = W_CHANNEL + W_DELAY + W_LOCKOUT

        R_DURACAO = 3.0
        R_Q_GUSPIDA = 2.99
        R_CAST_TIME = 0.25

        PASSIVA_MAX_STACKS = 3
        PASSIVA_DURACAO = 5.0
        HP_INICIAL_PCT = 0.70

        q_level = self.skill_levels.get('Q', 1)
        w_level = self.skill_levels.get('W', 1)
        e_level = self.skill_levels.get('E', 1)
        r_level = self.skill_levels.get('R', 1)

        w_data = hab.dados['W']['levels'][w_level]
        w_refund = w_data.get('refund_cd', 0.45)

        estado = {
            'hp_atual': stats['hp'] * HP_INICIAL_PCT,
            'stacks': 0,
            'stack_timers': [],
            'r_ativo': False,
            'r_inicio': -1,
            'r_q_usado': False,
            'ultimo_aa': -999,
        }

        q_cd = SkillCD('Q', self._get_cd_base(hab, 'Q'), 0.25)
        w_cd = SkillCD('W', self._get_cd_base(hab, 'W'), 0.0)
        e_cd = SkillCD('E', self._get_cd_base(hab, 'E'), 0.25)
        r_cd = SkillCD('R', self._get_cd_base(hab, 'R'), R_CAST_TIME, is_ultimate=True)

        combo = ['Q', 'W', 'AA', 'AA', 'R', 'Q_GUSPIDA']
        indice_combo = 0
        combo_ativo = True

        tempo_atual = 0.0
        dano_acumulado = 0
        dano_itens_total = 0
        dano_aa_fisico_total = 0.0
        dano_q_total = 0
        dano_w_total = 0
        dano_aa_total = 0
        dano_r_total = 0
        hp_atual_alvo = hp_alvo
        log = []
        marcos = {3.0: False, 10.0: False}
        dano_em_3s = None
        dano_em_10s = None
        pos_combo_aa_dado = False

        self._heartsteel_usado = False
        self._dmp_primeiro_hit_usado = False

        def processar_runas(t, tipo_evento, atinge_alvo=False, is_ultimate=False):
            if not estado_runas:
                return 0.0, {'dano_bonus': 0.0, 'as_bonus': 0.0, 'ad_bonus': 0.0, 'ap_bonus': 0.0}, 0.0
            estado_runas.hp_atual_alvo = hp_atual_alvo

            tem_dano = tipo_evento in ('aa', 'habilidade', 'dano_campeao')
            estado_runas._atualizar_stacks_combate(t, tem_dano=tem_dano, itens=itens)

            antes = estado_runas.get_dano_extra()
            estado_runas.processar(t, tipo_evento, atinge_alvo=atinge_alvo, itens=itens)
            depois = estado_runas.get_dano_extra()
            delta_runas = depois - antes

            estado_runas.is_ultimate_contexto = is_ultimate

            deltas_itens = estado_runas.processar_passivas_itens(itens, t, tipo_evento)
            delta_itens = deltas_itens['dano']

            return delta_runas, estado_runas.get_modificadores(), delta_itens

        def logar_dano_runas(t, delta_runas, delta_itens=0.0):
            if delta_runas > 0:
                log.append(f"[{t:6.2f}s] 🔮 RUNAS: +{delta_runas:.0f} dano")
            if delta_itens > 0:
                log.append(f"[{t:6.2f}s] ⚔️ ITENS: +{delta_itens:.0f} dano")

        def stats_efetivos_agora():
            if estado_runas:
                s_ef, mods = estado_runas.get_stats_efetivos(stats)
                s_ef['attack_speed'] *= (1 + estado_runas.get_as_bonus())  # Flurry
                if estado_runas.hexplate_ativo:
                    s_ef['attack_speed'] *= (1 + (0.50 if self.campeao.is_melee() else 0.25))
                if estado_runas.fiendhunter_ataques_restantes > 0:
                    s_ef['attack_speed'] *= 1.50
            else:
                s_ef = dict(stats)
                mods = {'dano_bonus': 0.0, 'as_bonus': 0.0, 'ad_bonus': 0.0, 'ap_bonus': 0.0}

            return s_ef, mods

        def criar_hab_efetiva():
            s_ef, _ = stats_efetivos_agora()
            blackfire_bonus = estado_runas.blackfire_ap_bonus if estado_runas else 0.0
            return CampeaoHabilidades(
                nome=self.campeao.name,
                ad_total=s_ef.get('ad', 0),
                ad_bonus=s_ef.get('ad', 0) - self.stats_base['ad'],
                ap_total=s_ef.get('ap', 0) * (1 + blackfire_bonus),
                bonus_hp=s_ef.get('hp', 0) - self.stats_base['hp'],
                attack_speed=s_ef.get('attack_speed', 0),
                nivel=self.nivel,
                classe=self._detectar_classe(),
                lethality=s_ef.get('lethality', 0),
                percent_armor_pen=s_ef.get('percent_armor_pen', 0),
                magic_pen_flat=s_ef.get('magic_pen_flat', 0),
                percent_magic_pen=s_ef.get('percent_magic_pen', 0),
                ability_haste=s_ef.get('ability_haste', 0),
                ultimate_haste=s_ef.get('ultimate_haste', 0),
            )

        def armor_efetivo_agora():
            if estado_runas:
                return estado_runas.armor_alvo_efetivo
            return armor_alvo

        def calcular_dano_q():
            hab_ef = criar_hab_efetiva()
            return hab_ef.dano_habilidade('Q', q_level, armor_efetivo_agora(), mr_alvo)

        def calcular_dano_w():
            hab_ef = criar_hab_efetiva()
            return hab_ef.dano_habilidade('W', w_level, armor_efetivo_agora(), mr_alvo)

        def calcular_dano_aa():
            s_ef, _ = stats_efetivos_agora()
            dano_aa = self.dano_auto_ataque(s_ef, armor_efetivo_agora(), estado_runas=estado_runas)
            hab_ef = criar_hab_efetiva()
            dano_passiva = hab_ef.dano_passiva_tk(mr_alvo)
            return dano_aa + dano_passiva

        def calcular_dano_regurgitate():
            hab_ef = criar_hab_efetiva()
            return hab_ef.dano_regurgitate_tk(r_level, hp_alvo, mr_alvo)

        def aplicar_stack(t):
            if estado['stacks'] < PASSIVA_MAX_STACKS:
                estado['stacks'] += 1
            estado['stack_timers'].append(t + PASSIVA_DURACAO)
            if len(estado['stack_timers']) > PASSIVA_MAX_STACKS:
                estado['stack_timers'] = estado['stack_timers'][-PASSIVA_MAX_STACKS:]

        def consumir_stacks():
            estado['stacks'] = 0
            estado['stack_timers'] = []

        def expirar_stacks(t):
            while estado['stacks'] > 0 and estado['stack_timers']:
                if t >= estado['stack_timers'][0]:
                    estado['stack_timers'].pop(0)
                    estado['stacks'] -= 1
                else:
                    break

        def curar_q():
            hab_ef = criar_hab_efetiva()
            missing_hp = stats['hp'] - estado['hp_atual']
            cura = hab_ef.cura_q_tk(q_level, missing_hp)
            estado['hp_atual'] = min(stats['hp'], estado['hp_atual'] + cura)
            return cura
        while tempo_atual < tempo_janela:
            mults_geral_agora = estado_runas.get_multiplicador_geral(itens) if estado_runas else 0.0

            expirar_stacks(tempo_atual)

            basic_ah = stats.get('basic_ability_haste', 0)
            navori_red = estado_runas.navori_cd_reducao if estado_runas else 0.0
            q_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            w_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            e_cd.atualizar(tempo_atual, stats['ability_haste'], 0, basic_ah, navori_red)
            r_cd.atualizar(tempo_atual, stats['ability_haste'], stats['ultimate_haste'])

            if estado_runas:
                estado_runas.hp_atual_alvo = hp_atual_alvo
                estado_runas._atualizar_stacks_combate(tempo_atual, tem_dano=False, itens=itens)
                antes_t = estado_runas.get_dano_extra()
                estado_runas.processar(tempo_atual, 'tempo')
                delta_t = estado_runas.get_dano_extra() - antes_t
                logar_dano_runas(tempo_atual, delta_t)

                deltas_itens_tempo = estado_runas.processar_passivas_itens(itens, tempo_atual, 'tempo')
                if deltas_itens_tempo['dano'] > 0:
                    dano_acumulado += deltas_itens_tempo['dano']
                    dano_itens_total += deltas_itens_tempo['dano']

            if estado['r_ativo']:
                tempo_no_r = tempo_atual - estado['r_inicio']
                if tempo_no_r >= R_DURACAO:
                    estado['r_ativo'] = False
                    delta_reg, mods_reg, delta_reg_itens = processar_runas(tempo_atual, 'habilidade', is_ultimate=True)
                    dano_reg = calcular_dano_regurgitate()
                    dano_reg *= (1 + mods_reg['dano_bonus'])
                    dano_reg *= (1 + mults_geral_agora)
                    dano_acumulado += dano_reg + delta_reg_itens
                    dano_itens_total += delta_reg_itens
                    dano_r_total += dano_reg
                    hp_atual_alvo -= dano_reg
                    log.append(
                        f"[{tempo_atual:6.2f}s] R (Regurgitate)  | "
                        f"Dano: {dano_reg:6.0f}"
                    )
                    logar_dano_runas(tempo_atual, delta_reg, delta_reg_itens)
                    delta_rc, _, delta_rc_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_rc, delta_rc_itens)

            for marco in [3.0, 10.0]:
                if not marcos[marco] and tempo_atual >= marco:
                    marcos[marco] = True
                    dano_runas_ate_marco = estado_runas.get_dano_extra() if estado_runas else 0
                    if marco == 3.0:
                        dano_em_3s = dano_acumulado + dano_runas_ate_marco
                    else:
                        dano_em_10s = dano_acumulado + dano_runas_ate_marco
                    liandry_s = estado_runas.liandry_stacks if estado_runas else 0
                    rift_s = estado_runas.riftmaker_stacks if estado_runas else 0
                    log.append(
                        f"[{tempo_atual:6.2f}s] ═══ MARCADOR {marco:.0f}s ═══ "
                        f"Dano: {dano_acumulado + dano_runas_ate_marco:.0f} | "
                        f"Liandry: {liandry_s}/3 | Riftmaker: {rift_s}/4"
                    )

            usou_algo = False

            if combo_ativo and indice_combo < len(combo):
                acao = combo[indice_combo]

                if acao == 'Q' and q_cd.disponivel:
                    delta_q, mods_q, delta_q_itens = processar_runas(tempo_atual, 'habilidade')
                    dano_q = calcular_dano_q()
                    dano_q *= (1 + mods_q['dano_bonus'])
                    dano_q *= (1 + mults_geral_agora)
                    q_cd.usar(tempo_atual)
                    dano_acumulado += dano_q + delta_q_itens
                    dano_itens_total += delta_q_itens
                    dano_q_total += dano_q
                    hp_atual_alvo -= dano_q
                    cura = curar_q()
                    if estado['stacks'] >= PASSIVA_MAX_STACKS:
                        consumir_stacks()
                        log.append(
                            f"[{tempo_atual:6.2f}s] Q usado (STUN)   | "
                            f"Dano: {dano_q:6.0f} | Cura: {cura:5.0f} | "
                            f"Stacks: 0/3 (CONSUMIU 3)"
                        )
                        delta_cc, _, delta_cc_itens = processar_runas(tempo_atual, 'cc')
                        logar_dano_runas(tempo_atual, delta_cc, delta_cc_itens)
                    else:
                        aplicar_stack(tempo_atual)
                        log.append(
                            f"[{tempo_atual:6.2f}s] Q usado          | "
                            f"Dano: {dano_q:6.0f} | Cura: {cura:5.0f} | "
                            f"Stacks: {estado['stacks']}/3"
                        )
                    logar_dano_runas(tempo_atual, delta_q, delta_q_itens)
                    tempo_atual += 0.25
                    indice_combo += 1
                    usou_algo = True
                    delta_qc, _, delta_qc_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_qc, delta_qc_itens)

                elif acao == 'W' and w_cd.disponivel:
                    delta_w, mods_w, delta_w_itens = processar_runas(tempo_atual, 'habilidade')
                    dano_w = calcular_dano_w()
                    dano_w *= (1 + mods_w['dano_bonus'])
                    dano_w *= (1 + mults_geral_agora)
                    w_cd.usar(tempo_atual)
                    cd_efetivo = w_cd.cd_efetivo(stats['ability_haste'])
                    w_cd.tempo_ultimo_uso -= cd_efetivo * w_refund
                    dano_acumulado += dano_w + delta_w_itens
                    dano_itens_total += delta_w_itens
                    dano_w_total += dano_w
                    hp_atual_alvo -= dano_w
                    log.append(
                        f"[{tempo_atual:6.2f}s] W usado          | "
                        f"Dano: {dano_w:6.0f} | Refund: {w_refund*100:.0f}%"
                    )
                    logar_dano_runas(tempo_atual, delta_w, delta_w_itens)
                    tempo_atual += W_TOTAL
                    indice_combo += 1
                    usou_algo = True
                    delta_cc, _, delta_cc_itens = processar_runas(tempo_atual, 'cc')
                    logar_dano_runas(tempo_atual, delta_cc, delta_cc_itens)
                    delta_wc, _, delta_wc_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_wc, delta_wc_itens)

                elif acao == 'AA':
                    if tempo_atual - estado['ultimo_aa'] >= AA_INTERVAL:
                        delta_aa, mods_aa, delta_aa_itens = processar_runas(tempo_atual, 'aa')
                        dano_aa = calcular_dano_aa()
                        dano_aa *= (1 + mods_aa['dano_bonus'])
                        dano_aa *= (1 + mults_geral_agora)
                        dano_aa_fisico_total += dano_aa
                        dano_acumulado += dano_aa + delta_aa_itens
                        dano_itens_total += delta_aa_itens
                        dano_aa_total += dano_aa
                        hp_atual_alvo -= dano_aa
                        aplicar_stack(tempo_atual)
                        estado['ultimo_aa'] = tempo_atual
                        log.append(
                            f"[{tempo_atual:6.2f}s] AA              | "
                            f"Dano: {dano_aa:6.0f} | Stacks: {estado['stacks']}/3"
                        )
                        logar_dano_runas(tempo_atual, delta_aa, delta_aa_itens)
                        tempo_atual += AA_WINDUP
                        indice_combo += 1
                        usou_algo = True
                        delta_aac, _, delta_aac_itens = processar_runas(tempo_atual, 'dano_campeao')
                        logar_dano_runas(tempo_atual, delta_aac, delta_aac_itens)

                elif acao == 'R' and r_cd.disponivel:
                    delta_r, _, delta_r_itens = processar_runas(tempo_atual, 'habilidade_sem_dano', atinge_alvo=True, is_ultimate=True)
                    dano_acumulado += delta_r_itens
                    dano_itens_total += delta_r_itens
                    r_cd.usar(tempo_atual)
                    estado['r_ativo'] = True
                    estado['r_inicio'] = tempo_atual + R_CAST_TIME
                    estado['r_q_usado'] = False
                    consumir_stacks()

                    # Hexplate: ativa Overdrive
                    if any(item.name == "Experimental Hexplate" for item in itens):
                        if estado_runas:
                            estado_runas.hexplate_ativo = True
                            estado_runas.hexplate_timer = tempo_atual + 8.0
                            estado_runas.hexplate_cd_restante = 30.0

                    # Fiendhunter: ativa Opening Barrage
                    if any(item.name == "Fiendhunter Bolts" for item in itens):
                        if estado_runas:
                            estado_runas.fiendhunter_ataques_restantes = 3
                            estado_runas.fiendhunter_timer = tempo_atual + 8.0
                            estado_runas.fiendhunter_cd_restante = 45.0

                    log.append(
                        f"[{tempo_atual:6.2f}s] R (Devour)       | "
                        f"Cast {R_CAST_TIME}s | Engole por 3s | "
                        f"Stacks: 0/3 (CONSUMIU 3)"
                    )
                    logar_dano_runas(tempo_atual, delta_r, delta_r_itens)
                    tempo_atual += R_CAST_TIME
                    indice_combo += 1
                    usou_algo = True
                    delta_cc, _, delta_cc_itens = processar_runas(tempo_atual, 'cc')
                    logar_dano_runas(tempo_atual, delta_cc, delta_cc_itens)
                    delta_rc, _, delta_rc_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_rc, delta_rc_itens)

                elif acao == 'Q_GUSPIDA':
                    if estado['r_ativo'] and (tempo_atual - estado['r_inicio']) >= R_Q_GUSPIDA:
                        delta_q, mods_q, delta_q_itens = processar_runas(tempo_atual, 'habilidade')
                        dano_q = calcular_dano_q()
                        dano_q *= (1 + mods_q['dano_bonus'])
                        dano_q *= (1 + mults_geral_agora)
                        q_cd.usar(tempo_atual)
                        dano_acumulado += dano_q + delta_q_itens
                        dano_itens_total += delta_q_itens
                        dano_q_total += dano_q
                        hp_atual_alvo -= dano_q
                        log.append(
                            f"[{tempo_atual:6.2f}s] Q (guspida)     | "
                            f"Dano: {dano_q:6.0f} | (consome CD)"
                        )
                        logar_dano_runas(tempo_atual, delta_q, delta_q_itens)
                        indice_combo += 1
                        usou_algo = True
                        delta_qc, _, delta_qc_itens = processar_runas(tempo_atual, 'dano_campeao')
                        logar_dano_runas(tempo_atual, delta_qc, delta_qc_itens)
                    elif not estado['r_ativo']:
                        indice_combo += 1
                        usou_algo = True

                if indice_combo >= len(combo):
                    combo_ativo = False
                    log.append(f"[{tempo_atual:6.2f}s] 🎯 COMBO INICIAL TERMINADO")
                    pos_combo_aa_dado = False
            else:
                combo_ativo = False

                if q_cd.disponivel and not pos_combo_aa_dado:
                    if tempo_atual - estado['ultimo_aa'] >= AA_INTERVAL:
                        delta_aa, mods_aa, delta_aa_itens = processar_runas(tempo_atual, 'aa')
                        dano_aa = calcular_dano_aa()
                        dano_aa *= (1 + mods_aa['dano_bonus'])
                        dano_aa *= (1 + mults_geral_agora)
                        dano_aa_fisico_total += dano_aa
                        dano_acumulado += dano_aa + delta_aa_itens
                        dano_itens_total += delta_aa_itens
                        dano_aa_total += dano_aa
                        hp_atual_alvo -= dano_aa
                        aplicar_stack(tempo_atual)
                        estado['ultimo_aa'] = tempo_atual
                        log.append(
                            f"[{tempo_atual:6.2f}s] AA (prep Q)      | "
                            f"Dano: {dano_aa:6.0f} | Stacks: {estado['stacks']}/3"
                        )
                        logar_dano_runas(tempo_atual, delta_aa, delta_aa_itens)
                        tempo_atual += AA_WINDUP
                        pos_combo_aa_dado = True
                        usou_algo = True
                        delta_aac, _, delta_aac_itens = processar_runas(tempo_atual, 'dano_campeao')
                        logar_dano_runas(tempo_atual, delta_aac, delta_aac_itens)

                elif q_cd.disponivel and pos_combo_aa_dado:
                    delta_q, mods_q, delta_q_itens = processar_runas(tempo_atual, 'habilidade')
                    dano_q = calcular_dano_q()
                    dano_q *= (1 + mods_q['dano_bonus'])
                    dano_q *= (1 + mults_geral_agora)
                    q_cd.usar(tempo_atual)
                    dano_acumulado += dano_q + delta_q_itens
                    dano_itens_total += delta_q_itens
                    dano_q_total += dano_q
                    hp_atual_alvo -= dano_q
                    cura = curar_q()
                    if estado['stacks'] >= PASSIVA_MAX_STACKS:
                        consumir_stacks()
                        log.append(
                            f"[{tempo_atual:6.2f}s] Q usado (STUN)   | "
                            f"Dano: {dano_q:6.0f} | Cura: {cura:5.0f} | "
                            f"Stacks: 0/3 (CONSUMIU 3)"
                        )
                        delta_cc, _, delta_cc_itens = processar_runas(tempo_atual, 'cc')
                        logar_dano_runas(tempo_atual, delta_cc, delta_cc_itens)
                    else:
                        aplicar_stack(tempo_atual)
                        log.append(
                            f"[{tempo_atual:6.2f}s] Q usado          | "
                            f"Dano: {dano_q:6.0f} | Cura: {cura:5.0f} | "
                            f"Stacks: {estado['stacks']}/3"
                        )
                    logar_dano_runas(tempo_atual, delta_q, delta_q_itens)
                    tempo_atual += 0.25
                    pos_combo_aa_dado = False
                    usou_algo = True
                    delta_qc, _, delta_qc_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_qc, delta_qc_itens)

                elif w_cd.disponivel:
                    delta_w, mods_w, delta_w_itens = processar_runas(tempo_atual, 'habilidade')
                    dano_w = calcular_dano_w()
                    dano_w *= (1 + mods_w['dano_bonus'])
                    dano_w *= (1 + mults_geral_agora)
                    w_cd.usar(tempo_atual)
                    cd_efetivo = w_cd.cd_efetivo(stats['ability_haste'])
                    w_cd.tempo_ultimo_uso -= cd_efetivo * w_refund
                    dano_acumulado += dano_w + delta_w_itens
                    dano_itens_total += delta_w_itens
                    dano_w_total += dano_w
                    hp_atual_alvo -= dano_w
                    log.append(
                        f"[{tempo_atual:6.2f}s] W usado          | Dano: {dano_w:6.0f}"
                    )
                    logar_dano_runas(tempo_atual, delta_w, delta_w_itens)
                    tempo_atual += W_TOTAL
                    usou_algo = True
                    delta_cc, _, delta_cc_itens = processar_runas(tempo_atual, 'cc')
                    logar_dano_runas(tempo_atual, delta_cc, delta_cc_itens)
                    delta_wc, _, delta_wc_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_wc, delta_wc_itens)

                elif tempo_atual - estado['ultimo_aa'] >= AA_INTERVAL:
                    delta_aa, mods_aa, delta_aa_itens = processar_runas(tempo_atual, 'aa')
                    dano_aa = calcular_dano_aa()
                    dano_aa *= (1 + mods_aa['dano_bonus'])
                    dano_aa *= (1 + mults_geral_agora)
                    dano_aa_fisico_total += dano_aa
                    dano_acumulado += dano_aa + delta_aa_itens
                    dano_itens_total += delta_aa_itens
                    dano_aa_total += dano_aa
                    hp_atual_alvo -= dano_aa
                    aplicar_stack(tempo_atual)
                    estado['ultimo_aa'] = tempo_atual
                    log.append(
                        f"[{tempo_atual:6.2f}s] AA              | "
                        f"Dano: {dano_aa:6.0f} | Stacks: {estado['stacks']}/3"
                    )
                    logar_dano_runas(tempo_atual, delta_aa, delta_aa_itens)
                    tempo_atual += AA_WINDUP
                    usou_algo = True
                    delta_aac, _, delta_aac_itens = processar_runas(tempo_atual, 'dano_campeao')
                    logar_dano_runas(tempo_atual, delta_aac, delta_aac_itens)

            if not usou_algo:
                tempo_atual += 0.01

        dano_runas = estado_runas.get_dano_extra() if estado_runas else 0
        dano_total_final = dano_acumulado + dano_runas

        # Lifesteal / Omnivamp
        lifesteal = stats.get('lifesteal', 0)
        cura_lifesteal = dano_aa_fisico_total * lifesteal

        omnivamp = stats.get('omnivamp', 0)
        omnivamp_riftmaker = 0.0
        if estado_runas and estado_runas.riftmaker_stacks >= 4:
            omnivamp_riftmaker = 0.10 if self.campeao.is_melee() else 0.06
        cura_omnivamp = dano_total_final * (omnivamp + omnivamp_riftmaker)

        # Curas de item (fim de combate)
        cura_itens = estado_runas.cura_itens_acumulada if estado_runas else 0.0
        curas_item_fim = self._processar_curas_fim_combate(itens, stats)
        cura_itens += curas_item_fim['cura']

        # Spirit Visage / Immortal Path
        tem_visage = any(item.name == "Spirit Visage" for item in itens)
        tem_immortal = any(item.name == "Immortal Path" for item in itens)
        mult_visage = 1.25 if (tem_visage or tem_immortal) else 1.0

        # Cura do Q do TK (baseada no missing HP)
        cura_q_total = 0.0
        if estado_runas:
            cura_q_total = estado['hp_atual'] - (stats['hp'] * HP_INICIAL_PCT)

        # TK não tem R que amplia cura
        cura_total = (cura_q_total + cura_lifesteal + cura_omnivamp + cura_itens) * mult_visage

        # Escudos
        escudos = self._processar_shields_fim_combate(itens, stats)
        escudo_geral = escudos['escudo_geral']
        escudo_magico = escudos['escudo_magico']

        escudo_geral *= mult_visage
        escudo_magico *= mult_visage

        escudo_total = escudo_geral + escudo_magico

        if estado_runas:
            estado_runas.escudo_geral_acumulado = escudo_geral
            estado_runas.escudo_magico_acumulado = escudo_magico
            estado_runas.escudo_acumulado = escudo_total

        return {
            'dano_total': dano_total_final,
            'dps_final': dano_total_final / max(tempo_janela, 1),
            'dano_itens': dano_itens_total,
            'dano_q': dano_q_total,
            'dano_w': dano_w_total,
            'dano_aa': dano_aa_total,
            'dano_r': dano_r_total,
            'cura_total': cura_total,
            'cura_q': cura_q_total,
            'cura_lifesteal': cura_lifesteal,
            'cura_omnivamp': cura_omnivamp,
            'cura_itens': cura_itens,
            'escudo_total': escudo_total,
            'escudo_geral': escudo_geral,
            'escudo_magico': escudo_magico,
            'liandry_stacks': estado_runas.liandry_stacks if estado_runas else 0,
            'riftmaker_stacks': estado_runas.riftmaker_stacks if estado_runas else 0,
            'dano_em_3s': dano_em_3s,
            'dano_em_10s': dano_em_10s,
            'dano_por_runa': estado_runas.dano_por_runa if estado_runas else {},
            'log': log,
        }