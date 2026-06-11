# Estacionamento Inteligente

Sistema de detecção de vagas de estacionamento em tempo real usando visão computacional (Python + TensorFlow) e controle de hardware (Arduino).

A câmera analisa as vagas e envia o estado para o Arduino via serial. O Arduino acende LEDs (verde = livre, vermelho = ocupada) e abre a cancela automaticamente quando o botão é pressionado.

---

## Hardware necessário

| Componente | Quantidade |
|---|---|
| Arduino (Uno/Nano/Mega) | 1 |
| Servo motor (ex: SG90) | 1 |
| LED verde | 3 |
| LED vermelho | 3 |
| Resistores 220Ω | 6 |
| Botão push-button | 1 |
| Câmera USB ou webcam | 1 |

### Conexões do Arduino

| Pino | Componente |
|---|---|
| 2 | Botão (INPUT_PULLUP) |
| 3 | Servo motor (sinal) |
| 8 | LED vermelho — Vaga 2 |
| 9 | LED verde — Vaga 2 |
| 10 | LED vermelho — Vaga 3 |
| 11 | LED verde — Vaga 3 |
| 12 | LED verde — Vaga 1 |
| 13 | LED vermelho — Vaga 1 |

---

## Pré-requisitos de software

- Python 3.10 ou superior
- Arduino IDE (para gravar o firmware)
- Git

---

## Instalação

### 1. Clone o repositório

```bash
git clone https://github.com/SEU_USUARIO/Estacionamentointeligente.git
cd Estacionamentointeligente
```

### 2. Crie e ative o ambiente virtual

```bash
python -m venv .venv
```

**Windows:**
```bash
.venv\Scripts\activate
```

**Linux/macOS:**
```bash
source .venv/bin/activate
```

### 3. Instale as dependências Python

```bash
pip install -r requirements.txt
```

### 4. Grave o firmware no Arduino

Abra o arquivo `Estacionamentointeligente.ino` na Arduino IDE e grave no seu Arduino.

---

## Fluxo de uso

O projeto possui duas fases: **treinamento** (feito uma vez) e **operação** (uso diário).

### Fase 1 — Treinamento do modelo

> Pule esta fase se já existe um arquivo `modelo_vagas.keras` no repositório.

**Passo 1: Capturar as regiões de interesse (ROIs)**

Aponta a câmera para o estacionamento e execute:

```bash
python capturar_rois.py
```

- Clique e arraste para desenhar um retângulo sobre cada vaga
- Pressione `S` para salvar (gera `rois.txt`)
- Pressione `Q` para sair

**Passo 2: Montar a base de dados de imagens**

Organize fotos das vagas em pastas:
```
imagensdasvvagas/
  vaga1/
    cheia/   # fotos com carro
    vazia/   # fotos sem carro
  vaga2/
    ...
```

Execute o recorte automático pelas ROIs:

```bash
python recortar_imagens.py
```

**Passo 3: Treinar o modelo**

```bash
python treinar_modelo.py
```

Isso gera o arquivo `modelo_vagas.keras` com a rede MobileNetV2 treinada (20 épocas, imagens 160×160).

---

### Fase 2 — Operação em tempo real

**Antes de rodar, ajuste as variáveis no topo de `rodar_camera.py`:**

```python
MODEL_PATH   = r"caminho\absoluto\para\modelo_vagas.keras"
CAMERA_INDEX = 1        # 0, 1, 2... tente até encontrar a câmera certa
SERIAL_PORT  = "COM5"  # porta COM do Arduino (ex: COM3, COM4, COM5)
BAUD_RATE    = 9600
```

Para descobrir a porta COM do Arduino no Windows: abra o Gerenciador de Dispositivos → Portas (COM e LPT).

**Execute o sistema:**

```bash
python rodar_camera.py
```

- Uma janela de vídeo abre mostrando as vagas com retângulos coloridos
- `LIVRE` = verde, `OCUPADA` = vermelho
- O estado é enviado ao Arduino via serial somente quando muda
- Pressione `Q` para encerrar

---

## Estrutura do projeto

```
├── capturar_rois.py          # Ferramenta interativa para definir as vagas na câmera
├── recortar_imagens.py       # Recorta imagens de treino pelas ROIs
├── treinar_modelo.py         # Treina a rede neural (MobileNetV2)
├── rodar_camera.py           # Sistema principal — câmera + inferência + serial
├── Estacionamentointeligente.ino  # Firmware do Arduino
├── rois.txt                  # Coordenadas das vagas (gerado por capturar_rois.py)
├── modelo_vagas.keras        # Modelo treinado (gerado por treinar_modelo.py)
└── requirements.txt          # Dependências Python
```

---

## Dependências Python

```
tensorflow
opencv-python
numpy
pyserial
```

---

## Funcionamento do Arduino

- **LEDs:** cada vaga tem um par verde/vermelho. O Python envia `"1,0,1\n"` via serial (1 = ocupada, 0 = livre) e o Arduino atualiza os LEDs.
- **Cancela:** um botão abre o servo motor a 90°. Após 5 segundos, fecha automaticamente.
- **Debounce:** 50 ms para estabilizar a leitura do botão.

---

## Solução de problemas

| Problema | Solução |
|---|---|
| Câmera não abre | Tente `CAMERA_INDEX = 0`, `1` ou `2`; feche outros apps que usam a câmera |
| Porta serial não encontrada | Verifique a porta no Gerenciador de Dispositivos; confirme que o Arduino está conectado |
| `pyserial` não instalado | O sistema roda normalmente sem enviar dados ao Arduino; instale com `pip install pyserial` |
| Modelo não encontrado | Verifique `MODEL_PATH` em `rodar_camera.py` ou treine o modelo com `treinar_modelo.py` |
