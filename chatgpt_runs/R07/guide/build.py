from PIL import Image,ImageDraw,ImageFont
bg='#f6f5ef';navy='#142f42';teal='#00766b';orange='#bb481b';blue='#3459a2';purple='#89458c'
def txt(x,y,s,size=29,c=navy,b=False):
 d.text((x,y),s,font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial'+(' Bold' if b else '')+'.ttf',size),fill=c,spacing=10)
pages=[]
def start(i,title):
 global im,d
 im=Image.new('RGB',(1500,1190),bg);d=ImageDraw.Draw(im);pages.append(im)
 txt(55,35,'DEXKIT    /    R08      •      DESIGN 246                                       MOCK-UP GUIDE      /      0'+str(i),25,teal,1)
 txt(50,83,title,52,navy,1)
def add(f,x,y,w):
 a=Image.open(f);im.paste(a.resize((w,round(w*a.height/a.width))), (x,y))
def note(y,h,s,col=teal,x=800):
 txt(x,y,h,32,col,1);txt(x,y+48,s,26)
start(1,'Identify the lines before changing anything')
add('17-0.jpg',55,185,443);add('14-0.jpg',540,185,420);add('17-1.jpg',540,735,420)
txt(55,1055,'Palm side       Back side',26,navy,1)
txt(540,625,'Sheath retainer and wrist ports',24,navy,1)
txt(540,935,'Pulley detail',25,navy,1)
note(200,'1    Isolate power','Keep the drives disconnected.\nPhotograph both banks and\nthe hand at rest.',teal,1000)
note(455,'2    Trace each line','Follow the visible path from\npulley to retainer and finger.\nTag both ends. Leave hidden\nconnections unassigned.',teal,1000)
note(760,'3    Preserve the build','Keep all motors installed.\nTest changes on a spare foam\nhand with loose external lines.\nNever force a connected spool.',orange,1000)
txt(55,1120,'Images from DexKit Inner Forearm Assembly, pp. 14 and 17. Manual slot numbers do not establish controller IDs.',25)
start(2,'Follow the palm-side routes')
add('palm.png',5,145,760)
def path(pts,c,num):
 pts=[(5+x*760/780,145+y*760/780) for x,y in pts]
 d.line(pts,'white',17,joint='curve');d.line(pts,c,10,joint='curve')
 x,y=pts[-1];d.ellipse((x-23,y-23,x+23,y+23),fill=c,outline='white',width=3);txt(x-8*len(num),y-15,num,26,'white',1)
for pts,c,n in [([(290,915),(210,715),(120,540),(65,390)],teal,'8'), ([(325,915),(270,670),(168,545),(103,450)],orange,'10'), ([(360,915),(278,560),(234,260),(230,163)],teal,'4'), ([(396,915),(319,555),(278,323),(267,238)],blue,'3'), ([(430,915),(393,537),(371,245),(371,82)],teal,'6'), ([(463,915),(455,633),(481,369),(507,136)],purple,'2'), ([(501,915),(558,680),(580,462),(621,267)],orange,'0')]:path(pts,c,n)
note(195,'8 + 10    Thumb','Keep curl and sweep independent. Try a removable\nspacer under the curl guide. Keep the sweep line\non the side facing the fingers.')
note(412,'4 + 3    Index','Keep the curl line centered. Place the lateral guide\non the middle-finger side. Test whether the index\nspreads again when the lateral line goes slack.',blue)
note(633,'6 + 2    Middle and ring','Center the middle curl. Shift the ring guide slightly\ntoward the middle finger. Test one change at a time.',purple)
note(815,'0    Pinky and outer palm','Shift the pinky guide toward the ring finger. Run\nthe line across the soft outer palm and check if\nthe palm cups as the pinky bends.',orange)
txt(798,1040,'Numbers are controller IDs. Lines show the intended\npull directions. Exact anchors and internal paths are unknown.',22,navy,1)
start(3,'Test the middle return with removable guides')
add('back.png',5,150,650)
d.line([(320,934),(329,660),(334,320),(348,222)],'white',21);d.line([(320,934),(329,660),(334,320),(348,222)],blue,11)
for y in [345,440,535]:
 d.rounded_rectangle((296,y,373,y+24),8,fill='#f5d292',outline=navy,width=2)
txt(374,201,'ID 5',31,blue,1);txt(80,995,'Back of hand   /   thumb on right',28,navy,1)
txt(680,200,'Side view of a spare foam digit',33,teal,1)
d.rounded_rectangle((700,435,1418,575),65,fill='#c7d5d9',outline=navy,width=3)
for x,h in [(810,24),(1020,60),(1240,98)]:
 d.rectangle((x,435-h,x+66,435),fill='#f5d292',outline=navy,width=2)
 d.rounded_rectangle((x-5,415-h,x+71,437-h),9,fill='white',outline=navy,width=3)
d.line([(675,425),(805,401),(881,401),(1015,365),(1091,365),(1235,327),(1311,327),(1390,445)],blue,8)
d.ellipse((1379,434,1401,456),fill=blue)
txt(710,283,'Short sleeve',24,blue,1);d.line([(785,320),(837,395)],navy,2)
txt(1120,257,'Taller spacer near tip',25,orange,1);d.line([(1260,296),(1270,331)],orange,3)
txt(752,480,'Base',29);txt(1310,480,'Tip',29)
note(635,'A    Start with low guides','Use a loose fabric sleeve with smooth guide loops on a spare\ndigit. Attach the line to a soft fingertip cap. Leave the foam intact.',teal,675)
note(817,'B    Increase leverage gradually','Add removable spacers under the loops toward the tip. Compare\nwith equal-height loops. Watch for rubbing or foam indentation.',blue,675)
txt(675,1015,'Release after each gentle pull. Stop if a guide slips, the line\nbinds, or the foam stays dented. Spacer heights are illustrative.',25,orange,1)
start(4,'Check which pads meet the thumb')
txt(55,165,'Contact targets viewed as a diagram. The circles show which pads should meet, independent of hand orientation.',25)
for i,l in enumerate('DO'):
 x=389+i*714
 txt(x-270,265,l,62,teal,1)
 for j,(dx,dy) in enumerate([(0,0),(-166,0),(0,-166),(166,0),(0,166)]):
  if not i and j==1:dx=-228;dy=-110
  a=x+dx;b=555+dy
  d.ellipse((a-83,b-83,a+83,b+83),fill=orange if j==0 else blue if j==1 and not i else teal)
  word=['Thumb','Index','Middle','Ring','Pinky'][j]
  txt(a-d.textlength(word,font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',28))/2,b-15,word,28,'white',1)
 txt(x-290,843,['Keep the index extended and clear.','Bring all four pads toward the thumb.'][i],31,navy,1)
txt(65,948,'Photograph from the palm and side with a ruler in the pad plane. Check each gap separately.',30)
txt(65,1010,'Release and repeat five times. Record any rubbing, missed contacts or fingers that stay curled.',29)
txt(65,1110,'Both simulated poses passed only 1 of 15 stiffness cases. These targets still need a physical test.',26,orange,1)
for i,a in enumerate(pages,1):
 a.save(str(i)+'.png');a.resize((600,476)).save('preview'+str(i)+'.png')
pages[0].save('DexKit-guide.pdf',save_all=True,append_images=pages[1:],resolution=150)
