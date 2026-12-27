// SalinityEye: Arduino Uno and EZO-EC box with probe holder
// CAD drafted and rendered to STL. Not sliced or printed. Licence: CERN-OHL-P-2.0.
// Keep the box away from splashes. The holder keeps the K 1.0 probe at a fixed depth in the sample cup.
include <oasis_lib.scad>
part = "all";  // "all" or one of: box-base, box-lid, probe-holder
// Revision 3: shared library revision 3 (soft box edges, lid posts blended into the wall). Below each
// lid post the ear is cut back at 45 degrees, so the post is carried on a sloped web instead of
// running to the bed. Screw positions and depths are unchanged.
module ear_trim(len = 16, z0 = 14) {   // d = distance out from the wall face, along +x here
  translate([0, len / 2, 0]) rotate([90, 0, 0]) linear_extrude(height = len)
    polygon([[0.01, -1], [12, -1], [12, z0 + 12], [0.01, z0]]);
}
module box_base() {
  ox = 110 + 4.8; oy = 68 + 4.8;
  difference() {
    enc_base(110, 68, 30, glands=3);
    translate([ox / 2, 0, 0]) rotate([0, 0, -90]) ear_trim();
    translate([ox / 2, oy, 0]) rotate([0, 0, 90]) ear_trim();
    translate([ox, oy / 2, 0]) ear_trim();
  }
  translate([8, 7, 2.3]) board_posts([[14,2.5],[15.3,50.7],[66,35.5],[66,7.6]], pilot=2.4);   // Arduino Uno
  translate([86, 20, 2.3]) board_rails(20.2, 14);                                              // EZO-EC carrier, measure
}
module box_lid() { enc_lid(110, 68); }
// Revision 3: rounded plate with two pockets in its top (3 mm floor), a ring round the DS18B20 hole,
// full 6 mm thickness over both rim notches, and a tapered probe boss with four gussets.
module probe_holder() {   // sits across an 80 mm sample cup
  difference() {
    union() {
      difference() {
        rbox_soft(96, 30, 6, 4, top=1);
        for (x = [[11, 42], [54, 85]]) translate([x[0], 4, 3]) rbox(x[1] - x[0], 22, 4, 3);
      }
      translate([20, 15, 0]) cylinder(d=12, h=6);                // ring round the DS18B20 hole
      translate([48, 15, 0]) cylinder(d1=26, d2=22, h=22);
      for (a = [0, 90, 180, 270]) translate([48, 15, 0]) rotate(a)   // gussets into the plate
        translate([10, -1.5, 0]) rotate([90, 0, 0]) translate([0, 0, -3]) linear_extrude(height = 3)
          polygon([[0, 0], [a % 180 == 0 ? 14 : 4, 0], [a % 180 == 0 ? 14 : 4, 6], [0, 18]]);
    }
    translate([48, 15, -1]) cylinder(d=16.4, h=30);          // probe body
    translate([20, 15, -1]) cylinder(d=6.4, h=10);           // DS18B20
    for (x=[8, 88]) translate([x-1.6, -1, -1]) cube([3.2, 32, 3]);
  }
}

mat_scale() if (part == "box-base") box_base();
mat_scale() if (part == "box-lid") box_lid();
mat_scale() if (part == "probe-holder") probe_holder();
mat_scale() if (part == "all") {
  translate([0, 0, 0]) box_base();
  translate([0, 90, 0]) box_lid();
  translate([135, 0, 0]) probe_holder();
}
