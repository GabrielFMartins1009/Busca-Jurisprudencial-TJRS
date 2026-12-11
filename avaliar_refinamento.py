"""Repete o refinamento conversacional N vezes para uma mesma consulta, com respostas FIXAS,
e registra tudo (perguntas, respostas, consulta reformulada e os 5 primeiros resultados).

Serve para medir a variabilidade do refinamento (nao determinista) e alimentar a avaliacao
cega de comparar_modos.py. Usa a API paga (poucas chamadas, custo de centavos).
Nao altera o banco.

Uso: py -3.11 avaliar_refinamento.py
Saida: registro_refinamento.json

Observacao: reproduz o sistema como esta implementado. O segundo passo (reformulacao) recebe a
consulta e as duas respostas, mas NAO o texto das perguntas. As respostas sao fixas e podem nao
corresponder exatamente as perguntas geradas em cada execucao; isso faz parte do que se mede.
"""
import datetime
import json

import main  # carrega modelo, banco e cliente da API como a propria API

CONSULTA = "negativação indevida por dívida já paga"
RESPOSTA1 = "Sim, o cliente tem o comprovante de pagamento da dívida e o credor não o notificou antes de negativar."
RESPOSTA2 = "Quero embasar um pedido de danos morais, além da exclusão do nome do cadastro."
N = 3
MODELO = "claude-sonnet-4-6"
ARQUIVO = "registro_refinamento.json"

registros = []
for k in range(1, N + 1):
    perguntas = main.refinar(main.ConsultaRequest(consulta=CONSULTA))["perguntas"]
    saida = main.buscar_refinado(main.RefinamentoRequest(
        consulta=CONSULTA, resposta1=RESPOSTA1, resposta2=RESPOSTA2, top_k=5))
    registro = {
        "execucao": k,
        "data_hora": datetime.datetime.now().isoformat(timespec="seconds"),
        "modelo": MODELO,
        "consulta_original": CONSULTA,
        "perguntas": perguntas,
        "resposta1": RESPOSTA1,
        "resposta2": RESPOSTA2,
        "consulta_reformulada": saida["consulta_reformulada"],
        "processos": [r["numero_processo"] for r in saida["resultados"]],
    }
    registros.append(registro)
    print(f"\n--- Execucao {k} ---")
    for p in perguntas:
        print("  P:", p)
    print("  Reformulada:", registro["consulta_reformulada"])
    print("  Processos  :", ", ".join(registro["processos"]))

with open(ARQUIVO, "w", encoding="utf-8") as f:
    json.dump(registros, f, ensure_ascii=False, indent=1)
print(f"\nRegistro salvo em {ARQUIVO}")
