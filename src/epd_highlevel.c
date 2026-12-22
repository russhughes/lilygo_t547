/**
 * High-level API implementation for epdiy.
 */

#include "py/runtime.h"
#include "t547.h"
#include "epd_highlevel.h"
#include <assert.h>
#include <esp_types.h>
#include <string.h>
#include <esp_heap_caps.h>
#include <esp_log.h>

#ifndef _swap_int
#define _swap_int(a, b) \
  {                     \
    int t = a;          \
    a = b;              \
    b = t;              \
  }
#endif

static const int fb_size = EPD_WIDTH / 2 * EPD_HEIGHT;

uint8_t *epd_hl_get_framebuffer(t547_obj_t *self)
{
  assert(self != NULL);
  return self->front_fb;
}

enum EpdDrawError epd_hl_update_screen(t547_obj_t *self, enum EpdDrawMode mode, int temperature)
{
  return epd_hl_update_area(self, mode, temperature, epd_full_screen());
}

static EpdRect inverse_rotated_area(int x, int y, int w, int h)
{
  // If partial update uses full screen do not rotate anything
  if (!(x == 0 && y == 0 && EPD_WIDTH == w && EPD_HEIGHT == h))
  {
    // invert the current display rotation
    switch (epd_get_rotation())
    {
    // 0 landscape: Leave it as is
    case EPD_ROT_LANDSCAPE:
      break;
    // 1 90 ° clockwise
    case EPD_ROT_PORTRAIT:
      _swap_int(x, y);
      _swap_int(w, h);
      x = EPD_WIDTH - x - w;
      break;

    case EPD_ROT_INVERTED_LANDSCAPE:
      // 3 180°
      x = EPD_WIDTH - x - w;
      y = EPD_HEIGHT - y - h;
      break;

    case EPD_ROT_INVERTED_PORTRAIT:
      // 3 270 °
      _swap_int(x, y);
      _swap_int(w, h);
      y = EPD_HEIGHT - y - h;
      break;
    }
  }

  EpdRect rotated = {
      x, y, w, h};
  return rotated;
}

static void clear_panel(t547_obj_t *self)
{
  epd_clear();
  memset(self->back_fb, 0xFF, fb_size);
  self->panel_known = true;
}

enum EpdDrawError epd_hl_update_area(t547_obj_t *self, enum EpdDrawMode mode, int temperature, EpdRect area)
{
  assert(self != NULL);

  bool previously_white = false;
  bool previously_black = false;
  area = inverse_rotated_area(area.x, area.y, area.width, area.height);
  if (area.x < 0 || area.y < 0 || area.width < 0 || area.height < 0)
  {
    return EPD_DRAW_INVALID_CROP;
  }

  // An e-paper panel retains its image across a reset. Establish a white
  // baseline before comparing buffers, even when the first image is white.
  if (!self->panel_known)
  {
    clear_panel(self);
  }

  // FIXME: use crop information here, if available
  EpdRect diff_area = epd_difference_image_cropped(
      self->front_fb,
      self->back_fb,
      area,
      self->difference_fb,
      self->dirty_lines,
      &previously_white,
      &previously_black);

  if (diff_area.height == 0 || diff_area.width == 0)
  {
    return EPD_DRAW_SUCCESS;
  }

  enum EpdDrawError err;
  if (previously_white)
  {
    err = epd_draw_base(epd_full_screen(), self->front_fb, diff_area, MODE_PACKING_2PPB | PREVIOUSLY_WHITE | mode, temperature, self->dirty_lines, self->waveform);
  }
  else if (previously_black)
  {
    err = epd_draw_base(epd_full_screen(), self->front_fb, diff_area, MODE_PACKING_2PPB | PREVIOUSLY_BLACK | mode, temperature, self->dirty_lines, self->waveform);
  }
  else
  {
    err = epd_draw_base(epd_full_screen(), self->difference_fb, diff_area, MODE_PACKING_1PPB_DIFFERENCE | mode, temperature, self->dirty_lines, self->waveform);
  }

  if (err != EPD_DRAW_SUCCESS)
  {
    self->panel_known = false;
    return err;
  }

  for (int l = diff_area.y; l < diff_area.y + diff_area.height; l++)
  {
    if (self->dirty_lines[l] > 0)
    {
      uint8_t *lfb = self->front_fb + EPD_WIDTH / 2 * l;
      uint8_t *lbb = self->back_fb + EPD_WIDTH / 2 * l;

      for (int x = diff_area.x; x < diff_area.x + diff_area.width; x++)
      {
        if (x % 2)
        {
          *(lbb + x / 2) = (*(lfb + x / 2) & 0xF0) | (*(lbb + x / 2) & 0x0F);
        }
        else
        {
          *(lbb + x / 2) = (*(lfb + x / 2) & 0x0F) | (*(lbb + x / 2) & 0xF0);
        }
      }
    }
  }
  return err;
}

void epd_hl_set_all_white(t547_obj_t *self)
{
  assert(self != NULL);
  memset(self->front_fb, 0xFF, fb_size);
}

void epd_fullclear(t547_obj_t *self)
{
  assert(self != NULL);
  clear_panel(self);
  epd_hl_set_all_white(self);
}
