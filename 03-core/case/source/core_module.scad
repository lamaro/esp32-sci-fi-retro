// ============================================================================
// Core module: case for a Raspberry Pi 3 (B or B+) with the same 1.44" ST7735S
// LCD as the console, driven from the Pi's GPIO. Same wedge, panel angle and
// height as the console (01-console), wider and deeper, so the modules line up.
// Original design.
//
// Units: mm.  Axes (seen from the front):
//   X = width, left to right
//   Y = depth, Y = 0 is the front
//   Z = height, Z = 0 is the top face of the base (= bottom edge of the shell)
//
// The Pi lies flat with its USB/Ethernet end at the back, the power/HDMI/audio
// edge facing the right side and the microSD end at the front. Every port stays
// just inside the walls, so the shell is simply lowered over the board.
//
// Parameter tags:
//   [MEASURE] taken from the Pi 3 mechanical drawing or estimated: check it
//             with calipers on your board before printing.
//
// Parts (choose with `part`):
//   shell    wedge + panel + lid. Print standing on its open bottom edge,
//            no supports needed.
//   base     bottom plate with standoffs for the Pi. No supports.
//   retainer bracket that holds the LCD from behind. No supports.
//   switch_carrier (controls) cup that holds the push button under the lid. Print top face down.
//   knob           (controls) knob for the pot.
//   buzzer_clamp   (controls) bar that holds the buzzer module against the back wall.
//   assembly everything assembled, with ghost parts to check for collisions.
//   check    shows only the collisions (empty = no collisions).
// ============================================================================

/* [View] */
part = "assembly"; // [assembly, shell, base, retainer, switch_carrier, knob, buzzer_clamp, check]
ghosts = true;
cutaway = false;
check_what = "all"; // [all, pi_vs_case, lcd_vs_case, fan_vs_case, lcd_vs_pi, fan_vs_pi, base_vs_shell, ctrl_vs_case, ctrl_vs_pi]
// Controls version: a knob (potentiometer) and a push button on the right of the
// lid, a buzzer behind the back wall.
controls = false;

/* [Case] */
W = 69;          // outer width: Pi + 2 mm on the port side + 6 mm for the columns on the left
D = 103;         // outer depth: the Pi sits back so the LCD retainer clears its DSI connector
H = 60;          // outer height of the shell (same as the console)
lip_h = 10;      // vertical front lip (same as the console)
slope_a = 60;    // panel angle from the desk (same as the console)
wall = 2.6;
base_t = 3.2;
plinth = 1.5;
corner_ch = 4;
fit = 0.3;

/* [Raspberry Pi 3] */
// Pi frame: px along the 85 mm side (0 = microSD end), py across (0 = power/HDMI edge).
pi_pcb = [85, 56, 1.4];
pi_corner_r = 3;
pi_hole_px = [3.5, 61.5];
pi_hole_py = [3.5, 52.5];
pi_hole_d = 2.75;
pi_under = 5;                  // standoff height = underside of the PCB above the base
pi_side_gap = 2;               // power/HDMI edge to the inner right wall (ports stick out side_over, so ~1 mm clear)
pi_back_gap = 0.6;             // USB/Ethernet mouths to the inner back wall
port_over = 2.1;               // [MEASURE] how far USB/Ethernet stick out past the PCB end
side_over = 1.0;               // [MEASURE] how far micro-USB/HDMI stick out past the PCB edge
// back ports: [py center, width, height above the PCB, depth]
pi_eth  = [10.25, 15.9, 13.5, 21.0];
pi_usb  = [[29.0, 13.1, 16.0, 17.5], [47.0, 13.1, 16.0, 17.5]];
// side ports: [px center, width, height above the PCB]
pi_musb = [10.6, 8.0, 3.0];
pi_hdmi = [32.0, 15.0, 6.5];
pi_audio = [53.5, 6.0];        // px center, diameter
pi_gpio = [32.5, 52.5];        // header center (2 x 20, 2.54 pitch)
gpio_h = 8.5;
dupont_len = 20;               // female Dupont + start of the wire above the header
pi_sd = [28, 12, 2.5];         // [MEASURE] microSD: py center, width, how far the card sticks out
pi_leds_py = [8.0, 11.5];      // [MEASURE] PWR and ACT LEDs at the microSD end
heatsink = [14, 14, 8];        // on the SoC
pi_soc = [29, 32];             // [MEASURE] SoC center (px, py)

/* [Fan] */
fan = true;                    // 30 x 30 x 10 mm 5 V fan under the lid grille
fan_s = 30;
fan_t = 10;
fan_hole = 24;                 // hole spacing
fan_c = [W/2, 70];             // fan center (X, Y)

/* [LCD] */
lcd_pcb = [44, 30, 1.6];
lcd_rot = -90;
lcd_glass = [36, 28];
lcd_lit_top = 13;
lcd_glass_t = 3.8;
lcd_view = [26, 28];
lcd_glass_top = lcd_pcb.x - 0.7 - lcd_glass.x;
lcd_view_off = [0, lcd_pcb.x/2 - lcd_lit_top - lcd_view.y/2];
lcd_pos = 33;
lcd_x_off = 0;
lcd_conn_len = 20.3;
lcd_back = 14;

