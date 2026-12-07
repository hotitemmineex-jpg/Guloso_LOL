# interface.py
# ============================================
# INTERFACE DO SIMULADOR DE DANO — LOL
# ============================================
# Padrão: defaults (nível 11, alvo 3000/100/70, ganhando, gold infinito, bota sim).
# Personalizada: tudo perguntado.
# ============================================

from champion import carregar_campeoes
from champions_data import CHAMPIONS_DATA
from calculadora_dano import CalculadoraDano, ORDENS_UP, get_skill_levels
from gerenciador_runas import encontrar_melhores_paginas, RUNAS_METADADOS
from otimizador_build import compilar_resultado
from item import ITEM_DATABASE_COMPLETO

CAMPEOES_TESTE = ['Aatrox', 'Ahri', 'Jinx', 'Zed', 'Tahm Kench']
ROTAS = ['top', 'mid', 'adc', 'jungle', 'suporte']
TIPOS_BUILD = ['dps', 'vida', 'gold', 'bruiser']

NIVEL_PADRAO = 11
ALVO_PADRAO = {'hp': 3000, 'armor': 100, 'mr': 70}


def main():
    """Menu inicial: padrão ou personalizada."""
    print("=" * 70)
    print("🎮 SIMULADOR DE DANO — LOL")
    print("=" * 70)
    print("\n📋 Tipo de interface:")
    print("  [1] Padrão (rápida, defaults)")
    print("  [2] Personalizada (controle total)")
    while True:
        escolha = input("\nEscolha (1 ou 2): ").strip()
        if escolha == '1':
            return interface_padrao()
        elif escolha == '2':
            return interface_personalizada()
        print("❌ Opção inválida.")


def perguntar_campeao():
    """Pergunta o campeão (dos 5)."""
    print("\n📋 Campeão:")
    for i, nome in enumerate(CAMPEOES_TESTE, 1):
        print(f"  [{i}] {nome}")
    while True:
        try:
            escolha = int(input("\nEscolha: ").strip())
            if 1 <= escolha <= len(CAMPEOES_TESTE):
                return CAMPEOES_TESTE[escolha - 1]
        except ValueError:
            pass
        print("❌ Inválido.")


def perguntar_rota():
    """Pergunta a rota."""
    print("\n📋 Rota:")
    for i, rota in enumerate(ROTAS, 1):
        print(f"  [{i}] {rota}")
    while True:
        try:
            escolha = int(input("\nEscolha: ").strip())
            if 1 <= escolha <= len(ROTAS):
                return ROTAS[escolha - 1]
        except ValueError:
            pass
        print("❌ Inválido.")


def perguntar_tipo_build():
    """Pergunta o tipo de build."""
    print("\n📋 Tipo de build:")
    for i, tipo in enumerate(TIPOS_BUILD, 1):
        print(f"  [{i}] {tipo}")
    while True:
        try:
            escolha = int(input("\nEscolha: ").strip())
            if 1 <= escolha <= len(TIPOS_BUILD):
                return TIPOS_BUILD[escolha - 1]
        except ValueError:
            pass
        print("❌ Inválido.")


def interface_padrao():
    """Interface padrão: campeão + rota + tipo de build (defaults pro resto)."""
    print("\n" + "=" * 70)
    print("🔍 INTERFACE PADRÃO")
    print("=" * 70)

    campeao_nome = perguntar_campeao()
    rota = perguntar_rota()
    tipo_build = perguntar_tipo_build()

    # Defaults
    nivel = NIVEL_PADRAO
    alvo = dict(ALVO_PADRAO)
    estado_jogo = 'ganhando'
    ouro = None  # infinito
    tem_bota = True
    item_obrigatorio = None
    foco = None  # melhor dos 3

    toggles = {
        'dark_seal_stacks': 10,
        'tear_stacks': 1,           # Tear evoluída
        'rod_of_ages_stacks': 10,
        'hubris_stacks': 30,        # 30 stacks (Hubris)
        'heartsteel_procs': 300,    # 300 procs (Heartsteel)
    }

    # Roda a simulação
    print("\n⏳ Rodando simulação...")
    campeao = carregar_campeoes(CHAMPIONS_DATA)[campeao_nome]
    resultado = compilar_resultado(
        campeao, tipo_build, estado_jogo, rota, nivel, ouro, alvo,
        tem_bota, item_obrigatorio, toggles=toggles
    )

    # Mostra o relatório
    mostrar_relatorio(campeao_nome, nivel, rota, alvo, resultado, tipo_build, foco)


