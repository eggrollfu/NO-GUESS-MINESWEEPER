# Example file showing a basic pygame "game loop"
import pygame
import random

# pygame setup
pygame.init()
WIDTH, HEIGHT=1280, 720
TILE_SIZE=17
global tiles
font = pygame.font.SysFont(None, 48)
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

class Tile(pygame.sprite.Sprite):
    def __init__(self, position, is_bomb, board_coordinate, adj_bomb_tally=0,is_revealed=False, is_flagged=False):
        super().__init__()
        self.is_bomb = is_bomb
        self.is_revealed = is_revealed
        self.is_flagged = is_flagged
        self.image = unrevealed_square
        self.rect = self.image.get_rect(topleft=position)
        self.position=position
        self.board_coordinate=board_coordinate
        self.adj_bomb_tally=adj_bomb_tally
        if is_bomb:
            self.image=bomb_square    
    def __str__(self):
        return "1" if self.is_bomb else "0" 
    
    def reveal(self, tiles, reveal_count, bomb_count):
        rows=len(tiles)
        cols=len(tiles[0])
        row,col=self.board_coordinate
        adjacent=[(row-1,col-1),(row-1,col),(row-1,col+1),(row,col+1),(row+1,col+1),(row+1,col),(row+1,col-1),(row,col-1)]
        
        #Tile has already been revealed
        if(self.is_revealed):
            return tiles, reveal_count
        #if reveal count is 0, tile must not be a bomb or have a bomb adjacent reset board otherwise
        if(reveal_count==0):
            if(self.is_bomb==False):        
                for r,c in adjacent:
                    if rows>r>=0 and cols>c>=0:
                        if tiles[r][c].is_bomb:
                            tiles=generate_board(rows, cols, bomb_count)
                            return tiles[row][col].reveal(tiles, reveal_count, bomb_count)
                
            else:
                tiles=generate_board(rows, cols, bomb_count)
                return tiles[row][col].reveal(tiles, reveal_count, bomb_count)
        
        #if bomb end game and reveal board
        elif(self.is_bomb):  
            for row in tiles:
                for tile in row:
                    if tile.is_bomb:
                        tile.image = bomb_square  # Reveal all bombs
            self.image=exploded_bomb_square
            #end game
            return (tiles, -1)
        else:
            self.image=revealed_square
        self.is_revealed=True
        #else the tile is safe to reveal
        reveal_count+=1
        
        
        
        for r,c in adjacent:
            if rows>r>=0 and cols>c>=0:
                if tiles[r][c].is_bomb:
                    self.adj_bomb_tally+=1
        
        self.image=revealed_square_images[self.adj_bomb_tally]
        
        #if tile has no adjacent bombs, must cascade reveal to every adjacent tile. 
        if self.adj_bomb_tally==0:
            for r,c in adjacent:
                if rows>r>=0 and cols>c>=0:
                    tiles, reveal_count=tiles[r][c].reveal(tiles, reveal_count, bomb_count)
                    
        return (tiles, reveal_count)
class InputBox:
    def __init__(self, x, y, w, h, font, default_text=''):
        self.rect = pygame.Rect(x, y, w, h)
        self.color_inactive = pygame.Color('black')
        self.color_active = pygame.Color('dodgerblue2')
        self.color = self.color_inactive
        self.text = default_text
        self.font = font
        self.txt_surface = font.render(self.text, True, self.color)
        self.active = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.active = self.rect.collidepoint(event.pos)
            self.color = self.color_active if self.active else self.color_inactive

        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                self.active = False
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.unicode.isdigit():
                self.text += event.unicode
            self.txt_surface = self.font.render(self.text, True, (0, 0, 0))

    def draw(self, screen):
        screen.blit(self.txt_surface, (self.rect.x + 5, self.rect.y + 5))
        pygame.draw.rect(screen, self.color, self.rect, 2)

    def get_value(self):
        return int(self.text) if self.text.isdigit() else 0
        
