# S04 | Three shell-mounted feet

Start with Fit-test.stl. It contains two separate 18 mm tall samples. Print with the same material, orientation and settings as the casing and feet. The flat-backed block takes the insert. The countersunk block takes the screw. Check fit and screw length together before committing to the casing.

## What to print
- One each of Left.stl, Right.stl and Front.stl. Leave each wide flat sole on the build plate. The side feet are mirrored. The shorter end of each side sole faces the third foot. The longer ends extend toward the offset servo housing.
- One Rear-S04.stl replaces only the rear outer forearm. It contains three integrated pads and six blind pockets. Keep the upper shell and original inner mechanism. The rear part is supplied with its pulley end down. Inspect the original shell overhangs, the underside of each added pad and the sideways bores in the slicer. Use local support under overhangs where needed. Keep support out of the insert pockets and bearing surfaces. Check for elephant foot, warping, bore sag and rocking before assembly.
- Stand-S04.step is a faceted exchange model of the three assembled feet only. The STLs have separate print origins. The browser model shows the assembled positions including the modified rear shell. Its screws, bearings, foam and internal components are illustrative.

## Attachment
Each foot uses two countersunk screws and two inserts, 35 mm apart. The axes are 34 and 69 mm above the rear shell bottom. Install inserts before the feet with the outer face of each pad accessible. Follow the hardware supplier's installation instructions. Check the inserts sit flush and the screws do not bottom out. Attach the third foot opposite the servo mount. Use the original joint's thread and head style, confirming length on the sample. A 14 mm overall countersunk screw through the 10 mm tab would extend about 4 mm into a flush insert. Verify actual hardware.

The receiving hole is copied from the front outer shell joint: 4.15 diameter, 5.50 overall pocket depth including a 0.25 chamfer to 4.65 at the mouth. The added pocket has a closed flat bottom. The original joint's deeper narrow pilot is omitted to avoid entering the rotating cavity. The rear shell joint supplies the 3.40 clearance, 6.30 countersink and 1.45 countersink depth. These are nominal CAD dimensions, not verified printed dimensions. No thread size is established by diameter alone.

## Contact and clearance
All three hard soles share one plane. Side soles are 68 by 130 mm and the opposite foot is 96 by 62 mm. Grip.svg contains full-size patterns for adhesive-backed nonslip sheet. Print at 100 percent and measure the 50 mm reference. Use uniform thickness across all three soles. Grip material is separate. Nominal pulley gap to a bare table is 24.2 mm. The optional sheet increases it by the sheet thickness.

Checks cover paired edges, nondegenerate faces, positive volume and the six nominal bore profiles. No physical print, strength, friction, tip resistance or powered motion test was performed. Confirm stability, reach, bearing fit, cable travel and pulley clearance unpowered with independent support. Guard exposed pinch points before powered contact. The servo unit, belt sweep and actual hardware were not validated.

## Rebuild
In a separate working directory run s04.py, boss.py and verify4.py in that order using Python with NumPy. Keep inputs/B1.npz alongside the scripts in its inputs folder. The scripts write into S04. B1 is the unmodified rear mesh from the original Batch Print 3MF. The inventory records source files from the earlier hand project, not extra printed parts.