/* [Controls] */
// Everything hangs from the lid only through holes: the pot is held by its own
// M7 nut, the switch by a printed carrier screwed from the top, so the shell
// still prints without supports.
ctrl_x = W - 11.5;             // X of the knob and the button
pot_y = 47;                    // knob, front right of the lid
btn_y = 86;                    // button, back right of the lid (the fan sits between them)
sw_body = [12, 12, 3.6];       // [MEASURE] 12 x 12 tact switch, body height without the stem
sw_in = sw_body.x + 0.6;
cap_d = 12.7;                  // [MEASURE] round cap, widest part
cap_h = 8.5;                   // [MEASURE] cap top above the switch body top, with the cap pressed on
cap_out = 3;                   // how far the cap stands above the lid
car_floor = 1.6;
car_ear = 10.5;                // carrier screws at btn_y +- this
pot_body = 16;                 // [MEASURE] pot body diameter (16 mm pot)
pot_depth = 7;                 // [MEASURE] pot body depth under the lid (metal can + wafer)
pot_hole = 7.4;                // M7 bushing
knob_d = 16;
knob_h = 12;
shaft_d = 6.0;                 // knurled shaft: printed tight, pressed on
buz_pcb = [18.7, 15.6, 1.6];   // [MEASURE] buzzer module: width, height, thickness (pins on the right edge)
buz_can = [12, 9.5];           // [MEASURE] buzzer diameter, height
buz_edge = 7.4;                // [MEASURE] buzzer center from the board edge opposite the pins
buz_c = [20, 44];              // buzzer center on the back wall (X, Z)
buz_bosses = [[-14.5, 9], [14.5, -11]];   // clamp screws around buz_c (diagonal, clear of the board, the pins and the lid)

/* [Decoration] */
plate_h = 1.0;
bez_w = 3.5;
bez_h = 3.2;
back_label = "";
font = "Liberation Sans:style=Bold";
relief = 1.0;

/* [Hidden] */
$fn = 48;
eps = 0.01;

// ---------------------------------------------------------------- derived values
L_slope = (H - lip_h) / sin(slope_a);
y_top   = (H - lip_h) / tan(slope_a);

pi_y0  = D - wall - pi_back_gap - pi_pcb.x - port_over;   // Y of the microSD end
pi_xr  = W - wall - pi_side_gap;                          // X of the power/HDMI edge
pi_top = pi_under + pi_pcb.z;
function pi_p(px, py) = [pi_xr - py, pi_y0 + px];         // Pi frame -> case XY
pi_holes = [for (a = pi_hole_px, b = pi_hole_py) pi_p(a, b)];

col_d = 6;
// Three screw columns: both front corners and the back left. The back right corner
// is taken by the Ethernet jack; the base rim holds that corner in place.
col_pos = [
  [wall + col_d/2 - 0.6,     wall + col_d/2 - 0.6],
  [W - wall - col_d/2 + 0.6, wall + col_d/2 - 0.6],
  [wall + col_d/2 - 0.6,     D - wall - col_d/2 + 0.6]
];
feet_pos = [[14, 14], [W-14, 14], [14, D-14], [W-14, D-14]];
rim_h = 2;

lcd_c = [W/2 + lcd_x_off, lcd_pos];
vc = lcd_c + lcd_view_off;
fh = lcd_glass_t + lcd_pcb.z;
lcd_in = [lcd_pcb.x/2 + fit, lcd_pcb.y/2 + fit];
boss_r = 2.8;
boss_x = lcd_in.x + 1.6 + boss_r - 0.2;
boss_y = 12;
hook_w = lcd_in.y - lcd_conn_len/2 - 0.6;

// port openings
eth_win = [pi_eth[1] + 0.2, pi_eth[2] + 2.5];
usb_win_py = [pi_usb[0][0] - 7.5, pi_usb[1][0] + 8.5];
usb_win_h = pi_usb[0][2] + 2.5;
win_z0 = pi_top - 1;
musb_win = [14, 11];
hdmi_win = [24, 14];
audio_win = 10;

// ---------------------------------------------------------------- helpers
module profile2d(ext=0)
  polygon([[0,-ext],[0,lip_h],[y_top,H],[D,H],[D,-ext]]);

module footprint2d(o=0)
  offset(delta=o) polygon([[corner_ch,0],[W-corner_ch,0],[W,corner_ch],[W,D],[0,D],[0,corner_ch]]);

module along_x(x0, x1) translate([x0,0,0]) rotate([90,0,90]) linear_extrude(x1-x0) children();

module on_panel() translate([0,0,lip_h]) rotate([slope_a,0,0]) children();

module rrect(s, r) offset(r) offset(-r) square(s, center=true);
module chrect(s, c) polygon([
  [-s.x/2+c,-s.y/2],[s.x/2-c,-s.y/2],[s.x/2,-s.y/2+c],[s.x/2,s.y/2-c],
  [s.x/2-c,s.y/2],[-s.x/2+c,s.y/2],[-s.x/2,s.y/2-c],[-s.x/2,-s.y/2+c]]);

module ch_extrude(h, c) hull() {
  linear_extrude(h - c) children();
  translate([0,0,h-c-eps]) linear_extrude(c+eps) offset(delta=-c) children();
}

module ch_along_x(x0, h, c) hull() {
  along_x(x0, x0 + h - c) children();
  along_x(x0 + h - c - eps, x0 + h) offset(delta=-c) children();
}

