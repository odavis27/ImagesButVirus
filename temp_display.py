import pygame

frameRetcs = []
with open("gifRects.csv","r") as f:
    text = f.read()
    frames = text.split("---")
    for i in frames:
        print(i.split("\n"))
        i = [tuple([int(z) for z in (x.replace(')','').replace('(','')).split(',') if z != '']) for x in i.split("\n")]
        frameRetcs.append([x for x in i if len(x) > 0])
    frameRetcs.pop()
print(frameRetcs)
#print(int(""))

# Set up the display
screen_width = 800
screen_height = 600
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Pygame Rectangle Example")

# Define colors
RED = (255, 0, 0)
BLUE = (0, 0, 255)
WHITE = (255, 255, 255)

clock = pygame.time.Clock()
frameNumber = 0
# Game loop
running = True
while running:
    clock.tick(10)
    frameNumber+=1
    if frameNumber > len(frameRetcs)-1:
        frameNumber = 0
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    screen.fill(WHITE)

    rect_x = 50
    rect_y = 50
    rect_width = 100
    rect_height = 75
    my_rectangle = pygame.Rect(rect_x, rect_y, rect_width, rect_height)

    for i in frameRetcs[frameNumber]:
        pygame.draw.rect(screen, RED, i)
    # Draw a filled red rectangle
    #pygame.draw.rect(screen, RED, my_rectangle)

    # Draw a blue rectangle with a 5-pixel border
    border_rect = pygame.Rect(200, 100, 150, 100)
    #pygame.draw.rect(screen, BLUE, border_rect, 5) # 5 is the border width

    # Update the display
    pygame.display.flip()