import pygame, random, math, array, sys, os, json

APP_NAME = "Pixel Tetris"
SAVE_FILE = "tetris_save.json"
GRID_W, GRID_H = 10, 20
COLORS = [(235,25,45),(35,205,55),(25,95,225),(235,200,25),(235,115,15),(195,35,215),(25,185,215)]
SHAPES = [
    [[1,1,1,1]], [[1,1],[1,1]], [[0,1,0],[1,1,1]],
    [[0,1,1],[1,1,0]], [[1,1,0],[0,1,1]], [[1,0,0],[1,1,1]], [[0,0,1],[1,1,1]]
]
PANEL_BG=(0,0,0); PANEL_BG_PRESSED=(0,35,12); TEXT_GREEN=(80,255,110)
DAS_DELAY=0.13; DAS_REPEAT=0.06; HOLD_HARD_DROP=0.15; MOVE_SFX_COOLDOWN=0.045

def load_best():
    try:
        with open(SAVE_FILE,"r",encoding="utf-8") as f: return int(json.load(f).get("best",0))
    except Exception: return 0

def save_best(s):
    try:
        with open(SAVE_FILE,"w",encoding="utf-8") as f: json.dump({"best":int(s)},f)
    except Exception: pass

def make_app_icon():
    icon = pygame.Surface((32,32), pygame.SRCALPHA)
    for bx,by,col in [(2,2,(235,25,45)),(11,2,(235,25,45)),(20,2,(235,25,45)),
                      (2,20,(35,205,55)),(11,20,(35,205,55)),(20,20,(35,205,55)),(20,11,(235,25,45))]:
        pygame.draw.rect(icon,(0,0,0),(bx-1,by-1,11,11))
        pygame.draw.rect(icon,col,(bx,by,9,9))
        pygame.draw.rect(icon,(255,255,255),(bx+1,by+1,7,2))
    return icon