def interface_personalizada():
    """Interface personalizada: tudo perguntado."""
    print("\n" + "=" * 70)
    print("🔍 INTERFACE PERSONALIZADA")
    print("=" * 70)

    campeao_nome = perguntar_campeao()
    rota = perguntar_rota()

    # Nível
    while True:
        try:
            nivel = int(input("\n📋 Nível (1-20): ").strip())
            if 1 <= nivel <= 20:
                break
        except ValueError:
            pass
        print("❌ Inválido.")

    # Alvo
    print("\n📋 Alvo:")
    while True:
        try:
            hp = int(input("  HP: ").strip())
            armor = int(input("  Armor: ").strip())
            mr = int(input("  MR: ").strip())
            if hp > 0 and armor >= 0 and mr >= 0:
                alvo = {'hp': hp, 'armor': armor, 'mr': mr}
                break
        except ValueError:
            pass
        print("❌ Inválido.")

    tipo_build = perguntar_tipo_build()

    # Estado de jogo
    print("\n📋 Estado de jogo:")
    print("  [1] Ganhando")
    print("  [2] Perdendo")
    while True:
        escolha = input("\nEscolha (1 ou 2): ").strip()
        if escolha in ('1', '2'):
            estado_jogo = 'ganhando' if escolha == '1' else 'perdendo'
            break
        print("❌ Inválido.")

    # Foco
    print("\n📋 Foco:")
    print("  [1] Burst (3s)")
    print("  [2] Médio (10s)")
    print("  [3] Sustentado (20s)")
    print("  [4] Melhor dos 3")
    while True:
        escolha = input("\nEscolha (1-4): ").strip()
        if escolha in ('1', '2', '3', '4'):
            foco = {'1': 3.0, '2': 10.0, '3': 20.0, '4': None}[escolha]
            break
        print("❌ Inválido.")

    # Gold
    print("\n📋 Gold:")
    print("  [1] Infinito")
    print("  [2] Valor fechado")
    while True:
        escolha = input("\nEscolha (1 ou 2): ").strip()
        if escolha == '1':
            ouro = None
            break
        elif escolha == '2':
            try:
                ouro = int(input("  Gold: ").strip())
                if ouro > 0:
                    break
            except ValueError:
                pass
        print("❌ Inválido.")

    # Item obrigatório
    print("\n📋 Item obrigatório (ou 'nao'):")
    while True:
        nome = input("  Item: ").strip()
        if nome.lower() == 'nao':
            item_obrigatorio = None
            break
        if nome in ITEM_DATABASE_COMPLETO:
            item_obrigatorio = ITEM_DATABASE_COMPLETO[nome]
            break
        print(f"❌ Item '{nome}' não encontrado.")

    # Bota
    print("\n📋 Tem bota?")
    print("  [1] Sim")
    print("  [2] Não")
    while True:
        escolha = input("\nEscolha (1 ou 2): ").strip()
        if escolha in ('1', '2'):
            tem_bota = (escolha == '1')
            break
        print("❌ Inválido.")

    toggles = {
        'dark_seal_stacks': 10,
        'tear_stacks': 1,
        'rod_of_ages_stacks': 10,
        'hubris_stacks': 30,
        'heartsteel_procs': 300,
    }

    # Roda a simulação
    print("\n⏳ Rodando simulação...")
    campeao = carregar_campeoes(CHAMPIONS_DATA)[campeao_nome]
    resultado = compilar_resultado(
        campeao, tipo_build, estado_jogo, rota, nivel, ouro, alvo,
        tem_bota, item_obrigatorio, toggles=toggles
    )

    # Mostra o relatório
    mostrar_relatorio(campeao_nome, nivel, rota, alvo, resultado, tipo_build, foco)