module stripes2d(size, w=3.0, pitch=6.0, ang=45) intersection() {
  square(size, center=true);
  rotate(ang) for (i = [-30:30]) translate([i*pitch, 0]) square([w, 300], center=true);
}

module hex_bolt(d=5.6, h=1.6) difference() {
  union() {
    cylinder(d=d + 1.4, h=0.5);
    cylinder(d=d, h=h, $fn=6);
  }
  translate([0, 0, h - 0.7]) cylinder(d=d*0.42, h=1, $fn=6);
}

// on the outer face of the back wall: x = X, y = Z
module on_back() translate([0, D, 0]) rotate([90, 0, 180]) mirror([1, 0, 0]) children();
// on the outer face of the right wall: x = Y, y = Z
module on_right() translate([W, 0, 0]) rotate([90, 0, 90]) children();

// ---------------------------------------------------------------- controls
sw_top_d = max(cap_h - cap_out - wall, 0);   // switch top below the inner face of the lid
sw_back_d = sw_top_d + sw_body.z;
car_t = sw_back_d + car_floor;
car_out = sw_in + 3.2;

// Cup for the switch, in "depth" coordinates (z = 0 is the face against the lid).
// Square pocket open towards the lid: drop the switch in with its legs through the
// side slots, then screw the cup under the lid. The floor sets the height and
// takes the push; the round cap goes through the hole in the lid.
module switch_carrier() difference() {
  union() {
    translate([-car_out/2, -car_out/2, 0]) cube([car_out, car_out, car_t]);
    linear_extrude(2.5) hull() for (s = [-1, 1]) translate([0, s*car_ear]) circle(r=3);
  }
  translate([-sw_in/2, -sw_in/2, -1]) cube([sw_in, sw_in, sw_back_d + 1]);
  translate([0, 0, -1]) cylinder(d=cap_d + 0.7, h=sw_top_d + 1 + eps);                   // room for the round cap
  for (m = [0, 1]) mirror([m, 0, 0]) translate([sw_in/2 - 1.2, -3.6, -1]) cube([5, 7.2, car_t + 2]);   // legs
  for (s = [-1, 1]) translate([0, s*car_ear, -1]) cylinder(d=1.8, h=5);
}
module carrier_placed() translate([ctrl_x, btn_y, H - wall]) mirror([0, 0, 1]) switch_carrier();

module knob() difference() {
  union() {
    cylinder(d=knob_d + 2, h=2);
    cylinder(d=knob_d, h=knob_h - 1);
    translate([0, 0, knob_h - 1 - eps]) cylinder(d1=knob_d, d2=knob_d - 2, h=1 + eps);
  }
  for (i = [0:17]) rotate(i*20) translate([knob_d/2 + 0.35, 0, 3]) cylinder(d=1.6, h=knob_h, $fn=12);
  translate([0, -0.6, knob_h - 0.8]) cube([knob_d/2 + 1, 1.2, 1]);              // pointer line on top
  translate([knob_d/2 - 0.4, -0.6, -1]) cube([3, 1.2, 4]);                       // and a notch in the skirt
  translate([0, 0, -1]) cylinder(d=shaft_d, h=knob_h - 1.5 + 1);
  translate([0, 0, -1]) cylinder(d=12.6, h=1 + 2.4);                             // room for the M7 nut
}
module knob_placed() translate([ctrl_x, pot_y, H + 0.5]) knob();

// Buzzer: locating ring around the buzzer, two bosses for the clamp bar. Bosses are
// teardrops so they print sticking out of the back wall without supports.
buz_wy = D - wall;
buz_blen = buz_can[1] + buz_pcb.z;
module teardrop(d) hull() { circle(d=d); translate([0, -d/2*sqrt(2)]) square(0.01, center=true); }
module buz_mount() {
  translate([buz_c.x, buz_wy + eps, buz_c.y]) rotate([90, 0, 0])
    linear_extrude(2) difference() { circle(d=buz_can[0] + 3.4); circle(d=buz_can[0] + 0.6); }
  for (b = buz_bosses) translate([buz_c.x + b.x, buz_wy + eps, buz_c.y + b.y]) rotate([90, 0, 0])
    linear_extrude(buz_blen + eps) teardrop(5.6);
}
module buz_cuts() {
  for (b = buz_bosses) translate([buz_c.x + b.x, buz_wy - buz_blen - eps, buz_c.y + b.y]) rotate([-90, 0, 0])
    cylinder(d=1.8, h=8);
  for (i = [-2:2], j = [-2:2]) let(p = [i*2.6 + (j % 2 == 0 ? 0 : 1.3), j*2.25])
    if (norm(p) < 5) translate([buz_c.x + p.x, D - wall - 1, buz_c.y + p.y]) rotate([-90, 0, 0])
      cylinder(d=1.7, h=wall + 3, $fn=16);
}
module buz_clamp2d() difference() {
  hull() for (b = buz_bosses) translate(b) circle(r=3.2);
  for (b = buz_bosses) translate(b) circle(d=2.3);
}
module buzzer_clamp() linear_extrude(2.5) buz_clamp2d();
// rotate([90,0,0]) maps 2D y to +Z, so the 2D layout matches buz_mount()
module buz_clamp_placed() translate([buz_c.x, buz_wy - buz_blen, buz_c.y]) rotate([90, 0, 0]) buzzer_clamp();

