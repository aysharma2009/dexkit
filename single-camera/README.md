# DexKit single-camera test

[Download track.py](https://raw.githubusercontent.com/aysharma2009/dexkit/main/single-camera/track.py) and save it in a new folder. This one file runs locally. No motors, serial port, cloud service or model download are involved. Use the existing hand controller separately. Leave tendon routing unchanged.

## Start on a Mac

With Python 3.11 or 3.12 installed, open Terminal in the folder containing track.py. If you saved it in Downloads, run `cd ~/Downloads` first.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install numpy opencv-python
python track.py
```

On Windows use `py -3 -m venv .venv`, then `.venv\Scripts\python -m pip install numpy opencv-python` and `.venv\Scripts\python track.py`.

## Position one camera

1. Face the camera straight toward the upright palm. Keep the gray fabric covers and black wrist collar visible against a plain, evenly lit light wall.
2. The app takes a narrow center crop. Keep all fingertips inside the left preview with room to spread. Put the wrist about three quarters down the image. Keep the thumb on the right of the preview. Press **M** if mirrored.
3. Lock the camera position. Keep hands and background objects out of the shot. Check an open pose before trying letters.

## Five-minute check

Use the usual controller to hold open, I, Y, A, S, U and V separately if available. In the tracker window press **S** once per steady pose. Repeat three times. Press **Q** to quit. Keep failed attempts too.

- Left shows the camera crop. Center shows the wrist, estimated palm and five rays. Right shows green cover outlines and orientations. Amber means touching covers were split by estimation.
- Check that each dot lands on a different cover and that the wrist dot stays on the collar. Look for thumb movement between I/Y and A/S, and finger spread between U/V.
- Each save writes a timestamped JPG and CSV in `captures` under the launch folder. Record the intended letter, trial and active motor IDs alongside each filename. Share the captures privately with Ayush, including any errors. Keep captures out of Git.
- Coordinates are pixels in the 360 × 640 crop, origin top left. Points are sorted left to right each frame. They are not persistent finger IDs. Angles are measured clockwise from horizontal modulo 180 degrees and omitted for merged regions.

## Troubleshooting

Allow camera access for Terminal or Python, close other camera apps, then try `python track.py --camera 1` if the default camera is wrong. For a saved photo run `python track.py --image hand.jpg`. It saves the comparison and exits.

The tracker estimates visible 2D landmarks. It can place five dots even when a finger is hidden. It does not identify letters or verify touch. In a 160-frame visual audit, automatic skeleton and detail overlays passed 144 and 143 frames respectively. Live camera performance still needs testing.
