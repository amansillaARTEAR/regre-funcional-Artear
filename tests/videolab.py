import allure
from shorts_player import recorrer_player


@allure.feature("Videolab")
@allure.story("Player de Videolab: controles, compartir y navegación a la nota")
def test_videolab_player_user_paths(driver):
    recorrer_player(driver, ".videolab", "Videolab")
