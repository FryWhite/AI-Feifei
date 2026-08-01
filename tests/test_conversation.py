from aipet.conversation import Conversation


def test_messages_include_system_prompt_and_recent_turns():
    conversation = Conversation(max_messages=2)
    conversation.append("user", "old")
    conversation.append("assistant", "answer")
    conversation.append("user", "new")
    assert conversation.messages("角色") == [
        {"role": "system", "content": "角色"},
        {"role": "assistant", "content": "answer"},
        {"role": "user", "content": "new"},
    ]


def test_clear_removes_runtime_history():
    conversation = Conversation()
    conversation.append("user", "hello")
    conversation.clear()
    assert conversation.messages("角色") == [{"role": "system", "content": "角色"}]

