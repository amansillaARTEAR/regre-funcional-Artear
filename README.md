# regre-funcional-Artear

Regresión funcional de tn.com.ar con Selenium, pytest y Allure. Basado en `Artear/QA-Regresion-Funcional`.

## Correr localmente

```bash
pip install -r requirements.txt
pytest tests/ --alluredir=allure-results
```

## Test de login

`tests/login.py` lee la cuenta de prueba de estas variables de entorno (en GitHub Actions, cargarlas como secrets):

- `TN_LOGIN_EMAIL`
- `TN_LOGIN_PASSWORD`
- `TN_LOGIN_NOMBRE` (el nombre que aparece en el header después de loguearse)
