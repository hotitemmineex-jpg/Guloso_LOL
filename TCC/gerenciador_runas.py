# ============================================
# gerenciador_runas.py - SISTEMA GULOSO DE RUNAS
# ============================================
# 
# Encontra as melhores páginas de runa para um campeão.
# 
# Estrutura:
# 1. Principal: keystone × 3 linhas (mesma árvore do keystone)
# 2. Secundária: 2 linhas de outra árvore (linhas diferentes)
# 3. Terciária: 3 shards (1 de cada linha)
# 
# Métrica: maior DPS entre 3s, 10s e 20s (pico)
# Retorno: 3 páginas (máx 2 por keystone) para campeões normais
#         Jinx: 3 páginas (Pow-Pow + Fishbones misturados, ordenados por pico)
# ============================================

from calculadora_dano import CalculadoraDano, EstadoRunas


# ============================================
# METADADOS DAS RUNAS (nome legível + árvore + linha)
# ============================================

RUNAS_METADADOS = {
    # --- PRECISÃO ---
    'pta': {'nome': 'Pressionar o Ataque', 'arvore': 'precisao', 'linha': 'keystone'},
    'ritmo_fatal': {'nome': 'Ritmo Fatal', 'arvore': 'precisao', 'linha': 'keystone'},
    'conquistador': {'nome': 'Conquistador', 'arvore': 'precisao', 'linha': 'keystone'},
    'agilidade_pes': {'nome': 'Agilidade nos Pés', 'arvore': 'precisao', 'linha': 'keystone'},
    'absorcao_vital': {'nome': 'Absorção Vital', 'arvore': 'precisao', 'linha': 1},
    'triunfo': {'nome': 'Triunfo', 'arvore': 'precisao', 'linha': 1},
    'presenca_espirito': {'nome': 'Presença de Espírito', 'arvore': 'precisao', 'linha': 1},
    'lenda_espontaneidade': {'nome': 'Lenda: Espontaneidade', 'arvore': 'precisao', 'linha': 2},
    'lenda_aceleracao': {'nome': 'Lenda: Aceleração', 'arvore': 'precisao', 'linha': 2},
    'lenda_linhagem': {'nome': 'Lenda: Linhagem', 'arvore': 'precisao', 'linha': 2},
    'golpe_misericordia': {'nome': 'Golpe de Misericórdia', 'arvore': 'precisao', 'linha': 3},
    'dilacerar': {'nome': 'Dilacerar', 'arvore': 'precisao', 'linha': 3},
    'ate_a_morte': {'nome': 'Até a Morte', 'arvore': 'precisao', 'linha': 3},
    
    # --- DOMINAÇÃO ---
    'eletrocutar': {'nome': 'Eletrocutar', 'arvore': 'dominacao', 'linha': 'keystone'},
    'colheita_sombria': {'nome': 'Colheita Sombria', 'arvore': 'dominacao', 'linha': 'keystone'},
    'chuva_laminas': {'nome': 'Chuva de Lâminas', 'arvore': 'dominacao', 'linha': 'keystone'},
    'golpe_desleal': {'nome': 'Golpe Desleal', 'arvore': 'dominacao', 'linha': 1},
    'gosto_sangue': {'nome': 'Gosto de Sangue', 'arvore': 'dominacao', 'linha': 1},
    'impacto_repentino': {'nome': 'Impacto Repentino', 'arvore': 'dominacao', 'linha': 1},
    'sexto_sentido': {'nome': 'Sexto Sentido', 'arvore': 'dominacao', 'linha': 2},
    'lembrancas_aterrorizantes': {'nome': 'Lembranças Aterrorizantes', 'arvore': 'dominacao', 'linha': 2},
    'sentinela_profunda': {'nome': 'Sentinela Profunda', 'arvore': 'dominacao', 'linha': 2},
    'cacador_tesouros': {'nome': 'Caçador de Tesouros', 'arvore': 'dominacao', 'linha': 3},
    'caca_incansavel': {'nome': 'Caça Incansável', 'arvore': 'dominacao', 'linha': 3},
    'caca_suprema': {'nome': 'Caça Suprema', 'arvore': 'dominacao', 'linha': 3},
    
    # --- FEITIÇARIA ---
    'aery': {'nome': 'Invocar Aery', 'arvore': 'feiticaria', 'linha': 'keystone'},
    'cometa_arcano': {'nome': 'Cometa Arcano', 'arvore': 'feiticaria', 'linha': 'keystone'},
    'avanco_da_tempestade': {'nome': 'Avanço da Tempestade', 'arvore': 'feiticaria', 'linha': 'keystone'},
    'toque_igneo': {'nome': 'Toque Ígneo', 'arvore': 'feiticaria', 'linha': 'keystone'},
    'axiom_arcanist': {'nome': 'Axiom Arcanist', 'arvore': 'feiticaria', 'linha': 1},
    'manaflow_band': {'nome': 'Manaflow Band', 'arvore': 'feiticaria', 'linha': 1},
    'manto_de_nimbus': {'nome': 'Manto de Nimbus', 'arvore': 'feiticaria', 'linha': 1},
    'transcendencia': {'nome': 'Transcendência', 'arvore': 'feiticaria', 'linha': 2},
    'celeridade': {'nome': 'Celeridade', 'arvore': 'feiticaria', 'linha': 2},
    'foco_absoluto': {'nome': 'Foco Absoluto', 'arvore': 'feiticaria', 'linha': 2},
    'chamuscar': {'nome': 'Chamuscar', 'arvore': 'feiticaria', 'linha': 3},
    'caminhar_aguas': {'nome': 'Caminhar sobre as Águas', 'arvore': 'feiticaria', 'linha': 3},
    'tempestade_crescente': {'nome': 'Tempestade Crescente', 'arvore': 'feiticaria', 'linha': 3},
    
    # --- DETERMINAÇÃO ---
    'aperto_mortos': {'nome': 'Aperto dos Mortos', 'arvore': 'determinacao', 'linha': 'keystone'},
    'pos_choque': {'nome': 'Pós-Choque', 'arvore': 'determinacao', 'linha': 'keystone'},
    'guardiao': {'nome': 'Guardião', 'arvore': 'determinacao', 'linha': 'keystone'},
    'demolir': {'nome': 'Demolir', 'arvore': 'determinacao', 'linha': 1},
    'fonte_vida': {'nome': 'Fonte da Vida', 'arvore': 'determinacao', 'linha': 1},
    'golpe_escudo': {'nome': 'Golpe de Escudo', 'arvore': 'determinacao', 'linha': 1},
    'condicionamento': {'nome': 'Condicionamento', 'arvore': 'determinacao', 'linha': 2},
    'ventos_revigorantes': {'nome': 'Ventos Revigorantes', 'arvore': 'determinacao', 'linha': 2},
    'osso_revestido': {'nome': 'Osso Revestido', 'arvore': 'determinacao', 'linha': 2},
    'crescimento': {'nome': 'Crescimento Excessivo', 'arvore': 'determinacao', 'linha': 3},
    'revitalizar': {'nome': 'Revitalizar', 'arvore': 'determinacao', 'linha': 3},
    'inabalavel': {'nome': 'Inabalável', 'arvore': 'determinacao', 'linha': 3},
    
    # --- INSPIRAÇÃO ---
    'primoramento_glacial': {'nome': 'Primoramento Glacial', 'arvore': 'inspiracao', 'linha': 'keystone'},
    'livro_feiticos_deslacrado': {'nome': 'Livro de Feitiços Deslacrado', 'arvore': 'inspiracao', 'linha': 'keystone'},
    'primeiro_ataque': {'nome': 'Primeiro Ataque', 'arvore': 'inspiracao', 'linha': 'keystone'},
    'flashtração_hextec': {'nome': 'Flashtração Hextec', 'arvore': 'inspiracao', 'linha': 1},
    'calcados_magicos': {'nome': 'Calçados Mágicos', 'arvore': 'inspiracao', 'linha': 1},
    'cashback': {'nome': 'Cashback', 'arvore': 'inspiracao', 'linha': 1},
    'tonico_triplo': {'nome': 'Tônico Triplo', 'arvore': 'inspiracao', 'linha': 2},
    'time_warp_tonico': {'nome': 'Time Warp Tônico', 'arvore': 'inspiracao', 'linha': 2},
    'entrega_biscoitos': {'nome': 'Entrega de Biscoitos', 'arvore': 'inspiracao', 'linha': 2},
    'perspicacia_cosmica': {'nome': 'Perspicácia Cósmica', 'arvore': 'inspiracao', 'linha': 3},
    'velocidade_aproximacao': {'nome': 'Velocidade de Aproximação', 'arvore': 'inspiracao', 'linha': 3},
    'quebra_galho': {'nome': 'Quebra-Galho', 'arvore': 'inspiracao', 'linha': 3},
}


