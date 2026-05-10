#include <Arduino.h>
#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>

namespace {

constexpr uint8_t ESPNOW_CHANNEL = 1;
constexpr unsigned long BAUDRATE = 115200;
constexpr uint16_t MAGIC = 0xBEEF;
constexpr uint32_t FAILSAFE_TIMEOUT_MS = 250;

// Pines de motor basados en tu firmware de referencia.
constexpr int AIN1 = 26;
constexpr int AIN2 = 25;
constexpr int PWMA = 33;
constexpr int BIN1 = 14;
constexpr int BIN2 = 12;
constexpr int PWMB = 32;
constexpr int STBY = 27;

constexpr int PWMA_CHANNEL = 0;
constexpr int PWMB_CHANNEL = 1;
constexpr int PWM_FREQ = 5000;
constexpr int PWM_RES_BITS = 8;

// Seguridad: empieza bajo y luego sube gradualmente durante tuning.
constexpr int MAX_PWM = 110;
constexpr int DEADZONE_PWM = 18;

#pragma pack(push, 1)
struct ControlPacket {
  uint16_t magic;
  uint16_t seq;
  uint32_t stamp_ms;
  int16_t left_x100;
  int16_t right_x100;
  uint8_t alive;
  uint8_t reserved;
  uint16_t crc;
};
#pragma pack(pop)

portMUX_TYPE g_mux = portMUX_INITIALIZER_UNLOCKED;
volatile bool g_hasPacket = false;
volatile uint32_t g_lastRxMs = 0;
volatile uint16_t g_lastSeq = 0;
volatile int16_t g_leftX100 = 0;
volatile int16_t g_rightX100 = 0;
volatile uint8_t g_alive = 0;

uint16_t crc16_xor(const uint8_t* data, size_t len) {
  uint16_t c = 0;
  for (size_t i = 0; i < len; ++i) {
    c = static_cast<uint16_t>((c << 1) ^ data[i]);
  }
  return c;
}

float clipf(float v, float lo, float hi) {
  if (v < lo) return lo;
  if (v > hi) return hi;
  return v;
}

int toPwm(float cmdPercent) {
  // cmdPercent esperado en [-100, 100].
  cmdPercent = clipf(cmdPercent, -100.0f, 100.0f);
  const float pwmF = fabsf(cmdPercent) * static_cast<float>(MAX_PWM) / 100.0f;
  int pwm = static_cast<int>(pwmF + 0.5f);
  if (pwm < DEADZONE_PWM) {
    pwm = 0;
  }
  return pwm;
}

void stopMotors() {
  ledcWrite(PWMA_CHANNEL, 0);
  ledcWrite(PWMB_CHANNEL, 0);
  // Estado pasivo para puente H.
  digitalWrite(AIN1, LOW);
  digitalWrite(AIN2, LOW);
  digitalWrite(BIN1, LOW);
  digitalWrite(BIN2, LOW);
}

void setLeftMotorSigned(int signedPwm) {
  const bool forward = signedPwm >= 0;
  const int pwm = min(abs(signedPwm), 255);
  // Igual a moveEngine(forward, speed, 1) de tu firmware.
  digitalWrite(AIN1, forward ? LOW : HIGH);
  digitalWrite(AIN2, forward ? HIGH : LOW);
  ledcWrite(PWMA_CHANNEL, pwm);
}

void setRightMotorSigned(int signedPwm) {
  const bool forward = signedPwm >= 0;
  const int pwm = min(abs(signedPwm), 255);
  // Igual a moveEngine(forward, speed, 2) con inversion del derecho.
  digitalWrite(BIN1, forward ? HIGH : LOW);
  digitalWrite(BIN2, forward ? LOW : HIGH);
  ledcWrite(PWMB_CHANNEL, pwm);
}

void applyCommand(float leftCmd, float rightCmd) {
  const int leftPwm = toPwm(leftCmd);
  const int rightPwm = toPwm(rightCmd);

  const int signedLeft = leftCmd >= 0.0f ? leftPwm : -leftPwm;
  const int signedRight = rightCmd >= 0.0f ? rightPwm : -rightPwm;

  setLeftMotorSigned(signedLeft);
  setRightMotorSigned(signedRight);
}

void printLocalMac() {
  uint8_t mac[6] = {0};
  esp_read_mac(mac, ESP_MAC_WIFI_STA);
  Serial.printf("[RX] MAC local: %02X:%02X:%02X:%02X:%02X:%02X\\n",
                mac[0], mac[1], mac[2], mac[3], mac[4], mac[5]);
}

void onDataRecv(const esp_now_recv_info_t* info, const uint8_t* data, int len) {
  if (len != static_cast<int>(sizeof(ControlPacket)) || data == nullptr) {
    return;
  }

  ControlPacket pkt{};
  memcpy(&pkt, data, sizeof(pkt));

  if (pkt.magic != MAGIC) {
    return;
  }

  const uint16_t expected = crc16_xor(reinterpret_cast<const uint8_t*>(&pkt), sizeof(pkt) - sizeof(pkt.crc));
  if (pkt.crc != expected) {
    return;
  }

  portENTER_CRITICAL_ISR(&g_mux);
  g_lastRxMs = millis();
  g_lastSeq = pkt.seq;
  g_leftX100 = pkt.left_x100;
  g_rightX100 = pkt.right_x100;
  g_alive = pkt.alive;
  g_hasPacket = true;
  portEXIT_CRITICAL_ISR(&g_mux);

  (void)info;
}

void setupEspNow() {
  WiFi.mode(WIFI_STA);
  WiFi.disconnect();

  esp_wifi_set_promiscuous(true);
  esp_wifi_set_channel(ESPNOW_CHANNEL, WIFI_SECOND_CHAN_NONE);
  esp_wifi_set_promiscuous(false);

  if (esp_now_init() != ESP_OK) {
    Serial.println("[RX] Error inicializando ESP-NOW");
    while (true) {
      delay(500);
    }
  }

  esp_now_register_recv_cb(onDataRecv);
}

void setupMotors() {
  pinMode(PWMA, OUTPUT);
  pinMode(PWMB, OUTPUT);
  pinMode(AIN1, OUTPUT);
  pinMode(AIN2, OUTPUT);
  pinMode(BIN1, OUTPUT);
  pinMode(BIN2, OUTPUT);
  pinMode(STBY, OUTPUT);

  digitalWrite(STBY, HIGH);

  ledcSetup(PWMA_CHANNEL, PWM_FREQ, PWM_RES_BITS);
  ledcAttachPin(PWMA, PWMA_CHANNEL);
  ledcSetup(PWMB_CHANNEL, PWM_FREQ, PWM_RES_BITS);
  ledcAttachPin(PWMB, PWMB_CHANNEL);

  stopMotors();
}

}  // namespace

