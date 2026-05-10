#include <Arduino.h>
#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>

namespace {

constexpr uint8_t ESPNOW_CHANNEL = 1;
constexpr unsigned long BAUDRATE = 115200;
constexpr uint16_t MAGIC = 0xBEEF;

// MAC del ESP32 receptor (robot) proporcionada por el usuario.
uint8_t ROBOT_PEER_MAC[6] = {0x98, 0x3D, 0xAE, 0xB4, 0xB6, 0x44};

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

uint16_t g_seq = 0;
String g_line;

float clipf(float v, float lo, float hi) {
  if (v < lo) return lo;
  if (v > hi) return hi;
  return v;
}

uint16_t crc16_xor(const uint8_t* data, size_t len) {
  uint16_t c = 0;
  for (size_t i = 0; i < len; ++i) {
    c = static_cast<uint16_t>((c << 1) ^ data[i]);
  }
  return c;
}

void printLocalMac() {
  uint8_t mac[6] = {0};
  esp_read_mac(mac, ESP_MAC_WIFI_STA);
  Serial.printf("[TX] MAC local: %02X:%02X:%02X:%02X:%02X:%02X\\n",
                mac[0], mac[1], mac[2], mac[3], mac[4], mac[5]);
}

bool parseCsvLine(const String& line, uint16_t& seq, float& left, float& right, uint8_t& alive) {
  // Formatos aceptados:
  // 1) seq,left,right,alive
  // 2) left,right
  char buffer[128];
  line.toCharArray(buffer, sizeof(buffer));

  char* tok0 = strtok(buffer, ",");
  char* tok1 = strtok(nullptr, ",");
  char* tok2 = strtok(nullptr, ",");
  char* tok3 = strtok(nullptr, ",");

  if (!tok0 || !tok1) {
    return false;
  }

  if (tok2 == nullptr) {
    // left,right
    left = static_cast<float>(atof(tok0));
    right = static_cast<float>(atof(tok1));
    seq = ++g_seq;
    alive = 1;
    return true;
  }

  // seq,left,right,alive(optional)
  seq = static_cast<uint16_t>(atoi(tok0));
  left = static_cast<float>(atof(tok1));
  right = static_cast<float>(atof(tok2));
  alive = tok3 ? static_cast<uint8_t>(atoi(tok3)) : 1;
  g_seq = seq;
  return true;
}

bool sendPacket(uint16_t seq, float left, float right, uint8_t alive) {
  left = clipf(left, -100.0f, 100.0f);
  right = clipf(right, -100.0f, 100.0f);

  ControlPacket packet{};
  packet.magic = MAGIC;
  packet.seq = seq;
  packet.stamp_ms = millis();
  packet.left_x100 = static_cast<int16_t>(left * 100.0f);
  packet.right_x100 = static_cast<int16_t>(right * 100.0f);
  packet.alive = alive;
  packet.reserved = 0;
  packet.crc = crc16_xor(reinterpret_cast<const uint8_t*>(&packet), sizeof(packet) - sizeof(packet.crc));

  const esp_err_t result = esp_now_send(ROBOT_PEER_MAC, reinterpret_cast<uint8_t*>(&packet), sizeof(packet));
  if (result != ESP_OK) {
    Serial.printf("[TX] Error esp_now_send=%d seq=%u\\n", static_cast<int>(result), seq);
    return false;
  }
  return true;
}

void onDataSent(const uint8_t* mac_addr, esp_now_send_status_t status) {
  if (!mac_addr) {
    return;
  }
  Serial.printf("[TX] Envio %s a %02X:%02X:%02X:%02X:%02X:%02X\\n",
                status == ESP_NOW_SEND_SUCCESS ? "OK" : "FAIL",
                mac_addr[0], mac_addr[1], mac_addr[2], mac_addr[3], mac_addr[4], mac_addr[5]);
}

void setupEspNow() {
  WiFi.mode(WIFI_STA);
  WiFi.disconnect();

  esp_wifi_set_promiscuous(true);
  esp_wifi_set_channel(ESPNOW_CHANNEL, WIFI_SECOND_CHAN_NONE);
  esp_wifi_set_promiscuous(false);

  if (esp_now_init() != ESP_OK) {
    Serial.println("[TX] Error inicializando ESP-NOW");
    while (true) {
      delay(500);
    }
  }

  esp_now_register_send_cb(onDataSent);

  esp_now_peer_info_t peerInfo{};
  memcpy(peerInfo.peer_addr, ROBOT_PEER_MAC, 6);
  peerInfo.channel = ESPNOW_CHANNEL;
  peerInfo.encrypt = false;

  if (esp_now_add_peer(&peerInfo) != ESP_OK) {
    Serial.println("[TX] Error agregando peer ESP-NOW");
    while (true) {
      delay(500);
    }
  }
}

}  // namespace

void setup() {
  Serial.begin(BAUDRATE);
  delay(400);
  Serial.println("\\n[TX] ESP32 puente PC->ESP-NOW iniciado");
  printLocalMac();
  setupEspNow();
  Serial.println("[TX] Esperando lineas serial: seq,left,right,alive o left,right");
}

void loop() {
  while (Serial.available() > 0) {
    const char c = static_cast<char>(Serial.read());
    if (c == '\n' || c == '\r') {
      if (g_line.length() > 0) {
        uint16_t seq = 0;
        float left = 0.0f;
        float right = 0.0f;
        uint8_t alive = 1;

        if (parseCsvLine(g_line, seq, left, right, alive)) {
          if (sendPacket(seq, left, right, alive)) {
            Serial.printf("[TX] seq=%u left=%.2f right=%.2f alive=%u\\n", seq, left, right, alive);
          }
        } else {
          Serial.printf("[TX] Linea invalida: %s\\n", g_line.c_str());
        }
      }
      g_line = "";
    } else {
      if (g_line.length() < 120) {
        g_line += c;
      }
    }
  }
}
