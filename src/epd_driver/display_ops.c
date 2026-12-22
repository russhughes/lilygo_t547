
#include "display_ops.h"
#include "esp_timer.h"
#include "esp_log.h"
#include "i2s_data_bus.h"
#include "rmt_pulse.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "esp_cpu.h"
#include "soc/gpio_struct.h"
#include "esp_private/gpio.h"
#include "soc/io_mux_reg.h"

#include "config_reg_v2.h"

static epd_config_register_t config_reg;
static bool panel_powered;

/*
 * Write bits directly using the registers.
 * Won't work for some pins (>= 32).
 */
inline static void fast_gpio_set_hi(gpio_num_t gpio_num) {
  GPIO.out_w1ts = (1 << gpio_num);
}

inline static void fast_gpio_set_lo(gpio_num_t gpio_num) {
  GPIO.out_w1tc = (1 << gpio_num);
}

void IRAM_ATTR busy_delay(uint32_t cycles) {
  uint32_t start = esp_cpu_get_cycle_count();
  while ((uint32_t)(esp_cpu_get_cycle_count() - start) < cycles) {
  }
}


inline static void IRAM_ATTR push_cfg_bit(bool bit) {
  gpio_set_level(CFG_CLK, 0);
  if (bit) {
    gpio_set_level(CFG_DATA, 1);
  } else {
    gpio_set_level(CFG_DATA, 0);
  }
  gpio_set_level(CFG_CLK, 1);
}

esp_err_t epd_base_init(uint32_t epd_row_width) {

  /* Power Control Output/Off */
  gpio_func_sel(CFG_DATA, PIN_FUNC_GPIO);
  gpio_func_sel(CFG_CLK, PIN_FUNC_GPIO);
  gpio_func_sel(CFG_STR, PIN_FUNC_GPIO);
  gpio_set_direction(CFG_DATA, GPIO_MODE_OUTPUT);
  gpio_set_direction(CFG_CLK, GPIO_MODE_OUTPUT);
  gpio_set_direction(CFG_STR, GPIO_MODE_OUTPUT);
  fast_gpio_set_lo(CFG_STR);

  config_reg_init(&config_reg);
  push_cfg(&config_reg);

  esp_err_t err = rmt_pulse_init(CKV);
  if (err != ESP_OK) {
    return err;
  }

  // Setup I2S
  // add an offset off dummy bytes to allow for enough timing headroom
  err = i2s_bus_init(epd_row_width + 32);
  if (err != ESP_OK) {
    rmt_pulse_deinit();
  }
  return err;
}

void epd_poweron() {
  if (panel_powered) {
    return;
  }
  i2s_gpio_attach();
  cfg_poweron(&config_reg);
  panel_powered = true;
}

void epd_poweroff() {
  if (!panel_powered) {
    return;
  }
  cfg_poweroff(&config_reg);
  i2s_gpio_detach();
  panel_powered = false;
}

bool epd_is_powered(void) {
  return panel_powered;
}

void epd_base_deinit(){
  epd_poweroff();
  i2s_deinit();
  rmt_pulse_deinit();
}

void epd_start_frame() {
  while (i2s_is_busy() || rmt_busy()) {
  };
  config_reg.ep_mode = true;
  push_cfg(&config_reg);

  pulse_ckv_us(1, 1, true);

  // This is very timing-sensitive!
  config_reg.ep_stv = false;
  push_cfg(&config_reg);
  //busy_delay(240);
  pulse_ckv_us(1000, 100, false);
  config_reg.ep_stv = true;
  push_cfg(&config_reg);
  //pulse_ckv_us(0, 10, true);
  pulse_ckv_us(1, 1, true);
  pulse_ckv_us(1, 1, true);
  pulse_ckv_us(1, 1, true);
  pulse_ckv_us(1, 1, true);

  config_reg.ep_output_enable = true;
  push_cfg(&config_reg);
}

static inline void latch_row() {
  config_reg.ep_latch_enable = true;
  push_cfg(&config_reg);

  config_reg.ep_latch_enable = false;
  push_cfg(&config_reg);
}

void IRAM_ATTR epd_skip() {
  // According to the spec, the OC4 maximum CKV frequency is 200kHz.
  pulse_ckv_ticks(45, 5, false);
}

void IRAM_ATTR epd_output_row(uint32_t output_time_dus) {

  while (i2s_is_busy() || rmt_busy()) {
  };

  fast_gpio_set_hi(STH);

  latch_row();

  pulse_ckv_ticks(output_time_dus, 50, false);

  i2s_start_line_output();
  i2s_switch_buffer();
}

void epd_end_frame() {
  while (i2s_is_busy() || rmt_busy()) {
  }
  config_reg.ep_stv = false;
  push_cfg(&config_reg);
  pulse_ckv_us(1, 1, true);
  pulse_ckv_us(1, 1, true);
  pulse_ckv_us(1, 1, true);
  pulse_ckv_us(1, 1, true);
  pulse_ckv_us(1, 1, true);
  config_reg.ep_mode = false;
  push_cfg(&config_reg);
  pulse_ckv_us(0, 10, true);
  config_reg.ep_output_enable = false;
  push_cfg(&config_reg);
  pulse_ckv_us(1, 1, true);
  pulse_ckv_us(1, 1, true);
  pulse_ckv_us(1, 1, true);
}

void IRAM_ATTR epd_switch_buffer() { i2s_switch_buffer(); }
uint8_t IRAM_ATTR *epd_get_current_buffer() {
  return (uint8_t *)i2s_get_current_buffer();
};