# ============================================
# ESTRUTURA DAS ÁRVORES (keystones, linhas 1/2/3)
# ============================================

ARVORES = {
    'precisao': {
        'keystones': ['pta', 'ritmo_fatal', 'conquistador', 'agilidade_pes'],
        'linha1': ['absorcao_vital', 'triunfo', 'presenca_espirito'],
        'linha2': ['lenda_espontaneidade', 'lenda_aceleracao', 'lenda_linhagem'],
        'linha3': ['golpe_misericordia', 'dilacerar', 'ate_a_morte'],
    },
    'dominacao': {
        'keystones': ['eletrocutar', 'colheita_sombria', 'chuva_laminas'],
        'linha1': ['golpe_desleal', 'gosto_sangue', 'impacto_repentino'],
        'linha2': ['sexto_sentido', 'lembrancas_aterrorizantes', 'sentinela_profunda'],
        'linha3': ['cacador_tesouros', 'caca_incansavel', 'caca_suprema'],
    },
    'feiticaria': {
        'keystones': ['aery', 'cometa_arcano', 'avanco_da_tempestade', 'toque_igneo'],
        'linha1': ['axiom_arcanist', 'manaflow_band', 'manto_de_nimbus'],
        'linha2': ['transcendencia', 'celeridade', 'foco_absoluto'],
        'linha3': ['chamuscar', 'caminhar_aguas', 'tempestade_crescente'],
    },
    'determinacao': {
        'keystones': ['aperto_mortos', 'pos_choque', 'guardiao'],
        'linha1': ['demolir', 'fonte_vida', 'golpe_escudo'],
        'linha2': ['condicionamento', 'ventos_revigorantes', 'osso_revestido'],
        'linha3': ['crescimento', 'revitalizar', 'inabalavel'],
    },
    'inspiracao': {
        'keystones': ['primoramento_glacial', 'livro_feiticos_deslacrado', 'primeiro_ataque'],
        'linha1': ['flashtração_hextec', 'calcados_magicos', 'cashback'],
        'linha2': ['tonico_triplo', 'time_warp_tonico', 'entrega_biscoitos'],
        'linha3': ['perspicacia_cosmica', 'velocidade_aproximacao', 'quebra_galho'],
    },
}


