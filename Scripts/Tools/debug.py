"""Interactive sound-testing utility."""


def testsounds():
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.functions import cls, game, getx, sound


    while True:
        # enter sound
        cls()
        name = (getx(1, 1, prompt="Enter sound name: ", allow_none=True) or "").strip()
        # if name is back, go back to main menu
        if name.lower() == "back":
            game.goto = mainmenu
            return
        pitch = getx(
            2,
            1,
            prompt="Enter pitch: ",
            expect="float",
            allow_none=True,
        )
        if pitch is None:
            pitch = 1.0
        sound(f"{name} {pitch}")