def mostrar_relatorio(campeao_nome, nivel, rota, alvo, resultado, tipo_build, foco=None):
    """Mostra o relatório detalhado."""
    print("\n" + "=" * 70)
    print(f"📊 RELATÓRIO — {campeao_nome.upper()} (Nível {nivel})")
    print(f"   Rota: {rota} | Alvo: {alvo['hp']} HP / {alvo['armor']} Armor / {alvo['mr']} MR")
    print(f"   Tipo de build: {tipo_build}")
    print("=" * 70)

    # Habilidades upadas
    sk = get_skill_levels(nivel, ORDENS_UP.get(campeao_nome, []))
    print(f"\n🔧 Habilidades: Q{sk['Q']} W{sk['W']} E{sk['E']} R{sk['R']}")

    builds = resultado.get('builds', [])
    if not builds:
        print("\n⚠️ Nenhuma build encontrada.")
        return

    for i, res in enumerate(builds, 1):
        runa = res['runa']
        build = res['build']
        av = res['avaliacao']

        print(f"\n--- BUILD #{i} ---")

        # Runas
        p = runa['pagina']
        ks = RUNAS_METADADOS.get(p.get('keystone'), {}).get('nome', '-')
        l1 = RUNAS_METADADOS.get(p.get('linha1'), {}).get('nome', '-')
        l2 = RUNAS_METADADOS.get(p.get('linha2'), {}).get('nome', '-')
        l3 = RUNAS_METADADOS.get(p.get('linha3'), {}).get('nome', '-')
        print(f"  Keystone: {ks}")
        print(f"  Primária: {l1} / {l2} / {l3}")
        print(f"  Secundária: {p.get('secundaria_arvore', '-')} ({p.get('sec_linha1', '-')} / {p.get('sec_linha2', '-')})")
        print(f"  Terciária: {p.get('shard1', '-')} / {p.get('shard2', '-')} / {p.get('shard3', '-')}")

        # Build (ordem de construção)
        print(f"\n  Build (ordem):")
        for j, item in enumerate(build, 1):
            print(f"    {j}. {item.name} ({item.custo}g)")

        # DPS
        dano_total = av.get('dano_total', 0)
        dano_3s = av.get('dano_em_3s', 0) or 0
        dano_10s = av.get('dano_em_10s', 0) or 0
        print(f"\n  DPS:")
        print(f"    Burst (3s):       {dano_3s / 3:.0f}" if dano_3s else "    Burst (3s):       0")
        print(f"    Médio (10s):      {dano_10s / 10:.0f}" if dano_10s else "    Médio (10s):      0")
        print(f"    Sustentado (20s): {dano_total / 20:.0f}" if dano_total else "    Sustentado (20s): 0")

        # Dano, cura, escudo, vida
        print(f"\n  Dano total:        {dano_total:.0f}")
        print(f"  Cura total:        {av.get('cura_total', 0):.1f}")
        print(f"  Escudo total:      {av.get('escudo_total', 0):.1f}")
        print(f"  Vida efetiva:      {av.get('vida_efetiva', 0):.0f}")
        print(f"  Eficiência gold:   {av.get('eficiencia_total', 0):.2f}")

        # Timeline da melhor build (build #1)
        if builds:
            res = builds[0]
            log = res['avaliacao'].get('log', [])
            if log:
                print("\n📋 TIMELINE (melhor build):")
                for linha in log[:1000]:
                    print(f"  {linha}")


if __name__ == "__main__":
    main()