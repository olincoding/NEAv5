import pygame

#image_button class
class ImageButton():
    def __init__(self, x, y, image_1, image_2, scale):
        width = image_1.get_width()
        height = image_1.get_height()
        self.image_1 = pygame.transform.scale(image_1, (int(width * scale), int(height * scale)))
        self.image_2 = pygame.transform.scale(image_2, (int(width * scale), int(height * scale)))
        self.rect = self.image_1.get_rect()
        self.rect.topleft = (x,y)
        self.clicked = False

    def draw(self, surface):
        #true when button clicked
        action = False

        #get mouse position
        pos = pygame.mouse.get_pos()

        #check mouseover and clicked conditions
        if self.rect.collidepoint(pos):
            #turn into hovered image
            draw_image = self.image_2
            #ensures only one button press when clicking 
            if pygame.mouse.get_pressed()[0] == 0 and self.clicked == True:
                action = True
        else:
            #keep as unhovered image
            draw_image = self.image_1

        #variable turns true when the user is holding left click, and false otherwise
        if pygame.mouse.get_pressed()[0] == 1:
            self.clicked = True
        elif pygame.mouse.get_pressed()[0] == 0:
            self.clicked = False

        #draw button on screen
        surface.blit(draw_image, (self.rect.x, self.rect.y))

        return action


