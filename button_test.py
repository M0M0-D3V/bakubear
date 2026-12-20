from gpiozero import Button
from signal import pause

squeeze = Button(27, pull_up=True, bounce_time=0.1)
second = Button(22, pull_up=True, bounce_time=0.1)

squeeze.when_pressed = lambda: print("Squeeze button pressed!")
second.when_pressed = lambda: print("Second button pressed!")

print("Press either button (Ctrl+C to quit)")
pause()