FONT = {
 ' ':["00000"]*7,
 '0':["01110","10001","10011","10101","11001","10001","01110"],
 '1':["00100","01100","00100","00100","00100","00100","01110"],
 '2':["01110","10001","00001","00110","01000","10000","11111"],
 '3':["11110","00001","00001","01110","00001","00001","11110"],
 '4':["00010","00110","01010","10010","11111","00010","00010"],
 '5':["11111","10000","11110","00001","00001","10001","01110"],
 '6':["00110","01000","10000","11110","10001","10001","01110"],
 '7':["11111","00001","00010","00100","01000","01000","01000"],
 '8':["01110","10001","10001","01110","10001","10001","01110"],
 '9':["01110","10001","10001","01111","00001","00010","01100"],
 'A':["01110","10001","10001","11111","10001","10001","10001"],
 'B':["11110","10001","10001","11110","10001","10001","11110"],
 'C':["01110","10001","10000","10000","10000","10001","01110"],
 'D':["11110","10001","10001","10001","10001","10001","11110"],
 'E':["11111","10000","10000","11110","10000","10000","11111"],
 'F':["11111","10000","10000","11110","10000","10000","10000"],
 'G':["01110","10001","10000","10111","10001","10001","01111"],
 'H':["10001","10001","10001","11111","10001","10001","10001"],
 'I':["01110","00100","00100","00100","00100","00100","01110"],
 'J':["00111","00010","00010","00010","00010","10010","01100"],
 'K':["10001","10010","10100","11000","10100","10010","10001"],
 'L':["10000","10000","10000","10000","10000","10000","11111"],
 'M':["10001","11011","10101","10101","10001","10001","10001"],
 'N':["10001","11001","10101","10011","10001","10001","10001"],
 'O':["01110","10001","10001","10001","10001","10001","01110"],
 'P':["11110","10001","10001","11110","10000","10000","10000"],
 'Q':["01110","10001","10001","10001","10101","10010","01101"],
 'R':["11110","10001","10001","11110","10100","10010","10001"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 'T':["11111","00100","00100","00100","00100","00100","00100"],
 'U':["10001","10001","10001","10001","10001","10001","01110"],
 'V':["10001","10001","10001","10001","10001","01010","00100"],
 'W':["10001","10001","10001","10101","10101","11011","10001"],
 'X':["10001","10001","01010","00100","01010","10001","10001"],
 'Y':["10001","10001","01010","00100","00100","00100","00100"],
 'Z':["11111","00001","00010","00100","01000","10000","11111"]
}

def pixel_text_size(t,s): return max(0,len(t)*6*s-s), 7*s

def draw_pixel_text(surf,t,x,y,s,c):
    cx=x
    for ch in t.upper():
        g=FONT.get(ch,FONT[' '])
        for ri,row in enumerate(g):
            for ci,b in enumerate(row):
                if b=='1': pygame.draw.rect(surf,c,(cx+ci*s,y+ri*s,s,s))
        cx+=6*s

def draw_pixel_text_center(surf,t,cx,cy,s,c):
    w,h=pixel_text_size(t,s); draw_pixel_text(surf,t,int(cx-w/2),int(cy-h/2),s,c)

def mix(c1,c2,t): return (int(c1[0]+(c2[0]-c1[0])*t),int(c1[1]+(c2[1]-c1[1])*t),int(c1[2]+(c2[2]-c1[2])*t))

BLOCK_MATRIX = ["00000000","01111110","01221110","01122110","01112310","01133310","01344410","00000000"]
_block_cache={}

def get_pixel_block(size,color):
    k=(size,color)
    if k in _block_cache: return _block_cache[k]
    pal={'0':mix(color,(0,0,0),0.68),'1':color,'2':mix(color,(255,255,255),0.72),
         '3':mix(color,(0,0,0),0.30),'4':mix(color,(0,0,0),0.50)}
    base=pygame.Surface((8,8))
    for y,row in enumerate(BLOCK_MATRIX):
        for x,ch in enumerate(row): base.set_at((x,y),pal[ch])
    final=pygame.transform.scale(base,(size,size))
    _block_cache[k]=final
    return final

def make_sfx(freqs,dur=0.07,vol=0.22,square=True):
    sr=16000; n=int(sr*dur); samples=array.array("h"); seg=max(1,n//max(1,len(freqs)))
    for f in freqs:
        phase=0.0
        for i in range(seg):
            env=min(1.0,i/(sr*0.004))*(1.0-i/seg); phase+=f/sr
            v=(0.55 if math.sin(2*math.pi*phase)>=0 else -0.55) if square else math.sin(2*math.pi*phase)
            samples.append(int(v*env*vol*32767))
    return pygame.mixer.Sound(buffer=samples.tobytes())

class Tetris:
    def __init__(self): self.reset()
    def next_from_bag(self):
        if not self.bag:
            self.bag=list(range(len(SHAPES))); random.shuffle(self.bag)
        return self.bag.pop()
    def reset(self):
        self.board=[[0]*GRID_W for _ in range(GRID_H)]
        self.score=0; self.lines=0; self.level=1; self.game_over=False; self.paused=False
        self.fall_timer=0.0; self.bag=[]; self.just_leveled_up=False; self.spawn_piece()
    def spawn_piece(self):
        idx=self.next_from_bag(); nxt=self.next_from_bag(); self.bag.append(nxt)
        px=(GRID_W-len(SHAPES[idx][0]))//2
        self.piece={"shape":[r[:] for r in SHAPES[idx]],"color":COLORS[idx],"x":px,"y":0}
        self.next_idx=nxt; self.fall_timer=0.0
        if self.collide(self.piece["x"],self.piece["y"],self.piece["shape"]): self.game_over=True
    def collide(self,px,py,shape):
        for y,row in enumerate(shape):
            for x,v in enumerate(row):
                if v:
                    bx,by=px+x,py+y
                    if bx<0 or bx>=GRID_W or by>=GRID_H: return True
                    if by>=0 and self.board[by][bx]: return True
        return False
    def lock_piece(self):
        for y,row in enumerate(self.piece["shape"]):
            for x,v in enumerate(row):
                if v:
                    bx,by=self.piece["x"]+x,self.piece["y"]+y
                    if 0<=by<GRID_H and 0<=bx<GRID_W: self.board[by][bx]=self.piece["color"]
        cleared=0; new_board=[]
        for row in self.board:
            if all(row): cleared+=1
            else: new_board.append(row)
        while len(new_board)<GRID_H: new_board.insert(0,[0]*GRID_W)
        self.board=new_board; old_level=self.level
        if cleared:
            self.score+=[0,100,300,500,800][cleared]*self.level
            self.lines+=cleared; self.level=1+self.lines//10
            if self.level>old_level: self.just_leveled_up=True
        return cleared
    @staticmethod
    def rotate_shape(shape):
        rows,cols=len(shape),len(shape[0])
        return [[shape[rows-1-y][x] for y in range(rows)] for x in range(cols)]
    def move(self,dx):
        if self.game_over or self.paused: return False
        if not self.collide(self.piece["x"]+dx,self.piece["y"],self.piece["shape"]):
            self.piece["x"]+=dx; return True
        return False
    def rotate(self):
        if self.game_over or self.paused: return False
        rot=self.rotate_shape(self.piece["shape"])
        for off in (0,-1,1,-2,2):
            if not self.collide(self.piece["x"]+off,self.piece["y"],rot):
                self.piece["x"]+=off; self.piece["shape"]=rot; return True
        return False
    def soft_drop(self):
        if self.game_over or self.paused: return False
        if not self.collide(self.piece["x"],self.piece["y"]+1,self.piece["shape"]):
            self.piece["y"]+=1; self.score+=1; self.fall_timer=0.0; return True
        self._finish_piece(); return False
    def hard_drop(self):
        if self.game_over or self.paused: return
        dist=0
        while not self.collide(self.piece["x"],self.piece["y"]+1,self.piece["shape"]):
            self.piece["y"]+=1; dist+=1
        self.score+=dist*2; self._finish_piece()
    def _finish_piece(self):
        cleared=self.lock_piece(); self.spawn_piece(); return cleared
    def fall_interval(self): return max(0.075, 0.45-(self.level-1)*0.045)
    def update(self,dt):
        if self.game_over or self.paused: return
        self.fall_timer+=dt
        if self.fall_timer>=self.fall_interval():
            self.fall_timer=0.0
            if not self.collide(self.piece["x"],self.piece["y"]+1,self.piece["shape"]): self.piece["y"]+=1
            else: self._finish_piece()

def stepped_points(x,y,w,h,cut):
    s=max(1,cut//2); c=cut
    return [(x+c,y),(x+w-c,y),(x+w-c,y+s),(x+w-s,y+s),(x+w-s,y+c),(x+w,y+c),
            (x+w,y+h-c),(x+w-s,y+h-c),(x+w-s,y+h-s),(x+w-c,y+h-s),(x+w-c,y+h),
            (x+c,y+h),(x+c,y+h-s),(x+s,y+h-s),(x+s,y+h-c),(x,y+h-c),
            (x,y+c),(x+s,y+c),(x+s,y+s),(x+c,y+s)]

def draw_black_box(surf,rect,pressed=False):
    r=pygame.Rect(rect); fill=PANEL_BG_PRESSED if pressed else PANEL_BG
    cut=max(4,int(min(r.w,r.h)*0.10))
    pygame.draw.polygon(surf,fill,stepped_points(r.x,r.y,r.w,r.h,cut))
    return r.inflate(-8,-8)

def draw_score_box(screen,rect,label,value):
    inner=draw_black_box(screen,rect); val_str=str(value)
    max_chars=max(len(label),len(val_str))
    scale=max(2,min((inner.w-max(8,inner.w//10))//max(1,max_chars*6),(inner.h-max(8,inner.h//8))//16))
    lw,lh=pixel_text_size(label,scale); vw,vh=pixel_text_size(val_str,scale)
    top_y=inner.centery-(lh+scale*2+vh)//2
    draw_pixel_text(screen,label,inner.centerx-lw//2,top_y,scale,TEXT_GREEN)
    draw_pixel_text(screen,val_str,inner.centerx-vw//2,top_y+lh+scale*2,scale,TEXT_GREEN)

def draw_next_box(screen,rect,next_idx):
    inner=draw_black_box(screen,rect); label="NEXT"
    scale=max(2,min(inner.w//(len(label)*6+4),int(inner.h*0.22)//7))
    lw,lh=pixel_text_size(label,scale)
    draw_pixel_text(screen,label,inner.centerx-lw//2,inner.y+max(8,inner.h//18),scale,TEXT_GREEN)
    shape=SHAPES[next_idx]; color=COLORS[next_idx]; rows,cols=len(shape),len(shape[0])
    area_y=inner.y+lh+max(14,inner.h//12); area_h=inner.bottom-area_y-max(8,inner.h//18)
    area_w=inner.w-max(16,inner.w//10); mini=max(10,min(area_w//max(1,cols),area_h//max(1,rows)))
    ox=inner.centerx-(cols*mini)//2; oy=area_y+(area_h-rows*mini)//2
    spr=get_pixel_block(mini,color)
    for ry,row in enumerate(shape):
        for rx,v in enumerate(row):
            if v: screen.blit(spr,(ox+rx*mini,oy+ry*mini))

class RectButton:
    def __init__(self,rect,icon,label,action,repeat=False,retro=False):
        self.rect=pygame.Rect(rect); self.icon=icon; self.label=label; self.action=action
        self.repeat=repeat; self.retro=retro; self.pressed=False; self.hold_time=0.0
        self.did_repeat=False; self.did_hard=False
    def contains(self,pos): return self.rect.collidepoint(pos)
    def draw(self,screen):
        r=self.rect
        if self.retro:
            inner=draw_black_box(screen,r,pressed=self.pressed)
            if self.label:
                scale=max(2,min((inner.w-8)//(max(1,len(self.label))*6),(inner.h-6)//7))
                draw_pixel_text_center(screen,self.label,inner.centerx,inner.centery,scale,TEXT_GREEN)
            return
        inner=draw_black_box(screen,r.move(0,2 if self.pressed else 0),pressed=self.pressed)
        green=TEXT_GREEN; cx,cy=inner.centerx,inner.centery; s=int(min(inner.w,inner.h)*0.34)
        if self.icon=="left":
            pygame.draw.polygon(screen,green,[(cx+s,cy-s),(cx-s,cy),(cx+s,cy+s)])
        elif self.icon=="right":
            pygame.draw.polygon(screen,green,[(cx-s,cy-s),(cx+s,cy),(cx-s,cy+s)])
        elif self.icon=="down_drop":
            s2=int(s*0.85)
            pygame.draw.polygon(screen,green,[(cx-s2,cy-s2-4),(cx+s2,cy-s2-4),(cx,cy+2)])
            pygame.draw.rect(screen,green,(cx-s2,cy+s2+4,s2*2,max(4,s2//3)))
        elif self.icon=="rotate":
            pygame.draw.arc(screen,green,pygame.Rect(cx-s,cy-s,s*2,s*2),0.55,5.4,max(4,s//4))
            ax,ay=cx+int(s*0.55),cy-int(s*0.88)
            pygame.draw.polygon(screen,green,[(ax-s//2,ay-s//3),(ax+s//2,ay+s//5),(ax-s//3,ay+s//2)])

def make_slate_brick_background(w,h):
    surf=pygame.Surface((w,h)); surf.fill((12,16,26))
    bw=max(64,w//9); bh=max(30,bw//2)
    for y in range(0,h//bh+2):
        offset=0 if y%2==0 else bw//2
        for x in range(-1,w//bw+2):
            bx=x*bw+offset; by=y*bh; rect=pygame.Rect(bx+2,by+2,bw-4,bh-4)
            shade=((x*7+y*13)%5)*4
            base=(36+shade,48+shade,78+shade); hi=(74+shade,94+shade,136+shade); lo=(22+shade,30+shade,50+shade)
            pygame.draw.rect(surf,base,rect)
            pygame.draw.line(surf,hi,rect.topleft,rect.topright,2)
            pygame.draw.line(surf,hi,rect.topleft,rect.bottomleft,2)
            pygame.draw.line(surf,lo,rect.bottomleft,rect.bottomright,2)
            pygame.draw.line(surf,lo,rect.topright,rect.bottomright,2)
    return surf

def compute_layout(W,H):
    controls_h=int(H*0.17); margin=int(W*0.02); gap=max(8,int(W*0.012)); top_m=max(10,int(H*0.012))
    side_w=max(150,min(int(W*0.285),int(W*0.32))); frame_pad=max(5,int(W*0.009))
    main_h=H-controls_h-top_m-gap-frame_pad*2
    avail_w=W-side_w-margin*2-gap-frame_pad*2
    cell=max(16,min(avail_w//GRID_W,main_h//GRID_H))
    board_w=cell*GRID_W; board_h=cell*GRID_H
    board_x=margin+frame_pad+max(0,(avail_w-board_w)//2)
    board_y=top_m+frame_pad+max(0,(main_h-board_h)//2)
    side_x=board_x+board_w+frame_pad+gap; side_w=W-side_x-margin
    return {"cell":cell,"frame_pad":frame_pad,
            "board":pygame.Rect(board_x,board_y,board_w,board_h),
            "side":pygame.Rect(side_x,board_y,side_w,board_h),
            "controls":pygame.Rect(0,H-controls_h,W,controls_h),
            "W":W,"H":H,"margin":margin,"gap":gap}

def draw_game(screen,bg,game,layout,bottom_buttons,pause_btn,reset_btn,best_score):
    screen.blit(bg,(0,0)); cell=layout["cell"]; board=layout["board"]; side=layout["side"]; frame_pad=layout["frame_pad"]
    outer=board.inflate(frame_pad*2,frame_pad*2)
    field_bg=pygame.Surface((board.w,board.h),pygame.SRCALPHA); field_bg.fill((8,10,18,225))
    screen.blit(field_bg,board.topleft)
    pygame.draw.rect(screen,(225,220,205),outer,frame_pad,border_radius=2)
    pygame.draw.rect(screen,(20,20,20),outer.inflate(2,2),2)
    for x in range(1,GRID_W):
        pygame.draw.line(screen,(26,32,48),(board.x+x*cell,board.y),(board.x+x*cell,board.bottom),1)
    for y in range(1,GRID_H):
        pygame.draw.line(screen,(26,32,48),(board.x,board.y+y*cell),(board.right,board.y+y*cell),1)
    for y in range(GRID_H):
        for x in range(GRID_W):
            c=game.board[y][x]
            if c: screen.blit(get_pixel_block(cell,c),(board.x+x*cell,board.y+y*cell))
    if not game.game_over:
        p=game.piece; spr=get_pixel_block(cell,p["color"])
        for y,row in enumerate(p["shape"]):
            for x,v in enumerate(row):
                if v: screen.blit(spr,(board.x+(p["x"]+x)*cell,board.y+(p["y"]+y)*cell))
    pad=max(6,int(side.w*0.045)); ix=side.x+pad; iw=side.w-pad*2; gap_v=max(6,int(side.h*0.014))
    y_cur=side.y; h_score=int(side.h*0.13); h_level=int(side.h*0.13); h_lines=int(side.h*0.13)
    h_next=int(side.h*0.25); h_btn=int(side.h*0.105)
    draw_score_box(screen,(ix,y_cur,iw,h_score),"SCORE",game.score); y_cur+=h_score+gap_v
    draw_score_box(screen,(ix,y_cur,iw,h_level),"LEVEL",game.level); y_cur+=h_level+gap_v
    draw_score_box(screen,(ix,y_cur,iw,h_lines),"LINES",game.lines); y_cur+=h_lines+gap_v
    draw_next_box(screen,(ix,y_cur,iw,h_next),game.next_idx); y_cur+=h_next+gap_v*2
    pause_btn.rect=pygame.Rect(ix,y_cur,iw,h_btn); y_cur+=h_btn+gap_v
    reset_btn.rect=pygame.Rect(ix,y_cur,iw,h_btn)
    pause_btn.label="PAUSE" if not game.paused else "PLAY"
    pause_btn.draw(screen); reset_btn.draw(screen)
    if game.paused and not game.game_over:
        ov=pygame.Surface((board.w,board.h//3),pygame.SRCALPHA); ov.fill((0,0,0,210))
        screen.blit(ov,(board.x,board.centery-ov.get_height()//2))
        draw_pixel_text_center(screen,"PAUSED",board.centerx,board.centery,max(3,cell//5),TEXT_GREEN)
    if game.game_over:
        ov=pygame.Surface((board.w,board.h//2),pygame.SRCALPHA); ov.fill((0,0,0,225))
        screen.blit(ov,(board.x,board.centery-ov.get_height()//2))
        draw_pixel_text_center(screen,"GAME OVER",board.centerx,board.centery-cell,max(3,cell//5),TEXT_GREEN)
        draw_pixel_text_center(screen,f"BEST {best_score}",board.centerx,board.centery+cell,max(2,cell//7),TEXT_GREEN)
        draw_pixel_text_center(screen,"PRESS RESET",board.centerx,board.centery+cell*2,max(2,cell//7),TEXT_GREEN)
    for b in bottom_buttons: b.draw(screen)

def main():
    pygame.init()
    sfx={}
    try:
        pygame.mixer.pre_init(16000,-16,1,512); pygame.mixer.init()
        sfx={"move":make_sfx([520],0.035,0.16),"rotate":make_sfx([640,820],0.06,0.18),
             "drop":make_sfx([240,150],0.07,0.22),
             "levelup":make_sfx([523,659,784,1046],0.32,0.28,square=False)}
    except Exception: sfx={}
    def play_sfx(n):
        if n in sfx:
            try: sfx[n].play()
            except Exception: pass
    pygame.display.set_caption(APP_NAME)
    try: pygame.display.set_icon(make_app_icon())
    except Exception: pass
    is_fullscreen=True
    try: screen=pygame.display.set_mode((0,0),pygame.FULLSCREEN)
    except Exception: screen=pygame.display.set_mode((0,0))
    clock=pygame.time.Clock()
    try: pygame.key.set_repeat(160,45)
    except Exception: pass
    game=Tetris(); best_score=load_best(); ui={}; state={"elapsed":0.0,"last_move_sfx":-1.0}
    def move_sfx():
        if state["elapsed"]-state["last_move_sfx"]>=MOVE_SFX_COOLDOWN:
            state["last_move_sfx"]=state["elapsed"]; play_sfx("move")
    def do_move(dx):
        if game.move(dx): move_sfx()
    def do_rotate():
        if game.rotate(): play_sfx("rotate")
    def do_down_tap():
        if game.soft_drop(): play_sfx("move")
    def do_hard_drop():
        game.hard_drop(); play_sfx("drop")
    def do_reset():
        nonlocal best_score
        if game.score>best_score:
            best_score=game.score; save_best(best_score)
        game.reset()
    def toggle_pause():
        if not game.game_over: game.paused=not game.paused
    def toggle_fullscreen():
        nonlocal screen,is_fullscreen
        is_fullscreen=not is_fullscreen
        try:
            screen=pygame.display.set_mode((0,0),pygame.FULLSCREEN) if is_fullscreen else pygame.display.set_mode((900,820),pygame.RESIZABLE)
        except Exception: screen=pygame.display.set_mode((0,0))
        rebuild_ui()
    def rebuild_ui():
        W,H=screen.get_size(); layout=compute_layout(W,H); bg=make_slate_brick_background(W,H)
        ctrl=layout["controls"]; btn_gap=max(8,int(W*0.015))
        btn_size=max(46,int(min((ctrl.h-btn_gap*2)/2,W*0.17)))
        total_sq=btn_size*2+btn_gap; sq_x=(W-total_sq)//2; sq_y=ctrl.y+(ctrl.h-total_sq)//2
        bx=lambda col: sq_x+col*(btn_size+btn_gap)
        by=lambda row: sq_y+row*(btn_size+btn_gap)
        btn_left=RectButton((bx(0),by(0),btn_size,btn_size),"left",None,lambda:do_move(-1),repeat=True)
        btn_right=RectButton((bx(1),by(0),btn_size,btn_size),"right",None,lambda:do_move(1),repeat=True)
        btn_rotate=RectButton((bx(0),by(1),btn_size,btn_size),"rotate",None,do_rotate,repeat=False)
        btn_down=RectButton((bx(1),by(1),btn_size,btn_size),"down_drop",None,do_down_tap,repeat=False)
        pause_btn=RectButton((0,0,100,50),None,"PAUSE",toggle_pause,retro=True)
        reset_btn=RectButton((0,0,100,50),None,"RESET",do_reset,retro=True)
        ui.update({"W":W,"H":H,"layout":layout,"bg":bg,"btn_left":btn_left,"btn_right":btn_right,
                   "btn_rotate":btn_rotate,"btn_down":btn_down,"pause_btn":pause_btn,"reset_btn":reset_btn,
                   "bottom_buttons":[btn_left,btn_right,btn_rotate,btn_down]})
    rebuild_ui()
    touch_down=False; touch_pos=(0,0); back_key=getattr(pygame,"K_AC_BACK",None); running=True
    while running:
        dt=min(clock.tick(60)/1000.0,0.05); state["elapsed"]+=dt
        btn_left=ui["btn_left"]; btn_right=ui["btn_right"]; btn_rotate=ui["btn_rotate"]
        btn_down=ui["btn_down"]; pause_btn=ui["pause_btn"]; reset_btn=ui["reset_btn"]
        bottom_buttons=ui["bottom_buttons"]
        for event in pygame.event.get():
            if event.type==pygame.QUIT: running=False
            elif event.type==pygame.VIDEORESIZE and not is_fullscreen:
                try: screen=pygame.display.set_mode((event.w,event.h),pygame.RESIZABLE)
                except Exception: pass
                rebuild_ui()
            elif event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE or (back_key is not None and event.key==back_key): running=False
                elif event.key in (pygame.K_F11,pygame.K_f): toggle_fullscreen()
                elif event.key==pygame.K_LEFT: do_move(-1)
                elif event.key==pygame.K_RIGHT: do_move(1)
                elif event.key==pygame.K_DOWN: do_down_tap()
                elif event.key in (pygame.K_UP,pygame.K_x): do_rotate()
                elif event.key==pygame.K_SPACE: do_hard_drop()
                elif event.key==pygame.K_p: toggle_pause()
                elif event.key==pygame.K_r: do_reset()
            elif event.type==pygame.MOUSEBUTTONDOWN:
                touch_down=True; touch_pos=event.pos; pos=event.pos
                for b in (btn_left,btn_right,btn_rotate):
                    if b.contains(pos):
                        b.pressed=True; b.hold_time=0.0; b.did_repeat=False; b.action(); break
                if btn_down.contains(pos):
                    btn_down.pressed=True; btn_down.hold_time=0.0; btn_down.did_hard=False; btn_down.action()
                if pause_btn.contains(pos): pause_btn.pressed=True; toggle_pause()
                elif reset_btn.contains(pos): reset_btn.pressed=True; do_reset()
            elif event.type==pygame.MOUSEMOTION:
                if touch_down: touch_pos=event.pos
            elif event.type==pygame.MOUSEBUTTONUP:
                touch_down=False
                for b in bottom_buttons: b.pressed=False
                btn_down.did_hard=False; pause_btn.pressed=False; reset_btn.pressed=False
        if not touch_down:
            for b in bottom_buttons: b.pressed=False
            btn_down.did_hard=False
        else:
            for b in (btn_left,btn_right):
                if b.contains(touch_pos) and b.pressed and b.repeat:
                    b.hold_time+=dt
                    if not b.did_repeat:
                        if b.hold_time>=DAS_DELAY: b.did_repeat=True; b.hold_time=0.0; b.action()
                    else:
                        while b.hold_time>=DAS_REPEAT: b.hold_time-=DAS_REPEAT; b.action()
            if btn_down.contains(touch_pos) and btn_down.pressed:
                btn_down.hold_time+=dt
                if btn_down.hold_time>=HOLD_HARD_DROP and not btn_down.did_hard:
                    btn_down.did_hard=True; do_hard_drop()
        prev_over=game.game_over; game.update(dt)
        if game.score>best_score: best_score=game.score
        if game.game_over and not prev_over: save_best(best_score)
        if game.just_leveled_up: game.just_leveled_up=False; play_sfx("levelup")
        draw_game(screen,ui["bg"],game,ui["layout"],bottom_buttons,pause_btn,reset_btn,best_score)
        pygame.display.flip()
    if game.score>best_score: save_best(game.score)
    pygame.quit(); sys.exit()

if __name__=="__main__": main()
