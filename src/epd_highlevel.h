#pragma once

/**
 * @file epd_highlevel.h
 * @brief Framebuffer updates for the T547 display object.
 *
 * The T547 constructor allocates the framebuffers and selects a waveform.
 * Use epd_init() to initialize the hardware, draw into the front framebuffer,
 * and call epd_poweron() before updating the panel. The first update clears
 * the panel to white when its previous contents are unknown.
 *
 * Drawing colors use the upper four bits of an 8-bit grayscale value.
 */

#ifdef __cplusplus
extern "C" {
#endif

#include "t547.h"
#include "epd_driver.h"
#include <stdint.h>

/// Get a reference to the front framebuffer.
/// Use this to draw on the framebuffer before updating the screen with `epd_hl_update_screen()`.
uint8_t* epd_hl_get_framebuffer(t547_obj_t *self);

/**
 * Update the EPD screen to match the content of the front frame buffer.
 * Prior to this, power to the display must be enabled via `epd_poweron()`
 * and should be disabled afterwards if no immediate additional updates follow.
 *
 * @param self: A reference to the `t547_obj_t` object.
 * @param mode: The update mode to use.
 * 		Additional mode settings like the framebuffer format or
 * 		previous display state are determined by the driver and must not be supplied here.
 * 		In most cases, one of `MODE_GC16` and `MODE_GL16` should be used.
 * @param temperature: Environmental temperature of the display in °C.
 * @returns `EPD_DRAW_SUCCESS` on success, a combination of error flags otherwise.
 */
enum EpdDrawError epd_hl_update_screen(t547_obj_t *self, enum EpdDrawMode mode, int temperature);

/**
 * Update an area of the screen to match the content of the front framebuffer.
 * Supplying a small area to update can speed up the update process.
 * Prior to this, power to the display must be enabled via `epd_poweron()`
 * and should be disabled afterwards if no immediate additional updates follow.
 *
 * @param self: A reference to the `t547_obj_t` object.
 * @param mode: See `epd_hl_update_screen()`.
 * @param temperature: Environmental temperature of the display in °C.
 * @param area: Area of the screen to update.
 * @returns `EPD_DRAW_SUCCESS` on success, a combination of error flags otherwise.
 */
enum EpdDrawError epd_hl_update_area(t547_obj_t *self, enum EpdDrawMode mode, int temperature, EpdRect area);

/// Refresh only changed pixels in the union of the given rectangles in one
/// GL16 sequence. Coordinates use the current orientation. Overlap is allowed.
enum EpdDrawError epd_hl_update_regions(t547_obj_t *self, const EpdRect *areas, size_t count);

/**
 * Reset the front framebuffer to a white state.
 *
 * @param self: A reference to the `t547_obj_t` object.
 */
void epd_hl_set_all_white(t547_obj_t *self);

/**
 * Flash the powered panel to white and reset both framebuffers.
 */
void epd_fullclear(t547_obj_t *self);

#ifdef __cplusplus
}
#endif
