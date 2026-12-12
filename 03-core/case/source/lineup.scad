// The core between two consoles, fronts aligned, for a "one system" render.
// openscad --render -o lineup.png lineup.scad
gap = 14;
cw = 48;                                     // console width (01-console)
module console() {
  color("#cfc9bd") import("../../../01-console/case/stl/shell.stl");
  color("#3d3f42") translate([0, 0, -3.2]) import("../../../01-console/case/stl/base.stl");
}
module core() {
  color("#cfc9bd") import("../stl/shell.stl");
  color("#3d3f42") translate([0, 0, -3.2]) import("../stl/base.stl");
}
translate([-cw - gap, 0, 0]) console();
core();
translate([69 + gap, 0, 0]) console();
