import pygame
pygame.init()

#button colour when hovered
WHITE = (255, 255, 255)

#button fonts
button_font = pygame.font.Font("assets/fonts/PixelOperatorMonoHB.ttf", 32)

#text button class
class TextButton:
    def __init__(self, text, x, y, width, height, colour):
        self.text = text
        self.rect = pygame.Rect(x, y, width, height)
        self.colour = colour
        self.clicked = False

    def draw(self, surface):

        #true when button clicked
        action = False

        #get mouse position
        pos = pygame.mouse.get_pos()

        #when button is hovered
        if self.rect.collidepoint(pos):
            #make the button go white
            draw_colour = WHITE
            #pressing down left click on button
            if pygame.mouse.get_pressed()[0] == 1:
                self.clicked = True
            #when the user lets go of left click
            elif pygame.mouse.get_pressed()[0] == 0 and self.clicked == True:
                self.clicked = False
                action = True

        else:
            draw_colour = self.colour

        pygame.draw.rect(surface, draw_colour, self.rect, 3)

        #add text to button
        text_surface = button_font.render(self.text, False, draw_colour)
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)

        return action

