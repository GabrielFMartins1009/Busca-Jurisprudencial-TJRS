"""Avaliacao CEGA dos modos de busca (semantico, lexico e hibrido) e do refinamento.

Nao usa o modelo de linguagem aqui e nao altera o banco. O refinamento repetido e registrado
antes, por avaliar_refinamento.py (registro_refinamento.json).

Fluxo:
  1) py -3.11 avaliar_refinamento.py        (usa a API; gera registro_refinamento.json)
  2) py -3.11 comparar_modos.py gerar       -> julgar.md (decisoes embaralhadas, SEM o modo)
                                               e gabarito_modos.json (NAO abra antes de julgar)
  3) Em julgar.md, preencha "Nota do julgador:" com 0, 1 ou 2 em TODAS as decisoes
     (acrescente "?" depois da nota quando tiver duvida, ex.: "1 ?").
  4) py -3.11 comparar_modos.py calcular    -> resultado_modos.md

Escala (criterios definidos em 07/12/2026, ANTES de qualquer julgamento):
  2 = trata do ponto central da consulta (criterio de cada consulta);
  1 = trata de tema proximo, mas nao do ponto central;
  0 = qualquer outro caso.
Precisao@5 estrita conta so a nota 2; a branda conta notas 1 e 2.
"""
import json
import os
import random
import re
import sys

import main  # carrega o modelo e o banco como a API

TOP = 5
ARQ_MD, ARQ_GAB, ARQ_RES = "julgar.md", "gabarito_modos.json", "resultado_modos.md"
ARQ_REG = "registro_refinamento.json"

CONSULTAS = [
    {
        "texto": "negativação indevida por dívida já paga",
        "n2": "inscrição ou manutenção indevida em cadastro de inadimplentes porque a dívida já estava paga ou quitada.",
        "n1": "negativação indevida por outro motivo (dívida inexistente, prescrita, sem notificação prévia, fraude).",
    },
    {
        "texto": "união estável e partilha de bens",
        "n2": "reconhecimento ou dissolução de união estável com partilha dos bens adquiridos durante a convivência.",
        "n1": "união estável sem partilha (alimentos, direitos sucessórios do companheiro) ou partilha de bens em casamento ou divórcio.",
    },
    {
        "texto": "fiança locatícia e fiador",
        "n2": "responsabilidade do fiador em contrato de locação (exoneração, fiança após prorrogação do contrato, penhora de bem do fiador).",
        "n1": "locação sem discutir a fiança, ou fiança em contrato que não é de locação.",
    },
    {
        "texto": "erro médico em cirurgia",
        "n2": "responsabilidade civil de médico ou hospital por dano decorrente de cirurgia, com pedido de indenização.",
        "n1": "erro médico em atendimento não cirúrgico, ou cirurgia sem discussão de responsabilidade.",
    },
    {
        "texto": "plano de saúde negativa de cobertura",
        "n2": "recusa do plano de saúde em cobrir procedimento, exame, medicamento ou internação, discutindo a abusividade da negativa ou o dano moral.",
        "n1": "plano de saúde em outro tema (reajuste de mensalidade, carência, rescisão do contrato).",
    },
]

# Consulta enriquecida a mao com os MESMOS fatos das respostas fixas de avaliar_refinamento.py
# (sem uso do modelo de linguagem). Definida antes de qualquer julgamento.
ENRIQUECIDA = ("Negativação indevida de consumidor em cadastro de inadimplentes por dívida já paga, "
               "com comprovante de pagamento e sem notificação prévia do credor, "
               "com pedido de danos morais e exclusão do registro.")


def buscar_modos(cur, q):
    """Top-5 de cada modo para a consulta q, com a ementa COMPLETA de cada decisao."""
    sem = main.busca_semantica(cur, q, top_k=20)
    lex = main.busca_lexica(cur, q, top_k=20)
    ranking, meta = main.rrf(sem, lex)
    modos = {
        "semantico": [r[1] for r in sem[:TOP]],
        "lexico": [r[1] for r in lex[:TOP]],
        "hibrido": [meta[d][0] for d, _ in ranking[:TOP]],
    }
    docs = {}
    for r in list(sem[:TOP]) + list(lex[:TOP]):
        docs[r[1]] = (r[5], r[2])
    for d, _ in ranking[:TOP]:
        numero, ementa, _rel, _data, assunto, _url = meta[d]
        docs[numero] = (assunto, ementa)
    return modos, docs


