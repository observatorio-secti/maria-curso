from http import HTTPStatus
from uuid import uuid4

import pytest
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from sqlalchemy import select

from observatorio_maria.app import app
from observatorio_maria.llm.prompts import (
    build_system_prompt,
)
from observatorio_maria.llm.registry import (
    ModelRegistry,
    ModelTier,
    RegisteredModel,
    get_model_registry,
)
from observatorio_maria.models import Message, MessageRole
from observatorio_maria.services.chat import CHAT_MODEL_TIER
from tests.conftest import FailingChatModel


def messages_url(conversation):
    return f'/conversations/{conversation["id"]}/messages'


async def test_send_message_returns_exchange(client, conversation):
    """O conteúdo é uma lista de blocos tipados, não uma string.

    Decisão do commit 16d8237: gráficos e tabelas viriam depois, e o
    contrato já nasceu pronto para eles sem quebrar o frontend.
    """
    response = await client.post(
        messages_url(conversation), json={'content': 'Oi'}
    )

    assert response.status_code == HTTPStatus.CREATED
    data = response.json()
    assert data['user_message']['role'] == 'user'
    assert data['user_message']['content'] == [{'type': 'text', 'text': 'Oi'}]
    assistant = data['assistant_message']
    assert assistant['role'] == 'assistant'
    assert assistant['content'] == [
        {'type': 'text', 'text': 'Resposta do modelo medium'}
    ]
    assert 'model_tier' not in assistant
    assert 'model_name' not in assistant


async def test_send_message_uses_internal_tier(client, conversation, session):
    """O nível e o nome do modelo ficam gravados para auditoria e custos."""
    await client.post(messages_url(conversation), json={'content': 'Oi'})

    stored = await session.scalar(
        select(Message).where(Message.role == MessageRole.ASSISTANT)
    )
    assert stored.model_tier == CHAT_MODEL_TIER
    assert stored.model_name == f'fake:{CHAT_MODEL_TIER}'


@pytest.mark.parametrize('model', ['fast', 'ultra'])
async def test_send_message_rejects_model_choice(client, conversation, model):
    """Regressão de 53edfea: o cliente escolhia o nível por mensagem.

    Isso tornava o custo manipulável de fora e acoplava o frontend a
    um detalhe interno. Campos extras agora são recusados com 422.
    """
    url = messages_url(conversation)

    response = await client.post(url, json={'content': 'Oi', 'model': model})

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert (await client.get(url)).json()['messages'] == []


async def test_openapi_hides_model_details(client):
    """Nem a documentação da API revela qual modelo responde."""
    schemas = (await client.get('/openapi.json')).json()['components'][
        'schemas'
    ]

    assert 'model' not in schemas['MessageCreate']['properties']
    assert 'model_tier' not in schemas['MessagePublic']['properties']
    assert 'model_name' not in schemas['MessagePublic']['properties']


async def test_send_message_rejects_empty_content(client, conversation):
    response = await client.post(
        messages_url(conversation), json={'content': ''}
    )

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY


async def test_send_message_to_missing_conversation_returns_404(client):
    response = await client.post(
        f'/conversations/{uuid4()}/messages', json={'content': 'Oi'}
    )

    assert response.status_code == HTTPStatus.NOT_FOUND


async def test_model_receives_system_prompt_and_history(
    client, conversation, model_handler
):
    """Prova que o modelo recebe a conversa inteira, na ordem.

    Só é possível verificar isso porque o modelo falso grava o que
    recebeu (RecordingHandler). Com um modelo real o teste seria lento,
    pago e não determinístico.
    """
    url = messages_url(conversation)
    await client.post(url, json={'content': 'Primeira pergunta'})
    await client.post(url, json={'content': 'Segunda pergunta'})

    assert model_handler.calls[-1] == [
        SystemMessage(build_system_prompt()),
        HumanMessage('Primeira pergunta'),
        AIMessage('Resposta do modelo medium'),
        HumanMessage('Segunda pergunta'),
    ]


async def test_model_failure_returns_502_and_keeps_history(
    client, conversation, model_registry
):
    """Persistência atômica: se o provedor falha, nada é gravado.

    Sem isso, a conversa ficaria com uma pergunta sem resposta, e a
    próxima chamada mandaria ao modelo um histórico quebrado.
    """
    url = messages_url(conversation)
    await client.post(url, json={'content': 'Oi'})
    failing = ModelRegistry([
        *(r for r in model_registry.all() if r.tier != ModelTier.MEDIUM),
        RegisteredModel(ModelTier.MEDIUM, 'fake:fail', FailingChatModel()),
    ])
    app.dependency_overrides[get_model_registry] = lambda: failing

    response = await client.post(url, json={'content': 'Vai falhar'})

    assert response.status_code == HTTPStatus.BAD_GATEWAY
    history = (await client.get(url)).json()['messages']
    assert [m['content'][0]['text'] for m in history] == [
        'Oi',
        'Resposta do modelo medium',
    ]


async def test_first_message_sets_title(client):
    """Título automático: a demo cria a conversa antes de haver título."""
    conversation = (await client.post('/conversations', json={})).json()
    content = 'Quantas bolsas de pesquisa a FAPESB concedeu em 2024 no total?'

    await client.post(messages_url(conversation), json={'content': content})

    title = (await client.get(f'/conversations/{conversation["id"]}')).json()[
        'title'
    ]
    assert len(title) <= 60  # noqa: PLR2004
    assert content.startswith(title.removesuffix('…'))


async def test_existing_title_is_preserved(client, conversation):
    await client.post(messages_url(conversation), json={'content': 'Oi'})

    response = await client.get(f'/conversations/{conversation["id"]}')

    assert response.json()['title'] == 'Bolsas'


async def test_sending_message_bumps_conversation(client, conversation):
    """A conversa respondida por último sobe na lista."""
    other = (await client.post('/conversations', json={'title': 'X'})).json()

    await client.post(messages_url(conversation), json={'content': 'Oi'})

    listed = (await client.get('/conversations')).json()['conversations']
    assert [c['id'] for c in listed] == [conversation['id'], other['id']]


async def test_list_messages_in_chronological_order(client, conversation):
    await client.post(messages_url(conversation), json={'content': 'Oi'})

    response = await client.get(messages_url(conversation))

    assert response.status_code == HTTPStatus.OK
    roles = [m['role'] for m in response.json()['messages']]
    assert roles == ['user', 'assistant']


async def test_list_messages_of_missing_conversation_returns_404(client):
    response = await client.get(f'/conversations/{uuid4()}/messages')

    assert response.status_code == HTTPStatus.NOT_FOUND


async def test_list_messages_does_not_require_models(client, conversation):
    """Ler o histórico não pode depender de credenciais de LLM.

    Se o provedor estiver fora, a pessoa ainda consegue ler o que já
    conversou.
    """

    def unavailable():
        raise AssertionError('o histórico não deve instanciar modelos')

    app.dependency_overrides[get_model_registry] = unavailable

    response = await client.get(messages_url(conversation))

    assert response.status_code == HTTPStatus.OK
