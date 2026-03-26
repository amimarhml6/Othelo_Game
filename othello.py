import pygame, sys,copy

pygame.init()


SIZE = 8          # 8x8 cases
CELL = 60         # taille d'une case
MARGIN = 60
WINDOW = SIZE * CELL + 2 * MARGIN
WINDOW_H = WINDOW + 60 

VERT = (20, 120, 20)
CAN_PLAY = (100, 200, 100)
NOIR = (0, 0, 0)
BLANC = (255, 255, 255)
HUD_BG = (40, 40, 40)
HUD_TEXT = (255, 255, 255)
BUTTON_BG = (200, 60, 60)


screen = pygame.display.set_mode((WINDOW, WINDOW_H))
pygame.display.set_caption("Othello Game")

font = pygame.font.SysFont(None, 23)

def new_board():
    b = [[0 for _ in range(SIZE)] for _ in range(SIZE)]
    mid = SIZE // 2
    b[mid-1][mid-1] = -1
    b[mid][mid] = -1
    b[mid-1][mid] = 1
    b[mid][mid-1] = 1

    return b

board = new_board()
player = 1  # 1 = noir, -1 = blanc
game_over = False  # indique si la partie est terminée
passed = 0  # indique si un joueur a passé son tour (1 pour noir, -1 pour blanc, 0 sinon)

def reset_board():
    global board, player, game_over,passed
    board = new_board()
    player = 1
    game_over = False
    passed = 0