// ---------------------------------------------------------------- shell
module shell_outer() intersection() {
  along_x(0, W) profile2d(0);
  translate([0,0,-1]) linear_extrude(H+2) footprint2d(0);
}

module cavity() intersection() {
  along_x(wall, W-wall) offset(delta=-wall) profile2d(12);
  translate([0,0,-14]) linear_extrude(H+16) footprint2d(-wall);
}

module case_columns() intersection() {
  for (p = col_pos) translate([p.x, p.y, 0]) cylinder(d=col_d, h=H);
  shell_outer();
}

// panel layout (panel coordinates)
bz_out = lcd_view.x + 1.2 + 2*bez_w;
pb = 5.5;
p_bolts = [[pb, pb], [W-pb, pb], [pb, L_slope-pb], [W-pb, L_slope-pb]];
bz_top = vc.y + bz_out/2;
bz_bot = vc.y - bz_out/2;
row_y = (bz_top + L_slope)/2;
btn_x = [for (i = [-2:2]) W/2 + i*8];
rib_x = [for (i = [0:2]) W/2 - bz_out/2 - 2.4 - i*4];   // vertical ribs beside the bezel (left; the right is mirrored)

module panel_decor() on_panel() {
  translate([W/2, L_slope/2]) ch_extrude(plate_h, 0.5) chrect([W-6, L_slope-5], 4);
  translate([vc.x, vc.y]) {
    ch_extrude(plate_h + 1.6, 0.6) chrect([bz_out, bz_out], 4);
    ch_extrude(plate_h + bez_h, 1.0) chrect([bz_out - 4, bz_out - 4], 3);
  }
  for (p = p_bolts) translate(p) hex_bolt(4.2, plate_h + 1.4);
  for (x = btn_x) translate([x, row_y]) ch_extrude(plate_h + 1.8, 0.6) circle(d=5);
  for (x = rib_x, m = [0, 1]) translate([m ? W - x : x, vc.y])
    ch_extrude(plate_h + 1.2, 0.5) square([1.8, bz_out - 6], center=true);
}

module panel_cuts() on_panel() {
  m = 0.6;
  v = [lcd_view.x + 2*m, lcd_view.y + 2*m];
  translate([vc.x, vc.y, 0]) {
    translate([-v.x/2, -v.y/2, -wall - 1]) cube([v.x, v.y, wall + 1 + eps]);
    hull() {
      translate([-v.x/2, -v.y/2, -eps]) cube([v.x, v.y, eps]);
      translate([-v.x/2 - 1.6, -v.y/2 - 1.6, plate_h + bez_h]) cube([v.x + 3.2, v.y + 3.2, eps]);
    }
  }
  sh = bz_bot - 1.2 - 3;
  if (sh > 1.5) translate([W/2, 3 + sh/2, plate_h - 0.6]) linear_extrude(1) stripes2d([W - 2*pb - 8, sh], 2.2, 4.4);
  for (x = btn_x) translate([x, row_y, plate_h - 0.6])
    difference() { cylinder(d=6.6, h=1); translate([0,0,-1]) cylinder(d=5, h=3); }
}

module lcd_mount() on_panel() translate([lcd_c.x, lcd_c.y, -wall]) rotate([0, 0, lcd_rot]) {
  mirror([0,0,1]) {
    linear_extrude(fh) difference() {
      translate([-lcd_in.x - 1.6, -lcd_in.y - 1.6]) square([2*lcd_in.x + 3.2, 2*lcd_in.y + 3.2]);
      translate([-lcd_in.x, -lcd_in.y]) square([2*lcd_in.x, 2*lcd_in.y]);
      translate([-lcd_in.x - 2, -lcd_in.y + hook_w]) square([4, 2*lcd_in.y - 2*hook_w]);
    }
    for (s = [-1, 1]) translate([-lcd_in.x - 1.6, s > 0 ? lcd_in.y - hook_w : -lcd_in.y - 1.6, fh])
      cube([1.6 + fit + 2, hook_w + 1.6, 1.2]);
    for (s = [-1, 1]) translate([boss_x, s*boss_y, 0]) cylinder(r=boss_r, h=fh);
  }
}

// Solid ledge under the LCD frame (as on the console), but its underside is a
// 45° slope from the front wall so it clears the front of the Pi and the
// microSD card, and still prints without supports.
module lcd_ledge() intersection() {
  on_panel() translate([lcd_c.x - lcd_in.y - 1.6, -30, -wall - fh])
    cube([2*lcd_in.y + 3.2, 30 + lcd_c.y - lcd_in.x - 1.6, fh + eps]);
  cavity();
  along_x(-1, W + 1) polygon([[-1, 8 - wall - 1], [D + 20, D + 20 + 8 - wall], [-1, D + 30]]);
}

roof_ch = 8;
module roof_gussets() intersection() {
  translate([0, D, 0]) rotate([90, 0, 0]) linear_extrude(D) for (m = controls ? [0] : [0, 1])
    translate([m*W, 0]) mirror([m, 0])
      polygon([[wall - eps, H - wall + eps], [wall + roof_ch, H - wall + eps], [wall - eps, H - wall - roof_ch]]);
  along_x(0, W) profile2d(0);
}

