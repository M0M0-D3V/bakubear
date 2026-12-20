from gpiozero import Button
from signal import pause
from speak import speak

squeeze = Button(27, pull_up=True, bounce_time=0.2)
second = Button(22, pull_up=True, bounce_time=0.2)


def on_squeeze():
    print("Squeeze button pressed!")
    speak("Tch. Quit squeezing me, nerd.", "bakugo")


def on_second():
    print("Second button pressed!")
    speak("What a drag. Go get some water.", "shikamaru")


squeeze.when_pressed = on_squeeze
second.when_pressed = on_second

print("Press either button (Ctrl+C to quit)")
pause()
