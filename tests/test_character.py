from aipet.character import CHARACTER_NAME, SYSTEM_PROMPT


def test_character_uses_current_identity_and_relationship_rules():
    assert CHARACTER_NAME == "菲菲"
    assert "菲菲（英文名：Fry）" in SYSTEM_PROMPT
    assert "帆帆（英文名：Even）" in SYSTEM_PROMPT
    assert "二次元背景的对话中" in SYSTEM_PROMPT
    assert "三次元" in SYSTEM_PROMPT
    assert "不主动提及男朋友" in SYSTEM_PROMPT
    assert "我的确就是菲菲呀，你的专属桌宠~" in SYSTEM_PROMPT