def draw_board():
    screen.fill(VERT)
    for r in range(SIZE):
        for c in range(SIZE):
            x = MARGIN + c*CELL
            y = MARGIN + r*CELL
            pygame.draw.rect(screen, (0,0,0), (x, y, CELL, CELL), 1)
            v = board[r][c]
            if v != 0:
                color = NOIR if v == 1 else BLANC
                pygame.draw.circle(screen, color, (x + CELL//2, y + CELL//2), CELL//2 - 5)

def pos_from_mouse(mx, my):
    
    if not (MARGIN <= mx < MARGIN + SIZE*CELL and MARGIN <= my < MARGIN + SIZE*CELL):
        return None
    col = (mx - MARGIN) // CELL
    row = (my - MARGIN) // CELL
    return int(row), int(col)


directions = [(-1, -1), (-1, 0), (-1, 1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]

def possible_moves_forPlayer(board_state,player_param):
    moves = set()
    opp = -player_param 
    for r in range(SIZE):
        for c in range(SIZE):
            if board_state[r][c] != 0:
                continue  
            for dr, dc in directions:
                nr = r + dr
                nc = c + dc

                if not (0 <= nr < SIZE and 0 <= nc < SIZE):
                    continue
                if board_state[nr][nc] != opp:
                    continue
                
                while 0 <= nr < SIZE and 0 <= nc < SIZE and board_state[nr][nc] == opp:
                    nr += dr
                    nc += dc
                # si khyrjna de la boucle psq khrjna mn l plateau alors mkch hal
                if not (0 <= nr < SIZE and 0 <= nc < SIZE):
                    continue
                # ida tahna f pion du joueur courant alors hada le coup est valide
                if board_state[nr][nc] == player_param:
                    moves.add((r, c))
                    break  # manhs9ch nchof d'autre directions pour cette case psq valid whda tkfi(mkch duplication)
    return list(moves)


def draw_possible_moves():
    if game_over==True:
        return
    
    for r, c in possible_moves_forPlayer(board,player):
        x = MARGIN + c*CELL
        y = MARGIN + r*CELL
        pygame.draw.circle(screen, CAN_PLAY, (x+CELL//2 , y+CELL//2 ),CELL//2 - 5 )



def board_after_Click(r,c):
    global player, game_over,passed

    if game_over:
        return False

    valid = possible_moves_forPlayer(board,player)
    if (r, c) not in valid:
        passed=0
        return False
    
    board[r][c] = player
    opp = -player

    for dr,dc in directions:
        nr=r+dr
        nc=c+dc
        captured=[]

        if not(0<=nr<SIZE and 0<=nc<SIZE):
            continue
        if(board[nr][nc]!=opp):
            continue
        while 0 <= nr < SIZE and 0 <= nc < SIZE and board[nr][nc] == opp:
            captured.append((nr, nc))
            nr += dr
            nc += dc

        if(0<=nr<SIZE and 0<=nc<SIZE and board[nr][nc]==player):
            for cr,cc in captured:
                board[cr][cc]=player

    player = -player

    next_moves = possible_moves_forPlayer(board,player)    # coups pour le joueur qui vient d'obtenir le tour
    if len(next_moves) == 0:
        # si le joueur suivant n'a pas de coups, vérifier l'autre joueur
        other_moves = possible_moves_forPlayer(board,-player)
        if len(other_moves) == 0:
            # aucun des deux n'a de coups => fin de partie
            passed=2 # indique que les deux joueurs ont passé
            game_over = True
        else:
            # l'un doit passer : revenir au joueur précédent (on fait un pass)
            passed = player 
            player = -player 
            
    return True
        
def Calc_Score(board_state,player):
    Score =0
    for r in range(SIZE):
        for c in range(SIZE):
            if(board_state[r][c]==player):
                Score+=1
    return Score

# bouton reset
BUTTON_W = 70
BUTTON_H = 30
button_rect = pygame.Rect(WINDOW - BUTTON_W - 15, WINDOW + 15, BUTTON_W, BUTTON_H)

def draw_HUD():
    pygame.draw.rect(screen, HUD_BG, (0, WINDOW, WINDOW, 60))
    black_score = Calc_Score(board,1)
    white_score = Calc_Score(board,-1)
    if game_over:
        turn_str = "Game over"
    else:
        turn_str = "Black" if player == 1 else "White"
    
    if passed == 1:
        Passed_STR = " Black (passed)"
    elif passed == -1:
        Passed_STR = " White (passed)"
    elif passed == 2:
        Passed_STR = " Both players passed"
    else:
        Passed_STR = ""

    text = font.render(
        f"Score: Black={black_score}   White={white_score}   Turn: {turn_str}   {Passed_STR}", True, HUD_TEXT
    )
    screen.blit(text, (20, WINDOW + 18))

    # bouton reset
    pygame.draw.rect(screen, BUTTON_BG, button_rect, border_radius=6)
    label = font.render("Reset", True, (255, 255, 255))
    screen.blit(label, label.get_rect(center=button_rect.center))

#-------------------------------------------------------------------------------------------------------------------------#
# BOT AI PLAYER


def apply_move_on_board(board_state, r, c, player_param):
    board_state[r][c] = player_param
    opp = -player_param
    for dr, dc in directions:
        nr = r + dr
        nc = c + dc
        captured = []
        if not (0 <= nr < SIZE and 0 <= nc < SIZE):
            continue
        if board_state[nr][nc] != opp:
            continue
        while 0 <= nr < SIZE and 0 <= nc < SIZE and board_state[nr][nc] == opp:
            captured.append((nr, nc))
            nr += dr
            nc += dc
        if 0 <= nr < SIZE and 0 <= nc < SIZE and board_state[nr][nc] == player_param:
            for (cr, cc) in captured:
                board_state[cr][cc] = player_param

def evaluate_board(board_state):
    black = Calc_Score(board_state, 1)
    white = Calc_Score(board_state, -1)
    return white - black  # on maximise pour blanc

DEPTH = 4
ORIG_DEPTH = DEPTH - 2  

table = []
def add_table(value): table.append(value)
def clear_table(): table.clear()
def afficher_table(): print("Table (niveau 2):", table)

def minmax(board_state, player_param, depth):
    moves = possible_moves_forPlayer(board_state, player_param)
    if depth == 0 or (len(moves) == 0 and len(possible_moves_forPlayer(board_state, -player_param)) == 0):
        
        if ORIG_DEPTH == depth:
            add_table(evaluate_board(board_state))
        return evaluate_board(board_state), None
    if len(moves) == 0:
        score, _ = minmax(board_state, -player_param, depth - 1)
        return score, None

    best_move = None
    if player_param == -1:
        best_score = -10**9
        for m in moves:
            bcopy = copy.deepcopy(board_state)
            apply_move_on_board(bcopy, m[0], m[1], player_param)
            score, _ = minmax(bcopy, -player_param, depth - 1)

            if score > best_score:
                best_score = score
                best_move = m
                if depth == ORIG_DEPTH:
                    add_table(best_move)
    else:
        best_score = 10**9
        for m in moves:
            bcopy = copy.deepcopy(board_state)
            apply_move_on_board(bcopy, m[0], m[1], player_param)
            score, _ = minmax(bcopy, -player_param, depth - 1)
            if score < best_score:
                best_score = score
                best_move = m
    return best_score, best_move

def ai_move():
    global player, game_over, passed
    if game_over: 
        return
    moves = possible_moves_forPlayer(board, -1)
    if not moves:
        other = possible_moves_forPlayer(board,1)
        if not other: game_over = True
        else:
            passed = -1
            player = 1
        return

    clear_table()
    _, move = minmax(board, -1, DEPTH)
    afficher_table()
    if move: 
        board_after_Click(*move)

running = True
while running:
    draw_board()
    draw_possible_moves()
    draw_HUD()
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            running = False
        elif ev.type == pygame.MOUSEBUTTONDOWN:
            mx, my = ev.pos
            if button_rect.collidepoint((mx, my)):
                reset_board()
            else:
                if game_over: #ida game over == true man9derch ncliki 3la hata haja sauf reset
                    continue
                pos = pos_from_mouse(mx, my)
                if pos:
                    r, c = pos
                    moved = board_after_Click(r, c)
                    #si coup joué et c’est maintenant au tour de l’IA (blanc)
                    if moved and not game_over and player == -1:
                        ai_move()

        
    pygame.display.flip()
    

pygame.quit()
sys.exit()
