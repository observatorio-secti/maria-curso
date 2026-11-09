from http import HTTPStatus


async def test_read_root_returns_ok_and_message(client):
    """Primeira prova de vida da API (commit 8bbc655)."""
    response = await client.get('/')

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'Olá Mundo!'}


async def test_health_check_endpoint(client):
    """Com conversas persistidas, a API sem banco não serve para nada.

    O /health passa a executar um SELECT 1: um deploy com o volume do
    SQLite mal montado aparece aqui, e não na primeira conversa.
    """
    response = await client.get('/health')

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'status': 'ok', 'database': 'connected'}
