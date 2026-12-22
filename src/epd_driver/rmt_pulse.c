#include "rmt_pulse.h"

#include "driver/rmt_tx.h"

static rmt_channel_handle_t pulse_channel;
static rmt_encoder_handle_t pulse_encoder;
static rmt_symbol_word_t pulse_symbol;
static volatile bool pulse_done = true;

static bool IRAM_ATTR pulse_finished(rmt_channel_handle_t channel,
                                     const rmt_tx_done_event_data_t *event,
                                     void *context) {
  pulse_done = true;
  return false;
}

esp_err_t rmt_pulse_init(gpio_num_t pin) {
  const rmt_tx_channel_config_t config = {
    .gpio_num = pin,
    .clk_src = RMT_CLK_SRC_APB,
    .resolution_hz = 10000000,
    .mem_block_symbols = 64,
    .trans_queue_depth = 1,
    .intr_priority = 3,
  };
  esp_err_t err = rmt_new_tx_channel(&config, &pulse_channel);
  if (err != ESP_OK) {
    return err;
  }

  const rmt_copy_encoder_config_t encoder_config = {};
  err = rmt_new_copy_encoder(&encoder_config, &pulse_encoder);
  if (err == ESP_OK) {
    const rmt_tx_event_callbacks_t callbacks = {.on_trans_done = pulse_finished};
    err = rmt_tx_register_event_callbacks(pulse_channel, &callbacks, NULL);
  }
  if (err == ESP_OK) {
    err = rmt_enable(pulse_channel);
  }
  if (err != ESP_OK) {
    if (pulse_encoder != NULL) {
      rmt_del_encoder(pulse_encoder);
      pulse_encoder = NULL;
    }
    rmt_del_channel(pulse_channel);
    pulse_channel = NULL;
  }

  return err;
}

void rmt_pulse_deinit(void) {
  rmt_disable(pulse_channel);
  rmt_del_encoder(pulse_encoder);
  rmt_del_channel(pulse_channel);
  pulse_encoder = NULL;
  pulse_channel = NULL;
  pulse_done = true;
}

void IRAM_ATTR pulse_ckv_ticks(uint16_t high_time_ticks,
                              uint16_t low_time_ticks, bool wait) {
  while (!pulse_done) {
  }

  // A zero high time requests a single high pulse of low_time_ticks.
  pulse_symbol = (rmt_symbol_word_t) {
    .level0 = 1,
    .duration0 = high_time_ticks ? high_time_ticks : low_time_ticks,
    .level1 = 0,
    .duration1 = high_time_ticks ? low_time_ticks : 0,
  };
  const rmt_transmit_config_t tx_config = {0};
  pulse_done = false;
  ESP_ERROR_CHECK(rmt_transmit(pulse_channel, pulse_encoder, &pulse_symbol,
                               sizeof(pulse_symbol), &tx_config));
  while (wait && !pulse_done) {
  }
}

void IRAM_ATTR pulse_ckv_us(uint16_t high_time_us, uint16_t low_time_us,
                            bool wait) {
  pulse_ckv_ticks(10 * high_time_us, 10 * low_time_us, wait);
}

bool IRAM_ATTR rmt_busy(void) {
  return !pulse_done;
}
