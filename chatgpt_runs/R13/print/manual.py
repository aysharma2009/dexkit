from io import BytesIO
hand=fitz.open(str(docs/'DexKit_1.1_Hand_Fab.pdf'))
fore=fitz.open(str(docs/'DexKit_1.4_Inner_Forearm.pdf'))
def manual_pic(file,page,box,x,y,w,h):
 pic=file[page-1].get_pixmap(clip=fitz.Rect(*box),matrix=fitz.Matrix(3,3),alpha=False)
 c.drawImage(ImageReader(BytesIO(pic.tobytes('png'))),x,y,width=w,height=h,preserveAspectRatio=True)
page('Picture guide   /   textile anchor','Tie the knot to cloth fibers','Use the same double constrictor on each working line. The stick in the pictures stands for a small bundle of cloth fibers. Keep the needle between the skin and the foam.')
manual_pic(hand,31,(73,154,546,644),85,185,442,466)
txt(34,164,'Where the thread goes',12,navy,True)
wrap(34,145,'Work at the last OUT on the route card. For the parts hidden behind the stick, slide the needle just under the cloth. In picture 5, pass the tail under both top turns and the first wrap. Pull snug without cutting the cloth or twisting the finger.',537,10.4)
warn(94,'Never tie a loop around the finger. Check the full length before tightening the knot. Stop if the fabric tears or the foam starts to split.',40)
end('Image source    /    DexKit 1.1 Hand Fabrication, p. 31    /    Original six-step knot sequence')
page('Picture guide   /   assembly','Follow the path to the pulley','Use the photos to identify the layers and the tube ends. The pulley picture shows the wraps. It does not tell you which motor ID sits in a particular slot.')
for j,(p,rect,t,b) in enumerate([
 (27,(73,435,504,713),'1    Slide under the textile','Go into the cloth at IN1. Stay above the foam. Come out 6.35 mm farther along the line. The next 6.35 mm stays outside.'),
 (34,(73,114,541,409),'2    Meet the first hole','Line up the tube mouth with IN1. Leave no bare section between them. Keep glue away from the end.'),
 (38,(73,73,541,474),'3    Make a bridge','Use only your existing glue. Add a short bridge from cloth to cloth over the tube. Keep fingers clear of the nozzle and hot glue. Let each spot cool before moving on.')]):
 y=532-142*j
 manual_pic(hand,p,rect,34,y,208,121)
 txt(263,y+94,t,12,navy,True)
 wrap(263,y+72,b,310,10.4,muted)
 path([(34,y-9),(578,y-9)],line)
manual_pic(fore,17,(73,478,542,671),34,85,264,125)
txt(318,188,'4    Wrap the line',12,navy,True)
wrap(318,170,'At flat rest, match the 0° marks. Wrap the pulley 1–2 times. With the screw halfway in, wrap the line around it 2–3 times clockwise as seen from above. Tighten fully.',255,10.3,muted)
warn(90,'Disconnect power first. A flat-rest mark gives a reference only. The safe travel is still unknown.',32)
end('Images    /    DexKit 1.1 Hand Fabrication, pp. 27, 34, 38    •    DexKit 1.4 Inner Forearm, p. 17')
