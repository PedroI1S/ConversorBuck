# Roteiro de bancada

Testes com o circuito **já montado inteiro** ([roteiro de montagem](roteiro_montagem.md), [imagem da protoboard](protoboard/protoboard.svg)). Cada bloco é testado isolado tirando e pondo poucos itens removíveis (indutor, alguns jumpers). Só passar ao próximo bloco quando a verificação bater e anotar os valores nos espaços `____`: eles entram no artigo e na calibração.

Antes do primeiro teste, fazer a [conferência antes de energizar](roteiro_montagem.md#conferência-antes-de-energizar).

Os valores esperados em cada ponto, simulados com o circuito completo, estão em [circuito_completo_simulink.md](circuito_completo_simulink.md). Furos no formato "P:c13" (placa P, coluna c, fileira 13); "fileira 10, lado esquerdo" quer dizer qualquer furo livre de a a e daquela fileira.

| Bloco | O que testa | Como deixar o circuito | Precisa de |
|---|---|---|---|
| 0 | Medir as peças críticas | Indutor e C8 fora para medir | LCR, multímetro |
| 1 | L7805 e acionamento parado | Tudo montado, **USB desligado** | Fonte |
| 2 | Acionamento | Indutor fora, resistor de teste 3,9 kΩ; jumper do PA8 solto; PWM do gerador | Fonte, gerador, osciloscópio |
| 3 | Buck em malha aberta | Indutor de volta; PWM do gerador | Fonte, gerador, osciloscópio |
| 4 | CCS | Fonte de potência desligada, indutor e carga fora; a fonte de bancada faz o papel de Vo; USB ligado | Fonte, gerador, multímetro |
| 5 | Black Pill e firmware | Como no 4; jumper do PA8 de volta | USB, osciloscópio, adaptador serial |
| 6 | Tudo junto | Tudo no lugar | Tudo |

## Regras de segurança

- **Fonte de bancada sempre com limite de corrente:** 0,1 A nos blocos 1 e 2, 0,6 A no bloco 3.
- **Desligar a fonte (e o USB) antes de tirar ou pôr peças.**
- **Resistor de carga de 46,6 Ω / 10 W:** com Vo = 18 V dissipa 7 W e fica **muito quente**. Não encostar, manter longe dos fios e não deixar Vo acima de ~20 V por mais que alguns segundos.
- **Fonte de bancada:** não usar o borne verde de terra (⏚). Só o + (no borne Va) e o − (no borne GND do kit).
- **Notebook do Black Pill na bateria** (ou num carregador sem pino de terra). Com o carregador aterrado, o terra de sinal passa a ter uma segunda ligação com o terra de potência pela tomada.

## Onde prender o jacaré do osciloscópio

O terra da ponta do osciloscópio e o terra do BNC do gerador são o terra da tomada. Por isso:

| Bloco | Jacaré do osciloscópio | Terra do gerador |
|---|---|---|
| 1, 2 e 3 | terra de potência (trilho da placa P) | P:c10 (fileira do pino 3 do 6N137, terra de sinal) |
| 4 e 5 | qualquer terra (os dois estão unidos no ponto único e não há corrente de potência) | trilho de terra de sinal da placa S |
| 6 | terra de potência ou o negativo do C de saída; **nunca** o GND do Black Pill | — |

- **Nunca** prender o jacaré em E, no source ou no dreno do MOSFET.
- **Para ver o VGS:** gate e source em dois canais e a função CH1 − CH2.
- **Gerador e osciloscópio juntos (blocos 2 e 3):** os dois terras se ligam pela tomada, em paralelo com o ponto único. Isso não estraga nada. A única medida em que atrapalha é a do shunt (3d), que tem instruções próprias.

---

## Bloco 0 — Medir as peças críticas

Tirar o indutor (pinos em e33 e f33) e o capacitor de 4,7 µF da saída (g40–g41) para medir fora da placa.

| Item | Esperado | Medido |
|---|---|---|
| Indutor: L (LCR) | 17,71 mH | ____ |
| Indutor: resistência | 0,07 Ω | ____ |
| C de 4,7 µF da placa e os que sobraram (LCR) | 4,7 µF ± 20 % | ____ / ____ / ____ |
| C de 1 µF da saída (h40–h41; tirar para medir, porque na placa a carga de 46,6 Ω fica em paralelo) | 1 µF | ____ |
| Resistor de carga | 46,6 Ω | 46,6 Ω |

Voltar com o 4,7 µF **mais próximo do nominal** para g40–g41 (+ em g40) e o indutor para e33/f33. Se o C total (4,7 + 1) ou a carga ficarem longe do esperado, anotar: eu recalculo o ζ.

---

## Bloco 1 — L7805 e acionamento parado

Tudo montado, **USB desconectado**. Sem o Black Pill alimentado, o PA8 fica em 0 (R_PD), o LED do 6N137 fica apagado e a chave fica **desligada**: o Buck não liga, Vo = 0.

Fonte em 24 V com limite de 0,1 A.

| Verificação | Esperado | Medido |
|---|---|---|
| Corrente da fonte | ~20 mA (L7805, 6N137 e Q1 conduzindo) | ____ |
| 5 V do L7805 (trilho direito da placa P) | 5,0 V (4,8 a 5,2) | ____ |
| Pino 6 do 6N137 (LED apagado) | ~5 V | ____ |
| Coletor de Q1 (P, fileira 15, lado direito) | ~0,1 V | ____ |
| Gate (P, fileira 25, lado esquerdo) | = E: **chave desligada** | ____ |
| Vo (P, fileira 40) | 0 V | ____ |
| 5 V do L7805 com E = 18 V e E = 30 V | 5,0 V nos dois | ____ / ____ |

Se a fonte entrar em limite de corrente ou Vo subir, a chave está ligando sem comando: **desligar e conferir** Q1, Q2 e o 6N137.

---

## Bloco 2 — Acionamento (6N137 → Q1 → Q2 → IRF9530)

Detalhes e cálculos em [acionamento_chave.md](acionamento_chave.md).

Preparação (fonte desligada):

1. **Tirar o indutor** e pôr um resistor de **3,9 kΩ** (um dos que sobraram) de **P:a33** ao **trilho de terra de potência da esquerda, fileira 33**. É a carga de teste no lugar do Buck: o nó de chaveamento chega na fileira 33 pelo fio nu b30–b33.
2. **Soltar o jumper do PA8 da ponta P:a13** (a ponta da placa S fica onde está).
3. Entrada do sinal em **P:c13** (fileira 13, lado esquerdo: R_LED e R_PD) e o terra do sinal em **P:c10** (fileira 10, lado esquerdo: pino 3 do 6N137).

### 2a. Estático (sem sinal)

Fonte em 24 V, limite de 0,1 A, nada ligado em P:c13.

| Verificação | Esperado | Medido |
|---|---|---|
| Pino 6 do 6N137 (LED apagado) | ~5 V | ____ |
| Coletor de Q1 | ~0,1 V (Q1 conduz) | ____ |
| Gate do IRF9530 (Q2 cortado) | = E (24 V): **chave desligada** | ____ |
| Nó de chaveamento (P, fileira 26) | ~0 V | ____ |

Agora pôr 3,3 V em P:c13: ligue o USB e passe um jumper do **trilho de 3,3 V da placa S** até P:c13 (ou use o gerador em nível alto de 3,3 V).

| Verificação | Esperado | Medido |
|---|---|---|
| Pino 6 do 6N137 (LED aceso) | < 0,6 V | ____ |
| Coletor de Q1 | ~5 V | ____ |
| Gate do IRF9530 | ~10,7 V (VGS ≈ −13,3 V) | ____ |
| Nó de chaveamento | ≈ E (24 V): **chave ligada** | ____ |

Se a chave ligar com P:c13 solto, há algo invertido (Q1 ou o 6N137): **parar e conferir**. Tirar o jumper do 3,3 V no fim.

### 2b. Com PWM do gerador

Gerador: onda quadrada de **0 a 3,3 V** (3,3 Vpp, offset 1,65 V), **10 kHz**, ciclo de 50 %. Conferir no osciloscópio **antes** de ligar em P:c13 / P:c10.

| Verificação (osciloscópio) | Esperado | Medido |
|---|---|---|
| Pino 6 do 6N137 | quadrada de 0 a 5 V, **invertida** em relação à entrada | ok? ____ |
| Coletor de Q1 | quadrada de 0 a 5 V, **em fase** com a entrada | ok? ____ |
| Nó de chaveamento | quadrada de 0 a E, em fase com a entrada | ok? ____ |
| Tempo de subida do nó (ligar) | ≈ 1,4 µs | ____ |
| Tempo de descida do nó (desligar) | ≈ 5,7 µs | ____ |
| Atraso total da entrada até o nó | alguns µs | ____ |

Os tempos calculados valem para o Buck. Com o resistor de teste a descida pode ser mais lenta, porque só ele descarrega a capacitância do dreno. Aqui importam a forma e a polaridade; os tempos se medem de novo no bloco 3.

### 2c. Faixa de E

| E | VGS com a chave ligada (gate − source) | Medido |
|---|---|---|
| 18 V | ≈ −10 V | ____ |
| 24 V | ≈ −13,3 V | ____ |
| 30 V | −15 V (limitado pelo zener) | ____ |

Mudar o ciclo do gerador para 10 % e 90 % e confirmar que o nó acompanha. Depois (fonte desligada) **tirar o resistor de 3,9 kΩ e pôr o indutor de volta** em e33/f33.

---

## Bloco 3 — Buck em malha aberta

Indutor no lugar, carga ligada (jumpers em P:i40 e P:i41), gerador ainda em P:c13 / P:c10 e jumper do PA8 ainda solto. O USB pode ficar ligado (o CCS passa a mostrar Vo no PA1) ou desligado.

Os valores esperados vêm da simulação no Simscape com perdas ([etapa02](etapa02_projeto_buck.md)).

### 3a. Primeira energização (tensão baixa)

Gerador em 10 kHz e 50 %. Fonte em **12 V** com limite de 0,3 A. Não usar menos de ~10 V: abaixo disso o L7805 não regula e o VGS não liga o MOSFET direito.

| Verificação | Esperado | Medido |
|---|---|---|
| Vo (multímetro, P, fileira 40) | ~5,7 V | ____ |
| Corrente da fonte (Buck + ~23 mA do acionamento) | ~90 mA | ____ |
| Algo esquentando? | nada | ____ |

### 3b. Pontos de operação

Fonte com limite de 0,6 A. Vo no multímetro e o ripple de Vo no osciloscópio (acoplamento AC).

| E | d (gerador) | Vo ideal | Vo esperado com perdas | Vo medido | Ripple de Vo esperado |
|---|---|---|---|---|---|
| 24 V | 0,25 | 6,0 V | 5,6 V | ____ | ~60 mV pp |
| 24 V | 0,50 | 12,0 V | 11,7 V | ____ | ~75 mV pp |
| 24 V | 0,75 | 18,0 V | 17,7 V | ____ | ~55 mV pp |
| 30 V | 0,60 | 18,0 V | 17,7 V | ____ | ~90 mV pp |
| 18 V | 0,50 | 9,0 V | 8,7 V | ____ | ~60 mV pp |

- **Nó de chaveamento:** onda quadrada de ~−0,5 V (diodo conduzindo) a ~E. Um patamar intermediário indica corrente zerando (condução descontínua), que não deveria acontecer.
- **Carga:** não mais de 1 minuto nos casos de 18 V; esperar esfriar entre um e outro.

### 3c. Resposta ao degrau (opcional, bom para o artigo)

Gerador em modo burst ou alternando o ciclo entre 25 % e 75 %, com E = 24 V. Vo deve subir de ~6 para ~18 V com **sobressinal de ~10 %** e acomodação em ~2 ms (ζ = 0,60).

| Verificação | Esperado | Medido |
|---|---|---|
| Sobressinal | ~10 % | ____ |
| Tempo de subida (10–90 %) | ~0,59 ms | ____ |

### 3d. Corrente no indutor e saturação (opcional, precisa de um resistor de 1 Ω)

A corrente que volta da saída (C de saída, carga e divisor) passa toda pelo fio nu que liga **P:j41** ao trilho de terra da direita. Trocando esse fio por um **shunt de 1 Ω**, a tensão no shunt é i_L (1 V = 1 A).

Preparação (fonte desligada):

1. Tirar o fio nu P:j41 → trilho e pôr o resistor de 1 Ω no lugar dele.
2. **Desligar o USB** e **soltar o jumper do ponto único** (P:c41). Sem isso, o gerador e o notebook ligam a fileira 41 ao terra pela tomada, em paralelo com o shunt.
3. Jacaré no trilho de terra de potência da direita e a ponta na perna do shunt do lado da fileira 41. O gerador continua com o terra em P:c10.

Com E = 24 V e d = 0,75 (0,39 A em média), a corrente deve ser um triângulo com **rampas retas**. Se a rampa de subida entortar para cima, o núcleo está saturando: anotar a corrente. Teste de 0,64 A (E = 30 V, d = 1): **só por 2 a 3 segundos**, porque a carga dissipa ~19 W.

No fim: **fio nu de volta no lugar do shunt e o jumper do ponto único de volta.**

---

## Bloco 4 — CCS (sem o Buck)

Preparação (tudo desligado):

1. **Tirar o fio da fonte de bancada dos bornes Va/GND** (a parte de potência fica sem E).
2. **Tirar o indutor** (isola Vo do nó de chaveamento) e **soltar os jumpers da carga** (P:i40 e P:i41). Senão, a fonte faria o papel de Vo em cima dos 46,6 Ω.
3. A fonte de bancada faz o papel de **Vo**: + em **P:c40** (fileira 40, onde estão o C de saída e o divisor) e − no **trilho de terra de potência** da placa P.
4. Ligar o USB (alimenta o LM324 com 5 V e o offset com 3,3 V).

Pontos de medida na placa S (o ampop D não é usado):

| Sinal | Onde medir |
|---|---|
| Saída do subtrator (pino 1) | S, fileira 42, lado direito |
| Saída do Sallen-Key (pino 7) | S, fileira 36, lado direito |
| Saída do offset (pino 8) | S, fileira 36, lado esquerdo |
| PA1 (depois do 100 Ω) | S, fileira 29, lado esquerdo |

### 4a. Níveis em CC

| Vo aplicado | Divisor (÷12) | Saída do subtrator | Saída do Sallen-Key | Saída do offset (PA1) | Medido no PA1 |
|---|---|---|---|---|---|
| 0 V | 0 | ~0 | ~0 | 0,389 V | ____ |
| 6 V | 0,500 | 0,496 | 0,496 | 0,884 V | ____ |
| 12 V | 1,000 | 0,991 | 0,991 | 1,379 V | ____ |
| 18 V | 1,500 | 1,487 | 1,487 | 1,874 V | ____ |
| 24 V | 2,000 | 1,982 | 1,982 | 2,369 V | ____ |
| 30 V | 2,500 | 2,478 | 2,478 | 2,864 V | ____ |

Com a fonte em 0 V, o LM324 não chega a exatamente 0 V na saída (fica em alguns mV): é normal.

Com os pontos medidos, ajustar uma reta v_ADC = a + b·Vo. O projeto dá a = 0,389 V e b = 0,08251: anotar **a = ____ e b = ____**. Esses números vão para o firmware. A reta já absorve o descasamento dos resistores de 100 kΩ.

### 4b. Filtro Sallen-Key em frequência

Soltar o **jumper roxo S:h45 → S:f29** (liga a saída do subtrator ao Sallen-Key). Gerador senoidal de **1 Vpp com offset de 1,25 V** em **S:f29** (fileira 29, lado direito), com o terra no trilho de terra de sinal da placa S. Medir a saída no pino 7.

| Frequência | Ganho esperado | Medido |
|---|---|---|
| 100 Hz | 1,00 (0 dB) | ____ |
| 500 Hz | ~1,09 | ____ |
| 1,4 kHz | ~1,67 (pico, +4,4 dB) | ____ |
| 10 kHz | ~0,024 (−32 dB) | ____ |

Com 1,5 kΩ, 220 nF e 22 nF, f_PB = 1525 Hz e ζ = 0,316. No fim, **jumper roxo de volta**.

---

## Bloco 5 — Black Pill (firmware em [`firmware/`](../firmware/README.md))

Mesmo arranjo do bloco 4 (sem E, indutor e carga fora, fonte de bancada no lugar de Vo, USB ligado). **Jumper do PA8 de volta em P:a13**: sem E, o PWM só acende o LED do 6N137.

Gravar com `pio run -e d_fixo -t upload` (ou `-e malha_aberta`). A chave começa **desligada**: o botão **KEY** liga e desliga, e o LED da placa fica aceso com a chave ligada, pisca devagar desligada e pisca rápido se a proteção de sobretensão (Vo > 25 V) atuou. Um adaptador USB-serial no **PA2** (115200 baud, terra comum) mostra 10 vezes por segundo o código do ADC, v_ADC, Vo e d.

| Teste | Como | Esperado |
|---|---|---|
| Referência (Etapa 1b) | Filtro do PA9 (bloco 9 da imagem: 15 kΩ + 10 nF → 150 kΩ + 1 nF). Osciloscópio na saída, **S, fileira 61, lado esquerdo** | Forma do Sinal 1 em escala 3,3/24: 1,65 / 2,48 / 1,65 / 0,83 / 1,65 V, período de 40 ms |
| PWM do PA8 (`d_fixo`) | Osciloscópio no PA8 (S, fileira 5, lado esquerdo); apertar KEY | Antes do KEY: 0 V (também no reset e na gravação). Depois: 10 kHz, 0 a 3,3 V, pulso no início do período, d = 0,500 |
| PWM do PA8 (`malha_aberta`) | Osciloscópio no PA8 com trigger no PA9 | d variando 0,50 → 0,75 → 0,50 → 0,25 → 0,50 a cada 10 ms |
| Tempo de cálculo | Osciloscópio no **PB0** (S, fileira 14, lado direito) | Pulso curto (poucos µs) a cada 100 µs, logo depois do início do período |
| ADC e calibração | Vo de 6 V e de 18 V vindos da fonte; ler a serial | v_ADC da serial ≈ multímetro no PA1. Com os dois pontos calcular a e b, trocar `ADC_A_UV` e `ADC_B_X1E5` no `main.c`, regravar e conferir que Vo da serial bate com o multímetro |
| Proteção | No mesmo arranjo, subir o Vo da fonte acima de 25 V com a chave ligada | LED passa a piscar rápido, serial mostra `FALHA(sobretensao)` e PA8 vai a 0 |

---

## Bloco 6 — Tudo junto

1. **Tudo no lugar** (fonte desligada, USB desligado): indutor em e33/f33, jumpers da carga em P:i40 e P:i41, jumper do PA8 em P:a13, jumper do ponto único em P:c41, fio nu em P:j41. Tirar a fonte de bancada de P:c40, o gerador e o resistor de teste. O filtro do PA9 pode ficar.
2. **Firmware antes da potência:** ligar o USB com `d_fixo` gravado e confirmar o LED piscando devagar (chave desligada). Só então ligar a fonte de bancada nos bornes Va/GND (24 V, limite de 0,6 A).
3. **Malha aberta, d fixo:** apertar KEY (d = 0,5). Vo no multímetro ~11,7 V e o Vo da serial igual a ele (±0,1 V depois da calibração). Para outro d, mudar `D_FIXO_PERMIL` no `platformio.ini`.
4. **Sinal 1 em malha aberta:** gravar `malha_aberta` e apertar KEY. Canal 1 no Vo, canal 2 na saída do filtro do PA9 (trigger nele). Comparar com a figura do Simscape ([etapa02](etapa02_projeto_buck.md)); com perdas o esperado é ~0,35 V abaixo da referência.
5. **Malha fechada:** só depois das Etapas 8 e 9; o controlador entra no ponto marcado na `ADC_IRQHandler`.

## O que me trazer depois da bancada

- Os valores anotados nos blocos 0 a 4. Com eles eu recalculo o ζ real e coloco a calibração do ADC (a, b) e os tempos de comutação no modelo.
- Fotos das formas de onda do bloco 3: nó de chaveamento, ripple de Vo, degrau e corrente no shunt. Elas servem para o artigo.
