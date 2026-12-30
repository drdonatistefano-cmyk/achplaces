import json,glob
from PIL import Image,ImageDraw,ImageFont
Q='/home/claude/lavoro/xfoto/';M={}
for f in glob.glob(Q+'meta-*.json'): M.update(json.load(open(f)))
C=json.load(open(Q+'prime.json'));F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',11)
N=[int(x) for x in "6 24 28 32 34 38 42 43 45 49 55 57 59 65 72 77 79 80 86 88 98 108 118 122 128 130 133 137 138 139 142 143 144 146 152 155 166 169 170 171 182 185 186 191 195 199 201 203 207 209 212 213 217 218 220 227 239 244 247 248 250 254 261 265 266 270 272 275 285 286 287 288 289 290 293 294 295 302 304 305 314 316 317 318 320 324 328 330 336 342 345 349 352 365 372 373 375 387 392 399 402 410 411 413 416 418 421 422 427 430 439 441 442 448 452 454 457 470 472 474 477 480 482 486 496 501 502 504 510 512 516 517 523 524 525 537".split()]
W,H=160,122
for s in range(0,len(N),33):
    im=Image.new('RGB',(12*W+20,11*(H+28)),'white');d=ImageDraw.Draw(im)
    for i,n in enumerate(N[s:s+33]):
        k=C[n][0];X,Y=i%3*(4*W+10),i//3*(H+28);d.text((X,Y+H),f'{n} {C[n][2][:44]} ({C[n][3][:22]})',fill='black',font=F)
        for j in range(4):
            m=M.get(f'{k}~{j}')
            if m:
                t=Image.open(Q+'grande/'+m[0]).convert('RGB');t.thumbnail((W-4,H-4));im.paste(t,(X+j*W,Y));d.text((X+j*W+2,Y+H+13),f'{j}: {m[5][:26]}',fill='#777',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',9))
    im.save(f'{Q}fogli/alt{s//33}.jpg',quality=86)
print(len(N))