module lcd_mount_holes() on_panel() translate([lcd_c.x, lcd_c.y, -wall]) rotate([0, 0, lcd_rot]) mirror([0,0,1])
  for (s = [-1, 1]) translate([boss_x, s*boss_y, -wall + 0.8]) cylinder(d=1.8, h=wall - 0.8 + fh + 1);

// Sides: the lower band is functional (ports on the right, intake vents on the
// left); the armor plate, ribs and bolts sit above it, identical on both sides.
plate_z0 = 22;
side_bolts = [[y_top + 8, plate_z0 + 5], [D - 11, plate_z0 + 5], [D - 11, H - 11], [y_top + 8, H - 11]];
module side_relief() {
  ch_along_x(W - eps, relief + eps, 0.6) intersection() {
    offset(delta=-6) profile2d(0);
    translate([-1, plate_z0]) square([D + 2, H]);
  }
  for (y = [y_top - 6 : 4.2 : y_top + 6.6]) ch_along_x(W + relief - eps, 1.2 + eps, 0.5)
    translate([y, plate_z0 + 3]) square([1.8, H*0.34]);
  for (p = side_bolts)
    translate([W + relief - eps, p[0], p[1]]) rotate([0, 90, 0]) hex_bolt(5, 1.4);
}

// raised chamfered frames around the right-side ports
module right_port_frames() {
  on_right() {
    translate([pi_y0 + pi_musb[0], pi_top + pi_musb[2]/2]) ch_extrude(1.2, 0.5) rrect(musb_win + [5, 5], 2);
    translate([pi_y0 + pi_hdmi[0], pi_top + pi_hdmi[2]/2]) ch_extrude(1.2, 0.5) rrect(hdmi_win + [5, 5], 2);
    translate([pi_y0 + pi_audio[0], pi_top + pi_audio[1]/2]) ch_extrude(1.2, 0.5) circle(d=audio_win + 5);
  }
}

module right_cuts() on_right() translate([0, 0, -wall - 2]) linear_extrude(wall + 5) {
  translate([pi_y0 + pi_musb[0], pi_top + pi_musb[2]/2]) rrect(musb_win, 2);
  translate([pi_y0 + pi_hdmi[0], pi_top + pi_hdmi[2]/2]) rrect(hdmi_win, 2);
  translate([pi_y0 + pi_audio[0], pi_top + pi_audio[1]/2]) circle(d=audio_win);
}

module left_cuts() along_x(-relief - 1, wall + 1)   // low intake vents on the left
  for (y = [y_top - 2 : 4.5 : D - 14]) hull() {
    translate([y, 5]) circle(d=2.2);
    translate([y, 17]) circle(d=2.2);
  }

// fan grille: concentric slots held by four spokes
grille_r = [5, 8.5, 12];
module grille2d() difference() {
  union() for (r = grille_r) difference() { circle(r=r + 1.1, $fn=72); circle(r=r - 1.1, $fn=72); }
  for (a = [45 : 90 : 315]) rotate(a) translate([0, -1.3]) square([20, 2.6]);
}

module top_decor() {
  rails = controls ? [9] : [9, W - 9];
  for (x = rails) translate([x, (y_top + 7 + D - 5)/2, H - eps])
    ch_extrude(3 + eps, 1.0) square([5, D - 5 - y_top - 7], center=true);
  for (x = rails) translate([x, D - 9, H + 3 - 2*eps]) hex_bolt(3.6, 1.2);
  if (controls) {
    translate([ctrl_x, btn_y, H - eps]) {             // stepped collar around the push button
      ch_extrude(1.0 + eps, 0.4) circle(d=cap_d + 7);
      ch_extrude(1.8 + eps, 0.6) circle(d=cap_d + 4.4);
    }
    for (i = [0:10]) translate([ctrl_x, pot_y, H - eps]) rotate(-135 + i*27)   // dial ticks around the knob
      translate([0, 10.6]) ch_extrude(0.8 + eps, 0.3) square([0.9, i % 5 == 0 ? 1.8 : 1.2], center=true);
  }
  // raised ring around the fan grille and washers under the fan screws
  translate([fan_c.x, fan_c.y, H - eps]) linear_extrude(1 + eps)
    difference() { circle(r=15.6, $fn=96); circle(r=13.8, $fn=96); }
  for (i = [-1, 1], j = [-1, 1]) translate([fan_c.x + i*fan_hole/2, fan_c.y + j*fan_hole/2, H - eps])
    ch_extrude(0.9 + eps, 0.4) circle(d=6.4);
}

module top_cuts() {
  translate([fan_c.x, fan_c.y, H - wall - 1]) linear_extrude(wall + 2) grille2d();
  for (i = [-1, 1], j = [-1, 1]) translate([fan_c.x + i*fan_hole/2, fan_c.y + j*fan_hole/2, H - wall - 1])
    cylinder(d=3.4, h=wall + 3);
  translate([corner_ch, y_top + 4, H - 0.6]) cube([W - 2*corner_ch, 0.8, 1]);
  if (controls) {
    translate([ctrl_x, btn_y, H - wall - 1]) cylinder(d=cap_d + 0.7, h=wall + 4);
    for (s = [-1, 1]) translate([ctrl_x, btn_y + s*car_ear, H - wall - 1]) {
      cylinder(d=2.4, h=wall + 4);
      translate([0, 0, wall + 1 - 1.2 + eps]) cylinder(d1=2.4, d2=4.6, h=1.2);   // countersink, M2 flat head
    }
    translate([ctrl_x, pot_y, H - wall - 1]) cylinder(d=pot_hole, h=wall + 4);
    // shallow ring so the pot's anti-rotation lug does not hold it off the lid
    translate([ctrl_x, pot_y, H - wall - eps]) difference() { cylinder(d=pot_body + 0.4, h=1); translate([0, 0, -1]) cylinder(d=12, h=3); }
  }
}

