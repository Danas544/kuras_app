/* fills.c - what was filled up, for the car's book. This program only writes its own file; "Knygelė" (0x000000C8) reads it and
 * remembers the last number it has taken, so that neither ever writes into the other's folder. */
#include "app.h"
#include "platform/platform.h"

#define EARLIEST 20819u                                /* 2027-01-01, older than this program: the unit's clock is wrong */
#define FILLS 200                                      /* the newest; the book has taken the older ones long ago */
typedef struct { u32 id, day, ml, cents, saved, km; int full; char name[52]; } fill;
static fill g_fill[FILLS];
static u32 g_n, g_series;                               /* the list's own number: the book then sees that one has begun anew */

static void load(void)
{
  char p[340], *t;
  u32 n, k;
  js_arena a;
  js_node *r, *e;
  g_n = 0;
  for (k = 0; k < 2; k++) {
    st_fmt(p, sizeof p, k ? "%s\\fills.json.tmp" : "%s\\fills.json", g_data);
    n = 0;
    if (!(t = pl_read_all(p, &n, 262144))) continue;
    memset(&a, 0, sizeof a);
    r = js_parse(t, n, &a);
    e = r ? js_get(r, "fills") : 0;
    if (e) g_series = js_num(r, "series", 0);
    if (e) for (e = e->child; e && g_n < FILLS; e = e->next) {
      fill *f = &g_fill[g_n];
      f->id = js_num(e, "id", 0); f->day = js_num(e, "d", 0); f->ml = js_num(e, "ml", 0); f->cents = js_num(e, "ct", 0); f->saved = js_num(e, "sv", 0);
      f->km = js_num(e, "km", 0); f->full = js_num(e, "f", 0) == 1; st_copy(f->name, sizeof f->name, js_str(e, "n", ""));
      if (f->id && (!g_n || f->id > g_fill[g_n - 1].id)) g_n++;
    }
    js_free(&a); pl_free(t);
    if (e) return;
    pl_log("the fills cannot be read");
    if (!k) {                                          /* never written over: somebody may still get something out of it */
      char old[340];
      u32 i;
      for (i = 1; i < 100; i++) { st_fmt(old, sizeof old, "%s\\fills-old%u.json", g_data, i); if (!pl_exists(old)) { pl_rename(p, old); break; } }
    }
  }
}

static int save(void)
{
  char p[340];
  st_buf b;
  u32 i; int bad;
  sb_init(&b);
  sb_fmt(&b, "{\"v\":1,\"series\":%u,\"fills\":[", g_series);
  for (i = 0; i < g_n; i++) {
    const fill *f = &g_fill[i];
    sb_fmt(&b, "%s{\"id\":%u,\"d\":%u,\"ml\":%u,\"ct\":%u,\"sv\":%u,\"km\":%u,\"f\":%d,\"n\":", i ? ",\n" : "", f->id, f->day, f->ml, f->cents, f->saved, f->km, f->full);
    sb_json(&b, f->name); sb_str(&b, "}");
  }
  sb_str(&b, "]}\n");
  st_fmt(p, sizeof p, "%s\\fills.json", g_data);
  bad = b.failed || pl_write_all(p, b.p, b.len);
  sb_free(&b);
  return bad;
}

void fills_start(void) { load(); }

int fills_book(void)                                   /* is the book installed: its program lies beside ours */
{
  char p[340];
  u32 i, cut = 0, n = 0;
  for (i = 0; g_data[i]; i++) if (g_data[i] == '\\') { cut = n; n = i; }      /* ...\0x000000C7\data: the one before the last */
  st_copy(p, cut + 1 < sizeof p ? cut + 1 : sizeof p, g_data);
  st_cat(p, sizeof p, "\\" BOOK_ID "\\app\\Knygele.exe");
  return pl_exists(p);
}

const char *fills_add(u32 day, u32 ml, u32 cents, u32 saved, u32 km, int full, const char *name, int sure)
{
  fill f, gone;
  u32 i, n = g_n, now = (u32)pl_unix();
  if (!day || day > 60000 || ml < 100 || ml > 300000 || !cents || cents > 10000000 || saved > cents || km > 2000000) return "That is not a fill.";
  if (day < EARLIEST) return "The unit's date is wrong.";
  if (km && !sure) for (i = g_n; i--; ) if (g_fill[i].km) {      /* a slip of the finger is asked about */
    if (km < g_fill[i].km || km > g_fill[i].km + 1500 + 300 * (day > g_fill[i].day ? day - g_fill[i].day : 0)) return "The odometer does not fit the last one.";
    break;
  }
  if (!g_series) g_series = now ? now : 1;
  memset(&f, 0, sizeof f); memset(&gone, 0, sizeof gone);
  f.id = g_n && g_fill[g_n - 1].id >= now ? g_fill[g_n - 1].id + 1 : now;      /* always higher than the one before, whatever the clock does */
  f.day = day; f.ml = ml; f.cents = cents; f.saved = saved; f.km = km; f.full = full != 0; st_copy(f.name, sizeof f.name, name);
  if (g_n == FILLS) { gone = g_fill[0]; for (i = 1; i < g_n; i++) g_fill[i - 1] = g_fill[i]; g_n--; }
  g_fill[g_n++] = f;
  if (!save()) return 0;
  g_n--;                                               /* it did not happen */
  if (n == FILLS) { for (i = g_n; i; i--) g_fill[i] = g_fill[i - 1]; g_fill[0] = gone; g_n++; }
  return "It could not be saved.";
}
