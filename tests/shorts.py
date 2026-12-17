import allure
from shorts_player import recorrer_player


@allure.feature("Shorts")
@allure.story("Player de Shorts: controles, compartir y navegación a la nota")
def test_shorts_player_user_paths(driver):
    recorrer_player(driver, ".brick-shorts", "Shorts")