// back: one "port bay" frame around the Ethernet and USB openings, exhaust slots above
bay = [[pi_xr - usb_win_py[1] - 3.5, win_z0 - 3.5], [pi_xr - pi_eth[0] + eth_win.x/2 + 3.5, win_z0 + usb_win_h + 3.5]];
module back_decor() {
  on_back() translate([0, 0, -eps]) ch_extrude(1.2 + eps, 0.5)
    translate((bay[0] + bay[1])/2) rrect(bay[1] - bay[0], 2.5);
  for (x = [6, W - 6], z = [7, H - 7]) translate([x, D - eps, z]) rotate([-90, 0, 0]) hex_bolt(5, 1.4);
  if (controls) on_back() translate([buz_c.x, buz_c.y, -eps]) {
    ch_extrude(1.2 + eps, 0.5) difference() { circle(d=17, $fn=72); circle(d=13, $fn=72); }
    for (a = [0:90:270]) rotate(a + 45) translate([10.2, 0]) ch_extrude(1.0 + eps, 0.3) square([2.4, 1.2], center=true);
  }
}

module back_cuts() {
  translate([0, D - wall - 1, 0]) rotate([90, 0, 0]) mirror([0, 0, 1]) linear_extrude(wall + 4) {
    translate([pi_xr - pi_eth[0], win_z0 + eth_win.y/2]) rrect(eth_win, 1.5);
    translate([pi_xr - (usb_win_py[0] + usb_win_py[1])/2, win_z0 + usb_win_h/2]) rrect([usb_win_py[1] - usb_win_py[0], usb_win_h], 1.5);
  }
  // exhaust slots above the port bay
  for (z = [bay[1].y + 5 : 4.5 : H - 12]) translate([0, D - wall - 1, z]) rotate([-90, 0, 0])
    linear_extrude(wall + 4) hull() { translate([controls ? buz_c.x + buz_bosses[1].x + 5.5 : 16, 0]) circle(d=2.2); translate([W - 16, 0]) circle(d=2.2); }
  if (back_label != "") translate([W/2, D + 1 + eps, H - 7]) rotate([90,0,180]) translate([0,0,-0.6 - 1])
    linear_extrude(1.6) text(back_label, size=3.2, font=font, halign="center", valign="center");
}

// front lip: hazard stripes, and the Pi's two status LEDs show through small
// lamps on the right. The microSD card stays inside: open the case to swap it.
led_x = [for (p = pi_leds_py) pi_xr - p];
led_z = pi_top + 0.6;
module front_decor() {
  for (x = led_x) translate([x, eps, led_z]) rotate([90, 0, 0]) ch_extrude(1.2 + eps, 0.4) circle(d=4.6);
}
module front_cuts() {
  sx0 = corner_ch + 3; sx1 = min(led_x) - 6;
  translate([(sx0 + sx1)/2, 0.6, lip_h/2 - 0.5]) rotate([90,0,0]) linear_extrude(2) stripes2d([sx1 - sx0, lip_h - 6]);
  for (x = led_x) translate([x, -2, led_z]) rotate([-90, 0, 0]) cylinder(d=2.2, h=wall + 4);
}

module shell() difference() {
  intersection() { union() {
    difference() { shell_outer(); cavity(); }
    case_columns();
    panel_decor();
    lcd_mount();
    lcd_ledge();
    roof_gussets();
    side_relief();
    translate([W, 0, 0]) mirror([1, 0, 0]) side_relief();
    right_port_frames();
    top_decor();
    back_decor();
    front_decor();
    if (controls) buz_mount();
  }
  translate([-50, -50, 0]) cube([W + 100, D + 100, H + 50]); }
  for (p = col_pos) translate([p.x, p.y, -eps]) cylinder(d=2.5, h=12);
  panel_cuts();
  lcd_mount_holes();
  right_cuts();
  left_cuts();
  top_cuts();
  back_cuts();
  front_cuts();
  if (controls) buz_cuts();
}

// ---------------------------------------------------------------- base
pi_sd_ = 6.0;                  // Pi standoff diameter (the pad around each hole is 6.2)
module base() difference() {
  union() {
    hull() {
      translate([0,0,-base_t]) linear_extrude(base_t - 1) footprint2d(plinth);
      translate([0,0,-1 - eps]) linear_extrude(1 + eps) footprint2d(plinth - 1);
    }
    difference() {
      linear_extrude(rim_h) difference() { footprint2d(-wall - fit); footprint2d(-wall - fit - 1.6); }
      for (p = col_pos) translate([p.x, p.y, -1]) cylinder(d=col_d + 6, h=rim_h + 2);
    }
    for (p = pi_holes) translate([p.x, p.y, 0]) {
      cylinder(d1=pi_sd_ + 2.4, d2=pi_sd_, h=1.6);
      cylinder(d=pi_sd_, h=pi_under);
    }
  }
  for (p = pi_holes) translate([p.x, p.y, -1]) cylinder(d=2.2, h=pi_under + 2);   // M2.5 self-tapping, from above
  for (p = col_pos) {
    translate([p.x, p.y, -base_t - 1]) cylinder(d=3.4, h=base_t + 2);
    translate([p.x, p.y, -base_t - eps]) cylinder(d1=6.6, d2=3.4, h=1.6);
  }
  for (p = feet_pos) translate([p.x, p.y, -base_t - eps]) cylinder(d=10.5, h=1);
  // vent slots under the middle of the board
  vs = pi_p(pi_soc[0], pi_soc[1]);
  for (y = [-12 : 4.5 : 30]) translate([vs.x, vs.y + y, -base_t - 1]) linear_extrude(base_t + 2)
    hull() { translate([-16, 0]) circle(d=2.2); translate([16, 0]) circle(d=2.2); }
}

