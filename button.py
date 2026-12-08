import pygame.font

class Button:
    """A class to build and display buttons for the game."""

    def __init__(self, ai_game, msg):
        """Initialize button attributes."""
        self.screen = ai_game.screen
        self.screen_rect = self.screen.get_rect()

        # Button dimensions and properties
        self.width, self.height = 200, 50 
        self.button_color = (230, 153, 255)
        self.text_color = (255, 255, 255)
        self.font = pygame.font.SysFont(None, 50)

        # Create the button's rect object and center it
        self.rect = pygame.Rect(0, 0, self.width, self.height)
        self.rect.center = self.screen_rect.center

        # Prepare the button message
        self._prep_msg(msg)

    def _prep_msg(self, msg):
        """Render the button's message as an image and center it."""
        self.msg_image = self.font.render(msg, True, self.text_color, self.button_color)
        self.msg_image_rect = self.msg_image.get_rect()
        self.msg_image_rect.center = self.rect.center

    def draw_button(self):
        """Draw the button and its message."""
        self.screen.fill(self.button_color, self.rect)
        self.screen.blit(self.msg_image, self.msg_image_rect)
