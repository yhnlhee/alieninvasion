import sys
from time import sleep

import pygame

from settings import Settings
from ship import Ship
from bullets import Bullet 
from alien import Alien # type: ignore
from game_stats import GameStats  # type: ignore
from button import Button
from scoreboard import Scoreboard


class AlienInvasion:
    """Overall class to manage game assets and behavior."""

    def __init__(self):
        """Initialize the game, and create game resources."""
        pygame.init()
        self.clock = pygame.time.Clock()
        self.settings = Settings()

        self.screen = pygame.display.set_mode((0,0), pygame.FULLSCREEN)
        #self.screen = pygame.display.set_mode((self.settings.screen_width, self.settings.screen_height))
        self.settings.screen_width = self.screen.get_rect().width
        self.settings.screen_height = self.screen.get_rect().height
        pygame.display.set_caption("Alien Invasion")

        #Create an instance to store game statistics.
        # and create a scoreboard.
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)

        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()

        self._create_fleet()

        #Start Alien Invasion is an active state.
        self.game_active = False

        #Make the Play button.
        self.play_button = Button(self, "Play")

        # Set background color
        self.bg_color = self.settings.bg_color


    def run_game(self):
        """Start the main loop for the game."""
        while True:
            self._check_events()
            if self.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()

            #Get rid of bullets that have disappeared.
            for bullet in self.bullets.copy():
                if bullet.rect.bottom <= 0:
                    self.bullets.remove(bullet)
            print(len(self.bullets))

            self._update_screen()
            self.clock.tick(60)

    def _check_events(self):
        """Respond to events like key presses or mouse clicks."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit_game()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)

    def _check_play_button(self, mouse_pos):
        """Start a new game when the player clicks Play."""
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active:
            
            #Reset the game settings.
            self.settings.initialize_dynamic_settings()

            #Reset the game statistics.
            self.stats.reset_stats()
            self.sb.prep_score()
            self.sb.prep_level()
            self.sb.prep_ships()

            self.game_active = True
            self.stats.game_active = True

            #Get rid of any remaining bullets and aliens.
            self.bullets.empty()
            self.aliens.empty()  

            #Create a new fleet and center the ship.
            self._create_fleet()
            self.ship.center_ship()

            #Hide the mouse cursor.
            pygame.mouse.set_visible(False)

    def _check_keydown_events(self, event):
        """Respond to key presses."""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            self._quit_game()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()

    def _check_keyup_events(self, event):
        """Respond to key releases."""
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False
    
    def _update_screen(self):
        """Redraw all visual elements on the screen."""
        self.screen.fill(self.settings.bg_color) # Fill screen with background color
        
        # Draw all bullets
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        self.ship.blitme()  # Draw the ship
        self.aliens.draw(self.screen)

        #Draw the score information.
        self.sb.show_score()
        
        #Draw the play button if the game is inactive.
        if not self.game_active:
            self.play_button.draw_button()

        pygame.display.flip()  # Update the screen

    
    def _fire_bullet(self):
        """Create a new bullet and add it to the bullets group."""
        if len(self.bullets) < self.settings.bullets_allowed:  # Limit bullets
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)

    def _update_bullets(self):
        """Update the positions of bullets and remove off-screen bullets."""
        #Update bullet positions
        self.bullets.update()
        # Remove bullets that have gone off-screen
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)
        #Check for any bullets that have hit alien.
        
        #If so, get rid of the bullets and the alien
        # collisions = pygame.sprite.groupcollide(self.bullets, self.aliens, True, True)

        # if not self.aliens:
        # #Destroy existing bullets and create new fleet.
        #     self.bullets.empty()
        #     self._create_fleet()
        self._check_bullet_alien_collisions()

    def _check_bullet_alien_collisions(self):
        """Respond to bullet-alien collisions."""
        #Remove any bullets and aliens that have collided.
        collissions = pygame.sprite.groupcollide(self.bullets, self.aliens, True, True)
        
        if collissions:
            for aliens in collissions.values():
                self.stats.score += self.settings.alien_points * len(aliens)
            self.sb.prep_score()
            self.sb.check_high_score()

        
        if not self.aliens:
            #Destroy existing bullets and aliens that have collided.
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()

            #Increase level.
            self.stats.level += 1
            print(self.sb.prep_level())

    def _create_fleet(self):
        """Creates a fleet of aliens with customizable spacing.""" 
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size

        # Set the limits for the number of aliens per row and rows
        max_aliens_x = 8 
        max_aliens_y = 7  

        # Set custom spacing (change these values for more or less spacing)
        horizontal_spacing = 4
        vertical_spacing = 2

        # Calculate the initial position for creating aliens
        current_x = (self.settings.screen_width - (alien_width * max_aliens_x * horizontal_spacing)) // 2
        current_y = alien_height * 2  # Start the fleet just below the top edge

        # Loop to create a fleet of aliens
        for row in range(max_aliens_y):
            for col in range(max_aliens_x):
                self._create_alien(current_x + col * alien_width * horizontal_spacing, 
                                   current_y + row * alien_height * vertical_spacing)

     
    def _create_alien(self, x_position, y_position):
        """Create an alien and place it in the fleet."""
        new_alien = Alien(self)
        new_alien.x = x_position
        new_alien.rect.x = x_position
        new_alien.rect.y = y_position
        self.aliens.add(new_alien)
    
    def _check_fleet_edges(self):
        """Respond appropriately if any aliens have reached an edge."""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break
    
    def _change_fleet_direction(self):
        """Drop the entire fleet and change the fleet's direction."""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed # Move the fleet down
        self.settings.fleet_direction *= -1 # Reverse direction horizontally
    
    def _ship_hit(self):
        """Respond to the ship being hit by an alien."""
        #Decrement the ships left.
        if self.stats.ships_left > 1:
            #Decrement ships_left, and update scoreboard.
            self.stats.ships_left -= 1
            self.sb.prep_ships()

            #Get rid of any remaining bullets and aliens.
            self.bullets.empty()
            self.aliens.empty()

            #Create a new fleet and center the ship.
            self._create_fleet()
            self.ship.center_ship()

            #Pause
            sleep(0.5)
        else:
            self.game_active = False
            pygame.mouse.set_visible(True)

    def _game_won(self):
        """Handles the game won scenario and displays the final score.""" 
        self.game_active = False  # Stop the game loop
        self.sb.display_final_score()  # Show final score
        pygame.mouse.set_visible(True)  # Make the mouse visible after game over
    
    def _update_aliens(self):
        """Check if the fleet is at an edge, then update positions."""
        """Update the positions of all aliens in the fleet."""
        self._check_fleet_edges()
        self.aliens.update()

        #Look for alien-ship collisions.
        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            print("Ship hit!!!")
        
        #Look for aliens hitting the bottom of the screen.
        self._check_aliens_bottom()
    
    def _check_aliens_bottom(self):
        """Check if any aliens have reached the bottom of the screen."""
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                #Treat this the same as if the ship got hit.
                self._ship_hit()
                break

    def _level_up(self):
        """Increase the level and speed of the game."""
        self.sb.level += 1  # Increase level
        self.settings.increase_alien_speed()  # Increase alien speed
        self._create_fleet()  # Create new fleet of aliens
        self.ship.center_ship()  # Reposition the ship
        self.sb.update_scoreboard()  # Update the scoreboard to show new level
        
        # Reset the bullets at the beginning of the level
        self.bullets.empty()  # Remove all bullets after 1 level passed
    
        pygame.time.delay(500)  # Short 

    def _quit_game(self):
        """Cleanly exit the game."""
        pygame.quit()
        sys.exit()

if __name__ == '__main__':
    ai = AlienInvasion()
    ai.run_game()   