# DexKit | Judge preparation

**A07 vs. B12 · Simulation only · 0.5 mm contact tolerance**  
AI assisted the modeling, code, analysis and figures. Physical results remain **[FILL FROM BENCH]**.

**1. Why model foam without knuckles?**  
Tendons bend the foam along its length. The model adds up bending in two directions along each finger. The 96 stations sample a continuous curve.

**2. Which inputs came from the hand?**  
CAD informed approximate endpoints. Tendon leverage, taper and palm motion are assumptions. The model omits frictional slip, pressure and time-dependent recovery.

**3. Was the motor comparison fair?**  
R09 gave each of 96 designs the same 12 search starts per letter and the same dense clearance test. Eight drives first reached 24/24 raw shapes among tested designs. A global minimum remains unknown.

**4. Why did B12 fall from 24 to 12?**  
R10 rescored the same commands. Eleven poses also met competing rules. The letter I lost credit because J starts with identical pad positions.

**5. Why use two distance thresholds?**  
The 0.5 mm band tests a pad gap. The exploratory 5 mm cutoff tests separation across five pads. At 3 mm, B12 and C08 tie at 12/24 unique.

**6. What does A07 give up?**  
With five fewer drives, A07 scored 11/24 unique versus B12’s 12/24. They share ten letters. B12 alone adds O and R. A07 alone adds L. Ring routing also differs.

**7. Why compare A07 when C07 scored higher?**  
C07 scored 22/24 raw versus 21/24. Both scored 11/24 unique. C07 links middle and ring curl and missed strict D and O even after retuning. A07 retained D.

**8. Did H02 really produce seven letters?**  
Seven rules passed. N, S and T also passed X. C and X lay near failed attempts. Only B and M survived both checks.

**9. Did calibration solve D and O?**  
B12 went from 1/15 to 12/15 mechanical passes for each letter. D stayed unique in 12 settings and O in ten. A07 reached D in ten. All six passing A07 O poses also matched N.

**10. Is E = 1.92 a measured material limit?**  
It’s an assumed multiplier of nominal stiffness. All five designs missed D and O there even at 5 mm. The search budget and modeled pull limits leave other solutions possible.

**11. Did the hand fingerspell A–Z?**  
B12 reached 20/26 raw with roll. The 26/26 estimate assumes perfect pitch, yaw and two slides for orientation and J/Z paths. Recognition remains untested.

**12. Can visitors try identifying letters by touch?**  
A reader study needs IRB approval before recruitment, a prototype risk assessment and informed consent. Minors need assent and written guardian permission. Keep this comparison device-only.

[Simulation results](../R10/RESULTS.md) · [R09 methods](../R09/README.md) · [ISEF human participant rules](https://www.societyforscience.org/isef/international-rules/human-participants/)