// ---------------------------------------------------------------- LCD retainer
module retainer2d() difference() {
  hull() for (s = [-1, 1]) {
    translate([boss_x, s*boss_y]) circle(r=3.6);
    translate([lcd_pcb.x/2 - 4, s*(boss_y + 3.6) - 0.5]) square([1, 1], center=true);
  }
  for (s = [-1, 1]) translate([boss_x, s*boss_y]) circle(d=2.3);
}
module retainer() linear_extrude(2.5) retainer2d();
module retainer_placed() on_panel() translate([lcd_c.x, lcd_c.y, -wall - fh - 2.5]) rotate([0, 0, lcd_rot]) retainer();

// ---------------------------------------------------------------- ghost parts
// a box in the Pi frame: [px0, py0, z0] .. size [dpx, dpy, dz] -> case
module pi_box(p0, s) {
  a = pi_p(p0[0], p0[1]); b = pi_p(p0[0] + s[0], p0[1] + s[1]);
  translate([min(a.x, b.x), min(a.y, b.y), p0[2]]) cube([abs(a.x - b.x), abs(a.y - b.y), s[2]]);
}

module pi_pcb_body() difference() {
  translate([pi_xr - pi_pcb.y, pi_y0, pi_under]) linear_extrude(pi_pcb.z)
    translate([pi_pcb.y/2, pi_pcb.x/2]) rrect([pi_pcb.y, pi_pcb.x], pi_corner_r);
  for (p = pi_holes) translate([p.x, p.y, pi_under - 1]) cylinder(d=pi_hole_d, h=4);
}
module pi_ports() {
  pi_box([pi_pcb.x + port_over - pi_eth[3], pi_eth[0] - pi_eth[1]/2, pi_top], [pi_eth[3], pi_eth[1], pi_eth[2]]);
  for (u = pi_usb) pi_box([pi_pcb.x + port_over - u[3], u[0] - u[1]/2, pi_top], [u[3], u[1], u[2]]);
  pi_box([pi_musb[0] - pi_musb[1]/2, -side_over, pi_top], [pi_musb[1], 5.6, pi_musb[2]]);
  pi_box([pi_hdmi[0] - pi_hdmi[1]/2, -side_over, pi_top], [pi_hdmi[1], 11.5, pi_hdmi[2]]);
  pi_box([pi_audio[0] - 3.5, -side_over, pi_top], [7, 15, pi_audio[1]]);
}
module pi_gpio_body() pi_box([pi_gpio[0] - 25.4, pi_gpio[1] - 2.54, pi_top], [50.8, 5.08, gpio_h]);
module pi_dupont() pi_box([pi_gpio[0] - 25.4, pi_gpio[1] - 2.54, pi_top + gpio_h], [50.8, 5.08, dupont_len]);
module pi_small() {
  pi_box([-pi_sd[2], pi_sd[0] - pi_sd[1]/2, pi_under - 2.4], [15 + pi_sd[2], pi_sd[1], 2.4]);   // microSD + card
  pi_box([pi_soc[0] - heatsink.x/2, pi_soc[1] - heatsink.y/2, pi_top], [heatsink.x, heatsink.y, 1.2 + heatsink.z]);
  pi_box([1.5, 16, pi_top], [4, 22, 5.5]);    // DSI connector [MEASURE]
  pi_box([43, 11.5, pi_top], [4, 22, 5.5]);   // CSI connector [MEASURE]
}
module pi_envelope() { pi_pcb_body(); pi_ports(); pi_gpio_body(); pi_dupont(); pi_small(); }

module fan_body() if (fan) translate([fan_c.x - fan_s/2, fan_c.y - fan_s/2, H - wall - fan_t]) cube([fan_s, fan_s, fan_t]);

module lcd_body() on_panel() translate([lcd_c.x, lcd_c.y, -wall]) rotate([0, 0, lcd_rot]) {
  translate([-lcd_pcb.x/2 + lcd_glass_top + lcd_glass.x/2, 0, -lcd_glass_t / 2])
    cube([lcd_glass.x, lcd_glass.y, lcd_glass_t - 0.1], center=true);
  translate([0, 0, -lcd_glass_t - lcd_pcb.z / 2]) cube([lcd_pcb.x, lcd_pcb.y, lcd_pcb.z], center=true);
}
module lcd_connector() on_panel() translate([lcd_c.x, lcd_c.y, -wall - fh]) rotate([0, 0, lcd_rot])
  translate([-lcd_pcb.x/2 + 0.3, -lcd_conn_len/2, -lcd_back]) cube([2.6, lcd_conn_len, lcd_back]);
