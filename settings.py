import pygame

class Settings:
    """A class to store all settings for Alien Invasion."""

    def __init__(self):
        """Initialize the game's static and dynamic settings."""
        # Screen settings
        # self.screen_width = 1920
        # self.screen_height = 1200
        self.bg_color = (242, 204, 255)

        #Ship settings
        self.ship_limit = 3

        # Bullet settings
        self.bullet_width = 10
        self.bullet_height = 10
        self.bullet_color = (255, 255, 255)  # White bullets
        self.bullets_allowed = 100

        # Alien settings
        self.fleet_drop_speed = 10

        # Game speed scaling factors
        self.speedup_scale = 1.5
        self.score_scale = 1.5

        # Initialize settings that change dynamically
        self.initialize_dynamic_settings()

    def initialize_dynamic_settings(self):
        """Initialize settings that change throughout the game."""
        self.ship_speed = 5.0
        self.bullet_speed = 3
        self.alien_speed = 1.5
        self.fleet_direction = 1  # 1 = right, -1 = left

        # Scoring settings
        self.alien_points = 50

    def increase_speed(self):
        """Increase speed and alien point values."""
        self.ship_speed *= self.speedup_scale
        self.bullet_speed *= self.speedup_scale
        self.alien_speed *= self.speedup_scale

        self.alien_points = int(self.alien_points * self.score_scale)

