import pygame
import time

from pyPacketSabertooth import PacketSabertooth

SABERTOOTH_ADDRESS = 128
SERIAL_PORT = '/dev/tty.usbserial-A5069RR4'

SPEED_FAC = 0.35
DEADBAND = 0.2
CURVE = 0.6

useCurses = True

def locate(user_string="PSMove Controller", x=0, y=0):
    ''' locate - Print a string at a certain location '''
    # Don't allow any user errors. Python's own error detection will check for
    # syntax and concatination, etc, etc, errors.
    x = int(x)
    y = int(y)
    if x >= 80:
        x = 80
    if y >= 40:
        y = 40
    if x <= 0:
        x = 0
    if y <= 0:
        y = 0
    HORIZ = str(x)
    VERT = str(y)
    # Plot the user_string at the starting at position HORIZ, VERT...
    print("\033["+VERT+";"+HORIZ+"f"+user_string)

if useCurses:
  print('\033c')
  locate("-=[ PSMove Controller ]=-", 10, 0)
  locate("Left", 3, 2)
  locate("Right", 30, 2)
  locate("Joystick Input", 18, 3)
  locate("Drive Value (    )", 16, 7)
  locate('%4s' % SPEED_FAC, 29, 7)
  locate("Last button", 3, 11)

  # Start up
  ####################################################
  # Wait for the first joystick
  while True:
    pygame.joystick.quit()
    pygame.joystick.init()
    num_joysticks = pygame.joystick.get_count()
    if __debug__:
      print("Waiting for joystick... (count: %s)" % num_joysticks)
    if num_joysticks != 0:
      print('Joystick found')
      break
    time.sleep(5)

try:
  while True:
    # Your main logic here
    time.sleep(1)
    print("Working...")

except KeyboardInterrupt:
    # Cleanup work runs here before the script exits
    print("\nCleanup started...")
    # Add cleanup logic here
    print("Cleanup complete.")
