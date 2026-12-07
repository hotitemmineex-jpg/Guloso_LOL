# ============================================
# comparador.py - GERENCIADOR DE BUILD (ATUALIZADO)
# ============================================

from item import *

class GerenciadorBuild:
    """
    Gerencia o inventário do jogador.
    Controla o que foi comprado, o que falta, e quanto custa.
    """
    
    def __init__(self):
        self.inventario = []           # Lista de objetos Item
        self.ouro_gasto = 0            # Total gasto
        self.keywords_usadas = set()   # Keywords já usadas (não pode repetir)
    
    def adicionar_item(self, item):
        """Adiciona item com verificação completa"""
        # 1. Verifica keywords
        for kw in item.keywords:
            if kw in self.keywords_usadas:
                print(f"❌ Bloqueado: keyword '{kw}' já em uso!")
                return False
        
        # 2. Verifica botas (só 1 par)
        if item.is_boots:
            for inv_item in self.inventario:
                if inv_item.is_boots:
                    print(f"❌ Bloqueado: já tem botas ({inv_item.name})!")
                    return False
        
        # 3. Adiciona
        self.inventario.append(item)
        self.ouro_gasto += item.custo
        for kw in item.keywords:
            self.keywords_usadas.add(kw)
        return True

    def remover_item(self, item):
        """Remove um item do inventário (vender ou completar)"""
        if item in self.inventario:
            self.inventario.remove(item)
            self.ouro_gasto -= item.custo
            
            # Recalcula keywords (pode ter removido a única ocorrência)
            self.keywords_usadas = set()
            for inv_item in self.inventario:
                for kw in inv_item.keywords:
                    self.keywords_usadas.add(kw)
    
    def tem_item(self, nome_item):
        """Verifica se um item específico está no inventário"""
        for item in self.inventario:
            if item.name == nome_item:
                return True
        return False
    
    def tem_componente(self, nome_componente):
        """Verifica se um componente está no inventário"""
        return self.tem_item(nome_componente)
    
    def tem_todos_componentes(self, item_final):
        """
        Verifica se tenho TODOS os componentes necessários para completar o item.
        """
        if not item_final.build_path:
            return False  # Não tem build path
        
        for comp_nome in item_final.build_path:
            if not self.tem_componente(comp_nome):
                return False
        return True
    
    def completar_item(self, item_final):
        """
        Transforma componentes em item completo.
        Remove os componentes do inventário e adiciona o item final.
        Keywords dos componentes são LIBERADAS!
        
        Exemplo: Serrated Dirk → completa Youmuu's
        - Remove Serrated Dirk (keyword 'dirk' some)
        - Adiciona Youmuu's Ghostblade
        - Pode comprar outro Dirk depois!
        """
        if not self.tem_todos_componentes(item_final):
            print(f"❌ Não tenho todos os componentes para {item_final.name}")
            return False
        
        # Remove componentes (e suas keywords!)
        for comp_nome in item_final.build_path:
            for item in self.inventario[:]:  # Cópia da lista
                if item.name == comp_nome:
                    self.remover_item(item)
                    break
        
        # Adiciona item final
        self.adicionar_item(item_final)
        print(f"✅ {item_final.name} completo!")
        return True
    
    def componentes_faltantes(self, item_final):
        """
        Retorna lista de nomes dos componentes que faltam para completar o item.
        """
        faltantes = []
        for comp_nome in item_final.build_path:
            if not self.tem_componente(comp_nome):
                faltantes.append(comp_nome)
        return faltantes
    
    def custo_para_completar(self, item_final):
        """
        Quanto de ouro falta para terminar o item.
        Soma o custo dos componentes faltantes.
        """
        total = 0
        for comp_nome in self.componentes_faltantes(item_final):
            if comp_nome in ITEM_DATABASE_COMPLETO:
                total += ITEM_DATABASE_COMPLETO[comp_nome].custo
        return total
    
    def posso_completar(self, item_final, ouro_disponivel):
        """Verifica se tenho ouro suficiente para completar o item"""
        return self.custo_para_completar(item_final) <= ouro_disponivel
    
    def item_ja_iniciado(self, item_final):
        """
        Verifica se já comprei pelo menos 1 componente deste item.
        """
        for comp_nome in item_final.build_path:
            if self.tem_componente(comp_nome):
                return True
        return False
    
    def itens_que_posso_completar(self, ouro_disponivel):
        """
        Retorna lista de itens que:
        1. Já tenho pelo menos 1 componente
        2. Não estão completos ainda
        3. Tenho ouro para completar
        4. Não conflitam com keywords
        """
        completaveis = []
        for item in ITEM_DATABASE_COMPLETO.values():
            # Pula se já tem o item completo
            if self.tem_item(item.name):
                continue
            
            # Precisa ter pelo menos 1 componente
            if not self.item_ja_iniciado(item):
                continue
            
            # Verifica ouro
            if not self.posso_completar(item, ouro_disponivel):
                continue
            
            # Verifica keywords (só conflita se o item final tem keyword já usada)
            conflita = False
            for kw in item.keywords:
                if kw in self.keywords_usadas:
                    conflita = True
                    break
            
            if not conflita:
                completaveis.append(item)
        
        return completaveis
    
    def itens_que_posso_comecar(self, ouro_disponivel):
        """
        Retorna lista de itens que posso começar (comprar 1º componente).
        """
        disponiveis = []
        
        for item in ITEM_DATABASE_COMPLETO.values():
            # Pula se já tem o item completo
            if self.tem_item(item.name):
                continue
            
            # Pula se já iniciou
            if self.item_ja_iniciado(item):
                continue
            
            # Pula se não tem build_path
            if not item.build_path:
                continue
            
            # Verifica keywords conflitantes
            conflita = False
            for kw in item.keywords:
                if kw in self.keywords_usadas:
                    conflita = True
                    break
            if conflita:
                continue
            
            # Verifica se o 1º componente cabe no ouro
            primeiro_comp = item.build_path[0]
            if primeiro_comp in ITEM_DATABASE_COMPLETO:
                if ITEM_DATABASE_COMPLETO[primeiro_comp].custo <= ouro_disponivel:
                    disponiveis.append(item)
        
        return disponiveis
    
    def resumo(self):
        """Mostra o inventário atual"""
        print(f"\n📦 INVENTÁRIO ({len(self.inventario)} itens, {self.ouro_gasto}g gastos):")
        for item in self.inventario:
            print(f"  - {item.name} ({item.custo}g)")
        if self.keywords_usadas:
            print(f"  Keywords usadas: {self.keywords_usadas}")
