// Render F6 and export STL. Keep the original STL beside this file.
// Confirm against insert drawing and a coupon first. All units mm.
insert_d=4.1;
insert_depth=5.0;
$fn=64;
assert(insert_depth>0 && insert_depth<5.8);
assert(insert_d>0 && insert_d<6);
module pad(){
 difference(){
  hull() for(y=[-5,5],z=[78,127])
   translate([46,y,z]) rotate([0,90,0]) cylinder(r=5,h=8);
  for(z=[83,122])
   translate([54-insert_depth,0,z]) rotate([0,90,0]) cylinder(d=insert_d,h=insert_depth+0.3);
 }
}
union(){
 import("Rear-original.stl",convexity=20);
 pad();
 mirror([1,0,0]) pad();
}
