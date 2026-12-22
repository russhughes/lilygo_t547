/**
 * epdiy by Valentin Roland and contributors, GNU LGPL v3. Modified by
 * Russ Hughes for T547 on 2025-04-12 and 2026-12-21. See epd_driver/README.md.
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

// Copy only requested pixels after a successful write. At odd boundaries
// the other nibble of the same byte may still contain a pending change.
static void commit_area(t547_obj_t *self, EpdRect area)
{
  for (int l = area.y; l < area.y + area.height; l++)
  {
    if (self->dirty_lines[l] > 0)
    {
      uint8_t *lfb = self->front_fb + EPD_WIDTH / 2 * l;
      uint8_t *lbb = self->back_fb + EPD_WIDTH / 2 * l;

      for (int x = area.x; x < area.x + area.width; x++)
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

  commit_area(self, diff_area);
  return err;
}

// Store one transition byte per changed pixel in the existing difference
// buffer. Initialize a row only on its first change, so overlapping regions
// cannot erase each other. The outer crop limits transport, not which pixels
// will receive drive pulses.
static EpdRect prepare_regions(t547_obj_t *self, const EpdRect *areas, size_t count)
{
  int left = EPD_WIDTH, top = EPD_HEIGHT, right = 0, bottom = 0;
  memset(self->dirty_lines, 0, EPD_HEIGHT * sizeof(bool));
  for (size_t i = 0; i < count; ++i)
  {
    EpdRect a = areas[i];
    EpdRect r = inverse_rotated_area(a.x, a.y, a.width, a.height);
    for (int y = r.y; y < r.y + r.height; ++y)
    {
      int row = y * EPD_WIDTH;
      uint8_t *diff = self->difference_fb + row;
      for (int x = r.x; x < r.x + r.width; ++x)
      {
        int offset = (row + x) / 2;
        int shift = (x & 1) * 4;
        uint8_t from = (self->back_fb[offset] >> shift) & 15;
        uint8_t to = (self->front_fb[offset] >> shift) & 15;
        if (from == to)
          continue;

        if (!self->dirty_lines[y])
        {
          memset(diff, EPD_DIFF_SKIP, EPD_WIDTH);
          self->dirty_lines[y] = true;
          if (y < top)
            top = y;
          if (y >= bottom)
            bottom = y + 1;
        }
        diff[x] = (to << 4) | from;
        if (x < left)
          left = x;
        if (x >= right)
          right = x + 1;
      }
    }
  }
  if (!right)
    return (EpdRect){0};
  return (EpdRect){left, top, right - left, bottom - top};
}

enum EpdDrawError epd_hl_update_regions(t547_obj_t *self, const EpdRect *areas, size_t count)
{
  if (!count)
    return EPD_DRAW_SUCCESS;

  // Validate the entire batch before even the startup clear. Subtraction
  // avoids overflow for large positive coordinates supplied by the caller.
  int width = epd_rotated_display_width();
  int height = epd_rotated_display_height();
  for (size_t i = 0; i < count; ++i)
  {
    EpdRect r = areas[i];
    if (r.x < 0 || r.y < 0 || r.width <= 0 || r.height <= 0 ||
        r.x > width - r.width || r.y > height - r.height)
      return EPD_DRAW_INVALID_CROP;
  }
  if (!self->panel_known)
    clear_panel(self);

  EpdRect crop = prepare_regions(self, areas, count);
  if (!crop.width)
    return EPD_DRAW_SUCCESS;

  enum EpdDrawError err = epd_draw_base(epd_full_screen(), self->difference_fb, crop,
      MODE_GL16 | MODE_PACKING_1PPB_DIFFERENCE | MODE_SPARSE_DIFFERENCE,
      self->temp, self->dirty_lines, self->waveform);
  if (err != EPD_DRAW_SUCCESS)
  {
    self->panel_known = false;
    return err;
  }
  for (size_t i = 0; i < count; ++i)
  {
    EpdRect r = areas[i];
    commit_area(self, inverse_rotated_area(r.x, r.y, r.width, r.height));
  }
  return EPD_DRAW_SUCCESS;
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