# ============================================
# SHARDS (3 linhas × 3 opções)
# ============================================

SHARDS = {
    'shard1': ['as_10', 'adaptive_9', 'haste_8'],
    'shard2': ['adaptive_9', 'armor_6', 'mr_6'],
    'shard3': ['hp_65', 'tenacity_10', 'hp_escala'],
}


# ============================================
# GERENCIADOR DE RUNAS
# ============================================

class GerenciadorRunas:
    def __init__(self, campeao, nivel, itens, armor_alvo, mr_alvo, hp_alvo, toggles=None):
        self.campeao = campeao
        self.nivel = nivel
        self.itens = itens or []
        self.armor_alvo = armor_alvo
        self.mr_alvo = mr_alvo
        self.hp_alvo = hp_alvo
        self.toggles = toggles or {}
        self.tempo_janela = 20
    
    def _simular(self, pagina, cenario=None):
        """Roda 1 simulação e retorna as 3 métricas (dps_3s, dps_10s, dps_20s)."""
        toggles = dict(self.toggles)
        if cenario and self.campeao.name == 'Jinx':
            toggles['jinx_pos_combo'] = cenario
        
        calc = CalculadoraDano(self.campeao, nivel=self.nivel, toggles=toggles)
        resultado = calc.simular_linha_do_tempo(
            self.tempo_janela,
            self.itens,
            self.armor_alvo,
            self.mr_alvo,
            self.hp_alvo,
            pagina_runas=pagina,
        )
        
        dano_3s = resultado.get('dano_em_3s') or 0
        dano_10s = resultado.get('dano_em_10s') or 0
        dano_20s = resultado.get('dano_total', 0)
        
        return {
            'dps_3s': dano_3s / 3 if dano_3s else 0,
            'dps_10s': dano_10s / 10 if dano_10s else 0,
            'dps_20s': dano_20s / self.tempo_janela if self.tempo_janela else 0,
            'dano_3s': dano_3s,
            'dano_10s': dano_10s,
            'dano_20s': dano_20s,
        }
    
    def _melhor_cenario(self, metricas):
        """Retorna (nome_cenario, dps_pico) baseado no maior DPS."""
        cenarios = {
            'burst_3s': metricas['dps_3s'],
            'medio_10s': metricas['dps_10s'],
            'sustentado_20s': metricas['dps_20s'],
        }
        melhor = max(cenarios, key=cenarios.get)
        return melhor, cenarios[melhor]
    
    # ==========================================
    # ETAPA 1: PÁGINA PRINCIPAL
    # ==========================================
    
    def calcular_principal(self, cenario=None):
        """
        Testa todos os keystones × 3 linhas (mesma árvore do keystone).
        Retorna lista de (pagina, metricas, keystone) ordenada por pico.
        """
        resultados = []
        
        for arvore, config in ARVORES.items():
            keystones = config['keystones']
            linha1 = config['linha1']
            linha2 = config['linha2']
            linha3 = config['linha3']
            
            for keystone in keystones:
                for l1 in linha1:
                    for l2 in linha2:
                        linha3_iter = linha3 if linha3 else [None]
                        for l3 in linha3_iter:
                            pagina = {
                                'keystone': keystone,
                                'linha1': l1,
                                'linha2': l2,
                                'linha3': l3,
                            }
                            metricas = self._simular(pagina, cenario)
                            _, pico = self._melhor_cenario(metricas)
                            resultados.append((pagina, metricas, keystone, pico))
        
        resultados.sort(key=lambda x: x[3], reverse=True)
        return resultados
    
    # ==========================================
    # ETAPA 2: PÁGINA SECUNDÁRIA
    # ==========================================
    
    def calcular_secundaria(self, pagina_principal, cenario=None):
        """
        Testa 4 árvores × combinações de 2 linhas diferentes.
        Retorna lista de (pagina_completa, metricas) ordenada por pico.
        """
        arvore_principal = RUNAS_METADADOS[pagina_principal['keystone']]['arvore']
        resultados = []
        
        for arvore_sec, config in ARVORES.items():
            if arvore_sec == arvore_principal:
                continue
            
            linhas_disponiveis = []
            if config['linha1']:
                linhas_disponiveis.append(('linha1', config['linha1']))
            if config['linha2']:
                linhas_disponiveis.append(('linha2', config['linha2']))
            if config['linha3']:
                linhas_disponiveis.append(('linha3', config['linha3']))
            
            for i in range(len(linhas_disponiveis)):
                for j in range(i + 1, len(linhas_disponiveis)):
                    nome_linha_a, opcoes_a = linhas_disponiveis[i]
                    nome_linha_b, opcoes_b = linhas_disponiveis[j]
                    
                    for runa_a in opcoes_a:
                        for runa_b in opcoes_b:
                            pagina = dict(pagina_principal)
                            pagina['secundaria_arvore'] = arvore_sec
                            pagina['sec_linha1'] = runa_a
                            pagina['sec_linha2'] = runa_b
                            
                            metricas = self._simular(pagina, cenario)
                            _, pico = self._melhor_cenario(metricas)
                            resultados.append((pagina, metricas, pico))
        
        resultados.sort(key=lambda x: x[2], reverse=True)
        return resultados
    
    # ==========================================
    # ETAPA 3: PÁGINA TERCIÁRIA (SHARDS)
    # ==========================================
    
    def calcular_terciaria(self, pagina_com_secundaria, cenario=None):
        """
        Testa 3 × 3 × 3 = 27 combinações de shards.
        Retorna lista de (pagina_completa, metricas) ordenada por pico.
        """
        resultados = []
        
        for s1 in SHARDS['shard1']:
            for s2 in SHARDS['shard2']:
                for s3 in SHARDS['shard3']:
                    pagina = dict(pagina_com_secundaria)
                    pagina['shard1'] = s1
                    pagina['shard2'] = s2
                    pagina['shard3'] = s3
                    
                    metricas = self._simular(pagina, cenario)
                    _, pico = self._melhor_cenario(metricas)
                    resultados.append((pagina, metricas, pico))
        
        resultados.sort(key=lambda x: x[2], reverse=True)
        return resultados
    
    # ==========================================
    # FILTRO DE DIVERSIDADE
    # ==========================================
    
    def _filtrar_diversidade(self, resultados, max_por_keystone=1, limite=3):
        """
        Filtra resultados mantendo no máximo max_por_keystone por keystone.
        Com max_por_keystone=1, garante que cada keystone aparece no máximo 1x.
        """
        contagem = {}
        filtrados = []
        
        for item in resultados:
            pagina, metricas, keystone = item[0], item[1], item[2]
            if contagem.get(keystone, 0) >= max_por_keystone:
                continue
            contagem[keystone] = contagem.get(keystone, 0) + 1
            filtrados.append(item)
            if len(filtrados) >= limite:
                break
        
        return filtrados
    
    # ==========================================
    # RETORNO: 3 MELHORES (com melhor cenário)
    # ==========================================
    
    def retornar_3_opcoes(self, cenario=None):
        """
        Guloso:
        1. Testa principal → top 3 (diversidade: máx 1 por keystone)
        2. Pra cada uma, testa secundária → melhor
        3. Pra cada uma, testa terciária → melhor
        4. Retorna lista de 3 dicts
        """
        # Etapa 1: principal
        principais = self.calcular_principal(cenario)
        top3_principal = self._filtrar_diversidade(principais, max_por_keystone=1, limite=3)
        
        # Etapa 2 + 3
        finais = []
        for pagina_p, metricas_p, keystone, _ in top3_principal:
            secundarias = self.calcular_secundaria(pagina_p, cenario)
            if not secundarias:
                continue
            melhor_sec, metricas_sec, _ = secundarias[0]
            
            terciarias = self.calcular_terciaria(melhor_sec, cenario)
            if not terciarias:
                continue
            melhor_final, metricas_final, pico_final = terciarias[0]
            
            melhor_cenario, dps_pico = self._melhor_cenario(metricas_final)
            
            finais.append({
                'pagina': melhor_final,
                'metricas': metricas_final,
                'keystone': keystone,
                'cenario': cenario,
                'melhor_cenario': melhor_cenario,
                'dps_pico': dps_pico,
            })
        
        finais.sort(key=lambda x: x['dps_pico'], reverse=True)
        return finais


