import pygame
pygame.init()

ORANGE = (255, 170, 60)
GREEN  = (0, 255, 120)
GREY   = (40, 40, 40)


class Slider:
    def __init__(self, pos, size, initial_val, min, max, button_w, button_h):
        #initializing parameters
        self.pos = pos
        self.size = size

        #slider positions
        self.slider_left_pos = self.pos[0] - (size[0]//2)
        self.slider_right_pos = self.pos[0] + (size[0]//2)
        self.slider_top_pos = self.pos[1] - (size[1]//2)

        #minimum, maximum and initial values
        self.min = min
        self.max = max
        self.initial_val = (self.slider_right_pos - self.slider_left_pos) * initial_val 
        
        #defining slider and button
        self.container_rect = pygame.Rect(self.slider_left_pos, self.slider_top_pos, self.size[0], self.size[1])
        self.button_rect = pygame.Rect(self.slider_left_pos + self.initial_val - button_w/2, self.pos[1] - button_h//2, button_w, button_h)

    #drawing the slider on the screen
    def render(self, colour_button, colour_rect, colour_outline, colour_fill, surface):
        
        #value of slider
        value = round((self.button_rect.centerx - self.slider_left_pos)/(self.slider_right_pos - self.slider_left_pos)/0.01, 2)
        
        #get mouse position
        pos = pygame.mouse.get_pos()

        #when button is hovered
        if self.container_rect.collidepoint(pos):
            #when button is left clicked
            if pygame.mouse.get_pressed()[0] == 1:
                #set new knob position and value
                self.button_rect.centerx = pos[0] + 1
                value = round((self.button_rect.centerx - self.slider_left_pos)/(self.slider_right_pos - self.slider_left_pos)/0.01, 2)


        #background
        pygame.draw.rect(surface, colour_rect, self.container_rect, border_radius=4)

        #fill (left of knob)
        fill_width = self.button_rect.centerx - self.slider_left_pos
        fill_rect = pygame.Rect(self.slider_left_pos, self.slider_top_pos, fill_width, self.size[1])
        pygame.draw.rect(surface, colour_fill, fill_rect)

        #outline
        pygame.draw.rect(surface, colour_outline, self.container_rect, 2)

        #knob
        pygame.draw.rect(surface, colour_button, self.button_rect, border_radius=4)

        return value

