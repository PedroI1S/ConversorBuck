# Roteiro de montagem

O que vai em cada furo, como os terras se ligam e o que conferir antes de energizar. Os testes com o circuito ligado estão no [roteiro de bancada](roteiro_bancada.md).

**Situação (2026-12-02):** circuito inteiro montado na protoboard dupla, seguindo a imagem abaixo. Falta a [conferência antes de energizar](#conferência-antes-de-energizar).

## A protoboard

A disposição furo por furo (peças, fios de cobre nu e jumpers) está em [protoboard/protoboard.svg](protoboard/protoboard.svg). Ela é gerada por [protoboard/gera_protoboard.py](protoboard/gera_protoboard.py), que confere se cada pino caiu no nó certo, se nenhum furo tem duas pernas e se nada passa por baixo do indutor ou do Black Pill.

- **Placa S (esquerda), sinal:** Black Pill encaixado nas fileiras 1 a 20 (pinos nas colunas c e g, USB-C para fora da placa) e, abaixo, o CCS no LM324. Trilhos: terra de sinal e 3,3 V à esquerda; 5 V do USB e terra de sinal à direita.
- **Placa P (direita), potência:** L7805, acionamento, MOSFET e diodo, indutor atravessando o canal (fileiras 33 a 38) e saída. Trilhos: terra de potência e E à esquerda; 5 V do L7805 e terra de potência à direita. A fonte entra pelos bornes Va (+E) e GND (−E) do kit.
- **Fora da placa:** só o resistor de carga de 46,6 Ω / 10 W, porque esquenta.

| Nº na imagem | Bloco | Onde |
|---|---|---|
| 1 | L7805 e capacitores | P, fileiras 2–5 |
| 2 | 6N137, Q1, Q2 e gate | P, fileiras 8–22 |
| 3 | IRF9530, FCH20A20, 470 µF + 1 µF de entrada | P, fileiras 22–31 |
| 4 | Indutor, C de saída, carga, divisor | P, fileiras 33–47 |
| 5 | Black Pill | S, fileiras 1–20 |
| 6 | Offset 0,39 V (LM324 C) e saída para o PA1 | S, fileiras 23–43, lado esquerdo |
| 7 | Sallen-Key (LM324 B) | S, fileiras 29–38, lado direito |
| 8 | Subtrator (LM324 A) | S, fileiras 40–52, lado direito |
| 9 | Filtro RC do PA9 (só para o teste da referência) | S, fileiras 53–61, lado esquerdo |

### Peças que a bancada tira e põe

O circuito fica montado; para testar um bloco por vez basta tirar e pôr estes itens:

| Item | Onde | Para quê |
|---|---|---|
| Indutor | P: pinos em e33 e f33 | Sai no bloco 2 (no lugar dele entra um resistor de teste) e no bloco 4 (isola a saída) |
| Jumper do PA8 | S:a5 → P:a13 | Solto da ponta P:a13 nos blocos 2 e 3, quando o PWM vem do gerador |
| Jumpers da carga | P:i40 e P:i41 | Soltos no bloco 4, quando a fonte faz o papel de Vo |
| Jumper do ponto único | S: trilho direito, fileira 41 → P:c41 | Solto só no teste do shunt (3d) |
| Fio nu j41 → trilho | P: j41 até o trilho direito na fileira 41 | Trocado por um shunt de 1 Ω no teste 3d |
| Jumper roxo do Sallen-Key | S:h45 → S:f29 | Solto no teste em frequência (4b) |

## Terras e referências

São **dois terras**, com trilhos separados, que se encontram em **um único ponto**: o jumper azul "PONTO ÚNICO", na fileira 41 da placa P, onde está o negativo do C de saída.

```
            TERRA DE SINAL (GND do Black Pill)          TERRA DE POTÊNCIA (negativo da fonte E)
            ──────────────────────────────────          ───────────────────────────────────────
 Black Pill: GND, 3,3 V, 5 V (USB)                     Fonte E (−), 470 µF e 1 µF de entrada
 6N137: pino 3 (catodo do LED), R_PD 10 kΩ             L7805 (pino 2) e seus 10 µF + 100 nF
 LM324: pino 11; Rb do subtrator; C2 do Sallen-Key     6N137: pino 5 (+ 100 nF até o pino 8)
 Ry e Ri do offset; pino 12 (ampop D)                  Q1 e Q2: emissores e R_BE de 10 kΩ
 Filtro do PA9                                         FCH20A20: ânodos
                                                       C de saída (−) e carga (−)
                                                       Divisor: pé do R2 1 kΩ
                                                       Subtrator: entrada "terra de potência" (Ri)
                  │                                                │
                  └──────────── jumper PONTO ÚNICO ────────── negativo do C de saída (P, fileira 41)
```

| Tensão | Gerada por | Medida em relação a | Alimenta |
|---|---|---|---|
| E (18–30 V) | fonte de bancada | terra de potência | source do IRF9530, R_GS e zener, entrada do L7805 |
| 5 V do acionamento | L7805 | terra de potência | 6N137 (pinos 8 e 7), R_P e R_P2 |
| 5 V do Black Pill | USB | terra de sinal | LM324 (pino 4) |
| 3,3 V do Black Pill | regulador da placa | terra de sinal | offset do CCS (Rx); também é a referência do ADC |
| Vo | o Buck | terra de potência | carga e divisor |
| PA1 (v_ADC) | saída do CCS | terra de sinal | ADC |

Por que funciona assim:

- **O 6N137 atravessa a fronteira do PA8:** o LED fica no lado de sinal e a saída no lado de potência. Nenhum fio de comando liga um terra ao outro.
- **O subtrator atravessa a fronteira da medida:** ele recebe o ponto médio do divisor e o terra de potência por dois fios e entrega a diferença em relação ao terra de sinal. A queda nos fios de potência (até ~0,4 A, com picos no chaveamento) não entra na medida.
- **O ponto único:** os dois terras precisam estar no mesmo potencial em CC, senão o subtrator sai da faixa. Ligando só no negativo do C de saída, a corrente de potência não passa pelo fio do terra de sinal.

## Pinagens (conferir sempre no datasheet do fabricante da peça)

| Peça | Pinos |
|---|---|
| IRF9530 (TO-220, letras viradas para você, pernas para baixo) | 1 Gate, 2 Dreno (e a aba), 3 Source |
| FCH20A20 (TO-220, Schottky duplo, catodo comum) | 1 Ânodo, 2 Catodo (e a aba), 3 Ânodo |
| L7805 (TO-220, letras para você) | 1 Entrada, 2 GND, 3 Saída |
| BC547 (face plana para você, pernas para baixo) | C, B, E (esquerda → direita) |
| 6N137 (DIP-8) | 2 ânodo do LED, 3 catodo do LED, 5 GND, 6 saída, 7 enable, 8 VCC (1 e 4 sem ligação) |
| LM324 (DIP-14, montado com o chanfro para baixo) | 4 VCC, 11 GND; ampop A: 1 saída, 2 (−), 3 (+); B: 7 saída, 6 (−), 5 (+); C: 8 saída, 9 (−), 10 (+); D: 14 saída, 13 (−), 12 (+) |
| Zener 15 V | Faixa = catodo (vai no lado do E) |
| Black Pill F411 (USB-C para cima) | Esquerda, de cima para baixo: B12 … A8 (5ª), A9 (6ª) … 5V, G, 3V3. Direita: VB, C13, C14, C15, R, A0, A1 (7ª) … 3V3, G, 5V |
| Indutor | Pino 1 (e33) no nó de chaveamento, pino 2 (f33) na saída |

## Ligações por bloco

"+" quer dizer em série. Os furos exatos estão na imagem.

| Bloco | Ligações |
|---|---|
| 1. L7805 | Entrada em E, com 10 µF + 100 nF até o terra de potência. Saída com 10 µF + 100 nF até o terra de potência; a saída alimenta o trilho de 5 V da placa P |
| 2. Entrada do opto | PA8 → R_LED 180 Ω → pino 2 do 6N137. R_PD 10 kΩ do PA8 ao terra de sinal. Pino 3 no terra de sinal |
| 2. Saída do opto | Pinos 8 e 7 no 5 V do L7805; pino 5 no terra de potência; 100 nF entre 8 e 5. Pino 6: R_P 1 kΩ → 5 V e R_1 4,7 kΩ → base de Q1 |
| 2. Q1 e Q2 | Base de Q1: R_BE1 10 kΩ ao terra de potência. Coletor de Q1: R_P2 1 kΩ → 5 V e R_B 2,2 kΩ → base de Q2. Base de Q2: R_BE2 10 kΩ ao terra. Emissores no terra de potência. Coletor de Q2: R_C 1,2 kΩ → gate |
| 2. Gate | R_GS 1,5 kΩ do gate ao E; zener 15 V com catodo em E e ânodo no gate |
| 3. Chave e diodo | Source do IRF9530 em E; 470 µF / 50 V + 1 µF entre E e o terra de potência. Dreno (nó de chaveamento) no catodo do FCH20A20 (pino do meio) e no pino 1 do indutor. Ânodos (pinos 1 e 3) no terra de potência |
| 4. Saída | Pino 2 do indutor = Vo: 4,7 µF (+) e 1 µF até a fileira do terra de saída (41), que vai ao trilho de terra de potência. Carga de 46,6 Ω entre Vo e a fileira 41 |
| 4. Divisor | Vo → R1 = 10 kΩ + 1 kΩ → ponto médio → R2 = 1 kΩ → fileira 41 |
| 5. Black Pill | 5V (direita) → trilho de 5 V USB; G (os dois lados) → trilhos de terra de sinal; 3V3 (esquerda) → trilho de 3,3 V; A8 → jumper para a entrada do opto; A1 → jumper para o 100 Ω do CCS; A9 → jumper para o filtro do bloco 9 |
| 8. Subtrator (ampop A) | Ponto médio → Ra 100 kΩ → (+) pino 3; Rb 100 kΩ do pino 3 ao terra de sinal. Fileira 41 da placa P ("terra de potência") → Ri = 100 kΩ + 820 Ω + 82 Ω → (−) pino 2; Rf 100 kΩ do pino 2 ao pino 1 |
| 7. Sallen-Key (ampop B) | Pino 1 → 1,5 kΩ → nó X → 1,5 kΩ → (+) pino 5. C1 = 220 nF do nó X ao pino 7. C2 = 22 nF do pino 5 ao terra de sinal. Pino 6 no pino 7 |
| 6. Offset (ampop C) | Pino 7 → Ra 10 kΩ → (+) pino 10. Rx = 6,8 kΩ + 680 Ω do 3,3 V a um nó; Ry 1 kΩ desse nó ao terra. Desse nó → Rb = 8,2 kΩ + 820 Ω → pino 10. (−) pino 9: Ri 10 kΩ ao terra e Rf 10 kΩ ao pino 8 |
| 6. Saída do CCS | Pino 8 → 100 Ω → PA1 |
| Ampop D | Não usado: pino 12 no terra de sinal, pino 13 no pino 14 |
| LM324 | Pino 4 no 5 V do USB, pino 11 no terra de sinal, 100 nF entre eles por cima do CI |
| 9. Filtro do PA9 | PA9 → 15 kΩ → nó → 150 kΩ → saída; 10 nF do nó ao terra de sinal e 1 nF da saída ao terra de sinal |

## O que sobra do kit

Sobrar estes itens é o esperado:

| Item | Por quê |
|---|---|
| 4 × 100 kΩ | Pedimos 8 para escolher os 4 mais parecidos; vão 4 no subtrator |
| 8 × 3,9 kΩ | Eram para ficar em paralelo com a carga; decidimos usar só o resistor de potência. Um deles serve de resistor de teste no bloco 2 da bancada |
| 1 × 4,7 µF (ou mais) | Pedimos 2 para medir no LCR e ficar com o mais próximo de 4,7 µF |
| 2E104K (100 nF / 250 V) | Veio a mais; os quatro de 100 nF do circuito são os cerâmicos |
| 15 kΩ, 150 kΩ, 103 (10 nF) e 102 (1 nF) | São o filtro do PA9 (bloco 9). Se ainda não estão na placa, montar na hora do teste da referência |

## Conferência antes de energizar

Com a fonte desligada dos bornes e o USB desconectado.

**Visual:**

- [ ] Eletrolíticos com a faixa (−) no lado certo: 10 µF em b2–b3 e b4–b5 (+ em b2 e b4), 470 µF em b27–b28 (+ em b27), 4,7 µF em g40–g41 (+ em g40).
- [ ] Zener com a faixa em d22 (lado do E).
- [ ] 6N137 com o pino 1 em e8; LM324 com o chanfro para baixo (pino 1 em f42).
- [ ] L7805, IRF9530 e FCH20A20 com as letras viradas para o lado certo (pinagem acima); as abas do IRF9530 e do FCH20A20 sem encostar em nada.
- [ ] BC547 com C, B, E nas fileiras certas (Q1: i15, i16, i17; Q2: b19, b20, b21).
- [ ] Black Pill com o USB-C para fora da placa; A8, A1 e A9 nas fileiras 5, 7 e 6.
- [ ] Nenhum fio de cobre nu cruzando outro.

**Multímetro (resistência e teste de diodo):**

| Entre | Esperado | Se der errado |
|---|---|---|
| E (trilho L2 da P) e terra de potência | sobe devagar (carga do 470 µF) e passa de 10 kΩ | ~0 Ω: curto em E (zener invertido, MOSFET, capacitor) |
| 5 V do L7805 (trilho R1 da P) e terra de potência | acima de ~1 kΩ | ~0 Ω: curto no 5 V |
| 5 V USB (trilho R1 da S) e terra de sinal | acima de algumas centenas de Ω | ~0 Ω: curto no 5 V do USB |
| 3,3 V (trilho L2 da S) e terra de sinal | acima de algumas centenas de Ω | ~0 Ω: curto no 3,3 V |
| Terra de sinal e terra de potência | ~0 Ω (ponto único) | aberto: falta o jumper do ponto único |
| Nó de chaveamento (P, fileira 26) e Vo (P, fileira 40) | ~0 Ω (indutor) | aberto: indutor mal encaixado |
| Vo (P, fileira 40) e terra de potência | ~46 Ω (carga ∥ 12 kΩ do divisor) | outro valor: carga ou divisor |
| Diodo: vermelho no terra de potência, preto no nó de chaveamento | 0,2 a 0,45 V (FCH20A20 conduzindo) | aberto ou ao contrário: diodo invertido ou fora do lugar |
| Diodo: vermelho no nó de chaveamento, preto em E | 0,4 a 0,7 V (diodo interno do IRF9530) | outro valor: MOSFET invertido |
| Gate (P, fileira 25) e E | ~1,5 kΩ (R_GS) | outro valor: R_GS, zener ou gate |

Com tudo batendo, seguir para o [roteiro de bancada](roteiro_bancada.md).
