import eel
from models.mochila_model import MochilaModel

ULTIMO_RESULTADO = {}

class MochilaController:
    def __init__(self):
        self.model = MochilaModel()

    def processar_otimizacao(self, transporte, itens):
        capacidade_maxima = float(transporte.get('capacidade', 0) or 0)

        valor_total, itens_selecionados = self.model.resolver_knapsack(capacidade_maxima, itens)
        itens_rejeitados = [item for item in itens if item not in itens_selecionados]

        peso_utilizado = sum(
            float(item.get('peso', 0)) * int(item.get('quantidade', 1))
            for item in itens_selecionados
        )

        volume_utilizado = sum(
            float(item.get('comprimento', 0)) *
            float(item.get('largura', 0)) *
            float(item.get('altura', 0)) *
            int(item.get('quantidade', 1))
            for item in itens_selecionados
        )

        capacidade_volume = (
            float(transporte.get('comprimento', 0)) *
            float(transporte.get('largura', 0)) *
            float(transporte.get('altura', 0))
        )

        sucesso_banco = False
        if itens_selecionados:
            sucesso_banco = self.model.salvar_no_banco(transporte, itens_selecionados)

        resultado = {
            "sucesso": True,
            "salvo": sucesso_banco,
            "valor_total": float(valor_total),
            "peso_utilizado": f"{peso_utilizado:.2f} / {float(transporte.get('capacidade', 0) or 0):.2f} kg",
            "volume_utilizado": f"{volume_utilizado:.2f} / {capacidade_volume:.2f} m³",
            "itens_escolhidos": itens_selecionados,
            "itens_rejeitados": itens_rejeitados,
            "transporte": transporte
        }

        return resultado

# O decorator @eel.expose fica aqui na função global.
# É esta função que o seu script.js vai chamar assim: eel.otimizar_e_salvar(transporte, itens)
@eel.expose
def otimizar_e_salvar(transporte, itens):
    # Criamos a instância do controlador para rodar a lógica MVC
    controlador = MochilaController()
    return controlador.processar_otimizacao(transporte, itens)


@eel.expose
def definir_resultado_temporario(resultado):
    ULTIMO_RESULTADO.clear()
    if isinstance(resultado, dict):
        ULTIMO_RESULTADO.update(resultado)
        return True
    return False


@eel.expose
def obter_resultado_temporario():
    return ULTIMO_RESULTADO


@eel.expose
def obter_historico():
    controlador = MochilaController()
    return controlador.listar_historico()