void setup() {
  Serial.begin(BAUDRATE);
  delay(400);
  Serial.println("\\n[RX] ESP32 receptor robot iniciado");
  printLocalMac();
  setupMotors();
  setupEspNow();
  Serial.println("[RX] Esperando comandos ESP-NOW...");
}

void loop() {
  uint32_t lastRxMs = 0;
  uint16_t seq = 0;
  int16_t leftX100 = 0;
  int16_t rightX100 = 0;
  uint8_t alive = 0;
  bool hasPacket = false;

  portENTER_CRITICAL(&g_mux);
  lastRxMs = g_lastRxMs;
  seq = g_lastSeq;
  leftX100 = g_leftX100;
  rightX100 = g_rightX100;
  alive = g_alive;
  hasPacket = g_hasPacket;
  portEXIT_CRITICAL(&g_mux);

  const uint32_t now = millis();
  const bool timeout = (!hasPacket) || (now - lastRxMs > FAILSAFE_TIMEOUT_MS) || (alive == 0);

  if (timeout) {
    stopMotors();
  } else {
    const float leftCmd = static_cast<float>(leftX100) / 100.0f;
    const float rightCmd = static_cast<float>(rightX100) / 100.0f;
    applyCommand(leftCmd, rightCmd);
  }

  static uint32_t lastLogMs = 0;
  if (now - lastLogMs >= 200) {
    lastLogMs = now;
    if (timeout) {
      Serial.println("[RX] TIMEOUT/NOT ALIVE -> STOP");
    } else {
      Serial.printf("[RX] seq=%u left=%.2f right=%.2f\\n",
                    seq,
                    static_cast<float>(leftX100) / 100.0f,
                    static_cast<float>(rightX100) / 100.0f);
    }
  }

  delay(10);
}
