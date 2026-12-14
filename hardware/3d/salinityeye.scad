// SalinityEye: Arduino Uno and EZO-EC box with probe holder
// CAD drafted and rendered to STL. Not sliced or printed. Licence: CERN-OHL-P-2.0.
// Keep the box away from splashes. The holder keeps the K 1.0 probe at a fixed depth in the sample cup.
include <oasis_lib.scad>
part = "all";  // "all" or one of: box-base, box-lid, probe-holder
module box_base() {
  enc_base(110, 68, 30, glands=3);
  translate([8, 7, 2.3]) board_posts([[14,2.5],[15.3,50.7],[66,35.5],[66,7.6]], pilot=2.4);   // Arduino Uno
  translate([86, 20, 2.3]) board_rails(20.2, 14);                                              // EZO-EC carrier, measure
}
module box_lid() { enc_lid(110, 68); }
module probe_holder() {   // sits across an 80 mm sample cup
  difference() {
    union() { rbox(96, 30, 6, 4); translate([48, 15, 0]) cylinder(d=26, h=22); }
    translate([48, 15, -1]) cylinder(d=16.4, h=30);          // probe body
    translate([20, 15, -1]) cylinder(d=6.4, h=10);           // DS18B20
    for (x=[8, 88]) translate([x-1.6, -1, -1]) cube([3.2, 32, 3]);
  }
}

if (part == "box-base") box_base();
if (part == "box-lid") box_lid();
if (part == "probe-holder") probe_holder();
if (part == "all") {
  translate([0, 0, 0]) box_base();
  translate([0, 90, 0]) box_lid();
  translate([135, 0, 0]) probe_holder();
}
