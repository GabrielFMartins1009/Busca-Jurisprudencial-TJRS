# Resultado da avaliação cega

5 consultas, 59 decisões julgadas, 2 com dúvida do julgador.

## Precisão@5 estrita (só nota 2)

| Consulta | Semântico | Léxico | Híbrido |
|---|---|---|---|
| 1. negativação indevida por dívida já paga | 0.00 | 0.80 | 0.20 |
| 2. união estável e partilha de bens | 0.60 | 0.80 | 0.60 |
| 3. fiança locatícia e fiador | 0.80 | 0.80 | 0.80 |
| 4. erro médico em cirurgia | 0.40 | 0.60 | 0.80 |
| 5. plano de saúde negativa de cobertura | 0.60 | 1.00 | 1.00 |
| **Média** | **0.48** | **0.80** | **0.68** |

## Precisão@5 branda (notas 1 e 2)

| Consulta | Semântico | Léxico | Híbrido |
|---|---|---|---|
| 1. negativação indevida por dívida já paga | 0.00 | 1.00 | 0.40 |
| 2. união estável e partilha de bens | 1.00 | 1.00 | 1.00 |
| 3. fiança locatícia e fiador | 1.00 | 1.00 | 1.00 |
| 4. erro médico em cirurgia | 1.00 | 0.80 | 1.00 |
| 5. plano de saúde negativa de cobertura | 0.60 | 1.00 | 1.00 |
| **Média** | **0.72** | **0.96** | **0.88** |

## MRR (primeira decisão com nota 2)

| Consulta | Semântico | Léxico | Híbrido |
|---|---|---|---|
| 1. negativação indevida por dívida já paga | 0.00 | 0.50 | 0.25 |
| 2. união estável e partilha de bens | 1.00 | 1.00 | 1.00 |
| 3. fiança locatícia e fiador | 1.00 | 1.00 | 0.50 |
| 4. erro médico em cirurgia | 1.00 | 1.00 | 1.00 |
| 5. plano de saúde negativa de cobertura | 1.00 | 1.00 | 1.00 |
| **Média** | **0.80** | **0.90** | **0.75** |

## Consulta 1 (negativação): modos, refinamento repetido e consulta enriquecida à mão

| Sistema | P@5 estrita | P@5 branda | MRR |
|---|---|---|---|
| semantico | 0.00 | 0.00 | 0.00 |
| lexico | 0.80 | 1.00 | 0.50 |
| hibrido | 0.20 | 0.40 | 0.25 |
| enriquecida | 0.40 | 0.80 | 0.50 |
| refinada_1 | 0.60 | 0.60 | 1.00 |
| refinada_2 | 0.40 | 0.80 | 1.00 |
| refinada_3 | 0.40 | 0.80 | 0.33 |

Decisões em comum entre os top-5 (variabilidade do refinamento):

- refinada_1 ∩ refinada_2: 3
- refinada_1 ∩ refinada_3: 3
- refinada_2 ∩ refinada_3: 5
- refinada_1 ∩ hibrido (busca direta): 0; refinada_1 ∩ enriquecida: 2
- refinada_2 ∩ hibrido (busca direta): 0; refinada_2 ∩ enriquecida: 4
- refinada_3 ∩ hibrido (busca direta): 0; refinada_3 ∩ enriquecida: 4

## Sobreposição entre os top-5 dos modos (decisões iguais)

- Consulta 1: sem∩lex=0, sem∩hib=3, lex∩hib=2
- Consulta 2: sem∩lex=1, sem∩hib=2, lex∩hib=3
- Consulta 3: sem∩lex=0, sem∩hib=3, lex∩hib=2
- Consulta 4: sem∩lex=0, sem∩hib=2, lex∩hib=2
- Consulta 5: sem∩lex=1, sem∩hib=3, lex∩hib=2

## Decisões marcadas com dúvida

1.5, 1.6

## Comentários do julgador

- 1.5 (nota 2): não ficou comprovado que a negativação se deu por essa dívida
- 1.6 (nota 2): não ficou comprovado o pagamento
- 5.1 (nota 0): contrtato de suguro