# ============================================
# FUNÇÃO DE ENTRADA (para o simulador final)
# ============================================

def encontrar_melhores_paginas(campeao, nivel, itens, armor_alvo, mr_alvo, hp_alvo, toggles=None):
    """
    Encontra as melhores páginas de runa para um campeão.
    
    Retorna:
    - Campeões normais: lista de 3 dicts
    - Jinx: lista de 3 dicts (Pow-Pow + Fishbones JUNTOS, ordenados por pico)
    """
    gerenciador = GerenciadorRunas(
        campeao, nivel, itens, armor_alvo, mr_alvo, hp_alvo, toggles
    )
    
    if campeao.name == 'Jinx':
        resultados_powpow = gerenciador.retornar_3_opcoes(cenario='powpow')
        resultados_fishbones = gerenciador.retornar_3_opcoes(cenario='fishbones')
        
        todos = resultados_powpow + resultados_fishbones
        todos.sort(key=lambda x: x['dps_pico'], reverse=True)
        
        return todos[:3]
    else:
        return gerenciador.retornar_3_opcoes(cenario=None)


if __name__ == "__main__":
    from champion import carregar_campeoes
    from champions_data import CHAMPIONS_DATA
    
    campeoes = carregar_campeoes(CHAMPIONS_DATA)
    
    HP_ALVO = 3000
    ARMOR_ALVO = 0
    MR_ALVO = 0
    
    def nome_runa(chave):
        if chave is None:
            return '-'
        return RUNAS_METADADOS.get(chave, {}).get('nome', chave)
    
    def nome_cenario(chave):
        nomes = {
            'burst_3s': 'Burst (3s)',
            'medio_10s': 'Médio (10s)',
            'sustentado_20s': 'Sustentado (20s)',
        }
        return nomes.get(chave, chave)
    
    def imprimir_pagina_completa(res, i):
        p = res['pagina']
        m = res['metricas']
        print(f"\n  ┌─ #{i} — Melhor em: {nome_cenario(res['melhor_cenario'])} | Pico DPS: {res['dps_pico']:.1f}")
        if res.get('cenario'):
            print(f"  │  Arma: {res['cenario'].upper()}")
        print(f"  │  Métricas: 3s={m['dps_3s']:.1f} | 10s={m['dps_10s']:.1f} | 20s={m['dps_20s']:.1f}")
        print(f"  │  Keystone:  {nome_runa(p.get('keystone'))}")
        print(f"  │  Linha 1:   {nome_runa(p.get('linha1'))}")
        print(f"  │  Linha 2:   {nome_runa(p.get('linha2'))}")
        print(f"  │  Linha 3:   {nome_runa(p.get('linha3'))}")
        print(f"  │  Secundária: {p.get('secundaria_arvore', '-')}")
        print(f"  │    Sec 1:   {nome_runa(p.get('sec_linha1'))}")
        print(f"  │    Sec 2:   {nome_runa(p.get('sec_linha2'))}")
        print(f"  │  Shards:    {p.get('shard1', '-')} | {p.get('shard2', '-')} | {p.get('shard3', '-')}")
        print(f"  └─")
    
    campeoes_teste = ['Aatrox', 'Ahri', 'Jinx', 'Zed', 'Tahm Kench']
    
    for nome_camp in campeoes_teste:
        camp = campeoes[nome_camp]
        print("\n\n" + "=" * 80)
        print(f"🧪 TESTE — {nome_camp.upper()}")
        print("=" * 80)
        print(f"\n🎯 Alvo: {HP_ALVO} HP | {ARMOR_ALVO} Armor | {MR_ALVO} MR")
        print(f"⏳ Rodando...")
        
        toggles = {}
        if nome_camp == 'Jinx':
            toggles = {'jinx_passiva': 0}
        elif nome_camp == 'Ahri':
            toggles = {'ahri_takedowns': 0}
        
        resultados = encontrar_melhores_paginas(
            camp, nivel=11, itens=[],
            armor_alvo=ARMOR_ALVO, mr_alvo=MR_ALVO, hp_alvo=HP_ALVO,
            toggles=toggles,
        )
        
        print(f"\n  --- TOP 3 (por pico de DPS) ---")
        for i, res in enumerate(resultados, 1):
            imprimir_pagina_completa(res, i)
    
    print("\n\n" + "=" * 80)
    print("✅ Teste concluído!")
    print("=" * 80)