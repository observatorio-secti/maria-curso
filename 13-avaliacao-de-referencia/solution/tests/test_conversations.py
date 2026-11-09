from http import HTTPStatus
from uuid import uuid4


async def test_create_conversation_with_title(client):
    """O cliente recebe id e datas gerados pela API, nunca os envia."""
    response = await client.post(
        '/conversations', json={'title': 'Pesquisa em Salvador'}
    )

    assert response.status_code == HTTPStatus.CREATED
    data = response.json()
    assert data['title'] == 'Pesquisa em Salvador'
    assert {'id', 'created_at', 'updated_at', 'total_tokens'} <= data.keys()
    assert data['total_tokens'] == 0


async def test_create_conversation_without_title(client):
    """A demo cria a conversa no primeiro envio, antes de haver título."""
    response = await client.post('/conversations', json={})

    assert response.status_code == HTTPStatus.CREATED
    assert response.json()['title'] is None


async def test_create_conversation_rejects_empty_title(client):
    """Sem título é aceito; título vazio é erro de quem chamou."""
    response = await client.post('/conversations', json={'title': ''})

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


async def test_list_conversations_most_recent_first(client):
    """A barra lateral mostra no topo a conversa mexida por último."""
    first = (await client.post('/conversations', json={'title': 'A'})).json()
    second = (await client.post('/conversations', json={'title': 'B'})).json()

    response = await client.get('/conversations')

    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert data['total'] == 2  # noqa: PLR2004
    assert [c['id'] for c in data['conversations']] == [
        second['id'],
        first['id'],
    ]


async def test_list_conversations_paginates(client):
    """total conta todas as conversas, não só as da página."""
    for title in ('A', 'B', 'C'):
        await client.post('/conversations', json={'title': title})

    response = await client.get('/conversations?offset=1&limit=1')

    data = response.json()
    assert len(data['conversations']) == 1
    assert data['conversations'][0]['title'] == 'B'
    assert data['total'] == 3  # noqa: PLR2004


async def test_list_conversations_rejects_limit_above_max(client):
    """Teto de 100 por página: nenhum cliente derruba a API pedindo tudo."""
    response = await client.get('/conversations?limit=101')

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


async def test_read_conversation(client, conversation):
    response = await client.get(f'/conversations/{conversation["id"]}')

    assert response.status_code == HTTPStatus.OK
    assert response.json() == conversation


async def test_read_missing_conversation_returns_404(client):
    response = await client.get(f'/conversations/{uuid4()}')

    assert response.status_code == HTTPStatus.NOT_FOUND


async def test_rename_conversation(client, conversation):
    """Motivo do UTCDateTime em models.py.

    O SQLite descarta o fuso horário. Sem o TypeDecorator, a data lida do
    banco volta sem fuso e a comparação com a data nova falha ou fica
    errada. Este teste quebra se o UTCDateTime for removido.
    """
    response = await client.patch(
        f'/conversations/{conversation["id"]}', json={'title': 'Novo título'}
    )

    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert data['title'] == 'Novo título'
    assert data['updated_at'] > conversation['updated_at']


async def test_rename_missing_conversation_returns_404(client):
    response = await client.patch(
        f'/conversations/{uuid4()}', json={'title': 'Novo título'}
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


async def test_delete_conversation(client, conversation):
    url = f'/conversations/{conversation["id"]}'

    response = await client.delete(url)

    assert response.status_code == HTTPStatus.NO_CONTENT
    assert (await client.get(url)).status_code == HTTPStatus.NOT_FOUND


async def test_delete_missing_conversation_returns_404(client):
    response = await client.delete(f'/conversations/{uuid4()}')

    assert response.status_code == HTTPStatus.NOT_FOUND
