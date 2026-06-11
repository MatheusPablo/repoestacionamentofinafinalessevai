#include <Servo.h>

const byte PIN_BOTAO = 2;
const byte PIN_SERVO = 3;

const byte NUM_VAGAS = 3;
const byte PIN_LED_VERMELHO[NUM_VAGAS] = {13, 8, 10};
const byte PIN_LED_VERDE[NUM_VAGAS] = {12, 9, 11};

const int ANGULO_FECHADO = 0;
const int ANGULO_ABERTO = 90;

const unsigned long TEMPO_ABERTO_MS = 5000;
const unsigned long DEBOUNCE_MS = 50;

const byte SERIAL_BUFFER_SIZE = 32;

Servo cancela;

bool leituraAnterior = HIGH;
bool estadoBotaoEstavel = HIGH;
unsigned long ultimoTempoMudanca = 0;

bool cancelaAberta = false;
unsigned long momentoAbertura = 0;

char serialBuffer[SERIAL_BUFFER_SIZE];
byte serialBufferIndex = 0;

void definirVaga(byte indice, byte ocupada) {
  if (ocupada) {
    digitalWrite(PIN_LED_VERMELHO[indice], HIGH);
    digitalWrite(PIN_LED_VERDE[indice], LOW);
  } else {
    digitalWrite(PIN_LED_VERMELHO[indice], LOW);
    digitalWrite(PIN_LED_VERDE[indice], HIGH);
  }
}

void inicializarVagas() {
  for (byte i = 0; i < NUM_VAGAS; i++) {
    pinMode(PIN_LED_VERMELHO[i], OUTPUT);
    pinMode(PIN_LED_VERDE[i], OUTPUT);
    definirVaga(i, 0);
  }
}

void abrirCancela() {
  cancela.write(ANGULO_ABERTO);
  cancelaAberta = true;
  momentoAbertura = millis();
  Serial.println("Cancela aberta");
}

void fecharCancela() {
  cancela.write(ANGULO_FECHADO);
  cancelaAberta = false;
  Serial.println("Cancela fechada");
}

void processarEstadoVagas(char *linha) {
  byte vagasRecebidas[NUM_VAGAS];
  byte indice = 0;
  char *token = strtok(linha, ",");

  while (token != NULL && indice < NUM_VAGAS) {
    vagasRecebidas[indice] = constrain(atoi(token), 0, 1);
    token = strtok(NULL, ",");
    indice++;
  }

  if (indice != NUM_VAGAS) {
    Serial.println("Comando serial invalido");
    return;
  }

  for (byte i = 0; i < NUM_VAGAS; i++) {
    definirVaga(i, vagasRecebidas[i]);
  }
}

void lerSerialVagas() {
  while (Serial.available() > 0) {
    char caractere = (char)Serial.read();

    if (caractere == '\n' || caractere == '\r') {
      if (serialBufferIndex > 0) {
        serialBuffer[serialBufferIndex] = '\0';
        processarEstadoVagas(serialBuffer);
        serialBufferIndex = 0;
      }
    } else if (serialBufferIndex < SERIAL_BUFFER_SIZE - 1) {
      serialBuffer[serialBufferIndex++] = caractere;
    } else {
      serialBufferIndex = 0;
    }
  }
}

void setup() {
  Serial.begin(9600);

  pinMode(PIN_BOTAO, INPUT_PULLUP);

  cancela.attach(PIN_SERVO);
  fecharCancela();
  inicializarVagas();

  Serial.println("Sistema pronto");
}

void loop() {
  lerSerialVagas();

  bool leituraAtual = digitalRead(PIN_BOTAO);

  if (leituraAtual != leituraAnterior) {
    ultimoTempoMudanca = millis();
  }

  if ((millis() - ultimoTempoMudanca) > DEBOUNCE_MS) {
    if (leituraAtual != estadoBotaoEstavel) {
      estadoBotaoEstavel = leituraAtual;

      if (estadoBotaoEstavel == LOW && !cancelaAberta) {
        abrirCancela();
      }
    }
  }

  leituraAnterior = leituraAtual;

  if (cancelaAberta && (millis() - momentoAbertura >= TEMPO_ABERTO_MS)) {
    fecharCancela();
  }
}