class Button(pygame.sprite.Sprite):
    def __init__(self, text, size, font, position, text_color=(0, 0, 0),
                 bg_color=(192, 192, 192), border_light=(255, 255, 255), border_dark=(128, 128, 128)):
        super().__init__()
        width, height = size
        self.image = pygame.Surface((width, height))
        self.image.fill(bg_color)

        # Beveled edges
        pygame.draw.line(self.image, border_light, (0, 0), (width - 1, 0))         # Top
        pygame.draw.line(self.image, border_light, (0, 0), (0, height - 1))        # Left
        pygame.draw.line(self.image, border_dark, (0, height - 1), (width - 1, height - 1))  # Bottom
        pygame.draw.line(self.image, border_dark, (width - 1, 0), (width - 1, height - 1))   # Right

        # Text
        text_surface = font.render(text, True, text_color)
        text_rect = text_surface.get_rect(center=(width // 2, height // 2))
        self.image.blit(text_surface, text_rect)

        # Position
        self.rect = self.image.get_rect(topleft=position)

    def is_clicked(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

#Board State


#Groups Initialize
tile_group = pygame.sprite.Group()
game_over_group = pygame.sprite.Group()


def draw_game_over_screen(screen):
    text = font.render("Game Over", True, (255, 0, 0))
    text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    screen.blit(text, text_rect)
    pygame.display.flip()


def generate_board(rows, cols, bomb_count):
    # Clear sprites
    tile_group.empty()
    # Prepare grid positions
    board_width = cols * TILE_SIZE
    board_height = rows * TILE_SIZE
    offset_x = (WIDTH - board_width)//2 
    offset_y = (HEIGHT - board_height)//2
    # Step 1: Generate all grid positions
    all_positions = [(r, c) for r in range(rows) for c in range(cols)]

    # Step 2: Randomly choose bomb positions
    bomb_positions = set(random.sample(all_positions, bomb_count))
    
    # Step 3: Create tiles
    tiles = []
    for r in range(rows):
        row_tiles = []
        for c in range(cols):
            x, y = offset_x + c * TILE_SIZE, offset_y + r * TILE_SIZE
            is_bomb = (r, c) in bomb_positions
            tile = Tile((x, y), is_bomb,(r,c))
            row_tiles.append(tile)
            tile_group.add(tile)
        tiles.append(row_tiles)
        
    return tiles
def setup_menu():
    screen = pygame.display.set_mode((400, 300))
    font = pygame.font.SysFont(None, 32)
    clock = pygame.time.Clock()

    input_rows = InputBox(200, 50, 100, 32, font, '')
    input_cols = InputBox(200, 100, 100, 32, font, '')
    input_bombs = InputBox(200, 150, 100, 32, font, '')

    start_button = Button("Start", (100, 40), font, (150, 220))
    inputs = [input_rows, input_cols, input_bombs]
    all_sprites = pygame.sprite.Group(start_button)

    while True:
        screen.fill((200, 200, 200))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()

            for box in inputs:
                box.handle_event(event)

            if event.type == pygame.MOUSEBUTTONDOWN:
                if start_button.is_clicked(event.pos):
                    return (input_rows.get_value(), input_cols.get_value(), input_bombs.get_value())

        for box in inputs:
            box.draw(screen)

        all_sprites.draw(screen)
        screen.blit(font.render("Rows:", True, (0, 0, 0)), (80, 55))
        screen.blit(font.render("Cols:", True, (0, 0, 0)), (80, 105))
        screen.blit(font.render("Bombs:", True, (0, 0, 0)), (80, 155))

        pygame.display.flip()
        clock.tick(30)

    

#Sprite Initialize
def get_sprite(sheet, x, y, width, height):
    sprite=pygame.Surface((width,height))
    sprite.blit(sheet, (0, 0), (x, y, width, height))
    return sprite

test_surface=pygame.Surface((320,180))
sprite_sheet=pygame.image.load("sprite_sheet.png").convert_alpha()

unrevealed_square=get_sprite(sprite_sheet, 14,195,TILE_SIZE,TILE_SIZE)
revealed_square=get_sprite(sprite_sheet, 31,195,TILE_SIZE,TILE_SIZE)
flagged_square=get_sprite(sprite_sheet, 48,195,TILE_SIZE,TILE_SIZE)
bomb_square=get_sprite(sprite_sheet, 99,195,TILE_SIZE,TILE_SIZE)
exploded_bomb_square=get_sprite(sprite_sheet, 116,195,TILE_SIZE,TILE_SIZE)
wrong_flagged_square=get_sprite(sprite_sheet, 133,195,TILE_SIZE,TILE_SIZE)

one_square=get_sprite(sprite_sheet, 14,211,TILE_SIZE,TILE_SIZE)
two_square=get_sprite(sprite_sheet, 31,211,TILE_SIZE,TILE_SIZE)
three_square=get_sprite(sprite_sheet, 48,211,TILE_SIZE,TILE_SIZE)
four_square=get_sprite(sprite_sheet, 65,211,TILE_SIZE,TILE_SIZE)
five_square=get_sprite(sprite_sheet, 82,211,TILE_SIZE,TILE_SIZE)
six_square=get_sprite(sprite_sheet, 99,211,TILE_SIZE,TILE_SIZE)
seven_square=get_sprite(sprite_sheet, 116,211,TILE_SIZE,TILE_SIZE)
eight_square=get_sprite(sprite_sheet, 133,211,TILE_SIZE,TILE_SIZE)
revealed_square_images=[revealed_square,one_square,two_square,three_square,four_square,five_square,six_square,seven_square,eight_square]

retry_button = Button("Retry", (100, 40), font, (150, 130))
game_over_group.add(retry_button)


rows, cols, bomb_count=setup_menu()
#rows, cols, bomb_count=10,10,20
screen = pygame.display.set_mode((WIDTH, HEIGHT))
tiles=generate_board(rows, cols, bomb_count)
running = True
game_over = False
reveal_count=0
while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if not game_over:
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = event.pos  # Mouse position
                for tile in tile_group:
                    if tile.rect.collidepoint(pos):
                        tiles, reveal_count = tile.reveal(tiles, reveal_count, bomb_count)
                        print(reveal_count)
                        if reveal_count==-1:
                            game_over=True
        if game_over and event.type == pygame.MOUSEBUTTONDOWN:
            if retry_button.rect.collidepoint(event.pos):
                tiles=generate_board(rows, cols, bomb_count)
                reveal_count=0
                game_over=False
                    
    if game_over:
        game_over_group.draw(screen)
        draw_game_over_screen(screen)
    else:
        # fill the screen with a color to wipe away anything from last frame
        screen.fill("purple")
        # RENDER YOUR GAME HERE
        tile_group.draw(screen) 


    # flip() the display to put your work on screen
    pygame.display.flip()
    
    clock.tick(60)  # limits FPS to 60

pygame.quit() 

