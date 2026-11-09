from http import HTTPStatus


def test_read_root_returns_ok_and_message(client):
    """Primeira prova de vida da API (commit 8bbc655).

    Se este teste falha, o problema é de ambiente ou de instalação,
    não de lógica: resolva isso antes de seguir para o passo 01.
    """
    response = client.get('/')

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'Olá Mundo!'}


def test_health_check_endpoint(client):
    """O /health existe desde o primeiro commit porque o deploy
    (compose.prod.yaml) e o proxy reverso decidem por ele se a
    Maria está no ar. No passo 01 ele passa a checar o banco também.
    """
    response = client.get('/health')

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'status': 'ok'}
