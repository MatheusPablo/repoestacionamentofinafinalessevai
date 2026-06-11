import time

import cv2
import numpy as np
import tensorflow as tf

try:
    import serial
except ImportError:
    serial = None

# Ajuste para o caminho do modelo salvo
MODEL_PATH = r"C:\Users\mp123\OneDrive\Documentos\Estacionamentointeligente\modelo_vagas.keras"

# Ajuste para o indice da camera (0, 1, 2...)
CAMERA_INDEX = 1

# Ajuste para a porta COM do Arduino (ex.: COM3, COM4)
SERIAL_PORT = "COM5"
BAUD_RATE = 9600

# Coordenadas no formato (x, y, largura, altura) - mesmas usadas no recorte
ROIS = [
    (71, 17, 104, 155),  # Vaga 1
    (197, 23, 117, 149),  # Vaga 2
    (320, 23, 113, 147),  # Vaga 3
]
IMG_SIZE = (160, 160)
THRESHOLD = 0.5  # >= 0.5 = cheia


def preprocess(roi_bgr: np.ndarray) -> np.ndarray:
    roi = cv2.resize(roi_bgr, IMG_SIZE)
    roi = roi.astype(np.float32) / 255.0
    return roi


def abrir_serial():
    if serial is None:
        print("pyserial nao esta instalado. O script vai rodar sem enviar dados ao Arduino.")
        return None

    try:
        conexao = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)
        print(f"Serial aberta em {SERIAL_PORT}")
        return conexao
    except Exception as error:
        print(f"Nao foi possivel abrir a serial em {SERIAL_PORT}: {error}")
        return None


def enviar_estado_serial(conexao, estado_vagas):
    if conexao is None:
        return

    mensagem = ",".join(str(int(valor)) for valor in estado_vagas) + "\n"
    conexao.write(mensagem.encode("ascii"))
    conexao.flush()


def main():
    model = tf.keras.models.load_model(MODEL_PATH)
    serial_porta = abrir_serial()

    # Tenta abrir com backends comuns do Windows
    backends = [cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY]
    cap = None
    for backend in backends:
        cap = cv2.VideoCapture(CAMERA_INDEX, backend)
        if cap.isOpened():
            break
        cap.release()
        cap = None

    if cap is None or not cap.isOpened():
        print("Nao foi possivel abrir a camera.")
        print("Tente trocar CAMERA_INDEX (0, 1, 2...) e feche apps que usam a camera.")
        return

    print("Pressione Q para sair.")
    estado_anterior = None

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Falha ao ler a camera. Tente outro CAMERA_INDEX ou feche apps que usam a camera.")
                break

            estado_vagas = []
            frame_h, frame_w = frame.shape[:2]
            for (x, y, w, h) in ROIS:
                x1 = max(0, x)
                y1 = max(0, y)
                x2 = min(frame_w, x + w)
                y2 = min(frame_h, y + h)
                if x2 <= x1 or y2 <= y1:
                    estado_vagas.append(0)
                    continue

                roi = frame[y1:y2, x1:x2]
                inp = preprocess(roi)
                inp = np.expand_dims(inp, axis=0)
                prob = float(model.predict(inp, verbose=0)[0][0])
                ocupado = 1 if prob >= THRESHOLD else 0
                estado_vagas.append(ocupado)

            if estado_vagas != estado_anterior:
                enviar_estado_serial(serial_porta, estado_vagas)
                estado_anterior = estado_vagas.copy()
                print(estado_vagas)

            for indice, (x, y, w, h) in enumerate(ROIS):
                ocupado = estado_vagas[indice]
                cor = (0, 0, 255) if ocupado else (0, 255, 0)
                texto = "OCUPADA" if ocupado else "LIVRE"
                cv2.rectangle(frame, (x, y), (x + w, y + h), cor, 2)
                cv2.putText(
                    frame,
                    f"Vaga {indice + 1}: {texto}",
                    (x, max(20, y - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    cor,
                    2,
                )

            cv2.imshow("Camera", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        if cap is not None:
            cap.release()
        if serial_porta is not None:
            serial_porta.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