module lcd_envelope() { lcd_body(); lcd_connector(); }

module switch_body() translate([ctrl_x, btn_y, H - wall - sw_top_d]) mirror([0, 0, 1]) {
  translate([-sw_body.x/2, -sw_body.y/2, 0]) cube(sw_body);
  for (sx = [-1, 1], sy = [-1, 1]) translate([sx*6.2 - 0.3, sy*2.5 - 0.5, 1]) cube([0.6, 1, sw_body.z + 3.5 - 1]);
}
module cap_body() translate([ctrl_x, btn_y, H - wall - sw_top_d]) cylinder(d=cap_d, h=cap_h);
module pot_parts() translate([ctrl_x, pot_y, H - wall]) {
  mirror([0, 0, 1]) {
    cylinder(d=pot_body, h=pot_depth);
    translate([-5, 0, pot_depth - 1.6]) cube([10, pot_body/2 + 10, 1.6]);         // pin tab, pointing back
    translate([-5, pot_body/2 + 6, pot_depth - 0.01]) cube([10, 4, 16]);          // pins bent down + Dupont plugs
  }
  cylinder(d=7, h=wall + 2);                                                     // bushing
  translate([0, 0, wall + 2 - 0.01]) cylinder(d=12, h=2);                        // nut + washer
  cylinder(d=6, h=wall + 0.5 + knob_h - 1.5);
}
module buzzer_body() {
  translate([buz_c.x, buz_wy, buz_c.y]) rotate([90, 0, 0]) cylinder(d=buz_can[0], h=buz_can[1]);
  // the board, with both possible heights of the buzzer on it
  translate([buz_c.x - buz_edge, buz_wy - buz_blen, buz_c.y - (buz_pcb.y - 5.7)]) cube([buz_pcb.x, buz_pcb.z, 2*buz_pcb.y - 11.4]);
  translate([buz_c.x - buz_edge + buz_pcb.x, buz_wy - buz_blen - 1, buz_c.y - 4]) cube([22, 4.2, 8]);   // pins + Dupont plugs
}
module ctrl_envelope() if (controls) { switch_body(); cap_body(); pot_parts(); knob_placed(); buzzer_body(); }
module ctrl_parts_placed() if (controls) { carrier_placed(); buz_clamp_placed(); }

module ghosts_all() {
  if (controls) { color("#222") switch_body(); color("#8a8d91") pot_parts(); color("#222") buzzer_body(); }
  color("#1f6b3a") pi_pcb_body();
  color("#b8bcc2") pi_ports();
  color("#222") pi_gpio_body();
  color([1, 0.55, 0, 0.45]) pi_dupont();
  color("#555") pi_small();
  color("#202226") fan_body();
  color("#d23a2a") lcd_body();
  color([1, 0.55, 0, 0.45]) lcd_connector();
}

// ---------------------------------------------------------------- output
module maybe_cut() if (cutaway) difference() { children(); translate([W/2, -50, -50]) cube([W, D + 100, H + 100]); } else children();

if (part == "assembly") {
  maybe_cut() color("#b9b3a7") shell();
  color("#3d3f42") base();
  color("#3d3f42") retainer_placed();
  if (controls) {
    color("#3d3f42") ctrl_parts_placed();
    color("#3d3f42") knob_placed();
    color("#f2b318") cap_body();
  }
  if (ghosts) ghosts_all();
} else if (part == "shell") {
  shell();
} else if (part == "base") {
  translate([0, 0, base_t]) base();
} else if (part == "retainer") {
  retainer();
} else if (part == "switch_carrier") {
  switch_carrier();
} else if (part == "knob") {
  knob();
} else if (part == "buzzer_clamp") {
  buzzer_clamp();
} else if (part == "check") {
  if (check_what == "all" || check_what == "pi_vs_case")
    color("red") intersection() { pi_envelope(); union() { shell(); base(); retainer_placed(); ctrl_parts_placed(); } }
  if (check_what == "all" || check_what == "lcd_vs_case")
    color("magenta") intersection() { lcd_envelope(); union() { shell(); base(); retainer_placed(); ctrl_parts_placed(); } }
  if (check_what == "all" || check_what == "fan_vs_case")
    color("yellow") intersection() { fan_body(); union() { base(); retainer_placed(); lcd_mount(); case_columns(); roof_gussets(); } }
  if (check_what == "all" || check_what == "lcd_vs_pi")
    color("blue") intersection() { pi_envelope(); union() { lcd_envelope(); retainer_placed(); } }
  if (check_what == "all" || check_what == "fan_vs_pi")
    color("cyan") intersection() { fan_body(); union() { pi_envelope(); lcd_envelope(); } }
  if (check_what == "all" || check_what == "base_vs_shell")
    color("orange") intersection() { base(); shell(); }
  if (check_what == "all" || check_what == "ctrl_vs_case")
    color("green") intersection() { ctrl_envelope(); union() { shell(); base(); retainer_placed(); ctrl_parts_placed(); } }
  if (check_what == "all" || check_what == "ctrl_vs_pi")
    color("purple") intersection() { union() { ctrl_envelope(); ctrl_parts_placed(); } union() { pi_envelope(); lcd_envelope(); fan_body(); retainer_placed(); } }
}