def ementa_por_processo(cur, proc):
    cur.execute("SELECT nome_assunto_cnj, ementa_completa FROM decisoes WHERE numero_processo = ?", (proc,))
    row = cur.fetchone()
    return (row[0], row[1]) if row else ("", "(ementa nao encontrada no banco)")


def gerar():
    registro = []
    if os.path.exists(ARQ_REG):
        registro = json.load(open(ARQ_REG, encoding="utf-8"))
    else:
        print(f"AVISO: {ARQ_REG} nao encontrado; a parte do refinamento ficara de fora. "
              "Rode avaliar_refinamento.py antes de gerar a versao final.")
    conn = main.conectar_banco()
    cur = conn.cursor()
    md = [
        "# Julgamento cego\n",
        "Para CADA decisao, preencha a linha `Nota do julgador:` com 0, 1 ou 2, usando SOMENTE o criterio "
        "da consulta, e leia a ementa COMPLETA (nao julgue so pelo titulo). Se ficar em duvida, escolha a nota "
        "mais provavel e acrescente ? (exemplo: `Nota do julgador: 1 ?`).\n",
        "Escala: **2** = trata do ponto central da consulta; **1** = tema proximo, mas nao o ponto central; "
        "**0** = qualquer outro caso. Nao abra gabarito_modos.json antes de terminar.\n",
    ]
    gab = []
    for i, c in enumerate(CONSULTAS, 1):
        sistemas, docs = buscar_modos(cur, c["texto"])
        if i == 1:
            modos_e, docs_e = buscar_modos(cur, ENRIQUECIDA)
            sistemas["enriquecida"] = modos_e["hibrido"]
            for p in modos_e["hibrido"]:
                docs[p] = docs_e[p]
            for k, r in enumerate(registro, 1):
                procs = r["processos"][:TOP]
                sistemas[f"refinada_{k}"] = procs
                for p in procs:
                    if p not in docs:
                        docs[p] = ementa_por_processo(cur, p)
        chaves = sorted(docs)
        random.Random(2026 + i).shuffle(chaves)
        rotulos = {}
        md.append(f"\n## Consulta {i}: {c['texto']}\n")
        md.append(f"- **Nota 2:** {c['n2']}\n- **Nota 1:** {c['n1']}\n- **Nota 0:** qualquer outro caso.\n")
        for j, proc in enumerate(chaves, 1):
            rot = f"{i}.{j}"
            rotulos[rot] = proc
            assunto, ementa = docs[proc]
            md.append(f"\n### {rot}\n\nAssunto CNJ: {assunto}\n\nEmenta:\n\n{ementa}\n\nNota do julgador:\n")
        gab.append({"consulta": c["texto"], "rotulos": rotulos, "sistemas": sistemas})
    conn.close()
    open(ARQ_MD, "w", encoding="utf-8").write("\n".join(md))
    json.dump(gab, open(ARQ_GAB, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    total = sum(len(g["rotulos"]) for g in gab)
    print(f"Gerado {ARQ_MD} com {total} decisoes para julgar ({len(registro)} execucoes de refinamento incluidas).")


def ler_notas():
    texto = open(ARQ_MD, encoding="utf-8").read()
    partes = re.split(r"^### (\d+\.\d+)\s*$", texto, flags=re.M)
    notas, duvidas, comentarios = {}, [], {}
    for rot, corpo in zip(partes[1::2], partes[2::2]):
        # aceita comentario do julgador depois da nota (ex.: "2? nao ficou comprovado o pagamento")
        m = re.search(r"^Nota do julgador:[ \t]*([012])?[ \t]*(\?)?[ \t]*(.*)$", corpo, re.M)
        notas[rot] = int(m.group(1)) if (m and m.group(1)) else None
        if m and m.group(2):
            duvidas.append(rot)
        if m and m.group(3).strip():
            comentarios[rot] = m.group(3).strip()
    return notas, duvidas, comentarios


def metricas(ordem):
    """ordem = notas dos resultados na ordem do ranking do sistema."""
    p_est = sum(1 for n in ordem if n == 2) / TOP
    p_bra = sum(1 for n in ordem if n >= 1) / TOP
    rr = next((1 / (k + 1) for k, n in enumerate(ordem) if n == 2), 0.0)
    return p_est, p_bra, rr


def calcular():
    notas, duvidas, comentarios = ler_notas()
    gab = json.load(open(ARQ_GAB, encoding="utf-8"))
    faltam = [r for g in gab for r in g["rotulos"] if notas.get(r) is None]
    if faltam:
        print(f"Faltam {len(faltam)} julgamentos (ex.: {faltam[:5]}). Preencha todos e rode de novo.")
        return
    modos = ["semantico", "lexico", "hibrido"]
    res = {}  # (consulta_idx, sistema) -> (p_est, p_bra, rr)
    for i, g in enumerate(gab, 1):
        inv = {proc: rot for rot, proc in g["rotulos"].items()}
        for s, procs in g["sistemas"].items():
            res[(i, s)] = metricas([notas[inv[p]] for p in procs])

    def tabela(titulo, idx, fmt):
        linhas = [f"## {titulo}\n", "| Consulta | Semântico | Léxico | Híbrido |", "|---|---|---|---|"]
        for i, g in enumerate(gab, 1):
            linhas.append(f"| {i}. {g['consulta']} | " + " | ".join(fmt(res[(i, m)][idx]) for m in modos) + " |")
        medias = [sum(res[(i, m)][idx] for i in range(1, len(gab) + 1)) / len(gab) for m in modos]
        linhas.append("| **Média** | " + " | ".join(f"**{fmt(x)}**" for x in medias) + " |")
        return "\n".join(linhas)

    f2 = lambda x: f"{x:.2f}"
    saida = ["# Resultado da avaliação cega\n",
             f"{len(gab)} consultas, {sum(len(g['rotulos']) for g in gab)} decisões julgadas, "
             f"{len(duvidas)} com dúvida do julgador.\n",
             tabela("Precisão@5 estrita (só nota 2)", 0, f2), "",
             tabela("Precisão@5 branda (notas 1 e 2)", 1, f2), "",
             tabela("MRR (primeira decisão com nota 2)", 2, f2), ""]

    sis1 = list(gab[0]["sistemas"].keys())
    saida += ["## Consulta 1 (negativação): modos, refinamento repetido e consulta enriquecida à mão\n",
              "| Sistema | P@5 estrita | P@5 branda | MRR |", "|---|---|---|---|"]
    for s in sis1:
        a, b, c = res[(1, s)]
        saida.append(f"| {s} | {a:.2f} | {b:.2f} | {c:.2f} |")
    refs = [s for s in sis1 if s.startswith("refinada_")]
    if refs:
        saida += ["", "Decisões em comum entre os top-5 (variabilidade do refinamento):\n"]
        conj = {s: set(gab[0]["sistemas"][s]) for s in sis1}
        for a in range(len(refs)):
            for b in range(a + 1, len(refs)):
                saida.append(f"- {refs[a]} ∩ {refs[b]}: {len(conj[refs[a]] & conj[refs[b]])}")
        for r in refs:
            saida.append(f"- {r} ∩ hibrido (busca direta): {len(conj[r] & conj['hibrido'])}"
                         + (f"; {r} ∩ enriquecida: {len(conj[r] & conj['enriquecida'])}" if "enriquecida" in conj else ""))

    saida += ["", "## Sobreposição entre os top-5 dos modos (decisões iguais)\n"]
    for i, g in enumerate(gab, 1):
        m = {k: set(g["sistemas"][k]) for k in modos}
        saida.append(f"- Consulta {i}: sem∩lex={len(m['semantico'] & m['lexico'])}, "
                     f"sem∩hib={len(m['semantico'] & m['hibrido'])}, lex∩hib={len(m['lexico'] & m['hibrido'])}")
    if duvidas:
        saida += ["", "## Decisões marcadas com dúvida\n", ", ".join(duvidas)]
    if comentarios:
        saida += ["", "## Comentários do julgador\n"] + [f"- {r} (nota {notas[r]}): {c}" for r, c in comentarios.items()]
    texto = "\n".join(saida)
    print(texto)
    open(ARQ_RES, "w", encoding="utf-8").write(texto)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "gerar":
        gerar()
    elif modo == "calcular":
        calcular()
    else:
        print(__doc__)
